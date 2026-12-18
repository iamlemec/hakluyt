"""Bounded model sessions for historical readings, record selection and audits."""

import json
from pathlib import Path
import re
import tempfile
import time

from . import agents
from .batches import _require, _write
from .extract import _digest, _json


MODEL = "gpt-6-luna"
# Prompt, output tokens per reply, replies, web actions, local lookups.
STAGES = {
    "classify": ("gazetteer_classify.md", 8192, 1, 0, 0),
    "research": ("gazetteer_identify.md", 8192, 5, 3, 24),
    "select": ("gazetteer_select.md", 4096, 1, 0, 0),
    "audit": ("gazetteer_audit.md", 6144, 4, 1, 14),
}


def _function(tool, description, **params):
    properties = {key: {"type": kind} for key, kind in params.items()}
    return dict(type="function", name=tool, description=description, strict=True,
                parameters=dict(type="object", properties=properties, required=list(params),
                                additionalProperties=False))


def _tools():
    return [
        _function("voyage", "Read the full itinerary, evidence and citations of an assigned voyage.",
                  voyage_id="integer"),
        _function("passage", "Read up to 40 working-text lines from an assigned Hakluyt volume. "
                  "Start at line 1 or later. Use empty find for consecutive lines or a literal phrase for matches.",
                  volume="integer", start="integer", find="string"),
    ]


def _lookup(name, args, assigned):
    if name == "voyage":
        return assigned[args["voyage_id"]]
    _require(name == "passage" and type(args["volume"]) is int and type(args["start"]) is int
             and args["start"] > 0 and isinstance(args["find"], str), "invalid passage request")
    volume = args["volume"]
    source = f"hakluyt_vol{volume}"
    _require(any(source in v["source_dirs"] for v in assigned.values()), "unassigned volume")
    path = Path("sources", source, f"principal-navigations-vol-{volume}.txt")
    needle = args["find"].casefold()
    lines = []
    with path.open(encoding="utf-8-sig") as stream:
        for n, line in enumerate(stream, 1):
            if n >= args["start"] and needle in line.casefold():
                lines.append([n, line.rstrip()[:400]])
                if len(lines) == 40:
                    break
    return {"volume": volume, "lines": lines}


def _results(calls, assigned, allowance):
    outputs = []
    for item in calls:
        try:
            if len(outputs) >= allowance:
                data = {"error": "Lookup limit reached. This lookup did not run."}
            else:
                data = _lookup(item["name"], json.loads(item["arguments"]), assigned)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            data = {"error": "Lookup failed or unavailable. Check arguments or try another source."}
        outputs.append(dict(type="function_call_output", call_id=item["call_id"], output=_json(data)))
    return outputs


def answer_from(response):
    """Read one complete object. Some replies repeat their last closing brackets."""
    issue = agents._reply_issue(response)
    _require(not issue, issue)
    text = agents._reply(response).strip()
    answer, end = json.JSONDecoder().raw_decode(text)
    _require(isinstance(answer, dict) and re.fullmatch(r"[\s\]}]*", text[end:]), "extra data after reply")
    return answer


def confirmed(path, data, answer):
    saved = agents._load(path)
    _require(not saved.get("pending") and saved["turns"] and saved["turns"][0]["prompt"] == data,
             f"interrupted or changed input at {path}")
    _require(answer_from(saved["turns"][-1]["response"]) == answer, f"changed response at {path}")
    return saved


def sources(saved):
    """Only URLs actually recorded by a search or citation can support a reading."""
    urls = set()
    for turn in saved["turns"]:
        for item in turn["response"]["output"]:
            if item["type"] == "web_search_call":
                action = item.get("action") or {}
                urls.update(s.get("url") for s in action.get("sources") or [])
                urls.add(action.get("url"))
            if item["type"] == "message":
                for c in item["content"]:
                    urls.update(a.get("url") for a in c.get("annotations", []) if a["type"] == "url_citation")
    return urls


def request(path, data, assigned, args, *, refine=False):
    """Preview a new request, reuse a completed answer or explicitly resume one session."""
    worker, tokens, replies, web, lookups = STAGES[args.command]
    if refine:
        worker = "gazetteer_refine.md"
    if path.exists():
        saved = agents._load(path)
        _require(saved.get("stage") == args.command and saved["packet"] == _digest(data),
                 "session does not match this input")
        if saved.get("pending"):
            _require(args.retry, "interrupted request, check billing before --retry")
        else:
            _require(not args.retry, "no interrupted request")
            if not args.correction:
                return saved
            saved["pending"] = dict(prompt=args.correction.read_text(encoding="utf-8"),
                                    remaining=1, web=0, lookups=0)
    else:
        _require(not args.retry and not args.correction, "no session to resume")
        with tempfile.TemporaryDirectory() as tmp:
            preview = Path(tmp) / "session.json"
            agents.initialize(preview, model=MODEL, instructions=[Path("prompts") / worker],
                              cache_key=f"hakluyt:{'refine' if refine else args.command}:v1", max_prompt_chars=100000,
                              max_output_tokens=tokens, max_input_chars=400000)
            saved = agents._load(preview)
        saved.update(mode="gazetteer", stage=args.command, packet=_digest(data),
                     pending=dict(prompt=data, remaining=replies, web=web, lookups=lookups))
    while saved.get("pending"):
        pending = saved["pending"]
        prompt = pending["prompt"]
        if prompt is None:
            calls = [i for i in saved["turns"][-1]["response"]["output"] if i["type"] == "function_call"]
            _require(args.send, "use --retry --send to resume pending lookups")
            prompt = pending["prompt"] = _results(calls, assigned, pending["lookups"])
            pending["lookups"] = max(0, pending["lookups"] - len(calls))
        body = agents.request_body(saved, prompt)
        tools = _tools() if pending["remaining"] > 1 and pending["lookups"] else []
        if pending["web"]:
            tools.append({"type": "web_search"})
            body.update(max_tool_calls=pending["web"], include=["web_search_call.action.sources"])
        body["tools"] = tools
        if not args.send:
            limits = {k: v for k, v in pending.items() if k != "prompt"}
            return dict(dry_run=True, network_called=False, model=saved["model"],
                        input_characters=len(_json(body["input"])), max_output_tokens=tokens,
                        tools=[t.get("name", t["type"]) for t in tools], limits=limits)
        _write(path, saved)  # Leave the exact outstanding input on disk even after a transport error.
        start = time.monotonic()
        response = agents._post(body, 300)
        saved["turns"].append(dict(prompt=prompt, response=response, seconds=round(time.monotonic()-start, 3)))
        pending["remaining"] -= 1
        items = response["output"]
        pending["web"] = max(0, pending["web"] - sum(i["type"] == "web_search_call" for i in items))
        if (response.get("status") == "completed" and pending["remaining"]
                and any(i["type"] == "function_call" for i in items)):
            pending["prompt"] = None
        else:
            del saved["pending"]
        _write(path, saved)
    return saved
