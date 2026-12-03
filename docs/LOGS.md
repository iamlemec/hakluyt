# Source extraction logs

| Source | Completed | Records added | Input tokens | Cached input | Output tokens | Total tokens | Est. API cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hakluyt, Volume XI: Africa](#hakluyt-volume-xi-africa) | 2026-12-03 | 133 | 1,743,669 | 944,876 | 203,614 | 1,947,283 | $4.13 |

Usage and cost cover extraction and review API workers. Cached input is a subset of input, and reasoning tokens are included in output. Estimates exclude the earlier pilot and coordinating chat; each source section records its scope and pricing basis.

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

- [Account inventory](/home/doug/mlai/hackluyt/sources/hakluyt/accounts.json).
- [Packets, revisions, reviews, and import IDs](/home/doug/mlai/hackluyt/sources/hakluyt/candidates/full-run/).
- [API sessions and raw usage](/home/doug/mlai/hackluyt/data/agent-sessions/full-run/) (local, Git-ignored).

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
30-minute cache lifetime; keys `hackluyt:extract:v1` and `hackluyt:review:v1`.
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
