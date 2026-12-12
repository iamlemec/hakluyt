# Ingest a structured voyage source

Use this workflow for CSV/TSV, spreadsheet tables, JSON exports and SQLite
sources. You are the coordinator. Follow these steps:

1. [Record the assignment](#1-record-the-assignment): save the source, selected coverage and run limits.
2. [Inspect the source](#2-inspect-the-source): establish what each source row means and which rows belong to the same voyage.
3. [Map values into proposed database rows](#3-map-values-into-proposed-database-rows): use Python to copy and convert fields with known meanings.
4. [Process batches](#4-process-batches): repeat the following block for each unfinished batch.

    1. [Prepare a batch for the interpreter](#41-prepare-a-batch-for-the-interpreter): assemble the source values, proposed rows and instructions for a bounded group.
    2. [Run LLM interpretation](#42-run-llm-interpretation): ask the interpreter to check the group and return supported field changes and unresolved questions.
    3. [Check results and decide what to save](#43-check-results-and-decide-what-to-save): the coordinator checks changes, resolves duplicates and records each decision.
    4. [Import the batch and refresh the backup](#44-import-the-batch-and-refresh-the-backup): write accepted rows, save their IDs and verify the source backup.

5. [Verify coverage and report](#5-verify-coverage-and-report): account for the assigned records and report results, exceptions and cost.

Complete steps 1–3 once, then enter the batch loop in step 4. When the loop
exit condition is met, continue to step 5. The pilot runs inside the loop; its
results and measured cost determine any adjustments before later batches.

There is one paid LLM role: the interpreter. The coordinating conversation does
step 4.3. Do not create a separate reviewer session or send batches through a
second LLM review pass. Python handles mapping, applying accepted changes,
database writes and backup comparisons.

## 1. Record the assignment

**Owner:** coordinator. **Input:** the user's request and existing project files.

Read `AGENTS.md`, `docs/SCHEMA.md`, `docs/DATA.md`, `docs/INGESTION.md`,
`docs/LOGS.md`, and the source's existing README and `prompt.md`. Check Git status
and preserve unrelated work.

Create or update `sources/SOURCE/prompt.md` with:

- Input files, source edition/release and citation.
- The records or date range to process, including any explicit exclusions.
- Whether this is a new run or a continuation, and the previous completed coverage.
- Source-specific interpretation rules and known exceptions.
- Model settings and any spending, call or concurrency limits from the user.

Append dated amendments to earlier instructions. Distinguish user requirements
from implementation choices you make; do not present your choices as additional
requirements from the user. The current user request takes precedence. Resolve
genuinely missing scope information before dependent work; a full export alone
does not authorize processing every row.

Executing this prompt authorizes the ordinary files, API calls, checks, imports
and backups needed for the assigned run, within its limits. Continue after a
successful pilot without another routine approval. Preserve source files,
existing records and backups. Keep the single `voyages` table and existing tools;
do not add provenance frameworks, hashes or new storage systems.

**Output / ready to continue:** a saved assignment with known input, coverage,
limits and resumption state.

## 2. Inspect the source

**Owner:** coordinator, using Python for counts and grouping. **Input:** the
selected source files and their documentation.

Determine whether a source row describes a voyage, vessel, crew category,
person, cargo item or movement. If several rows describe the same voyage,
establish which fields must agree before grouping them. Explain the difference
between the number of source rows and the number of voyage records.

Inspect headers, encoding, quoting, row widths, dates, units, identifiers,
missing values and free-text columns. Here, a free-text column means a field
such as comments or particulars inside the structured source. Read its contents
as evidence alongside the other columns.

Check representative ordinary and difficult records. Identify repeated rows,
reused identifiers, category joins, placeholders, uncertain dates and scope
exceptions. Preserve leading zeros and suffixes. Do not add totals to their
components, merge ships because their source IDs match, or treat blanks as zero.
Use source documentation or relevant source pages to resolve column meanings.

Use standard-library `csv`, `json` and `sqlite3` where appropriate. Use workbook
tools when needed for sheets or formulas. Never modify the supplied file or
database. Keep inspection proportionate to the import.

Save a short mapping note and a source-entry list under `sources/SOURCE/`.
Record the source ID and ordinary CSV record, sheet, table or page locators.
When an ID is reused, add ship/date/row information to distinguish entries.
Retain unresolved collisions for a decision in step 4.3.

**Output / ready to continue:** source counts, grouping rules, column meanings,
known exceptions and an inventory of the selected voyage records.

## 3. Map values into proposed database rows

**Owner:** Python, with mapping rules chosen by the coordinator. **Input:** the
grouped source records and the mapping note from step 2.

A **proposed database row** is a JSON object containing the values that would be
saved in the `voyages` table. It is a working file, not yet a database entry.
For example, a source's `Master` column can become `master`, and an unambiguous
`11-02-1621` departure can become `start_date: "1621-02-11"`.

Write or reuse a small source-specific mapper. It produces proposed rows and
a list of issues; it does not write to the catalogue. Document each column
mapping, conversion, grouping rule and intentionally unknown field.

Apply these rules:

- Use valid ISO dates only at the precision the evidence supports. Preserve
  ranges, seasons, disputed dates and calendar qualifications. Flag impossible
  dates without guessing corrected years.
- Preserve units, estimates, real zero and meaningful source wording. Keep
  unsupported fields null. Preserve relevant comments as attributed text.
- Put documented ports of call in `route`, preserving repeat visits. Intended
  destinations and positions at sea do not automatically establish calls.
- Preserve source-defined outward and homeward passages. Distinguish passage
  outcomes from later ship fates and fleet figures from individual complements.
- Do not infer captain from master, owner from operator, nationality from
  domicile, or home port from a departure port or shipyard.
- Put source IDs and conventional citations in `references`. The catalogue
  allocates new IDs in step 4.4.

Apply `docs/DATA.md`: departures 1450–1850, no tonnage floor, purely military
voyages excluded, whaling/sealing deferred, and failed or diverted attempts
eligible. Flag uncertain scope and undated boundary cases for step 4.3.

**Output / ready to continue:** proposed rows linked to their source entries,
plus explicit mapping or scope issues. Nothing has been imported.

## 4. Process batches

**Repeat:** steps 4.1–4.4 for each unfinished batch.

Start with a small representative pilot batch. At step 4.3 of that iteration,
report measured usage and projected remaining cost before expanding.

Complete the current batch through its verified backup before marking it
done. Return to step 4.1 for the next batch. On resumption, continue from the
first unfinished substep using saved responses, decisions and IDs.

**Exit condition:** every selected source entry has a recorded decision and
all accepted writes are saved and backed up. Explicit exclusions and evidence
holds count as decisions; they do not require repeating the loop. Then proceed
to step 5.

### 4.1. Prepare a batch for the interpreter

**Owner:** coordinator and Python. **Input:** source records, proposed rows and
issues from step 3.

For the first iteration, choose a small pilot containing ordinary records and
the difficult cases found in step 2. Later batches use the corrected mapping
and instructions. If calibration needs examples outside the assigned coverage,
keep them separate from production imports and use a temporary database for
any experiments.

Record which entries will receive LLM interpretation. Follow the user's stated
coverage. In its absence, send records with relevant free text or unresolved
ambiguity; routine field copies can stay in Python. Sending every selected
record to the interpreter is supported. This choice does not add a reviewer.

For each interpreter group, supply:

- Exact source values, including relevant free-text fields and joined rows.
- The corresponding proposed database rows and their source locators.
- Field definitions, mapping rules, scope rules and known issues.
- Specifically relevant linked source records and possible existing catalogue
  matches. Mark context-only records so they are not treated as import targets.

Keep the group small enough to inspect and within the runner's limits; aim below
40,000 characters per packet. This is a ceiling, not a target to fill. Put shared
definitions and bibliographic information once in the packet, with an explicit
convention for the per-row references. Final database rows must still have full,
readable citations. Do not send unrelated chat history or the whole dataset.
Workers have no tools and cannot read a path in place of supplied evidence.

Save a short source-specific interpreter instruction file. It must tell the
worker to check every supplied target, use only the evidence, return field
changes in the step 4.2 format, and leave unsupported facts unknown. Supply the
schema definitions it needs; do not use `prompts/extract.md`, which asks for
whole rows instead of changes.

Before reusing an older processing script, inspect its API and acceptance paths.
Remove automatic reviewer calls and dependencies on reviewer outputs for the
new run. Preserve completed runs' saved files and sessions.

**Output / ready to continue:** saved interpreter instructions and a bounded
input packet, with the target entries and estimated number of groups recorded.
Entries handled solely by Python proceed directly to step 4.3.

### 4.2. Run LLM interpretation

**Owner:** interpreter, called by the coordinator. **Input:** one saved packet
from step 4.1. This is the only routine paid LLM pass over that group.

Use `hakluyt.agents` as documented in `docs/INGESTION.md`. Run its `doctor` before
API work; it checks credential presence without making a model call. Keep
credentials in the environment and use the host's normal permission mechanism.

Unless the user specifies otherwise, use `gpt-6.2-sol`, medium reasoning,
30-minute cache and the runner's default limits. Save sessions under
`data/agent-sessions/SOURCE/RUN/` with a stable key such as
`hakluyt:structured:v1`. Keep each group's context separate. After the pilot,
run at most two interpreters concurrently; never overlap turns on one session.

Inspect the first request with `agents turn ... --dry-run`, then make the paid
call. The interpreter checks the source values and proposed rows, interprets
comments and ambiguous fields, and returns only this JSON shape:

```json
{
  "patches": [
    {
      "source_locator": "Supplied source ID or row locator",
      "changes": {"outcome": "Supported text"},
      "evidence": {"outcome": "Supplied citation or short supporting quotation"}
    }
  ],
  "unresolved": [
    {"source_locator": "Supplied locator", "question": "Specific unresolved issue"}
  ]
}
```

Each patch is a set of proposed field changes. Omit unchanged fields and use
empty arrays when there is nothing to change or question. Values must be schema
text fields containing strings or null, with evidence for every changed field.
Workers must not assign database IDs, invent facts or write to SQLite.

Export the reply and save reported token/cache usage. Corrections requested in
step 4.3 go to the same interpreter session with the specific issue and evidence.
If a call fails, inspect saved status and usage before retrying; it may already
be billable. Preserve completed responses. Do not switch models, exceed limits
or silently replay calls. Start a new bounded session before reaching context
limits, carrying only necessary evidence and cited conclusions.

**Output / ready to continue:** a saved completed response containing field
changes and unresolved questions, plus its actual API usage. A failed response
is not accepted work.

### 4.3. Check results and decide what to save

**Owner:** coordinator in this conversation, with Python for mechanical checks.
**Input:** proposed rows, interpreter changes and source evidence.

Check that each patch names a supplied target and allowed field, has a valid
value type and cites supporting evidence. Examine proposed factual changes,
scope decisions and unresolved questions against the source. Inspect a
representative sample of unchanged deterministic mappings. Check empty patch
results when the source still contains a flagged issue.

Apply supported changes in Python to produce the complete proposed rows. Run
the existing `ingest check` on those rows to check fields, types and required
values. That command checks structure; it does not establish historical facts.

Resolve concrete problems from the evidence or request a targeted correction
from the same interpreter in step 4.2. Do not create a separate reviewer or an
automatic correction/re-review loop. If evidence is missing, preserve qualified
uncertainty or hold the entry. When a mapping rule changes, recheck the affected
records rather than rerunning unrelated work.

Compare each passage with existing catalogue records and accepted batches using
source references, ship/master, dates, direction and route. A matching name or
source number alone does not prove identity. Record one decision per entry:

- **Include:** create a new voyage row.
- **Support:** enrich or cite an existing voyage, preserving its ID and unrelated fields.
- **Exclude:** keep out of the catalogue, with a source-supported reason.
- **Uncertain:** hold outside the catalogue until the specified evidence is available.

For the pilot, inspect the mapping and results before expanding. Report actual
input/output usage and an estimated cost for the remaining groups, using dated
rates and an explicit allowance for observed follow-ups. Fix concrete mapping
or packet problems before continuing. Proceed without another routine approval
when the pilot is sound and the work stays within the user's limits.

**Output / ready to continue:** accepted rows to create or update, existing IDs
where applicable, explicit exclusions/holds, and saved coordinator decisions.
No unresolved blocking issue enters the import set.

### 4.4. Import the batch and refresh the backup

**Owner:** coordinator, using Python or the existing database CLI/API.
**Input:** the accepted rows and decisions from step 4.3.

Write only accepted creates and updates through `create`/`set` or `VoyageDB`.
The create CLI takes one object at a time. Preserve existing IDs, unrelated
fields and citations. Record every returned ID against its contributing source
entries immediately. Inspect the saved rows proportionately.

Refresh `sources/SOURCE/ingest.sqlite` after each imported batch, following
`docs/INGESTION.md`. It contains all rows accepted from this source, including
earlier batches and existing voyages enriched or supported by it. Copy their
current full catalogue values with their actual IDs. Build the replacement at a
temporary sibling path, compare every included ID and row value, then replace
the previous source backup. Do not copy unrelated catalogue rows or renumber IDs.

Save the batch's created/updated IDs, decisions and backup refresh status. If
interrupted, compare saved IDs and source references with the catalogue before
resuming. A successful write may precede its progress record. Never blindly
replay creates; finish any outstanding backup refresh first. A clean extraction
run does not authorize resetting the catalogue or deleting previous backups.

**Output / batch complete:** accepted records are saved, source entries have
their catalogue IDs, and the cumulative source backup matches those catalogue
rows. Return to step 4.1 if entries remain; otherwise exit the loop and
continue to step 5.

## 5. Verify coverage and report

**Owner:** coordinator and Python. **Input:** all batch decisions, saved IDs,
catalogue rows, source backup and API usage.

Account for every selected source entry as included, supporting an existing
row, excluded with a reason, or held as uncertain. Reconcile source-row counts,
grouped voyage counts and accepted catalogue counts. Ensure contributing rows
are accounted for without duplicate voyages. Verify the source backup's final
membership, IDs and values against the accepted catalogue rows.

Update `docs/LOGS.md` with the source citation/release, assigned coverage,
mapping decisions, new/updated IDs and counts, exclusions/holds, completion date
and backup status. Link `sources/SOURCE/prompt.md`, `sources/SOURCE/ingest.sqlite`
and the working files. Record actual API usage and estimated cost with model,
pricing date and exclusions. Do not double-count cached or reasoning tokens,
or claim LLM processing for records handled solely by Python.

If work cannot finish, save completed coverage, the precise remaining work,
session paths and backup status. Do not report unprocessed records as complete.

**Output / run complete:** a saved completion log and concise user report with
imported totals, material uncertainties, verified backup location and estimated
API cost. Explicit evidence holds are reported separately from unfinished work.
