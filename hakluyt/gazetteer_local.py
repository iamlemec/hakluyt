"""Explore voyage evidence and geographic records without a worker session."""

from collections import defaultdict
import csv
from math import atan2, cos, degrees, isfinite, radians, sin
from pathlib import Path
import re

from . import columnar, gazetteer_edits, geography as geo
from .batches import _read, _require
from .sources import _positive


def commands(parsers, default_db):
    def command(name, help_text):
        sub = parsers.add_parser(name, help=help_text)
        sub.set_defaults(local=True)
        sub.add_argument("--db", type=Path, default=default_db)
        return sub

    queue = command("queue", "Rank expeditions with unidentified calls.")
    voyage = command("voyage", "Show the complete route, companions and sources.")
    voyage.add_argument("voyage_id", type=_positive)
    call = command("call", "Inspect a stop, parallel calls, passages and prior research.")
    call.add_argument("call", metavar="VOYAGE.N")
    call.add_argument("--find", help="Look for this phrase in the source sections and other calls")
    find = command("find", "Search place names, aliases and local GeoNames records.")
    find.add_argument("name")
    near = command("near", "Find geographic features around a mapped call or place ID.")
    near.add_argument("anchor", metavar="VOYAGE.N|PLACE_ID")
    near.add_argument("--km", type=float, default=30)
    near.add_argument("--bearing", help="Direction from anchor, e.g. NW or 315 degrees")
    near.add_argument("--tolerance", type=float, default=22.5, help="Degrees either side of bearing")
    for sub in (find, near):
        sub.add_argument("--country", type=str.upper, help="Two-letter GeoNames archive code")
        sub.add_argument("--feature", help="Feature such as island, bay, port or a GeoNames code")
    for sub in (queue, call, find, near):
        sub.add_argument("--limit", type=_positive, default=12)

    gazetteer_edits.commands(command)


def catalogue(path):
    try:
        import duckdb
    except ImportError:
        raise ValueError("install the extract extra to read DuckDB") from None
    try:
        with duckdb.connect(str(path), read_only=True) as db:
            def rows(sql):
                result = db.execute(sql)
                fields = [d[0] for d in result.description]
                return {r[0]: dict(zip(fields, r)) for r in result.fetchall()}

            voyages = rows('''SELECT voyage_id AS id, title, expedition, ship_name, source_dirs,
                              start_text, end_text, notes, outcome, "references" FROM voyages
                              ORDER BY voyage_id''')
            calls = rows("""SELECT concat(voyage_id, '.', call_no) AS call, voyage_id, call_no,
                            label, place_id, match_status, from_previous, suggestion,
                            arrival_text, departure_text FROM calls ORDER BY voyage_id, call_no""")
            places = rows("SELECT " + ", ".join(columnar.PLACE_FIELDS.split()) +
                          " FROM places ORDER BY place_id")
    except duckdb.Error as error:
        raise ValueError(f"cannot read {path}: {error}") from None
    for v in voyages.values():
        v["calls"] = []
    for c in calls.values():
        voyages[c["voyage_id"]]["calls"].append(c["label"])
    return voyages, calls, places


def queue(voyages, calls, places, limit):
    """Count each missing ordered leg once, even between two missing calls."""
    groups = defaultdict(list)
    for v in voyages.values():
        groups[v["expedition"] or v["id"]].append(v)
    result = []
    for fleet in groups.values():
        missing, legs = [], 0
        for v in fleet:
            previous = None
            for n, label in enumerate(v["calls"], 1):
                c = calls[f"{v['id']}.{n}"]
                state = "missing" if not c["place_id"] else (
                    "mapped" if geo.coords(places[c["place_id"]]) else "unmapped")
                if state == "missing":
                    missing.append(label)
                if previous and c["from_previous"] == "ordered":
                    pair = {previous, state}
                    if "missing" in pair and "unmapped" not in pair:
                        legs += 1
                previous = state
        if missing:
            result.append(dict(expedition=fleet[0]["expedition"] or fleet[0]["title"],
                               voyages=[v["id"] for v in fleet], unidentified=len(missing),
                               labels=len(set(missing)), possible_legs=legs))
    result.sort(key=lambda r: (-r["possible_legs"], r["labels"]-r["unidentified"], -r["unidentified"]))
    return result[:limit]


def sections(v):
    """The two inventories often split vessels from the same passage."""
    ranges = defaultdict(set)
    for source in v["source_dirs"]:
        for filename in ("accounts.json", "water.json"):
            path = Path("sources", source, filename)
            if path.is_file():
                data = _read(path)
                for a in data["accounts"]:
                    key = str(path.parent / data["source"]), a["start_line"], a["end_line"]
                    ranges[key].update(a.get("voyage_ids", []))
    return {k: ids for k, ids in ranges.items() if v["id"] in ids}


def passages(ranges, phrase, exact=False):
    def spelling(s):
        return geo.fold(s).replace("yland", "island").replace("v", "u")

    words = spelling(phrase).split()
    if not words:
        return []
    # Prefer a whole phrase. If an editorial label is absent, try distinctive words.
    useful = {w for w in words if len(w) >= 4 or w.isdigit()} - {
        "island", "shore", "north", "south", "east", "west", "place", "unnamed",
        "roadstead", "riuer", "coast", "call", "repeat", "watering", "with", "from",
        "near", "about", "anchorage", "leagues"}
    hits = []
    needle = " ".join(words)
    context = useful | set(words).intersection({"island", "bay", "shore", "riuer", "leagues"})
    for path, start, end in ranges:
        if not Path(path).is_file():
            continue
        lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
        for i in range(start-1, min(end, len(lines))):
            if lines[i].startswith(("=== Page ", "[Printed p.")):
                continue
            line = spelling(lines[i])
            if needle in line:
                score = 2 * len(words) + 1
            elif not exact and useful.intersection(line.split()):
                window = spelling(" ".join(lines[max(0, i-2):i+4]))
                score = len(context.intersection(line.split())) + len(context.intersection(window.split()))
            else:
                continue
            hits.append((score, path, i, lines))
    result = []
    for _, path, i, lines in sorted(hits, key=lambda h: -h[0]):
        if any(p["path"] == path and p["start"] <= i+1 <= p["end"] for p in result):
            continue
        lo, hi = max(0, i-3), min(i+7, len(lines))
        result.append(dict(path=path, start=lo+1, end=hi, text="\n".join(lines[lo:hi])))
        if len(result) == 3:
            break
    return result


def history(root, c, sources):
    result = []
    with (root / "aliases.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            scope = row["scope"]
            if row["label"] == c["label"] and (scope == c["call"] or scope in sources or
                    scope.endswith("*") and any(s.startswith(scope[:-1]) for s in sources)):
                result.append(dict(live_alias=row))
    for path in sorted((root / "runs").glob("*/calls.csv")):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for r in csv.DictReader(stream):
                if (r.get("call"), r.get("label")) != (c["call"], c["label"]):
                    continue
                item = {k: r[k] for k in ("name", "feature", "country", "selected", "url",
                                          "citation", "evidence", "reason", "result") if r.get(k)}
                item["run"] = path.parent.name
                candidates = path.parent / r.get("batch", "") / "candidates.json"
                if candidates.is_file():
                    for group in _read(candidates):
                        if str(group["group"]) == r.get("group") and group["label"] == c["label"]:
                            item["candidates"] = str(candidates)
                            item["alternatives"] = [x["name"] for x in group["records"][:6]]
                result.append(item)
        review = path.parent / "revision/reviewed.csv"
        if review.is_file():
            with review.open(encoding="utf-8-sig", newline="") as stream:
                for r in csv.DictReader(stream):
                    if c["call"] in r["call_ids"].split() and r["label"] == c["label"]:
                        result.append(dict(review=str(review), row=r["review_row"],
                                           rationale=r["rationale"], previous=r["old_name"]))
    return result


def inspect(args, root, voyages, calls, places):
    def stop(c):
        place = places.get(c["place_id"], {})
        summary = {k: val for k, val in c.items() if val is not None and k not in ("voyage_id", "call_no")}
        summary.update({k: place[k] for k in ("place_name", "place_type", "longitude", "latitude")
                        if place.get(k) is not None})
        return summary

    if args.command == "voyage":
        _require(args.voyage_id in voyages, "unknown voyage")
        v = voyages[args.voyage_id]
        ranges = sections(v)
        fleet = {i: w["title"] for i, w in voyages.items()
                 if i != v["id"] and v["expedition"] and v["expedition"] == w["expedition"]}
        return dict(v, calls=[stop(c) for c in calls.values() if c["voyage_id"] == v["id"]],
                    fleet=fleet, sections=[dict(path=p, start=a, end=b) for p,a,b in ranges])

    _require(args.call in calls, "unknown call, expected VOYAGE.N")
    c = calls[args.call]
    v = voyages[c["voyage_id"]]
    ranges = sections(v)
    companions = set().union(*ranges.values())
    phrase = args.find or c["label"]
    term = geo.fold(phrase)
    _require(term, "supply a search phrase")
    # Shorter shared descriptions can link the ships and the detached boats.
    tail = " ".join(term.split()[-3:]) if not args.find and len(term.split()) > 3 else None
    matches = []
    for other in calls.values():
        if other == c:
            continue
        w = voyages[other["voyage_id"]]
        label = geo.fold(other["label"])
        fleet = v["expedition"] and v["expedition"] == w["expedition"]
        rank = 0 if fleet else 1 if w["id"] in companions else 2
        if term in label or (not args.find and c["place_id"] and c["place_id"] == other["place_id"]):
            reason = "place" if term not in label else "label"
        elif tail and rank < 2 and tail in label:
            reason = "shared phrase"
        else:
            continue
        matches.append((rank, dict(stop(other), title=w["title"], via=reason)))
    matches.sort(key=lambda x: x[0])
    return dict(title=v["title"], call=stop(c), place=places.get(c["place_id"]),
                nearby_calls=[stop(x) for x in calls.values() if x["voyage_id"] == v["id"]
                              and 0 < abs(x["call_no"] - c["call_no"]) <= 2],
                matches=[m for _, m in matches[:args.limit]], total_matches=len(matches),
                passages=passages(ranges, phrase, exact=bool(args.find)), references=v["references"],
                prior=history(root, c, v["source_dirs"]))


def feature_matches(code, name):
    if not name:
        return True
    exact = {"bay": "BAY", "estuary": "ESTY", "roadstead": "RDST", "harbour": "HBR",
             "harbor": "HBR", "island": "ISL", "river": "STM", "cape": "CAPE"}
    return code == exact.get(name.lower(), name.upper()) or geo.compatible(name.lower(), code)


def find(args, root, places):
    query = geo.fold(args.name)
    _require(query, "enter a name")
    names = {pid: {p["place_name"], pid} for pid, p in places.items()}
    with (root / "aliases.csv").open(encoding="utf-8-sig", newline="") as stream:
        for a in csv.DictReader(stream):
            if a["place_id"] in names:
                names[a["place_id"]].add(a["label"])
    matches = []
    for pid, forms in names.items():
        forms = sorted(s for s in forms if query in geo.fold(s))
        if forms:
            p = places[pid]
            matches.append(dict(place_id=pid, name=p["place_name"], country=p["country"],
                                place_type=p["place_type"], matched=forms[:4],
                                longitude=p["longitude"], latitude=p["latitude"]))
    matches.sort(key=lambda r: (query != geo.fold(r["name"]), r["place_id"]))
    ref = root / "reference"
    cc = args.country or ""
    archive = ref / (cc + ".zip")
    if not cc or not archive.is_file():
        archive = ref / "cities5000.zip"
    terms = geo.terms(dict(name=args.name, queries=[]), args.name)
    hits = geo.scan(ref, {0: (cc, terms)})
    records = {s: [r for r in hits[cc, s] if feature_matches(r["feature"], args.feature)] for s in terms}
    return dict(places=matches[:args.limit], archive=str(archive) if archive.is_file() else None,
                geonames=geo.rank(records, terms, geo.intent(args.feature or args.name), limit=args.limit))


def bearing(a, b):
    x, y = map(radians, a)
    u, v = map(radians, b)
    return degrees(atan2(sin(u-x)*cos(v), cos(y)*sin(v)-sin(y)*cos(v)*cos(u-x))) % 360


def near(args, root, calls, places):
    pid = calls[args.anchor]["place_id"] if args.anchor in calls else args.anchor
    origin = places.get(pid)
    pos = geo.coords(origin)
    _require(pos, "anchor needs a mapped call or place ID")
    _require(isfinite(args.km) and args.km > 0 and 0 <= args.tolerance <= 180, "invalid radius or tolerance")
    direction = None
    if args.bearing:
        compass = "N NE E SE S SW W NW".split()
        value = args.bearing.upper()
        direction = 45 * compass.index(value) if value in compass else float(value)
        _require(0 <= direction <= 360, "expected compass direction or bearing in degrees")
    cc = args.country or origin["country"].upper()
    _require(re.fullmatch("[A-Z]{2}", cc), "supply --country with a two-letter GeoNames code")
    path = root / "reference" / (cc + ".zip")
    _require(path.is_file(), f"missing {path}, choose another --country")
    urls = defaultdict(list)
    for p in places.values():
        urls[p["location_source"]].append(p["place_id"])
    results = []
    for f in geo.entries(path):
        if not feature_matches(f[7], args.feature) or abs(float(f[4])-pos[1])*111 > args.km:
            continue
        point = float(f[5]), float(f[4])
        km = geo.distance(pos, point)
        if km > args.km or not km:
            continue
        angle = bearing(pos, point)
        if direction is not None and abs((angle-direction+180) % 360 - 180) > args.tolerance:
            continue
        r = geo.record(f)
        results.append(dict(r, km=round(km, 3), bearing=round(angle, 1), place_ids=urls.get(r["url"], [])))
    results.sort(key=lambda r: r["km"])
    return dict(anchor=pid, archive=str(path), total=len(results), features=results[:args.limit])


def execute(args, root):
    voyages, calls, places = catalogue(args.db)
    if args.command == "queue":
        return queue(voyages, calls, places, args.limit)
    if args.command in ("call", "voyage"):
        return inspect(args, root, voyages, calls, places)
    if args.command in ("find", "near"):
        _require(not args.country or re.fullmatch("[A-Z]{2}", args.country), "expected a two-letter country")
        if args.command == "find":
            return find(args, root, places)
        return near(args, root, calls, places)

    return gazetteer_edits.execute(args, root, voyages, calls, places)
