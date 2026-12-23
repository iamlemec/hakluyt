# Map and timeline extraction

The current Hakluyt map and timeline are in `build/hakluyt/`. Everything
in that directory is generated. The [SQLite catalogue](SCHEMA.md) holds
corrected voyage dates. The gazetteer holds the [original date readings](#date-readings)
and [place matches](GAZETTEER.md#live-gazetteer).

The offline build keeps every voyage. Hakviz exports only voyages with a
usable date span and at least two mapped calls, including area centers
and return visits.

## Offline build

From the repository root, install DuckDB once in the project virtual
environment with `python -m pip install -e '.[extract]'`.

To create `build/hakluyt/` from the reviewed extraction, run

```sh
python -m hakluyt.extract build hakluyt --out build/hakluyt
```

**The output directory must be new.** To refresh an existing build,
use `--out build/hakluyt-next`, check its `build.json`, then replace
`build/hakluyt/` with the verified directory. Keep the current build in
place while a gazetteer run still uses it.

The first `hakluyt` selects the extraction by directory name. The path
after `--out` sets the destination. The builder reads five inputs.

1. `data/extraction/hakluyt/run.json` records the absolute path to the
   **catalogue**, `data/hakluyt.sqlite`. The builder opens it read-only.
   A named run already selects its catalogue, so omit `--db`.
2. The **accepted readings** for dates, route flags and place suggestions
   are in `data/extraction/hakluyt/N/accepted.json` for batches 1–133.
   The builder checks the catalogue evidence against the run and each
   batch before applying them.
3. The run's `dates` field points to the **date readings** in
   [dates.csv](../data/gazetteer/dates.csv). Use `--dates PATH` to
   override that path for one build.
4. The **live gazetteer** stores places and coordinates in
   [places.csv](../data/gazetteer/places.csv) and links historical labels
   to them in [aliases.csv](../data/gazetteer/aliases.csv).
   The builder looks for `aliases.csv` and optional [areas.csv](../data/gazetteer/areas.csv)
   beside the selected places file, including with `--places PATH`.
5. The run's `affiliations` field points to [affiliations.csv](../data/affiliations.csv).
   Supply one row per Hakluyt-only `voyage_id`, even when both fields are blank.
   Use `--affiliations PATH` to select a file for one build. Without a configured
   or supplied file, both columns stay null.

After editing the inputs, repeat the build and run `bun run data` in Hakviz
to refresh its local catalogue. Neither step needs a network connection,
API key, research sessions or previous build. The
[date conflict report](../data/extraction/hakluyt/date-conflicts.csv)
records the 13 conflicts found on 15 December 2026, before the
[catalogue review](../data/extraction/hakluyt/assignment.md#18-december-2026--date-review).
Each build computes `date_conflict` afresh and leaves the report unchanged.

### Generated files

| File | Contents |
| --- | --- |
| `voyages.duckdb` | `voyages`, `calls`, `places` and `areas` tables plus `points` and `legs` views |
| `voyages.parquet` | Summary columns, citations and embedded routes, ordered by first date and ID. Long `notes` stay in DuckDB. |
| `unmatched.csv` | One row per label with unidentified calls, ordered by their count. Includes an example voyage, call number and any suggested identification. |
| `build.json` | Schema version, build date, run name at build time and coverage. A baseline build has a null run name. |

The builder checks the exported voyage IDs, point counts per voyage and
total connected legs before publishing the directory. The run was originally
called `hakluyt1`, so an earlier `build.json` may still show that name.

### Baseline without accepted readings

Omitting the run name uses the catalogue and gazetteer alone. For example,
`python -m hakluyt.extract build --out build/baseline` uses
`data/hakluyt.sqlite` by default. Add `--db data/das.sqlite` for a DAS
baseline. This skips the accepted visit dates and route flags,
so even the same calls and coordinates can produce different map lines.

**15 December 2026 offline baseline.** The combined catalogue included 11,468
voyages and 31,406 calls. Both endpoints are dated on
8,001 voyages. Another 1,292 have partial dates and 2,175 have no usable bounds.
Eleven voyages have date conflicts. These figures precede API review.

## Read the map

This selects entire itineraries overlapping 1590 without joining any tables.

```sql
SELECT voyage_id, title, time_basis, route
FROM 'build/hakluyt/voyages.parquet'
WHERE first_key <= 15901231 AND last_key >= 15900101;
```

`route` is an ordered list of structs with `lon`, `lat` (WGS84 degrees),
`approximate` and `break_before` (booleans). Start a new line at each true
`break_before`, including the first point. Keep single points and repeated
visits. An empty list means no route points. A line shows call order only.

For arrivals reported in 1590, open `build/hakluyt/voyages.duckdb` and query
the calls directly.

```sql
SELECT voyage_id, call_no, label, arrival_text
FROM calls
WHERE arrival_min <= 15901231 AND arrival_max >= 15900101;
```

## DuckDB schema

Version 2 stores dates on the voyage or call they describe. Rebuild from
SQLite and any accepted run to upgrade. Existing worker replies still apply.

IDs are `BIGINT`, except text place IDs. Ordinals, counts and date keys
are `INTEGER`, coordinates are `DOUBLE`, and other fields are text unless
marked. Unknown scalar values stay null.

| Table and key | Other columns |
| --- | --- |
| `voyages` · `voyage_id` | `title`, `record_scope`, `ship_name`, `ship_type`, `expedition`, `flag`, `captain`, `master`, `purpose`, `outcome`, `collection`, `source_dirs` (text list), `inclusion_note`, `notes`, `references` |
| | `start_min`, `start_max`, `start_text`, `end_min`, `end_max`, `end_text` |
| | `first_key`, `last_key`, `time_basis`, `date_conflict` (boolean), `call_count`, `mapped_count`, `nationality`, `service` |
| `calls` · `(voyage_id, call_no)` | `label`, `place_id`, `match_status`, `from_previous`, `suggestion` |
| | `arrival_min`, `arrival_max`, `arrival_text`, `departure_min`, `departure_max`, `departure_text` |
| `places` · `place_id` | `place_name`, `place_type`, `country`, `longitude`, `latitude`, `location_source`, `notes`, plus generated `name` |
| `areas` · `place_id` | `longitude`, `latitude`, `location_source`, `notes` |

Count voyages before joining calls by `voyage_id`. A fleet counts once.
Join places by `place_id`. Call numbers start at 1 within each voyage.

`nationality` gives the historical affiliation of the vessel or fleet.
`service` names the polity or community directing the passage. Arrows
preserve changes of control in order. Both fields are independent of `flag`.
Blanks and mixed-source voyages yield nulls. See the
[affiliation review](../data/extraction/affiliations/review.md) for evidence and uncertainties.

### Locations

Each nonblank route line gives one call. In `places.csv`, give each
`place_id` a standardized `place_name` and an [atlas type](GAZETTEER.md#atlas-names)
in `place_type`. Use `country` as a modern locator where applicable.
Cite the geography in `location_source`. Start `notes` with a brief
description of the feature and preserve historical readings and uncertainty.

For a `point`, supply both coordinates or leave both blank. Leave them
blank for an `area`. The `points` view marks all coordinates as approximate.
DuckDB computes `name` from `place_name` for Hakviz.

Use `areas.csv` for approximate display centers. Give one row per area ID
with a geographic source. Leave both coordinates blank if the area cannot
be located. Without the file the `areas` table stays empty. Hakviz includes
centers in its mapped call filter. The build's `mapped_count`, `mapped_calls`,
`with_points`, legs and Parquet routes still count only points.

In `aliases.csv`, cite the reading of the historical name in
`identification_source`. Match the original label exactly within a source
directory. A trailing `*` in `scope` matches a directory prefix. Use
`9768.1` for an exception applying only to voyage 9768, call 1. A subset
that omits voyage 9768 skips this exception. If present, the call number
and label must still agree. Check every occurrence before widening the scope.

Conflicting matches and worker flags leave calls `ambiguous` unless a
specific exception resolves them. Unmatched calls stay `unresolved`.
Check suggestions against a cited location before adding an alias.
Rebuild after edits without repeating API calls.

An identified place without coordinates counts as matched. It produces no
route point and no entry in `unmatched.csv`. The [coverage report](GAZETTEER.md#live-gazetteer)
includes these calls, such as Fort Caroline, alongside unidentified calls.

`points` contains mapped visits. `legs` connects call *n* to *n + 1* only
when both have points and the latter has `from_previous = 'ordered'`.
A gap, uncertain order or missing point breaks the line.

### Dates

Each event has inclusive `_min` and `_max` bounds and the original wording
in `_text`. The SQLite fields `start_date` and `end_date` supply `start_text`
and `end_text`. Additional quotes appear on separate lines. Unparsed text
keeps null bounds. A day has equal bounds. Months and years span their
first through last day.

Unresolved competing readings share one range from the earliest lower bound to the
latest upper bound. A search can match the gap between alternatives.
Sort by reported `year * 10000 + month * 100 + day` using
astronomical years (1 BCE = 0). These keys support filtering across eras.
Use calendar arithmetic for elapsed time.

Keep voyage endpoints independent of visit dates. For example, the DAS
Cape dates on voyage 553 (DAS 5672.1) put call 2 on 18 April–1 May 1675.
Both voyage endpoints remain unknown.

Use `first_key` and `last_key` for the outer bounds of usable readings
across the voyage and its calls. Set `time_basis` to `endpoints`
when both ends are bounded, `partial` for other dated evidence or `undated`
without a usable span.
Flag reversed endpoints, reversed visits and calls outside the endpoints.
Keep the readings, omit outlying calls from the span and leave the span
empty for reversed endpoints.

### Date readings

[dates.csv](../data/gazetteer/dates.csv) preserves the 3,769 original
Hakluyt readings, including competing dates and unparsed wording.
Accepted readings replace catalogue defaults for the same event. The
builder checks events, call labels and quoted text against the extraction.

| Fields | Contents |
| --- | --- |
| `voyage_id`, `event` | Voyage ID and `start`, `end`, `arrival` or `departure`. |
| `call_no`, `label` | One-based call number and exact route label for a visit. Both are empty for voyage endpoints. |
| `date`, `through` | Date at the supported precision, such as `1516`, `1516-04`, `1492-08-03` or `443 BCE`. The optional range end is inclusive. |
| `calendar` | `Julian` or `Gregorian` where specified. |
| `text`, `qualifier` | Original wording and any qualification. |

The catalogue holds corrected endpoints, explanations in `notes` and
citations in `references`. The run's `date_backport` entry records the
revised catalogue digest and each reviewed voyage's original batch.
The builder verifies the original packets, receipts and CSV before using
the revised catalogue fields. For visit dates and competing endpoints,
`date_backport.dates` uses the same readings as a batch annotation, with
quotes checked against the revised SQLite row. A null date here withdraws
that event from the timeline while its evidence remains in the catalogue.

After accepting all batches, `python -m hakluyt.extract dates RUN` writes
`data/gazetteer/dates.csv` and records its path in `run.json`. It refuses
to overwrite an existing file. Use `--out PATH` for another extraction.
Runs without a configured CSV use their accepted readings directly.
Baseline builds use the catalogue alone for dates.

## Batched interpretation

For a new interpretation run, start with the
[map extraction coordinator](../prompts/extract_coordinator.md).
To reuse the accepted Hakluyt readings, follow the [offline build](#offline-build).
The [extraction CLI](../hakluyt/extract.py) sends each batch to the
[map extraction worker](../prompts/extract_worker.md) to check dates,
doubtful links and place clues. The [DuckDB and Parquet builder](../hakluyt/columnar.py)
supplies the summary and coordinates. Worker replies cannot add calls or coordinates.

```sh
python -m hakluyt.extract estimate --size 25
python -m hakluyt.extract prepare map1
python -m hakluyt.extract batch map1 1
python -m hakluyt.extract batch map1 1 --send
python -m hakluyt.extract accept map1 1
python -m hakluyt.extract progress map1
python -m hakluyt.extract prepare map1 --remaining --size 25
```

Only `batch --send` initiates a paid request. Set `OPENAI_API_KEY` for it.
The pilot samples eight voyages across the catalogue. Use `--size` to
change the pilot size and `--max-chars` to change the 40,000-character
packet limit. Inspect the pilot directly. Choose the remaining size from
its quality and [measured usage](INGESTION.md#size-the-remaining-batches).

Repeat `batch`, review the summary and `accept` for each remaining batch.
Each has a fresh `data/extraction/map1/N/session.json`. Rerunning `batch`
reads a saved reply. Use that session path for [corrections](INGESTION.md#corrections).
Check billing before retrying an empty session with `--retry --send`.
Acceptance saves annotations locally and never writes to the catalogue.

After all batches are accepted, run
`python -m hakluyt.extract build map1 --out build/map-reviewed`.
Changed packet evidence or missing receipts block the reviewed build.

## Cost estimate

For the [default Hakluyt catalogue](#hakluyt-only), budget about $5.58
with corrections. The estimate below covers the combined catalogue.
Offline builds cost $0 in API calls.

On 15 December 2026 the eight-voyage pilot plus batches of up to 25 gave
460 requests. Counting packet and instruction text locally with
`o200k_base` gave 2.32 million input tokens (3.7 characters per token).
The CLI uses that ratio. The [Standard rates](https://developers.openai.com/api/docs/pricing)
for `gpt-6.2-sol` were $2 per million ordinary input tokens, $0.10 for
cache reads, $2.50 for 30-minute writes and $10 for output. Allow $5.81
for input by pricing all of it as writes.

| Assumed output tokens per voyage, including reasoning | First pass | With 20% allowance |
| ---: | ---: | ---: |
| 50 | $11.54 | $13.85 |
| 100 | $17.28 | $20.73 |
| 200 | $28.75 | $34.50 |

For comparison, [DAS remainder interpretation](LOGS.md#api-usage) used
about 221 output tokens per added voyage, including follow-ups. This
narrower task needs only an ID for unchanged voyages. The eight-voyage
pilot has about 2,100 input tokens and would cost about $0.013 at the
middle assumption. Use `estimate --output-per-voyage N` to vary it.
After the pilot, use `progress` for recorded tokens and estimated spend.
Recheck at the chosen batch size. Allow separately for lost replies,
coordinator work and any external place research.

### Hakluyt only

The 15 December 2026 subset `data/hakluyt.sqlite` contains the 3,301
voyages attested by volumes I–XVI, including 20 also attested by DAS.
`estimate` and the initial `prepare` use this catalogue by default.
To select a different catalogue, pass `--db PATH` to both commands.

The same batch sizes give 133 requests and 538,868 locally counted input
tokens. At 100 output tokens per voyage, allow **$4.65 for the first pass
or $5.58 with corrections**. At 50–200 output tokens the corresponding
range with the 20% allowance is $3.60–$9.54. The CLI's character estimate
gives $4.80 before corrections. Place research is separate. See the
[live gazetteer](GAZETTEER.md#live-gazetteer) for coverage and the
[offline build](#offline-build) to regenerate the map.
