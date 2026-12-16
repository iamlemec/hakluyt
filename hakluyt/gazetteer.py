"""Research unmatched Hakluyt calls, review a draft and accept cited identifications."""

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

from . import agents, columnar, gazetteer_review as review, gazetteer_workers as workers, geography as geo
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


def _evidence(path, verify=False):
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
    except duckdb.Error as error:
        raise ValueError(f"cannot read map extract {path}: {error}") from None
    for vid, n, label, *_ in calls:
        route = voyages[vid]["calls"]
        _require(n == len(route) + 1, f"invalid call sequence for voyage {vid}")
        route.append(label)
    if verify:
        _, aliases = columnar.gazetteer(ROOT / "places.csv", voyages.values())
    groups = defaultdict(list)
    for vid, n, label, pid, status, suggestion in calls:
        v = voyages[vid]
        if verify:
            specific = aliases.get((f"{vid}.{n}", label))
            matches = {aliases[s, label] for s in v["source_dirs"] if (s, label) in aliases}
            expected = specific or (matches.pop() if status != "ambiguous" and len(matches) == 1 else None)
            _require(expected == pid, f"stale place match at {vid}.{n}, rebuild before preparing a new run")
        if pid is not None:
            continue
        call = dict(call=f"{vid}.{n}", title=v["title"], sources=v["source_dirs"],
                    before=v["calls"][max(0, n-2):n-1], after=v["calls"][n:n+1])
        if status == "ambiguous":
            call["ambiguous"] = True
        if suggestion:
            call["suggestion"] = suggestion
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


def prepare(root, db, exclude, size, seed, *, full=False):
    _require(not root.exists(), "choose a fresh run")
    voyages, targets = _evidence(db, verify=True)
    digest = _digest([voyages, targets])
    aliases = _rows(ROOT / "aliases.csv")
    # _evidence already removed matched calls. Other occurrences of a known
    # spelling can still be ambiguous and must be included in a full run.
    seen = set() if full else {r["label"] for r in aliases}
    for name in exclude:
        paths = list(run_path(name).glob("*/packet.json"))
        _require(paths, f"no packets in {name}")
        seen.update(t["label"] for path in paths for t in _read(path)["targets"])
    pool = sorted((t for t in targets if t["label"] not in seen
                   and all(any(s.startswith("hakluyt_vol") for s in c["sources"]) for c in t["calls"])),
                  key=lambda t: t["label"])
    if full:
        size = len(pool)
    _require(0 < size <= len(pool), f"{len(pool)} eligible labels, use --all or a smaller --size")
    sample = random.Random(seed).sample(pool, size)
    for target in sample:
        for n, call in enumerate(target["calls"], 1):
            call["row"] = n
            if len(call["sources"]) > 1:
                v = voyages[int(call["call"].split(".")[0])]
                call["references"] = v["references"]
    packets = list(_packets(sample, 5, 60000))
    reviewed = _rows(ROOT / "places.csv")
    for i, packet in enumerate(packets, 1):
        terms = set()
        for k, target in enumerate(packet["targets"], 1):
            target["target"] = k
            terms.update(geo.fold(x) for x in re.split(r"[,();]", target["label"]) if x.strip())
        matching = {a["place_id"] for a in aliases if geo.fold(a["label"]) in terms}
        packet["reviewed"] = [{k: p[k] for k in ("place_id", "name", "country", "feature_type")}
                              for p in reviewed if geo.fold(p["name"]) in terms or p["place_id"] in matching]
        _save(root / str(i) / "packet.json", _json(packet))
    config = dict(db=str(db.resolve()), digest=digest, seed=seed, excluded=exclude,
                  pool=len(pool), size=size, full=full, reviewed=_digest([reviewed, aliases]),
                  calls=sum(len(t["calls"]) for t in sample), packets=[_digest(p) for p in packets])
    _write(root / "run.json", config)
    return config


def check(packet, groups):
    targets = {t["target"]: t for t in packet["targets"]}
    remaining = {(k, c["row"]) for k, t in targets.items() for c in t["calls"]}
    for p in groups:
        k = p["target"]
        if p.get("place_id"):
            _require(p["name"] and any(p["place_id"] == r["place_id"] for r in packet.get("reviewed", [])),
                     "unknown reviewed place")
        _require(type(k) is int and k in targets and isinstance(p["rows"], list), "invalid target")
        _require(all(isinstance(p[f], str) for f in ("name", "country", "feature", "evidence", "url"))
                 and p["evidence"].strip() and isinstance(p["queries"], list)
                 and all(isinstance(x, str) for x in p["queries"]), "missing evidence")
        for n in p["rows"] or range(1, len(targets[k]["calls"]) + 1):
            _require(type(n) is int and (k,n) in remaining, f"unknown or repeated row {k}.{n}")
            remaining.remove((k,n))
    _require(not remaining, f"missing decisions for {sorted(remaining)[:4]}")


def run_batch(root, n, args, voyages, audits):
    directory = root / str(n)
    path = directory / "session.json"
    if args.command == "research":
        packet = _read(directory / "packet.json")
        if args.correction:
            _require(not (directory / "candidates.json").exists(), "reading already ranked")
    elif args.command == "select":
        items = _read(directory / "candidates.json")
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
    saved = workers.request(path, _json(packet), {i: voyages[i] for i in ids}, args)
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
        names[r["place_id"]].add(geo.fold(r["name"]))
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
            if p.get("place_id") == pid or words & names[pid] or urls.intersection(r["location_source"].split(" | ")):
                pos = geo.coords(r)
                near = min((geo.distance(pos,a) for a in item["anchors"]), default=None) if pos else None
                known.append(dict(place_id=pid, name=r["name"], country=r["country"],
                                  feature=r["feature_type"], matched="reviewed",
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
        _require(isinstance(p, dict) and set(p) == {"place_id", "name", "country", "feature_type",
                 "precision", "location_source", "point", "notes"}, "invalid place fields")
        pid, url = p["place_id"], p["location_source"]
        catalogue_name = not p["point"] and (name_sources or {}).get(pid) == url
        _require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", pid) and pid not in places
                 and all(isinstance(v, str) for k, v in p.items() if k != "point")
                 and _text(p["name"]) and _text(p["feature_type"]) and _text(p["notes"])
                 and p["precision"] in ("area", "site") and type(p["point"]) is bool
                 and _text(url) and (url in records or url in urls or catalogue_name),
                 f"invalid or uncited place {pid}")
        lat = lon = ""
        if p["point"]:
            record = records.get(url, {})
            lat, lon = record.get("latitude"), record.get("longitude")
            _require(all(type(n) in (int, float) and math.isfinite(n) for n in (lat, lon))
                     and -90 <= lat <= 90 and -180 <= lon <= 180, f"no verified coordinates for {pid}")
            if review.point_allowed(record):
                lat, lon = str(lat), str(lon)
            else:
                lat = lon = ""
        row = {k: v for k, v in p.items() if k != "point"}
        if p["point"] and not lat:
            row["notes"] += " Geographic record retained for the name only. Its centre cannot locate this call."
        row.update(longitude=lon, latitude=lat)
        _require(pid not in existing or row == existing[pid], f"place ID conflict: {pid}")
        for old in (existing | places).values():
            _require(pid == old["place_id"] or not (url in records and url in old["location_source"].split(" | ")
                     and old["feature_type"] == p["feature_type"]), f"check existing place {old['place_id']}")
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
        ids = {}
        for r in draft["places"]:
            # Reuse unambiguous geographic identities across packets. Keep text-only
            # proposals separate. A common name alone cannot establish identity.
            local = r["place_id"]
            role = geo.intent(r["feature_type"])
            record = records.get(r["location_source"])
            if role in {"port", "anchorage"} and record and record["feature"] in geo.WATER:
                role = "water"
            identity = (geo.fold(r["name"]), r["country"], role,
                        r["location_source"], r["longitude"], r["latitude"])
            pid = _place_id(r["name"], used)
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
    for stage, pattern in [("research", "*/session.json"), ("select", "*/selection.json"),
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
    return dict(labels=config["size"], calls=config["calls"], batches=len(config["packets"]),
                researched=len(list(root.glob("*/proposals.json"))),
                ranked=len(list(root.glob("*/candidates.json"))),
                selected=len(list(root.glob("*/choices.json"))),
                audited=len(list(root.glob("audit/*/choices.json"))),
                interrupted=interrupted, responses=responses, usage=totals, tools=tools,
                finished=(root / "checked.json").exists(), accepted=(root / "accepted.json").exists())


def execute(args, root):
    if args.command == "prepare":
        config = prepare(root, args.db, args.exclude, args.size, args.seed, full=args.all)
        return dict(pool=config["pool"], labels=config["size"], calls=config["calls"],
                    batches=len(config["packets"]))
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
    voyages, targets = _evidence(Path(config["db"]), verify=args.command == "rank")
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
    for command, help_text in [
        ("prepare", "Group unmatched labels from the reviewed map build."),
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
            sub.add_argument("--exclude", nargs="+", default=[], metavar="RUN")
            sub.add_argument("--seed", type=int, default=20261216)
            draw = sub.add_mutually_exclusive_group()
            draw.add_argument("--size", type=_positive, default=100, help="Sample size in labels (default 100)")
            draw.add_argument("--all", action="store_true", help="Include all unmatched uses of known labels too")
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
