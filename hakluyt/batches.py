"""Ingest source batches and share worker sessions with map extraction."""

from collections import Counter
from contextlib import closing, ExitStack
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import tempfile

from . import agents
from .db import DEFAULT_DB, TEXT_FIELDS, VoyageDB, _source_dirs, _values
from .sources import _positive, _save


def _read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _write(path, value):
    _save(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _paths(run):
    parts = run.split("/")
    _require(len(parts) == 2 and all(p not in ("", ".", "..") for p in parts),
             "use SOURCE/RUN, e.g. example/pilot")
    source, name = parts
    _source_dirs([source])
    return (Path("sources", source, "candidates", name),
            Path("data/agent-sessions", source, name))


def _ingestion_mode(config):
    # Older run.json files used the original worker filenames as modes.
    mode = config["mode"]
    return {"extract": "narrative", "interpret": "structured"}.get(mode, mode)


def _structured(path, mapping):
    """Accept a simple column map or a source-specific mapper's JSON output."""
    if mapping is None:
        entries = _read(path)
        _require(isinstance(entries, list), "expected a JSON array of mapped targets")
        yield from entries
        return
    fields = mapping["fields"]
    _require(isinstance(fields, dict) and fields.keys() <= set(TEXT_FIELDS), "invalid map fields")
    _require(_text(mapping["reference"]), "missing source reference")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if path.suffix.lower() == ".json":
            records = json.load(stream)
            _require(isinstance(records, list), "expected a JSON array")
        else:
            records = csv.DictReader(stream, delimiter="\t" if path.suffix.lower() == ".tsv" else ",")
            headers = records.fieldnames
            _require(headers and len(set(headers)) == len(headers), "missing or duplicate column names")
        for number, record in enumerate(records, 1):
            _require(isinstance(record, dict) and None not in record, f"invalid record {number}")
            if isinstance(records, csv.DictReader):
                _require(None not in record.values(), f"short record {number}")
            mapped = {key: str(record[col]) for key, col in fields.items()
                      if record[col] is not None and str(record[col]).strip()}
            locator = record[mapping["locator"]]
            yield {"source_locator": str(locator) if locator is not None else "",
                   "source": record, "mapped": mapped}


def _prepare_packets(root, config, narrative_targets, size, skip=()):
    """On the first pass, save one packet and only the locators still to do."""
    if _ingestion_mode(config) == "narrative":
        reference, entries = narrative_targets(Path(config["inventory"]))
        key = "section"
    else:
        mapping = _read(Path(config["map"])) if "map" in config else None
        reference = mapping["reference"] if mapping is not None else None
        entries = _structured(Path(config["structured"]), mapping)
        key = "source_locator"

    def packet(targets):
        data = {"targets": targets}
        if reference:
            data["reference"] = reference
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))

    seen, locators, targets = set(), [], []
    pilot_only = not skip
    count = 0 if pilot_only else 1
    limit = config["max_chars"]
    for entry in entries:
        locator = entry[key]
        _require(_text(locator) and locator not in seen, "empty or repeated target locator")
        seen.add(locator)
        if locator in skip:
            continue
        locators.append(locator)
        if key == "source_locator":
            _require(isinstance(entry["mapped"], dict) and entry["source"]
                     and (reference or _text(entry["mapped"].get("references"))),
                     f"missing evidence or citation for target {len(seen)}")
            _values(entry["mapped"])
        if targets and (len(targets) >= size or len(packet(targets + [entry])) > limit):
            count += 1
            _save(root / str(count) / "packet.json", packet(targets))
            targets = []
        if pilot_only and count:
            continue
        targets.append(entry)
        _require(len(packet(targets)) <= limit,
                 f"target {len(seen)} exceeds packet limit; split it without truncating evidence")
    if targets:
        count += 1
        _save(root / str(count) / "packet.json", packet(targets))
    return count, locators


def prepare(args, narrative_targets):
    work, sessions = _paths(args.run)
    if args.remaining:
        _require((work / "run.json").is_file(), "prepare the pilot first")
        _require(args.size, "choose --size after reviewing the pilot")
        _require(not args.map and not args.db, "the run already specifies the map and catalogue")
        with agents._locked(work / "run.json"):
            return _remaining(work, sessions, args, narrative_targets)

    _require(not work.exists() and not sessions.exists(), "run exists; resume or use a fresh name")
    config = {"database": str((args.db or DEFAULT_DB).resolve()), "max_chars": args.max_chars or 40000}
    if args.narrative:
        _require(not args.map, "--map requires --structured")
        config.update(mode="narrative", inventory=str(args.narrative.resolve()))
        size = args.size or 1
    else:
        config.update(mode="structured", structured=str(args.structured.resolve()))
        if args.map:
            config["map"] = str(args.map.resolve())
        size = args.size or 10

    work.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work.parent) as tmp:
        root = Path(tmp) / "run"
        count, locators = _prepare_packets(root, config, narrative_targets, size)
        _require(count, "no unfinished targets")
        pilot_size = len(_read(root / "1/packet.json")["targets"])
        pending = locators[pilot_size:]
        if pending:
            _write(root / "remaining.json", pending)
        config.update(batches=1, targets=len(locators), pilot_size=pilot_size, unprepared=len(pending))
        _write(root / "run.json", config)
        root.rename(work)
    return {"run": args.run, **config}


def _remaining(work, sessions, args, narrative_targets):
    config = _read(work / "run.json")
    _require(config.get("unprepared"), "no remaining targets to prepare")
    receipt = work / "1/accepted.json"
    accepted = _read(receipt) if receipt.exists() else {}
    _require("backup" in accepted, "accept the pilot and verify its backup first")
    pilot = set(accepted["decisions"])
    config["max_chars"] = args.max_chars or config["max_chars"]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        count, locators = _prepare_packets(Path(tmp), config, narrative_targets, args.size, pilot)
        _require(locators == _read(work / "remaining.json"),
                 "remaining locators or order changed; reconcile the assigned selection")
        for number in range(2, count + 1):
            dest = work / str(number)
            staged = Path(tmp) / str(number)
            _require(not (sessions / f"{number}.json").exists(), "unexpected existing batch session")
            if dest.exists():
                # A previous preparation may have stopped before publishing run.json.
                _require(_read(dest / "packet.json") == _read(staged / "packet.json"),
                         f"batch {number} already exists with different contents")
            else:
                staged.rename(dest)
        config.update(batches=count, size=args.size, unprepared=0)
        _write(work / "run.json", config)
    return {"run": args.run, **config}


def _turn(args, packet, session, config):
    """Never repeat a paid turn implicitly, including after transport failure."""
    if args.send:
        # Check the catalogue before paying for interpretation.
        VoyageDB(config["database"]).close()
    mode = _ingestion_mode(config)
    instructions = [Path("prompts", f"interpret_{mode}.md"), Path("docs/SCHEMA.md")]
    return _session_turn(args, packet, session, config, instructions)


def _session_turn(args, packet, session, config, instructions):
    if session.exists():
        saved = agents._load(session)
        if saved["turns"]:
            return None
        _require(args.retry, "no saved response; check billing before --retry")
        return agents.run_turn(session, packet, dry_run=not args.send)
    _require(not args.retry, "no interrupted session to retry")
    if args.guidance:
        instructions.append(args.guidance)
    settings = dict(model=args.model, cache_key=f"hakluyt:{config['mode']}:v1",
                    instructions=instructions, max_prompt_chars=config["max_chars"],
                    max_output_tokens=args.max_output_tokens)
    if not args.send:
        with tempfile.TemporaryDirectory() as tmp:
            preview = Path(tmp) / "preview.json"
            agents.initialize(preview, **settings)
            return agents.run_turn(preview, packet, dry_run=True)
    agents.initialize(session, **settings)
    return agents.run_turn(session, packet)


def _keyed(items, key, allowed):
    _require(isinstance(items, list), f"expected a list keyed by {key}")
    indexed = {}
    for item in items:
        locator = item[key]
        _require(locator in allowed and locator not in indexed, f"unknown or repeated {key}")
        indexed[locator] = item
    return indexed


def _parse_structured(packet, reply):
    targets = {t["source_locator"]: t for t in packet["targets"]}
    checked = reply["checked"]
    _require(isinstance(checked, list) and len(checked) == len(targets) and set(checked) == set(targets),
             "interpreter must check every target exactly once")
    patches = _keyed(reply["patches"], "source_locator", targets)
    holds = _keyed(reply["unresolved"], "source_locator", targets)
    excluded = _keyed(reply["excluded"], "source_locator", targets)
    _require(not holds.keys() & excluded.keys(), "conflicting decisions")
    rows, decisions = [], {}
    for locator, target in targets.items():
        row = dict(target["mapped"])
        if "reference" in packet:
            row["references"] = f"{packet['reference']}, {locator}" + (
                "\n" + row["references"] if row.get("references") else "")
        if locator in patches:
            patch = patches[locator]
            changes = _values(patch["changes"])
            _require(changes and isinstance(patch["evidence"], dict) and
                     all(_text(patch["evidence"].get(k)) for k in changes),
                     "every changed field needs supporting evidence")
            if "references" in changes:
                _require(row["references"] in changes["references"], "patch drops source citation")
            row.update(changes)
        if locator in holds or locator in excluded:
            reason = holds[locator]["question"] if locator in holds else excluded[locator]["reason"]
            _require(_text(reason), "missing hold or exclusion reason")
            decisions[locator] = {"decision": "uncertain" if locator in holds else "exclude",
                                  "reason": reason, "row_numbers": []}
        else:
            rows.append(row)
            decisions[locator] = {"decision": "include", "row_numbers": [len(rows)]}
    return rows, decisions


def _parse_narrative(packet, reply):
    rows = reply["rows"]
    _require(isinstance(rows, list), "expected rows array")
    targets = {t["section"] for t in packet["targets"]}
    decisions = _keyed(reply["accounts"], "section", targets)
    _require(decisions.keys() == targets, "missing account decisions")
    linked = set()
    for entry in decisions.values():
        decision, numbers = entry["decision"], entry["row_numbers"]
        _require(isinstance(entry.get("reason", ""), str), "expected a text reason")
        _require(isinstance(numbers, list) and all(type(i) is int for i in numbers)
                 and len(set(numbers)) == len(numbers), "invalid row numbers")
        if decision in ("include", "support"):
            _require(numbers, "included and supporting accounts must link to drafts")
        else:
            _require(decision in ("exclude", "uncertain") and not numbers and _text(entry["reason"]),
                     "invalid account disposition")
        linked.update(numbers)
    _require(linked == set(range(1, len(rows) + 1)), "invalid or missing draft links")
    return rows, decisions


def _saved_reply(directory, session):
    saved = agents._load(session)
    turns = saved["turns"]
    _require(turns, "no completed response")
    text = (directory / "packet.json").read_text(encoding="utf-8")
    _require(turns[0]["prompt"] == text, "packet does not match the saved session")
    response = turns[-1]["response"]
    issue = agents._reply_issue(response)
    _require(not issue, issue)
    reply = json.loads(agents._reply(response))
    issues = reply["general_issues"]
    _require(isinstance(issues, list) and all(_text(i) for i in issues), "invalid general issues")
    return saved, json.loads(text), reply


def _drafts(directory, session, config):
    saved, packet, reply = _saved_reply(directory, session)
    parse = _parse_structured if _ingestion_mode(config) == "structured" else _parse_narrative
    rows, decisions = parse(packet, reply)
    for i, row in enumerate(rows, 1):
        values = _values(row)
        values["source_dirs"] = directory.parents[2].name
        _require(values.get("title") and values.get("references"), f"draft {i} needs title and references")
        rows[i - 1] = values
    _write(directory / "rows.json", rows)
    _write(directory / "decisions.json", decisions)
    status = agents.status(session, saved)
    if config.get("unprepared"):
        status["pilot"] = _pilot_usage(saved, config)
    return rows, decisions, reply, status


def _matches(db, rows, decisions):
    """Flag plausible overlaps for a decision. Never merge by name alone."""
    def keys(row):
        def norm(field):
            return " ".join((row.get(field) or "").casefold().split())
        yield "title", norm("title")
        for citation in row["references"].splitlines():
            if citation.strip():
                yield "citation", " ".join(citation.casefold().split())
        ship, date = norm("ship_name"), norm("start_date")
        if ship and date:
            yield "ship", ship, date[:4]
        if date and norm("route"):
            for person in ("captain", "master"):
                if norm(person):
                    yield "passage", date, norm("route"), norm(person)

    # Support-only evidence needs a link, even if no match was found by name.
    included = {i for entry in decisions.values() if entry["decision"] == "include"
                for i in entry["row_numbers"]}
    matches = {str(i): {"support only"} for i in range(1, len(rows) + 1) if i not in included}
    index = {}
    for i, row in enumerate(rows, 1):
        for key in keys(row):
            for earlier in index.setdefault(key, []):
                matches.setdefault(str(i), set()).add(f"draft {earlier}")
            index[key].append(i)
    if rows:
        for record in db._connection.execute(
            'SELECT id, title, "references", ship_name, start_date, route, captain, master FROM voyages'
        ):
            for key in keys(dict(record)):
                for i in index.get(key, []):
                    matches.setdefault(str(i), set()).add(f"id {record['id']}")
    return {i: sorted(values) for i, values in matches.items()}


def _pilot_usage(saved, config):
    """Give the coordinator an output-based starting point, never a quality score."""
    turns = saved["turns"]
    first = turns[0]["response"].get("usage") or {}
    targets = config["pilot_size"]
    limit = saved["max_output_tokens"]
    chars = len(turns[0]["prompt"])
    outputs = [(turn["response"].get("usage") or {}).get("output_tokens") for turn in turns]
    # Each correction returns the whole batch again. Size for the largest reply.
    peak = max(outputs) if all(type(n) is int and n > 0 for n in outputs) else None
    estimate = None
    if peak:
        estimate = min(config["unprepared"], config["max_chars"] * targets // chars,
                       int(0.75 * limit * targets / peak))
    return {"targets": targets, "packet_chars": chars, "first_input_tokens": first.get("input_tokens"),
            "first_output_tokens": first.get("output_tokens"), "follow_ups": len(turns) - 1,
            "peak_output_tokens": peak, "output_limit": limit,
            "estimated_size": estimate or None}


def _summary(directory, session, config):
    rows, decisions, reply, status = _drafts(directory, session, config)
    with VoyageDB(config["database"]) as db:
        matches = _matches(db, rows, decisions)
    _write(directory / "matches.json", matches)
    patches = reply["patches"] if _ingestion_mode(config) == "structured" else []
    flags = [{"target": key, "reason": entry["reason"][:120]} for key, entry in decisions.items()
             if entry["decision"] in ("exclude", "uncertain")]
    summary = {
        "targets": len(decisions), "rows": len(rows),
        "decisions": Counter(e["decision"] for e in decisions.values()),
        "patch_count": len(patches),
        "changed_fields": Counter(k for p in patches for k in p["changes"]),
        "patches": [{"target": p["source_locator"],
                     "changes": {k: v[:80] if v else v for k, v in p["changes"].items()}}
                    for p in patches[:10]],
        "possible_duplicates": {i: ids[:5] for i, ids in list(matches.items())[:10]},
        "flagged_drafts": len(matches), "exceptions": flags[:10],
        "general_issues": [issue[:200] for issue in reply["general_issues"][:10]],
        "calls": status["turns"], "usage": status["totals"],
    }
    if "pilot" in status:
        summary["pilot"] = status["pilot"]
    _write(directory / "summary.json", summary)
    return summary


def _backup_ids(catalogue, backup):
    _require(not backup.samefile(catalogue), "source backup cannot be the catalogue")
    with closing(sqlite3.connect(backup.resolve().as_uri() + "?mode=ro", uri=True)) as old:
        return {row[0] for row in old.execute("SELECT id FROM voyages")}


def _backup(catalogue, backup, ids):
    """Copy current full rows for this source only; publish after comparison."""
    if backup.exists():
        ids.update(_backup_ids(catalogue, backup))
    with tempfile.TemporaryDirectory(dir=backup.parent) as tmp:
        candidate = VoyageDB.initialize(Path(tmp) / "ingest.sqlite")
        with closing(sqlite3.connect(candidate, uri=True)) as copy:
            copy.execute("ATTACH DATABASE ? AS catalogue", (catalogue.as_uri() + "?mode=ro",))
            with copy:
                copy.executemany("INSERT INTO main.voyages SELECT * FROM catalogue.voyages WHERE id=?",
                                 ((i,) for i in sorted(ids)))
            actual = {row[0] for row in copy.execute("SELECT id FROM main.voyages")}
            mismatch = copy.execute("SELECT * FROM main.voyages EXCEPT SELECT * FROM catalogue.voyages "
                                    "WHERE id IN (SELECT id FROM main.voyages) LIMIT 1")
            _require(actual == ids and mismatch.fetchone() is None, "backup verification failed")
        candidate.replace(backup)
    return {"rows": len(ids), "verified": datetime.now().astimezone().isoformat(timespec="seconds")}


def link_sources(catalogue, sources):
    """Add links from selected cumulative backups, then refresh those backups."""
    links = {}
    backups = {}
    with ExitStack() as stack:
        db = stack.enter_context(VoyageDB(catalogue))
        for name in sorted(set(sources)):
            _source_dirs([name])
            path = Path("sources", name, "ingest.sqlite")
            _require(path.is_file(), f"missing backup: {path}")
            stack.enter_context(agents._locked(path))
            for voyage_id in _backup_ids(db.path, path):
                links.setdefault(voyage_id, []).append(name)
            backups[name] = path
        updated = 0
        with db.transaction():
            for voyage_id, names in links.items():
                row = db.get(voyage_id)
                _require(row is not None, f"backup ID {voyage_id} missing from catalogue")
                dirs = _source_dirs((row["source_dirs"] or "").splitlines() + names)
                if dirs != row["source_dirs"]:
                    db.set(voyage_id, {"source_dirs": dirs})
                    updated += 1
        verified = {name: _backup(db.path, path, set()) for name, path in backups.items()}
    return {"linked": len(links), "updated": updated, "backups": verified}


def _import(db, rows, decisions, resolutions):
    matches = _matches(db, rows, decisions)
    _require(isinstance(resolutions, dict), "expected decisions keyed by draft number")
    missing = matches.keys() - resolutions.keys()
    _require(not missing, f"resolve possible duplicates for drafts {sorted(missing)[:10]}")
    _require(set(resolutions) <= {str(i) for i in range(1, len(rows) + 1)}, "unknown draft number")
    ids, before, held = {}, {}, {}
    for i, row in enumerate(rows, 1):
        choice = resolutions.get(str(i), "new")
        if choice == "new":
            saved = db.create(row)
            before[saved["id"]] = None
        elif isinstance(choice, dict) and set(choice) == {"hold"} and _text(choice["hold"]):
            held[i] = choice["hold"]
            continue
        else:
            _require(isinstance(choice, dict) and set(choice) in ({"id"}, {"same_as"}),
                     f"invalid resolution for draft {i}")
            if "same_as" in choice:
                _require(type(choice["same_as"]) is int and choice["same_as"] in ids,
                         "same_as must name an earlier accepted draft")
                existing = db.get(ids[choice["same_as"]])
            else:
                existing = db.get(choice["id"])
                _require(existing is not None, "no such catalogue ID")
            before.setdefault(existing["id"], existing)
            # Add new evidence without replacing earlier facts or clearing fields.
            changes = {k: v for k, v in row.items() if v and existing[k] is None}
            for field in ("references", "source_dirs"):
                lines = (existing[field] or "").splitlines()
                added = [line for line in row[field].splitlines() if line and line not in lines]
                if added:
                    changes[field] = "\n".join(lines + added)
            saved = db.set(existing["id"], changes) if changes else existing
        ids[i] = saved["id"]
    for entry in decisions.values():
        numbers = entry["row_numbers"]
        entry["voyage_ids"] = sorted({ids[i] for i in numbers if i in ids})
        reasons = [held[i] for i in numbers if i in held]
        if reasons:
            entry.update(decision="uncertain", reason=" / ".join(reasons))
        elif numbers and all(resolutions.get(str(i), "new") != "new" for i in numbers):
            entry["decision"] = "support"
    return {"decisions": decisions, "resolutions": resolutions, "before": list(before.values()),
            "saved": [db.get(i) for i in before]}


def _accept(args, directory, session, config):
    catalogue = Path(config["database"])
    backup = directory.parents[2] / "ingest.sqlite"
    receipt = directory / "accepted.json"
    _require(not backup.exists() or not backup.samefile(catalogue), "catalogue is the source backup")
    with agents._locked(backup), VoyageDB(catalogue) as db:
        if receipt.exists():
            result = _read(receipt)
            _require(not args.resolve, "already accepted; cannot replace decisions")
        else:
            rows, decisions, _, status = _drafts(directory, session, config)
            resolutions = _read(args.resolve) if args.resolve else {}
            with db.transaction():
                result = _import(db, rows, decisions, resolutions)
                result.update(usage=status["totals"], calls=status["turns"])
                if "pilot" in status:
                    result["pilot"] = status["pilot"]
                # Publish the allocated IDs before commit so a lost checkpoint
                # can never cause another create on resume.
                _write(receipt, result)

        if "backup" not in result:
            with db.transaction():
                for old, row in zip(result["before"], result["saved"]):
                    current = db.get(row["id"])
                    if current != row:
                        _require(current == old, "catalogue changed during recovery; reconcile saved IDs")
                        db.set(row["id"], row)
                    _require(db.get(row["id"]) == row, "saved row mismatch")
            before = result.pop("before")
            ids = {row["id"] for row in result.pop("saved")}
            result.update(created=before.count(None), supported=len(ids) - before.count(None))
            result["backup"] = _backup(catalogue, backup, ids)
            if "inventory" in config:
                path = Path(config["inventory"])
                inventory = _read(path)
                for account in inventory["accounts"]:
                    entry = result["decisions"].get(account["section"])
                    if entry:
                        linked = set(account.get("voyage_ids", [])) | set(entry["voyage_ids"])
                        account.update(status="done", decision=entry["decision"], voyage_ids=sorted(linked))
                        if entry.get("reason") and entry["reason"] not in account.get("notes", ""):
                            account["notes"] = (account.get("notes", "") + "\n" + entry["reason"]).strip()
                _write(path, inventory)
            _write(receipt, result)
    return {"created": result["created"], "supported": result["supported"],
            "backup": result["backup"], "receipt": str(receipt)}


def _progress(work, sessions, config):
    calls, usage, counts = 0, Counter(), Counter()
    unfinished = []
    resume, pilot = None, None
    for number in range(1, config["batches"] + 1):
        session = sessions / f"{number}.json"
        receipt = work / str(number) / "accepted.json"
        result = _read(receipt) if receipt.exists() else {}
        if "backup" in result:
            counts.update(item["decision"] for item in result["decisions"].values())
            if number == 1:
                pilot = result.get("pilot")
        else:
            unfinished.append(number)
            if resume is None:
                resume = "accept" if receipt.exists() else "batch"
        if result:
            totals = result["usage"]
            calls += result["calls"]
        elif session.exists():
            status = agents.status(session)
            calls += status["turns"]
            totals = status["totals"]
        else:
            continue
        for key in ("input_tokens", "output_tokens", "cached_tokens", "cache_write_tokens"):
            value = totals[key]
            usage[key] = None if value is None or usage[key] is None else usage[key] + value
    unprepared = config.get("unprepared", 0)
    progress = {"batches": config["batches"], "remaining": None if unprepared else len(unfinished),
                "unprepared": unprepared, "next": unfinished[0] if unfinished else None,
                "resume": resume, "decisions": counts, "targets": config["targets"],
                "calls": calls, "usage": usage}
    if unprepared and not unfinished:
        progress["resume"] = "prepare --remaining --size N"
        progress["pilot"] = pilot
    return progress


def execute(args, narrative_targets):
    if args.command == "prepare":
        return prepare(args, narrative_targets)
    work, sessions = _paths(args.run)
    config = _read(work / "run.json")
    if args.command == "progress":
        return _progress(work, sessions, config)
    _require(args.number <= config["batches"], "unknown batch number")
    directory = work / str(args.number)
    session = sessions / f"{args.number}.json"
    with agents._locked(directory / "batch"):
        if args.command == "accept":
            return _accept(args, directory, session, config)
        _require(not (directory / "accepted.json").exists(), "already accepted; see progress or resume accept")
        result = _turn(args, directory / "packet.json", session, config)
        if result and (result.get("dry_run") or result.get("error")):
            return result
        return _summary(directory, session, config)


def add_commands(commands):
    prepare = commands.add_parser("prepare", help="Prepare the pilot, then size the remaining batches.")
    inputs = prepare.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--structured", type=Path, help="Mapped JSON, or raw CSV/TSV/JSON with --map.")
    inputs.add_argument("--narrative", type=Path, help="Working account inventory with located sections.")
    inputs.add_argument("--remaining", action="store_true", help="Prepare the rest after pilot acceptance.")
    prepare.add_argument("--map", type=Path, help="JSON column mapping for a structured source.")
    prepare.add_argument("--size", type=_positive,
                         help="Maximum targets. Defaults to 10 structured or 1 narrative for the pilot. "
                              "Required with --remaining.")
    prepare.add_argument("--max-chars", type=_positive, help="Packet limit (default 40000, then inherited).")
    prepare.add_argument("--db", type=Path, help="Catalogue for this run (set when preparing the pilot).")
    batch = commands.add_parser("batch", help="Preview, send once, or summarize an existing response.")
    batch.add_argument("--send", action="store_true", help="Make one paid interpreter call.")
    batch.add_argument("--guidance", type=Path, help="Short source rules for this batch.")
    batch.add_argument("--model", default="gpt-6.2-sol")
    batch.add_argument("--max-output-tokens", type=_positive, default=8192)
    batch.add_argument("--retry", action="store_true", help="Retry a session with no saved response.")
    accept = commands.add_parser("accept", help="Import a reviewed batch and verify the source backup.")
    accept.add_argument("--resolve", type=Path, help="Explicit decisions by draft number.")
    progress = commands.add_parser("progress", help="Report usage, decisions and next unfinished batch.")
    for command in (prepare, batch, accept, progress):
        command.add_argument("run", metavar="SOURCE/RUN")
    for command in (batch, accept):
        command.add_argument("number", type=_positive, help="Batch number, starting at 1.")
