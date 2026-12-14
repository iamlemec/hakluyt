# Project guidance

Hakluyt is a small research catalogue of Age of Sail voyages. Keep it easy to
read, check and maintain.

## Be concise

- Lead with the decision or action. Use plain words and short paragraphs.
- State each rule once. Link to details. Drop recaps and obvious steps.
- Give workers only the evidence and instructions they need. Keep replies
  brief and save full records in files. Preserve citations and uncertainty.

## Catalogue voyages

- Follow [scope and priorities](docs/DATA.md). Start with early intercontinental
  trade and exploration. Include failed or diverted attempts that sailed.
  There is no minimum vessel size.
  Exclude purely military voyages and patrols. Defer whaling and sealing.
- Use the single [voyages table](docs/SCHEMA.md). Each row should stand alone.
  Keep dates as precise as the evidence allows and list only actual calls.
- Cite editions and pages, archival references or dataset records. Attribute
  conflicting claims, explain mixed purposes and leave unsupported fields empty.
- Save each ingestion assignment in `sources/SOURCE/prompt.md`. Use the
  [batch CLI](docs/INGESTION.md#prepare). Send every assigned entry for
  interpretation in a fresh session per batch. Read the pilot directly
  and review only [summaries](docs/INGESTION.md#batch-context) afterward.
- Reconcile duplicates before import. Preserve IDs, earlier evidence and
  unrelated fields.
- After each import, refresh and verify the cumulative
  [source backup](docs/INGESTION.md#source-instructions-and-backups)
  (`sources/SOURCE/ingest.sqlite`). Log coverage and refresh status.

## Keep changes small

Prefer the existing CLI, Python standard library and simple SQLite queries.
Add dependencies or indexes only for a concrete need. Use ordinary citations
and skip elaborate provenance tracking. Preserve data, backups, tools and tests.

Inspect what changed. Use a focused command or query if helpful and a temporary
database for experiments. Add or run tests only when requested, required or
when inspection leaves a substantial risk unresolved.

Make routine decisions yourself. Briefly explain necessary departures.
