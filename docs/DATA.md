# Scope and source priorities

This catalogue covers exploration and trading voyages departing in **1450–1850**.
It combines curated significant expeditions with systematic collections defined
by company, route, port series, or source/date range. Completeness claims apply
to those selections, not to every voyage that sailed.

Record structure and conventions are in [SCHEMA.md](SCHEMA.md).
Use [ingest_unstructured.md](../prompts/ingest_unstructured.md) for narrative
sources or [ingest_structured.md](../prompts/ingest_structured.md) for structured
datasets to launch collection work;
[LOGS.md](LOGS.md) records completed coverage.

## Scope

- **Priority:** early intercontinental exploration and destination-based trade,
  especially the fifteenth through early seventeenth centuries. Failed, diverted,
  and lost attempts qualify; reaching the destination is not required.
- **Dates:** use departure years 1450–1850 inclusive, retaining the whole journey
  when it ends later. Qualify uncertain departures and label any out-of-window
  extension explicitly. Mixed sail/steam propulsion is recorded as documented.
- **Significance:** curated entries need a supported inclusion reason, such as
  route development, trade connections, surveying, science, or diplomacy.
  Systematic collections can include individually routine trading voyages.
- **Military activity:** exclude pure military expeditions, patrols, blockades,
  and troop transports. Naval-sponsored exploration and mixed commercial/military
  voyages can qualify. Privateering or raiding needs an explicit inclusion reason.
- **Vessel size:** no tonnage or length floor. Include independently documented
  voyages by small or unknown-size craft. Subsidiary boats normally belong in
  the parent voyage's notes unless they undertake a separate expedition.
- **Deferred:** whaling, sealing, local fishing, routine coastal/harbor traffic,
  ferries, and purely inland transport. Necessary river segments of an included
  seagoing voyage remain part of its account.

The data uses one SQLite table with mostly text fields. Repeated names and
qualified prose keep records readable; conventional citations support their
facts. Text search is available now. Add derived indices only when an actual
query needs them; detailed normalization and geographic tracking can wait.

## Acquisition order

Hakluyt Volume XI is complete under its recorded selection rules. The **entire
supplied Dutch-Asiatic Shipping export** has now been reviewed: 8,172 accepted
passages, 13 excluded voyage descriptions, four held for further evidence, and
five unused placeholders. The [completion log](LOGS.md#das-remaining-collection)
records the decisions and verified source backup. Next extend to other Hakluyt
volumes, early East India accounts, and Portuguese
and Spanish intercontinental sources. Expand one declared collection at a time,
retaining its selection rules and unresolved cases in the log.

The source survey below was made on **2 December 2026**. It found substantial
specialized collections, but no single comprehensive global voyage database for
this period. Coverage remains strongest for European-administered records.
Early voyages before 1595, non-European operators, and independent regional trade
need further acquisition, including Indian Ocean, East Asian, Ottoman, African,
and Indigenous American/Pacific sources.

## Structured collections

Access and licensing notes are research leads; exports and reuse terms should be
checked when acquiring each source. Provider counts, toll passages, cargo lists,
and weather observations cannot simply be added as distinct voyages.

| Collection | Coverage and value | Acquisition notes |
| --- | --- | --- |
| [Dutch-Asiatic Shipping (DAS)](https://www.huygens.knaw.nl/en/resources/dutch-asiatic-shipping-in-the-17th-and-18th-centuries-2/) | Netherlands–Asia, 1595–1795; ships, captains, capacity, VOC chambers, dates, Cape calls, crew, and outcomes. | Establish a supported export and reuse terms. Outward/homeward sailings are distinct source units; coverage does not include all intra-Asian shipping. |
| [Boekhouder-Generaal Batavia (BGB)](https://bgb.huygens.knaw.nl/?page_id=40) | VOC cargo records, discontinuously within 1700–1801; intra-Asian commerce, quantities, currencies, and DAS links. | Documentation describes Excel export. Cargo lists and journeys have a many-to-many relationship; a listed “voyage” may not be a new catalogue row. Some zero product values mean missing, and dates may describe only arrival or departure. |
| [SlaveVoyages](https://www.slavevoyages.org/) | Transatlantic and intra-American forced transportation: ships, routes, owners, captains, people transported, and outcomes. | [Downloads/codebooks](https://legacy.slavevoyages.org/voyage/downloads) describe archived SPSS releases. Identify the release and redistribution terms; distinguish recorded facts, imputations, and aggregate estimates. |
| [Sound Toll Registers Online](https://www.soundtoll.nl/) | Baltic gateway passages, 1497–1857: masters, origins/destinations, commodities, and duties. | [STRO 2.0](https://github.com/dhofu/stro20) links to a [deposited legacy snapshot](https://doi.org/10.6084/m9.figshare.27176202). Check version and terms, retain passage IDs, and avoid treating a master's domicile as ship nationality. |
| [Navigocorpus](https://navigocorpus.huma-num.fr/) / PORTIC | Dated shipping movements; PORTIC focuses on eighteenth-century French ports. | The [PORTIC repository](https://gitlab.huma-num.fr/portic/navigocorpus) identifies CSV/XLSX data. Check the dictionary/license and summarize dated points into voyages. PORTIC overlaps Navigocorpus. |
| [CLIWOC, release 2.1](https://doi.pangaea.de/10.1594/PANGAEA.611088) | Logbook weather/position observations, nominally 1750–1854; useful for later track enrichment. | Tab-delimited downloads, CC BY 3.0. Filter actual dates; observations are not a voyage census. |
| [Whaling History](https://whalinghistory.org/participate/download/) | National whaling collections, including [American offshore voyages](https://research.mysticseaport.org/databases/whaling-voyages/intro/) with vessel, master, and catch information. | Deferred. Download packages include field/citation notes; the American collection is CC BY 4.0. Filter departure dates; some collections require author contact. |

## Narratives and archives

| Source family | Starting points and limits |
| --- | --- |
| Hakluyt and edited narratives | The [Penn index](https://onlinebooks.library.upenn.edu/webbin/metabook?id=hakluyt) connects the 16-volume Goldsmid edition to scans and transcriptions. The [Hakluyt Society](https://www.hakluyt.com/) offers editions of many other primary accounts. Extend to Purchas, Ramusio, and critical editions; distinguish original testimony from later editorial additions. |
| Da Gama, 1497–1499 | Ravenstein's *Journal of the First Voyage of Vasco da Gama* (1898): [transcription](https://www.gutenberg.org/ebooks/46440), [scan](https://archive.org/details/ajournalfirstvo00ravegoog). An early Europe–India source; separate the narrative from appendices and commentary. |
| English/British East India Company | Markham's [*Voyages of Sir James Lancaster* (1877)](https://archive.org/details/voyagesofsirjame00markrich) covers the 1591 and 1601–1603 expeditions. Later leads: [IOR/L/MAR/B](https://searcharchives.bl.uk/catalog/036-001104527) and the [QDL finding aid](https://qdl.qa/en/finding-aid-iorlmar-marine-department-records-1600-c-1879). QDL digitizes a selected subset. |
| Portuguese and Spanish voyages | NOVA's [Carreira da Índia captain lists](https://eve.fcsh.unl.pt/index.php/pt/listagens/carreira-da-india-capitaes-e-capitaes-mores), [PARES ship registers](https://pares.cultura.gob.es/ParesBusquedas20/catalogo/description/105958/imprimir), and the [New Spain Fleets project](https://wp.lancs.ac.uk/newspainfleets/?page_id=643&lang=en) supply candidates and archival leads. These are not verified complete downloadable voyage tables. Manila–Acapulco needs a separate source survey. |
| French company voyages | Mémoire des hommes [outfittings](https://www.memoiredeshommes.defense.gouv.fr/territoires-expeditions/activites-commerciales/compagnies-des-indes/armements-des-navires) and [crew/passenger records](https://www.memoiredeshommes.defense.gouv.fr/actualites-culturelles-2/actualites-archivees/actualites-archivees-2018/compagnie-des-indes--de-nouvelles-donnees-en-ligne), including Lorient/Port-Louis rolls, 1719–1790. Check retrieval facilities; “armement” concerns outfitting a voyage. |
| Commercial movements and vessel attributes | [TNA port books, 1565–1799](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/merchant-trade-records-port-books-1565-1799/) cover ships, masters, merchants, goods, and duties, with gaps. Dates may be duty-payment dates and destinations merely declared. The [merchant-ship guide](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/registration-merchant-ships/) points to Lloyd's Register and Lloyd's List. Register entries describe vessels, not proof of voyages. |
| Captured merchant ships | [Prize Papers](https://www.nationalarchives.gov.uk/professional-guidance-and-services/our-research-and-academic-collaboration/our-research-projects/collections-and-archives-research/the-prize-papers/), 1652–1815, and the [Dutch subset](https://prizepapers.huygens.knaw.nl/about): journals, cargo lists, accounts, and interrogations. Coverage is shaped by wartime seizure and digitization selection. |
| Asian networks and non-European operators | ANRI's [Batavia Daily Journals](https://sejarah-nusantara.anri.go.id/daily_journals_volumes/), [marginalia](https://sejarah-nusantara.anri.go.id/marginalia/), and [ship index](https://sejarah-nusantara.anri.go.id/marginalia_ships/?first_letter=T) provide regional leads but incompletely register private traffic. Okinawa's [Rekidai Hōan introduction](https://www.pref.okinawa.jp/bunkakoryu/bunkageijutsu/1009556/1009653/1009658/1009665.html) introduces Ryukyuan diplomatic/trading documents. Language expertise and document-level reading are needed. |
