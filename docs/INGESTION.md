# Ingestion tools

Launch a run with [ingest_unstructured.md](../prompts/ingest_unstructured.md) for
narrative sources or [ingest_structured.md](../prompts/ingest_structured.md) for
tabular datasets and exports. Supply the source, coverage, clean/resume choice,
and source-specific rules. These prompts define extraction or mapping, review,
reconciliation, backups, and logging. Each workflow uses one paid worker role:
an extractor for unstructured text or an interpreter for structured records.
The coordinating conversation checks results before import; neither workflow
adds a separate independent-reviewer call. This page covers the CLI;
[SOURCES.md](SOURCES.md) covers text preparation and [SCHEMA.md](SCHEMA.md)
defines records.

For the structured Dutch-Asiatic Shipping export, follow the
[DAS CSV ingestion plan](../sources/das/INGESTION.md), including category consolidation,
field mapping, LLM interpretation, and coordinator checks. Structured ingestion
uses no separate independent-reviewer API call. The coordinator checks proposed
changes, resolves concrete issues with the interpreter as needed, and imports
accepted rows with the usual database checks and source backups.

Run from the repository root. Python uses only the standard library. Installed
aliases are `voyage-ingest` and `voyage-agents`; `python -m` needs no installation.

## Source instructions and backups

Every source ingestion keeps these two files under its `sources/SOURCE/` directory:

- `prompt.md`: the source-specific assignment, input paths and citation, selected
  coverage, interpretation/mapping rules, run mode and any model/cost limits.
  Save it before processing. Preserve earlier instructions and append dated
  amendments when the assignment changes; current launch instructions take
  precedence. Do not record credentials. Label reconstructed historical
  instructions as a retrospective summary, not the original launch text.
- `ingest.sqlite`: only the source's accepted catalogue rows, using the existing
  `voyages` schema and actual catalogue IDs. Include new rows and existing rows
  enriched or supported by this source. Save their complete reconciled catalogue
  values, including retained evidence from earlier sources, rather than trying to
  split a voyage into source-specific fields. It is not a full catalogue snapshot.

After an accepted import batch, use the source's recorded voyage IDs to refresh
the backup. Include previously accepted IDs from this source as well as the new
batch; do not replace the backup with just the latest batch or select membership
by a loose ship-name/reference substring search. Refresh all included rows from
the current catalogue, so older copies in this source backup do not undo later
enrichment by other sources. Do not renumber rows or insert them with `create`.

A short Python operation using `VoyageDB.initialize` and `set(id, full_row)` is
sufficient. Build the refreshed backup at a temporary sibling path, compare its
IDs and row values with the selected catalogue rows, close it, then replace the
source's `ingest.sqlite`. Keep the previous backup intact until the replacement
is verified. No new schema, backup service, or general-purpose export framework
is needed. Record coverage, row count, refresh time and status in the source log;
link the backup and note its refresh in `docs/LOGS.md` at completion.

Catalogue writes and the backup are separate operations. If interrupted between
them, reconcile saved catalogue IDs and finish the backup before declaring the
batch complete; do not replay creates to fill a backup gap. A clean extraction
run does not authorize resetting either database or discarding prior accepted
rows. Explicitly resolve any removal or replacement of earlier accepted work.

Use the existing SQLite/Python tools. If copying a whole live database, use
`sqlite3.Connection.backup()` rather than a bare filesystem copy, which can miss
committed data in a WAL file. A whole-database copy is suitable for the initial
Hakluyt backup because the catalogue then contained only that source.

For a future recovery, build a fresh temporary catalogue and restore full rows
with their saved IDs, applying source backups in recorded refresh order so the
latest saved version wins where IDs overlap. Inspect that result before replacing
a damaged catalogue. Do not concatenate exports with newly allocated IDs or
restore an old source snapshot over a healthy catalogue. These backups preserve
the accepted source collections; catalogue edits made after their last refresh
are not captured automatically.

The user-created `sources/hakluyt/ingest.sqlite` contains the 133 Hakluyt records,
IDs 1–133. Its voyage rows were verified on 11 December 2026 to match the current
catalogue exactly. Sources are local under the existing `sources/` Git ignore
rule; this backup convention does not upload them or provide off-machine storage.

## Account inventory

Use `python -m hakluyt.ingest --accounts INVENTORY COMMAND`, replacing placeholders
with the selected source's paths. **Defaults refer to Hakluyt**; pass `--source`
where supported and an explicit inventory when working on another collection.

| Command | Purpose |
| --- | --- |
| `doctor --source TEXT --db DATABASE` | Check local text, database schema, and writable directories; no API probe. |
| `init --source TEXT --reference CITATION --contents-heading HEADING` | Seed a work log from compatible Roman-numbered contents; preserve an existing inventory. Other formats need a small source-specific inventory step. |
| `headings --source TEXT --from-line N --limit N` | Suggest body headings; verify their boundaries by reading the source. |
| `list --limit N --offset N` / `status` | Read a bounded inventory page or summarize progress. `list --section ID` selects entries. |
| `mark SECTION --lines A-B --decision include --status located` | Patch an entry with verified inclusive line bounds and progress. |
| `packet SECTION ... -o FILE` | Combine located spans and citations into a bounded extraction prompt. |
| `check FILE` | Check a candidate JSON array's fields/types, required values, scope, and IDs; no evidence review or import. |

The inventory stores `source` relative to its own directory, a `reference`, and an
`accounts` array. Entries use `section`, `title`, `start_line`, `end_line`,
`decision`, `status`, `voyage_ids`, and `notes`.

Decisions: `pending`, `include`, `support`, `exclude`, `uncertain`.
Statuses: `pending`, `located`, `drafted`, `reviewed`, `done`.
`mark --notes TEXT` replaces the note; repeated `--voyage-id ID` replaces linked
IDs. Exclusions need a reason; a completed included entry needs voyage IDs.
`packet` refuses existing output and oversized selections (40,000 characters by
default, adjustable with `--max-chars`). These commands never write voyage rows.

## API access

Set `OPENAI_API_KEY` in the coordinating process's environment. Optional
`OPENAI_PROJECT_ID` and `OPENAI_ORG_ID` select billing context. Keep credentials
out of prompts, files, and Git. API usage is billed separately from a ChatGPT
subscription. [OpenAI quickstart](https://developers.openai.com/api/docs/quickstart).

`python -m hakluyt.agents doctor` checks credential presence only. Real calls
need authentication, model access, and HTTPS to `api.openai.com:443`; use the
host's normal network approval mechanism when necessary. Workers receive text
and have no tools or direct database access.

## Persistent conversations

These example paths are placeholders for one source group. Choose a supported
model explicitly; the runner uses GPT-5.6+ cache/reasoning settings and Standard
service.

```sh
python -m hakluyt.agents init data/agent-sessions/example/group-extract.json \
  --model gpt-6.2-sol --cache-key hakluyt:extract:v1 \
  --instructions prompts/extract.md --instructions docs/SCHEMA.md

python -m hakluyt.agents turn data/agent-sessions/example/group-extract.json \
  --prompt sources/example/candidates/group-packet.md --dry-run

# Omit --dry-run to make one paid call.
python -m hakluyt.agents reply data/agent-sessions/example/group-extract.json \
  -o sources/example/candidates/group-v1.json
python -m hakluyt.agents status data/agent-sessions/example/group-extract.json
```

Only `turn` without `--dry-run` calls the API. Continue the same session with a
new prompt file containing only the follow-up. The coordinator checks returned
rows or changes against the source and sends concrete corrections to the same
extractor or interpreter session. Neither ingestion workflow creates separate
reviewer sessions or requires reviewer output files for acceptance.

`init` fixes the model, instruction text, key, and settings; it refuses an existing
session. Keep those saved values when resuming, including sessions created before
the project spelling correction. Later edits to instruction files do not change that session. The JSON
file saves prompts, complete responses, and timings. With `store:false`, the
runner replays this local history, including encrypted reasoning. Sessions under
`data/agent-sessions/` are Git-ignored; preserve them for resumption.

`turn` prints usage rather than candidate rows. `reply` exports completed text
without overwriting an existing file. Incomplete/refused responses remain saved
but return failure and cannot be exported as completed drafts. Import reviewed
rows through the [database CLI/API](../README.md#cli).

## Cache behavior and context limits

Keep workflow keys and message prefixes stable; a key does not store history or
guarantee a hit. The runner marks the fixed instruction/schema boundary and uses
implicit caching for growing history. The default lifetime is 30 minutes;
`init --cache-ttl 12h` increases it at a higher write rate.
[Cache documentation](https://developers.openai.com/api/docs/guides/prompt-caching).

`status` reports cumulative input, cached reads, cache writes, and output, plus
raw usage and timing for the last response. Missing usage is null. Inspect useful
follow-ups to assess reuse; do not pad prompts or run cache-only probes. Apply
[current rates](https://developers.openai.com/api/docs/pricing) separately to
ordinary input, cached reads, cache writes by lifetime, and output.

| Initialization option | Default |
| --- | ---: |
| `--max-prompt-chars` | 60,000 per new prompt |
| `--max-input-chars` | 160,000 serialized input characters, including history |
| `--max-output-tokens` | 8,192, including reasoning |

Character limits are not token or dollar budgets; encrypted reasoning also takes
space. Oversized input fails without truncation. Save cited conclusions and start
a fresh bounded group before history becomes unwieldy.

## Failures and resumption

There are no automatic retries. A timeout or interruption may follow a billable
request; inspect saved status and API usage before retrying. A response lost in
transit cannot be recovered by this stateless runner. Completed history remains
intact. HTTP errors report status without echoing potentially sensitive bodies.

A PID lock prevents simultaneous turns on one session. Separate sessions can run
concurrently; remove a stale lock only after confirming its process has stopped.
Session writes are atomic. Runtime failures exit 1, argument errors 2, interrupts
130. An incomplete response returns saved usage/error on stdout and exits 1.

Before resuming catalogue writes, check linked IDs and source references: a write
may have succeeded before the work log was updated. Never blindly replay creates;
`set` patches only supplied fields, so retain earlier evidence during updates.
