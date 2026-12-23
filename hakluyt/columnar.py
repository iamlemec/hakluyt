"""Read the catalogue once, apply reviewed annotations and write the map extract."""

import calendar
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import date
import json
from pathlib import Path
import re
import sqlite3
import tempfile
from typing import NamedTuple

from .batches import _require, _text, _write


PLACES = Path("data/gazetteer/places.csv")
DATES = PLACES.with_name("dates.csv")
PLACE_FIELDS = "place_id place_name place_type country longitude latitude location_source notes"
READING_FIELDS = "voyage_id event call_no label date through calendar text qualifier"
SUMMARY = ("title", "record_scope", "ship_name", "ship_type", "expedition", "flag",
           "captain", "master", "purpose", "outcome", "collection", "inclusion_note",
           "notes", "references")
CAPE = "Cape of Good Hope (specific bay not stated)"
NO_DATE = (None, None, None)


class Reading(NamedTuple):
    event: str
    call_no: int | None
    date_text: str
    lo_key: int | None
    hi_key: int | None
    calendar: str | None
    qualifier: str | None
    value: str | None
    through: str | None


def catalogue(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        fields = ", ".join(f'"{key}"' for key in SUMMARY)
        rows = [dict(row) for row in db.execute(
            f"SELECT id, route, source_dirs, start_date, end_date, {fields} FROM voyages ORDER BY id")]
    for row in rows:
        row["calls"] = [s for s in (row.pop("route") or "").splitlines() if s.strip()]
        row["source_dirs"] = (row["source_dirs"] or "").splitlines()
    return rows


def _records(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        _require(reader.fieldnames == fields.split(), f"invalid header in {path}")
        for row in reader:
            where = f"{path}:{reader.line_num}"
            _require(None not in row and None not in row.values(), f"invalid row at {where}")
            yield row, where


def _coordinates(row, error):
    lon, lat = row["longitude"], row["latitude"]
    _require(bool(lon) == bool(lat), error)
    if not lon:
        return None, None
    lon, lat = float(lon), float(lat)
    _require(-180 <= lon <= 180 and -90 <= lat <= 90, error)
    return lon, lat


def gazetteer(path, rows):
    """Read geographic places and the scoped identifications beside them."""
    places, aliases = {}, {}
    for row, where in _records(path, PLACE_FIELDS):
        pid, kind = row["place_id"], row["place_type"]
        error = f"invalid or duplicate place at {where}"
        lon, lat = _coordinates(row, error)
        _require(_text(pid) and pid not in places and _text(row["place_name"])
                 and _text(row["location_source"]) and kind in ("point", "area")
                 and (lon is None or kind == "point"), error)
        places[pid] = (pid, row["place_name"], kind, row["country"], lon, lat,
                       row["location_source"], row["notes"])

    by_id = {r["id"]: r for r in rows}
    sources = {s for r in rows for s in r["source_dirs"]}
    fields = "scope label place_id identification_source notes"
    for row, where in _records(path.with_name("aliases.csv"), fields):
        scope, label, pid = row["scope"], row["label"], row["place_id"]
        _require(_text(scope) and _text(label) and pid in places and _text(row["identification_source"]),
                 f"invalid alias at {where}")
        if re.fullmatch(r"\d+\.\d+", scope):
            vid, n = map(int, scope.split("."))
            if vid not in by_id:
                continue  # A catalogue subset can omit the entire voyage.
            calls = by_id[vid]["calls"]
            _require(1 <= n <= len(calls) and calls[n - 1] == label, f"stale match at {where}")
        scopes = [s for s in sources if s.startswith(scope[:-1])] if scope.endswith("*") else [scope]
        for source in scopes:
            _require((source, label) not in aliases, f"duplicate alias at {where}")
            aliases[source, label] = pid
    return places, aliases


def _areas(path, places):
    """Keep display centers separate from the coordinates used for routes."""
    if not path.exists():
        return []
    centers = {}
    for row, where in _records(path, "place_id longitude latitude location_source notes"):
        pid = row["place_id"]
        error = f"invalid or duplicate area at {where}"
        _require(pid in places and places[pid][2] == "area" and pid not in centers
                 and _text(row["location_source"]), error)
        lon, lat = _coordinates(row, error)
        centers[pid] = (pid, lon, lat, row["location_source"], row["notes"])
    return list(centers.values())


def _affiliations(path, rows):
    """The reviewed CSV includes even the Hakluyt-only voyages with two blanks."""
    expected = {r["id"] for r in rows if r["source_dirs"]
                and all(s.startswith("hakluyt_vol") for s in r["source_dirs"])}
    result = {}
    for row, where in _records(path, "voyage_id nationality service"):
        vid = row["voyage_id"]
        _require(vid.isdecimal() and int(vid) in expected, f"unexpected voyage {vid} at {where}")
        vid = int(vid)
        _require(vid not in result, f"duplicate voyage {vid} at {where}")
        result[vid] = (row["nationality"].strip() or None, row["service"].strip() or None)
    missing = expected - result.keys()
    if missing:
        raise ValueError(f"{path} lacks {len(missing)} voyages, including {min(missing)}")
    return result


def _bounds(value, style=None):
    """Inclusive sort keys in the reported calendar. BCE years use astronomical numbering."""
    match = re.fullmatch(r"([0-9]{1,4})(?:-([0-9]{2})(?:-([0-9]{2}))?)?( BCE)?", value)
    if not match:
        return None
    year, month, day, bce = match.groups()
    if not int(year):
        return None
    year = 1 - int(year) if bce else int(year)
    if month is None:
        return year * 10000 + 101, year * 10000 + 1231
    month = int(month)
    if not 1 <= month <= 12:
        return None
    last = calendar.monthrange(year, month)[1]
    if style == "Julian" and month == 2 and year % 4 == 0:
        last = 29
    base = year * 10000 + month * 100
    if day is None:
        return base + 1, base + last
    if 1 <= int(day) <= last:
        return base + int(day), base + int(day)
    return None


def _reading(event, n, text, value=None, through=None, style=None, qualifier=None):
    lo = hi = None
    if value is not None:
        bounds = _bounds(value, style)
        _require(bounds, f"invalid date {value}")
        lo, hi = bounds
    if through is not None:
        end = _bounds(through, style)
        _require(end and lo is not None and lo <= end[1], "invalid date range")
        hi = end[1]
    return Reading(event, n, text, lo, hi, style, qualifier, value, through)


def _defaults(row):
    for event in ("start", "end"):
        text = row[event + "_date"]
        if text:
            yield _reading(event, None, text, text if _bounds(text) else None)
    # The two labelled DAS fields describe a stop, never a reason to insert one.
    calls = row["calls"]
    if ("das" not in row["source_dirs"] or CAPE not in calls or
            sum("Cape of Good Hope" in c or c in ("The Cape", "False Bay", "Table Bay")
                for c in calls) != 1):
        return
    for event, text in re.findall(r"^DAS Cape (arrival|departure): *(.+?)\.?$",
                                  row["notes"] or "", re.M):
        if text.lower() == "no call":
            continue
        value = re.sub(r"^(\d\d)-(\d\d)-(\d{4})$", r"\3-\2-\1", text)
        value = re.sub(r"^-(\d\d)-(\d{4})$", r"\2-\1", value)
        yield _reading(event, calls.index(CAPE) + 1, text, value if _bounds(value) else None)


def _call_no(target, item):
    n = item["call_no"]
    _require(type(n) is int and 1 <= n <= len(target["calls"]), "unknown call number")
    return n


def annotations(target, patch):
    """Check worker references against the original packet. Never accept generated geometry."""
    _require(isinstance(patch, dict) and patch.keys() <= {"id", "calls", "dates"}, "invalid patch")
    _require(all(isinstance(patch.get(k, []), list) for k in ("calls", "dates")), "expected arrays")
    calls, dates = {}, []
    for item in patch.get("calls", []):
        _require(isinstance(item, dict), "expected a call object")
        n = _call_no(target, item)
        _require(item.keys() <= {"call_no", "ambiguous", "from_previous", "suggestion"}
                 and len(item) > 1 and n not in calls, "invalid or duplicate call patch")
        if "ambiguous" in item:
            _require(item["ambiguous"] is True, "expected ambiguous=true")
        if "from_previous" in item:
            _require(n > 1 and item["from_previous"] in ("gap", "uncertain"), "invalid link")
        if "suggestion" in item:
            _require(_text(item["suggestion"]), "missing place suggestion")
        calls[n] = item
    for item in patch.get("dates", []):
        _require(isinstance(item, dict), "expected a date object")
        event, text = item["event"], item["text"]
        _require(item.keys() <= {"event", "call_no", "text", "date", "through", "calendar", "qualifier"}
                 and event in ("start", "end", "arrival", "departure"), "invalid date patch")
        n = _call_no(target, item) if event in ("arrival", "departure") else None
        _require(("call_no" in item) == (n is not None) and _text(text), "invalid date evidence")
        evidence = [target.get(k) or "" for k in ("notes", "outcome", "inclusion_note")]
        evidence.append(target["calls"][n - 1] if n else target.get(event + "_date") or "")
        _require(any(text in field for field in evidence), "date evidence missing from packet")
        _require(item.get("calendar") in (None, "Julian", "Gregorian")
                 and ("qualifier" not in item or _text(item["qualifier"])), "invalid date attributes")
        reading = _reading(event, n, text, item["date"], item.get("through"),
                           item.get("calendar"), item.get("qualifier"))
        _require(reading not in dates, "duplicate reading")
        dates.append(reading)
    return calls, dates


def _replace_events(original, replacements):
    replaced = {d[:2] for d in replacements}
    return [d for d in original if d[:2] not in replaced] + list(replacements)


def date_rows(rows, patches):
    """One row per reading, including unparsed wording and competing dates."""
    for row in rows:
        vid = row["id"]
        _, readings = annotations(row, patches.get(vid, {}))
        for d in _replace_events(_defaults(row), readings):
            label = row["calls"][d.call_no - 1] if d.call_no else ""
            yield (vid, d.event, d.call_no, label, d.value, d.through, d.calendar,
                   d.date_text, d.qualifier)


def _read_dates(path, rows):
    by_id = {row["id"]: row for row in rows}
    dates = defaultdict(list)
    for item, where in _records(path, READING_FIELDS):
        vid, event, number = item["voyage_id"], item["event"], item["call_no"]
        _require(vid.isdecimal() and int(vid) in by_id, f"unknown voyage at {where}")
        vid = int(vid)
        calls = by_id[vid]["calls"]
        if event in ("arrival", "departure"):
            _require(number.isdecimal() and 1 <= int(number) <= len(calls)
                     and calls[int(number) - 1] == item["label"], f"stale call at {where}")
            n = int(number)
        else:
            _require(event in ("start", "end") and not number and not item["label"],
                     f"invalid date event at {where}")
            n = None
        style = item["calendar"] or None
        _require(style in (None, "Julian", "Gregorian"), f"invalid calendar at {where}")
        text = item["text"]
        _require(_text(text), f"missing date evidence at {where}")
        try:
            reading = _reading(event, n, text, item["date"] or None, item["through"] or None,
                               style, item["qualifier"] or None)
        except ValueError as error:
            raise ValueError(f"{error} at {where}") from error
        _require(reading not in dates[vid], f"duplicate date at {where}")
        dates[vid].append(reading)
    return dates


def _timeline(row, readings):
    """Collapse each event for storage, but check timeline conflicts before merging alternatives."""
    defaults = list(_defaults(row))
    dates = _replace_events(defaults, readings)
    bounded = [d for d in dates if d.lo_key is not None]
    # Keep the catalogue wording alongside any additional quotes.
    evidence = defaultdict(list)
    for d in defaults:
        evidence[d.event, d.call_no].append(d.date_text)
    for d in readings:
        texts = evidence[d.event, d.call_no]
        if d.date_text not in texts and not any(d[:2] == old[:2] and d.date_text in old.date_text
                                               for old in defaults):
            texts.append(d.date_text)
    events = {}
    for key, texts in evidence.items():
        values = [d for d in bounded if d[:2] == key]
        events[key] = (min((d.lo_key for d in values), default=None),
                       max((d.hi_key for d in values), default=None), "\n".join(texts))

    low = events.get(("start", None), NO_DATE)[0]
    high = events.get(("end", None), NO_DATE)[1]
    reversed_ends = low is not None and high is not None and low > high
    conflict = reversed_ends
    usable = []
    for d in bounded:
        if d.call_no is not None and ((low is not None and d.hi_key < low) or
                                      (high is not None and d.lo_key > high)):
            conflict = True
            continue
        usable.append(d)
    for n in {d.call_no for d in bounded if d.call_no is not None}:
        arrival = events.get(("arrival", n), NO_DATE)[0]
        departure = events.get(("departure", n), NO_DATE)[1]
        if arrival is not None and departure is not None and arrival > departure:
            conflict = True
    if not usable or reversed_ends:
        span = (None, None, "undated")
    else:
        span = (min(d.lo_key for d in usable), max(d.hi_key for d in usable),
                "endpoints" if low is not None and high is not None else "partial")
    return events, (*span, conflict)


SCHEMA = """
CREATE TABLE places(place_id VARCHAR, place_name VARCHAR, place_type VARCHAR, country VARCHAR,
                    longitude DOUBLE, latitude DOUBLE, location_source VARCHAR, notes VARCHAR,
                    name VARCHAR AS (place_name));
CREATE TABLE areas(place_id VARCHAR, longitude DOUBLE, latitude DOUBLE, location_source VARCHAR, notes VARCHAR);
CREATE TABLE calls(voyage_id BIGINT, call_no INTEGER, label VARCHAR, place_id VARCHAR,
                   match_status VARCHAR, from_previous VARCHAR, suggestion VARCHAR,
                   arrival_min INTEGER, arrival_max INTEGER, arrival_text VARCHAR,
                   departure_min INTEGER, departure_max INTEGER, departure_text VARCHAR);
CREATE TABLE voyages(voyage_id BIGINT, %s, source_dirs VARCHAR[],
                     start_min INTEGER, start_max INTEGER, start_text VARCHAR,
                     end_min INTEGER, end_max INTEGER, end_text VARCHAR,
                     first_key INTEGER, last_key INTEGER, time_basis VARCHAR, date_conflict BOOLEAN,
                     call_count INTEGER, mapped_count INTEGER, nationality VARCHAR, service VARCHAR);
""" % ", ".join(f'"{field}" VARCHAR' for field in SUMMARY)

VIEWS = """
CREATE VIEW points AS
SELECT c.voyage_id, c.call_no, c.from_previous, p.longitude AS lon, p.latitude AS lat,
       TRUE AS approximate
FROM calls c JOIN places p USING (place_id)
WHERE p.longitude IS NOT NULL;

CREATE VIEW legs AS
SELECT a.voyage_id, a.call_no AS from_no, b.call_no AS to_no,
       a.lon AS from_lon, a.lat AS from_lat, b.lon AS to_lon, b.lat AS to_lat,
       a.approximate OR b.approximate AS approximate
FROM points a JOIN points b ON a.voyage_id = b.voyage_id AND b.call_no = a.call_no + 1
WHERE b.from_previous = 'ordered';
"""

EXPORT = """
WITH routes AS (
    SELECT p.voyage_id,
           list(struct_pack(lon := p.lon, lat := p.lat, approximate := p.approximate,
                            break_before := l.to_no IS NULL) ORDER BY p.call_no) AS route
    FROM points p LEFT JOIN legs l ON p.voyage_id = l.voyage_id AND p.call_no = l.to_no
    GROUP BY p.voyage_id
)
SELECT v.* EXCLUDE (notes), coalesce(r.route, []) AS route
FROM voyages v LEFT JOIN routes r USING (voyage_id)
ORDER BY first_key NULLS LAST, voyage_id
"""


def _populate(db, rows, gazetteer_path, patches, dates_path, affiliations_path):
    places, aliases = gazetteer(gazetteer_path, rows)
    areas = _areas(gazetteer_path.with_name("areas.csv"), places)
    dates = _read_dates(dates_path, rows) if dates_path else None
    affiliations = _affiliations(affiliations_path, rows) if affiliations_path else {}
    calls, voyages = [], []
    coverage = Counter()
    for row in rows:
        vid = row["id"]
        changes, readings = annotations(row, patches.get(vid, {}))
        if dates is not None:
            originals = _replace_events(_defaults(row), readings)
            evidence = Counter((d.event, d.call_no, d.date_text) for d in originals)
            readings = dates[vid]
            _require(evidence == Counter((d.event, d.call_no, d.date_text) for d in readings),
                     f"stale date evidence for voyage {vid} in {dates_path}")
        # Apply reviewed SQLite dates only after checking the original evidence.
        if updates := row.get("catalogue_updates"):
            row = dict(row, **updates)
            revised = row["catalogue_dates"]
            replaced = {d[:2] for d in revised}
            readings = [d for d in readings
                        if d.event + "_date" not in updates and d[:2] not in replaced]
            # A withdrawn visit date stays in the notes, outside this passage.
            readings.extend(d for d in revised if d.value is not None)
        events, span = _timeline(row, readings)
        mapped = 0
        for n, label in enumerate(row["calls"], 1):
            change = changes.get(n, {})
            specific = aliases.get((f"{vid}.{n}", label))
            choices = {aliases[s, label] for s in row["source_dirs"] if (s, label) in aliases}
            ambiguous = change.get("ambiguous") or len(choices) > 1
            pid = specific or (next(iter(choices)) if choices and not ambiguous else None)
            status = "matched" if pid else "ambiguous" if ambiguous else "unresolved"
            mapped += int(pid is not None and places[pid][4] is not None)
            link = change.get("from_previous", "ordered" if n > 1 else None)
            calls.append((vid, n, label, pid, status, link, change.get("suggestion"),
                          *events.get(("arrival", n), NO_DATE), *events.get(("departure", n), NO_DATE)))
        nationality, service = affiliations.get(vid, (None, None))
        voyages.append((vid, *(row[k] for k in SUMMARY), row["source_dirs"],
                        *events.get(("start", None), NO_DATE), *events.get(("end", None), NO_DATE),
                        *span, len(row["calls"]), mapped, nationality, service))
        coverage["nationality"] += int(nationality is not None)
        coverage["service"] += int(service is not None)
        coverage[span[2]] += 1
        coverage["date_conflicts"] += int(span[3])
        coverage["mapped_calls"] += mapped
        coverage["with_points"] += int(mapped > 0)
    db.execute("BEGIN")
    db.execute(SCHEMA)
    for table, records in [("places", list(places.values())), ("areas", areas),
                           ("calls", calls), ("voyages", voyages)]:
        if records:
            # Bind one array per column to avoid converting a Python object per cell.
            # Generated compatibility columns follow the stored fields.
            types = db.table(table).types[:len(records[0])]
            params = ", ".join(f"unnest(?::JSON::{t}[])" for t in types)
            columns = [json.dumps(col, ensure_ascii=False) for col in zip(*records)]
            db.execute(f"INSERT INTO {table} SELECT {params}", columns)
        coverage[table] = len(records)
    db.execute(VIEWS)
    db.execute("COMMIT")
    return coverage


def build(rows, gazetteer_path, patches, output, run=None, dates_path=None, affiliations_path=None):
    try:
        import duckdb
    except ImportError:
        raise ValueError("install the optional dependency with pip install -e '.[extract]'") from None
    _require(not output.exists(), "use a new output directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp) / "extract"
        root.mkdir()
        with closing(duckdb.connect(str(root / "voyages.duckdb"))) as db:
            coverage = _populate(db, rows, gazetteer_path, patches, dates_path, affiliations_path)
            parquet = str(root / "voyages.parquet")
            db.execute(f"COPY ({EXPORT}) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)", [parquet])
            ids = db.execute("SELECT voyage_id FROM read_parquet(?) ORDER BY voyage_id", [parquet])
            _require([i for i, in ids.fetchall()] == [r["id"] for r in rows], "export ID mismatch")
            count, legs = db.execute("""
                SELECT count(*) FILTER (WHERE len(route) != mapped_count),
                       sum(len(list_filter(route, x -> NOT x.break_before)))
                FROM read_parquet(?)""", [parquet]).fetchone()
            coverage["legs"] = db.execute("SELECT count(*) FROM legs").fetchone()[0]
            _require(not count and (legs or 0) == coverage["legs"], "export route mismatch")
            db.execute("""COPY (SELECT label, count(*) OVER (PARTITION BY label) AS visits,
                               voyage_id AS example_id, call_no, suggestion
                               FROM calls WHERE place_id IS NULL
                               QUALIFY row_number() OVER (PARTITION BY label ORDER BY
                                   suggestion IS NULL, voyage_id, call_no) = 1
                               ORDER BY visits DESC, label)
                          TO ? (HEADER, FORMAT CSV)""", [str(root / "unmatched.csv")])
        result = {"schema_version": 2, "built": date.today().isoformat(), "run": run, "coverage": coverage}
        _write(root / "build.json", result)
        root.rename(output)
    return {"output": str(output), **result}
