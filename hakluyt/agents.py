"""Small, persistent OpenAI Responses conversations. Tools are opt-in per workflow."""

import argparse
from contextlib import contextmanager
from http.client import HTTPException
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .sources import _positive, _save


ENDPOINT = "https://api.openai.com/v1/responses"


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


@contextmanager
def _locked(path: Path):
    """Serialize writers to one conversation, including its network call."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(path.name + ".lock")
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"session is locked: {lock}; check its PID before removing a stale lock") from None
    try:
        with os.fdopen(descriptor, "w") as stream:
            stream.write(str(os.getpid()) + "\n")
        yield
    finally:
        lock.unlink(missing_ok=True)


def _load(path: Path) -> dict:
    session = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(session, dict) or session.get("format") != 1:
        raise ValueError("not a supported agent session")
    if not isinstance(session.get("turns"), list):
        raise ValueError("session needs a turns array")
    return session


def initialize(path: Path, *, model: str, cache_key: str, instructions: list[Path],
               effort="medium", ttl="30m", max_output_tokens=8192,
               max_prompt_chars=60000, max_input_chars=160000) -> dict:
    if not model.strip() or not cache_key.strip() or len(cache_key) > 64:
        raise ValueError("model must not be blank; cache key must contain 1-64 characters")
    prefix = "\n\n".join(p.read_text(encoding="utf-8") for p in instructions)
    if not prefix.strip():
        raise ValueError("instructions must not be empty")
    if len(prefix) >= max_input_chars:
        raise ValueError("instructions already reach the input character limit")
    session = {
        "format": 1, "model": model, "prompt_cache_key": cache_key,
        "instructions": prefix,
        "reasoning": {"effort": effort, "context": "all_turns"},
        "prompt_cache_options": {"mode": "implicit", "ttl": ttl},
        "max_output_tokens": max_output_tokens,
        "max_prompt_chars": max_prompt_chars, "max_input_chars": max_input_chars,
        "turns": [],
    }
    with _locked(path):
        if path.exists():
            raise ValueError(f"session already exists: {path}; use turn to continue it")
        _save(path, _json(session))
    return status(path, session)


def _inputs(prompt):
    if isinstance(prompt, list):
        # A tool continuation answers every function call in the preceding output.
        return prompt
    return [{"role": "user", "content": [{"type": "input_text", "text": prompt}]}]


def request_body(session: dict, prompt: str | list) -> dict:
    if not prompt or (isinstance(prompt, str) and not prompt.strip()):
        raise ValueError("prompt must not be empty")
    if isinstance(prompt, str) and len(prompt) > session["max_prompt_chars"]:
        raise ValueError("prompt exceeds max_prompt_chars; split at an account boundary")
    inputs = [{"role": "developer", "content": [{
        "type": "input_text", "text": session["instructions"],
        "prompt_cache_breakpoint": {"mode": "explicit"},
    }]}]
    for turn in session["turns"]:
        inputs.extend(_inputs(turn["prompt"]))
        # Keep every item, including encrypted reasoning, message phase, and IDs.
        inputs.extend(turn["response"]["output"])
    inputs.extend(_inputs(prompt))
    if len(_json(inputs)) > session["max_input_chars"]:
        raise ValueError("history exceeds max_input_chars; split the batch or shorten the follow-up")
    return {
        "model": session["model"], "input": inputs,
        "prompt_cache_key": session["prompt_cache_key"],
        "prompt_cache_options": session["prompt_cache_options"],
        "reasoning": session["reasoning"],
        "max_output_tokens": session["max_output_tokens"],
        "store": False, "truncation": "disabled", "service_tier": "default",
    }


def _post(body: dict, timeout: int) -> dict:
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise ValueError("OPENAI_API_KEY is not set in this process; no request sent")
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    for variable, header in (("OPENAI_PROJECT_ID", "OpenAI-Project"),
                             ("OPENAI_ORG_ID", "OpenAI-Organization")):
        if os.environ.get(variable):
            headers[header] = os.environ[variable]
    request = Request(ENDPOINT, data=_json(body).encode("utf-8"), headers=headers, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.load(response)
    except HTTPError as error:
        # Authentication errors can echo credentials. Never print the response body.
        raise ValueError(f"API HTTP {error.code}; no retry made. Check account access, "
                         "request settings, and API usage before retrying.") from None
    except (URLError, TimeoutError, OSError, ValueError, HTTPException):
        raise ValueError("API transport/response error; outcome may be billable. "
                         "No retry made; inspect API usage before retrying.") from None
    if not isinstance(result, dict) or not isinstance(result.get("output"), list):
        raise ValueError("unexpected API response; outcome may be billable; no retry made")
    return result


def _reply(response: dict) -> str:
    messages = [item for item in response.get("output", []) if item.get("type") == "message"]
    final = [item for item in messages if item.get("phase") == "final_answer"]
    return "\n".join(content["text"] for item in (final or messages)
                     for content in item.get("content", [])
                     if content.get("type") == "output_text")


def _reply_issue(response: dict) -> str | None:
    if response.get("status") != "completed":
        return f"response status is {response.get('status', 'unknown')}; inspect saved response before continuing"
    if any(c.get("type") == "refusal" for item in response["output"]
           if item.get("type") == "message" for c in item.get("content", [])):
        return "model returned a refusal; inspect saved response"
    if not _reply(response).strip():
        return "response has no output text; inspect saved response"
    return None


def status(path: Path, session: dict | None = None) -> dict:
    session = _load(path) if session is None else session
    usages = [(t["response"].get("usage") or {}) for t in session["turns"]]

    def total(*keys):
        values = usages
        for key in keys:
            values = [v.get(key) if isinstance(v, dict) else None for v in values]
        return sum(values) if all(type(v) is int for v in values) else None

    inputs = total("input_tokens")
    cached = total("input_tokens_details", "cached_tokens")
    last = session["turns"][-1] if session["turns"] else None
    return {
        "session": str(path), "model": session["model"],
        "prompt_cache_key": session["prompt_cache_key"],
        "prompt_cache_options": session["prompt_cache_options"],
        "turns": len(session["turns"]),
        "totals": {"input_tokens": inputs, "cached_tokens": cached,
                   "cache_write_tokens": total("input_tokens_details", "cache_write_tokens"),
                   "output_tokens": total("output_tokens"),
                   "cache_hit_fraction": cached / inputs if inputs and cached is not None else None},
        "last": None if last is None else {
            "response_id": last["response"].get("id"), "status": last["response"].get("status"),
            "usage": last["response"].get("usage"), "seconds": last["seconds"],
            "reply_characters": len(_reply(last["response"])),
        },
    }


def run_turn(path: Path, prompt_path: Path, *, dry_run=False, timeout=180) -> dict:
    if _load(path).get("mode") == "gazetteer":
        raise ValueError("use the original hakluyt.gazetteer command with --correction for this session")
    prompt = prompt_path.read_text(encoding="utf-8")
    if dry_run:
        body = request_body(_load(path), prompt)
        return {"dry_run": True, "endpoint": ENDPOINT, "model": body["model"],
                "prompt_cache_key": body["prompt_cache_key"],
                "prompt_cache_options": body["prompt_cache_options"],
                "reasoning": body["reasoning"], "input_items": len(body["input"]),
                "input_characters": len(_json(body["input"])),
                "max_output_tokens": body["max_output_tokens"], "network_called": False}
    with _locked(path):
        session = _load(path)
        body = request_body(session, prompt)
        started = time.monotonic()
        response = _post(body, timeout)
        session["turns"].append({"prompt": prompt, "response": response,
                                 "seconds": round(time.monotonic() - started, 3)})
        _save(path, _json(session))
        result = status(path, session)
        issue = _reply_issue(response)
        if issue:
            result["error"] = issue
        return result


def export_reply(path: Path, output: Path) -> dict:
    if output.exists():
        raise ValueError(f"output already exists: {output}")
    session = _load(path)
    if not session["turns"]:
        raise ValueError("session has no replies")
    response = session["turns"][-1]["response"]
    issue = _reply_issue(response)
    if issue:
        raise ValueError(issue)
    return _save(output, _reply(response) + "\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Check credential presence only; no network/authentication probe.")
    init = commands.add_parser("init", help="Create a local conversation; no model call.")
    init.add_argument("session", type=Path)
    init.add_argument("--model", required=True, help="Model supporting GPT-5.6+ cache/reasoning settings.")
    init.add_argument("--cache-key", required=True, help="Stable key, reused for every turn (1-64 characters).")
    init.add_argument("--instructions", type=Path, action="append", required=True,
                      help="Repeat to concatenate files once, in order, into the fixed prefix.")
    init.add_argument("--effort", choices=("low", "medium", "high"), default="medium")
    init.add_argument("--cache-ttl", choices=("30m", "12h"), default="30m")
    init.add_argument("--max-output-tokens", type=_positive, default=8192)
    init.add_argument("--max-prompt-chars", type=_positive, default=60000)
    init.add_argument("--max-input-chars", type=_positive, default=160000)
    turn = commands.add_parser("turn", help="Append one prompt and make one paid API request.")
    turn.add_argument("session", type=Path)
    turn.add_argument("--prompt", type=Path, required=True)
    turn.add_argument("--dry-run", action="store_true")
    turn.add_argument("--timeout", type=_positive, default=180)
    show = commands.add_parser("status", help="Show model, key, turn count, and recorded usage.")
    show.add_argument("session", type=Path)
    reply = commands.add_parser("reply", help="Export the last completed text reply without a model call.")
    reply.add_argument("session", type=Path)
    reply.add_argument("--output", "-o", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "doctor":
            present = bool(os.environ.get("OPENAI_API_KEY", "").strip())
            result = {"api_key_present": present, "endpoint": ENDPOINT,
                      "network_checked": False, "authentication_checked": False,
                      "note": "Only turn without --dry-run contacts the API and incurs usage."}
            if not present:
                result["error"] = "OPENAI_API_KEY is not set in this process"
        elif args.command == "init":
            result = initialize(args.session, model=args.model, cache_key=args.cache_key,
                                instructions=args.instructions, effort=args.effort, ttl=args.cache_ttl,
                                max_output_tokens=args.max_output_tokens,
                                max_prompt_chars=args.max_prompt_chars, max_input_chars=args.max_input_chars)
        elif args.command == "turn":
            result = run_turn(args.session, args.prompt, dry_run=args.dry_run, timeout=args.timeout)
        elif args.command == "status":
            result = status(args.session)
        else:
            result = export_reply(args.session, args.output)
        print(_json(result), end="")
        return 1 if "error" in result else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(_json({"error": str(error)}), end="", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(_json({"error": "interrupted; an in-flight request may be billable; check usage before retrying"}),
              end="", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
