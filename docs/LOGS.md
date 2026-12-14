# Source extraction logs

The catalogue holds **8,305 records**. Counts include documented passages and
fleet records. One hull or round voyage can appear more than once.

| Run | Completed | Added | Catalogue IDs | Tokens | Est. API cost |
| --- | --- | ---: | ---: | ---: | ---: |
| [Hakluyt XI](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1–133 | 1,947,283 | $4.13 |
| [DAS outward, 1595–1620](#das-outward-departures-15951620) | 2026-12-11 | 269 | 134–402 | 676,247 | $2.30 |
| [DAS homeward, 1595–1620](#das-homeward-departures-15951620) | 2026-12-11 | 141 | 403–543 | 284,697 | $0.86 |
| [DAS remainder](#das-remaining-collection) | 2026-12-12 | 7,762 | 544–8305 | 23,540,220 | $54.90 |
| **[Total](#api-usage)** | | **8,305** | | **26,448,447** | **$62.18** |

These runs used independent API review and coordinator reconciliation.
The [current workflow](INGESTION.md#batch-context) gives the coordinator
the pilot and later summaries. Working files, sessions and backups are local
and Git-ignored.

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

## API usage

All four runs used `gpt-6.2-sol`, Standard service, medium reasoning and a
30-minute cache, with up to two extractors or interpreters and one reviewer.
[Rates](https://developers.openai.com/api/docs/models/gpt-6.2-sol) checked
3 December 2026 for Hakluyt and 11 December for DAS were $2 per million ordinary
input tokens, $0.10 for cached reads, $2.50 for writes and $10 for output.

| Run | Sessions | Completed calls | Input | Cached reads | Writes | Ordinary | Output | Reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hakluyt XI | 62 | 126 | 1,743,669 | 944,876 | 798,415 | 378 | 203,614 | 36,614 |
| DAS outward | 46 | 48 | 558,273 | 115,629 | 442,500 | 144 | 117,974 | 21,538 |
| DAS homeward | 18 | 19 | 249,989 | 47,080 | 202,852 | 57 | 34,708 | 7,100 |
| DAS remainder | 1,184 | 1,480 | 21,673,987 | 7,477,892 | 14,191,655 | 4,440 | 1,866,233 | 274,781 |

Input includes cache reads and writes. Output includes reasoning. The breakdown
below includes follow-ups. Aggregate request times were 57.2, 23.0, 6.7 and
365.7 minutes respectively, with concurrent calls counted separately.

| Run and role | Sessions | Calls | Input | Cached reads | Writes | Output | Est. cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hakluyt extraction | 31 | 77 | 1,049,204 | 629,023 | 419,950 | 154,069 | $2.65 |
| Hakluyt review | 31 | 49 | 694,465 | 315,853 | 378,465 | 49,545 | $1.47 |
| Outward interpretation | 23 | 23 | 256,252 | 49,791 | 206,392 | 96,709 | $1.49 |
| Outward review | 23 | 25 | 302,021 | 65,838 | 236,108 | 21,265 | $0.81 |
| Homeward interpretation | 9 | 9 | 118,458 | 20,224 | 98,207 | 30,799 | $0.56 |
| Homeward review | 9 | 10 | 131,531 | 26,856 | 104,645 | 3,909 | $0.30 |
| Remainder interpretation | 592 | 739 | 11,637,573 | 3,887,992 | 7,747,364 | 1,714,168 | $36.90 |
| Remainder review | 592 | 741 | 10,036,414 | 3,589,900 | 6,444,291 | 152,065 | $17.99 |

The total rounds after summing unrounded costs. Coordinator chat, retrieval
and any charge for one [lost B030-G13 request](../sources/das/candidates/remaining/transport-events.json)
are excluded. Its usage is unknown. A single retry succeeded after checks
confirmed no saved turns or writes.
