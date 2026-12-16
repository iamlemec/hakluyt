# Ingest a narrative voyage source

You are the **coordinator**, the Codex conversation guiding the import.
The **interpreter** is the API worker that reads each assigned account
and drafts cited voyage records. Use one fresh session per batch. No separate reviewer.

## 1. Record the assignment

Check Git status, `AGENTS.md`, the source notes and prior coverage. Save
the [assignment](../docs/INGESTION.md#source-instructions-and-backups) in
`sources/SOURCE/prompt.md`. Identify the edition, assigned documents,
pages or dates and known text problems. Cover the full assigned source
unless the user specifies a narrower selection.

This prompt authorizes files, API calls, checks and imports within the
assignment's limits. Leave [backups](../AGENTS.md#catalogue-voyages) to the
user. Preserve inputs and earlier work. Use a fresh run name or resume
from `progress`.

## 2. Prepare the text and locate accounts

Prefer a transcription, then embedded PDF text, then [OCR](../docs/SOURCES.md).
Check text quality against available scans during the pilot. Distinguish
printed pages, physical pages and working lines.

Run the local check with explicit paths. Initialize the catalogue if missing.

```sh
python -m hakluyt.ingest --accounts INVENTORY doctor --source TEXT --db DATABASE
```

Build a [working inventory](../docs/INGESTION.md#account-inventory) with the
citation and inclusive line bounds. Use Python to locate headings, gaps and
material missing from the contents. Use the Roman-numbered contents parser
only where it fits. Keep related letters and translations together. Split long
accounts at episode boundaries with distinct section labels. Mark overlaps
as context in the guidance.

## 3. Process each batch

[Prepare](../docs/INGESTION.md#prepare) a representative pilot. Run steps
3.1–3.5 on batch 1. Only for the pilot, compare the full text and drafts.
Check for missing voyages, merged accounts, unsupported claims and citation errors.

After acceptance, use `progress` to [choose the batch size](../docs/INGESTION.md#size-the-remaining-batches).
Combine more accounts only if drafts are accurate and measured input and
output leave room. Allow for longer passages and multiple voyages per account.
Report usage, chosen size and projected cost. If targets remain, run
`prepare SOURCE/RUN --remaining --size N` and repeat 3.1–3.5 from batch 2
using summaries only.

### 3.1 Select the next batch

Use `progress` to find unfinished work. Give the interpreter relevant
transcription notes, [scope](../docs/DATA.md#scope) and any questions about
continuations, missing passages or overlapping accounts.

### 3.2 Send the batch

[Preview and send](../docs/INGESTION.md#batch) the cited excerpts and
guidance by file. The [narrative worker](interpret_narrative.md) returns a
decision for every target section, including those yielding no voyages.

### 3.3 Review the summary

Check counts, exceptions and general issues. Pass applicable guidance to
later batches. Supply missing evidence and specific corrections to the same
session by file. Require a complete revised reply. Keep raw records on disk.

### 3.4 Reconcile duplicates

Check flagged matches by citation, ship, commander, dates and route.
Account for spelling variants, retellings, fleet overlap and translations.
Resolve each flag as a new passage, support for another record or a hold
pending evidence.

### 3.5 Import and verify

[Accept](../docs/INGESTION.md#accept) reviewed results. Check import counts
and the CLI's verification result for `ingest.sqlite` before continuing.

## 4. Verify coverage and report

Check for gaps, unlinked evidence and duplicate coverage. Count documents
separately from voyages. Update the [completion log](../docs/INGESTION.md#completion-log)
and report totals, material uncertainty and estimated cost.
Separate holds from unfinished work.
