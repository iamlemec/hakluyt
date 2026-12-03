# Voyages table

The SQLite table `voyages` stores one vessel's voyage or documented passage per row, with a fleet exception below. [DATA.md](/home/doug/mlai/hackluyt/docs/DATA.md) defines collection scope. Most columns are text; names and other modest duplication are intentional.

| Name | Type | Description |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key. Stable identifier for this voyage record, independent of its name, dates, or source identifiers. |
| `title` | `TEXT` | Short label identifying the voyage, typically combining ship or expedition name, approximate dates, and destination or purpose. |
| `record_scope` | `TEXT` | `vessel` for an individual ship's voyage; `fleet` when the available account describes several ships collectively. Defaults to `vessel`. |
| `expedition` | `TEXT` | Name or description of a wider expedition, fleet, or undertaking to which the voyage belongs. |
| `ship_name` | `TEXT` | Vessel's name during the voyage, including useful aliases or renamings. For a fleet record, list the known ships. |
| `ship_type` | `TEXT` | Vessel type as documented, retaining original terminology or uncertain identification where appropriate. |
| `rig` | `TEXT` | Sail arrangement or rig, where known. |
| `propulsion` | `TEXT` | Means of propulsion during the voyage, such as sail, sail and oars, or auxiliary steam. |
| `size` | `TEXT` | Reported tonnage, capacity, or dimensions, retaining units, measurement conventions, and qualifications. |
| `ship_details` | `TEXT` | Other identifying details: construction date and place, shipyard, hull material, rebuilds, or previous service. |
| `flag` | `TEXT` | Reported flag, allegiance, or registering authority during the voyage. Explain changes or ambiguity in prose. |
| `home_port` | `TEXT` | Home port or port of registry; distinguish the two in text if they differ. |
| `owner` | `TEXT` | Owner or owners of the vessel, including shares or ownership changes when useful and documented. |
| `operator` | `TEXT` | Company, merchant, charterer, or other party operating the vessel for this voyage. |
| `sponsor` | `TEXT` | Person, organization, or authority financing or commissioning the voyage. |
| `captain` | `TEXT` | Captain or captains, with succession or periods of command described when known. |
| `master` | `TEXT` | Sailing master or masters, where the source identifies that role. Preserve the source's distinction between master and captain. |
| `other_people` | `TEXT` | Other relevant named participants and their roles, such as expedition commander, pilot, supercargo, or naturalist. |
| `start_date` | `TEXT` | Departure date or approximate beginning of the voyage, at the precision supported by the evidence. |
| `end_date` | `TEXT` | Date or approximate time of return, arrival elsewhere, loss, abandonment, or other termination of the voyage. |
| `route` | `TEXT` | Known ports of call, one per line in travel order where known, including departure and final ports when documented. Preserve repeat visits. |
| `purpose` | `TEXT` | Intended objectives, such as trade, exploration, surveying, diplomacy, or whaling. Describe mixed purposes together. |
| `collection` | `TEXT` | Source collection or editorial grouping, such as DAS or curated exploration voyages. Multiple memberships can be listed. |
| `inclusion_note` | `TEXT` | Brief reason for inclusion when significance or scope needs explanation. |
| `cargo` | `TEXT` | Goods carried, quantities, units, values, currencies, and loading or unloading details where known. Distinguish cargo from provisions or ballast. |
| `people_aboard` | `TEXT` | Crew, passengers, enslaved people, and other groups; counts, names, and significant embarkations, transfers, or losses where documented. |
| `outcome` | `TEXT` | What happened to this voyage: completion, diversion, capture, wreck, disappearance, or other result, including significant human consequences. |
| `ship_fate` | `TEXT` | Vessel's eventual fate, if known. This may occur after the recorded voyage and should include its date when available. |
| `notes` | `TEXT` | Other narrative details, incidents, uncertainties, conflicting accounts, and qualifications that need explanation. |
| `references` | `TEXT` | Bibliographic citations, archival references, or dataset record links, identifying the facts supported by each source where necessary. |

Required fields are `id`, `title`, `record_scope`, and `references`. All other fields may be `NULL`. Use `NULL` for missing information rather than empty strings or placeholder values; explain meaningful uncertainty, illegibility, or disagreement in text. Zero means a documented zero. All text columns may contain multiple lines.

**Dates.** Use `YYYY-MM-DD`, `YYYY-MM`, or `YYYY` when supported; otherwise use text such as `c. 1610`, `spring 1610`, `before 1610-05`, or `1610 or 1611`. Preserve calendar qualifications and avoid invented precision. Publication, accounting, and duty-payment dates are not automatically voyage dates. These strings cannot be assumed to sort chronologically.

**Routes.** Record known calls without filling gaps with a presumed sailing itinerary. Explain uncertain order or tentative calls in `notes`. Intended destinations that were not visited belong in `purpose` or `notes`. A voyage ending at sea can have an `end_date` and `outcome` without a final port in `route`.

**References.** Cite book editions/pages, archival shelfmarks/folios, or dataset releases/record IDs and stable URLs. Connect citations to facts when needed: `Dates and captain: [1]; cargo: [2], pp. 41–43`. One citation can support the whole row. Explain conflicting evidence and imported estimates in prose; retellings are not independent corroboration. Source IDs belong here, separate from our `id`. In SQL, quote `"references"`.

**Counting records.** A voyage ends at return, arrival elsewhere, loss, abandonment, or another documented endpoint. Preserve a source's outward/homeward passages when useful and explain their relationship. Several accounts can enrich one row. Use a fleet row when individual ship histories cannot be separated, attributing differing details in its text. Avoid counting that row alongside its replacement vessel rows. Port calls, cargo entries, and incidents are not separate voyages.
