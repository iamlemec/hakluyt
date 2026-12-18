# Source extraction logs

The two catalogues cover **11,468 distinct records**. The default
`data/hakluyt.sqlite` holds 3,301 and `data/das.sqlite` holds 8,187.
Counts include documented passages and fleet records. One hull or round
voyage can appear more than once.

The 16 Hakluyt volumes supply evidence for **3,301 records** (2,413 vessel,
888 fleet). Of these, 261 cite more than one volume and 20 also cite DAS.
The [water voyages supplement](#hakluyt-water-voyages) and the
[DAS purpose review](#das-purpose-review) revisit earlier exclusions and
holds. The [broader scope](DATA.md#scope) now applies to every source.

| Run | Completed | Added | Catalogue IDs | Tokens | Est. API cost |
| --- | --- | ---: | ---: | ---: | ---: |
| [Hakluyt XI](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1–133 | 1,947,283 | $4.13 |
| [DAS outward, 1595–1620](#das-outward-departures-15951620) | 2026-12-11 | 269 | 134–402 | 676,247 | $2.30 |
| [DAS homeward, 1595–1620](#das-homeward-departures-15951620) | 2026-12-11 | 141 | 403–543 | 284,697 | $0.86 |
| [DAS remainder](#das-remaining-collection) | 2026-12-12 | 7,762 | 544–8305 | 23,540,220 | $54.90 |
| [Hakluyt XII](#hakluyt-volume-xii-america-part-i) | 2026-12-14 | 65 | 8306–8370 | 341,658 | $1.38 |
| [Hakluyt XIII](#hakluyt-volume-xiii-america-part-ii) | 2026-12-14 | 79 | 8371–8449 | 553,056 | $1.80 |
| [Hakluyt XIV](#hakluyt-volume-xiv-america-part-iii) | 2026-12-14 | 79 | 8450–8528 | 461,598 | $1.69 |
| [Hakluyt XV](#hakluyt-volume-xv) | 2026-12-14 | 109 | 8529–8637 | 540,840 | $1.96 |
| [Hakluyt XVI](#hakluyt-volume-xvi) | 2026-12-14 | 212 | 8638–8849 | 422,332 | $1.92 |
| [Hakluyt I](#hakluyt-volume-i) | 2026-12-14 | 8 | 8850–8857 | 252,706 | $0.69 |
| [Hakluyt II](#hakluyt-volume-ii) | 2026-12-14 | 0 | — | 165,591 | $0.40 |
| [Hakluyt III](#hakluyt-volume-iii) | 2026-12-14 | 35 | 8858–8892 | 336,695 | $1.06 |
| [Hakluyt IV](#hakluyt-volume-iv) | 2026-12-14 | 37 | 8893–8929 | 256,799 | $0.88 |
| [Hakluyt V](#hakluyt-volume-v) | 2026-12-14 | 16 | 8930–8945 | 249,308 | $0.71 |
| [Hakluyt VI](#hakluyt-volume-vi) | 2026-12-14 | 5 | 8946–8950 | 211,784 | $0.59 |
| [Hakluyt VII](#hakluyt-volume-vii) | 2026-12-14 | 99 | 8951–9049 | 261,776 | $1.01 |
| [Hakluyt VIII](#hakluyt-volume-viii) | 2026-12-14 | 0 | — | 210,408 | $0.52 |
| [Hakluyt IX](#hakluyt-volume-ix) | 2026-12-14 | 43 | 9050–9092 | 394,558 | $1.05 |
| [Hakluyt X](#hakluyt-volume-x) | 2026-12-14 | 19 | 9093–9111 | 312,894 | $0.89 |
| [Hakluyt water voyages](#hakluyt-water-voyages) | 2026-12-14 | 2,342 | 9112–11454 except 9500 | 5,739,501 | $21.78 |
| [DAS purpose review](#das-purpose-review) | 2026-12-14 | 15 | 11455–11469 | 43,418 | $0.19 |
| **[Total](#api-usage)** | | **11,468** | | **37,203,369** | **$100.71** |

The first four runs used independent API review. Later runs used the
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
(LXX–LXXI). See [sessions](../data/agent-sessions/hakluyt_vol11/).

On 11 December 2026 the [assignment](../sources/hakluyt_vol11/prompt.md) was
reconstructed and the user-created [backup](../sources/hakluyt_vol11/ingest.sqlite)
verified against all 133 catalogue rows, IDs 1–133.

## Dutch-Asiatic Shipping

J. R. Bruijn, F. S. Gaastra and I. Schöffer, eds., *Dutch-Asiatic Shipping in
the 17th and 18th Centuries*, vols. II (outward) and III (homeward), The Hague,
1979. Huygens Institute [electronic edition](https://resources.huygens.knaw.nl/das/voyages?clear=1),
user-supplied [CSV with people aboard](https://resources.huygens.knaw.nl/das/voyages_with_opvarenden.csv).
Inspected 11 December 2026. Download date unknown.

**18,789 CSV rows → 8,194 descriptions → 8,187 accepted passages.** The first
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

The [14 December review](#das-purpose-review) supersedes all 12 exclusions
and three holds based on purpose.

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

## Hakluyt Volume XV

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XV,
*America, Part IV*, West Indies and Voyages of Circumnavigation (Edinburgh,
1890), [CIHM 33131](https://archive.org/details/cihm_33131).
The [page guide](../sources/hakluyt_vol15/README.md) maps printed pages to
the microfilm. The embedded OCR interleaves marginal notes and sometimes
misreads names and figures. Printed p. 446 has a provisional transcription
from the blurred image.

**109 new records** (91 vessel, 18 fleet), IDs 8529–8637.
The 26 earlier records that gained evidence were 62–66, 75–78, 87, 89,
120, 8366, 8380–8381, 8415, 8423–8424, 8485–8486, 8509, 8513, 8515,
8517–8518 and 8524.

All 19 batches finished. The packets cover all 20,935 working lines once,
from Ralegh’s continuation to Drake’s letter, including both rutters.
The pilot on Hawkins’s first voyage (printed pp. 123–125, PDF 127–129)
cost about $0.026 and produced three named vessels and one record for
two freight hulks. Later batches covered up to three targets.

Of 48 targets, 16 were included, two supplied support, 10 were excluded
and 20 were marked uncertain. Fifteen of the uncertain targets also
yielded accepted passages. Of 180 drafts, 109 created records, 36 linked
to other records and 35 were held.

### Reconciliation

- Ralegh’s return from Guiana continues 8509. His Orinoco stops belong
  to the boat party. The ocean ships stayed at Trinidad. The Breviary
  gives the return of Ordas (8542), one of the conflicting accounts of
  his death recorded in XIV (8517). Masham names Wood’s three ships
  (8366) but records their movements together.
- The Pert and Cabot expedition (8552) and the ship in Oviedo (8553)
  may overlap. Hakluyt proposes the identification. Neither the ship’s
  name nor the commanders link the reports securely.
- Hawkins’s second voyage now has four vessels. The earlier fleet ID 62
  follows Jesus, with Salomon, Tiger and Swallow at 8555–8557. The
  identification of Tiger as the ship transferred to the French rests
  on size. Sparke dates departure from Florida to 28 July 1565.
  Laudonnière places the fleet there on 3 August.
- For the third voyage, Hawkins dates the battle at Ulúa to 23 September
  1568 and Philips to 24 September. The three unnamed companions in XV
  add no new vessels. Minion (8485) now includes the return via Galicia.
  Jourdain’s Bermuda and Virginia passages are 8558–8563.
- The ship assigned to Lane and driven off by the storm is probably
  Francis (8380). The fleet’s return to Portsmouth (8381) is dated
  27 July in Lane and 28 July in the account in XV.
- Newport and King describe similar seizures of ships carrying enslaved
  Africans at Dominica. The reported sizes, numbers of people and outcomes
  differ. Records 8577 and 8583 remain separate.
- May’s East Indies account adds evidence to 75–78 and 87. He last saw
  Penelope on 12 September 1591, two days before the date in Barker.
  He left Edward in August 1593 and cannot resolve its fate. His account
  probably identifies the Caen ship (89) by its captain and contact with
  Lancaster. It continues through the Bermuda wreck to the survivors’
  passage and May’s return (8589–8590).
- Preston’s passage (8513) qualifies through the Guiana objective in
  XIV. The Trinidad rendezvous failed. Davie describes a
  later meeting with Ralegh in July. His two Middleburgh flyboats (8599)
  may overlap the Flemish trader at Cumana (8533). The names do not
  establish a match.
- The intercepted letters distinguish Biscaino’s outward and successful
  return passages from an earlier capture (8606–8608). The year 1588
  is his dating. The identification of the captor comes from a sidenote.
- Sherley and Parker combined raiding with a search for a passage to the
  South Sea. The flagship records distinguish the boat journey from the
  ships’ calls. Drake’s circumnavigation retains ID 8423 and the order of
  Cano and Guatulco from XIV. The conflicting dates and uncertain readings
  in the two XV accounts remain attributed.

Three follow-ups covered Preston’s connection to the earlier voyage and
missing draft links for Parker and Drake. The original sessions preserve
all replies. The final Drake correction needed a larger local history limit.

**Holds** include three potential duplicates in the Malacca
trade, voyages of unclear purpose and ships moved only as prizes. The
Cozumel episode in the first ruttier records a real diversion but leaves
the wider purpose unclear. Exclusions include military operations,
directions, proposed movements and inland travel.

Each acceptance verified the [XV backup](../sources/hakluyt_vol15/ingest.sqlite).
After reconciliation on 14 December at 14:32:57 CST all 135 rows matched
the live catalogue by ID and value. Refreshed XI–XIV backups matched
133, 67, 92 and 85 rows, respectively. All 8,172 DAS rows also matched.
All seven databases passed SQLite integrity checks.

Automatic approval review blocked the offsite backup because it would
send the catalogue, source files and interpreter sessions to Backblaze
without specific approval. A local catalogue snapshot passed its integrity check and
matched all 8,637 rows. The user later removed it.

[Assignment](../sources/hakluyt_vol15/prompt.md) ·
[Inventory](../sources/hakluyt_vol15/accounts.json) ·
[Batches](../sources/hakluyt_vol15/candidates/america/) ·
[Sessions](../data/agent-sessions/hakluyt_vol15/america/) ·
[Reconciliation](../sources/hakluyt_vol15/candidates/america/reconciliation.json) ·
[Verification](../sources/hakluyt_vol15/candidates/america/verification.json)

## Hakluyt volume XVI

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid,
vol. XVI, *Voyages of Circumnavigation, Part II, Miscellaneous, Index*
(Edinburgh, 1890). [CIHM 33132](https://archive.org/details/cihm_33132).
[Text and pagination](../sources/hakluyt_vol16/README.md).

The 36 targets cover contents items I–XVII, pp. 5–376 and the inserted
charter on pp. 369°–376°. They include accompanying letters, translations,
navigation notes and the map description. Items XVIII–XX are indices,
contents and subscribers. The pilot was Magoths and the petition of the
Delight crew, pp. 84–90. The other 18 batches used up to two targets each.

Reviewed all 36 targets on 14 December 2026. Of 317 drafts,
212 created records (8638–8849), 81 added evidence to existing records
and 24 were held. The volume contributes to 257 distinct records,
including 45 that predate this run. The [verification](../sources/hakluyt_vol16/candidates/world/verification.json)
lists links and hold reasons by batch and draft.

- The heading dates Chidley’s expedition to 1586. Magoths dates departure
  to 5 August 1589. The petition is dated 12 February 1589 and Magoths
  dates the retreat to 14 February 1590. Record 88 does not identify the
  ship that visited Trinidada. The four English survivors’ return from
  Cherbourg is a separate passage (8643).
- Pretty and Fuller describe the same circumnavigation by Desire (8644)
  and capture of Santa Anna (8652). They name different masters of Desire.
  Pretty’s reference to Minion at Saint Vincent probably concerns 8450.
  The account places Christopher Hare aboard. Grigs names Stephen Hare as
  master. Wood’s three ships remain together at 8366 because the letters
  do not distinguish their movements.
- Cliffe’s account of Winter extends Elizabeth (8624) through its return
  via Brazil to Ilfoord-combe on 2 June 1579. His dates for the separation
  differ from the other narratives. The identification of the Portuguese
  wine ship with the later Prize remains tentative (8630).
- The printed contents omit Sarracoll’s Cumberland account beginning on
  p. 193. The Ward packet includes it in full. XI’s vice-admiral Lyster
  was captain of Clifford (9). Sarracoll distinguishes Red Dragon, Roe
  and Dorothie (8664–8666). Abraham Cocke’s vessel taken in 1587 (8670)
  is separate from his later reported attempt (8469).
- Ward names Fenton’s flagship Gallion Leicester (8456) and distinguishes
  Edward Bonauenture (8662). Vaz describes their Brazilian calls together.
  John Drake’s pinnace was Francis (8457). The accounts name different
  masters and disagree about how many people escaped captivity by canoe.
- Vaz retells the Oxnam, Orellana, Orzua and Drake voyages. The gold
  pinnace lost at the mouth of the Marannon (8679) is distinct from the
  continuing flotilla (8518). A pinnace in the Plate may be Dorothie.
  The report supplies no name, so the draft stays on hold.
- The Strait settlement narrative distinguishes ships wrecked, diverted
  and detached before the failed landing (8707–8715). The earlier
  collective report at 8642 now follows Ribera’s returning group, with
  the colony ship and its later passage at 8716–8717. The survivor taken
  up by Delight is not assigned to an individual ship.
- The unnamed Solomon Islands ship in Hawkes (8496) may overlap one of
  Mendaña’s ships (8726–8727). The landing accounts differ and Hawkes
  supplies no secure identity.
- Galvano distinguishes the wrecked flagship of Columbus’s first voyage
  (8363), the outward consorts (8746) and the return (8747). His printed
  date for the departure of the second expedition (8367) precedes his
  own date for the first return. Both dates are preserved.
- The two outward accounts for Magellan are reconciled as five ships,
  with provisional matches for the unnamed consorts. Vaz names Victorie
  (8359 outward, 8695 homeward). Galvano identifies the returning ship
  through the cloves. The two writers differ on the losses at Saint
  Iulian or the Strait (8694) and after Magellan’s death (8692). The
  separate return to Castile is 8802. Trinitie’s later Pacific attempt
  from Tidore is 8808.
- Galvano supplies additional evidence on the Corte-Real brothers
  (8360, 8448–8449). His two Bastidas notices (8760, 8764) may overlap.
  The dates and incidents differ. The Solis expedition that returned to
  Spain (8685) remains separate from his fatal voyage (8789).
- Galvano’s Pizarro chronology is compressed. His outward departure and
  return to Panama are provisionally linked to 8721. Almagro’s separate
  search (8817) may overlap aspects of Vaz’s relief account (8722–8723).
- Cortés’s first reconnaissance (8499) now follows Hurtado. His consort
  is 8832. The second (8500) follows Bezerra, with the separated ship
  at 8834. On the third voyage Cortés’s vessel retains 8501, with consorts
  at 8838–8839. The sequence is a probable match to the earlier undated
  reports. Galvano’s fleet summaries for Ulloa and Alarchon supply no
  additional ship identities.
- Gilbert’s Bernard de la Torre and Galvano’s Bartholomew are provisionally
  linked at 8358. The accounts differ in dates, endpoints and name. The
  attempted crossing from Tidore by Rotha (8848) has an uncertain text
  at the break between pp. 374 and 375. No arrival in New Spain is inferred.

Of 36 targets, 11 yielded inclusions, six provided supporting evidence,
seven were excluded and 12 contained holds. These 12 also have accepted
records. Holds include voyages of uncertain purpose, possible duplicates
and draft passages confined to inland travel or transport. Exclusions
include general trade descriptions, licensing, careening, the dedication
and the charter. All 36 targets are complete.

Each acceptance verified the [automatic source file](../sources/hakluyt_vol16/ingest.sqlite).
At the final check on 14 December 2026 at 15:33:11 CST all 257 rows matched
the catalogue by ID and value. Both databases passed integrity checks.
The first sandbox attempt had no DNS resolution and no saved turn. The
network-enabled retry completed the pilot. Usage below covers 19 recorded
responses. No separate local or offsite backup was made.

[Assignment](../sources/hakluyt_vol16/prompt.md) ·
[Inventory](../sources/hakluyt_vol16/accounts.json) ·
[Batches](../sources/hakluyt_vol16/candidates/world/) ·
[Sessions](../data/agent-sessions/hakluyt_vol16/world/) ·
[Reconciliation](../sources/hakluyt_vol16/candidates/world/reconciliation.json)

## Hakluyt volumes I–X

**14 December 2026.** Added 262 records (8850–9111) and updated 49
distinct IDs from before the series. The additions now comprise 216
vessel and 46 fleet records. Volume I originally counted Pet and
Jackman together. Volume IV identified their ships separately.

Reviewed all 228 sections covering 109,554 working lines. Of 431 drafts,
140 supplied evidence for another record and 29 were held. Sections
marked uncertain can still have linked voyages. None are pending.

Each of 94 batches had a fresh interpreter session. The 105 calls used
2,652,519 tokens, about $7.80. For each volume the pilot was checked
against the scan. Later reviews used summaries. Working lines include
Gutenberg front matter. Page alignments outside the pilots are approximate.

The CLI verified every import. The catalogue and all ten source files
passed integrity checks. All 343 source rows matched their respective
import checkpoints. They cover 311 distinct records. Later volumes
added evidence to 32 earlier source rows across I, III, IV, V and VI.
All 8,800 unrelated catalogue records were unchanged.

The row counts link to the source files. API time sums concurrent calls.

| Volume | Batches | Verified rows | Last check (CST) | API minutes |
| --- | ---: | ---: | ---: | ---: |
| [I](#hakluyt-volume-i) | 9 | [19](../sources/hakluyt_vol1/ingest.sqlite) | 16:14:39 | 3.3 |
| [II](#hakluyt-volume-ii) | 7 | [0](../sources/hakluyt_vol2/ingest.sqlite) | 16:16:28 | 0.4 |
| [III](#hakluyt-volume-iii) | 10 | [40](../sources/hakluyt_vol3/ingest.sqlite) | 16:23:55 | 10.7 |
| [IV](#hakluyt-volume-iv) | 11 | [53](../sources/hakluyt_vol4/ingest.sqlite) | 16:30:38 | 9.3 |
| [V](#hakluyt-volume-v) | 11 | [18](../sources/hakluyt_vol5/ingest.sqlite) | 16:36:30 | 4.1 |
| [VI](#hakluyt-volume-vi) | 7 | [22](../sources/hakluyt_vol6/ingest.sqlite) | 16:42:15 | 4.0 |
| [VII](#hakluyt-volume-vii) | 11 | [101](../sources/hakluyt_vol7/ingest.sqlite) | 16:53:10 | 12.6 |
| [VIII](#hakluyt-volume-viii) | 7 | [0](../sources/hakluyt_vol8/ingest.sqlite) | 16:54:49 | 0.5 |
| [IX](#hakluyt-volume-ix) | 12 | [45](../sources/hakluyt_vol9/ingest.sqlite) | 17:02:25 | 8.5 |
| [X](#hakluyt-volume-x) | 9 | [45](../sources/hakluyt_vol10/ingest.sqlite) | 17:14:52 | 7.7 |

## Hakluyt volume I

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. I,
*Northern Europe* (Edinburgh, 1884).
[Gutenberg 7182](https://www.gutenberg.org/ebooks/7182) ·
[CIHM 33117](https://archive.org/details/cihm_33117).

**8 added** (6 vessel, 2 fleet), IDs 8850–8857. Updated 11 earlier records
(IDs 9, 8306, 8354, 8362–8363, 8423, 8456, 8644, 8662, 8664, 8750). Reviewed
24 sections covering lines 61–13596 (1 include, 3 support, 16 exclude, 4
uncertain). Of 22 drafts, 12 linked to other records and 2 were held.

The scan title page gives 1884. The pilot checked Thorlacius’s letter
on pp. 344–346. Its report of annual English voyages to Greenland
identifies no sailing. Coverage includes all prefatory items, both
entries numbered 31, the Iceland commentary and the final letter.

- The first preface’s five ships and 300 people probably refer to Fabian’s
  1498 Cabot sailing (8354). The total belongs to the expedition.
  Warde, Withrington and Lister match 8662, 8664 and 9.
- The prefaces describe Chanceler’s opening of the Russian route
  (8850) and Drake’s prize, identified in VII as Sant Philip (8851).
  Volumes III–IV supply the accounts of Burrough, Pet and Jackman,
  Narva and Jenkinson’s two Caspian crossings (8852–8856, 8917).
  The German ship carrying copper sailed from Vopnafiord in 1591 (8857).
- Held the unnamed Balsara–Goa itinerary. It probably describes
  Newbery and Fitch’s two passages in [X](#hakluyt-volume-x)
  (9093–9094). The Frobisher date range cannot identify a ship or
  sailing. Iceland II’s dispatch and residence reports leave passage
  details and purposes unclear. Much of the other material predates 1450.

[Assignment](../sources/hakluyt_vol1/prompt.md) ·
[Inventory](../sources/hakluyt_vol1/accounts.json) ·
[Batches](../sources/hakluyt_vol1/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol1/read/) ·
[Decisions and IDs](../sources/hakluyt_vol1/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol1/candidates/read/reconciliation.json)

## Hakluyt volume II

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. II,
*North-Eastern Europe and Adjacent Countries, Part I, Tartary* (Edinburgh, 1885).
[Gutenberg 7466](https://www.gutenberg.org/ebooks/7466) ·
[CIHM 33118](https://archive.org/details/cihm_33118).

**No new or updated records.** Reviewed 7 sections covering lines 60–7766.
All seven were excluded.

The pilot checked Yuo of Narbona’s epistle (pp. 5–8). Its 1243 account,
Carpini’s narratives and Rubruquis’s travels predate 1450. Later notes
on Vermigli and the survivors of the Jeanette supply no qualifying
departure. The scan confirms the incomplete sentence and printed
notice of missing text at the end of p. 213.

[Assignment](../sources/hakluyt_vol2/prompt.md) ·
[Inventory](../sources/hakluyt_vol2/accounts.json) ·
[Batches](../sources/hakluyt_vol2/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol2/read/) ·
[Decisions and IDs](../sources/hakluyt_vol2/candidates/read/verification.json)

## Hakluyt volume III

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. III,
*The Muscovy Company and the North-Eastern Passage, Section I* (Edinburgh, 1886).
[Gutenberg 7476](https://www.gutenberg.org/ebooks/7476) ·
[CIHM 33119](https://archive.org/details/cihm_33119).

**35 added** (34 vessel, 1 fleet), IDs 8858–8892. Updated 5 earlier records
(IDs 8362, 8850, 8852, 8855–8856). Reviewed 38 sections covering lines
59–12803 (14 include, 13 support, 6 exclude, 5 uncertain). Of 69 drafts, 32
linked to other records and 2 were held.

The pilot checked Gray on pp. 178–179 and Jenkinson on p. 326.
Gray reports preparations and inland movements. Harry of London
carried the queen’s envoy to St Nicholas Bay (8858). Moscow was an
onward journey. Coverage includes the genealogy, company and royal
documents, journals, privileges, trading notes and final dispatch.

- The first expedition now has three ships. Bona Esperanza (8362)
  and Bona Confidentia (8859) wintered at Arzina. Edward Bonauenture
  (8850) reached Russia. Willoughby’s journal and Adams date departure
  from Ratcliffe to 10 and 20 May 1553 respectively. The charter’s two
  unnamed ships were reconciled in a follow-up to the same interpreter.
- An editorial note dates dispatch of the two recovered ships to 1555.
  Incent places both in the 1556 embassy convoy (8860–8861). His dates
  for the wreck of the Edward differ from the sidenote and editor.
  Burrough’s later inquiry concerns the same losses.
- The Searchthrift’s attempt toward the Ob belongs to Burrough (8852).
  In 1557 Napea boarded the Primerose at Gravesend on 3 May. Jenkinson
  dates sailing to 12 May. The accounts give 12 and 13 July for arrival
  at St Nicholas. They distinguish the four outward ships and their
  return departures. The instructions give 1577 above a 1557 subscription.
- Jenkinson’s bark (8855) unloaded opposite Manguslaue after a storm.
  The preface in I gives the port itself. The bark met on the return
  supplied an anchor, but its own purpose is unclear.
- Jenkinson’s second Caspian passage (8856) reached Derbent and
  Shabran. His year conflicts with the sequence. The Swallow’s
  London return in 1564 (8886) is distinct from Hawkins’s Swallow
  (8557). Two unnamed returning ships in a copied letter lack
  a secure date. The account of the Boghar return, the 1555
  instructions and the reported Cathay routes cannot resolve
  additional sailings.

[Assignment](../sources/hakluyt_vol3/prompt.md) ·
[Inventory](../sources/hakluyt_vol3/accounts.json) ·
[Batches](../sources/hakluyt_vol3/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol3/read/) ·
[Decisions and IDs](../sources/hakluyt_vol3/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol3/candidates/read/reconciliation.json)

## Hakluyt volume IV

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. IV,
*The Muscovy Company and the North-Eastern Passage, Section II* (Edinburgh, 1886).
[Gutenberg 7769](https://www.gutenberg.org/ebooks/7769) ·
[CIHM 33120](https://archive.org/details/cihm_33120).

**37 added** (32 vessel, 5 fleet), IDs 8893–8929. Updated 16 earlier records
(IDs 8362, 8850, 8852–8856, 8858–8863, 8866, 8868, 8870). Reviewed 37
sections covering lines 58–11966 (17 include, 9 support, 5 exclude, 6
uncertain). Of 72 drafts, 27 linked to other records and 8 were held.

Coverage runs from the privileges of 1567 to Metellus, including the
verse letters, instructions, correspondence, regional descriptions
and Fletcher’s book. The combined indices and contents for II–IV are
finding aids. The conflicting printed sequence around pp. 282–287
is cited with working lines.

- The pilot letter (pp. 63–64) distinguishes the winter delivery by
  three ships (8893) from Burrough’s thirteen merchant ships (8854).
  Five refers to the captured vessels. The letter places the encounter
  near Tuttee. The preface in I mentions interception in the Sound
  of Denmark. The letter places Hodsdon at Narva on Burrough’s arrival.
- Randolph’s embassy sidenote puts Bannister and Ducket on Harry
  (8894), landing 23 July 1568. The fifth Persia narrative places them
  boarding Thomas Bonauenture (8898) at Yeraslaue on 3 July that year.
  Both dates remain. Their return from St Nicholas (8900) follows the
  loss of the bark (8899).
- The commission to Bassendine is dated 1588. Goldsmid dates the
  journey to 1578 and tentatively links a wreck to it. Record 8896
  assigns none of the proposed calls. The commission’s retrospective
  of the Searchthrift’s 1556 return supports 8852.
- Lane reports 70 deaths across the two ships at Arzina (8362, 8859).
  He supposes that both recovered ships sank without news (8860–8861).
  Volume III describes a wreck and later sightings in Norway. Lane also
  places both Burrough brothers and eight others on Serchthrift.
- The 1580 expedition now has separate records. Pet’s George keeps
  8853. Jackman’s William (8917) wintered in Norway and sailed again
  in February 1581. Its fate is unknown. Balak’s report of Alferius
  reaching the Ob (8929) is distinct from a proposed Cathay voyage.
- Holds include journeys lacking a clear sea leg, unidentified relief
  vessels and possible overlaps in the grain and Shamaki reports.
  The 1582 instructions establish readiness. They do not establish
  the departure of the entire fleet.

[Assignment](../sources/hakluyt_vol4/prompt.md) ·
[Inventory](../sources/hakluyt_vol4/accounts.json) ·
[Batches](../sources/hakluyt_vol4/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol4/read/) ·
[Decisions and IDs](../sources/hakluyt_vol4/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol4/candidates/read/reconciliation.json)

## Hakluyt volume V

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. V,
*Central and Southern Europe* (Edinburgh, 1887).
[Gutenberg 7900](https://www.gutenberg.org/ebooks/7900) ·
[CIHM 33121](https://archive.org/details/cihm_33121).

**16 added** (15 vessel, 1 fleet), IDs 8930–8945. Updated 2 earlier records
(IDs 59–60). Reviewed 31 sections covering lines 59–12967 (9 include, 3
support, 16 exclude, 3 uncertain). Of 23 drafts, 3 linked to other records
and 4 were held.

Coverage runs from the Hanseatic documents to the empress’s letter.
The medieval accounts fall outside the period. Grants, ledgers and
safe conducts alone establish no departures.

- Williamson’s accounts (pilot, pp. 179–181) name Holy Crosse and
  Mathew Gonson about 1534 (8930–8931). The captain’s sentence calls
  the latter Mathew Crosse. The 1535 passage (8932) is separate.
  At Rhodes two diverted merchant ships qualify (8933–8934).
- Baker’s first Guinea heading gives October 1562. Rutter (XI, XL)
  gives 25 February 1562. Both identify Minion and Primrose or
  Primerose and the same sponsors. Baker leaves his own ship unnamed.
- The second expedition (8936–8937) reached Guinea with both ships
  after leaving in November 1563. The similarly named vessels in XI
  sailed in 1564 and Merline sank en route. Baker’s return aboard a
  French vessel (8938) is separate.
- Two notices support Bodenham’s Aucher (8939). Harborne’s 1578
  crossing to Hamburg (8941) precedes the Susan voyage (8943).
  His overland return adds no ship.
- Held Campion’s undated Messina sale for possible overlap with 8932
  and three passages of Martinengo after captivity for lack of a
  qualifying purpose.

[Assignment](../sources/hakluyt_vol5/prompt.md) ·
[Inventory](../sources/hakluyt_vol5/accounts.json) ·
[Batches](../sources/hakluyt_vol5/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol5/read/) ·
[Decisions and IDs](../sources/hakluyt_vol5/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol5/candidates/read/reconciliation.json)

## Hakluyt volume VI

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. VI,
*Madeira and the Canaries, Ancient Asia, Africa, &c.* (Edinburgh, 1887).
[Gutenberg 8107](https://www.gutenberg.org/ebooks/8107) ·
[CIHM 33122](https://archive.org/details/cihm_33122).

**5 added** (4 vessel, 1 fleet), IDs 8946–8950. Updated 17 earlier records
(IDs 73, 77, 8306–8309, 8312–8314, 8353, 8362–8363, 8423, 8529, 8554, 8654,
8852). Reviewed 18 sections covering lines 64–8264 (1 include, 2 support, 11
exclude, 4 uncertain). Of 27 drafts, 18 linked to other records and 4 were
held.

The dedication, island accounts, *Fardle of Facions*, Dutch campaign
and Davis’s *Worldes Hydrographical Discription* are covered. Descriptions
of regular trade in the *Fardle* identify no individual voyage in scope.

- The Thorne pilot (p. 19) repeats the report of Thomas Tison in XV
  (8554). Loading aboard Christopher of Cadiz establishes no departure.
- The dedication groups the claimed 67° to Florida discovery under
  Henry VII. The geography fits the conflicting Cabot reports (8353).
  No new itinerary follows. Stevens and Lancaster support 73 and 77.
- Fitch and Newbery left London in 1583 (8946). Held the notice of
  Fitch’s 1591 return. [Volume X](#hakluyt-volume-x) identifies
  the Tripolis–London passage (9103). Le Maire’s 1682 Canary
  visit lacks a stated purpose.
- The Dutch campaign yielded three captured merchant passages
  (8947–8949). Coronado’s reported meeting with merchant ships (8950)
  gives no secure origin. The connection to Asia is conjectural.
  Held Mendoza’s fleet for possible overlap with Alarchon, and the
  undated Corte-Real attempt.
- A follow-up confirmed that Davis in VI gives 29 September for his
  first return, with no year or separate date for his consort.
  XII gives 19 and 30 September 1585 (8306–8307). His two unnamed
  fishing consorts on the third voyage support 8313–8314 collectively.
  References to Colón and to the Strait of Magellan are provisional
  matches to 8363 and 8654.

[Assignment](../sources/hakluyt_vol6/prompt.md) ·
[Inventory](../sources/hakluyt_vol6/accounts.json) ·
[Batches](../sources/hakluyt_vol6/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol6/read/) ·
[Decisions and IDs](../sources/hakluyt_vol6/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol6/candidates/read/reconciliation.json)

## Hakluyt volume VII

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. VII,
*England’s Naval Exploits Against Spain* (Edinburgh, 1888).
[Gutenberg 9148](https://www.gutenberg.org/ebooks/9148) ·
[CIHM 33123](https://archive.org/details/cihm_33123).

**99 added** (67 vessel, 32 fleet), IDs 8951–9049. Updated 2 earlier records
(IDs 8719, 8851). Reviewed 20 sections covering lines 66–9121 (14 include, 4
exclude, 2 uncertain). Of 112 drafts, 9 linked to other records and 4 were
held.

Covered I–XVIII, including the royal commission, both Admiral’s letters,
the poem and Linschoten’s testimony split by year. The combined index
and contents for V–VII served as finding aids.

- The Centurion pilot (VIII, pp. 90–93) covers two passages
  (8951–8952), distinct from the earlier Genoa voyage (13).
  Dolphin was lost (8953). Two other ships fled (8954).
  A follow-up added the other outward merchant ships as a group
  (8955). Their ports and any overlap of hulls are unknown.
- Euesham supports Sarmiento’s capture in XVI (8719). He confirms
  the captive’s arrival in England, leaving the bark’s fate unclear.
  The Cádiz account identifies Drake’s homeward prize in I as Sant
  Philip (8851). The outward passage carrying Japanese princes is
  8963. A follow-up distinguished cargo in Cádiz road from evidence
  of a sailing.
- Winkfield’s sixty or more hulks include a two-mizzen vessel
  (8966–8967). The ten ships returning in July 1590 (8986–8995)
  include an earlier Centurion passage.
- Ralegh, the examination and Flicke overlap on the 1591 homeward
  fleet (8996). Accounts X and XI give 77 and 75 departures from
  Havana. The General and Vice Admiral (9001–9002), Pilgrim and
  Wats’s prizes (8997–8998) and Flicke’s three prizes (9003–9005)
  have separate records.
- A follow-up separated the October Terceira arrivals from Flores’s
  November ships (9012–9013). Wright’s 15 or 16 on 8 October 1589
  and Linschoten’s 14 on 9 October probably overlap (8981).
  Keep the two escapees (9008) outside the captured group. The Malacca
  wreck (9029) may be Linschoten’s own vessel (9006). The account
  connects him to salvaged goods without identifying the hull.
- For 1591, Linschoten’s 35 losses among 50 ships from New Spain
  conflict with 19 among 52 in item X (9000). His combined naval and
  merchant total cannot establish merchant losses. XVIII distinguishes
  the five outward and five return passages of 1585–1586 (9040–9049).
- Held two undated capture tallies, a possible repeat silver prize
  and a dogfish group of uncertain purpose. Excluded purely military
  sailings, the *Revenge* retelling and planned movements.

[Assignment](../sources/hakluyt_vol7/prompt.md) ·
[Inventory](../sources/hakluyt_vol7/accounts.json) ·
[Batches](../sources/hakluyt_vol7/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol7/read/) ·
[Decisions and IDs](../sources/hakluyt_vol7/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol7/candidates/read/reconciliation.json)

## Hakluyt volume VIII

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. VIII,
*Asia, Part I* (Edinburgh, 1888).
[Gutenberg 9815](https://www.gutenberg.org/ebooks/9815) ·
[CIHM 33124](https://archive.org/details/cihm_33124).

**No new or updated records.** Reviewed 16 sections covering lines 68–10088.
All 16 were excluded.

The pilgrimages, crusading accounts and Mandeville texts through
the court of the Great Khan predate 1450. The pilot (pp. 39–40)
places Tilney’s knighting in Richard I’s reign. The year 1556 concerns
ownership of the book. Bale gives 1332 for Mandeville’s departure,
the Latin account and English prologue 1322. Neither reading qualifies.

[Assignment](../sources/hakluyt_vol8/prompt.md) ·
[Inventory](../sources/hakluyt_vol8/accounts.json) ·
[Batches](../sources/hakluyt_vol8/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol8/read/) ·
[Decisions and IDs](../sources/hakluyt_vol8/candidates/read/verification.json)

## Hakluyt volume IX

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. IX,
*Asia, Part II* (Edinburgh, 1889).
[Gutenberg 10673](https://www.gutenberg.org/ebooks/10673) ·
[CIHM 33125](https://archive.org/details/cihm_33125).

**43 added** (41 vessel, 2 fleet), IDs 9050–9092. Updated 2 earlier records
(IDs 8758, 8945). Reviewed 20 sections covering lines 29–12600 (8 include, 1
support, 11 exclude). Of 47 drafts, 4 linked to other records and 0 were
held.

The continuation of Mandeville and both versions of Odoric predate
1450. The commission for Foster and the annual Mecca itinerary establish
no individual commercial sailing. Coverage includes the measures,
monsoons and revenues. The last scan page is numbered 367 after 336.

- In the pilot (pp. 187–191, 194), the passport gives Malta as an
  actual call for Raynolds (9050). It licenses future trade. The
  English version calls the master Daniel once and David elsewhere.
  The Chio order repeats the detention already reported in V (8945).
- **Possible overlap.** The undated account of the detention and
  release of Reynoldes at Malta in XIII, XXII.a (8419), probably describes
  the same incident. XIII gives no master or date to confirm it.
  Both IDs remain. Count the detention once pending further evidence.
  The account settlement in X (9095) establishes no further voyage
  of the bark.
- Locke’s two paid pilgrim passages aboard Fila Cauena (9052–9053)
  are distinct. Aldersey’s 1581 journey (9054–9057) includes a
  wrecked departure he missed (9054). It precedes the second journey
  in XI. A return reported without evidence of trade or hire adds
  no separate passage.
- Fredericke’s first departure (9058) reads 1653 on p. 224, scan 231.
  Embedded text and two OCR readings agree with Gutenberg. The date
  conflicts with his account of travel in the 1560s and arrival back
  in Venice in 1581 (9086). No corrected year is assumed. The closing
  recollection supports 9059. The arrival at Martauan continues 9069.
- The monsoon tables include San Lorenzo (9087) and the reported
  discovery and provisioning stop at St Helena. The latter probably
  refers to the voyage of Iohn de Noua (8758). IX supplies no ship
  name or year. Wrag’s account distinguishes Ascension’s outward
  and return passages (9088–9089) and three later ships (9090–9092).
- Follow-ups fixed non-text reasons in batches 7 and 10 and the
  opening Fredericke page citation in batch 9.

[Assignment](../sources/hakluyt_vol9/prompt.md) ·
[Inventory](../sources/hakluyt_vol9/accounts.json) ·
[Batches](../sources/hakluyt_vol9/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol9/read/) ·
[Decisions and IDs](../sources/hakluyt_vol9/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol9/candidates/read/reconciliation.json)

## Hakluyt volume X

Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. X,
*Asia, Part III* (Edinburgh, 1889).
[Gutenberg 11948](https://www.gutenberg.org/ebooks/11948) ·
[CIHM 33126](https://archive.org/details/cihm_33126).

**19 added** (16 vessel, 3 fleet), IDs 9093–9111. Updated 26 earlier records
(IDs 75–77, 134–138, 143–150, 403–409, 8423, 8644, 8946). Reviewed 17
sections covering lines 55–10952 (6 include, 4 support, 5 exclude, 2
uncertain). Of 59 drafts, 35 linked to other records and 5 were held.

The pilot checked the four letters from Ormus and Goa on pp. 15–21.
La Brocquière’s 1432–1433 journey predates 1450. The introduction,
patents, Dutch prefaces and closing journal are covered.

- The Tiger (8946) carried Newbery, Fitch and Eldred to Tripolis.
  Newbery gives 30 April 1583 for the road, Eldred 1 May for arrival.
  The patent supplies mission and funding evidence only. Fitch’s
  return from Tripolis reached London on 29 April 1591 (9103).
  Eldred came back on Hercules (9104). His Ioppe excursion lacks
  evidence of trade, hire or exploration.
- From Balsara to Ormus (9093), Newbery gives 4 September 1583
  and Fitch 5 September. Linschoten gives December. A different
  ship took the detained merchants to Goa (9094). Fitch’s letter
  reports 114 horses and arrival on 29 November. His narrative
  reports 124 horses and dates the Diu and Chaul calls. Two
  sidenotes give 20 November for Goa. Daman remains uncertain.
  The charge against Drake at Maluco (8423) is hearsay.
- The first Dutch expedition matches DAS 134–137 and 403–405.
  Amsterdam burned. The three survivors left Bali after reanchoring
  on 25 February 1597. DAS records St Helena, where the narrative
  describes an offshore reunion. The narrator explicitly says his
  ship did not anchor. Portuguese spice ships anchored there (9107).
- The second expedition matches 143–150 and 406–409. The journal
  covers the same ships. Retained the competing masters, capacities
  and dates, including 11, 12 and 13 January 1599 for the homeward
  sailing. Four other ships actually left Bantam for the Moluccas
  (9108–9111). Their arrival is unreported. Long barke of Zeeland
  probably matches LANGEBARK (138).
- Held Linschoten’s undifferentiated journey and two Lisbon ships
  of unclear purpose. The spring 1599 supply and the two Rotterdam
  fleets may overlap DAS 161–163 and 151–160 respectively. Two
  follow-ups checked the Asian itinerary and the patent.

[Assignment](../sources/hakluyt_vol10/prompt.md) ·
[Inventory](../sources/hakluyt_vol10/accounts.json) ·
[Batches](../sources/hakluyt_vol10/candidates/read/) ·
[Sessions](../data/agent-sessions/hakluyt_vol10/read/) ·
[Decisions and IDs](../sources/hakluyt_vol10/candidates/read/verification.json) ·
[Reconciliation](../sources/hakluyt_vol10/candidates/read/reconciliation.json)

## Hakluyt water voyages

**2,342 records added** across all 16 volumes (1,640 vessel, 702 fleet).
The catalogue now has 3,301 records supported by Hakluyt, up from 959.
Linked evidence to 138 earlier records. Six more received note corrections
(40, 44, 67, 77, 112 and 8726). All 9,111 pre-existing IDs remain intact.

The [broader scope](DATA.md#scope) covers documented journeys by water
of any date or purpose, including military, inland and local voyages.
Reported and legendary journeys are attributed to their sources.
Plans, general traffic and land travel stay in the inventories.

Rechecked 562 substantive sections. The index and contents in XI served
as finding aids. The original and supplemental inventories together link
476 sections to voyages, up from 359. The remaining 86 have reasons,
including instructions, general descriptions and retellings of voyages
already covered. Section counts do not measure the share of voyages found.

| First pass | Sections reviewed | Sections with links in the supplement | Sections linked to new records |
| --- | ---: | ---: | ---: |
| Excluded | 168 | 97 | 91 |
| Uncertain | 74 | 64 | 62 |
| Included | 202 | 173 | 163 |
| Supporting evidence | 118 | 49 | 47 |

Earlier exclusions and uncertain sections supplied 1,106 distinct new
records. A closer reading of sections already used for evidence supplied
another 1,236. Revisited 104 earlier holds, including five groups in XI.
Of these, 96 now have related records, including possible matches.
The rest concern three travellers via Narva (IV), two prize totals (VII),
two river approaches and a merchant’s captivity (XV).

The earlier logs and `accounts.json` preserve the first pass. The links
below open the supplementary inventories, with decisions and IDs. An
exclusion here can mean the passage was already covered. Check times
link to verification results and decisions on holds. See each volume’s
`prompt.md` for the assignment, `candidates/water/` for the packets and
resolutions, and `data/agent-sessions/hakluyt_volN/water/` for sessions.
The XI follow-up uses `coastal-reports` in place of `water`.

| Volume | Sections | Drafts | Added | Matched | Held | New IDs | Source rows verified | Last check (CST) | Calls | Cost |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: |
| [I](../sources/hakluyt_vol1/water.json) | 24 | 229 | 189 | 40 | 0 | 9112–9300 | [221](../sources/hakluyt_vol1/ingest.sqlite) | [12-14 19:06:30](../sources/hakluyt_vol1/candidates/water/verification.json) | 14 | $1.51 |
| [II](../sources/hakluyt_vol2/water.json) | 8 | 7 | 5 | 1 | 1 | 9301–9305 | [6](../sources/hakluyt_vol2/ingest.sqlite) | [12-14 19:10:10](../sources/hakluyt_vol2/candidates/water/verification.json) | 7 | $0.52 |
| [III](../sources/hakluyt_vol3/water.json) | 40 | 53 | 46 | 6 | 1 | 9306–9351 | [87](../sources/hakluyt_vol3/ingest.sqlite) | [12-14 19:19:40](../sources/hakluyt_vol3/candidates/water/verification.json) | 14 | $0.84 |
| [IV](../sources/hakluyt_vol4/water.json) | 37 | 82 | 68 | 13 | 1 | 9352–9419 | [126](../sources/hakluyt_vol4/ingest.sqlite) | [12-14 19:25:34](../sources/hakluyt_vol4/candidates/water/verification.json) | 10 | $0.93 |
| [V](../sources/hakluyt_vol5/water.json) | 31 | 180 | 171 | 9 | 0 | 9420–9499, 9501–9591 | [191](../sources/hakluyt_vol5/ingest.sqlite) | [12-14 19:34:25](../sources/hakluyt_vol5/candidates/water/verification.json) | 17 | $1.28 |
| [VI](../sources/hakluyt_vol6/water.json) | 18 | 70 | 53 | 12 | 5 | 9592–9644 | [85](../sources/hakluyt_vol6/ingest.sqlite) | [12-14 19:40:30](../sources/hakluyt_vol6/candidates/water/verification.json) | 10 | $0.67 |
| [VII](../sources/hakluyt_vol7/water.json) | 20 | 267 | 232 | 34 | 1 | 9645–9876 | [339](../sources/hakluyt_vol7/ingest.sqlite) | [12-14 19:54:30](../sources/hakluyt_vol7/candidates/water/verification.json) | 15 | $1.72 |
| [VIII](../sources/hakluyt_vol8/water.json) | 18 | 68 | 58 | 10 | 0 | 9877–9934 | [66](../sources/hakluyt_vol8/ingest.sqlite) | [12-14 19:59:30](../sources/hakluyt_vol8/candidates/water/verification.json) | 9 | $0.83 |
| [IX](../sources/hakluyt_vol9/water.json) | 20 | 88 | 75 | 13 | 0 | 9935–10009 | [121](../sources/hakluyt_vol9/ingest.sqlite) | [12-14 20:06:25](../sources/hakluyt_vol9/candidates/water/verification.json) | 11 | $0.96 |
| [X](../sources/hakluyt_vol10/water.json) | 18 | 124 | 85 | 32 | 7 | 10010–10094 | [135](../sources/hakluyt_vol10/ingest.sqlite) | [12-14 20:13:35](../sources/hakluyt_vol10/candidates/water/verification.json) | 10 | $0.97 |
| [XI](../sources/hakluyt_vol11/water.json) | 77 | 227 | 199 | 21 | 7 | 10095–10293 | [343](../sources/hakluyt_vol11/ingest.sqlite) | [12-14 20:25:22](../sources/hakluyt_vol11/candidates/water/verification.json) | 17 | $1.63 |
| [XII](../sources/hakluyt_vol12/water.json) | 55 | 184 | 129 | 46 | 9 | 10294–10422 | [213](../sources/hakluyt_vol12/ingest.sqlite) | [12-14 20:35:35](../sources/hakluyt_vol12/candidates/water/verification.json) | 15 | $1.40 |
| [XIII](../sources/hakluyt_vol13/water.json) | 67 | 366 | 296 | 64 | 6 | 10423–10718 | [414](../sources/hakluyt_vol13/ingest.sqlite) | [12-14 20:52:09](../sources/hakluyt_vol13/candidates/water/verification.json) | 20 | $2.47 |
| [XIV](../sources/hakluyt_vol14/water.json) | 52 | 233 | 199 | 34 | 0 | 10719–10917 | [305](../sources/hakluyt_vol14/ingest.sqlite) | [12-14 21:04:34](../sources/hakluyt_vol14/candidates/water/verification.json) | 15 | $1.71 |
| [XV](../sources/hakluyt_vol15/water.json) | 48 | 371 | 309 | 60 | 2 | 10918–11226 | [477](../sources/hakluyt_vol15/ingest.sqlite) | [12-14 21:21:55](../sources/hakluyt_vol15/candidates/water/verification.json) | 21 | $2.41 |
| [XVI](../sources/hakluyt_vol16/water.json) | 37 | 279 | 222 | 56 | 1 | 11227–11448 | [511](../sources/hakluyt_vol16/ingest.sqlite) | [12-14 21:40:16](../sources/hakluyt_vol16/candidates/water/verification.json) | 24 | $1.88 |
| [XI follow-up](../sources/hakluyt_vol11/coastal-reports.json) | 2 | 7 | 6 | 1 | 0 | 11449–11454 | [349](../sources/hakluyt_vol11/ingest.sqlite) | [12-14 21:47:18](../sources/hakluyt_vol11/candidates/coastal-reports/verification.json) | 1 | $0.03 |

Splitting long accounts produced 570 working sections. Two passages in
XI received a follow-up. The CLI recorded 324 include, 39 support,
172 exclude and 37 uncertain decisions. Of 2,835 drafts, 452 matched
another record and 41 were held. Totals reflect the correction to V.

All 213 imports verified the source file. Counts reflect each run at
completion. Later volumes can add evidence to the same IDs. The catalogue
and all 16 source files passed integrity checks. The latest version of
each of the 3,301 records across these files matched the live catalogue
in every field. The 230 saved calls took 243.9 minutes in aggregate.

- **[I](../sources/hakluyt_vol1/prompt.md)** The Manx chronicle alone added 75 records. Its account
  and the preface assign eighty ships to opposite sides (9145, 9175).
  The Balsara itinerary supports the passage in X (9093). A broad date
  for Frobisher identifies no extra ship. The Iceland commentary includes
  stories the author rejects (9264–9266), labelled as legends.
- **[II](../sources/hakluyt_vol2/prompt.md)** The first pass found no eligible voyage. Added three
  of Rubruquis’s inland passages (9303–9305) and two English crossings in
  an editorial note (9301–9302). His account dates the voyage to Soldaia
  (9141) and disputes the envoy role. Held the merchants’ earlier arrival
  there because the text gives no mode of travel.
- **[III](../sources/hakluyt_vol3/prompt.md)** Added the four inland stages after Soroka (9306–9309),
  Napea’s river boats and the separate bark in the anchor agreement
  (9342). The unnamed homeward pair (9334) may overlap a larger convoy.
  Adams describes sledges and post horses, so Chanceler’s Dwina passage
  (9137) is disputed. Cheinie’s own return lacks a clear water leg.
- **[IV](../sources/hakluyt_vol4/prompt.md)** Distinguished the Tuttee departures and escapes (9352–9357)
  and the boats serving the sixth Persian venture. Recovered the Flanders
  crossing, Sauin and Glouer’s return and the grain shipment. A route via
  Narva alone does not establish water travel. The 1556 relief dispatch
  may overlap two known vessels, so it remains on hold.
- **[V](../sources/hakluyt_vol5/prompt.md)** Combined repeated Prussian missions (9431–9433).
  The 1404 seizures alone leave three Livonian voyages unproved.
  Malim’s 1192 conflicts with Foxe’s 1191 (9489). Gonson’s trade at
  Messina may coincide with 8932. The trumpeters continued by galley
  (9420). Recovered all three legs of Martinengo’s escape. The empress’s
  acknowledgment of gifts probably concerns the *Ascension* (9088).
- **[VI](../sources/hakluyt_vol6/prompt.md)** Recorded both stages of the Macham legend. The 1417
  Seville departure alone gives no embarkation. Matched Fitch’s return
  to 9103, included Le Maire’s 1682 visit (9611) and distinguished the
  Dutch fleet’s divisions at Gomera. Davis reports the two fishing ships’
  homeward departures (9641–9642). His Corte-Real and Mendoza notices
  remain possible repetitions. Held three other allusions or inferences
  without a distinct water journey.
- **[VII](../sources/hakluyt_vol7/prompt.md)** Matched the campaigns in the prefaces (9116, 9121–9124).
  Recovered the dogfish vessels (9717) and Preston’s passage (9730).
  His reported silver prize and Ralegh’s two prize totals lack identifiable
  voyages. The woad traders’ escape (9720) is distinct from the ship’s
  later crossings. Ralegh, Markham and Linschoten differ on the loss
  of the *Revenge* (9744). Held an unidentified galleon from the poem.
  Repeated Plymouth calls reflect the June 1596 turnback.
- **[VIII](../sources/hakluyt_vol8/prompt.md)** The first pass excluded the entire volume. Distinguished
  Baldwin’s busse (9877) and the relief fleets of his second and seventh
  years (9878, 9892). Matched Sighelmus and Ingulphus with VI. The fuller
  accounts identify fleets at Damiata and on Cornwall’s expedition
  (9600–9601). Mandeville’s claimed journeys include a water leg to
  Lanteryne explicit in Latin. Kept the variant names and disputed dates.
- **[IX](../sources/hakluyt_vol9/prompt.md)** The banishment account supports Mowbray’s crossing (9935).
  Matched Odoric’s two texts. The English island stages support 9947,
  without proving a single hull throughout. Locke’s story about Richard’s
  sister adds evidence to 9490. Fredericke’s Euphrates and Tigris passages
  (9983–9984) are distinct. Retained Banda as the galleon’s objective
  (9064). Distinguished the galleys and the ship they set out to help
  (9980–9981) from the *Raynolds* (9050).
- **[X](../sources/hakluyt_vol10/prompt.md)** La Brocquière’s lagoon crossing and 8 May 1432 departure
  are 10010–10011. Eldred describes the Euphrates bark to Felugia (9125)
  and an overland transfer before the Tigris passage (10016). He gives
  28 days for the latter, Fitch twelve. Recovered the Lisbon pair
  (10071), linked Linschoten’s general notice to 10015 and documented
  a whaling canoe (10089). Retained DAS endpoints with Hakluyt’s
  evidence on Engano. Four Dutch reports risk double counting unnamed
  ships. Three more drafts lack adequate evidence of water transport.
- **[XI](../sources/hakluyt_vol11/prompt.md)** The two chronicles differ over Mahdia and Tunis (9603).
  Recovered Dickenson’s Bristol ship, the *Greene Dragon*, the Benin
  boats, Fenner’s pinnace, the coppersmiths’ ship and *Make-speede*.
  The Patras sinking may duplicate 32. Linked Aldersey’s unnamed
  return to the *Tiger* (10) as a possible match. The Camarian arrival
  and Froes and Almeida at Fore support 10209–10210. Peter received
  letters from a caravel (10216) but his own passage remains unclear.
  Bends attests Cotton’s sealing venture and the escape (10230–10233).
  *Amity* and *Concord* carried letters (10260–10261). Matched Newport
  at Flores (8573), Coruña (9868) and the envoys’ return (9501).
  A [follow-up](../sources/hakluyt_vol11/coastal-reports.json) on
  pp. 136–137 added the reported English carrier at Mina (11450),
  the Hanta arrivals (11454) and the Shamma river boats on 17, 18 and
  20 January 1557 (11449, 11451–11453). The last group includes a
  distinct French boat. Lancaster’s report on p. 290 supports 10229.
  Corrected [older notes](../sources/hakluyt_vol11/candidates/coastal-reports/reconciliation.json)
  on 40, 44, 67, 77 and 112.
- **[XII](../sources/hakluyt_vol12/prompt.md)** Madoc’s legendary first landfall is unidentified (9117).
  His return and the later departure are 10294–10295. Distinguished
  dated canoe visits to Davis, Frobisher’s detached boats and the
  disputed Zeno narratives. The fish carrier seized near St John’s
  (10365) is distinct from the bark robbed at sea. Saluaterra reached
  Ireland (10405). Vrdaneta’s alleged transit (10406) is hearsay.
  Goldsmid’s notes include McClure (10421) and name the *Vega* (9313).
  The general Cabot and Frobisher notices, *Salamander* and Vespucci’s
  undifferentiated total do not establish additional identifiable voyages.
- **[XIII](../sources/hakluyt_vol13/prompt.md)** Reviewed the 647 marginal notes and 127 footnotes with their
  sections. Noël’s sons reached Canada (10525). Heriot’s 1586
  reference cannot distinguish 8382 and 8383. The *Mary Martin*
  sinking is a possible parallel to the *Maria Martin* seizure (32).
  Gourgues’s earlier African voyage is 10689. His three ships to
  Florida are 9604. Separate river journeys include the Saguenay
  party (10555) and the canoes and barges in Soto (10702–10705,
  10707–10718). Ayllon’s reported survivors (10706) conflict with
  Galvano’s account of a total loss (8806). The first Ramea prize,
  brief Frobisher, Davis and Velasques notices and the Virginia
  arrival in the 1587 dedication do not establish further sailings.
- **[XIV](../sources/hakluyt_vol14/prompt.md)** Cano’s advice frigate is 10720. Keymis and Vaz
  help identify Berreo’s camp-master (8538) and Orellana’s second
  expedition (8677). The River Plate canoe escape is 10755.
  The transfers of prisoners to a tanner’s house and a hospital (10797,
  10807) may be different accounts of the same transfer. Alarchon’s
  two river ascents are 10858–10859. The report of ships off Quivira
  remains disputed (10586). The five Guiana river craft (10882–10886)
  are separate from the waiting ships. Ralegh’s return is 10887.
  Reniger and Borey’s trade and the pilot’s eighteen Brazil voyages
  lack details that distinguish individual sailings.
- **[XV](../sources/hakluyt_vol15/prompt.md)** Ralegh’s galley, barge and two wherries continue
  from XIV (10882–10885). Only the barge is followed back to Trinidad.
  Keymis’s eighteen ships at Trinidad (10931) exclude de Vera’s ten.
  The governors’ separate dispatch is 10930. Preston’s ship (8513) is
  distinguished from Sommers’s. The two victuallers in May may be 86
  and 84. The pepper ship and escape probably match 81 and 10226.
  Savile and Avellaneda give conflicting accounts of Drake’s death
  (11124) and the fighting off Cuba. Silva confirms removals at Arica,
  farther north and at Payta (11207, 11217, 11223). The two boardings
  after Payta may overlap (11209, 11225). Held the Barima traders for
  lack of a clear water leg and a possible duplicate separated ship.
- **[XVI](../sources/hakluyt_vol16/prompt.md)** All 24 earlier holds have related passages. Ward and Vaz
  distinguish the three ships at São Vicente (8711–8712, 11321). The
  friars’ bark probably matches *Our Lady of Pity* (10754). Accounts
  differ on the company in Drake and Faireweather’s canoe (10755).
  Corrected the note on Mendaña’s flagship (8726) to distinguish the
  small craft survey (11370). Cabota’s pinnace journey (11359) and
  the Pizarro passages (11368, 8829) preserve different routes or
  landings. Galvano supports Ulloa’s two consorts (8506–8507) and the
  other two English departures in 1553 (8362, 8859). Their identities
  depend on XIV and III. The Cortés notices dated 1540 support 10763.
  Fidalgo’s junk reached the coast of Lugones (11448). Domingo swam
  ashore and has no vessel passage for this escape.

Both [interrupted requests in III](../sources/hakluyt_vol3/candidates/water/transport-events.json)
had zero saved turns. Retried batches 5 and 7 once each after checking
usage and process state. Charges for the interruptions are unknown and
excluded from totals.

**Correction after import.** The embassy of Ruy de Sousa to Edward IV
in V and XI is one mission. The 1481 heading and the truce instruments
of 1482 do not establish two departures. Kept 108 with both citations,
retired the duplicate 9500 and kept the return passage 9501. The
[correction](../sources/hakluyt_vol5/candidates/water/corrected-9500.json)
maps the original receipt to the current inventory and source file.
No other ID changed.

## DAS purpose review

**15 outward passages added on 14 December 2026**, IDs 11455–11469.
Rechecked 25 CSV records in [DAS, vol. II](#dutch-asiatic-shipping) under
the [general inclusion rule](DATA.md#scope). All 11,453 earlier catalogue
rows were unchanged.

- Eleven ships of the Nassausche Vloot (0296.1, 0298.1–0307.1) and
  VOGELSTRUIS (0764.6) had been excluded for military service. HAAS
  (0297.1) already had ID 597. HAZEWIND was sent back in June 1623.
  Its arrival is unknown.
- Three passages had been held for uncertain purpose. WATERHOEN (0970.1)
  left its fleet. LIJSTER (1191.1) carried a dispatch described in
  1225.2. OUWERKERK (4143.2) carried soldiers to the Cape. The two
  arrival fields describe one stop.
- The only outstanding departure question is LELIE (0786.1). The dated
  entry describes a wreck at anchor off Texel. ROB (0534.1) wrecked
  while ready to leave. Both remain in the inventory, along with five
  unused placeholders.

One pilot covered the selection. A follow-up preserved the complete
primary citations and confirmed the mapped DAS units. The two calls
took 159 seconds. The CLI verified the [DAS file](../sources/das/ingest.sqlite)
at 23:50:45 CST. All 8,187 rows matched the catalogue, including 20 shared
with Hakluyt. Every CSV record belongs to exactly one of the 8,194
descriptions. The catalogue and all 17 source files passed integrity
checks. All 11,468 records had the expected source links and an exact
match in at least one linked file.

[Assignment](../sources/das/prompt.md) ·
[Selection](../sources/das/purpose-selection.json) ·
[Reconciliation](../sources/das/candidates/purpose/README.md) ·
[Session](../data/agent-sessions/das/purpose/1.json) ·
[Import](../sources/das/candidates/purpose/1/accepted.json) ·
[IDs and verification](../sources/das/candidates/purpose/verification.json)

## API usage

All runs used `gpt-6.2-sol`, Standard service, medium reasoning and a
30-minute cache, with up to two extractors or interpreters at a time.
[Rates](https://developers.openai.com/api/docs/models/gpt-6.2-sol) checked
3 December 2026 for Hakluyt XI, 11 December for the first three DAS runs
and 14 December for all later runs were $2 per million ordinary
input tokens, $0.10 for cached reads, $2.50 for writes and $10 for output.

| Run | Sessions | Completed calls | Input | Cached reads | Writes | Ordinary | Output | Reasoning |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hakluyt XI | 62 | 126 | 1,743,669 | 944,876 | 798,415 | 378 | 203,614 | 36,614 |
| DAS outward | 46 | 48 | 558,273 | 115,629 | 442,500 | 144 | 117,974 | 21,538 |
| DAS homeward | 18 | 19 | 249,989 | 47,080 | 202,852 | 57 | 34,708 | 7,100 |
| DAS remainder | 1,184 | 1,480 | 21,673,987 | 7,477,892 | 14,191,655 | 4,440 | 1,866,233 | 274,781 |
| Hakluyt XII | 19 | 19 | 271,206 | 0 | 271,149 | 57 | 70,452 | 17,498 |
| Hakluyt XIII | 23 | 25 | 476,702 | 66,386 | 410,241 | 75 | 76,354 | 22,438 |
| Hakluyt XIV | 18 | 20 | 378,456 | 34,415 | 343,981 | 60 | 83,142 | 27,343 |
| Hakluyt XV | 19 | 22 | 434,431 | 81,107 | 353,258 | 66 | 106,409 | 22,804 |
| Hakluyt XVI | 19 | 19 | 299,131 | 24,240 | 274,834 | 57 | 123,201 | 23,379 |
| Hakluyt I | 9 | 9 | 241,340 | 11,864 | 229,449 | 27 | 11,366 | 3,429 |
| Hakluyt II | 7 | 7 | 164,226 | 8,934 | 155,271 | 21 | 1,365 | 115 |
| Hakluyt III | 10 | 12 | 290,017 | 55,650 | 234,331 | 36 | 46,678 | 7,967 |
| Hakluyt IV | 11 | 11 | 220,672 | 12,874 | 207,765 | 33 | 36,127 | 8,040 |
| Hakluyt V | 11 | 11 | 233,599 | 12,232 | 221,334 | 33 | 15,709 | 3,177 |
| Hakluyt VI | 7 | 8 | 194,701 | 27,945 | 166,732 | 24 | 17,083 | 3,209 |
| Hakluyt VII | 11 | 14 | 206,735 | 24,571 | 182,122 | 42 | 55,041 | 12,831 |
| Hakluyt VIII | 7 | 7 | 208,452 | 9,090 | 199,341 | 21 | 1,956 | 0 |
| Hakluyt IX | 12 | 15 | 356,282 | 91,500 | 264,737 | 45 | 38,276 | 7,573 |
| Hakluyt X | 9 | 11 | 277,713 | 65,923 | 211,757 | 33 | 35,181 | 6,075 |
| Hakluyt water voyages | 213 | 230 | 4,609,244 | 434,221 | 4,174,333 | 690 | 1,130,257 | 317,786 |
| DAS purpose review | 1 | 2 | 29,211 | 10,613 | 18,592 | 6 | 14,207 | 800 |

Input includes cache reads and writes. Output includes reasoning. The breakdown
below includes follow-ups. For the first nine runs, aggregate request times
were 57.2, 23.0, 6.7, 365.7, 20.4, 20.6, 23.0, 28.9 and 33.7 minutes
respectively. See [I–X](#hakluyt-volumes-ix) for later runs. Concurrent
calls count separately.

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
| Hakluyt XV extraction | 19 | 22 | 434,431 | 81,107 | 353,258 | 106,409 | $1.96 |
| Hakluyt XVI extraction | 19 | 19 | 299,131 | 24,240 | 274,834 | 123,201 | $1.92 |
| Hakluyt I extraction | 9 | 9 | 241,340 | 11,864 | 229,449 | 11,366 | $0.69 |
| Hakluyt II extraction | 7 | 7 | 164,226 | 8,934 | 155,271 | 1,365 | $0.40 |
| Hakluyt III extraction | 10 | 12 | 290,017 | 55,650 | 234,331 | 46,678 | $1.06 |
| Hakluyt IV extraction | 11 | 11 | 220,672 | 12,874 | 207,765 | 36,127 | $0.88 |
| Hakluyt V extraction | 11 | 11 | 233,599 | 12,232 | 221,334 | 15,709 | $0.71 |
| Hakluyt VI extraction | 7 | 8 | 194,701 | 27,945 | 166,732 | 17,083 | $0.59 |
| Hakluyt VII extraction | 11 | 14 | 206,735 | 24,571 | 182,122 | 55,041 | $1.01 |
| Hakluyt VIII extraction | 7 | 7 | 208,452 | 9,090 | 199,341 | 1,956 | $0.52 |
| Hakluyt IX extraction | 12 | 15 | 356,282 | 91,500 | 264,737 | 38,276 | $1.05 |
| Hakluyt X extraction | 9 | 11 | 277,713 | 65,923 | 211,757 | 35,181 | $0.89 |
| Hakluyt water voyages extraction | 213 | 230 | 4,609,244 | 434,221 | 4,174,333 | 1,130,257 | $21.78 |
| DAS purpose interpretation | 1 | 2 | 29,211 | 10,613 | 18,592 | 14,207 | $0.19 |

The total rounds after summing unrounded costs. It excludes coordinator chat,
retrieval and any charges for [DAS B030-G13](../sources/das/candidates/remaining/transport-events.json),
[XIII batches 20 and 21](../sources/hakluyt_vol13/candidates/america/transport-events.json)
and [III water batches 5 and 7](../sources/hakluyt_vol3/candidates/water/transport-events.json)
whose initial requests were interrupted. Their usage is unknown. Each
retry succeeded after checks confirmed no saved turns or imports. XIII
includes two follow-ups for Roberval’s continuation and Drake’s interview
evidence.
