# Voyages table

Record one vessel's voyage or documented passage per row. Combine accounts of
the same passage. Keep distinct outward and homeward passages when the source
does, and explain their relationship. Calls, cargo entries and incidents belong
within a voyage.

Use one `fleet` row only when vessel histories cannot be separated. Attribute
ship-specific details and avoid counting a fleet alongside its replacements.

| Name | Type | Meaning |
| --- | --- | --- |
| `id` | `INTEGER` | Stable catalogue key, assigned on creation |
| `title` | `TEXT` | Ship or expedition, dates and destination or purpose |
| `record_scope` | `TEXT` | `vessel` (default) or `fleet` |
| `expedition` | `TEXT` | Wider expedition or fleet |
| `ship_name` | `TEXT` | Name and aliases, or known fleet members |
| `ship_type` | `TEXT` | Type in source terminology |
| `rig` | `TEXT` | Sail arrangement |
| `propulsion` | `TEXT` | Sail, oars, steam or combination |
| `size` | `TEXT` | Tonnage, capacity or dimensions with original units and conventions |
| `ship_details` | `TEXT` | Construction, rebuilds or prior service |
| `flag` | `TEXT` | Flag, allegiance or registration during voyage |
| `home_port` | `TEXT` | Home and registry ports, distinguished if different |
| `owner` | `TEXT` | Vessel owners, shares and changes |
| `operator` | `TEXT` | Operating merchant, company or charterer |
| `sponsor` | `TEXT` | Who financed or commissioned the voyage |
| `captain` | `TEXT` | Captains and succession |
| `master` | `TEXT` | Sailing master as identified by source |
| `other_people` | `TEXT` | Other named participants and roles |
| `start_date` | `TEXT` | Departure |
| `end_date` | `TEXT` | Return, arrival, loss, abandonment or other endpoint |
| `route` | `TEXT` | Actual ports in order, one per line, including endpoints and repeat calls |
| `purpose` | `TEXT` | Objectives, including mixed aims and intended destinations |
| `collection` | `TEXT` | Source or editorial groupings |
| `inclusion_note` | `TEXT` | Evidence for an inferred or disputed passage, if helpful |
| `cargo` | `TEXT` | Goods, quantities, units, values, currencies and transfers. Distinguish provisions and ballast. |
| `people_aboard` | `TEXT` | Crew, passengers, enslaved people and others. Include counts, transfers and losses. |
| `outcome` | `TEXT` | Voyage result and human consequences |
| `ship_fate` | `TEXT` | Vessel's eventual fate and date |
| `notes` | `TEXT` | Incidents, uncertain calls or order, conflicting accounts and estimates |
| `references` | `TEXT` | Citations and source identifiers |
| `source_dirs` | `TEXT` | Directory names under `sources/`, one per line, sorted and unique |

Stored rows require `id`, `title`, `record_scope` and `references`. Text can span
lines. Use `NULL` for missing values. Zero requires evidence. Keep roles and
fleet versus vessel quantities distinct. Never fill gaps in a route.

Omit `source_dirs` from drafts and mappings. Ingestion supplies the directory
name for each source that contributes evidence, including supporting sources.

Use `YYYY-MM-DD`, `YYYY-MM`, `YYYY` or qualified text such as `spring 1610`.
Preserve calendars and competing readings. Check what a date measures before
using it. These strings may sort out of sequence.

Cite editions and pages, shelfmarks and folios, or releases with record IDs
and stable URLs. Attribute facts when sources differ. A retelling adds no
independent confirmation. Quote `"references"` in SQL.
