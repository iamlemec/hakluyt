# Voyages table

Proposed schema for the single SQLite table `voyages`, following [DATA.md](/home/doug/mlai/hackluyt/docs/DATA.md). Each row normally describes one vessel's voyage. Most columns contain free text, and a row should be understandable on its own.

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

**Dates.** Use `YYYY-MM-DD`, `YYYY-MM`, or `YYYY` when appropriate. Allow forms such as `c. 1610`, `spring 1610`, `before 1610-05`, or `1610 or 1611`. Preserve calendar qualifications in the value or notes. Beginning and end remain separate values; port-call dates are optional narrative details. Do not supply missing precision or assume that these strings can be sorted chronologically.

**Routes.** Record known calls without filling gaps with a presumed sailing itinerary. Explain uncertain order or tentative calls in `notes`. Intended destinations that were not visited belong in `purpose` or `notes`. A voyage ending at sea can have an `end_date` and `outcome` without a final port in `route`.

**References.** Use ordinary citations with page/folio numbers, editions, and dataset record IDs or stable URLs as applicable. Number sources within the row if useful, and connect them to facts in the fields or notes: `Dates and captain: [1]; cargo: [2], pp. 41–43`. One citation can support the whole row. Imported source IDs belong here; `id` is our own identifier. In SQL, quote the column name as `"references"`.

**Multiple ships and changing details.** Repeat an expedition name across vessel rows when helpful. Use a fleet row only when the account cannot reasonably be separated into individual voyages, and avoid counting both a collective row and its replacement vessel rows. Attribute differing names, sizes, captains, or outcomes to the relevant ships within a fleet row's text. Describe changes during a voyage in the relevant field. Repeated names across rows are expected.

The initial schema has no foreign keys or auxiliary search tables. Indices for ports, years, names, or other searches can be derived later from these records. Scope remains as agreed: no hard tonnage limit, and purely military voyages and patrols excluded for now. Initial acquisition prioritizes early intercontinental exploration and destination-based trade; whaling and sealing are deferred. Failed or interrupted attempts remain eligible, with intended destinations in `purpose` or `notes` and only actual calls in `route`.
