# Source extraction logs

| Source | Completed | Records added | Input tokens | Cached input | Output tokens | Total tokens | Est. API cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hakluyt, Volume XI: Africa](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1,743,669 | 944,876 | 203,614 | 1,947,283 | $4.13 |
| [DAS outward departures, 1595–1620](#das-outward-departures-15951620) | 2026-12-11 | 269 | 558,273 | 115,629 | 117,974 | 676,247 | $2.30 |
| [DAS homeward departures, 1595–1620](#das-homeward-departures-15951620) | 2026-12-11 | 141 | 249,989 | 47,080 | 34,708 | 284,697 | $0.86 |

Usage and cost cover extraction/interpretation and review API workers. Cached
input is a subset of input, and reasoning tokens are included in output.
Estimates exclude the coordinating chat; each source section records its scope,
other exclusions, and pricing basis.

## Hakluyt Volume XI: Africa

Completed **3 December 2026**: **133 voyage/passage records, IDs 1–133** (122 vessel,
11 fleet), added to an empty catalogue. These are source-defined record units,
including some outward, return, and rescue passages; they are not a count of
unique hulls or reconstructed round voyages.

### Coverage and working files

Source: Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid,
vol. XI: Africa (Edinburgh, 1889), [Gutenberg 12693](https://www.gutenberg.org/ebooks/12693).
The run used the local transcription with section/working-line citations.
No scan comparison or external historical correction was performed, and the
prior pilot's drafts and sessions were not reused.

All **76 contents entries plus two body documents** have completed dispositions:
**33 include, 25 support, 15 exclude, 5 uncertain**. “Done” means reviewed, including
unresolved cases. Bounds cover substantive body lines **59–14042**. The extra
documents are Guinea commodity advice (6270–6316) and Mully Hamet's protection
edict (11466–11529). Front matter and earlier-volume indices/contents do not count
as additional voyage evidence.

All **31 source groups** received independent evidence review and coordinator
reconciliation. The final check found all 133 IDs linked, no included document
without IDs, no missing required fields, and no uncovered substantive body lines.
Detailed section-to-record mappings and decisions remain in:

- [Account inventory](../sources/hakluyt/accounts.json).
- [Packets, revisions, reviews, and import IDs](../sources/hakluyt/candidates/full-run/).
- [API sessions and raw usage](../data/agent-sessions/full-run/) (local, Git-ignored).
- [Source instructions](../sources/hakluyt/prompt.md), recorded retrospectively
  on 11 December 2026 from this log and the source notes.
- [Source database backup](../sources/hakluyt/ingest.sqlite), created by the user;
  all 133 voyage rows were verified on 11 December 2026 to match the catalogue,
  retaining IDs 1–133.

### Reconciliation decisions

- Jesus/Iesus under Dier is **20** across narrative and captive-register evidence;
  conflicting crew/restitution counts retain source attributions. Primerose and
  Trinitie notices enrich fleets **5** and **16**, without overlapping vessel rows.
- The 1588 Benin accounts enrich **101–102**, separate from the 1590 expedition
  **103–104**. Madre de Dios outward/homeward evidence is combined in **120**;
  earlier wrecks in the Cinque Llagas narrative reconcile to **127–128**.
  Stevens's ship **73** is separate from its four companions in fleet **74**.
- **28** (Assension/George Bonauenture homeward) and **97** (Ascension outward)
  may share a vessel and larger voyage, but the connection is unproved. They
  must not be counted as proven distinct round voyages.
- Cotton's mixed Brazil trade/sealing venture was deferred; its separate
  Portuguese caravel passage is **96**.
- Towrson's third-voyage heading says **1577**; the record preserves that reading
  rather than applying an unverified correction.

### Unresolved evidence

Five whole-document dispositions remain uncertain:

| Document and locator | Missing evidence or unresolved match |
| --- | --- |
| XX, 2045–2056, 2086–2100 | The unnamed Patras merchant ship sunk by July 1584 may overlap Maria Martin, **32**. Identity is not proved. No extra row was entered, and its cargo, sinking and casualties were not assigned to Maria Martin. |
| XLVI, 8466–8490 | Camarian merchants’ fleet arrival cannot be placed within 1450–1850. The twenty-year interval concerns later punishment. |
| XLVII, 8792–8803, 9169–9181, 9222–9227 | Froes and Almeida’s itinerary does not establish one independent vessel passage. The fuller Almeida account is referenced but absent. |
| L, 10378–10429 | Peter’s Pegu return lacks an attested sea leg/carrier. The advice caravel is military-supply context, not his established vessel. |
| LXVII, 12980–12986, 13015–13018 | Amity and Concord carried letters, but the passage purpose and itinerary are missing. Letter dates conflict; name alone does not match this Amity to **116**. |

Additional sparse mentions remain recorded in the relevant coordinator reviews and inventory notes rather than forced into rows: Cabot’s undated whirlwind anecdote (XXXIV, 3633–3638); Golden Noble’s associated bark and Aldersey’s unassigned return (XV, 1862–1877); Make-speede’s bare arrival (XLIV, 7338); Bristow/Greene Dragon arrivals (X); Fenner’s associated pinnace and London coppersmiths’ ship (XLIII); Cherubin at Ioala and an undated French bark (LXV, including 12829–12837); and Golden Dragon’s preceding West Indies passage and unidentified sails in LXX–LXXI. Each lacks voyage identity, independent passage context, date eligibility or a supported scope reason. These are bounded follow-up leads, not unreviewed source gaps.

### Actual API usage and cost

Configuration: **gpt-6.2-sol**, Standard/default service, medium reasoning,
30-minute cache lifetime.
At most two extractors and one reviewer ran concurrently.

| Work | Sessions | Completed calls | Input tokens | Cached input | Reported cache writes | Output tokens | Est. cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Extraction and correction | 31 | 77 | 1,049,204 | 629,023 | 419,950 | 154,069 | $2.65 |
| Independent review | 31 | 49 | 694,465 | 315,853 | 378,465 | 49,545 | $1.47 |
| **Total** | **62** | **126** | **1,743,669** | **944,876** | **798,415** | **203,614** | **$4.13** |

Cached input was **54.2%** of input; output includes **36,614 reasoning tokens**.
All cache writes used the 30-minute lifetime, with **378 ordinary input tokens**
remaining. At $2 ordinary input, $0.10 cached reads, $2.50 cache writes, and $10
output per million tokens, estimated worker API cost is **$4.13**. Totals round
after summing unrounded amounts. [Pricing basis, 3 December 2026](https://developers.openai.com/api/docs/models/gpt-6.2-sol).

All **126 responses completed**. Recorded request time totals **57.2 minutes**;
this is aggregate time, not wall time, because workers overlapped.

## DAS outward departures, 1595–1620

Completed **11 December 2026**: **269 vessel passage records, IDs 134–402**,
all new. The catalogue then contained **402 records**; the original 133 Hakluyt
rows were verified unchanged against their source backup.

The **1595–1602 pilot** added 81 records, IDs 134–214: 80 dated outward
departures plus POSTILJON's separately documented post-assembly passage.
After review and temporary-database inspection, the **1603–1620 extension**
added 188 records, IDs 215–402. The complete selection is 268 dated departures
and one explicitly reviewed undated passage. No homeward or post-1620 departure
was imported; passages ending after 1620 retain their documented endpoints.
These are source-defined passages, not unique hulls or reconstructed round voyages.

### Source, mapping and review

Source: J. R. Bruijn, F. S. Gaastra and I. Schöffer, eds., *Dutch-Asiatic Shipping
in the 17th and 18th Centuries*, vol. II (The Hague, 1979), Huygens Institute
electronic edition. The user supplied the
[CSV with people-on-board counts](https://resources.huygens.knaw.nl/das/voyages_with_opvarenden.csv)
from the [results page](https://resources.huygens.knaw.nl/das/voyages?clear=1).
The export was inspected on 11 December 2026; its original download date is unknown.

The complete export has 18,789 CSV data rows and 8,194 distinct first-16-field
descriptions, including five non-voyage placeholders. This production selection
contains one category row per voyage description, so no category join multiplied
its records. Full source-number strings were preserved, including 0243.1 and
0243.3; number gaps or apparent errors were not silently repaired.

A small source-specific Python mapper copied clear fields, preserved missing
values and date precision, and labeled crew counts and historical tonnage.
All 23 bounded target groups received interpretation and independent evidence
review. Every selected nonempty Particulars field was covered; related fleet
accounts also supported some otherwise blank entries. The coordinator reconciled
review findings before import, retaining the original particulars in notes.
Candidate field checks, a temporary pilot database, selected later-category
examples, and a check for missed qualified boundary dates informed calibration.
No broad test suite was added or run.

No duplicate with the existing Hakluyt catalogue was identified. Fleet quantities,
uncertain shared calls, ambiguous hull links, source role labels and later ship
history were qualified rather than silently promoted to individual-voyage facts.
A bounded external scope check for DAS 0183–0188 used Bernard Stonehouse's
[Hakluyt Society regional guide, PDF p. 10](https://www.hakluyt.com/downloadable_files/Regional_guides/Regional_Guide_Southern_Ocean_and_Antarctica.pdf#page=10).
The additional source supports scope/purpose only; its chronology was not imported.
This was not a systematic historical correction or scan comparison of DAS.

### Remaining source uncertainties

All 269 selected entries have an included/imported disposition. Unknown facts
remain unknown within those records; they are not unprocessed entries. Important
examples include:

- **0022.1 POSTILJON:** independently sailing only after assembly in the Strait
  of Magellan; departure date and exact departure point remain unknown. The
  fleet's Netherlands departure was not assigned to it.
- **0018.1, 0039.1, 0188.1, 0233.3:** inconsistent or invalid itinerary dates,
  including the Cape Verde interval, 31 September, `0-05`, and an Annabon February
  stay that cannot fit the tabulated passage. No corrected reading was guessed.
- **0095.1, 0169.2, 0175.1:** competing departure/arrival readings or ambiguous
  notation are retained with attribution and appropriate precision.
- **0197.1 HOORN:** its explicitly named destruction in 1615 supplies the
  endpoint; the adjacent 1620 renaming/capsizing statement remains unassigned.
- **0257.1 HEILBOT:** the Cape departure `1632` conflicts with arrival and loss
  in 1621. It is preserved as an unresolved datum, without asserting a Cape call.
- **0268.1 HAAN:** the conflicting later loss locations near China or Batavia
  remain attributed to the sources quoted by DAS.

Detailed field limits and decisions, including undated endpoints, uncertain fleet
participation and call order, remain in the records and group reviews.

### Working files and backup

- [Source instructions and run authorization](../sources/das/prompt.md).
- [Source-to-catalogue inventory](../sources/das/candidates/outward-1595-1620/inventory.json).
- [Mapped data, accepted groups and coordinator reviews](../sources/das/candidates/outward-1595-1620/).
- [Pilot result](../sources/das/candidates/outward-1595-1620/pilot-result.md).
- [Source database backup](../sources/das/ingest.sqlite): at this run's completion,
  **269 rows, IDs 134–402**, matching the accepted catalogue rows exactly.
  Refresh verified **11 December 2026, 19:55 America/Chicago**. The subsequent
  homeward run below expanded this same backup while retaining these rows.
- [API sessions](../data/agent-sessions/das/outward-1595-1620/) and
  [usage totals](../sources/das/candidates/outward-1595-1620/api-usage.json).

The backup contains this source's accepted rows with their catalogue IDs,
not a full copy of all 402 catalogue rows. Source files and sessions remain local
under the existing Git ignore rules.

### Actual API usage and cost

Configuration: **gpt-6.2-sol**, Standard/default service, medium reasoning,
30-minute cache lifetime; at most two interpreters and one reviewer concurrently.
The DAS pilot, extension and review follow-ups are all included.

| Work | Sessions | Completed calls | Input tokens | Cached input | Cache writes | Output tokens | Est. cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interpretation | 23 | 23 | 256,252 | 49,791 | 206,392 | 96,709 | $1.49 |
| Independent review and follow-ups | 23 | 25 | 302,021 | 65,838 | 236,108 | 21,265 | $0.81 |
| **Total** | **46** | **48** | **558,273** | **115,629** | **442,500** | **117,974** | **$2.30** |

Total input plus output was **676,247 tokens**. Cached input was **20.7%** of
input; output includes **21,538 reasoning tokens**. There were **144 ordinary
input tokens** after separating cached reads and reported cache writes.
Using the [official rates checked 11 December 2026](https://developers.openai.com/api/docs/models/gpt-6.2-sol)
of $2 ordinary input, $0.10 cached reads, $2.50 30-minute cache writes and $10
output per million tokens, the unrounded estimate is **$2.2978409**.
All 48 responses completed. Aggregate request time was **23.0 minutes**, not
wall time. Estimates exclude the coordinating chat and browsing work.


## DAS homeward departures, 1595–1620

Completed **11 December 2026**: **141 new vessel passages, IDs 403–543**.
The catalogue contains **543 records**. All **402 earlier records**, including
133 Hakluyt and 269 DAS outward passages, were verified unchanged.

### Coverage, source and review

The selection contains **139 dated homeward departures** in 1595–1620 and two
independently numbered undated returns, **5031.1 WITTE AREND** and
**5032.1 ZWARTE AREND**. DAS 5033.1 explicitly names them as sailing with
DORDRECHT on its winter 1601/1602 homeward passage. Their individual dates and
ports remain unknown; the association supports inclusion without copying
DORDRECHT's endpoint. The earliest dated departure is in 1597. Placeholder
5027 is excluded as a non-voyage. No other in-range departure notation was
missed by the date filter; post-1620 departures remain outside this assignment,
while voyages departing in 1620 retain their later endpoints.

Source: J. R. Bruijn, F. S. Gaastra and I. Schöffer, eds., *Dutch-Asiatic Shipping
in the 17th and 18th Centuries*, **vol. III** (The Hague, 1979), Huygens Institute
electronic edition, using the same supplied
[CSV with people-on-board counts](https://resources.huygens.knaw.nl/das/voyages_with_opvarenden.csv),
inspected on 11 December 2026. Original download date is unknown. Each of these
141 descriptions has one CSV row; the selection has no multiplied crew-category
rows. Complete source numbers, including **5022A.**, were retained.

The existing mapper was reused with homeward-specific citations, addressed
chambers and crew meanings. All **nine bounded groups** received interpretation,
independent evidence review and coordinator reconciliation. The 15-record pilot
passed a candidate-field check and temporary-database inspection before the
remaining groups proceeded. All **77 nonempty Particulars fields** remain in
accepted notes. Every factual patch was compared with its source; concrete
review findings were resolved before import. The final 141-row candidate-field
check passed. No broad automated tests were run.

The official [number](https://resources.huygens.knaw.nl/das/help/number),
[people-on-board](https://resources.huygens.knaw.nl/das/help/onboard),
[chamber](https://resources.huygens.knaw.nl/das/help/chamber), and
[tonnage](https://resources.huygens.knaw.nl/das/help/tonnage) guides were rechecked.
The pilot review's tonnage-unit question was resolved by supplying the official
definition and obtaining a ready follow-up review. Only two selected rows have
populated crew counts: 70 aboard at departure for 5054.1 and 119 for 5078.1.
Fleet totals and survivor transfers were kept distinct from those complements.

No existing duplicate passage was identified. In particular, the homeward
MAURITIUS 5022A. departs Djaratan after the endpoint of outward 0027.1 (catalogue
160); it is a separate passage, not a second circumnavigation record. All accepted
homeward rows are new. Incidental ship mentions were retained in their numbered
source accounts rather than counted as additional target records.

### Source uncertainties and corrections

- **5034.2 / 5039.1:** the overlapping fleet range does not override DUIFJE's
  individual dates and Harmensz.–Brouwer fleet account. The discrepancy remains
  explicit. Particulars stored under **5043.1** expressly concern **5044–5045**;
  their itinerary was attributed accordingly.
- **5060.1 / 5061.1:** documented reprovisioning near the Cape supports a call
  at an unknown precise location; 5059.1's merely offshore interval does not.
- **5078.1, 5088.1, 5134.1:** overlapping Cape-area entries do not establish
  separate stops. Routes avoid doubling them, while retaining the source's
  Portland/Saldanha Bay wording, dates and uncertain relationships in notes.
- **5075.1, 5102.2–5104.1, 5125.1–5126.1, 5132.3:** competing date readings
  remain attributed. DELFT 5132.3's reported fleet separation falls before one
  alternative departure date; the sequence remains unreconciled.
- **5106.2, 5107.2, 5109.1, 5111.1:** several reports describe GELDERLAND cargo
  transfers, including two descriptions of remaining cargo. Quantities and
  division among recipients remain unknown; no total was manufactured.
- **5134.1 GOUDEN LEEUW:** arrival is **23 June 1620**, following the
  [official erratum dated 2 October 2011](https://resources.huygens.knaw.nl/das/errata).
  The CSV's 23 May reading is retained in notes. The erratum cites Steven van
  der Hagen's letter, ARA VOC1070, folio 146; that archival letter was not
  inspected directly.

Losses, failed returns, unknown ports and missing dates remain explicit rather
than filled from a presumed itinerary. All 141 targets are included/imported;
these field uncertainties are not unfinished source entries.

### Working files and source backup

- [Source assignment and completion](../sources/das/prompt.md).
- [Source-to-catalogue inventory](../sources/das/candidates/homeward-1595-1620/inventory.json).
- [Packets, patches, independent reviews and coordinator dispositions](../sources/das/candidates/homeward-1595-1620/).
- [Mapping notes](../sources/das/candidates/homeward-1595-1620/mapping-notes.md)
  and [catalogue reconciliation](../sources/das/candidates/homeward-1595-1620/catalogue-reconciliation.md).
- [Import result](../sources/das/candidates/homeward-1595-1620/homeward-import-result.json).
- [DAS source backup](../sources/das/ingest.sqlite): **410 rows, IDs 134–543**,
  containing all 269 previously accepted outward rows plus 141 homeward rows,
  with exact matching catalogue IDs and full values. Refreshed and verified
  **11 December 2026, 21:29 America/Chicago**. The earlier backup was retained
  until its replacement was verified. The separate Hakluyt backup is unchanged.

### Actual API usage and cost

Configuration: **gpt-6.2-sol**, Standard/default service, medium reasoning,
30-minute cache; at most two interpreters and one reviewer concurrently.

| Work | Sessions | Completed calls | Input tokens | Cached input | Reported cache writes | Output tokens | Est. cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interpretation | 9 | 9 | 118,458 | 20,224 | 98,207 | 30,799 | $0.56 |
| Independent review and follow-up | 9 | 10 | 131,531 | 26,856 | 104,645 | 3,909 | $0.30 |
| **Total** | **18** | **19** | **249,989** | **47,080** | **202,852** | **34,708** | **$0.86** |

All **19 responses completed**. Total input/output: **284,697 tokens**;
output includes 7,100 reasoning tokens. Cached reads represent 18.8% of input;
57 ordinary input tokens remain after separating reads and cache writes.
Using the [model rates checked on 11 December 2026](https://developers.openai.com/api/docs/models/gpt-6.2-sol)
($2 ordinary input, $0.10 cached reads, $2.50 30-minute cache writes, and $10
output per million), estimated worker cost is **$0.859032**, rounded to **$0.86**.
This excludes the coordinating chat and source retrieval. Recorded request time
is 6.7 aggregate minutes, not wall time, because workers overlapped.

[Usage totals](../sources/das/candidates/homeward-1595-1620/api-usage.json) and
[persistent API sessions](../data/agent-sessions/das/homeward-1595-1620/) are local
and Git-ignored. All selected work is complete; completed creates and API turns
must not be replayed.


## DAS remaining collection

Completed the authorized review of all **7,779 remaining voyage descriptions**
in both directions, including undated and suspect-date entries. Added **7,762
passages, catalogue IDs 544–8305**. Thirteen voyage descriptions were excluded,
four held for further evidence, and five unused placeholders excluded separately.
All 410 previously accepted DAS rows and 133 Hakluyt rows remain unchanged.

The entire supplied export is now accounted for: **18,789 CSV data records,
8,194 distinct descriptions, and 8,172 accepted DAS passages**. The catalogue
contains **8,305 records**. Repeated category rows are not separate voyages.

### Review and scope decisions

The 29-record calibration batch was followed by 43 batches of 180 targets and
a final batch of ten. All 588 bounded groups received interpretation and
independent evidence review, with correction and re-review for concrete findings.
The coordinator reconciled source facts, duplicate candidates and scope before
each import. A final four-group review examined 19 records using linked accounts,
the official arrival definition and passage boundaries; 18 received supported
updates to their existing IDs and one was retained unchanged.

- Three reused DAS numbers were checked against live source results. Each pair
  identifies separate ships; all six passages retain ship/date/CSV locators.
  Distinct attempted departures and outward/homeward passages remain separate.
- Crew columns retain their direction-specific meanings, literal category labels,
  zeros and anomalous values. Missing printed italics, conflicting figures and
  fleet totals are qualified; no inferred balancing counts were added.
- Routes contain supported calls within the indexed passage. Offshore positions,
  earlier failed attempts and forced movements after capture remain in narrative
  fields where they fall outside that passage. A named arrival without a date
  is retained unless conflicting loss or diversion evidence makes it uncertain.
- Official errata support the recorded corrections, including Cape Agulhas for
  SCHONENBERG and the disputed dates for HUIS TER LEEDE and VOORSCHOTEN. Original
  CSV wording remains in notes. Archives cited by DAS or its errata were not
  inspected directly.
- Eleven outward Nassausche Vloot entries and VOGELSTRUIS 0764.6 were excluded
  because the supplied evidence establishes only military service. ROB 0534.1
  was excluded because it wrecked while ready to leave, with no departure shown.
  A military ship type or soldiers aboard alone did not cause exclusion;
  documented mixed purposes and remaining uncertainty are explained in records.

The four evidence holds are **LELIE 0786.1** (whether sailing began before its
wreck), **WATERHOEN 0970.1**, **LIJSTER 1191.1**, and **OUWERKERK 4143.2**
(whether the passage had a qualifying nonmilitary purpose). They remain outside
SQLite. The [exceptions list](../sources/das/candidates/remaining/exceptions.md)
gives the source evidence and reasons for all exclusions and holds. Field-level
uncertainties in accepted voyages are distinct from these unaccepted entries.

### Source backup and verification

The [DAS source backup](../sources/das/ingest.sqlite) was refreshed and compared
with the catalogue after every import batch, then again after the supplemental
review. It contains **8,172 rows, IDs 134–8305**, with identical full values.
The final refresh was recorded at **2026-12-12T01:39:44-06:00** (America/Chicago).
The previous backup was retained until each replacement was verified.

The [final check](../sources/das/candidates/remaining/final-verification.json)
confirmed that every physical CSV record and distinct source description has
exactly one disposition, every accepted candidate matches its catalogue row,
all 543 earlier rows are unchanged, and the source backup matches exactly.
SQLite integrity checks passed for the catalogue and DAS backup. The separate
Hakluyt backup is unchanged.

- [Source assignment and completion](../sources/das/prompt.md).
- [Batch progress and backup checkpoints](../sources/das/candidates/remaining/progress.md).
- [Source-to-catalogue inventory](../sources/das/candidates/remaining/inventory.json).
- [Mapping, patches, reviews and coordinator dispositions](../sources/das/candidates/remaining/).
- [Supplemental review and saved updates](../sources/das/candidates/remaining/linked-context-completion.json).

### Actual API usage and cost

Configuration: **gpt-6.2-sol**, Standard/default service, medium reasoning,
30-minute cache; at most two interpreters and one reviewer concurrently.

| Saved usage | Total |
| --- | ---: |
| Sessions | 1,184 |
| Completed responses | 1,480 |
| Input tokens | 21,673,987 |
| Cached input tokens | 7,477,892 |
| Reported cache-write tokens | 14,191,655 |
| Ordinary input after separating reads/writes | 4,440 |
| Output tokens, including reasoning | 1,866,233 |
| Total input/output tokens | 23,540,220 |
| Estimated cost of saved responses | **$54.90** |

Using the [model rates checked on 11 December 2026](https://developers.openai.com/api/docs/models/gpt-6.2-sol)
($2 ordinary input, $0.10 cached reads, $2.50 30-minute cache writes and $10 output
per million), saved-response cost is estimated at **$54.8981367**. The 274,781
reasoning tokens are already included in output, not charged twice. This excludes
the coordinating chat and source retrieval.

One B030-G13 interpreter request failed in transport without a saved response
or usage. Its potential charge is unknown and excluded from this estimate.
After inspection confirmed zero saved turns and no candidate or database writes,
one bounded retry succeeded and received independent review. Completed work was
not replayed. The event is recorded in
[transport-events.json](../sources/das/candidates/remaining/transport-events.json).

[Usage totals](../sources/das/candidates/remaining/api-usage.json) and
[persistent API sessions](../data/agent-sessions/das/remaining/) remain local and
Git-ignored. All assigned descriptions have been reviewed and dispositioned;
the four evidence holds remain explicit. Do not replay completed imports or
API turns.
