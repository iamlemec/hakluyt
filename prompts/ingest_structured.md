# Ingest a structured voyage source

You are the **coordinator**, the Codex conversation guiding the import.
The **interpreter** is the API worker that reviews every assigned passage
and proposes changes. Use one fresh session per batch. No separate reviewer.

## 1. Record the assignment

Check Git status, `AGENTS.md`, the source notes and prior coverage. Save
the [assignment](../docs/INGESTION.md#source-instructions-and-backups) in
`sources/SOURCE/prompt.md`. Cover all entries in the assigned source unless
the user specifies a narrower selection.

This prompt authorizes files, API calls, checks and imports within the
assignment's limits. Leave [backups](../AGENTS.md#catalogue-voyages) to the
user. Preserve inputs and earlier work. Use a fresh run name or resume
from `progress`.

## 2. Map the source

Read the source documentation. Use Python to inspect headers, encoding,
row widths, missing values, identifiers, dates and units. Count physical rows
and distinct passage descriptions. Consolidate repeated categories and retain
their locators. Distinguish reused IDs by ship, date or row.

Map clear fields into the [voyages table](../docs/SCHEMA.md) using the
[column map or a short source-specific script](../docs/INGESTION.md#prepare).
Document the conversions. Preserve full IDs, original units, partial dates,
zeros, comments and uncertainties. Keep blanks unknown.

- Keep outward and homeward passages separate. Record actual calls only.
- Distinguish captain from master, owner from operator and domicile from flag.
- Keep fleet totals separate from individual counts and voyage outcomes
  separate from later ship fates.
- Give the interpreter the source conventions and [scope](../docs/DATA.md#scope).
  Preserve incomplete voyages and flag uncertainties in the record.

## 3. Process each batch

[Prepare](../docs/INGESTION.md#prepare) a small, representative pilot.
Run steps 3.1–3.5 on batch 1. Only for the pilot, compare the full source
and drafts. Check routine mappings, missed details and unsupported changes.

After acceptance, use `progress` to [choose the batch size](../docs/INGESTION.md#size-the-remaining-batches).
Increase it only if drafts are accurate and measured input and output
leave room. Reduce it for frequent corrections or denser records. Report
usage, chosen size and projected cost. If targets remain, run
`prepare SOURCE/RUN --remaining --size N` and repeat 3.1–3.5 from batch 2
using summaries only.

### 3.1 Select the next batch

Use `progress` to find unfinished work. Keep every assigned entry in scope,
including routine mappings and records without comments. Python never decides
which entries need interpretation.

### 3.2 Send the batch

[Preview and send](../docs/INGESTION.md#batch) the packet with relevant
guidance. Include only this batch's evidence and mapping rules.
The [structured worker](interpret_structured.md) checks each locator and returns changed
fields with evidence, exclusions, holds and issues relevant to later batches.

### 3.3 Review the summary

Check coverage, patch summaries, holds and general issues. Pass applicable
guidance to later batches. Send specific corrections to the same session.
Require a complete revised reply. Keep raw records on disk.

### 3.4 Reconcile duplicates

Check flagged matches by citation, ship, master, dates, direction and route.
A name or source number alone cannot establish identity. Resolve each flag
as a new passage, support for another record or a hold pending evidence.

### 3.5 Import and verify

[Accept](../docs/INGESTION.md#accept) reviewed results. Check import counts
and the CLI's verification result for `ingest.sqlite` before continuing.

## 4. Verify coverage and report

Reconcile physical rows, passage counts and `progress` decisions. Record
mapping choices, exceptions, source coverage and usage in the
[completion log](../docs/INGESTION.md#completion-log). Report totals,
material uncertainty and estimated cost. Separate holds from unfinished work.
