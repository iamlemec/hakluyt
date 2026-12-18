"""Cited, call-specific proposals. Only an explicit apply writes live tables."""

import csv
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from . import agents, columnar, gazetteer_review, geography as geo
from .batches import _read, _require, _text, _write
from .extract import _digest
from .sources import _positive, _save


def commands(command):
    edit = command("propose", "Save a cited decision in a local draft.")
    check = command("review", "Validate a local draft and preview coverage changes.")
    check.add_argument("--details", action="store_true", help="Show citations and original calls for each decision")
    check.add_argument("--voyages", nargs="+", type=_positive, metavar="ID",
                       help="List unidentified calls still awaiting a decision on these voyages")
    apply = command("apply", "Publish a reviewed local draft to the live gazetteer.")
    for sub in (edit, check, apply):
        sub.add_argument("draft", help="Name under data/gazetteer/drafts/")
    edit.add_argument("calls", nargs="*", metavar="VOYAGE.N")
    action = edit.add_mutually_exclusive_group(required=True)
    action.add_argument("--place", metavar="ID", help="Link calls to a live or proposed ID")
    action.add_argument("--new", metavar="ID", help="Create a place and link these calls")
    action.add_argument("--locate", metavar="ID", help="Add or correct coordinates for an entire point ID")
    action.add_argument("--defer", action="store_true", help="Document why the calls remain open")
    edit.add_argument("--source", required=True, help="Citation for the identification or decision")
    edit.add_argument("--note", required=True, help="Evidence and remaining uncertainty")
    edit.add_argument("--name", help="Standardized name for --new")
    edit.add_argument("--type", choices=["point", "area"], help="Required for --new")
    edit.add_argument("--country", help="Modern locator, two-letter code for --geonames")
    coords = edit.add_mutually_exclusive_group()
    coords.add_argument("--geonames", type=_positive, metavar="NUMBER", help="Read coordinates from the local archive")
    coords.add_argument("--coords", nargs=2, type=float, metavar=("LON", "LAT"))
    edit.add_argument("--location-source", help="Geographic citation, required for --coords")


def proposal(args, root, places):
    item = dict(source=args.source, note=args.note)
    if args.locate:
        _require(not args.calls, "--locate affects every call to this place, omit call numbers")
        item["locate"] = args.locate
    else:
        _require(args.calls, "supply at least one VOYAGE.N")
        item["calls"] = args.calls
        if not args.defer:
            item["place_id"] = args.new or args.place
        else:
            item["defer"] = True
    if args.new:
        item["new"] = dict(place_name=args.name, place_type=args.type, country=args.country or "")
    else:
        _require(not (args.name or args.type) and (not args.country or args.locate and args.geonames),
                 "name, type and country describe a new place")
    if args.geonames:
        _require(not args.location_source, "GeoNames supplies the location source")
        cc = (args.country or places.get(args.locate, {}).get("country") or "").upper()
        _require(re.fullmatch("[A-Z]{2}", cc), "supply --country with the GeoNames archive code")
        path = root / "reference" / (cc + ".zip")
        row = next((f for f in geo.entries(path) if f[0] == str(args.geonames)), None)
        _require(row and row[8] == cc, f"GeoNames ID not found in {path}")
        record = geo.record(row)
        _require(gazetteer_review.point_allowed(record), "regional record cannot supply a point")
        item.update(coords=geo.coords(record), location_source=record["url"])
    elif args.coords:
        _require(_text(args.location_source), "--coords requires --location-source")
        item.update(coords=args.coords, location_source=args.location_source)
    elif args.location_source:
        _require(args.new, "location source requires a new place or coordinates")
        item["location_source"] = args.location_source
    return item


def tables(root, voyages, calls, places):
    live, aliases = columnar.gazetteer(root / "places.csv", voyages.values())
    _require(live == {k: tuple(p.values()) for k, p in places.items()}, "stale places, rebuild first")
    for key, c in calls.items():
        label = c["label"]
        match = aliases.get((key, label))
        if not match and c["match_status"] != "ambiguous":
            sources = voyages[c["voyage_id"]]["source_dirs"]
            choices = {aliases[s, label] for s in sources if (s, label) in aliases}
            if len(choices) == 1:
                match = choices.pop()
        _require(match == c["place_id"], f"stale match at {key}, rebuild first")

    def read(name):
        with (root / name).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    return {r["place_id"]: r for r in read("places.csv")}, read("aliases.csv")


def changes(items, calls, places, aliases):
    """Mutate only in-memory CSV rows. A deferral makes no change to a match."""
    specific = {r["scope"]: r for r in aliases}
    decided, deferred, located, links = set(), [], set(), {}
    for item in items:
        source, note = item["source"], item["note"]
        _require(_text(source) and _text(note), "supply a citation and a note")
        keys = item.get("calls", [])
        _require(isinstance(keys, list), "expected a list of calls")
        for key in keys:
            _require(key in calls and key not in decided, f"unknown or repeated call {key}")
            decided.add(key)
        pid = item.get("place_id")
        locate = item.get("locate")
        actions = [k for k in ("place_id", "locate", "defer") if k in item]
        _require(len(actions) == 1 and item[actions[0]] and bool(keys) != bool(locate),
                 "choose one action, with calls except for --locate")
        if "new" in item:
            new = item["new"]
            _require(pid and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", pid) and pid not in places,
                     f"invalid or duplicate new place ID {pid}")
            _require(_text(new["place_name"]) and new["place_type"] in ("area", "point")
                     and isinstance(new["country"], str), "new place needs --name and --type point or area")
            places[pid] = dict(new, place_id=pid, longitude="", latitude="", notes=note,
                               location_source=item.get("location_source", source))
        if locate or "coords" in item:
            target = locate or pid
            _require((locate or "new" in item) and target in places and target not in located
                     and places[target]["place_type"] == "point", "coordinates require a new point or --locate")
            _require(_text(item.get("location_source")) and len(item.get("coords", [])) == 2,
                     "supply a coordinate pair and geographic citation")
            lon, lat = item["coords"]
            _require(all(type(x) in (int, float) for x in (lon, lat)) and
                     -180 <= lon <= 180 and -90 <= lat <= 90, "invalid longitude or latitude")
            place = places[target]
            if locate:
                previous = f"Previous source was {place['location_source']}"
                if place["longitude"]:
                    previous += f" ({place['longitude']}, {place['latitude']})"
                place["notes"] = f"{place['notes']} {previous}. {note} {source}".strip()
            place.update(longitude=str(lon), latitude=str(lat), location_source=item["location_source"])
            located.add(target)
        if item.get("defer"):
            deferred.extend(keys)
        elif pid:
            _require(pid in places, f"unknown place {pid}")
            for key in keys:
                c = calls[key]
                _require(c["place_id"] != pid, f"{key} already uses {pid}")
                links[key] = pid
                row = dict(scope=key, label=c["label"], place_id=pid,
                           identification_source=source, notes=note)
                if key in specific:
                    old = specific[key]
                    row["notes"] += f" Previously {old['place_id']}. {old['identification_source']} {old['notes']}"
                    old.update(row)
                else:
                    aliases.append(row)
    return links, deferred, located


def impact(calls, places, revised, links, deferred, located):
    def counts(ids, records):
        points = {k for k, pid in ids.items() if pid and geo.coords(records[pid])}
        legs = sum(c["from_previous"] == "ordered" and k in points and
                   f"{c['voyage_id']}.{c['call_no']-1}" in points for k, c in calls.items())
        return dict(identified=sum(bool(pid) for pid in ids.values()), mapped=len(points), legs=legs)

    ids = {k: c["place_id"] for k, c in calls.items()}
    after = ids | links
    affected = {pid: [k for k, value in after.items() if value == pid] for pid in sorted(located)}
    return dict(before=counts(ids, places), after=counts(after, revised), links=links,
                deferred=deferred, coordinate_calls=affected)


def publish(root, tmp, write_places, write_aliases):
    """Write places first so every alias resolves even between replacements."""
    target = root / "places.csv"
    if write_places:
        previous = target.read_bytes()
        (tmp / "places.csv").replace(target)
    if write_aliases:
        try:
            (tmp / "aliases.csv").replace(root / "aliases.csv")
        except OSError:
            if write_places:
                _save(target, previous.decode("utf-8"))
            raise


def execute(args, root, voyages, calls, places):
    _require(re.fullmatch("[A-Za-z0-9_-]+", args.draft), "invalid draft name")
    path = root / "drafts" / (args.draft + ".json")
    apply = args.command == "apply"
    with agents._locked(path), agents._locked(root / "places.csv"):
        revised, aliases = tables(root, voyages, calls, places)
        digest = _digest([voyages, calls, revised, aliases])
        if path.exists():
            draft = _read(path)
            _require(draft["baseline"] == digest, "draft inputs have changed, recheck against the new build")
        else:
            _require(args.command == "propose", f"no draft at {path}")
            draft = dict(baseline=digest, decisions=[])
        if args.command == "propose":
            draft["decisions"].append(proposal(args, root, places))
        links, deferred, located = changes(draft["decisions"], calls, revised, aliases)
        report = impact(calls, places, revised, links, deferred, located)
        if getattr(args, "voyages", None):
            _require(set(args.voyages) <= voyages.keys(), "unknown voyage in assignment")
            targets = [k for k, c in calls.items() if c["voyage_id"] in args.voyages and not c["place_id"]]
            report["assignment"] = dict(unidentified=len(targets),
                                        proposed=sum(k in links for k in targets),
                                        deferred=sum(k in deferred for k in targets),
                                        remaining=[k for k in targets if k not in links and k not in deferred])
        if getattr(args, "details", False):
            report["decisions"] = draft["decisions"]
            report["originals"] = {k: dict(label=calls[k]["label"], place_id=calls[k]["place_id"])
                                   for k in [*links, *deferred]}
        with TemporaryDirectory(dir=root) as tmp:
            for name, rows, fields in (
                ("places.csv", revised.values(), columnar.PLACE_FIELDS),
                ("aliases.csv", aliases, "scope label place_id identification_source notes"),
            ):
                with (Path(tmp) / name).open("w", encoding="utf-8", newline="") as stream:
                    (Path(tmp) / name).chmod(0o600)
                    writer = csv.DictWriter(stream, fieldnames=fields.split(), lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(rows)
            columnar.gazetteer(Path(tmp) / "places.csv", voyages.values())
            if args.command == "propose":
                _write(path, draft)
            if apply:
                publish(root, Path(tmp), bool(located or revised.keys() != places.keys()), bool(links))
        return dict(draft=str(path), applied=apply, **report)
