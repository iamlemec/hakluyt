"""Prepare, review and build a read-only map and timeline extract."""

import argparse
from collections import Counter
import csv
import hashlib
import io
from itertools import islice
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

from . import agents, batches, columnar
from .batches import _read, _require, _write
from .db import DEFAULT_DB
from .sources import _positive, _save


WORKER_PROMPT = Path("prompts/extract_worker.md")
MODEL = "gpt-6.2-sol"
PILOT = 8
LIMIT = 40000


def _json(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def _targets(rows):
    """Sample across the catalogue for the pilot, then retain ID order."""
    sample = {i * len(rows) // PILOT for i in range(PILOT)}
    first, rest = [], []
    for i, row in enumerate(rows):
        target = {k: row[k] for k in ("id", "title", "start_date", "end_date", "calls",
                                      "source_dirs", "inclusion_note", "outcome", "notes")
                  if row[k] is not None}
        (first if i in sample else rest).append(target)
    return first + rest


def _digest(targets):
    return hashlib.sha256(_json(targets).encode()).hexdigest()


def _packets(targets, size, limit):
    entries, length = [], len('{"targets":[]}')
    for target in targets:
        entry = _json(target)
        if entries and (len(entries) == size or length + 1 + len(entry) > limit):
            yield '{"targets":[' + ",".join(entries) + ']}'
            entries, length = [], len('{"targets":[]}')
        length += len(entry) + bool(entries)
        _require(length <= limit, f"voyage {target['id']} exceeds --max-chars")
        entries.append(entry)
    if entries:
        yield '{"targets":[' + ",".join(entries) + ']}'


def _price(usage):
    # Standard, 30-minute cache, USD per million tokens. See docs/EXTRACTION.md.
    inputs, reads, writes, outputs = (usage[k] for k in (
        "input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens"))
    if None in (inputs, reads, writes, outputs):
        return None
    ordinary = inputs - reads - writes
    return round((ordinary * 2 + reads * .10 + writes * 2.50 + outputs * 10) / 1e6, 5)


def estimate(args):
    targets = _targets(columnar.catalogue(args.db))
    _require(targets, "empty catalogue")
    pilot = next(_packets(targets, PILOT, args.max_chars))
    rest = targets[len(json.loads(pilot)["targets"]):]
    packets = [pilot, *_packets(rest, args.size, args.max_chars)]
    chars = sum(map(len, packets)) + len(WORKER_PROMPT.read_text(encoding="utf-8")) * len(packets)
    inputs = round(chars / 3.7)  # Measured on the current packets. See docs/EXTRACTION.md.
    outputs = len(targets) * args.output_per_voyage
    return {"voyages": len(targets), "batches": len(packets), "input_characters": chars,
            "estimated_input_tokens": inputs, "assumed_output_tokens": outputs,
            "model": MODEL, "estimated_usd_all_input_as_writes": round((2.5 * inputs + 10 * outputs) / 1e6, 2)}


def _prepare(args, root):
    if args.remaining:
        config = _read(root / "run.json")
        _require(not args.db and args.size and config["unprepared"], "use --remaining --size N after pilot")
        _require((root / "1/accepted.json").is_file(), "accept the pilot first")
        targets = _targets(columnar.catalogue(Path(config["database"])))
        _require(_digest(targets) == config["digest"], "catalogue evidence changed")
        config["max_chars"] = args.max_chars or config["max_chars"]
        for number, packet in enumerate(_packets(targets[config["pilot_size"]:], args.size,
                                                  config["max_chars"]), 2):
            _save(root / str(number) / "packet.json", packet)
            config["batches"] = number
        config.update(unprepared=0, size=args.size)
        _write(root / "run.json", config)
    else:
        _require(not root.exists(), "run exists; resume it or choose a new name")
        path = (args.db or DEFAULT_DB).resolve()
        targets = _targets(columnar.catalogue(path))
        _require(targets, "empty catalogue")
        limit = args.max_chars or LIMIT
        packet = next(_packets(targets, args.size or PILOT, limit))
        size = len(json.loads(packet)["targets"])
        config = dict(mode="map_extraction", database=str(path), digest=_digest(targets),
                      max_chars=limit, pilot_size=size, batches=1, targets=len(targets),
                      unprepared=len(targets)-size)
        with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            work = Path(tmp) / "run"
            _save(work / "1/packet.json", packet)
            _write(work / "run.json", config)
            work.rename(root)
    return {"run": args.run, **config}


def _preflight(config, number, packet):
    """Catch stale evidence or a changed packet before a billable turn."""
    targets = _targets(columnar.catalogue(Path(config["database"])))
    _require(_digest(targets) == config["digest"], "catalogue evidence changed")
    size = config["pilot_size"]
    if number == 1:
        expected = _json({"targets": targets[:size]})
    else:
        packets = _packets(targets[size:], config["size"], config["max_chars"])
        expected = next(islice(packets, number - 2, None), None)
    _require(expected == packet.read_text(encoding="utf-8"), "packet differs from the assignment")


def _review(directory, config, accept):
    session = directory / "session.json"
    saved, packet, reply = batches._saved_reply(directory, session)
    targets = {r["id"]: r for r in packet["targets"]}
    checked = reply["checked"]
    _require(set(reply) == {"checked", "patches", "general_issues"} and isinstance(checked, list)
             and all(type(i) is int for i in checked) and len(checked) == len(targets)
             and set(checked) == set(targets), "check every voyage exactly once")
    patches = batches._keyed(reply["patches"], "id", targets)
    changes = Counter()
    for vid, patch in patches.items():
        _require(type(vid) is int, "integer voyage ID required")
        calls, dates = columnar.annotations(targets[vid], patch)
        _require(calls or dates, f"empty patch for voyage {vid}")
        changes.update(d.event for d in dates)
        changes.update(k for item in calls.values() for k in item if k != "call_no")
    status = agents.status(session, saved)
    summary = {"checked": len(checked), "patched": len(patches), "changes": changes,
               "examples": [{"id": i, "sample": _json(p)[:180]} for i, p in list(patches.items())[:5]],
               "general_issues": [s[:200] for s in reply["general_issues"][:10]],
               "model": saved["model"], "turns": status["turns"], "usage": status["totals"]}
    if directory.name == "1":
        summary["pilot"] = batches._pilot_usage(saved, config)
    _write(directory / "summary.json", summary)
    if accept:
        _write(directory / "accepted.json", {"summary": summary, "patches": reply["patches"],
                                             "digest": _digest(packet["targets"])})
    return {"accepted": accept, **summary}


def _progress(root, config):
    totals = Counter()
    models = set()
    accepted = checked = turns = 0
    pending, unknown, pilot = [], [], None
    for i in range(1, config["batches"] + 1):
        directory = root / str(i)
        receipt, session = directory / "accepted.json", directory / "session.json"
        if receipt.exists():
            summary = _read(receipt)["summary"]
            accepted += 1
            checked += summary["checked"]
            if i == 1:
                pilot = summary["pilot"]
            usage = summary["usage"]
        else:
            pending.append(i)
            if not session.exists():
                continue
            summary = agents.status(session)
            if not summary["turns"]:
                unknown.append(i)
            usage = summary["totals"]
        turns += summary["turns"]
        models.add(summary["model"])
        for k in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens"):
            totals[k] = None if totals[k] is None or usage[k] is None else totals[k] + usage[k]
    return {"targets": config["targets"], "checked": checked, "batches": config["batches"],
            "accepted": accepted, "next": pending[0] if pending else None,
            "unprepared": config["unprepared"], "pilot": pilot, "turns": turns, "usage": totals,
            "empty_sessions": unknown, "estimated_usd": _price(totals) if models == {MODEL} else None}


def _reviewed_catalogue(root, config):
    """Check the live catalogue, then recover the wording seen by the date reviewers."""
    rows = columnar.catalogue(Path(config["database"]))
    review = config.get("date_backport")
    if not review:
        return rows
    _require(_digest(_targets(rows)) == review["digest"], "changed catalogue evidence")
    by_id = {row["id"]: row for row in rows}
    dates = review.get("dates", {})
    _require(isinstance(dates, dict) and dates.keys() <= review["batches"].keys(),
             "unreviewed voyage in date backport")
    for vid, batch in review["batches"].items():
        row = by_id[int(vid)]
        # Check revised visit dates and qualified endpoints against the live text.
        _, row["catalogue_dates"] = columnar.annotations(row, {"dates": dates.get(vid, [])})
        packet = _read(root / str(batch) / "packet.json")
        original = next((t for t in packet["targets"] if t["id"] == row["id"]), None)
        _require(original, f"missing voyage {vid} in batch {batch}")
        # _accepted still verifies the original run and every batch digest.
        row["catalogue_updates"] = {}
        for field in ("title", "start_date", "end_date", "outcome", "notes"):
            if row[field] != original.get(field):
                row["catalogue_updates"][field] = row[field]
                row[field] = original.get(field)
    return rows


def _accepted(root, config, rows):
    targets = _targets(rows)
    _require(not config["unprepared"] and _digest(targets) == config["digest"],
             "unprepared batches or changed catalogue evidence")
    patches, offset = {}, 0
    for i in range(1, config["batches"] + 1):
        receipt = _read(root / str(i) / "accepted.json")
        end = offset + receipt["summary"]["checked"]
        group = targets[offset:end]
        _require(_digest(group) == receipt["digest"], f"stale batch {i}")
        patches.update(batches._keyed(receipt["patches"], "id", {t["id"] for t in group}))
        offset = end
    _require(offset == len(rows), "incomplete run")
    return patches


def _init_dates(dates, rows, patches):
    _require(not dates.exists(), f"{dates} already exists")
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(columnar.READING_FIELDS.split())
    count = 0
    for count, record in enumerate(columnar.date_rows(rows, patches), 1):
        writer.writerow(record)
    _save(dates, data.getvalue())
    return {"dates": str(dates), "readings": count}


def execute(args):
    if args.command == "estimate":
        return estimate(args)
    if args.command == "build":
        if not args.run:
            _require(not args.dates, "--dates requires a named extraction")
            return columnar.build(columnar.catalogue(args.db or DEFAULT_DB), args.places, {}, args.out,
                                  affiliations_path=args.affiliations)
        _require(not args.db, "run already specifies the catalogue")
    _require(Path(args.run).name == args.run and args.run not in ("", ".", ".."), "use a single run name")
    root = Path("data/extraction", args.run)
    if args.command == "prepare":
        with agents._locked(root.parent / args.run):
            return _prepare(args, root)
    config = _read(root / "run.json")
    if args.command == "progress":
        return _progress(root, config)
    if args.command in ("dates", "build"):
        rows = _reviewed_catalogue(root, config)
        patches = _accepted(root, config, rows)
        if args.command == "dates":
            result = _init_dates(args.out, rows, patches)
            config["dates"] = str(args.out)
            _write(root / "run.json", config)
            return result
        dates = args.dates or (Path(config["dates"]) if config.get("dates") else None)
        affiliations = args.affiliations or config.get("affiliations")
        return columnar.build(rows, args.places, patches, args.out, args.run, dates,
                              Path(affiliations) if affiliations else None)
    _require(args.number <= config["batches"], "unknown batch number")
    directory = root / str(args.number)
    with agents._locked(directory / "batch"):
        _require(not (directory / "accepted.json").exists(), "already accepted")
        if args.command == "batch":
            packet, session = directory / "packet.json", directory / "session.json"
            if args.send and (args.retry or not session.exists()):
                _preflight(config, args.number, packet)
            result = batches._session_turn(args, packet, session, config, [WORKER_PROMPT])
            if result and (result.get("dry_run") or result.get("error")):
                return result
        return _review(directory, config, args.command == "accept")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("estimate", help="Estimate a full run offline.")
    plan.add_argument("--output-per-voyage", type=_positive, default=100)
    prepare = commands.add_parser("prepare", help="Prepare a pilot, then the remaining batches.")
    prepare.add_argument("--remaining", action="store_true")
    batch = commands.add_parser("batch", help="Preview, send, or check a saved reply.")
    batch.add_argument("--send", action="store_true", help="Make one paid API call.")
    batch.add_argument("--retry", action="store_true", help="Retry after checking billing.")
    batch.add_argument("--model", default=MODEL)
    batch.add_argument("--guidance", type=Path)
    batch.add_argument("--max-output-tokens", type=_positive, default=8192)
    accept = commands.add_parser("accept", help="Checkpoint reviewed annotations.")
    progress = commands.add_parser("progress", help="Show remaining work and usage.")
    dates = commands.add_parser("dates", help="Save date readings from a reviewed extraction.")
    dates.add_argument("--out", default=columnar.DATES, type=Path,
                       help=f"Record this CSV path for the run (default: {columnar.DATES}).")
    build = commands.add_parser("build", help="Build from SQLite and optional accepted annotations.")
    build.add_argument("run", nargs="?")
    build.add_argument("--places", default=columnar.PLACES, type=Path,
                       help="Places CSV with aliases.csv in the same directory.")
    build.add_argument("--dates", type=Path, help="Override the run's date readings CSV.")
    build.add_argument("--affiliations", type=Path, help="Use this Hakluyt affiliations CSV for the build.")
    build.add_argument("--out", required=True, type=Path)
    for sub in (prepare, batch, accept, progress, dates):
        sub.add_argument("run")
    for sub in (batch, accept):
        sub.add_argument("number", type=_positive)
    for sub in (plan, prepare, build):
        sub.add_argument("--db", type=Path, default=DEFAULT_DB if sub is plan else None)
    for sub in (plan, prepare):
        sub.add_argument("--size", type=_positive, default=25 if sub is plan else None)
        sub.add_argument("--max-chars", type=_positive, default=LIMIT if sub is plan else None)
    args = parser.parse_args(argv)
    try:
        result = execute(args)
        print(agents._json(result), end="")
        return int("error" in result)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as error:
        print(agents._json({"error": str(error)}), end="", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
