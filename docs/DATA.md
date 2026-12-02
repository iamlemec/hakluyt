# Age of Sail voyage data: research and plan

Research date: **2 December 2026**. The basic SQLite catalogue and CLI are implemented; the acquisition plan below remains proposed. Links below point primarily to collection custodians, project documentation, and scholarly projects. Access descriptions distinguish documented downloads from material that still needs acquisition work; bulk downloads and importers have not been tested.

**Recommendation:** build a compact catalogue of voyages beginning in **1450–1850**, covering significant exploration/trading expeditions and systematic collections of commercial voyages. Start with **one SQLite table, mostly free-text fields**. Store the route as a list of known ports of call, voyage start/end dates as separate text strings, and provenance through ordinary bibliographic citations, archival references, and dataset record links. Reuse existing datasets and fill gaps from narratives and archives. **Purely military voyages and patrols are excluded for now; there is no minimum vessel size.** Compact, readable records take priority over elaborate search and normalization; auxiliary indices can come later.

**Initial acquisition priority:** early long-distance, destination-based voyages between continents. Start with a bounded selection of Netherlands–Asia sailings from **1595–1620** in Dutch-Asiatic Shipping and early English East India accounts for narrative extraction. Portuguese and Spanish voyages provide the next route into the earlier period. Defer whaling: its convenient downloads do not make it the right first collection for this project. This changes acquisition order, not the overall date window.

## Does this already exist?

Substantial parts do. This survey did **not identify a single comprehensive, global database of major exploration and trading voyages across the whole period**. That is a research finding, not proof that no other relevant project exists. The strongest resources specialize by company, region, trade, or type of record. A useful contribution here would be connecting those resources with a carefully curated exploration catalogue, consistent identities, and explicit provenance.

“All major voyages” needs an editorial definition. “All trading voyages” is a much larger undertaking: the Sound Toll collection alone documents roughly 1.8 million passages. A passage is not necessarily a complete voyage, and surviving records are not a census of everything that sailed. [University of Groningen: Sound Toll Registers](https://www.rug.nl/news/2017/05/sound-toll-registers-online-needs-volunteers?lang=en)

### Existing datasets worth starting with

The quantities below describe the providers' collections, before our date/scope filters and deduplication; they must not be added together as a voyage total.

| Resource | Coverage and useful information | Acquisition and cautions |
| --- | --- | --- |
| **[Dutch-Asiatic Shipping (DAS), Huygens Institute](https://www.huygens.knaw.nl/en/resources/dutch-asiatic-shipping-in-the-17th-and-18th-centuries-2/)** | Netherlands–Asia, 1595–1795; over 4,700 outward and 3,400 homeward sailings. Ship, captain, capacity, construction, VOC chamber, dates, Cape stopovers, crew, return cargo value, incidents. | Excellent first commercial collection. Searchable scholarly database; establish a supported export and dataset reuse terms before bulk ingestion. These are sailings, not 8,100 distinct hulls. It does not provide all intra-Asian shipping. |
| **[Boekhouder-Generaal Batavia (BGB)](https://bgb.huygens.knaw.nl/?page_id=40)** | VOC cargo records within 1700–1801, covering 55 accounting years; over 18,000 database “voyages” and about 250,000 product references. Particularly valuable for intra-Asian commerce, quantities, currencies, and links to DAS. | Documentation describes Excel export, limited to 65,536 result rows. Coverage is discontinuous. One cargo list may represent multiple ships, and multiple cargo lists may represent one journey. Use these to compile voyage and cargo descriptions; do not turn every cargo list into a voyage row. |
| **[SlaveVoyages](https://www.slavevoyages.org/)** | Transatlantic and intra-American forced transportation. The documented 2019 transatlantic release has 36,108 voyages and 274 variables: routes, ships, owners, captains, people embarked/disembarked, and outcomes. | [Downloads and codebooks](https://legacy.slavevoyages.org/voyage/downloads) document SPSS releases. Select and pin a specific release; current interfaces and archived exports can differ. Preserve recorded versus imputed values and distinguish individual voyage records from aggregate estimates. Verify redistribution terms. |
| **[Whaling History downloads](https://whalinghistory.org/participate/download/)** | Several national whaling collections. [American offshore voyages](https://research.mysticseaport.org/databases/whaling-voyages/intro/) extend from the 1700s into the 1920s; useful vessel, master, voyage, and catch information. | Deferred while we focus on earlier destination-based voyages. Downloadable packages include field descriptions and citation information. American Offshore Whaling Voyages is explicitly CC BY 4.0; its download page lists a June 2026 update. Filter by our departure dates. Some other collections require contacting their authors. |
| **[Sound Toll Registers Online](https://www.soundtoll.nl/)** | Baltic gateway passages, 1497–1857: dates, masters, origins/destinations, commodities and duties, subject to period-specific coverage. | The current site requires JavaScript. [STRO 2.0 documentation](https://github.com/dhofu/stro20) provides a reproducible restructuring and links to [deposited data](https://doi.org/10.6084/m9.figshare.27176202). It uses a specified legacy snapshot, not necessarily the latest corrections. Check deposit terms and version; retain passage IDs and do not infer ship nationality from a master's domicile. |
| **[Navigocorpus](https://navigocorpus.huma-num.fr/) / PORTIC** | Shipping evidence organized around dated places and actions. Navigocorpus reports 255,095 points on 1 January 2026; the PORTIC subset concerns eighteenth-century French ports. | Online guest queries; the [PORTIC repository](https://gitlab.huma-num.fr/portic/navigocorpus) identifies CSV/XLSX files and PostgreSQL import tooling. Inspect the actual snapshot, dictionary, and data license before import. PORTIC overlaps Navigocorpus: these are not independent populations. Its dated points would need summarizing into our voyage rows and route lists. |
| **[CLIWOC, PANGAEA release 2.1](https://doi.pangaea.de/10.1594/PANGAEA.611088)** | Logbook observations, nominally 1750–1854; over 280,000 daily weather observations from British, Dutch, French, and Spanish sources, with voyage/position information. | Downloadable tab-delimited archives; CC BY 3.0. Good for enriching tracks, not establishing an exhaustive voyage list. Filter actual dates: repository metadata includes observations beyond the nominal end year. Weather-observation rows and dataset counts are not voyage counts. |

**First acquisition order:** an early DAS selection for structured company voyages, alongside early English East India narratives to develop source extraction. Expand into earlier Portuguese and Spanish intercontinental voyages. SlaveVoyages and BGB remain useful later collections; whaling is deferred. Treat Sound Toll and Navigocorpus as later regional collections requiring more interpretation. Daily tracks from CLIWOC are optional later enrichment; the initial route field only needs known ports of call.

### Narratives and archives needed to fill the gaps

| Source family | What to use it for; practical starting point |
| --- | --- |
| **Hakluyt and edited voyage narratives** | Start the exploration catalogue with a bounded selection from *The Principal Navigations*. The [Penn library index](https://onlinebooks.library.upenn.edu/webbin/metabook?id=hakluyt) connects a 16-volume nineteenth-century edition to scans and Gutenberg transcriptions. The [Hakluyt Society](https://www.hakluyt.com/) publishes scholarly editions of primary travel records, including material far beyond Hakluyt himself. Record the edition, translator/editor, volume, and page; a reprint is not a new voyage or independent witness. Extend the bibliography to Purchas, Ramusio, and voyage-specific critical editions rather than treating one anthology as comprehensive. |
| **English/British East India Company** | The British Library's [IOR/L/MAR/B catalogue](https://searcharchives.bl.uk/catalog/036-001104527) describes official journals/logs. [Qatar Digital Library's finding aid](https://qdl.qa/en/finding-aid-iorlmar-marine-department-records-1600-c-1879) explains the A/B/C series, links digitized examples, and cites Farrington's *Catalogue of East India Company Ships' Journals and Logs, 1600–1834*. QDL is a geographically selected digitized subset, not the entire EIC archive. Use catalogue entries to locate records, then journals for voyage facts. |
| **Portuguese and Spanish voyages** | NOVA's [Carreira da Índia captain lists](https://eve.fcsh.unl.pt/index.php/pt/listagens/carreira-da-india-capitaes-e-capitaes-mores) offer early Portuguese candidates, not a complete ship/route database. For Spanish Atlantic trade, use [PARES ship-register descriptions](https://pares.cultura.gob.es/ParesBusquedas20/catalogo/description/105958/imprimir) and the [New Spain Fleets project](https://wp.lancs.ac.uk/newspainfleets/?page_id=643&lang=en), which identifies registers, passenger licenses, and Mexican return-voyage records. Its corpus page describes work in progress, not a verified downloadable voyage table. Manila–Acapulco needs its own bibliography and extraction project; no complete reusable dataset was verified here. |
| **French company voyages** | [Mémoire des hommes: ship outfittings](https://www.memoiredeshommes.defense.gouv.fr/territoires-expeditions/activites-commerciales/compagnies-des-indes/armements-des-navires) and [crew/passenger collections](https://www.memoiredeshommes.defense.gouv.fr/actualites-culturelles-2/actualites-archivees/actualites-archivees-2018/compagnie-des-indes--de-nouvelles-donnees-en-ligne) provide another company-focused route into the evidence. The latter describes long-distance crew rolls from Lorient/Port-Louis, 1719–1790. Verify current retrieval/export facilities; “armement” here concerns equipping a voyage, not simply its guns. |
| **Commercial movements, ownership, and losses** | [TNA port books, 1565–1799](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/merchant-trade-records-port-books-1565-1799/) record ships, masters, merchants, goods and duties, with substantial gaps. [TNA's merchant-ship guide](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/registration-merchant-ships/) points to Lloyd's Register from 1764 and Lloyd's List from 1734. Use registers for vessel attributes and shipping reports for movements/incidents; an annual register entry is not evidence that a particular voyage occurred. |
| **Captured merchant ships** | [The Prize Papers](https://www.nationalarchives.gov.uk/professional-guidance-and-services/our-research-and-academic-collaboration/our-research-projects/collections-and-archives-research/the-prize-papers/) digitization project covers High Court of Admiralty material, 1652–1815. The [Dutch subset](https://prizepapers.huygens.knaw.nl/about) includes journals, cargo lists, accounts and interrogations. Rich evidence for commerce, capture, and ownership, but selected by wartime seizure; portal coverage is not equivalent to the entire archive. |
| **Asian networks and non-European operators** | ANRI's [published Batavia Daily Journals](https://sejarah-nusantara.anri.go.id/daily_journals_volumes/) and [marginalia](https://sejarah-nusantara.anri.go.id/marginalia/) provide searchable entry points into regional movements. They retain a colonial administrative perspective; ANRI explicitly notes incomplete registration of private merchant traffic in its [ship index](https://sejarah-nusantara.anri.go.id/marginalia_ships/?first_letter=T). Okinawa's [Rekidai Hōan introduction](https://www.pref.okinawa.jp/bunkakoryu/bunkageijutsu/1009556/1009653/1009658/1009665.html) identifies Ryukyuan diplomatic/trading documents as a complementary source family. These require language expertise and document-level extraction, not just European ship-name searches. |

The largest remaining research gaps are **1450–1595**, non-European commercial operators, and independent regional trade. Indian Ocean, Chinese/Japanese, Ottoman/Mediterranean, African, and Indigenous American/Pacific sources deserve explicit acquisition tracks. Scandinavian companies and Russian exploration also need dedicated surveys. This initial source list is strongest for European-administered records; a global remit should not be mistaken for global coverage.

## Proposed scope and counting rules

**Dates.** Use departures from 1450 through 1850 inclusive as the initial core. Retain the full journey when it ends after 1850. Keep out-of-window records from an imported collection available as an extension, and label uncertain departures that only possibly overlap the window. This is a practical project boundary, not a claim that sail ended in 1850. Record propulsion at the time of the voyage: sail, sail/oar, auxiliary steam, steam, or unknown. Keep mixed-propulsion voyages distinguishable.

**“Major.”** Maintain two memberships, which can overlap:

- **Curated significant voyages:** documented exploration, surveying, scientific, diplomatic, or commercial expeditions whose significance is supported by a scholarly source. Record an inclusion reason and citation: route development, sustained trade connections, geographic investigation, or a consequential encounter. Failed and interrupted attempts qualify. Avoid a significance score that merely rewards fame, European nationality, or surviving paperwork.
- **Systematic trade collections:** all qualifying records in a declared company, route, port series, or source/time slice. Routine trading voyages belong here even when individually unremarkable. State the selection rule and source coverage so users can perform comparisons without relying on our editorial choices.

**Boat size.** Do not impose a tonnage or length floor. Include an independently undertaken seagoing or substantial regional voyage if it meets the collection rule. Small craft and unknown-size vessels remain eligible. Describe boats launched from a parent vessel in the voyage's notes unless they undertake a separately documented expedition. Initially defer routine harbor work, ferries, and purely inland transport; describe necessary river segments of included voyages. Offshore whaling/sealing fits commercial scope; ordinary local fishing can wait.

A “100-ton minimum” would discard poorly measured vessels and require comparisons between unlike measures. Store original capacity/tonnage units and measurement systems; expose optional size filters only where values are meaningfully comparable. Do not infer tonnage solely from a label such as caravel, junk, or sloop.

**Military expeditions.** Exclude purely military expeditions and patrols for now, including battle cruises, blockades, and purely military troop transport. Include naval-sponsored exploration/survey voyages and commercial expeditions with military activity; describe their mixed purposes and relevant incidents in text. Privateering/raiding needs an explicit inclusion reason and does not automatically qualify as trade.

**What counts as one row?** Normally, one vessel's voyage: a documented undertaking from departure to return, arrival elsewhere, loss, abandonment, or another stated endpoint. Store an expedition name in text when several ships share an undertaking. Their individual voyages can have separate rows without a separate expedition table. Follow a source's outward/homeward divisions when useful, explaining the relationship in notes.

If an account only describes a fleet collectively, retain one row marked `record_scope = fleet`, with the known ships listed in text. Do not invent individual ship histories. If that row is later replaced by individual vessel voyages, avoid retaining it as an additional counted voyage. The scope label makes this limited exception visible without introducing a hierarchy.

Port calls, cargo entries, incidents, and subsidiary boat journeys belong within the row's fields. Several sources describing the same voyage should enrich one row. A standalone toll passage is not automatically enough to reconstruct an entire voyage.

## A single voyage table

Use one table, `voyages`, with a stable `id` and mostly `TEXT` columns. The following is a starting field list to refine while entering examples. Names, people, places, cargo, and sources can repeat across rows. That duplication is an acceptable cost of keeping each record readable on its own.

| Field(s) | Contents |
| --- | --- |
| `id`, `title` | Stable row identifier and a short readable voyage label. |
| `record_scope`, `expedition` | Usually `vessel`; `fleet` for a collective account. Expedition name or wider undertaking, if applicable. |
| `ship_name` | Name during the voyage, with aliases or renamings where useful; a list for a fleet account. |
| `ship_type`, `rig`, `propulsion` | Descriptions as documented. Preserve unfamiliar original terms and qualify uncertain identifications. |
| `size`, `ship_details` | Tonnage/capacity/dimensions with original units; build date/place, material, or other useful identifying details. These can be short prose descriptions. |
| `flag`, `home_port` | Reported flag/allegiance and home or registry port, with qualifications where necessary. Avoid inferring these from the captain's origin. |
| `owner`, `operator`, `sponsor` | Names of owners, charterers/operators, companies, or sponsoring authorities as applicable. Explain shared ownership or changes in text. |
| `captain`, `master`, `other_people` | Captain and sailing master separately when the source distinguishes them; pilots, expedition commanders, supercargoes, and other relevant people. Describe changes during the voyage in the same field. |
| `start_date`, `end_date` | Separate text strings for the beginning and end of the voyage, at the precision the evidence supports. |
| `route` | A list of known ports of call in travel order where known, stored in one text field. |
| `purpose`, `collection`, `inclusion_note` | Exploration/trade/survey/etc.; the source collection or editorial grouping; a short reason for inclusion when needed. Multiple purposes or collections can be listed in text. |
| `cargo` | Goods, quantities, units, values/currencies, and loading/unloading details where available. Summarize rather than create an inventory of linked commodity records. |
| `people_aboard` | Crew, passengers, enslaved people, and other groups or individuals; counts and significant changes where documented. Record people here rather than as cargo. |
| `outcome`, `ship_fate` | Result of this voyage and, if known, the vessel's eventual fate. Distinguish capture, wreck, disappearance, return, and diversion in prose. |
| `notes` | Incidents, uncertainties, disputed facts, route qualifications, and other details that do not fit neatly elsewhere. |
| `references` | Conventional citations and links, including the page/folio or dataset record ID, with enough context to identify which facts each reference supports. |

Most fields are optional. A usable row needs an ID, an identifiable voyage description, and a reference, with whatever dates, places, and vessel information the evidence provides. Missing captain, size, cargo, or exact dates should not prevent entry.

### Dates and routes

Date strings should preserve precision without requiring separate bounds, precision codes, or calendar tables. Prefer the following readable forms when they fit; allow ordinary text for more difficult cases. These are illustrative formats, not historical claims.

| Evidence available | Example value for either date field |
| --- | --- |
| Exact date | `1610-05-12` |
| Month only | `1610-05` |
| Year only | `1610` |
| Approximate year or season | `c. 1610` or `spring 1610` |
| Bounded uncertainty | `between 1610 and 1612` or `before 1610-05` |
| Disputed date | `1610 or 1611 (sources disagree)` |
| Unknown | Leave blank / SQL `NULL`. |

Add calendar or year-start qualifications in the string or notes when needed; do not silently turn a year-only date into January 1. The start and end fields describe the whole voyage. A document's publication date, accounting year, or date of duty payment is not necessarily a voyage date. Automatic sorting and date-range queries are deliberately deferred.

For `route`, use one port per line within the cell. Preserve repeat visits and distinguish historical names with a familiar modern name in parentheses when helpful. Dates for individual calls are optional notes, not required subrecords. If order is uncertain or an intermediate call is only reported tentatively, say so in notes. Keep intended-but-unvisited destinations in the purpose or notes rather than presenting them as actual calls. No coordinates, legs, tracks, or separate port table are required for the initial catalogue.

### Provenance through references

Use ordinary reference channels: author/title/edition/volume/page for books, repository/shelfmark/folio for manuscripts, and dataset name/release/record ID or a stable record URL for databases. A row can have numbered references, with matching markers in fields or notes when different facts come from different sources. For example, a note can say `Captain and dates: [1]; cargo: [2], pp. 41–43`. If one source supports the entire row, say that once in `references`.

This should let a reader locate the evidence for a particular fact without maintaining source, assertion, evidence-link, or resolution tables. For a disagreement, cite both accounts and explain it briefly in the relevant field or notes. Keep original units and unfamiliar terms where they matter; qualify estimates and imported imputations in text. Blank means unknown; zero should mean an evidenced zero. Two retellings of the same original account do not constitute independent corroboration.

## How to extract and reconcile the evidence

The local source CLI and a practical workflow are documented in [SOURCES.md](/home/doug/mlai/hackluyt/docs/SOURCES.md). Extract or OCR once, search the resulting text, and give each agent a bounded account with its citation. Agents return candidate records for review; the existing database CLI handles accepted entries.

1. **Choose a bounded source collection.** Record its citation, coverage, access/reuse conditions, and the edition or dataset release being used. A short bibliography or research note is sufficient. Prefer existing downloads and transcriptions; retain useful copies as working material where permitted.
2. **Map structured data into the voyage fields.** Use a small source-specific importer when worthwhile. Keep the provider's record ID/link in `references`, explain meaningful transformations, and carry estimates or ambiguous values into text with appropriate qualifications. Rerunning an import should update or skip an existing voyage rather than duplicate it.
3. **Work through narratives systematically.** Use contents, indexes, chronological lists, and bibliographies to identify accounts. Keep a simple progress list of what has been read and what remains. Distinguish actual voyages from plans, instructions, geography, and retellings. Use OCR or handwriting recognition when needed, keeping page/folio references so the original can be checked.
4. **Use language models to draft rows.** Supply the source text and the field list; ask for a compact description with references and explicit uncertainty. Leave unsupported fields blank. Check names, dates, and whether the voyage actually took place against the cited account before accepting the row. Model memory is not a reference.
5. **Combine duplicate accounts carefully.** Compare ship names, dates, captains, owners, and route. Same name alone is insufficient. Add information and citations to the existing row when accounts describe the same voyage; explain uncertain matches in notes instead of forcing them. Repeated vessel names across different voyages are expected and do not require a separate identity registry.
6. **Review for useful accuracy.** Check citations, duplicate voyages, obvious date contradictions, route order, and whether imported quantities or missing values have been misread. Review a sample of each bulk import and investigate anomalies. Use the pilot to estimate the work per voyage and identify where extraction misses or invents information.

Two source-specific traps show why adapters matter. BGB sometimes represents a journey with several cargo-list “voyages,” supplies only one arrival-or-departure date, and uses zero for absent product values; importing its labels literally would create false journeys and prices. [BGB methodology](https://bgb.huygens.knaw.nl/?page_id=40) English port-book dates can be dates of duty payment, and declared destinations can be misleading; neither should automatically become an observed arrival or completed route. [TNA port-book guide](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/merchant-trade-records-port-books-1565-1799/)

## Storage

**Start with a SQLite file containing the single `voyages` table.** It suits local research and is easy to distribute as a single file. [SQLite: appropriate uses](https://www.sqlite.org/whentouse.html) Use an integer primary key and text fields, including multiline text for route lists and references. Keep corrections in this table, back it up normally, and export CSV for inspection or sharing. There is no need for a parallel curation database or a mandatory reconstruction pipeline.

The tradeoff is intentional: text search is easy, while questions about date intervals, port aliases, shared owners, or quantities may require reading records or a small analysis script. We accept repeated names and descriptive values to keep the catalogue compact. Do not build separate tables for ships, people, ports, events, cargo, citations, or individual facts at this stage.

If a useful query becomes cumbersome, add a derived index of ports of call, years, names, or other terms later. Those indices should be rebuildable aids to searching the voyage rows, without requiring every entry to be broken into a hierarchy of linked records. More elaborate geographic storage or server infrastructure can wait for a demonstrated need.

## First milestone

Build a small end-to-end catalogue before attempting exhaustive acquisition:

1. **Try the field list on real examples.** Use the 1450–1850 window, no size floor, and exclusion of purely military voyages and patrols. Enter a few rows before settling column names or adding any infrastructure.
2. **Build toward about 50 sample records.** Mix narrative voyages (beginning with Hakluyt), structured commercial records, and difficult cases: partial dates, unknown-size ships, changing captains, conflicting accounts, and fleets that separate. Include several periods and languages and non-European operators. Adjust the free-text fields where examples show a need.
3. **Try both acquisition paths.** Import a bounded trade collection and work through a bounded narrative collection. Check that citations locate the evidence for dates, route, cargo, and other facts, and that combining sources enriches rather than duplicates rows.
4. **Read and search the result.** Check whether a row tells a useful voyage story on its own. Try finding voyages by ship, captain, port, and approximate period. Accept manual reading for harder questions and record which auxiliary indices would actually help.
5. **Expand one collection at a time.** Keep brief coverage notes describing what has been processed and what remains. Claims of completeness should refer to a named collection or bibliography, never to every voyage that actually happened.

The next design choices are which columns prove useful, how consistently to write dates and names, and how far to extend regional trade and the date window. The initial task is to collect readable, well-referenced voyage records in one table.
