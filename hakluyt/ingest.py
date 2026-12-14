"""Prepare and interpret voyage batches, review summaries and import accepted records."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

from . import batches
from .db import DEFAULT_DB, TEXT_FIELDS, _validate_id, _values
from .sources import _range, _positive, _save, packet, text_lines


DEFAULT_SOURCE = Path("sources/hakluyt_vol11/principal-navigations-vol-11.txt")
DEFAULT_ACCOUNTS = Path("sources/hakluyt_vol11/accounts.json")
REFERENCE = ("Richard Hakluyt, The Principal Navigations, Voyages, Traffiques and "
             "Discoveries of the English Nation, ed. Edmund Goldsmid, vol. XI: Africa "
             "(Edinburgh, 1889); Project Gutenberg ebook 12693, "
             "https://www.gutenberg.org/ebooks/12693.")
DECISIONS = ("pending", "include", "support", "exclude", "uncertain")
STATUSES = ("pending", "located", "drafted", "reviewed", "done")


def _load(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("accounts"), list):
        raise ValueError("expected an inventory object containing an accounts array")
    if not isinstance(value.get("source"), str) or not isinstance(value.get("reference"), str):
        raise ValueError("inventory needs source and reference strings")
    sections = [account.get("section") for account in value["accounts"] if isinstance(account, dict)]
    if len(sections) != len(value["accounts"]) or any(not isinstance(s, str) for s in sections):
        raise ValueError("each account must be an object with a section string")
    if len(set(sections)) != len(sections):
        raise ValueError("duplicate section identifiers in inventory")
    return value


def _source(inventory: Path, data: dict) -> Path:
    return (inventory.parent / data["source"]).resolve()


def _accounts(data: dict, sections: list[str]) -> list[dict]:
    found = {a["section"]: a for a in data["accounts"]}
    missing = [section for section in sections if section not in found]
    if missing:
        raise ValueError(f"unknown sections: {', '.join(missing)}")
    return [found[section] for section in dict.fromkeys(sections)]


def initialize(source: Path, output: Path, *, reference: str | None = None,
               contents_heading="CONTENTS TO VOL. XI.") -> dict:
    """Seed a work log from this volume's contents, without guessing body boundaries."""
    if output.exists():
        existing = _load(output)
        if _source(output, existing) != source.resolve():
            raise ValueError("existing inventory belongs to a different source")
        return {"inventory": str(output), "accounts": len(existing["accounts"]), "created": False}
    if reference is None:
        if source.resolve() != DEFAULT_SOURCE.resolve():
            raise ValueError("a different source needs an explicit --reference")
        reference = REFERENCE
    if not reference.strip():
        raise ValueError("reference must not be blank")
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    try:
        start = lines.index(contents_heading)
    except ValueError:
        raise ValueError(f"contents heading not found: {contents_heading}") from None
    entries = []
    current = None
    for line in lines[start + 1:]:
        if line.startswith("END OF"):
            break
        match = re.match(r"^([IVXLCDM]+)[.:]\s+(.+)", line)
        if match:
            current = {"section": match[1], "title": match[2], "start_line": None,
                       "end_line": None, "decision": "pending", "status": "pending",
                       "voyage_ids": [], "notes": ""}
            entries.append(current)
        elif current and line.strip():
            current["title"] += " " + line.strip()
    if not entries:
        raise ValueError("no numbered contents entries found")
    data = {"source": os.path.relpath(source.resolve(), output.parent.resolve()),
            "reference": reference, "accounts": entries}
    _save(output, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return {"inventory": str(output), "accounts": len(entries), "created": True}


def headings(source: Path, first: int, limit: int) -> dict:
    """Suggest short paragraphs after multiple blank lines; these are not verified headings."""
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    end = lines.index("INDICES.") if "INDICES." in lines else len(lines)
    found, blanks, index = [], 2, 0
    while index < end:
        if not lines[index].strip():
            blanks += 1
            index += 1
            continue
        start = index
        paragraph = []
        while index < end and lines[index].strip():
            paragraph.append(lines[index].strip())
            index += 1
        title = " ".join(paragraph)
        if blanks >= 2 and start + 1 >= first and len(title) <= 650 and re.search(r"[A-Za-z]", title):
            found.append({"line": start + 1, "text": title})
            if len(found) > limit:
                break
        blanks = 0
    return {"candidates": found[:limit], "truncated": len(found) > limit,
            "note": "Heuristic locations only; verify headings and account endings in the source."}


def _bounds(account: dict, count: int) -> tuple[int, int]:
    first, last = account.get("start_line"), account.get("end_line")
    if type(first) is not int or type(last) is not int or not 1 <= first <= last <= count:
        raise ValueError(f"section {account['section']} needs valid source line bounds (1-{count})")
    return first, last


def narrative_targets(inventory: Path):
    """Supply cited excerpts without the standalone packet's output instructions."""
    data = _load(inventory)
    if not data["reference"].strip():
        raise ValueError("inventory needs a citation")
    lines = text_lines(_source(inventory, data))

    def entries():
        for account in data["accounts"]:
            if account.get("status") == "done":
                continue
            first, last = _bounds(account, len(lines))
            excerpt = lines[first - 1:last]
            if not any(line["text"].strip() for line in excerpt):
                raise ValueError(f"section {account['section']} is empty")
            yield {"section": account["section"], "title": account["title"],
                   "first_line": first, "last_line": last, "first_page": excerpt[0]["page"],
                   "text": "\n".join(line["text"] for line in excerpt)}

    return data["reference"], entries()


def make_packet(inventory: Path, sections: list[str], output: Path, max_chars: int) -> dict:
    if output.exists():
        raise ValueError(f"output already exists: {output}")
    data = _load(inventory)
    source = _source(inventory, data)
    lines = text_lines(source)
    selected = _accounts(data, sections)
    numbers = set()
    for account in selected:
        first, last = _bounds(account, len(lines))
        numbers.update(range(first, last + 1))
    excerpt = [line for line in lines if line["line"] in numbers]
    reference = data["reference"] + " Accounts: " + "; ".join(
        f"{a['section']}: {a['title']} (text lines {a['start_line']}-{a['end_line']})" for a in selected
    )
    result = _save(output, packet(source, excerpt, reference, max_chars))
    result["sections"] = [a["section"] for a in selected]
    return result


def check_candidates(path: Path) -> dict:
    """Check schema compatibility, not historical accuracy; never touch the database."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("candidates must be a JSON array of voyage objects")
    issues, ids = [], []
    for index, record in enumerate(data, 1):
        try:
            if not isinstance(record, dict):
                raise ValueError("record must be an object")
            voyage_id = record.get("id")
            if "id" in record:
                _validate_id(voyage_id)
                ids.append(voyage_id)
            values = _values(record, voyage_id)
            for field in ("title", "references"):
                if not values.get(field):
                    raise ValueError(f"candidate needs {field}")
        except ValueError as error:
            issues.append({"record": index, "error": str(error)})
    repeated = [key for key, count in Counter(ids).items() if count > 1]
    if repeated:
        issues.append({"error": f"repeated database IDs: {repeated}"})
    return {"file": str(path), "records": len(data), "valid": not issues, "issues": issues,
            "note": "Checks field names/types and required values; evidence and duplicates need review."}


def preflight(source: Path, database: Path) -> dict:
    """Probe local files/permissions without model calls, credentials, or database writes."""
    issues, directories = [], {}
    for directory in (source.parent, source.parent / "candidates", database.parent):
        parent = directory.resolve()
        while not parent.exists():
            parent = parent.parent
        try:
            with tempfile.TemporaryFile(dir=parent):
                pass
            directories[str(directory)] = "writable existing parent"
        except OSError as error:
            directories[str(directory)] = str(error)
            issues.append(f"cannot write under {directory}")
    try:
        text = source.read_text(encoding="utf-8-sig")
        if not text.strip():
            issues.append("source text is empty")
        source_info = {"path": str(source.resolve()), "lines": len(text.splitlines())}
    except (OSError, UnicodeError) as error:
        source_info = {"path": str(source), "error": str(error)}
        issues.append("source is not readable UTF-8")
    for filename in ("AGENTS.md", "docs/SCHEMA.md"):
        if not Path(filename).is_file():
            issues.append(f"missing {filename}; run from the repository root")
    db_status = "not initialized; run python -m hakluyt init when ingestion starts"
    if database.exists():
        connection = None
        try:
            connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
            columns = {row[1] for row in connection.execute("PRAGMA table_info(voyages)")}
            if not {"id", *TEXT_FIELDS} <= columns:
                raise ValueError("database does not have the expected voyages columns")
            db_status = {"rows": connection.execute("SELECT count(*) FROM voyages").fetchone()[0]}
        except (sqlite3.Error, ValueError) as error:
            db_status = str(error)
            issues.append("database could not be read with the expected schema")
        finally:
            if connection is not None:
                connection.close()
    return {"ready": not issues, "issues": issues, "cwd": str(Path.cwd()), "source": source_info,
            "directories": directories, "database": db_status,
            "scope": "Local files only; this does not check API credentials, authentication, or network access.",
            "runtime_requirements": ["Coordinator can run Python and write working files and the catalogue",
                                     "API workers need OPENAI_API_KEY and HTTPS access to api.openai.com",
                                     "Run python -m hakluyt.agents doctor to check credential presence"],
            "cache": "hakluyt.agents persists explicit prompt_cache_key values and reports returned usage."}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accounts", type=Path, default=DEFAULT_ACCOUNTS)
    commands = parser.add_subparsers(dest="command", required=True)
    batches.add_commands(commands)
    link = commands.add_parser("link-sources", help="Link existing backup IDs and refresh those backups.")
    link.add_argument("sources", metavar="SOURCE", nargs="+")
    link.add_argument("--db", type=Path, default=DEFAULT_DB)
    doctor = commands.add_parser("doctor", help="Check local source, database, and writable locations.")
    doctor.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    doctor.add_argument("--db", type=Path, default=DEFAULT_DB)
    init = commands.add_parser("init", help="Seed the account list; preserve an existing list.")
    init.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    init.add_argument("--reference", help="Required for sources other than our Hakluyt Volume XI.")
    init.add_argument("--contents-heading", default="CONTENTS TO VOL. XI.")
    heads = commands.add_parser("headings", help="Suggest body headings for locating accounts.")
    heads.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    heads.add_argument("--from-line", type=_positive, default=1)
    heads.add_argument("--limit", type=_positive, default=20)
    show = commands.add_parser("list", help="Read a bounded page of accounts.")
    show.add_argument("--section", action="append")
    show.add_argument("--status", choices=STATUSES)
    show.add_argument("--limit", type=_positive, default=20)
    show.add_argument("--offset", type=int, default=0)
    commands.add_parser("status", help="Summarize progress and decision counts.")
    mark = commands.add_parser("mark", help="Patch one account after reading its source.")
    mark.add_argument("section")
    mark.add_argument("--lines", type=_range)
    mark.add_argument("--decision", choices=DECISIONS)
    mark.add_argument("--status", choices=STATUSES)
    mark.add_argument("--notes")
    mark.add_argument("--voyage-id", type=_positive, action="append",
                      help="Replace linked database IDs; repeat for multiple vessel voyages.")
    task = commands.add_parser("packet", help="Prepare a bounded prompt for located accounts.")
    task.add_argument("sections", nargs="+")
    task.add_argument("--output", "-o", type=Path, required=True)
    task.add_argument("--max-chars", type=_positive, default=40000)
    check = commands.add_parser("check", help="Validate candidate fields without importing.")
    check.add_argument("file", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command in ("prepare", "batch", "accept", "progress"):
            result = batches.execute(args, narrative_targets)
        elif args.command == "link-sources":
            result = batches.link_sources(args.db, args.sources)
        elif args.command == "doctor":
            result = preflight(args.source, args.db)
        elif args.command == "init":
            result = initialize(args.source, args.accounts, reference=args.reference,
                                contents_heading=args.contents_heading)
        elif args.command == "headings":
            result = headings(args.source, args.from_line, args.limit)
        elif args.command == "check":
            result = check_candidates(args.file)
        elif args.command == "packet":
            result = make_packet(args.accounts, args.sections, args.output, args.max_chars)
        else:
            data = _load(args.accounts)
            if args.command == "status":
                result = {"accounts": len(data["accounts"]),
                          "status": dict(Counter(a["status"] for a in data["accounts"])),
                          "decision": dict(Counter(a["decision"] for a in data["accounts"]))}
            elif args.command == "list":
                if args.offset < 0:
                    raise ValueError("offset must be nonnegative")
                selected = _accounts(data, args.section) if args.section else data["accounts"]
                if args.status:
                    selected = [a for a in selected if a["status"] == args.status]
                result = {"total": len(selected), "accounts": selected[args.offset:args.offset+args.limit],
                          "truncated": len(selected) > args.offset + args.limit}
            else:
                account = _accounts(data, [args.section])[0]
                changes = {}
                if args.lines:
                    changes.update(start_line=args.lines[0], end_line=args.lines[1])
                    count = len(text_lines(_source(args.accounts, data)))
                    _bounds({**account, **changes}, count)
                for key in ("decision", "status", "notes"):
                    if getattr(args, key) is not None:
                        changes[key] = getattr(args, key)
                if args.voyage_id is not None:
                    for voyage_id in args.voyage_id:
                        _validate_id(voyage_id)
                    changes["voyage_ids"] = list(dict.fromkeys(args.voyage_id))
                if not changes:
                    raise ValueError("mark requires at least one change")
                account.update(changes)
                if account["decision"] == "exclude" and not account["notes"].strip():
                    raise ValueError("exclusions need a short reason in --notes")
                if account["status"] == "done" and account["decision"] == "include" and not account["voyage_ids"]:
                    raise ValueError("an included account needs linked --voyage-id values before it is done")
                _save(args.accounts, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
                result = account
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if "error" in result or result.get("valid") is False or result.get("ready") is False else 0
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
