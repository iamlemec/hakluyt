"""Explore voyages and draft gazetteer edits locally, or run research batches."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
import csv
import io
import math
from pathlib import Path
import random
import re
import sys
import tempfile

from . import agents, columnar, gazetteer_local, gazetteer_review as review, gazetteer_workers as workers, geography as geo
from .batches import _read, _require, _text, _write
from .extract import _digest, _json
from .sources import _positive, _save


ROOT = columnar.PLACES.parent
DEFAULT_DB = Path("build/hakluyt/voyages.duckdb")


def run_path(name):
    _require(re.fullmatch(r"[A-Za-z0-9_-]+", name), "invalid run name")
    return ROOT / "runs" / name


def _rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _description(place):
    """Give workers the opening description without the full citation history."""
    return place["notes"].partition(". ")[0].rstrip(".")[:160] or place["place_type"]


def _evidence(path, verify=False, *, refine=False):
    """Keep each exact label together. Long voyage evidence is available on demand."""
    try:
        import duckdb
    except ImportError:
        raise ValueError("install the extract extra to read DuckDB") from None
    try:
        with closing(duckdb.connect(str(path), read_only=True)) as db:
            result = db.execute('''SELECT voyage_id, title, source_dirs, start_text, end_text,
                                   notes, outcome, inclusion_note, "references" FROM voyages ORDER BY voyage_id''')
            fields = [d[0] for d in result.description]
            voyages = {row[0]: dict(zip(fields, row), id=row[0], calls=[]) for row in result.fetchall()}
            calls = db.execute("""SELECT voyage_id, call_no, label, place_id, match_status, suggestion
                                  FROM calls ORDER BY voyage_id, call_no""").fetchall()
            if refine:
                built = db.execute("SELECT " + ", ".join(columnar.PLACE_FIELDS.split()) + " FROM places")
                built_places = set(built.fetchall())
                for vid, expedition in db.execute("SELECT voyage_id, expedition FROM voyages").fetchall():
                    voyages[vid].update(expedition=expedition, place_ids=[])
    except duckdb.Error as error:
        raise ValueError(f"cannot read map extract {path}: {error}") from None
    for vid, n, label, pid, *_ in calls:
        route = voyages[vid]["calls"]
        _require(n == len(route) + 1, f"invalid call sequence for voyage {vid}")
        route.append(label)
        if refine:
            voyages[vid]["place_ids"].append(pid)
    verify = verify or refine
    if verify:
        places, aliases = columnar.gazetteer(ROOT / "places.csv", voyages.values())
        if refine:
            _require(built_places == set(places.values()), "stale places, rebuild before refining")
    groups = defaultdict(list)
    for vid, n, label, pid, status, suggestion in calls:
        v = voyages[vid]
        if verify:
            specific = aliases.get((f"{vid}.{n}", label))
            matches = {aliases[s, label] for s in v["source_dirs"] if (s, label) in aliases}
            expected = specific or (matches.pop() if status != "ambiguous" and len(matches) == 1 else None)
            _require(expected == pid, f"stale place match at {vid}.{n}, rebuild before preparing a new run")
        if pid is not None and (not refine or places[pid][4] is not None):
            continue
        call = dict(call=f"{vid}.{n}", title=v["title"], sources=v["source_dirs"],
                    before=v["calls"][max(0, n-2):n-1], after=v["calls"][n:n+1])
        if status == "ambiguous":
            call["ambiguous"] = True
        if suggestion:
            call["suggestion"] = suggestion
        if refine:
            call["previous_id"] = pid
        groups[label].append(call)
    labels = sorted(groups, key=lambda label: (-len(groups[label]), label))
    return voyages, [dict(label=label, calls=groups[label]) for label in labels]


def _packets(targets, size, limit):
    group = []
    for target in targets:
        if group and (len(group) == size or len(_json({"targets": group + [target]})) > limit):
            yield {"targets": group}
            group = []
        group.append(target)
        _require(len(_json({"targets": group})) <= limit,
                 f"batch limit too small for all calls for {target['label']}")
    if group:
        yield {"targets": group}


def _refinements(inventory, voyages, targets, places, controls, excluded, size, seed, full):
    """Draw calls before grouping by expedition. Other vessels are evidence only."""
    eligible = {c["call"]: (t["label"], c) for t in targets for c in t["calls"] if c.get("previous_id")}
    ids = {p["place_id"]: p for p in places}
    pool, checks, seen = [], [], set()
    for r in _rows(inventory):
        if r["reason"] not in {"Region or coast", "Island or island group", "Waterway or corridor"}:
            continue
        pair = int(r["voyage_id"]), int(r["call_no"])
        key = f"{pair[0]}.{pair[1]}"
        label, c = eligible.get(key, (None, None))
        _require(c and pair not in seen and label == r["label"] and c["previous_id"] == r["place_id"],
                 f"duplicate or stale broad call {key}")
        seen.add(pair)
        if key not in excluded:
            (checks if r["place_id"] in controls else pool).append(pair)
    _require({voyages[v]["place_ids"][n-1] for v, n in checks} == set(controls), "missing control place")
    if full:
        size = len(pool)
    _require(0 < size <= len(pool), f"{len(pool)} eligible calls, use --all or a smaller --size")
    sample = random.Random(seed).sample(sorted(pool), size)
    fleets = defaultdict(list)
    for v in voyages.values():
        if v["expedition"]:
            fleets[v["expedition"]].append(v)

    def grouped(pairs, cohort):
        groups = defaultdict(list)
        for vid, n in sorted(pairs):
            v = voyages[vid]
            label, c = eligible[f"{vid}.{n}"]
            old = ids[c["previous_id"]]
            c = dict(c, row=1, previous_name=old["place_name"], feature=_description(old),
                     expedition=v["expedition"], references=v["references"])
            if v["expedition"]:
                c["companions"] = [
                    dict(voyage_id=w["id"], title=w["title"], route=w["calls"])
                    for w in fleets[v["expedition"]] if w["id"] != vid
                ][:5]
            groups[v["expedition"] or vid].append(dict(label=label, calls=[c]))
        for packet in _packets([t for group in groups.values() for t in group], 5, 55000):
            packet["cohort"] = cohort
            yield packet

    packets = [*grouped(checks, "control"), *grouped(sample, "random")]
    return packets, dict(inventory=str(inventory), controls=controls, control_calls=len(checks),
                         random_calls=size, random_pool=len(pool))


def prepare(root, db, exclude, size, seed, *, full=False, refine=None, controls=()):
    _require(not root.exists(), "choose a fresh run")
    _require(refine or not controls, "--control requires --refine")
    voyages, targets = _evidence(db, verify=True, refine=bool(refine))
    digest = _digest([voyages, targets])
    aliases = _rows(ROOT / "aliases.csv")
    reviewed = _rows(ROOT / "places.csv")
    # A full run includes unmatched uses of known spellings. Refinements are scoped to calls.
    seen = set() if full or refine else {r["label"] for r in aliases}
    for name in exclude:
        paths = list(run_path(name).glob("*/packet.json"))
        _require(paths, f"no packets in {name}")
        for path in paths:
            for t in _read(path)["targets"]:
                if refine:
                    seen.update(c["call"] for c in t["calls"])
                else:
                    seen.add(t["label"])
    if refine:
        packets, detail = _refinements(refine, voyages, targets, reviewed, controls, seen, size, seed, full)
        sample = [t for p in packets for t in p["targets"]]
        pool_size = detail["random_pool"]
    else:
        pool = sorted((t for t in targets if t["label"] not in seen
                       and all(any(s.startswith("hakluyt_vol") for s in c["sources"]) for c in t["calls"])),
                      key=lambda t: t["label"])
        pool_size = len(pool)
        if full:
            size = pool_size
        _require(0 < size <= pool_size, f"{pool_size} eligible labels, use --all or a smaller --size")
        sample = random.Random(seed).sample(pool, size)
        for target in sample:
            for n, call in enumerate(target["calls"], 1):
                call["row"] = n
                if len(call["sources"]) > 1:
                    v = voyages[int(call["call"].split(".")[0])]
                    call["references"] = v["references"]
        packets = list(_packets(sample, 5, 60000))
    for i, packet in enumerate(packets, 1):
        terms = set()
        for k, target in enumerate(packet["targets"], 1):
            target["target"] = k
            terms.update(geo.fold(x) for x in re.split(r"[,();]", target["label"]) if x.strip())
            if refine:
                terms.add(geo.fold(target["calls"][0]["previous_name"]))
        matching = {a["place_id"] for a in aliases if geo.fold(a["label"]) in terms}
        packet["reviewed"] = [dict(place_id=p["place_id"], name=p["place_name"], country=p["country"],
                                   place_type=p["place_type"], feature=_description(p))
                              for p in reviewed if geo.fold(p["place_name"]) in terms or p["place_id"] in matching
                              or (refine and geo.base(geo.fold(p["place_name"])) in terms)]
        _save(root / str(i) / "packet.json", _json(packet))
    config = dict(db=str(db.resolve()), digest=digest, seed=seed, excluded=exclude,
                  pool=pool_size, size=len({t["label"] for t in sample}), full=full,
                  reviewed=_digest([reviewed, aliases]),
                  calls=sum(len(t["calls"]) for t in sample), packets=[_digest(p) for p in packets])
    if refine:
        config["refinement"] = detail
    _write(root / "run.json", config)
    return config


def check(packet, groups):
    targets = {t["target"]: t for t in packet["targets"]}
    remaining = {(k, c["row"]) for k, t in targets.items() for c in t["calls"]}
    for p in groups:
        k = p["target"]
        if "place_type" in p:
            _require(p["place_type"] in (("point", "area") if p["name"] else ("",)), "invalid place type")
        if p.get("place_id"):
            _require(p["name"] and any(p["place_id"] == r["place_id"] for r in packet.get("reviewed", [])),
                     "unknown reviewed place")
        _require(type(k) is int and k in targets and isinstance(p["rows"], list), "invalid target")
        if "cohort" in packet:
            prior = targets[k]["calls"][0]
            _require(p.get("call") == prior["call"] and p["rows"] == [1], "refinement refers to a different call")
            _require(p.get("place_id") != prior["previous_id"], "repeated original place as refinement")
        _require(all(isinstance(p[f], str) for f in ("name", "country", "feature", "evidence", "url"))
                 and p["evidence"].strip() and isinstance(p["queries"], list)
                 and all(isinstance(x, str) for x in p["queries"]), "missing evidence")
        for n in p["rows"] or range(1, len(targets[k]["calls"]) + 1):
            _require(type(n) is int and (k,n) in remaining, f"unknown or repeated row {k}.{n}")
            remaining.remove((k,n))
    _require(not remaining, f"missing decisions for {sorted(remaining)[:4]}")


def _retentions(items):
    """No geographic selection is needed when every proposal keeps its original area."""
    if all(not x["proposal"]["name"] for x in items):
        return {"choices": [dict(group=x["group"], supported=False, record=0, point=False,
                                 why="Retain original area.") for x in items]}


def run_batch(root, n, args, voyages, audits):
    directory = root / str(n)
    path = directory / "session.json"
    if args.command == "research":
        packet = _read(directory / "packet.json")
        if args.correction:
            _require(not (directory / "candidates.json").exists(), "reading already ranked")
    elif args.command == "select":
        items = _read(directory / "candidates.json")
        if "cohort" in _read(directory / "packet.json") and (unchanged := _retentions(items)):
            _require(not args.retry and not args.correction, "no selector session for unchanged calls")
            _write(directory / "choices.json", unchanged)
            return dict(retained=len(items), network_called=False)
        packet = review.selection_input(items)
        path = directory / "selection.json"
        if args.correction:
            _require(not (root / "audit").exists(), "audit already started")
        if not path.exists():
            _save(directory / "selection-input.json", _json(packet))
    else:
        directory = root / "audit" / str(n)
        path = directory / "session.json"
        keys, items, packet = audits[n-1]
        if not path.exists():
            _save(directory / "packet.json", _json(packet))
            _write(directory / "keys.json", keys)
    ids = {int(c["call"].split(".")[0]) for t in packet.get("targets", []) for c in t["calls"]}
    ids.update(w["voyage_id"] for t in packet.get("targets", []) for c in t["calls"]
               for w in c.get("companions", []))
    saved = workers.request(path, _json(packet), {i: voyages[i] for i in ids}, args,
                            refine=bool(packet.get("cohort")))
    if saved.get("dry_run"):
        return saved
    answer = workers.answer_from(saved["turns"][-1]["response"])
    if args.command == "research":
        check(packet, answer["groups"])
        _write(directory / "proposals.json", answer)
        return dict(groups=len(answer["groups"]), responses=len(saved["turns"]))
    picks = review.selections(items, answer)
    _write(directory / "choices.json", answer)
    return dict(named=sum(c["named"] for c in picks.values()), mapped=sum(c["point"] for c in picks.values()))


def run_many(numbers, work, concurrency):
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        jobs = {pool.submit(work, n): n for n in dict.fromkeys(numbers)}
        failures = 0
        failed = False
        for job in as_completed(jobs):
            if job.cancelled():
                continue
            n = jobs[job]
            if job.exception():
                failed = True
                print(n, "error", str(job.exception())[:200], file=sys.stderr, flush=True)
                if str(job.exception()).startswith("API "):
                    failures += 1
                    if failures == 3:
                        print("Repeated API errors. Stopping unstarted batches.", flush=True)
                        for later in jobs:
                            later.cancel()
            else:
                failures = 0
                print(_json(dict(batch=n, **job.result())), flush=True)
    _require(not failed, "one or more batches failed")


def _reviewed_tables(config, replay=None):
    """Allow only identical rows from an interrupted acceptance to be present."""
    tables = []
    for table, key in (("places", "place_id"), ("aliases", "scope")):
        done = {r[key]: r for r in replay[table]} if replay else {}
        tables.append([r for r in _rows(ROOT / (table + ".csv")) if done.get(r[key]) != r])
    _require(_digest(tables) == config["reviewed"], "reviewed gazetteer changed")
    return tables


def shortlist(root, config, numbers):
    import duckdb

    places, aliases = _reviewed_tables(config)
    with duckdb.connect(config["db"], read_only=True) as db:
        rows = db.execute("""SELECT voyage_id, call_no, place_id
                             FROM calls WHERE place_id IS NOT NULL""").fetchall()
    names = defaultdict(set)
    points = {}
    for r in places:
        names[r["place_id"]].add(geo.fold(r["place_name"]))
        points[r["place_id"]] = geo.coords(r)
    for a in aliases:
        names[a["place_id"]].add(geo.fold(a["label"]))
    points = {(v, n): points[k] for v, n, k in rows if points[k]}
    items, batches = {}, defaultdict(list)
    for i in numbers:
        d = root / str(i)
        if (d / "candidates.json").exists():
            continue
        packet = _read(d / "packet.json")
        answer = _read(d / "proposals.json")
        proposals = answer["groups"]
        session = confirm_research(d, config, packet, answer)
        urls = workers.sources(session)
        for j, p in enumerate(proposals, 1):
            target = packet["targets"][p["target"]-1]
            anchors = set()
            for c in target["calls"]:
                if p["rows"] and c["row"] not in p["rows"]:
                    continue
                v, n = map(int, c["call"].split("."))
                anchors.update(points[v,k] for k in (n-1,n+1) if (v,k) in points)
            url = p["url"]
            if url and url not in urls:
                pages = [s for s in urls if s and re.fullmatch(re.escape(url)+r"#page=\d+", s)]
                url = pages[0] if len(pages)==1 else ""
            item = dict(group=j, label=target["label"], proposal=p, source=url, anchors=sorted(anchors))
            if config.get("refinement"):
                item["previous_id"] = target["calls"][0]["previous_id"]
            items[i,j] = item
            batches[i].append(item)
    if not items:
        return {"ranked": 0}
    ref = ROOT / "reference"
    shore = geo.Shore(ref / "ne_10m_coastline.geojson")
    records = geo.lookup(ref, {k: x for k,x in items.items() if not x["proposal"].get("place_id")}, shore)
    for k, item in items.items():
        # A spelling or reference match only offers a reviewed place for confirmation.
        p = item["proposal"]
        words = {s for s,w in geo.terms(p,item["label"]).items() if w == 3}
        urls = {r["url"] for r in records.get(k, [])}
        known = []
        for r in places:
            pid = r["place_id"]
            if pid == item.get("previous_id"):
                continue
            if p.get("place_id") == pid or words & names[pid] or urls.intersection(r["location_source"].split(" | ")):
                pos = geo.coords(r)
                near = min((geo.distance(pos,a) for a in item["anchors"]), default=None) if pos else None
                known.append(dict(place_id=pid, name=r["place_name"], country=r["country"],
                                  place_type=r["place_type"], feature=_description(r), matched="reviewed",
                                  latitude=r["latitude"], longitude=r["longitude"], coast_km=shore.km(pos),
                                  neighbour_km=round(near) if near is not None else None))
        item["records"] = known + records.get(k, [])
    for i, batch in batches.items():
        _write(root / str(i) / "candidates.json", batch)
    return {"ranked": len(items)}


def first_choices(root, config):
    groups = {}
    for i in range(1, len(config["packets"])+1):
        d = root / str(i)
        items = _read(d / "candidates.json")
        answer = _read(d / "choices.json")
        if config.get("refinement") and (unchanged := _retentions(items)):
            _require(answer == unchanged, "changed retention decisions")
        else:
            workers.confirmed(d / "selection.json", _json(review.selection_input(items)), answer)
        picks = review.selections(items, answer)
        for x in items:
            groups[i,x["group"]] = (x, picks[x["group"]])
    return groups


def geographic_checks(config, groups):
    flags = review.quality(groups)
    if config.get("full"):
        for key, (_, pick) in groups.items():
            r = pick["record"]
            if (pick["point"] and r["feature"].upper() in {"ISL", "ISLAND"}
                    and (r.get("coast_km") or 0) > 25):
                flags[key].append("island point over 25 km from modern coast")
    return flags


def audit_packets(root, config, groups):
    flags = geographic_checks(config, groups)
    readings = Counter((i, item["proposal"]["target"]) for (i, _), (item, _) in groups.items())
    keys = []
    for key, (item, pick) in groups.items():
        p = item["proposal"]
        if p["name"]:
            target = _read(root / str(key[0]) / "packet.json")["targets"][p["target"]-1]
            flags[key].extend(review.recheck_reasons(target, item))
            if config.get("refinement"):
                flags[key].append("verify narrower location for this call against its original area")
            if config.get("full") and readings[key[0], p["target"]] > 1:
                flags[key].append("different readings")
            if config.get("full") and len(p["rows"] or target["calls"]) >= 15:
                flags[key].append("check that one reading fits 15 or more calls")
        if flags[key]:
            keys.append(key)
    keys.sort(key=lambda k: (geo.fold(groups[k][0]["proposal"]["name"]), k))
    warnings = [dict(batch=i, group=j, issues=flags[i,j]) for i, j in keys]
    packets = []
    for start in range(0,len(keys),5):
        subset = keys[start:start+5]
        items, targets = [], []
        for n, key in enumerate(subset,1):
            item, pick = groups[key]
            p = item["proposal"]
            target = _read(root / str(key[0]) / "packet.json")["targets"][p["target"]-1]
            calls = [c for c in target["calls"] if not p["rows"] or c["row"] in p["rows"]]
            targets.append(dict(target=n, label=target["label"], calls=calls))
            items.append(dict(item,group=n))
        packet = dict(targets=targets, **review.selection_input(items))
        for row, key in zip(packet["groups"],subset):
            item, pick = groups[key]
            row.update(issues=flags[key], prior_reason=pick["reason"],
                       prior_record=item["records"].index(pick["record"])+1 if pick["record"] else 0)
        packets.append((subset, items, packet))
    return packets, warnings


def _draft(packet, reply, saved, *, local_records=(), name_sources=None, known_places=None):
    """Validate research. Only Python may supply local records and name-only catalogue citations."""
    _require(set(reply) == {"places", "decisions"}
             and isinstance(reply["places"], list) and isinstance(reply["decisions"], list), "invalid reply")
    calls = {c["call"]: t["label"] for t in packet["targets"] for c in t["calls"]}
    urls = workers.sources(saved)
    records = {r["url"]: r for r in local_records}
    if known_places is None:
        known_places = _rows(ROOT / "places.csv")
    existing = {r["place_id"]: r for r in known_places}
    places, aliases, deferred = {}, [], []
    for p in reply["places"]:
        _require(isinstance(p, dict) and set(p) == {"place_id", "place_name", "country", "feature",
                 "place_type", "location_source", "point", "notes"}, "invalid place fields")
        pid, url = p["place_id"], p["location_source"]
        catalogue_name = not p["point"] and (name_sources or {}).get(pid) == url
        _require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pid) and pid not in places
                 and all(isinstance(v, str) for k, v in p.items() if k != "point")
                 and _text(p["place_name"]) and _text(p["feature"]) and _text(p["notes"])
                 and p["place_type"] in ("area", "point") and type(p["point"]) is bool
                 and _text(url) and (url in records or url in urls or catalogue_name),
                 f"invalid or uncited place {pid}")
        lat = lon = ""
        if p["point"]:
            record = records.get(url, {})
            lat, lon = record.get("latitude"), record.get("longitude")
            _require(all(type(n) in (int, float) and math.isfinite(n) for n in (lat, lon))
                     and -90 <= lat <= 90 and -180 <= lon <= 180, f"no verified coordinates for {pid}")
            if p["place_type"] == "point" and review.point_allowed(record):
                lat, lon = str(lat), str(lon)
            else:
                lat = lon = ""
        row = {k: v for k, v in p.items() if k not in ("point", "feature")}
        feature = p["feature"].strip().rstrip(".")
        row["notes"] = feature[:1].upper() + feature[1:] + ". " + p["notes"]
        if p["point"] and not lat:
            row["notes"] += " Geographic record retained for the name only. Its centre cannot locate this call."
        row.update(longitude=lon, latitude=lat)
        _require(pid not in existing or row == existing[pid], f"place ID conflict: {pid}")
        for old in (existing | places).values():
            _require(pid == old["place_id"] or not (url in records and url in old["location_source"].split(" | ")
                     and (geo.fold(old["place_name"]) == geo.fold(p["place_name"])
                          or geo.fold(_description(old)) == geo.fold(feature))),
                     f"check existing place {old['place_id']}")
        places[pid] = row
    used = set()
    for d in reply["decisions"]:
        _require(isinstance(d, dict) and set(d) == {"calls", "place_id", "identification_source", "notes"}
                 and isinstance(d["calls"], list) and d["calls"] and _text(d["notes"])
                 and _text(d["identification_source"]), "missing decision evidence")
        pid = d["place_id"]
        _require(pid is None or pid in places or pid in existing, f"unknown place {pid}")
        label = calls.get(d["calls"][0])
        for key in d["calls"]:
            _require(label and calls.pop(key, None) == label, f"unknown, repeated or mixed call {key}")
            row = dict(scope=key, label=label, place_id=pid,
                       identification_source=d["identification_source"], notes=d["notes"])
            (aliases if pid else deferred).append(row)
        used.add(pid)
    _require(not calls, f"missing decisions for {list(calls)[:5]}")
    _require(places.keys() <= used, "unused new place")
    for pid, source in (name_sources or {}).items():
        _require(any(a["place_id"] == pid and source == "voyage " + a["scope"] for a in aliases),
                 f"catalogue citation does not match an assigned call for {pid}")
    return dict(places=list(places.values()), aliases=aliases, deferred=deferred)


def _check_open(voyages, packet, allowed=()):
    _, aliases = columnar.gazetteer(ROOT / "places.csv", voyages.values())
    for t in packet["targets"]:
        for c in t["calls"]:
            key, label = c["call"], t["label"]
            broad = not c.get("ambiguous") and any((s, label) in aliases for s in c["sources"])
            _require(not broad and ((key, label) not in aliases or key in allowed),
                     f"{key} already covered, rebuild the extract")


def _append(path, rows, key):
    old = {r[key]: r for r in _rows(path) if key != "scope" or re.fullmatch(r"\d+\.\d+", r[key])}
    text = path.read_text(encoding="utf-8")
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=next(csv.reader([text.splitlines()[0]])), lineterminator="\n")
    for row in rows:
        if row[key] in old:
            _require(old[row[key]] == row, f"conflict at {row[key]}")
        else:
            writer.writerow(row)
    return text + ("" if text.endswith("\n") else "\n") + stream.getvalue()


def _publish(voyages, packet, draft):
    """Validate the combined pair first. Write places before aliases for crash-safe replay."""
    _check_open(voyages, packet, {a["scope"] for a in draft["aliases"]})
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        for table, key in [("places", "place_id"), ("aliases", "scope")]:
            name = table + ".csv"
            _save(Path(tmp, name), _append(ROOT / name, draft[table], key))
        columnar.gazetteer(Path(tmp, "places.csv"), voyages.values())
        for table in ("places", "aliases"):
            if draft[table]:
                name = table + ".csv"
                Path(tmp, name).replace(ROOT / name)


def confirm_research(directory, config, packet, proposed):
    """Keep locally cited readings of interrupted batches distinct from API replies."""
    check(packet, proposed["groups"])
    local = config.get("local_readings", {}).get(directory.name)
    if local is None:
        return workers.confirmed(directory / "session.json", _json(packet), proposed)
    _require(local["digest"] == _digest(proposed) and local["reason"] and
             _digest(packet) == config["packets"][int(directory.name)-1], "local reading changed")
    return {"turns": []}


def _place_id(name, used):
    base = re.sub("[^a-z0-9]+", "-", geo.fold(name)).strip("-") or "place"
    pid, n = base, 1
    while pid in used:
        n += 1
        pid = f"{base}-{n}"
    return pid


def finish(root, config, voyages, *, accept=False):
    """Reconstruct every decision from the saved readings and check the reviewed draft."""
    _require(not (accept and config.get("refinement")), "refinements replace existing matches, draft only")
    expected = _read(root / "checked.json") if accept else None
    known, _ = _reviewed_tables(config, expected)
    used = {p["place_id"] for p in known}
    targets = []
    groups = first_choices(root, config)
    packets, warnings = audit_packets(root, config, groups)
    first = groups.copy()
    audited, turns = {}, defaultdict(list)
    for n, (keys, items, packet) in enumerate(packets, 1):
        d = root / "audit" / str(n)
        answer = _read(d / "choices.json")
        session = workers.confirmed(d / "session.json", _json(packet), answer)
        urls = workers.sources(session)
        picks = review.selections(items, answer)
        links = {v["group"]: v.get("url","") for v in answer["choices"]}
        for j, key in enumerate(keys, 1):
            item, _ = groups[key]
            audited[key] = packet["groups"][j-1]["issues"]
            if links[j] and links[j] in urls:
                item = dict(item, source=links[j])
            groups[key] = item, picks[j]
        for i in {k[0] for k in keys}:
            turns[i].extend(session["turns"])
    remaining = geographic_checks(config, groups)
    places, identities, calls, rows = {}, {}, set(), []
    result = dict(aliases=[], deferred=[])
    for i in range(1, len(config["packets"])+1):
        d = root / str(i)
        packet = _read(d / "packet.json")
        proposed = _read(d / "proposals.json")
        targets.extend(packet["targets"])
        session = confirm_research(d, config, packet, proposed)
        original = _read(d / "candidates.json")
        _require([x["proposal"] for x in original] == proposed["groups"], "changed proposals")
        session["turns"].extend(turns[i])
        items = [groups[i,j][0] for j in range(1,len(original)+1)]
        choices = {x["group"]: groups[i,x["group"]][1] for x in items}
        reply, citations = review.decisions(packet, items, choices)
        records = {r["url"]: r for x in items for r in x["records"] if "url" in r}
        draft = _draft(packet, reply, session, local_records=records.values(), name_sources=citations,
                       known_places=known)
        features = {p["place_id"]: p["feature"] for p in reply["places"]}
        ids = {}
        for r in draft["places"]:
            # Reuse unambiguous geographic identities across packets. Keep text-only
            # proposals separate. A common name alone cannot establish identity.
            local = r["place_id"]
            role = geo.intent(features[local])
            record = records.get(r["location_source"])
            if role in {"port", "anchorage"} and record and record["feature"] in geo.WATER:
                role = "water"
            identity = (geo.fold(r["place_name"]), r["place_type"], r["country"], role,
                        r["location_source"], r["longitude"], r["latitude"])
            pid = _place_id(r["place_name"], used)
            if record:
                pid = identities.setdefault(identity, pid)
            used.add(pid)
            places.setdefault(pid, dict(r, place_id=pid))
            ids[local] = pid
        by_key = {}
        for field in ("aliases", "deferred"):
            for a in draft[field]:
                key = a["scope"]
                _require(key not in calls, f"duplicate call {key}")
                calls.add(key)
                pid = a["place_id"]
                by_key[key] = ids.get(pid, pid)
                result[field].append(dict(a,place_id=by_key[key]))
        for item in items:
            p, j = item["proposal"], item["group"]
            pick = choices[j]
            record = pick["record"]
            prior = first[i,j][1]
            changed = any(prior[k] != pick[k] for k in ("named","record","point"))
            target = packet["targets"][p["target"]-1]
            for c in target["calls"]:
                if p["rows"] and c["row"] not in p["rows"]:
                    continue
                key = c["call"]
                rows.append(dict(batch=i, group=j, label=item["label"], call=key, place_id=by_key[key],
                    name=p["name"] if pick["named"] else "", feature=p["feature"], country=p["country"],
                    selected=record.get("name"), kind=record.get("feature"), reviewed=record.get("place_id"),
                    url=record.get("url"), point=pick["point"], blocked=pick["blocked"],
                    lon=record["longitude"] if pick["point"] else None,
                    lat=record["latitude"] if pick["point"] else None,
                    coast_km=record.get("coast_km"), neighbour_km=record.get("neighbour_km"),
                    audit=" | ".join(audited.get((i,j),[])), changed=changed,
                    warnings=" | ".join(remaining[i,j]), citation=item["source"],
                    evidence=p["evidence"], reason=pick["reason"]))
                if config.get("refinement"):
                    _require(by_key[key] != c["previous_id"], f"unchanged place proposed at {key}")
                    rows[-1].update(cohort=packet["cohort"], previous_id=c["previous_id"],
                                    previous_name=c["previous_name"],
                                    result="map" if pick["point"] else "narrow" if pick["named"] else "retain")
    _require(len(calls) == config["calls"], "run call count changed")
    locations = {r["place_id"]: geo.coords(r) for r in known}
    _require(not locations.keys() & places.keys(), "new place ID already in use")
    locations.update({pid: geo.coords(r) for pid, r in places.items()})
    for r in rows:
        point = (float(r["lon"]), float(r["lat"])) if r["point"] else None
        _require(bool(r["place_id"]) == bool(r["name"]) and locations.get(r["place_id"]) == point,
                 f"place or coordinates changed at {r['call']}")
    draft = dict(result, places=list(places.values()))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    summary = dict(calls=len(rows), named=len(result["aliases"]), mapped=sum(r["point"] for r in rows),
                   places=len(places), deferred=len(result["deferred"]), reviewed=len(audited),
                   warnings=sum(bool(v) for v in remaining.values()), accepted=accept)
    if config.get("refinement"):
        # A declined proposal leaves the current identification intact.
        old = {r["call"]: r["previous_id"] for r in rows}
        draft["retained"] = [dict(a, place_id=old[a["scope"]]) for a in draft.pop("deferred")]
        summary["retained"] = summary.pop("deferred")
        summary["cohorts"] = {k: Counter(r["result"] for r in rows if r["cohort"] == k)
                              for k in ("random", "control")}
    if accept:
        _require(expected == draft and _read(root / "warnings.json") == warnings
                 and (root / "calls.csv").read_text(encoding="utf-8") == out.getvalue(),
                 "draft changed, finish and review again")
        _publish(voyages, {"targets": targets}, draft)
        _write(root / "accepted.json", summary)
    else:
        _write(root / "checked.json", draft)
        _save(root / "calls.csv", out.getvalue())
        _write(root / "warnings.json", warnings)
    return summary


def _usage(path, saved):
    status = agents.status(path, saved)
    actions = Counter()
    for turn in saved["turns"]:
        for item in turn["response"]["output"]:
            if item["type"] == "web_search_call":
                actions[(item.get("action") or {}).get("type", "unknown")] += 1
            if item["type"] == "function_call":
                actions[item["name"]] += 1
    return dict(model=saved["model"], responses=status["turns"], usage=status["totals"], tools=actions)


def progress(root, config):
    totals, tools = Counter(), Counter()
    responses, interrupted = 0, []
    first = "classify" if "places" in config else "research"
    for stage, pattern in [(first, "*/session.json"), ("select", "*/selection.json"),
                           ("audit", "audit/*/session.json")]:
        for path in sorted(root.glob(pattern)):
            saved = agents._load(path)
            if saved.get("pending"):
                interrupted.append(f"{stage} {root.name} {path.parent.name}")
            stats = _usage(path, saved)
            responses += stats["responses"]
            tools.update(stats["tools"])
            for k in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens"):
                value = stats["usage"][k]
                totals[k] = None if value is None or totals[k] is None else totals[k] + value
    if first == "classify":
        return dict(places=config["places"], batches=len(config["packets"]),
                    classified=len(list(root.glob("*/names.json"))), interrupted=interrupted,
                    responses=responses, usage=totals, tools=tools, finished=(root / "names.csv").exists())
    return dict(labels=config["size"], calls=config["calls"], batches=len(config["packets"]),
                researched=len(list(root.glob("*/proposals.json"))),
                ranked=len(list(root.glob("*/candidates.json"))),
                selected=len(list(root.glob("*/choices.json"))),
                audited=len(list(root.glob("audit/*/choices.json"))),
                interrupted=interrupted, responses=responses, usage=totals, tools=tools,
                finished=(root / "checked.json").exists(), accepted=(root / "accepted.json").exists())


def classify(root, args):
    """Classify named places without changing the evidence or fetching new geography."""
    places = _rows(ROOT / "places.csv")
    _require(places and len({p["place_id"] for p in places}) == len(places), "missing or duplicate places")
    counts = Counter(a["place_id"] for a in _rows(ROOT / "aliases.csv"))
    names = defaultdict(list)
    for p in places:
        names[geo.fold(p["place_name"])].append([p[k] for k in ("place_id", "place_name", "country", "place_type", "notes")])
    packets, batch = [], []
    # Start with the most frequently referenced names and keep namesakes together.
    for group in sorted(names.values(), key=lambda rows: -sum(counts[r[0]] for r in rows)):
        if batch and len(batch) + len(group) > 40:
            packets.append(batch)
            batch = []
        batch.extend(group)
    packets.append(batch)
    config = dict(places=len(places), packets=[_digest(p) for p in packets])
    path = root / "classification.json"
    if path.exists():
        _require(_read(path) == config, "place inputs changed, choose a fresh run")
    else:
        _require(not root.exists(), "choose a fresh run")
        _write(path, config)
    numbers = args.numbers or range(1, len(packets)+1)
    _require(all(1 <= n <= len(packets) for n in numbers), "invalid classification batch")
    if args.retry or args.correction:
        _require(len(args.numbers) == 1, "specify one batch for a retry or correction")

    def work(n):
        packet = packets[n-1]
        d = root / str(n)
        saved = workers.request(d / "session.json", _json(packet), {}, args)
        if saved.get("dry_run"):
            return saved
        answer = workers.answer_from(saved["turns"][-1]["response"])
        rows = answer["places"]
        _require([r[0] for r in rows] == [r[0] for r in packet], "changed, missing or reordered IDs")
        _require(all(isinstance(r, list) and len(r) == 3 and _text(r[1]) and r[1] == r[1].strip()
                     and len(r[1].splitlines()) == 1 and r[2] in ("area", "point") for r in rows),
                 "invalid place name or type")
        _write(d / "names.json", answer)
        return dict(Counter(r[2] for r in rows))

    run_many(numbers, work, args.workers)
    if all((root / str(n) / "names.json").exists() for n in range(1, len(packets)+1)):
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["place_id", "place_name", "place_type"])
        for n, packet in enumerate(packets, 1):
            d = root / str(n)
            answer = _read(d / "names.json")
            workers.confirmed(d / "session.json", _json(packet), answer)
            writer.writerows(answer["places"])
        _save(root / "names.csv", stream.getvalue())


def execute(args, root):
    if args.command == "classify":
        return classify(root, args)
    if args.command == "progress" and (root / "classification.json").exists():
        return progress(root, _read(root / "classification.json"))
    if args.command == "prepare":
        config = prepare(root, args.db, args.exclude, args.size, args.seed, full=args.all,
                         refine=args.refine, controls=args.control)
        return dict(pool=config["pool"], labels=config["size"], calls=config["calls"],
                    batches=len(config["packets"]), **config.get("refinement", {}))
    config = _read(root / "run.json")
    _require("db" in config and "reviewed" in config, "archived research run, choose a fresh name")
    if args.command == "progress":
        return progress(root, config)
    _require(not (root / "accepted.json").exists(), "already accepted")
    all_numbers = range(1, len(config["packets"]) + 1)
    numbers = getattr(args, "numbers", []) or all_numbers
    for n in all_numbers if args.command == "audit" else numbers:
        _require(n in all_numbers and _digest(_read(root / str(n) / "packet.json")) == config["packets"][n-1],
                 f"unknown or changed batch {n}")
    voyages, targets = _evidence(Path(config["db"]), verify=args.command == "rank",
                                 refine=bool(config.get("refinement")))
    _require(_digest([voyages, targets]) == config["digest"], "changed extract")
    if args.command == "accept":
        with agents._locked(ROOT / "places.csv"):
            return finish(root, config, voyages, accept=True)
    if args.command == "finish":
        return finish(root, config, voyages)
    if args.command == "rank":
        return shortlist(root, config, numbers)
    _reviewed_tables(config)
    if args.retry or args.correction:
        _require(len(args.numbers) == 1, "specify one batch for a retry or correction")
    audits = []
    if args.command == "audit":
        audits, warnings = audit_packets(root, config, first_choices(root, config))
        _write(root / "warnings.json", warnings)
        numbers = args.numbers or range(1, len(audits)+1)
        _require(all(1 <= n <= len(audits) for n in numbers), "invalid audit batch")
        if not numbers:
            return {"audit_batches": 0}
    if args.command == "research":
        local = config.get("local_readings", {})
        for n in numbers:
            if str(n) in local:
                d = root / str(n)
                confirm_research(d, config, _read(d / "packet.json"), _read(d / "proposals.json"))
        numbers = [n for n in numbers if str(n) not in local]
    run_many(numbers, lambda n: run_batch(root, n, args, voyages, audits), args.workers)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    gazetteer_local.commands(commands, DEFAULT_DB)
    for command, help_text in [
        ("classify", "Standardize names and classify existing places for the atlas."),
        ("prepare", "Group unmatched labels or refine broad calls from a gap inventory."),
        ("research", "Identify historical names from the accounts."),
        ("rank", "Find and rank local geographic records offline."),
        ("select", "Choose records and decide which calls can be mapped."),
        ("audit", "Check flagged groups in fresh sessions across the run."),
        ("finish", "Check the whole run and write a draft for review."),
        ("accept", "Recheck and append the reviewed draft to the live CSVs."),
        ("progress", "Show coverage, interrupted sessions and recorded usage."),
    ]:
        sub = commands.add_parser(command, help=help_text)
        sub.add_argument("run")
        if command == "prepare":
            sub.add_argument("--db", type=Path, default=DEFAULT_DB, help=f"Map extract (default {DEFAULT_DB})")
            sub.add_argument("--refine", type=Path, metavar="GAPS.csv", help="Sample broad calls for a draft only")
            sub.add_argument("--control", nargs="+", default=[], metavar="PLACE_ID",
                             help="Hold out these places as additional controls for --refine")
            sub.add_argument("--exclude", nargs="+", default=[], metavar="RUN")
            sub.add_argument("--seed", type=int, default=20261216)
            draw = sub.add_mutually_exclusive_group()
            draw.add_argument("--size", type=_positive, default=100, help="Labels, or calls with --refine (default 100)")
            draw.add_argument("--all", action="store_true", help="All unmatched calls or all eligible refinements")
        if command in workers.STAGES or command == "rank":
            sub.add_argument("numbers", nargs="*", type=_positive, metavar="N", help="Batch numbers (default all)")
        if command in workers.STAGES:
            sub.add_argument("--workers", type=_positive, default=4)
            sub.add_argument("--send", action="store_true", help="Allow paid requests (default preview)")
            resume = sub.add_mutually_exclusive_group()
            resume.add_argument("--retry", action="store_true", help="Resume one interrupted request after checking billing")
            resume.add_argument("--correction", type=Path, help="Ask for a corrected reply using the same evidence")
    args = parser.parse_args(argv)
    try:
        if getattr(args, "local", False):
            print(agents._json(gazetteer_local.execute(args, ROOT)), end="")
            return 0
        root = run_path(args.run)
        if args.command == "progress":
            result = execute(args, root)
        else:
            with agents._locked(root):
                result = execute(args, root)
        if result is not None:
            print(agents._json(result), end="")
        return 0
    except (OSError, KeyError, IndexError, TypeError, ValueError) as error:
        print(agents._json({"error": str(error)}), end="", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
