# Running conversational ingestion

The native conversation coordinates file access, assignments, review, and SQLite
writes. Small API conversations receive only the evidence they need. This keeps
workers independent of the coordinator's growing chat and gives us explicit
`prompt_cache_key` values and returned usage. Everything below uses Python's
standard library. No queue, service, or additional database is required.

The reusable handoff is [ingest.md](/home/doug/mlai/hackluyt/prompts/ingest.md).
Supply the source, selected coverage, run mode, and any source-specific rules in
the launch message. The examples below use Hakluyt; use explicit paths and
citations for other sources rather than relying on the helper's defaults.
Run commands from the repository root. Installed aliases are `voyage-ingest` and
`voyage-agents`; `python -m` works without installation.

## Local source preparation

```sh
python -m hackluyt.ingest doctor
python -m hackluyt.ingest init
python -m hackluyt.ingest list --section XXVIII --section XXIX --section XXX
python -m hackluyt.ingest headings --from-line 2000 --limit 10
python -m hackluyt.ingest status
```

`init` seeds `sources/hakluyt/accounts.json` from the 76 contents entries and
preserves an existing inventory. It does **not** verify account boundaries or
classify them. `headings` suggests locations; use `hackluyt.sources search/read`
to verify them. Its heuristic can miss headings and suggest ordinary paragraphs.
Both `list` and `headings` return bounded results.

After reading an account, `mark SECTION --lines FIRST-LAST --decision include
--status located` records verified inclusive line bounds. Decisions are `pending`,
`include`, `support`, `exclude`, or `uncertain`. Progress is `pending`, `located`,
`drafted`, `reviewed`, or `done`. `--notes` replaces the account's note; exclusions
require a reason. `--voyage-id ID`, repeated as needed, replaces its linked ID
list. A completed included account requires IDs. The coordinator alone edits
this work log; it can add a plainly named entry for material absent from contents.

```sh
# These sections need verified bounds before a packet can be made.
python -m hackluyt.ingest packet XXVIII XXIX -o sources/hakluyt/candidates/barbary-packet.md
python -m hackluyt.ingest check sources/hakluyt/candidates/barbary-v1.json
```

`packet` combines selected spans in source order, avoids duplicate lines, and
includes each account's citation and line bounds. The default ceiling is 40,000
characters for the complete packet; oversize packets fail instead of truncating.
`check` checks JSON, field names, string/null types, required title/references,
scope, and explicit IDs. It does not verify evidence or detect historical duplicates.
Neither command writes voyage records.

For another source, supply `--accounts PATH` before the command. `init --source
PATH --reference TEXT --contents-heading TEXT` works for the same Roman-numbered
contents convention. Other source structures need a small source-specific
inventory step or a hand-edited list, not a new general parser. The API runner
and candidate checks are source-independent.

## API setup and permissions

Set `OPENAI_API_KEY` in the environment inherited by the coordinating process,
using your normal credential setup. Do not put it in a prompt, source file,
session JSON, or Git. API usage is billed separately from a ChatGPT subscription.
Optional `OPENAI_PROJECT_ID` and `OPENAI_ORG_ID` select API billing context.
See the [OpenAI quickstart](https://developers.openai.com/api/docs/quickstart).

```sh
python -m hackluyt.agents doctor
```

This reports **presence only**, never the credential. It makes no network call
and does not establish authentication, credits, model access, or network access.
The coordinating conversation needs Python execution, workspace read/write, and
HTTPS access to `api.openai.com:443`. Follow the host's normal network approval
process if required; do not disable its sandbox or change global permissions.
Native sub-agent tools and a separately authenticated Codex CLI are unnecessary
for API workers. Workers have no tools, credentials, shell, or direct DB access.
The runner sends the supplied public source excerpts to the API.

## Create, continue, inspect, export

Choose a model explicitly. The following starting configuration uses
[GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol), with medium
reasoning and Standard service. The runner uses GPT-5.6+ cache/reasoning settings;
it is not a compatibility wrapper for older models or other API providers.
Account availability is only established by a successful real call.

```sh
python -m hackluyt.agents init data/agent-sessions/barbary-extract.json \
  --model gpt-6.2-sol --cache-key hackluyt:extract:v1 \
  --instructions prompts/extract.md --instructions docs/SCHEMA.md

python -m hackluyt.agents turn data/agent-sessions/barbary-extract.json \
  --prompt sources/hakluyt/candidates/barbary-packet.md --dry-run

# Paid request: omit --dry-run only when ready to run extraction.
python -m hackluyt.agents turn data/agent-sessions/barbary-extract.json \
  --prompt sources/hakluyt/candidates/barbary-packet.md

python -m hackluyt.agents reply data/agent-sessions/barbary-extract.json \
  -o sources/hakluyt/candidates/barbary-v1.json
python -m hackluyt.agents status data/agent-sessions/barbary-extract.json
```

A follow-up is another `turn` on **the same session file**, supplying only the new
question, correction, or missing excerpt. Do not resend the first packet. `init`
copies instruction files once and fixes model, key, reasoning, cache options, and
limits. Editing those files afterward does not alter existing conversations.
Use another session for a new group or deliberately changed configuration.

Create reviewer sessions the same way, using `prompts/review.md`, `docs/SCHEMA.md`,
and key `hackluyt:review:v1`. Give a reviewer the cited excerpt and candidate array
in a separate prompt, explicitly asking for the review format. Workers cannot
open filenames mentioned in a prompt. Export reviewer JSON to a separate file;
send its findings back to the original extraction session for corrections.

The session file contains instructions, prompts, complete API responses, and
timings. Responses are requested with `store:false`; continuation replays local
history, including encrypted reasoning items. The service's other data policies
still apply. Preserve the session file to resume; it contains no API key and is
ignored by Git under `data/agent-sessions/`. See [reasoning state preservation](https://developers.openai.com/api/docs/guides/reasoning#preserve-reasoning-without-stored-responses).

`turn` prints a compact usage summary, not the generated records. `reply` exports
the last completed text response and refuses to overwrite an existing file.
Use a new revision filename after corrections. An incomplete or refused response
is saved for inspection and returns failure; it cannot be exported as a completed
draft. No model response is automatically imported. Use `ingest check`, evidence
review, and duplicate reconciliation before the existing DB `create`/`set` calls.

## Cache behavior and context limits

Keep the key stable across related requests: `hackluyt:extract:v1` and
`hackluyt:review:v1` are the initial groups. A new key per turn would defeat that
grouping. Different session files with the same key still have separate histories.
The key is not conversation storage or a guarantee of a cache hit. On GPT-5.6+
it separates cache accounting; earlier models also use it for routing affinity.
Unchanged prefixes and compatible request settings remain essential.

The runner puts fixed instructions/schema first, marks their boundary explicitly,
keeps implicit caching enabled for the growing conversation, and uses a 30-minute
cache lifetime. Set `init --cache-ttl 12h` only for planned longer reuse; writes
cost more. It preserves messages and reasoning settings instead of rewriting
history. See the [current caching guide](https://developers.openai.com/api/docs/guides/prompt-caching).

`status` reports cumulative input, cached input, cache-write, and output tokens;
the last response includes raw usage, including write lifetime breakdowns when
returned. Missing usage is null, not an asserted zero. Check a substantive pilot
follow-up for cache hits before scaling. A short prefix, expiry, changed settings,
or a first request can legitimately produce zero cached tokens. Do not pad prompts
or make purposeless paid calls to obtain hits. Use actual usage and
[current prices](https://developers.openai.com/api/docs/pricing) to assess cost;
cache writes, reads, and ordinary input are separate billing categories.

Defaults are 60,000 characters per new prompt, 160,000 serialized input characters
including accumulated history, and 8,192 maximum output tokens including reasoning.
These character guards are not token counts or dollar budgets; encrypted reasoning
can also consume their allowance. Adjust them explicitly at initialization if the
pilot warrants it. There is no silent truncation or automatic compaction. Finish
related work, save conclusions with citations, and start a fresh bounded group
before history becomes unwieldy. Keep one or two extractors and one reviewer
active, with a single coordinator writing shared progress and SQLite.

## Failures and resumption

There are no automatic network retries. A timeout or interruption may occur after
a billable request reached the service; inspect API usage before retrying. HTTP
errors report status without echoing potentially sensitive error bodies. Saved
responses and usage are available locally; a response lost in transit cannot be
recovered by this stateless runner. The previous completed history remains intact.

A lock file containing the process ID prevents simultaneous turns on one session.
Distinct session files can run concurrently. An abruptly killed process can leave
a lock; confirm that its process has stopped before removing that file. Writes
replace session files atomically. `init` refuses an existing session, and `turn`
never changes its saved model/key. Runtime errors use JSON stderr and exit 1;
an incomplete API response returns its saved usage/error on stdout and exits 1.
Argument errors exit 2; keyboard interrupts exit 130.

On catalogue resumption, check linked IDs and search source references before
creating rows. A stop can happen between a successful DB write and updating the
account list. Never replay a batch of creates blindly. Existing `set` patches
only supplied fields: retain earlier references and unrelated evidence explicitly.
