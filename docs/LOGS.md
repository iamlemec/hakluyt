# Source extraction logs

The catalogue holds **8,528 records**. Counts include documented passages and
fleet records. One hull or round voyage can appear more than once.

| Run | Completed | Added | Catalogue IDs | Tokens | Est. API cost |
| --- | --- | ---: | ---: | ---: | ---: |
| [Hakluyt XI](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1–133 | 1,947,283 | $4.13 |
| [DAS outward, 1595–1620](#das-outward-departures-15951620) | 2026-12-11 | 269 | 134–402 | 676,247 | $2.30 |
| [DAS homeward, 1595–1620](#das-homeward-departures-15951620) | 2026-12-11 | 141 | 403–543 | 284,697 | $0.86 |
| [DAS remainder](#das-remaining-collection) | 2026-12-12 | 7,762 | 544–8305 | 23,540,220 | $54.90 |
| [Hakluyt XII](#hakluyt-volume-xii-america-part-i) | 2026-12-14 | 65 | 8306–8370 | 341,658 | $1.38 |
| [Hakluyt XIII](#hakluyt-volume-xiii-america-part-ii) | 2026-12-14 | 79 | 8371–8449 | 553,056 | $1.80 |
| [Hakluyt XIV](#hakluyt-volume-xiv-america-part-iii) | 2026-12-14 | 79 | 8450–8528 | 461,598 | $1.69 |
| **[Total](#api-usage)** | | **8,528** | | **27,804,759** | **$67.06** |

The first four runs used independent API review. Hakluyt XII–XIV used the
[current workflow](INGESTION.md#batch-context) with direct pilot review
and later summaries. Working files, sessions and backups are local and
Git-ignored.

**2026-12-14 · Source directories.** Matched [`source_dirs`](SCHEMA.md) by
voyage ID across the five cumulative backups. All 8,528 voyages have links,
8,507 to one directory and 21 to two. Refreshed and verified all 8,549 backup
rows against the catalogue. All six databases passed integrity checks.
Every ID and prior field value was preserved.

## Hakluyt Volume XI: Africa

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XI,
Africa (Edinburgh, 1889), [Gutenberg 12693](https://www.gutenberg.org/ebooks/12693).
This clean run used the transcription and working lines alone, without scan
comparison, outside corrections or pilot drafts.

**122 vessel and 11 fleet records.** All 31 groups were reviewed. The 76
contents entries plus Guinea commodity advice (6270–6316) and Mully Hamet's
edict (11466–11529) cover substantive lines 59–14042. Of 78 documents, 33
contributed new voyages, 25 supported records, 15 were excluded and five
remain uncertain. All imported IDs were linked and required fields checked.

### Reconciliation

- Jesus/Iesus under Dier is ID 20 across narrative and register, with conflicting
  counts attributed. Primerose and Trinitie enrich fleets 5 and 16.
- Benin in 1588 (101–102) and 1590 (103–104) remain separate. ID 120 combines
  both Madre de Dios passages. Earlier wrecks in the Cinque Llagas account match
  127–128. Stevens's ship (73) is separate from its companions (74).
- Assension/George Bonauenture homeward (28) and Ascension outward (97) may
  belong to one voyage. The connection remains unproved.
- Cotton's Brazil trade/sealing venture was deferred. Its separate Portuguese
  caravel passage is 96. Towrson's third-voyage heading retains 1577.

### Evidence holds

| Section and working lines | Open question |
| --- | --- |
| XX, 2045–2056, 2086–2100 | The Patras sinking may overlap Maria Martin (32). No new row or attribution of cargo, sinking or casualties. |
| XLVI, 8466–8490 | Camarian fleet arrival undated. The twenty years concern later punishment. |
| XLVII, 8792–8803, 9169–9181, 9222–9227 | No independent vessel passage established for Froes and Almeida. Fuller account missing. |
| L, 10378–10429 | Peter's Pegu return lacks a documented sea leg or carrier. |
| LXVII, 12980–12986, 13015–13018 | Amity and Concord carried letters. Purpose and itinerary are unknown. Dates conflict. Amity's link to 116 is unproved. |

The [inventory](../sources/hakluyt_vol11/accounts.json) and
[group decisions](../sources/hakluyt_vol11/candidates/full-run/) retain leads for
Bristow and Greene Dragon (X), Golden Noble and Aldersey (XV), Cabot (XXXIV),
Fenner's pinnace and the coppersmiths' ship (XLIII), Make-speede (XLIV),
Cherubin and a French bark (LXV), Golden Dragon and unidentified sails
(LXX–LXXI). See [sessions](../data/agent-sessions/full-run/).

On 11 December 2026 the [assignment](../sources/hakluyt_vol11/prompt.md) was
reconstructed and the user-created [backup](../sources/hakluyt_vol11/ingest.sqlite)
verified against all 133 catalogue rows, IDs 1–133.

## Dutch-Asiatic Shipping

J. R. Bruijn, F. S. Gaastra and I. Schöffer, eds., *Dutch-Asiatic Shipping in
the 17th and 18th Centuries*, vols. II (outward) and III (homeward), The Hague,
1979. Huygens Institute [electronic edition](https://resources.huygens.knaw.nl/das/voyages?clear=1),
user-supplied [CSV with people aboard](https://resources.huygens.knaw.nl/das/voyages_with_opvarenden.csv).
Inspected 11 December 2026. Download date unknown.

**18,789 CSV rows → 8,194 descriptions → 8,172 accepted passages.** The first
16 fields group repeated crew categories. Three reused numbers each identify
two ships, distinguished by ship, date and CSV locator. Full numbers, suffixes,
zeros, direction-specific crew labels and original Particulars were preserved
where documented. Fleet totals stay distinct from individual complements.

See the [assignment](../sources/das/prompt.md), [mapping](../sources/das/INGESTION.md)
and official guides to [numbers](https://resources.huygens.knaw.nl/das/help/number),
[people](https://resources.huygens.knaw.nl/das/help/onboard),
[chambers](https://resources.huygens.knaw.nl/das/help/chamber) and
[tonnage](https://resources.huygens.knaw.nl/das/help/tonnage). The runs used
published corrections without directly inspecting the cited archives.
Backup times below use America/Chicago.

## DAS outward departures, 1595–1620

The [1595–1602 pilot](../sources/das/candidates/outward-1595-1620/pilot-result.md)
added 81 passages (134–214). The 1603–1620 extension added 188 (215–402).
All 23 groups received interpretation and review. The 268 dated departures
retain later endpoints. POSTILJON 0022.1 sailed independently only after
assembly in the Strait of Magellan. Its departure remains undated.

- [Stonehouse, PDF p. 10](https://www.hakluyt.com/downloadable_files/Regional_guides/Regional_Guide_Southern_Ocean_and_Antarctica.pdf#page=10)
  supports scope and purpose only for 0183–0188.
- Dates remain invalid or inconsistent for 0018.1, 0039.1, 0188.1 and 0233.3.
  Competing readings remain for 0095.1, 0169.2 and 0175.1.
- HOORN 0197.1 ends with destruction in 1615. The adjacent 1620 statement
  remains unassigned. HEILBOT 0257.1's Cape date of 1632 conflicts with loss
  in 1621, so no call was inferred. HAAN 0268.1 retains both loss locations.

The [DAS backup](../sources/das/ingest.sqlite) matched 269 rows (134–402)
on 11 December at 19:55. Hakluyt's 133 rows were unchanged.

[Inventory](../sources/das/candidates/outward-1595-1620/inventory.json) ·
[Decisions](../sources/das/candidates/outward-1595-1620/) ·
[Sessions](../data/agent-sessions/das/outward-1595-1620/) ·
[Usage](../sources/das/candidates/outward-1595-1620/api-usage.json)

## DAS homeward departures, 1595–1620

The nine groups began with a 15-record pilot. The selection covered 139
dated departures starting in 1597 and two undated returns. DORDRECHT 5033.1
names WITTE AREND 5031.1 and ZWARTE AREND 5032.1 as companions in winter
1601/1602. Their own dates and ports remain unknown.
Placeholder 5027 was excluded. All 77 nonempty Particulars survive in notes.

- MAURITIUS 5022A. follows outward 0027.1 (ID 160) as a separate passage.
  DUIFJE's individual dates take precedence over the conflicting 5034.2/5039.1
  fleet range. Particulars under 5043.1 describe 5044–5045.
- Reprovisioning supports Cape calls for 5060.1 and 5061.1. Offshore evidence
  alone was insufficient for 5059.1. Overlapping calls were counted once for
  5078.1, 5088.1 and 5134.1.
- Only 5054.1 and 5078.1 give departure complements (70 and 119).
  GELDERLAND cargo transfers in 5106.2, 5107.2, 5109.1 and 5111.1 cannot be totaled.
- Conflicting dates remain for 5075.1, 5102.2–5104.1, 5125.1–5126.1 and
  DELFT 5132.3. GOUDEN LEEUW 5134.1 arrived 23 June 1620 per the
  [2 October 2011 erratum](https://resources.huygens.knaw.nl/das/errata)
  citing ARA VOC1070, fol. 146. Notes retain the CSV's 23 May.

The [DAS backup](../sources/das/ingest.sqlite) matched 410 rows (134–543)
on 11 December at 21:29. All 402 earlier catalogue rows were unchanged.

[Inventory](../sources/das/candidates/homeward-1595-1620/inventory.json) ·
[Mapping](../sources/das/candidates/homeward-1595-1620/mapping-notes.md) ·
[Reconciliation](../sources/das/candidates/homeward-1595-1620/catalogue-reconciliation.md) ·
[Decisions](../sources/das/candidates/homeward-1595-1620/) ·
[Import](../sources/das/candidates/homeward-1595-1620/homeward-import-result.json) ·
[Sessions](../data/agent-sessions/das/homeward-1595-1620/) ·
[Usage](../sources/das/candidates/homeward-1595-1620/api-usage.json)

## DAS remaining collection

All 7,779 remaining descriptions in both directions received decisions across
45 batches (588 groups), including undated or suspect dates. A
[follow-up](../sources/das/candidates/remaining/linked-context-completion.json)
on linked accounts, arrivals and passage boundaries updated 18 of 19 records
in place.

- **7,762 added.** Attempts and return passages remain distinct. Routes keep
  supported calls within each passage. Undated arrivals stand unless loss or
  diversion casts doubt. Errata informed SCHONENBERG's Cape Agulhas location
  and disputed dates for HUIS TER LEEDE and VOORSCHOTEN.
- **13 excluded.** Eleven outward Nassausche Vloot passages and VOGELSTRUIS
  0764.6 show only military service. ROB 0534.1 wrecked before any documented
  departure. Five unused placeholders were counted separately across the export.
- **Four held outside SQLite.** Did LELIE 0786.1 sail before wrecking?
  Did WATERHOEN 0970.1, LIJSTER 1191.1 and OUWERKERK 4143.2 have qualifying
  nonmilitary purposes? See the [evidence](../sources/das/candidates/remaining/exceptions.md).

Every batch and the follow-up refreshed the [DAS backup](../sources/das/ingest.sqlite).
Its last refresh at **2026-12-12T01:39:44-06:00** matched all 8,172 rows
(134–8305) exactly. [Final verification](../sources/das/candidates/remaining/final-verification.json)
confirmed complete coverage without duplication, matching candidates, 543
unchanged earlier rows and SQLite integrity. The Hakluyt backup was unchanged.

[Inventory](../sources/das/candidates/remaining/inventory.json) ·
[Checkpoints](../sources/das/candidates/remaining/progress.md) ·
[Decisions](../sources/das/candidates/remaining/) ·
[Sessions](../data/agent-sessions/das/remaining/) ·
[Usage](../sources/das/candidates/remaining/api-usage.json)

## Hakluyt Volume XII: America, Part I

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XII,
*America, Part I* (Edinburgh, 1889), [Gutenberg 13605](https://www.gutenberg.org/ebooks/13605).
The [microfilm](https://archive.org/details/cihm_33128) confirms the Davis
pilot on printed pp. 224–234, including 19 people on Mooneshine. Later page
ranges use text alignment. Working lines identify the excerpts.

**65 new records** (58 vessel, 7 fleet), IDs 8306–8370. All 19 batches
finished in one interpreter call each. The pilot added Sunneshine and
Mooneshine (8306–8307) for about $0.044. Later batches each covered three
targets. All substantive lines 83–14165 and footnotes 1–104 at 14294–14679
were covered once, including the dedication, unlisted accounts and appendices.
The Act appears as a second XXI in the contents and as XXXI in the inventory.

Of 55 targets, 20 added records, 19 supplied supporting evidence, 13 were
excluded and three combined accepted passages with holds. Of 114 drafts,
44 linked to existing IDs and five were held. No targets remain unfinished.

- Davis's retrospective gives 19 September for the 1585 return, Ianes
  30 September. Morgan dates his departure to 1586 despite 1587 in the contents.
- Frobisher's 1578 muster yielded 15 vessels. Wiars's account supports
  Emmanuel of Bridgewater (8331), distinct from Emmanuel of Exceter (8328).
- XV.a adds evidence to Guinea IDs 5 and 16. The 1554 match rests on year,
  destination and sequence. The account names no ships for that expedition.
- Haies's heading gives 1583 and the departure paragraph prints 1585.
  Haies and Clarke report 14 and 16 escaping Delight respectively. Both
  accounts remain attached to the boat (8343). The onward carrier is 8346.
- The earlier Cabot discovery (8353) retains the 1496 and 1497 readings.
  The May 1498 lead ship and its unnamed consorts have separate records
  (8354–8355). The undated mutiny episode remains provisionally linked to 8353.

**Holds.** The seized fish carrier in XXXV.c lacks a clear trade or exploration
purpose. X.b and X.add leave Saluaterra's purpose, Vrdaneta's alleged transit
and the specific Cabot and Frobisher departures unresolved.

Every import verified the cumulative backup. After reconciling additional
calls and conflicting evidence, the [XII backup](../sources/hakluyt_vol12/ingest.sqlite)
matched all 67 linked rows and the [XI backup](../sources/hakluyt_vol11/ingest.sqlite)
matched all 133 rows at 12:08:13 CST on 14 December. Only IDs 5 and 16 changed
among the earlier 8,305 rows.

[Assignment](../sources/hakluyt_vol12/prompt.md) ·
[Inventory](../sources/hakluyt_vol12/accounts.json) ·
[Batches](../sources/hakluyt_vol12/candidates/america/) ·
[Sessions](../data/agent-sessions/hakluyt_vol12/america/) ·
[Reconciliation](../sources/hakluyt_vol12/candidates/america/reconciliation.json) ·
[Verification](../sources/hakluyt_vol12/candidates/america/verification.json)

## Hakluyt Volume XIII, America, Part II

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XIII,
*America, Part II* (Edinburgh, 1889), [Gutenberg 25645](https://www.gutenberg.org/ebooks/25645).
The [microfilm](https://archive.org/details/cihm_33129) confirms the
Amadas and Barlowe pilot (XXIV) on printed pp. 282–293. Later page ranges
use text alignment. The Part I and II sources and sessions use the volume names
`hakluyt_vol12` and `hakluyt_vol13`.

**79 new records** (55 vessel, 24 fleet), IDs 8371–8449. The 38 numbered
sections cover both internal divisions from Peckham’s continuation through
chapter XXIV of Soto. All substantive lines 219–22453 and all 647 marginal
notes and 127 footnotes at 22463–23642 were assigned once. Each batch
received its own keyed notes. The pilot cost about $0.036. Each of the
next 22 batches covered three targets.

All 67 targets were reviewed. Of these, 29 were included, 19 supplied support,
15 were excluded and four remain uncertain. Two uncertain entries also
have accepted links. Of 126 drafts, 44 linked to existing records and three
were held. Exclusions include proposals, dedicated hunts, subsistence
descriptions, piracy and inland travel. No batches remain unfinished.

### Reconciliation

- The 13 earlier records updated were 20, 62, 8315, 8318, 8321, 8336,
  8347, 8353, 8360, 8361, 8363, 8369 and 8370. Earlier citations remain.
  The Tripoly capture (20) is a probable match despite conflicting years.
  Laudonnière adds the 1565 Florida call to Hawkins’s fleet (62).
- Part I’s Verrazzano and Cartier entries now identify Dolphin (8369)
  and Cartier’s two ships in 1534 (8370). The first Corte-Real search
  (8360) remains a provisional match. The June 1543 river party belongs
  with Roberval’s expedition (8400).
- The introduction to XXII gives 17 April for the 1584 Virginia sailing.
  XXIV gives 27 April from western England (8371). The two accounts of
  the Jersey charter (8408) disagree on both date and tonnage.

**Holds.** XVIII leaves the voyages of Noël’s sons uncertain.
XXIX.a cannot distinguish the 1586 relief voyages. The Mary Martin loss
in XXII.a may overlap Maria Martin (32). XXXV.j gives no qualifying
purpose for Gourgues’s earlier departure from Africa.

Each import verified the [XIII backup](../sources/hakluyt_vol13/ingest.sqlite).
After reconciliation on 14 December at 12:34:57 CST, its 92 linked rows,
all 67 in [XII](../sources/hakluyt_vol12/ingest.sqlite) and all 133 in
[XI](../sources/hakluyt_vol11/ingest.sqlite) matched the catalogue. The
unchanged DAS backup also matched. All SQLite integrity checks passed.

[Assignment](../sources/hakluyt_vol13/prompt.md) ·
[Inventory](../sources/hakluyt_vol13/accounts.json) ·
[Batches](../sources/hakluyt_vol13/candidates/america/) ·
[Sessions](../data/agent-sessions/hakluyt_vol13/america/) ·
[Reconciliation](../sources/hakluyt_vol13/candidates/america/reconciliation.json) ·
[Verification](../sources/hakluyt_vol13/candidates/america/verification.json)

## Hakluyt Volume XIV, America, Part III

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XIV,
*America, Part III* (Edinburgh, 1890), [Gutenberg 40803](https://www.gutenberg.org/ebooks/40803).
The [microfilm](https://archive.org/details/cihm_33130) confirms the
Minion pilot on printed pp. 258–263, PDF pages 265–270. The
[HTML text](https://www.gutenberg.org/files/40803/40803-h/40803-h.htm)
supplied page markers for later accounts. Cite working lines for details.

**79 new records** (63 vessel, 16 fleet), IDs 8450–8528.
Coverage includes the continuation of Part II from Soto ch. XXV, the
complete internal Part III and the break in Ralegh’s Guiana narrative at
printed p. 469. All substantive lines 331–17920 were assigned once,
including 535 sidenotes, 55 footnotes and texts missing from the added
contents. The Spanish and English accounts of New Mexico went together.

Of 52 targets, 23 were included, 12 supplied support, 13 were excluded
and four remain uncertain. Of 96 drafts, 14 linked to existing records
and three were held. All 18 batches finished. One follow-up in the pilot
preserved the conflicting drowning dates for Nicholas Gale. The two pilot
calls cost about $0.043. Later batches each covered three targets. A second
follow-up corrected missing links in the Guiana batch before import.

### Reconciliation

- Six earlier records gained evidence. In XI, Edward Bonaduenture (77)
  sailed away without Lancaster. XIV describes a wreck at Mona. The fate
  remains unresolved. The Trinidad report in Guiana is a provisional
  match to the same ship. Cabot (8356) retains the River Plate dates of 1526
  and 1527 with attribution. Gualle’s Pacific passages (8364–8365) now
  identify Cabite and the return to Acapulco.
- Drake’s circumnavigation (8423) gained the Nova Albion episode. Philips
  and Hortop distinguish six ships in Hawkins’s 1567–68 expedition.
  The previous fleet ID (8424) now identifies Jesus of Lübeck and retains
  the earlier Rio de Hacha testimony. Five other vessels have separate
  records. The prisoners’ passage with Luçon (8490) is a provisional match.
- Moscoso’s seven brigantines (8498) carried the survivors of Soto’s
  expedition to New Spain. Ulloa’s three vessels (8505–8507) have
  separate histories. Santa Agueda’s homeward dispatch is 8508. The
  Guiana narrative distinguishes two intercepted Arwaca trading passages
  to Margarita (8527–8528).

**Holds.** Reniger and Borey’s customary trade may not identify a single
1540 passage. Coronado’s sighting cannot be tied securely to the viceroy’s
ships. Cano dates a dispatch to New Spain but leaves the frigate’s
qualifying purpose unclear. Guiana.b includes accepted passages and
two holds. Neither Orellana’s later invasion fleet nor the camp-master’s
dispatch to Spain has a clear trade or exploration purpose. Exclusions
include sailing instructions, overland journeys and military operations.

Each import verified the [XIV backup](../sources/hakluyt_vol14/ingest.sqlite).
After reconciliation on 14 December at 12:56:36 CST, all 85 linked
records matched the catalogue. Refreshed backups for XI, XII and XIII
matched all 133, 67 and 92 rows respectively. The unchanged DAS backup also
matched. All SQLite integrity checks passed.

[Assignment](../sources/hakluyt_vol14/prompt.md) ·
[Inventory](../sources/hakluyt_vol14/accounts.json) ·
[Batches](../sources/hakluyt_vol14/candidates/america/) ·
[Sessions](../data/agent-sessions/hakluyt_vol14/america/) ·
[Reconciliation](../sources/hakluyt_vol14/candidates/america/reconciliation.json) ·
[Verification](../sources/hakluyt_vol14/candidates/america/verification.json)

## API usage

All seven runs used `gpt-6.2-sol`, Standard service, medium reasoning and a
30-minute cache, with up to two extractors or interpreters at a time.
[Rates](https://developers.openai.com/api/docs/models/gpt-6.2-sol) checked
3 December 2026 for Hakluyt XI, 11 December for DAS and 14 December for XII–XIV
were $2 per million ordinary input tokens, $0.10 for cached reads, $2.50 for
writes and $10 for output.

| Run | Sessions | Completed calls | Input | Cached reads | Writes | Ordinary | Output | Reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hakluyt XI | 62 | 126 | 1,743,669 | 944,876 | 798,415 | 378 | 203,614 | 36,614 |
| DAS outward | 46 | 48 | 558,273 | 115,629 | 442,500 | 144 | 117,974 | 21,538 |
| DAS homeward | 18 | 19 | 249,989 | 47,080 | 202,852 | 57 | 34,708 | 7,100 |
| DAS remainder | 1,184 | 1,480 | 21,673,987 | 7,477,892 | 14,191,655 | 4,440 | 1,866,233 | 274,781 |
| Hakluyt XII | 19 | 19 | 271,206 | 0 | 271,149 | 57 | 70,452 | 17,498 |
| Hakluyt XIII | 23 | 25 | 476,702 | 66,386 | 410,241 | 75 | 76,354 | 22,438 |
| Hakluyt XIV | 18 | 20 | 378,456 | 34,415 | 343,981 | 60 | 83,142 | 27,343 |

Input includes cache reads and writes. Output includes reasoning. The breakdown
below includes follow-ups. Aggregate request times were 57.2, 23.0, 6.7,
365.7, 20.4, 20.6 and 23.0 minutes respectively. Concurrent calls count separately.

| Run and role | Sessions | Calls | Input | Cached reads | Writes | Output | Est. cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hakluyt XI extraction | 31 | 77 | 1,049,204 | 629,023 | 419,950 | 154,069 | $2.65 |
| Hakluyt XI review | 31 | 49 | 694,465 | 315,853 | 378,465 | 49,545 | $1.47 |
| Outward interpretation | 23 | 23 | 256,252 | 49,791 | 206,392 | 96,709 | $1.49 |
| Outward review | 23 | 25 | 302,021 | 65,838 | 236,108 | 21,265 | $0.81 |
| Homeward interpretation | 9 | 9 | 118,458 | 20,224 | 98,207 | 30,799 | $0.56 |
| Homeward review | 9 | 10 | 131,531 | 26,856 | 104,645 | 3,909 | $0.30 |
| Remainder interpretation | 592 | 739 | 11,637,573 | 3,887,992 | 7,747,364 | 1,714,168 | $36.90 |
| Remainder review | 592 | 741 | 10,036,414 | 3,589,900 | 6,444,291 | 152,065 | $17.99 |
| Hakluyt XII extraction | 19 | 19 | 271,206 | 0 | 271,149 | 70,452 | $1.38 |
| Hakluyt XIII extraction | 23 | 25 | 476,702 | 66,386 | 410,241 | 76,354 | $1.80 |
| Hakluyt XIV extraction | 18 | 20 | 378,456 | 34,415 | 343,981 | 83,142 | $1.69 |

The total rounds after summing unrounded costs. It excludes coordinator chat,
retrieval and any charges for [DAS B030-G13](../sources/das/candidates/remaining/transport-events.json)
and [XIII batches 20 and 21](../sources/hakluyt_vol13/candidates/america/transport-events.json)
whose initial requests were interrupted. Their usage is unknown. Each
retry succeeded after checks confirmed no saved turns or imports. XIII
includes two follow-ups for Roberval’s continuation and Drake’s interview
evidence.
