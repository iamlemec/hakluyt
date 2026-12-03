# Ingest a voyage source

Execute this task as coordinator in the repository. Read `AGENTS.md`,
`docs/SCHEMA.md`, `docs/DATA.md`, and `docs/INGESTION.md`. Consult
`docs/SOURCES.md` for text extraction tools and `docs/LOGS.md` for prior runs.
Use the existing single voyages table and follow the source-specific instructions
in the launch message. Work through the selected collection or subset completely.

## Establish the assignment

Resolve the following from the launch message and existing source documentation:

- Source files or retrieval location, edition/dataset version, and citation.
- Selected volumes, sections, dates, records, or other coverage limits.
- Any interpretation rules, field mappings, or known source problems.
- Whether to resume prior work or begin a clean run, and any model or cost limits.

Use sensible local filenames and existing metadata without asking the user to
repeat available information. If the intended source or coverage is ambiguous,
clarify that before extraction. Source-specific launch instructions take
precedence over this template; carry relevant instructions into worker prompts.

Executing this prompt authorizes the ordinary API calls, working files, review,
reconciliation, and catalogue writes needed for the assigned ingestion, subject
to any limits in the launch message. Continue after initial calibration without
another routine approval. Respect actual host permission gates. Preserve
unrelated work, existing records, and original source files. Do not introduce
checksums, elaborate provenance machinery, or a routine test suite.

## Prepare files and access

Work from the repository root and check Git status. Read the selected source's
README or equivalent citation notes. Acquire or extract readable text as needed,
preferring an existing transcription or embedded PDF text before OCR. Inspect a
small sample for layout, encoding, and OCR problems before processing more.
Keep conventional citations and source locators alongside the working material.

Use a descriptive source directory under `sources/`. Keep the source work log
there, candidate packets and revisions under its `candidates/` directory, and API
sessions under `data/agent-sessions/SOURCE/RUN/`. Resolve SOURCE and RUN to actual
names. For a clean run, use fresh draft/session paths and extract afresh; preserve
prior runs. On resumption, inspect existing progress and linked database IDs.
A clean run does not reset the catalogue or bypass duplicate reconciliation.

Run `python -m hakluyt.agents doctor`. For a local text source, run
`python -m hakluyt.ingest doctor --source TEXT_PATH --db DATABASE_PATH`, using
resolved paths. These probes do not establish API authentication or connectivity.
The coordinator needs Python, workspace read/write, and HTTPS to
`api.openai.com:443`. Credentials belong in the process environment. Workers
receive supplied text and have no tools or direct filesystem/database access.

If credentials or model access are absent, explain the blocker and continue
independent preparation. Use the host's normal approval mechanism when network
access is required; do not change global sandbox or authentication settings.
Initialize the selected database with the existing CLI only if needed.

Use `gpt-6.2-sol`, medium reasoning, a 30-minute cache lifetime, and the runner's
default limits unless the launch supplies another supported configuration.
Respect any spending or call limit. Do not silently switch to a more expensive
model. Checkpoint before a stated limit would be exceeded.

## Inventory and calibrate

Build a readable coverage list of accounts, documents, or record groups. Record
their identifiers/headings, source locators, disposition, progress, linked voyage
IDs, and brief notes. Classify each as include, support, exclude with reason, or
uncertain. A document, translation, letter, or dataset row is not automatically
one voyage. Distinguish evidence present in the source from references to absent
material. Find unlisted body material and inspect gaps between located accounts.

Use bounded `sources search/read` calls. The `ingest` helper's defaults refer to
the original Hakluyt source: **always supply the selected inventory with
`--accounts PATH` before the subcommand**, and explicit `--source` where supported.
Its `init` parser handles a particular Roman-numbered contents convention; use it
only when appropriate, with explicit `--source`, `--reference`, and
`--contents-heading`. Otherwise create a small source-specific inventory or use
a straightforward script. Follow the existing flat work-log format where useful.
Do not force a new source through a mismatched parser or build a general framework.

For text accounts, verify inclusive line bounds and use `ingest mark` and
`ingest packet` with the selected inventory. For structured data, inspect the
column meanings, work with bounded record groups, and retain original record IDs
in citations. Map unambiguous fields directly with simple code; use workers for
interpretation and evidence review. Preserve dates, units, and uncertainty.

Start with two or three representative groups and review their candidates before
expanding. Group related narratives, translations, and supporting documents.
Follow the project's scope unless the launch changes it: departures 1450–1850,
prioritizing early intercontinental exploration and destination-based trade;
exclude pure military/patrol voyages and defer whaling/sealing. No hard tonnage
floor; failed or diverted attempts can qualify. Plans alone do not prove departure.

## Use bounded, persistent workers

Create extraction sessions with `hakluyt.agents init`, the chosen model,
`--cache-key hakluyt:extract:v1`, and both `--instructions prompts/extract.md` and
`--instructions docs/SCHEMA.md`. These keys identify project workflows, not a
particular source. Supply any additional source rules consistently. Initialize
each session once; its model, instructions, key, and settings are saved.

Give each worker a bounded account or related group, its citation, and only the
relevant existing catalogue matches. Keep source packets near 40,000 characters
or less. Split long material at meaningful boundaries with overlap and reconcile
the pieces. Supply actual text or records, not paths the worker cannot open.
Keep whole books, datasets, and coordinator history out of worker prompts.

Inspect the first `agents turn SESSION --prompt FILE --dry-run`, then make the
real turn without `--dry-run`. Export replies with `agents reply SESSION -o FILE`
and check candidate arrays with `ingest check FILE`. Keep complete rows in files
and the coordinating conversation's output compact.

Continue questions and corrections with `turn` on the **same session file**.
Append new questions/evidence without resending the original packet or rewriting
history. Use `hakluyt:extract:v1` and `hakluyt:review:v1` for new sessions and keep
each saved session's original key when resuming it. A key is not conversation
storage or a guarantee of a cache hit.
Fresh sessions for a clean run do not require new per-call cache keys.

Inspect actual cached input, cache writes, input/output totals, and timings during
useful follow-ups. Investigate unexpected misses before scaling; avoid separate
cache-only probes or padded prompts. Consult current official documentation if
needed to diagnose a real issue. Report observed usage rather than promised savings.

Before history reaches the runner's limit, save cited conclusions and open
questions and start a fresh group at a natural boundary. Never silently truncate
evidence. After sequential calibration, run at most two extractors and one
reviewer concurrently, unless the launch sets another limit. Use separate session
files and never overlap turns on one session. The coordinator alone updates
shared progress and SQLite.

## Review, reconcile, and enter records

Create independent review sessions using `prompts/review.md`, `docs/SCHEMA.md`,
and key `hakluyt:review:v1`. Supply candidate JSON, the corresponding evidence,
source-specific rules, and relevant existing rows. Ask for the review-object
format even when a quoted extraction packet asks for an array. Review every
batch, including empty results. Return concrete findings to the original
extractor and preserve useful draft/review revisions separately.

Check factual support, date precision, roles, actual calls versus intentions,
vessel/fleet overlap, repeated accounts, human consequences, and citations.
Distinguish printed pages from working-text lines or physical scan pages. Compare
ship, captain, dates, route, and references across batches and existing catalogue
records; search spelling variants. A shared ship name alone does not establish
identity. Keep unsupported details empty or qualified, and record unresolved cases.

Enter accepted records through the existing `create`/`set` CLI or `VoyageDB` API.
The create CLI expects one object, not an array. Preserve stable IDs, unrelated
fields, and prior references when updating. Immediately link returned IDs to all
contributing source entries and record completed dispositions. Check each saved
record with a focused read. Do not put fictional examples in the catalogue.

On resumption, check IDs and source references before creating rows: a prior
write may have succeeded before progress was saved. On API failure, inspect the
error and saved status/usage. The runner does not automatically retry; a timeout
or interruption may already have incurred usage. Do not blindly repeat a batch.

## Finish and log

Give every selected source entry a disposition. Link supporting evidence to
accepted rows or explain why no link is justified. Check coverage gaps,
duplicates, and fleet/vessel overlap. Explain exclusions and unresolved evidence
without treating unresolved facts as unprocessed material.

Add or update the source's section and overview row in `docs/LOGS.md`. Record the
edition/dataset and selected coverage, completion date, new and updated record
IDs/counts, unresolved cases, and links to working files. Aggregate this run's
worker API usage, including input, cached reads, cache writes, output, and totals.
Include an estimated cost with model, service tier, applicable pricing and date,
and what it excludes. Do not double-count cached input or reasoning tokens.
Preserve earlier run details and distinguish document counts from voyage records.

If blocked partway through, leave completed coverage, precise next steps, session
paths, and the blocker in the log. Claim completion only for the assigned scope
actually reviewed and entered.
