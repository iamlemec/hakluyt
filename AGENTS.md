# Project guidance

Hakluyt is a small research catalogue of voyages by water. Keep it easy to
read, check and maintain.

[Hakviz](/home/doug/mlai/hakviz/README.md) is the map and timeline front end.
It reads the [offline build](docs/EXTRACTION.md#offline-build) in
`build/hakluyt/`. Edit [call aliases](docs/GAZETTEER.md#draft-decisions)
and leave SQLite routes unchanged. For a place research pass, follow the
[coordinator prompt](prompts/gazetteer_coordinator.md).

## Be concise

- Lead with the decision or action. Use plain words and short paragraphs.
- State each rule once. Link to details. Drop recaps and obvious steps.
- Give workers only the evidence and instructions they need. Keep replies
  brief and save full records in files. Preserve citations and uncertainty.

## Catalogue voyages

- [Include every documented water passage](docs/DATA.md#scope) by default
  across all sources. Keep incomplete or disputed voyages with the uncertainty
  noted. Use acquisition priorities only to choose the next source.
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
- The user handles backups. Unless the user explicitly asks, do not run
  backup commands, make extra database copies or upload backups.
- The import CLI automatically updates and verifies each
  [source file](docs/INGESTION.md#source-instructions-and-backups)
  (`sources/SOURCE/ingest.sqlite`). Log coverage and the CLI's result.

## Keep changes small

Prefer the existing CLI, Python standard library and simple SQLite queries.
Add dependencies or indexes only for a concrete need. Use ordinary citations
and skip elaborate provenance tracking. Preserve data, backups, tools and tests.

Inspect what changed. Use a focused command or query if helpful and a temporary
database for experiments. Add or run tests only when requested, required or
when inspection leaves a substantial risk unresolved.

Make routine decisions yourself. Briefly explain necessary departures.
