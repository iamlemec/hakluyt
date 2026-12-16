# Hakluyt gazetteer

## Live gazetteer

On 16 December 2026 the first full run joined the pilot and two smaller
accepted batches in [places.csv](../data/gazetteer/places.csv) and
[aliases.csv](../data/gazetteer/aliases.csv).

| Stage | Place records | Aliases | Identified calls | Mapped calls |
| --- | ---: | ---: | ---: | ---: |
| First 100 labels | 69 | 104 | 502 | 357 |
| After both additional batches | 73 | 190 | 588 | 442 |
| After the full run | 1,405 | 4,411 | 4,809 | 2,875 |

The [reviewed full run](../data/gazetteer/runs/full1/revision/README.md)
added 1,332 records and reused 49 existing places. Each new alias applies
to one call. The [ID table](../data/gazetteer/runs/full1/revision/promoted.csv)
links local draft IDs to permanent IDs. Distinct draft records remain
separate even where names coincide. Alias notes flag the 25 provisional
points and 53 name-only calls among the [open questions](../data/gazetteer/runs/full1/revision/follow-up.csv).
The other 22 calls in that review remain unidentified.

Of 6,187 calls, 1,934 have an identification without a point and 1,378
remain unmatched under 986 labels. The map has 1,516 voyages with points
and 938 legs. Comparing with the prior build confirmed that every earlier
match, voyage, date and call sequence was preserved.

The [original run report](../data/gazetteer/runs/full1/results.md) and
its scripts document the historical draft. They depend on the retired
trial code and an earlier build. The current map uses the live CSVs.

## Research batches

Use the [coordinator](../prompts/gazetteer_coordinator.md) and the
[gazetteer CLI](../hakluyt/gazetteer.py) from the repository root.
Start with the [current map build](EXTRACTION.md#offline-build).
Keep the extract and live CSVs unchanged during research.

### Prepare and preview offline

```sh
python -m hakluyt.gazetteer prepare research1 --size 5
python -m hakluyt.gazetteer research research1 1
```

Use a fresh run name. The default input is `build/hakluyt/voyages.duckdb`.
Pass `--db PATH` to `prepare` to choose another build.

- The default sample draws 100 unmatched Hakluyt labels absent from the
  live aliases. Use `--size N` and `--seed N` to change the draw.
- `--all` includes every unmatched Hakluyt call, even a previous deferral
  or a spelling already identified elsewhere. Identified calls without a
  point stay identified.
- `--exclude RUN [RUN ...]` skips labels assigned to those runs.
  Each batch keeps all unmatched calls for up to five labels together.

### Research and check

Only `research`, `select` and `audit` can send paid requests. They use
`gpt-6-luna` and require `--send` and `OPENAI_API_KEY` to do so.
Omit `--send` to preview new requests.
Each stage reuses completed sessions. Give batch numbers after the run
name to limit a stage, or omit them for all batches. The default is four
concurrent sessions. Set `--workers N` to change it.

```sh
python -m hakluyt.gazetteer research research1 --send
python -m hakluyt.gazetteer rank research1
python -m hakluyt.gazetteer select research1 --send
python -m hakluyt.gazetteer audit research1 --send
python -m hakluyt.gazetteer finish research1
```

1. The [reader](../prompts/gazetteer_identify.md) checks historical
   spellings against the route, assigned voyages, Hakluyt texts and web
   evidence. Different calls can support different readings of one label.
2. [Local lookup](../hakluyt/geography.py) offers matching reviewed
   places and ranks [GeoNames records](https://download.geonames.org/export/dump/) by
   spelling, feature, population, coast and neighbouring calls.
   Put country files such as `GB.zip` and the fallback `cities5000.zip`
   in `data/gazetteer/reference/` before ranking. Keep the archives intact.
   The optional [Natural Earth coastline](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_coastline.geojson)
   goes beside them as `ne_10m_coastline.geojson`. Missing files limit
   the available candidates and checks. See the
   [GeoNames attribution terms](https://download.geonames.org/export/dump/readme.txt).
3. The [selector](../prompts/gazetteer_select.md) chooses a numbered record
   and assesses its point separately. Python supplies coordinates from
   that record. A web citation alone can support a name.
4. After all selections, the [checks](../hakluyt/gazetteer_review.py)
   compare features, names and points across batches. A
   [fresh reader](../prompts/gazetteer_audit.md) checks flagged groups
   against the accounts. Audit batches have their own numbers.
5. `finish` verifies the original calls, replies, citations, IDs and
   coordinates. It writes a draft and leaves the live CSVs unchanged.

Use `python -m hakluyt.gazetteer progress research1` for coverage, usage
and interrupted sessions. The [worker limits](../hakluyt/gazetteer_workers.py)
apply per session. Check actual charges before retrying an interrupted
request with, for example, `research research1 1 --retry --send`.
To correct an invalid reply before the next stage, use
`research research1 1 --correction fix.md --send`. This requests one
complete replacement answer using the same evidence. Both options also
work for `select` and `audit`.

### Review and publish

In `data/gazetteer/runs/research1/`, read `calls.csv` for the evidence,
audit changes and remaining warnings. `warnings.json` lists the original
audit reasons. `checked.json` contains proposed places, aliases and
deferrals. Check homonyms, reused IDs, competing points and uncertain sites.
Leave the run as a draft if it still needs changes.

Once the whole draft is approved, run

```sh
python -m hakluyt.gazetteer accept research1
```

`accept` reconstructs the draft from saved sessions, checks it against the
reviewed files and validates both CSVs together before appending records.
New aliases apply only to the specified voyage and call. Deferrals get no
alias. If writing the pair was interrupted, repeat `accept`. A completed
run has an `accepted.json` receipt. [Refresh the map](EXTRACTION.md#offline-build)
before preparing another run.

## First 100 labels

On 15 December 2026, I reviewed 100 distinct labels covering 550 calls
on 454 voyages. I identified 502 calls. Of those, **357 have an approximate
point** and 145 have a name only. The remaining 48 lack a secure identification.

The pilot added 69 records to [places.csv](../data/gazetteer/places.csv).
[Aliases](../data/gazetteer/aliases.csv) recorded the evidence for 104 matches
by scope, including 70 individual call decisions. One alias can cover many calls.
See [how matches work](EXTRACTION.md#locations).

| Sample | Labels | All calls identified | Some identified | None identified | Calls | Identified calls | With points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Random, one call | 53 | 32 | 0 | 21 | 53 | 32 | 17 |
| Random, 2–4 calls | 21 | 15 | 0 | 6 | 58 | 43 | 28 |
| Random, 5+ calls | 6 | 6 | 0 | 0 | 61 | 61 | 61 |
| Deliberate cases | 20 | 17 | 2 | 1 | 378 | 366 | 251 |
| Total | 100 | 70 | 2 | 28 | 550 | 502 | 357 |

Only the random sample should inform estimates. **53 of 80** labels could
be identified and **33 of 80** could be mapped. The six frequent labels
are too few to predict coverage of all frequent calls reliably.

## Selection and evidence

I counted exact labels in the original reviewed Hakluyt extraction,
including previously mapped calls. I ignored earlier place IDs and coordinates.
The 6,187 calls contain 2,886 labels. Of these, 1,901 occur once, 781 occur
2–4 times and 204 occur at least five times. To repeat the draw, use one
Python `random.Random(20261215)` and call `sample(sorted(labels), n)` on
each group in that order with sizes 53, 21 and 6. The 20 deliberate cases
below were chosen separately. None overlapped the draw.

I checked each occurrence against its voyage and route, then used the
accounts, editorial notes and geographic records to resolve names. An
extraction suggestion alone was insufficient. References use Hakluyt,
*Principal Navigations*, ed. Edmund Goldsmid. Line numbers refer to the
local working texts in `sources/hakluyt_volN/principal-navigations-vol-N.txt`.
Voyage IDs refer to the catalogue, where the references field gives the
full source citations. A decimal separates the voyage ID and call number.

[GeoNames](https://download.geonames.org/export/dump/readme.txt)
provided the geographic records for 65 places, including all 47 with
coordinates. Points are WGS84, rounded to three decimal places and
marked as areas. Use the notes to judge their extent. GeoNames data
is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The other four records rely on historical or archaeological evidence.
The NGA World Port Index download returned HTTP 503, so its coverage
could not be compared.

### Automatic matching

I compared the complete label, using Unicode case folding only, against
the name, ASCII name and alternate names in the worldwide GeoNames
[cities5000 file](https://download.geonames.org/export/dump/cities5000.zip).
Counting distinct record IDs gave 85 labels with no candidate, eight with
several and seven with one. Of the seven, only Astracan, Ceuta and The
Groyne returned the same feature as the review.

- Zante and Chio returned towns. The accounts also refer to the islands.
- Orkney returned [a South African town](https://www.geonames.org/967476/).
  The chronicle takes Magnus from Norway through the Scottish islands.
- Bayona returned [Bayonne in France](https://www.geonames.org/3034475/).
  Drake’s party was near Vigo in Galicia.

Use the cities file for candidates. Check the feature and the route before
assigning any coordinates. No automatic matches were accepted without review.

### Effort and cost

The first ten labels accounted for 234 calls. The recurring work was checking
which voyages shared the same event, especially fleets. Historic spellings
sometimes needed only an editorial note. Disputed islands and unnamed
anchorages remained open even after checking the route. I did not time
individual cases or run a separate paid API batch. The map extraction’s
token totals cannot price geographic research.

## Decisions

Counts include repeat visits. The last column lists the supported places
and explains any remaining calls. For the geographic sources and the
full reasoning on each accepted identification, use the two CSVs above.

### First ten cases

| No. | Original label | Calls | Identified | Points | Decision |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | Falmouth | 17 | 17 | 17 | Falmouth Haven. |
| 2 | Plymmouth | 12 | 12 | 12 | Plymouth. |
| 3 | Astracan | 27 | 27 | 27 | Astrakhan. |
| 4 | Fort Caroline | 36 | 36 | 0 | Fort Caroline. |
| 5 | Roanoak | 20 | 20 | 20 | Roanoke Island. |
| 6 | Cape Verde | 16 | 14 | 13 | Cap-Vert (13), Cabo Verde islands (1). 8762.2 and 10983.2 lack a secure choice between the mainland and the islands. (XVI p. 314 lines 14851–14854 and XV p. 131 lines 5761–5764.) |
| 7 | Cartagena | 12 | 11 | 11 | Cartagena de Indias. 11181.1 probably means the Indies, but the Potosí letter reports a fleet without an itinerary. (XV p. 324 lines 15079–15082.) |
| 8 | Santa Cruz | 7 | 7 | 7 | Agadir (4), Saint Croix (3). |
| 9 | Frisland | 9 | 0 | 0 | The Zeno narrative describes a phantom island. See [Library of Congress](https://blogs.loc.gov/maps/2019/10/the-mysterious-island/). (XII pp. 274–292 lines 10296–10942.) |
| 10 | England | 78 | 78 | 0 | England. |

### Other deliberate cases

| No. | Original label | Calls | Identified | Points | Decision |
| ---: | --- | ---: | ---: | ---: | --- |
| 11 | Bristol | 8 | 8 | 8 | Bristol. |
| 12 | Plimmouth | 26 | 26 | 26 | Plymouth. |
| 13 | Wocokon | 14 | 14 | 14 | Ocracoke Island. |
| 14 | Port Desire | 17 | 17 | 17 | Puerto Deseado. |
| 15 | Zante | 15 | 15 | 15 | Zakynthos. |
| 16 | San Juan de Ulúa | 16 | 16 | 16 | San Juan de Ulúa. |
| 17 | Rio de Ienero | 14 | 14 | 14 | Guanabara Bay. |
| 18 | Charles-fort | 11 | 11 | 11 | Charlesfort. |
| 19 | Chio | 9 | 9 | 9 | Chios. |
| 20 | Messana (Messina) | 14 | 14 | 14 | Messina. |

### Random sample with one call

| No. | Original label | Calls | Identified | Points | Decision |
| ---: | --- | ---: | ---: | ---: | --- |
| 21 | Joppa (Ioppen/Iaphet) | 1 | 1 | 1 | Jaffa. |
| 22 | Carichij | 1 | 1 | 1 | Kharg. |
| 23 | Our Ladie of Holland anchorage | 1 | 0 | 0 | A roadstead before Goldmore Gate on the way to Orwell. No secure identification of the sailing mark. (III lines 7501–7505.) |
| 24 | Halabolina harbour, Ramea | 1 | 1 | 1 | Havre aux Basques. |
| 25 | Point Looke out shoals | 1 | 0 | 0 | Relative bearings to Cape Good Fortune do not establish which modern shoal Burrough reached. (III lines 4581–4584, voyage 8852.9.) |
| 26 | Port of Portugall (Porto) | 1 | 1 | 1 | Porto. |
| 27 | San Giouanni di Vilhua | 1 | 1 | 1 | San Juan de Ulúa. |
| 28 | Island of Seven Cities, reported and unidentified | 1 | 0 | 0 | A reported island of seven cities. The account supplies no verifiable landfall. (XVI lines 14207–14215.) |
| 29 | Prodeno | 1 | 0 | 0 | Goldsmid suggests Strivali. [Leake](https://upload.wikimedia.org/wikipedia/commons/4/4f/Travels_in_the_Morea._With_a_map_and_plans_%28IA_b29350219_0001%29.pdf#page=92) gives Prodano for Próti. Sailing toward Sapientia does not settle the choice. (V lines 11658–11662.) |
| 30 | San Domingo, Hispaniola | 1 | 1 | 1 | Santo Domingo. |
| 31 | Yarmouth | 1 | 1 | 1 | Great Yarmouth. |
| 32 | Ceuta | 1 | 1 | 1 | Ceuta. |
| 33 | Trinidada | 1 | 1 | 1 | Trinidad. |
| 34 | Florida coast, exact place unreported | 1 | 1 | 0 | Florida coast. |
| 35 | Unnamed mainland refuge | 1 | 0 | 0 | The shore opposite Puná is extensive. The refuge is unnamed. (XVI, Pretty, voyage 11249.2.) |
| 36 | Bermuda (wreck site) | 1 | 1 | 0 | Sea Venture wreck, Bermuda. |
| 37 | Rhodes harbour | 1 | 1 | 1 | Rhodes harbour. |
| 38 | Guachoya landing | 1 | 0 | 0 | Guachoya is on the Great River. The opposing banks and canoe route do not locate the landing. (XIV ch. XXIX pp. 5–29, voyage 10832.2.) |
| 39 | Calais road (Cales) | 1 | 1 | 0 | Calais roadstead. |
| 40 | Pulo Pinaou | 1 | 0 | 0 | [Hobson-Jobson](https://www.cyberlibrary.org/en/books/hobson-jobson-a-glossary-of-colloquial-anglo-indian-words-and-p-c77cb2a2/chapters/6/) cites this under Penang, but 6½° N and the three islands differ from [Penang](https://www.geonames.org/1735107/) at 5.37° N. (XI lines 10689–10700.) |
| 41 | Haven of Tuca | 1 | 0 | 0 | The Red Sea comparison mentions the haven of Mecca separately. It does not identify Tuca. (XVI p. 369 lines 17631–17635.) |
| 42 | Barbarie (locality unspecified) | 1 | 1 | 0 | Barbary. |
| 43 | Gilolo (anchorage) | 1 | 1 | 0 | Halmahera. |
| 44 | Striualia | 1 | 1 | 1 | Strofades. |
| 45 | Rio Dulce | 1 | 0 | 0 | The distance from the Sesto is useful, but the common Portuguese river name lacks a secure modern equivalent here. (XI lines 3202–3208.) |
| 46 | Unnamed Caspian shore reached from Shammaki | 1 | 0 | 0 | Shammaki is the inland origin. The account does not name the Caspian embarkation point. (III, voyage 8888.1.) |
| 47 | Cape Roxo, Puerto Rico (under capture) | 1 | 1 | 1 | Cabo Rojo. |
| 48 | Sarangam (Antonia) | 1 | 1 | 1 | Sarangani Island. |
| 49 | Porto de Sant Pedro, Mallorca (shore) | 1 | 0 | 0 | Mallorca is certain. The modern counterpart of Porto de Sant Pedro needs a coastal chart. (V lines 11484–11490.) |
| 50 | Road near Alexandria | 1 | 1 | 0 | Alexandria roadstead. |
| 51 | Unnamed group of islands at 10 degrees (anchorage) | 1 | 0 | 0 | The stated latitude and the onward route to Mindanao allow several Pacific island groups. (XVI pp. 371–372, voyage 8847.2.) |
| 52 | Tinmouth | 1 | 1 | 1 | Tynemouth. |
| 53 | Merchants Isle harbour, Gilbert’s Sound (1586-08-03 to 1586-08-23) | 1 | 0 | 0 | Gilbert’s Sound locates the general area in southwest Greenland. The particular island harbour is uncertain. (XII pp. 234–246 line 9382.) |
| 54 | Unnamed coastal houses where silver was seized | 1 | 0 | 0 | Silva describes houses on the approach to Arica but gives no place name or secure distance. (XV pp. 441–445, voyage 11215.3.) |
| 55 | Orkney | 1 | 1 | 0 | Orkney. |
| 56 | River Plate, loss sites unspecified | 1 | 1 | 0 | Río de la Plata. |
| 57 | Coast of Brasil (wreck) | 1 | 1 | 0 | Brazilian coast. |
| 58 | Nicholai | 1 | 0 | 0 | The portage on the Mezen route does not justify transferring the White Sea identification of St Nicholas. (IV lines 10268–10273.) |
| 59 | Island of Santa Catelina, near the entrance of Santos (1581-01-28; anchored) | 1 | 0 | 0 | The approach to Santos conflicts with an easy match to Santa Catarina Island much farther south. (XIV pp. 258–263, voyage 8450.3.) |
| 60 | Trinidad (Boca de Dragone, May) | 1 | 1 | 0 | Gulf of Paria. |
| 61 | Head of unnamed bay | 1 | 0 | 0 | The boat reached the head of a deep bay. Gilbert’s Sound alone does not locate that point. (XII pp. 234–246, voyage 10304.2.) |
| 62 | Bengala | 1 | 1 | 0 | Bengal. |
| 63 | Porte de Conte, Cephalonia | 1 | 0 | 0 | Cephalonia is explicit. Its island centre cannot locate the particular port called Porte de Conte. (V line 11652.) |
| 64 | Bayona | 1 | 1 | 1 | Baiona. |
| 65 | Southwest side of Vaigats | 1 | 1 | 0 | Vaygach Island. |
| 66 | River of Dolphins (Seloy), anchorage off the mouth | 1 | 1 | 0 | River of Dolphins entrance. |
| 67 | Drenton water, Norway (Dronton in the report to Burrough) | 1 | 1 | 0 | Trondheimsfjord. |
| 68 | Great St Laurence | 1 | 1 | 1 | Great St. Lawrence Harbour. |
| 69 | Staden (Elbe anchorage) | 1 | 1 | 0 | Stade. |
| 70 | Off Don Deuis (Iohn de Viso in context) | 1 | 0 | 0 | A person’s name and an offshore position near another trading town do not identify a modern roadstead. (XI lines 4618–4648, 4671–4680, voyage 19.8.) |
| 71 | Mainland watering place across the river | 1 | 0 | 0 | The watering party crossed from the lower town at Pernambuco. The opposite landing is unspecified. (XIV pp. 266–283, voyage 10746.2.) |
| 72 | Silauria | 1 | 1 | 1 | Silivri. |
| 73 | Citron Isle roadstead | 1 | 0 | 0 | Ward describes the island and poor anchorage before São Vicente. A defensible modern island identification is missing. (XVI lines 8524–8537.) |

### Random sample with two to four calls

| No. | Original label | Calls | Identified | Points | Decision |
| ---: | --- | ---: | ---: | ---: | --- |
| 74 | Sal, Cape Verde | 2 | 2 | 2 | Sal. |
| 75 | Orwell wands (anchorage) | 3 | 3 | 0 | Orwell Wands. |
| 76 | Lymszem (Limassol), Cyprus | 2 | 2 | 2 | Limassol. |
| 77 | Bir | 2 | 2 | 2 | Birecik. |
| 78 | Ocoa Bay | 4 | 4 | 4 | Ocoa Bay. |
| 79 | S. Iago, province of Colima | 3 | 3 | 0 | Santiago, Colima. |
| 80 | Expedition ships near the mouth of the Colorado River | 2 | 2 | 0 | Colorado River mouth. |
| 81 | Roadstead off the high land north of the two islands (1540-01-05; further offshore riding follows) | 2 | 0 | 0 | Relative position before reaching Cedros Island does not establish an anchorage. (XIV, Ulloa, voyages 8505.25 and 8506.24.) |
| 82 | England (departure port unstated) | 3 | 3 | 0 | England. |
| 83 | Sumatra (isles of Sumatra in the journal) | 4 | 4 | 0 | Islands off Sumatra. |
| 84 | Falmouth (8–13 June) | 2 | 2 | 2 | Falmouth Haven. |
| 85 | Cumberland expedition anchorage before Baya | 2 | 2 | 2 | Salvador roadstead. |
| 86 | Island northwest of Baya | 3 | 0 | 0 | The island northwest of the bay is a separate stop from the ships off Salvador. The bearing alone is insufficient. (XVI pp. 205–209 line 9616.) |
| 87 | Bear's Sound | 3 | 3 | 3 | Beare Sound. |
| 88 | Off three lake mouths, at anchor about one league out | 2 | 0 | 0 | Three lake mouths and the distance offshore are insufficient for a single coastal identification. (XIV, Ulloa, voyages 8505.6 and 8506.6.) |
| 89 | Praia, S. Iago | 4 | 4 | 4 | Praia Bay. |
| 90 | Callowsa river mouth | 4 | 0 | 0 | Callowsa and Calousa are plausible variants. The route toward Taggarin does not settle the modern river mouth. (XV lines 6005, 6092–6096 and XIV line 8606.) |
| 91 | The Groyne | 4 | 4 | 4 | A Coruña. |
| 92 | Portland Road | 3 | 3 | 3 | Portland Roads. |
| 93 | Unnamed Iceland harbour at 66° (1586-06-12 to 1586-06-16) | 2 | 0 | 0 | A rounded latitude of 66° does not select a harbour on Iceland’s coast. (XII pp. 234–246, voyages 8310.2 and 8311.2.) |
| 94 | Unnamed mainland landing | 2 | 0 | 0 | 11251.2 is across from Puná in the Pacific. 11357.2 follows Margarita in the Caribbean. Neither landing is named. (XVI pp. 26–27, 231–232.) |

### Random sample with five or more calls

| No. | Original label | Calls | Identified | Points | Decision |
| ---: | --- | ---: | ---: | ---: | --- |
| 95 | Cadiz | 19 | 19 | 19 | Bay of Cádiz. |
| 96 | Colmogro | 12 | 12 | 12 | Kholmogory. |
| 97 | Sierra Leone | 6 | 6 | 6 | Sierra Leone River. |
| 98 | Hatorask | 8 | 8 | 8 | Hatorask Inlet. |
| 99 | Fenton expedition anchorage, Sierra Leona | 9 | 9 | 9 | Sierra Leone River. |
| 100 | Tenerif | 7 | 7 | 7 | Tenerife. |

## Verification

The CLI verified voyage IDs, route counts and legs. The pilot build
had 3,301 voyages, 6,187 calls, 297 voyages with points and 16 legs.
Voyage evidence, call sequence, dates, suggestions and link flags
matched the preceding build. No call outside these
100 labels received a match. Rebuilding now uses the
[live gazetteer](#live-gazetteer).
