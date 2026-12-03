# Source extraction logs

| Source | Completed | Records added | Input tokens | Cached input | Output tokens | Total tokens | Est. API cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hakluyt, Volume XI: Africa](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1,743,669 | 944,876 | 203,614 | 1,947,283 | $4.13 |

Usage and cost cover extraction and review API workers. Cached input is a subset of input, and reasoning tokens are included in output. Estimates exclude the earlier pilot and coordinating chat; each source section records its scope and pricing basis.

## Hakluyt Volume XI: Africa

Completed **3 December 2026**. The existing catalogue received **133 accepted voyage/passage records, IDs 1–133**: 122 vessel-scope and 11 collective fleet-scope records. It was empty at the start. These are catalogue record units, not a count of unique hulls or reconstructed round voyages: some evidence covers only an outward, return or rescue passage, and several undertakings have unknown vessel counts.

### Collection coverage

All **76 contents entries and two additional body documents** have a completed disposition in [accounts.json](/home/doug/mlai/hackluyt/sources/hakluyt/accounts.json): **33 include, 25 support, 15 exclude, 5 uncertain**. “Done” means the document has been reviewed and its disposition recorded; it does not mean every uncertainty is resolved. Supporting documents link accepted IDs or explain why no voyage-specific link is justified.

Verified account bounds cover every substantive body line **59–14042** of the local working text, with no uncovered prose between accounts. The extra documents are Guinea commodity advice (6270–6316) and Mully Hamet’s protection edict (11466–11529). Nested letters, translations, directions and confessions remain with their parent accounts. Front matter, indices and contents are not additional voyage evidence; the indices and contents for volumes VIII–X do not make those earlier volumes part of this collection.

The run used the original local transcription of Richard Hakluyt, *The Principal Navigations*, ed. Edmund Goldsmid, vol. XI: Africa (Edinburgh, 1889), [Project Gutenberg 12693](https://www.gutenberg.org/ebooks/12693). Citations identify sections and **working-text lines**, not printed pages. No scan comparison or external historical correction was performed. The source and prior pilot files were left intact. Pilot records and conversation history were not extraction inputs or completed-ingestion credit.

### Accepted batches

All **31 source groups**, including empty or deferred groups, received independent API evidence review. Long accounts were split into bounded overlapping parts and reconciled in persistent conversations. The initial historical calibration covered XXVIII–XXX and related support before collection-wide extraction. The coordinator adjudicated review findings, checked corrections against the source, reconciled cross-group matches and alone wrote SQLite. Fresh evidence packets, draft revisions, review objects, coordinator decisions and import IDs remain in [candidates/full-run/](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/); fresh conversations remain in [data/agent-sessions/full-run/](/home/doug/mlai/hackluyt/data/agent-sessions/full-run/).

The table counts **new rows only**. Related-document enrichments retain the same stable IDs and are linked in the inventory.

| Reviewed group | Source sections | New record IDs | Count |
| --- | --- | --- | ---: |
| [calibration-barbary](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/calibration-barbary-coordinator-review.md) | XXVIII, XXIX | 1–4 | 4 |
| [calibration-guinea](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/calibration-guinea-coordinator-review.md) | XXX, XXXI, XXXII, XXXIII | 5 | 1 |
| [early-military](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/early-military-coordinator-review.md) | I, II, III, IV, V, XLV | 9 | 1 |
| [fox](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/fox-coordinator-review.md) | VI, VII, VIII, IX | 6–7 | 2 |
| [jesus](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/jesus-coordinator-review.md) | X, XI, XII, XIII | 20–28 | 9 |
| [egypt](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/egypt-coordinator-review.md) | XIV, XV, XVI | 10–15 | 6 |
| [alger-letters](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/alger-letters-coordinator-review.md) | XVII, XVIII, XIX, XX, XXI, XXII | — | 0 |
| [alger-captures](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/alger-captures-coordinator-review.md) | XXIII, XXIV, XXV, XXVI, XXVII | 29–39 | 11 |
| [lok1554](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/lok1554-coordinator-review.md) | XXXIV | 16 | 1 |
| [towrson1555](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/towrson1555-coordinator-review.md) | XXXV | 18–19 | 2 |
| [towrson1556](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/towrson1556-coordinator-review.md) | XXXVI | 40–47 | 8 |
| [towrson-third](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/towrson-third-coordinator-review.md) | XXXVII, EXTRA-TRADE | 48–58 | 11 |
| [lok-plans](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/lok-plans-coordinator-review.md) | XXXVIII, XXXIX | 8 | 1 |
| [guinea1562-64](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/guinea1562-64-coordinator-review.md) | XL, XLI, XLII | 59–66 | 8 |
| [fenner](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/fenner-coordinator-review.md) | XLIII | 67–71 | 5 |
| [hogan](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/hogan-coordinator-review.md) | XLIV | 72 | 1 |
| [china-perera](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/china-perera-coordinator-review.md) | XLVI | — | 0 |
| [japan](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/japan-coordinator-review.md) | XLVII | — | 0 |
| [china-dialogue](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/china-dialogue-coordinator-review.md) | XLVIII | 17 | 1 |
| [stevens-pegu](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/stevens-pegu-coordinator-review.md) | XLIX, L | 73–74 | 2 |
| [lancaster](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/lancaster-coordinator-review.md) | LI | 75–95 | 21 |
| [edward-cotton](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/edward-cotton-coordinator-review.md) | LII | 96 | 1 |
| [roberts](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/roberts-coordinator-review.md) | LIII, LIV, EXTRA-ROBERTS, LV, LVI | 97–100 | 4 |
| [benin1588](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/benin1588-coordinator-review.md) | LVIII, LIX | 101–102 | 2 |
| [benin1590](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/benin1590-coordinator-review.md) | LX | 103–107 | 5 |
| [africa-reports](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/africa-reports-coordinator-review.md) | LXI, LXII, LXIII, LXIV | 108 | 1 |
| [rainolds](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/rainolds-coordinator-review.md) | LVII, LXV | 109–113 | 5 |
| [inland-patent](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/inland-patent-coordinator-review.md) | LXVI, LXVII, LXVIII | — | 0 |
| [captures1592](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/captures1592-coordinator-review.md) | LXIX, LXX | 114–124 | 11 |
| [downton-tobie](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/downton-tobie-coordinator-review.md) | LXXI, LXXII | 125–133 | 9 |
| [aldersery-cales](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/aldersery-cales-coordinator-review.md) | LXXIII, LXXIV | — | 0 |

### Reconciliation and scope decisions

- Jesus/Iesus under Dier in the narrative and captive register is one record, **20**; conflicting crew and restitution counts retain their source attributions. Primerose retrospective notices enrich fleet **5**; Trinitie notices enrich fleet **16**. Neither creates an overlapping vessel row.
- The two 1588 Benin accounts and the later retrospective notice enrich **101–102**, separately from the 1590 expedition **103–104**. Madre de Dios outward and homeward evidence is combined in **120**. Prior wrecks in the Cinque Llagas narrative are reconciled in **127–128**. Collective records exclude vessels already represented separately, notably Stevens’s own ship **73** versus its four companions **74**.
- Repeated names—including Lion/Lyon, Hart, Tiger/Tyger, Minion, Richard and Vnicorne—were compared by dates, people, itinerary and citations, not merged on spelling alone. **28** (Assension/George Bonauenture homeward) and **97** (Ascension outward) may share a vessel and larger voyage; both records explicitly state that the connection is unproved. Their source-defined passages must not be summed as proven distinct round voyages.
- Military campaigns, patrols and raiding cruises without a separate supported inclusion reason are excluded. Captured merchant voyages can qualify independently. Cotton’s main mixed Brazil trade/sealing venture is deferred under the run’s sealing exclusion; its separate Portuguese caravel passage is **96**. Plans, patents alone, routine ferries, local fishing, inland transport and subsidiary boats do not become voyages. There is no tonnage floor.
- Routes contain documented calls with uncertainty explained; intended destinations and capture/wreck positions are not silently turned into calls. Calendar ambiguity, original units, conflicting testimony, enslavement, captivity, losses and survival are retained. Towrson’s third-voyage heading explicitly says **1577**; the record preserves that reading without an unverified correction.

### Unresolved evidence

Five whole-document dispositions remain uncertain, with the source review itself complete:

| Document and locator | Missing evidence or unresolved match |
| --- | --- |
| XX, 2045–2056, 2086–2100 | The unnamed Patras merchant ship sunk by July 1584 may overlap Maria Martin, **32**. Identity is not proved. No extra row was entered, and its cargo, sinking and casualties were not assigned to Maria Martin. |
| XLVI, 8466–8490 | Camarian merchants’ fleet arrival cannot be placed within 1450–1850. The twenty-year interval concerns later punishment. |
| XLVII, 8792–8803, 9169–9181, 9222–9227 | Froes and Almeida’s itinerary does not establish one independent vessel passage. The fuller Almeida account is referenced but absent. |
| L, 10378–10429 | Peter’s Pegu return lacks an attested sea leg/carrier. The advice caravel is military-supply context, not his established vessel. |
| LXVII, 12980–12986, 13015–13018 | Amity and Concord carried letters, but the passage purpose and itinerary are missing. Letter dates conflict; name alone does not match this Amity to **116**. |

Additional sparse mentions remain recorded in the relevant coordinator reviews and inventory notes rather than forced into rows: Cabot’s undated whirlwind anecdote (XXXIV, 3633–3638); Golden Noble’s associated bark and Aldersey’s unassigned return (XV, 1862–1877); Make-speede’s bare arrival (XLIV, 7338); Bristow/Greene Dragon arrivals (X); Fenner’s associated pinnace and London coppersmiths’ ship (XLIII); Cherubin at Ioala and an undated French bark (LXV, including 12829–12837); and Golden Dragon’s preceding West Indies passage and unidentified sails in LXX–LXXI. Each lacks voyage identity, independent passage context, date eligibility or a supported scope reason. These are bounded follow-up leads, not unreviewed source gaps.

### Actual API usage and cost

Configuration: **gpt-6.2-sol**, medium reasoning, 30-minute cache lifetime, standard runner limits; stable `hackluyt:extract:v1` and `hackluyt:review:v1` keys. At most two extractors and one reviewer ran concurrently, with no overlapping turns on one session.

| Work | Sessions | Completed calls | Input tokens | Cached input | Reported cache writes | Output tokens | Est. cost (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Extraction and correction | 31 | 77 | 1,049,204 | 629,023 | 419,950 | 154,069 | $2.65 |
| Independent review | 31 | 49 | 694,465 | 315,853 | 378,465 | 49,545 | $1.47 |
| **Total** | **62** | **126** | **1,743,669** | **944,876** | **798,415** | **203,614** | **$4.13** |

Returned usage totals **1,947,283 tokens**. Output includes **36,614 reasoning tokens**; these are not added again. Cached input was **54.2%** of input tokens. The useful calibration follow-ups reported 5,185/8,387 and 11,638/13,517 cached input tokens. These cache figures describe observed reuse; no separate cache-only probe was run.

The saved responses confirm GPT-6.2 Sol at Standard/default service for all 126 calls. All 798,415 cache-write tokens used the 30-minute lifetime; the remaining 378 input tokens were ordinary uncached input. Using the published rates of $2 ordinary input, $0.10 cached reads, $2.50 cache writes, and $10 output per million tokens gives **$4.1274211**, rounded to **$4.13**. The total is rounded after summing unrounded costs, so the rounded work subtotals differ by one cent. Rates checked 3 December 2026 against [OpenAI's model pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol). This estimate covers the saved worker calls, excluding the earlier live pilot and coordinating Codex chat; it is not an invoice.

Recorded request durations sum to **3,429.797 seconds** (about 57.2 minutes). This is aggregate request time, **not elapsed wall time**, because workers overlapped. All 126 saved responses completed; no API failure, incomplete output or API retry is recorded. One host-approval launch timed out before process creation and was retried with the host’s explicit allowance; it did not repeat an API request.

### Final checks

Each inserted or patched record was read back. The final focused check found all 133 IDs linked from the inventory, no included document without IDs, no missing required record fields, no unclosed document dispositions, and no uncovered substantive body lines. Every source group has an independent review and a coordinator decision. Cross-account duplicate decisions and unresolved identities are recorded above. No automated test suite or new validation framework was added or run. Existing implementation, unrelated work and catalogue identity conventions were preserved.
