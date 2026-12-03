# Ingestion tools

Launch a run with [prompts/ingest.md](/home/doug/mlai/hackluyt/prompts/ingest.md),
supplying the source, coverage, clean/resume choice, and source-specific rules.
That prompt defines extraction, review, reconciliation, and logging. This page
covers the CLI; [SOURCES.md](/home/doug/mlai/hackluyt/docs/SOURCES.md) covers text
preparation and [SCHEMA.md](/home/doug/mlai/hackluyt/docs/SCHEMA.md) defines records.

Run from the repository root. Python uses only the standard library. Installed
aliases are `voyage-ingest` and `voyage-agents`; `python -m` needs no installation.

## Account inventory

Use `python -m hackluyt.ingest --accounts INVENTORY COMMAND`, replacing placeholders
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

`python -m hackluyt.agents doctor` checks credential presence only. Real calls
need authentication, model access, and HTTPS to `api.openai.com:443`; use the
host's normal network approval mechanism when necessary. Workers receive text
and have no tools or direct database access.

## Persistent conversations

These example paths are placeholders for one source group. Choose a supported
model explicitly; the runner uses GPT-5.6+ cache/reasoning settings and Standard
service.

```sh
python -m hackluyt.agents init data/agent-sessions/example/group-extract.json \
  --model gpt-6.2-sol --cache-key hackluyt:extract:v1 \
  --instructions prompts/extract.md --instructions docs/SCHEMA.md

python -m hackluyt.agents turn data/agent-sessions/example/group-extract.json \
  --prompt sources/example/candidates/group-packet.md --dry-run

# Omit --dry-run to make one paid call.
python -m hackluyt.agents reply data/agent-sessions/example/group-extract.json \
  -o sources/example/candidates/group-v1.json
python -m hackluyt.agents status data/agent-sessions/example/group-extract.json
```

Only `turn` without `--dry-run` calls the API. Continue the same session with a
new prompt file containing only the follow-up. For reviewers, initialize with
`prompts/review.md`, `docs/SCHEMA.md`, and key `hackluyt:review:v1`.

`init` fixes the model, instruction text, key, and settings; it refuses an existing
session. Later edits to instruction files do not change that session. The JSON
file saves prompts, complete responses, and timings. With `store:false`, the
runner replays this local history, including encrypted reasoning. Sessions under
`data/agent-sessions/` are Git-ignored; preserve them for resumption.

`turn` prints usage rather than candidate rows. `reply` exports completed text
without overwriting an existing file. Incomplete/refused responses remain saved
but return failure and cannot be exported as completed drafts. Import reviewed
rows through the [database CLI/API](/home/doug/mlai/hackluyt/README.md#cli).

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
