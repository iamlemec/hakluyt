# Hakluyt gazetteer

## Live gazetteer

**Hakviz displays 5,413 of 6,187 calls (87.5%) across 2,284 voyages.**
This includes 4,726 route points after [passages2](../data/gazetteer/drafts/passages2-review.md)
and 687 calls shown at [area centers](../data/gazetteer/areas.csv).
The [offline build](../build/hakluyt/build.json) covers *Principal Navigations*,
volumes I–XVI. All points represent approximate areas. Calls include
repeat visits and separate ships in a fleet.

| Call result | Calls | Share | Place IDs |
| --- | ---: | ---: | ---: |
| Point with coordinates | 4,726 | 76.4% | 1,281 |
| Point without coordinates | 443 | 7.2% | 182 |
| Area with display center | 687 | 11.1% | 222 |
| Area without display center | 2 | <0.1% | 2 |
| No accepted identification | 329 | 5.3% | — |

Of 3,301 voyages, 1,981 have points for all (1,540) or some (441) calls.
Another 518 have calls but no points, and 802 have no recorded calls.
The build counts 2,384 ordered legs on 913 voyages. Of these, 100 share
one marker at both ends, as when two banks use the same river point.
Another 1,172 ordered pairs lack a point at one or both ends. The remaining
132 have a gap or uncertain order.

## Atlas names

[places.csv](../data/gazetteer/places.csv) holds one row per `place_id`,
including the standardized `place_name` and `place_type`. Historical call
labels link to these IDs through [aliases.csv](../data/gazetteer/aliases.csv).
A `point` can use a representative marker, including most rivers, bays,
estuaries, localities and smaller islands. An `area` spans a country,
region, long coastline, large island or dispersed group. For example,
Sierra Leone Coast is an area and Sierra Leone River Estuary is a point.
Type alone gives no assurance that the site can be located.

Keep [display centers](EXTRACTION.md#locations) separate from route points.
Hakviz marks them with rounded squares. Ophir and Galvão’s Upper India
remain unlocated.

Join by ID. The first naming pass found [95 names](../data/gazetteer/runs/atlas1/duplicates.csv)
across multiple IDs. [Nine](../data/gazetteer/runs/atlas1/shared-names.csv)
had both mapped and unmapped calls. Check the feature and evidence
before reusing any coordinates.

## Why points are missing

**1,132 of the 1,461 calls without route points already have a place ID.** Use the
[route query](#rank-gaps-by-route) to find them. The other 329 appear in
[unmatched.csv](../build/hakluyt/unmatched.csv) under 263 labels, with
252 calls flagged `ambiguous` and 77 `unresolved`.

### Historical inventory · 17 December 2026

The two tables below describe the [3,250 gaps](../data/gazetteer/runs/gaps-2026-12-17.csv)
before `passages1` and `passages2`. Use the categories to interpret evidence.
Check each call against the current build before assigning work.

| What the record supports | Calls without points | Examples |
| --- | ---: | --- |
| Country, region or stretch of coast | 478 | England (130), Spain (40) |
| Island or group without a narrower call | 239 | Iceland (43), Canary Islands (16) |
| Extended waterway or route without a fixed stop | 153 | St. Johns River (19), Río de la Plata (15) |
| Locality known, position within it unspecified | 293 | Tagrin (7), Cedros Island shore (5) |
| Historical site uncertain, disputed or shifted | 365 | Fort Caroline (44), Orwell Wands (13) |
| Specific feature lacks a suitable point record | 396 | Texel Roads (20), Point Icacos (13) |
| No ID, descriptive label or nearby landmark only | 1,024 | Island three miles from Bantam (4) |
| No ID, named or proposed feature unconfirmed | 302 | Frisland (9), Alcatrarsa (6) |

The inventory counts each unmapped call once. Reasons are judgments based
on the feature and notes for each [place ID](../data/gazetteer/places.csv).
Where several apply, the table gives the main one. The last two rows
describe labels without IDs. Even an unnamed landing can mention a known region.
Use voyage and call number to check the [original readings](../data/gazetteer/runs/full1/calls.csv)
and `review_row` for [later decisions](../data/gazetteer/runs/full1/revision/reviewed.csv).

### Where to look

These seven modern countries accounted for 923 of the 1,924 identified
calls without points in the 17 December inventory. It combined country
names and codes.

| Country | Mapped | Name only | Most common reason for missing points |
| --- | ---: | ---: | --- |
| United Kingdom | 496 | 251 | Region or coast (151) |
| United States | 92 | 179 | Historical location uncertain (105) |
| Canada | 84 | 133 | No suitable point record (65) |
| Spain | 219 | 96 | Region or coast (54) |
| Venezuela | 42 | 93 | Historical location uncertain (39) |
| Mexico | 70 | 88 | Local position unspecified (32) |
| Russia | 109 | 83 | No suitable point record (59) |

For calls without IDs, look by voyage or volume (`source_dirs`).
Ulloa’s two routes (8505 and 8506) lacked points for 68 of 74 calls
in the inventory. After passages2 only ten lack points.

## What works

- **Look beyond unmatched labels.** In [passages2](../data/gazetteer/drafts/passages2-review.md),
  904 of the 1,362 calls that gained coordinates already had an ID.
  Compare accounts of the same passage. Four craft on Ralegh’s 1595
  expedition (10882–10885) went from 13 to 66 mapped calls out of 74.
- **Track each vessel.** [Ingram](../sources/hakluyt_vol11/principal-navigations-vol-11.txt#L12158)
  says the Richard of Arundell stayed outside the Benin bar (`101.9`).
  The pinnace and ship’s boat continued upriver to Goto (`102.7` for
  the pinnace). Look for transfers, separations and reunions before
  sharing a call across a fleet.
- **Test the strongest rival against the route.** For [Muskle Cove](../data/gazetteer/drafts/passages2.json#L6133),
  the next run was ten leagues northwest by west. From modern Mussel Bay
  the next stop lay only 3½ nautical miles east. All three ships kept the
  historical name and lost the misleading marker. Record what would
  distinguish the remaining candidates.
- **Check the original wording.** On 8499 and 8832, Xalisco was the
  [next stop](../sources/hakluyt_vol16/principal-navigations-vol-16.txt#L16891)
  after Acapulco. [Batch 452](../data/gazetteer/runs/full1/452/proposals.json)
  also missed the explicit [Ulloa departure](../sources/hakluyt_vol14/principal-navigations-vol-14.txt#L12235)
  and [Gualle return](../sources/hakluyt_vol14/principal-navigations-vol-14.txt#L14458).
  If a number or direction decides the case, compare the scan and other
  editions. For [8836 and 8837](../data/gazetteer/drafts/passages2.json#L11862)
  the English and Portuguese texts differ by eight degrees of latitude.
- **Match the feature.** A town can represent an ordinary port call.
  Texel Roads needed evidence for the anchorage offshore. Its point
  serves 20 calls. Fort Caroline still lacks a secure site for 45 calls.
  Its modern memorial cannot locate the original fort.
- **Keep identity and coordinates separate.** Cite the reading in
  [aliases.csv](../data/gazetteer/aliases.csv) and the geography in
  [places.csv](../data/gazetteer/places.csv). Follow the
  [scope rules](EXTRACTION.md#locations). Check [earlier open questions](../data/gazetteer/runs/full1/revision/follow-up.csv)
  against the live aliases.

**Sierra Leone** and **Sierra Leona** illustrate the value of local clues.
Of 59 calls after passages2, 26 map to Kroo Bay and 25 to the estuary,
including all six labelled exactly “Sierra Leone”. The
[account](../sources/hakluyt_vol14/principal-navigations-vol-14.txt#L8604)
and [sailing directions](../sources/hakluyt_vol16/principal-navigations-vol-16.txt#L2663)
support the haven. Three calls map to the Banana Islands and one to
Cape Mount Bay. Four remain without points.

The [refinement pilot](../data/gazetteer/runs/narrow1/results.md) identified
the estuary for the Clifford and Red Dragon. Only **1 of 50** random broad
calls yielded a point, Saut Maripa at `8537.2`.

## Expedition research

Give Codex the [research coordinator prompt](../prompts/gazetteer_coordinator.md).
It chooses targets, sends fresh subagents to research them on your Codex
plan and collects their findings in one draft for review. The
[three-expedition pilot](../prompts/gazetteer_expeditions.md)
[identified 52 of 68 calls](../data/gazetteer/drafts/expeditions1.json).

Run these offline commands from the repository root with the
[current build](EXTRACTION.md#offline-build).

```sh
gazetteer() { .venv/bin/python -m hakluyt.gazetteer "$@"; }
gazetteer queue --limit 10
gazetteer voyage 9
gazetteer call 9.8
gazetteer call 9.16 --find "south of Baya"
gazetteer find Gorriti --country UY
gazetteer near 9.7 --km 30 --feature island --bearing NW
```

- `queue` groups by expedition, falling back to individual voyages.
  `possible_legs` assumes every unidentified call gains a point. Repeated
  labels break ties. The count includes adjacent gaps only once.
- `voyage` lists the route, fleet and source ranges. `call` adds nearby
  calls, parallel readings, source excerpts and prior research. Matches
  are leads. One inventory section can contain unrelated voyages.
  Try `--find` with period spellings and check the cited text directly.
- `find` searches live names, IDs and aliases. For GeoNames it searches
  the specified country archive or falls back to `cities5000.zip`.
  `near` takes a mapped call or place ID. It searches one country archive,
  using the anchor's two-letter code unless you give `--country`. Repeat
  across borders. Both accept `--feature` to filter GeoNames. Bearings run
  clockwise from north, with a default tolerance of 22.5 degrees.

### Check earlier decisions

`call` shows live aliases and earlier batch research. Local deferrals
stay in the [draft files](../data/gazetteer/drafts/). Search by exact
call number before repeating a search. For example, with `jq` installed,
this finds both reviews of Candish’s unnamed harbour.

```sh
jq --arg id 8644.13 '.decisions[] | select((.calls // []) | index($id)) |
  {file: input_filename, source, note}' data/gazetteer/drafts/*.json
```

After passages2, all 125 unidentified calls adjacent to a mapped call
in confirmed order already had a cited deferral. Give the next researcher
the strongest rival and the missing evidence, such as a bearing, a
different ship’s journal or a chart predating a change of channel.

### Rank gaps by route

`queue` covers calls without an ID. For identified points, run this query
on `build/hakluyt/voyages.duckdb` read-only. It counts only ordered links
to neighbours already mapped. Change `'point'` to `'area'` to find broad
readings worth narrowing one call at a time. The example is one call
to start with. Check all visits before changing shared coordinates.

```sql
WITH route AS (
  SELECT c.*, p.place_type, p.longitude,
         lag(p.longitude) OVER w AS prev_lon,
         lead(p.longitude) OVER w AS next_lon,
         lead(c.from_previous) OVER w AS next_order
  FROM calls c LEFT JOIN places p USING (place_id)
  WINDOW w AS (PARTITION BY voyage_id ORDER BY call_no)
)
SELECT place_id, count(*) AS visits,
       countif(from_previous = 'ordered' AND prev_lon IS NOT NULL)
       + countif(next_order = 'ordered' AND next_lon IS NOT NULL) AS possible_legs,
       min(voyage_id || '.' || call_no) AS example
FROM route
WHERE place_type = 'point' AND longitude IS NULL
GROUP BY place_id
ORDER BY possible_legs DESC, visits DESC, place_id
LIMIT 10
```

For example, [Ocaywita](../sources/hakluyt_vol15/principal-navigations-vol-15.txt#L320)
and [Murrecotima](../sources/hakluyt_vol15/principal-navigations-vol-15.txt#L421)
each sit between mapped stops on four craft. For Ocaywita, identifying
the preceding river Europa would help distinguish two reaches. For
Murrecotima, look for an early chart of the islands near the Caroní.
The modern channels may have shifted.

### Draft decisions

**Keep the SQLite route verbatim.** Each nonblank line of `voyages.route`
is a call, numbered from 1. Changing a spelling or reordering calls can
invalidate the reviewed extraction and existing aliases. Leave
`data/hakluyt.sqlite`, `data/das.sqlite` and source databases alone.

In [aliases.csv](../data/gazetteer/aliases.csv), a `scope` of
`voyage_id.call_no` plus the exact `label` takes precedence over
[source defaults](EXTRACTION.md#locations). For example, the Bark
Clifford's eighth call still reads “Greene Island” in SQLite. The alias
for `9.8` links that label to `isla-gorriti`. A separate alias covers
`8664.8` on the Red Dragon. Hakviz gets the name Isla Gorriti and its
coordinates from one row in [places.csv](../data/gazetteer/places.csv)
via the offline build. Other uses of the label are unaffected.

Use `propose` to record decisions in `data/gazetteer/drafts/NAME.json`.
It takes the label from the call and preserves the prior reading when
replacing an alias. Use one fresh draft name for the whole run. Substitute
the actual call, place ID, citation and note in this example.

```sh
gazetteer propose NAME VOYAGE.N --place ID --source "Citation" --note "Evidence and uncertainty"
gazetteer review NAME --voyages VOYAGE --details
```

Every decision needs `--source` and `--note`. Use `--place ID` to link or
correct specific calls, `--new ID` to create and link a place, or `--defer`
to leave the calls unchanged. Supply `--type area` or `--type point` and
`--name` for new places. Coordinates are optional for points.

To add or correct coordinates for **all calls sharing a point**, omit
call numbers and use `--locate ID`. Use `--geonames NUMBER` with a country
archive or `--coords LON LAT --location-source CITATION`. Inspect
`coordinate_calls` for effects on other voyages. If the evidence narrows
only some calls, relink those calls instead. For example, `9.6` and
`8664.6` now link “Sierra Leona” to `sierra-leone-estuary`. The broader
Sierra Leone Coast record remains an area without coordinates.

Read the draft and check `review` before publishing. To revise a decision,
edit its entry in the draft and repeat `review`. Keep inputs fixed.
Only `gazetteer apply NAME` publishes this draft to the live CSV pair.
After approval and publication, [refresh the build](EXTRACTION.md#offline-build).

## Research batches

For existing IDs, `python -m hakluyt.gazetteer classify atlas2 1` previews
the first batch of the [naming pass](../prompts/gazetteer_classify.md).
Use a fresh run name. Omit the batch number to process all places and
add `--send` for paid requests without lookups. Review the resulting
`names.csv` in the run directory. Apply approved names and types by
`place_id` in `places.csv`, then [rebuild](EXTRACTION.md#offline-build).

Use the [paid API coordinator](../prompts/gazetteer_api_coordinator.md)
with a fresh run name and the [current build](EXTRACTION.md#offline-build).
Keep inputs fixed.
By default the CLI researches unidentified calls, sampling 100 labels
absent from live aliases, up to five per batch. Use `--all` to include
deferred calls and known spellings.

```sh
python -m hakluyt.gazetteer prepare research1 --size 5
python -m hakluyt.gazetteer research research1 1
```

To [refine](../prompts/gazetteer_refine.md) broad matches without points,
sample **calls** from the first three gap categories. `--control` reserves
all calls for those IDs as extra cases outside the draw. `--exclude RUN`
skips previous assignments by call in this mode and by label otherwise.

```sh
python -m hakluyt.gazetteer prepare refine2 --refine data/gazetteer/runs/gaps-2026-12-17.csv \
  --size 50 --seed 20261217 --control sierra-leone sierra-leone-2
```

Use the chosen run name throughout. Every proposed refinement gets an
audit. **Stop at `finish` for refinements.** Check `previous_id` and
`result` in `calls.csv`. A retained call keeps its original ID.

[Ranking](../hakluyt/geography.py) uses reviewed places and [GeoNames](https://download.geonames.org/export/dump/)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Keep country
archives such as `GB.zip`, the fallback `cities5000.zip` and the optional
[Natural Earth coastline](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_coastline.geojson)
in `data/gazetteer/reference/`. The [selector](../prompts/gazetteer_select.md)
judges identity and point separately. Python takes coordinates only from
the chosen record.

Only `classify`, `research`, `select` and `audit` can send paid requests. They require
`--send` and `OPENAI_API_KEY`. Omit `--send` to preview. Give batch numbers
after the run name to limit a stage. Audit batches have separate numbers.

```sh
python -m hakluyt.gazetteer research research1 --send
python -m hakluyt.gazetteer rank research1
python -m hakluyt.gazetteer select research1 --send
python -m hakluyt.gazetteer audit research1 --send
python -m hakluyt.gazetteer finish research1
```

Use `progress research1` for coverage and usage. Check billing before
`--retry`. Use `--correction fix.md` for a replacement reply.
Review `calls.csv`, `warnings.json` and `checked.json` in
`data/gazetteer/runs/research1/`. For an approved draft of unidentified calls,
run `python -m hakluyt.gazetteer accept research1`. It rechecks and appends
the CSV pair, leaving deferrals without aliases. Repeat `accept` if the
write was interrupted. Check `accepted.json` and [refresh the build](EXTRACTION.md#offline-build)
before starting another run.
