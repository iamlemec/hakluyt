# Ingest an unstructured voyage source

Use this workflow for books, letters, journals, scans and other narrative
sources. You are the coordinator. Follow these steps:

1. [Record the assignment](#1-record-the-assignment): save the source edition, selected coverage and run limits.
2. [Prepare readable source text](#2-prepare-readable-source-text): obtain a transcription or extract text, preserving usable citations.
3. [List and locate the accounts](#3-list-and-locate-the-accounts): identify the passages to process and verify their boundaries.
4. [Process batches](#4-process-batches): repeat the following block for each unfinished batch.

    1. [Prepare a batch for extraction](#41-prepare-a-batch-for-extraction): assemble complete excerpts, citations and relevant existing voyage rows.
    2. [Run LLM extraction](#42-run-llm-extraction): ask the extractor to produce proposed database rows from the supplied text.
    3. [Check results and decide what to save](#43-check-results-and-decide-what-to-save): the coordinator checks the proposed rows, reconciles duplicates and records each decision.
    4. [Import the batch and refresh the backup](#44-import-the-batch-and-refresh-the-backup): write accepted rows, save their IDs and verify the source backup.

5. [Verify coverage and report](#5-verify-coverage-and-report): account for the assigned source material and report results, exceptions and cost.

Complete steps 1–3 once, then enter the batch loop in step 4. When the loop
exit condition is met, continue to step 5. The pilot runs inside the loop; its
results and measured cost determine any adjustments before later batches.

There is one paid LLM role: the extractor. The coordinating conversation does
step 4.3. Do not create a separate reviewer session or send batches through a
second LLM review pass. Python and the existing CLI handle text preparation,
record checks, database writes and backup comparisons.

## 1. Record the assignment

**Owner:** coordinator. **Input:** the user's request and existing project files.

Read `AGENTS.md`, `docs/SCHEMA.md`, `docs/DATA.md`, `docs/INGESTION.md`,
`docs/SOURCES.md`, `docs/LOGS.md`, and the source's existing README and `prompt.md`.
Check Git status and preserve unrelated work. Use `prompts/ingest_structured.md`
for tabular datasets or structured exports.

Create or update `sources/SOURCE/prompt.md` with:

- Source files or retrieval location, edition, volume and bibliographic citation.
- Selected accounts, documents, pages, dates or other coverage limits.
- Source-specific interpretation rules and known transcription or OCR problems.
- Whether to resume prior work or start a clean run, and previous completed coverage.
- Model settings and any spending, call or concurrency limits from the user.

Use existing metadata before asking for missing information. Resolve genuinely
ambiguous source or coverage choices before dependent work. Append dated
amendments to earlier instructions. Distinguish user requirements from choices
you make while implementing the run; the current user request takes precedence.

Keep source files and progress under `sources/SOURCE/`, extraction packets and
proposed rows under its `candidates/` directory, and API sessions under
`data/agent-sessions/SOURCE/RUN/`. Replace SOURCE and RUN with actual names.
For a clean extraction, use fresh working paths and preserve earlier runs.
For resumption, read saved progress and linked database IDs before doing work.

Executing this prompt authorizes the ordinary files, API calls, checks, imports
and source backups needed for the assigned coverage, within its limits. Continue
after a successful pilot without another routine approval. Preserve source
files, existing records and backups. Keep the single `voyages` table and existing
tools; do not introduce provenance frameworks, hashes or a routine test suite.

**Output / ready to continue:** a saved assignment with known input, coverage,
limits and resumption state.

## 2. Prepare readable source text

**Owner:** coordinator, using the source-text tools. **Input:** the assigned
source files or retrieval location and edition information.

Prefer an existing transcription, then embedded PDF text, then OCR. Follow
`docs/SOURCES.md` for conversion commands. Check a small sample for reading
order, missing pages, encoding, headers, broken words and OCR errors before
processing the rest. Check doubtful names, dates and quantities against the scan
when available; retain uncertainty if they cannot be read confidently.

Keep original files intact and save extracted text separately. Record its
edition and how to locate the source passages. Printed pages, physical PDF pages
and working-text lines are different locators; label them accurately. Do not
silently treat OCR output as corrected historical text.

For a local text source, run the existing ingestion `doctor` with the chosen
paths, for example:

```sh
python -m hakluyt.ingest --accounts INVENTORY doctor --source TEXT_PATH --db DATABASE_PATH
```

Replace all placeholders. Initialize the selected database with the existing
CLI only if it does not yet exist. These local checks do not establish API
authentication or connectivity.

**Output / ready to continue:** readable working text, source citation and
reliable locators, with any material text-quality limitations recorded.

## 3. List and locate the accounts

**Owner:** coordinator, using Python and bounded source searches as needed.
**Input:** the readable text and assigned coverage.

An **account** is a source passage or related set of documents to examine. It
may describe no qualifying voyage, one voyage or several. Several accounts may
describe the same voyage. A translation, letter or repeated narrative is not
automatically another database row.

Build a readable inventory with each entry's heading or identifier, citation,
verified source bounds, processing status, eventual decision and linked voyage
IDs. Leave unprocessed decisions pending. Include body material missing from
the contents list and inspect gaps between located accounts. Distinguish text
actually available from references to documents that have not been supplied.

Use `sources search/read` to locate and read bounded passages. If using the
`ingest` helper, **supply `--accounts INVENTORY` before the subcommand** and
explicit `--source` where supported; its defaults point to the original Hakluyt
source. Its `init` parser handles a particular Roman-numbered contents format.
Use it only when appropriate, with explicit source, citation and contents
heading. Otherwise use a small source-specific inventory script.

Verify inclusive line bounds by reading both ends of each passage. Keep a
continuation, translation or supporting letter with the account it explains
where practical. Record the boundaries with `ingest mark` or the source's
equivalent inventory operation. Do not force a new source through a mismatched
parser or build a general inventory framework.

Apply `docs/DATA.md`: prioritize early intercontinental exploration and trade
departing in 1450–1850, with no tonnage floor. Exclude purely military voyages
and defer whaling/sealing. Failed or diverted attempts can qualify; plans alone
do not establish departure. Flag uncertain scope for step 4.3.

**Output / ready to continue:** a source-entry inventory covering the assignment,
with verified text bounds, supporting-document relationships and scope questions.

## 4. Process batches

**Repeat:** steps 4.1–4.4 for each unfinished batch.

Use two or three small representative groups as the pilot iterations. At step
4.3 of the pilot, report measured usage and projected remaining cost before
processing the rest.

Complete the current batch through its verified backup before marking it
done. Return to step 4.1 for the next batch. On resumption, continue from the
first unfinished substep using saved responses, decisions and IDs.

**Exit condition:** every selected source entry has a recorded decision and
all accepted writes are saved and backed up. Explicit exclusions and evidence
holds count as decisions; they do not require repeating the loop. Then proceed
to step 5.

### 4.1. Prepare a batch for extraction

**Owner:** coordinator and Python. **Input:** located accounts, source citations
and any relevant existing catalogue rows.

For the pilot iterations, choose two or three small groups containing
representative material and actual difficulties found in the source. Later
iterations take the next unfinished accounts. Group related accounts,
translations and letters. Keep any examples outside the assignment separate
from production imports; use a temporary database for experiments.

Use `ingest packet` with the selected inventory, or a small equivalent script,
to assemble each worker's input. Include:

- The actual source excerpts, with headings, conventional citations and locators.
- The selected source entries and the coverage the worker must examine.
- Source-specific rules and known transcription problems.
- Relevant existing catalogue matches, clearly marked as existing records.

Aim below 40,000 characters per packet and respect the runner's limits. This is
a ceiling, not a target to fill. Split long material at meaningful boundaries
with enough overlap to preserve continuity; record the overlap for reconciliation.
Keep shared citation information once where practical. Do not send whole books
or unrelated coordinator history. Workers have no tools and cannot open a file
path instead of receiving its text.

Before reusing an older processing script, inspect its API and acceptance paths.
Remove automatic reviewer calls and dependencies on reviewer outputs for the
new run. Preserve completed runs' saved files and sessions.

**Output / ready to continue:** a saved, bounded extraction packet with clear
target passages, citations and relevant existing-record context.

### 4.2. Run LLM extraction

**Owner:** extractor, called by the coordinator. **Input:** one packet from step 4.1.

Run `python -m hakluyt.agents doctor` before API work. It checks credential
presence without making a model call. Keep credentials in the environment and
use the host's normal network permission mechanism. If access is missing,
record the blocker and continue text preparation where possible.

Unless the user specifies otherwise, use `gpt-6.2-sol`, medium reasoning,
30-minute cache and the runner's default limits. Initialize one extraction
session per bounded group with `prompts/extract.md`, `docs/SCHEMA.md`, the
source-specific rules and cache key `hakluyt:extract:v1`. Save sessions under
`data/agent-sessions/SOURCE/RUN/` and keep each group's context separate.

Inspect the first request with `agents turn SESSION --prompt FILE --dry-run`,
then make the paid call. The extractor reads the supplied passages and returns
a JSON array of **proposed database rows**: objects holding the values that
would be saved in `voyages`, with no database IDs yet. Each row must have
`title`, `record_scope` and `references`; other fields are supported text values
or null. An empty array means no qualifying voyage was found in those passages.

The extractor must use only supplied evidence. Preserve partial dates, original
units and uncertainty; distinguish actual calls from intentions, individuals
from fleet totals, and voyage outcomes from later ship fates. Put people,
including enslaved people, in `people_aboard`. Do not create both fleet and
vessel rows for the same inseparable evidence. Flag missing continuations rather
than filling gaps from memory. Follow the full rules in `prompts/extract.md`.

Export the reply with `agents reply SESSION -o FILE`. Run `ingest check FILE`
on the array to check allowed fields, types and required values. This is a
structural check, not evidence review. Save actual token/cache usage with the
response. Keep complete rows in files and progress messages concise.

Use the same session for targeted questions and corrections. Request the full
revised array when records change. Send only the new question or evidence in
the follow-up; the runner retains the earlier conversation. Preserve saved
keys and settings on resumption. A cache key does not guarantee a cache hit.

Inspect saved status and usage before retrying failed calls; a timeout may
already be billable. Do not silently replay calls or exceed run limits. Start
a fresh bounded session before reaching context limits, carrying necessary
evidence and cited conclusions. After the pilot, run at most two extractors
concurrently; never overlap turns on one session. The coordinator alone updates
shared progress and the catalogue.

**Output / ready to continue:** a saved completed array of proposed rows,
structural-check results and actual API usage. Failed or incomplete responses
are not accepted extraction results.

### 4.3. Check results and decide what to save

**Owner:** coordinator in this conversation, with Python for mechanical checks.
**Input:** proposed rows, source excerpts and any questions from the extractor.

Check proposed rows against the supplied excerpts for factual support, material
omissions, departure evidence, scope, dates, roles, actual calls, human
consequences and citations. Check empty extraction results as well. Resolve
concrete issues directly or request a targeted correction from the same extractor
in step 4.2. Supply missing passages when available. Preserve revisions and
recheck changed fields. Do not create a separate reviewer or an automatic
correction/re-review loop, or repeatedly check settled issues.

Keep unsupported details empty or qualified. If the evidence cannot establish
that a passage qualifies, hold it with a precise reason. Distinguish uncertainty
within an accepted voyage from a missing passage that still needs processing.
Check that citations identify the supplied edition and distinguish printed
pages, scan pages and working-text lines.

Compare passages across this batch, prior batches and existing catalogue rows.
Use source references, ships, masters/captains, dates and routes, including
spelling variants. A shared ship name alone does not establish identity.
Reconcile overlapping excerpts, translations, supporting letters and fleet/vessel
accounts before counting voyages. Record a decision for each source entry:

- **Include:** create one or more supported new voyage rows.
- **Support:** link evidence to an existing or newly accepted voyage and enrich it where justified.
- **Exclude:** no qualifying voyage to add, with a source-supported reason.
- **Uncertain:** hold the entry pending the specified evidence.

For the pilot, inspect the extraction and resolved rows before
expanding. Report measured input/output usage and projected remaining cost,
separating initial extraction and observed follow-ups. Use dated rates and state
the estimate's limits. Fix concrete text-boundary or instruction problems,
then proceed without another routine approval within the user's limits.

**Output / ready to continue:** accepted rows to create or update, existing IDs
where applicable, explicit exclusions/holds and saved coordinator decisions.
No unresolved blocking issue enters the import set.

### 4.4. Import the batch and refresh the backup

**Owner:** coordinator, using Python or the existing database CLI/API.
**Input:** the accepted rows and decisions from step 4.3.

Write accepted creates and updates through `create`/`set` or `VoyageDB`.
The create CLI expects one object at a time. Preserve stable IDs, unrelated
fields and prior citations during updates. Immediately link returned IDs to
all contributing source entries. Check each saved record with a focused read.
Never put fictional examples in the real catalogue.

Refresh `sources/SOURCE/ingest.sqlite` after each imported batch, following
`docs/INGESTION.md`. Include all rows accepted from this source, including prior
batches and voyages it supports or enriches. Copy their current full catalogue
values with their actual IDs. Build the replacement at a temporary sibling path,
compare every included ID and row value, then replace the previous backup.
Do not include unrelated catalogue rows or renumber records.

Save batch decisions, linked IDs and backup refresh status. On resumption,
check IDs and references before creating rows: a write may have succeeded before
progress was saved. Never blindly replay creates. Finish an outstanding backup
refresh before declaring the batch complete. A clean extraction run does not
authorize resetting the catalogue or deleting earlier backups.

**Output / batch complete:** accepted records are saved, all contributing source
entries have their voyage IDs, and the cumulative source backup matches those
catalogue rows. Return to step 4.1 if entries remain; otherwise exit the
loop and continue to step 5.

## 5. Verify coverage and report

**Owner:** coordinator and Python. **Input:** all source-entry decisions, saved
IDs, catalogue rows, source backup and API usage.

Account for every selected source entry and inspect coverage gaps. Link
supporting evidence to accepted rows or explain why no link is justified.
Reconcile repeated accounts, overlapping excerpts and fleet/vessel coverage.
Keep document/account counts separate from distinct voyage counts. Verify final
source-backup membership, IDs and full values against the accepted catalogue rows.

Update the source's section and overview row in `docs/LOGS.md` with edition,
assigned coverage, completion date, new/updated IDs and counts, exclusions,
holds, working-file links and backup status. Link `sources/SOURCE/prompt.md`
and `sources/SOURCE/ingest.sqlite`; proposed-row files are not database backups.
Preserve earlier run details.

Aggregate actual API usage for extraction and follow-ups. Report input,
cached reads, cache writes and output with model, service tier, dated prices
and estimated cost. State exclusions and any unknown failed-request usage.
Do not double-count cached input or reasoning tokens.

If work cannot finish, save completed coverage, precise remaining passages,
session paths and backup status. Do not describe unprocessed material as complete.

**Output / run complete:** a saved completion log and concise user report with
voyage totals, material uncertainties, verified backup location and estimated
API cost. Explicit evidence holds are reported separately from unfinished work.
