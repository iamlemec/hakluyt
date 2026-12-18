# Ingestion tools

Run `python -m hakluyt.ingest` (or `voyage-ingest`) from the repository root.
Use the [structured](../prompts/ingest_structured.md) or
[narrative](../prompts/ingest_unstructured.md) instructions.

Apply the [same scope](DATA.md#scope) to every source. Use the full assigned
material unless the user sets a narrower selection. When resuming earlier work,
check old guidance for superseded filters. Keep completed decisions as history.

## Roles

- **Coordinator** — the Codex conversation that sets scope, checks the pilot,
  reviews summaries and runs the CLI.
- **Interpreter** — the paid API worker that checks every assigned entry.
  It [checks structured records](../prompts/interpret_structured.md) or
  [drafts voyages from narratives](../prompts/interpret_narrative.md) using only supplied text.

## Batch context

One **batch** has one packet, one fresh interpreter session and one import
checkpoint. Python maps straightforward fields first. Even an unchanged
record must appear in the interpreter's reply. There is no second review call.

Read the source and full results directly for the pilot only. Afterward use
the CLI summaries. Keep packets, replies, evidence and full records on disk.
Pass only relevant guidance to later batches. Resolve specific issues in the
original session or hold the entry.

## Prepare

Save the [assignment](#source-instructions-and-backups) and initialize the
catalogue with `python -m hakluyt init`. Choose a fresh `SOURCE/RUN`. Put
representative entries first in the working selection. Supply the full
assignment. **Only batch 1 is built.** Use one of these commands.

```sh
python -m hakluyt.ingest prepare book/run1 --narrative sources/book/accounts.json
python -m hakluyt.ingest prepare trade/run1 --structured selection.csv --map map.json
python -m hakluyt.ingest prepare trade/run2 --structured mapped.json
```

- **Narrative.** Supply a working [account inventory](#account-inventory).
  All unfinished sections need line bounds. The CLI includes cited text
  directly and updates decisions and IDs in this file on acceptance.
- **Column map.** For one passage per CSV, TSV or JSON row, give the locator
  column, a shared reference and catalogue fields to copy. Python keeps the
  original values for interpretation and appends the locator to the citation.

```json
{"locator":"No","reference":"Author, edition (year)","fields":{"title":"Voyage","ship_name":"Ship","master":"Master"}}
```

- **Custom mapping.** For joins, spreadsheets or special conversions, supply a
  JSON array. Each item needs a unique string `source_locator`, exact evidence
  in `source` and a `mapped` object with `references`. Include routine entries.

`--size` limits pilot entries (default 10 structured or 1 narrative).
`--max-chars` limits the packet (default 40,000). Oversized entries fail
without truncation. Split long accounts at episode boundaries. New runs use
`data/hakluyt.sqlite` by default. Use `--db PATH` on the initial `prepare`
to select another catalogue. Existing runs keep their recorded database path.
Use a separate source name and temporary database for experiments.

## Batch

Set `OPENAI_API_KEY` in the environment. `python -m hakluyt.agents doctor`
checks its presence only. API calls require model access and HTTPS to
`api.openai.com`. Keep credentials out of files.

```sh
python -m hakluyt.ingest batch trade/run1 1 --guidance rules.md
python -m hakluyt.ingest batch trade/run1 1 --guidance rules.md --send
```

The first command previews size and settings offline. **Only `--send` makes
the initial paid call.** Omit `--guidance` if unnecessary. Keep this file
short. The CLI supplies the worker instructions and schema. Defaults are
`--model gpt-6.2-sol`, Standard service, medium reasoning, a 30-minute cache
and `--max-output-tokens 8192`, including reasoning.

The CLI checks coverage, evidence keys, row links and schema. It prints
counts, short patches, exceptions, possible duplicates, general issues and
usage. Lists show up to ten items. Files under
`sources/SOURCE/candidates/RUN/N/` include `packet.json`, `rows.json`,
`decisions.json`, `matches.json` and `summary.json`. Full replies stay in
`data/agent-sessions/SOURCE/RUN/N.json`.

### Corrections

Rerunning `batch` uses the saved reply. For a specific correction send only
new guidance or evidence and request a complete revised object. This paid
follow-up resends the batch's history. Recheck the result locally.

```sh
python -m hakluyt.agents turn data/agent-sessions/trade/run1/1.json --prompt correction.md
python -m hakluyt.ingest batch trade/run1 1
```

## Accept

```sh
python -m hakluyt.ingest accept trade/run1 1
python -m hakluyt.ingest progress trade/run1
```

Review flags before importing. The CLI screens for matching titles, citations,
ship and departure year, or date, route and commander. These are leads.
Resolve flagged drafts and unlinked supporting evidence with
`accept ... --resolve choices.json`. Keys are
one-based draft numbers in `rows.json`. Unflagged drafts default to new.

```json
{"1":"new","2":{"id":17},"3":{"same_as":1},"4":{"hold":"Uncertain departure"}}
```

`id` links to an existing voyage. `same_as` links to an earlier accepted draft.
Both fill empty fields and add citations, preserving existing values. Each
accepted voyage gains the `SOURCE` name in `source_dirs` once. Excluded
and held entries stay outside the catalogue. The CLI writes accepted rows
together and saves decisions, linked IDs and backup status in `accepted.json`.

Use `progress` to find the next unfinished batch and cumulative usage.
If interrupted during import, rerun `accept` without new choices. It checks
the saved IDs and completes outstanding work without repeating creates.

## Size the remaining batches

After accepting batch 1, check `progress`. Skip this step if `unprepared`
is zero. Otherwise review the pilot's first-call input and output, largest
reply (including reasoning), follow-ups and draft quality.

`pilot.estimated_size` projects how many similar entries fit the packet
limit and 75% of the output limit, using measured characters and peak output
per entry. It is a starting point. Choose the largest size that preserves
accuracy. Reduce it for omissions, repeated corrections or variable lengths.
If usage is missing, keep the pilot size or go smaller.

```sh
python -m hakluyt.ingest prepare trade/run1 --remaining --size 18
```

Replace 18 with your choice. This rereads the original input paths, checks
the remaining locators and order, and builds batches 2 onward. The pilot
stays intact. The packet limit carries over unless you pass `--max-chars`.

## Source instructions and backups

Before processing, record input paths, citation, selection, prior coverage,
clean/resume choice, source rules and model, cost, call and concurrency limits
in `sources/SOURCE/prompt.md`. Append dated amendments. Separate user requests
from implementation choices and label retrospective summaries.

The user handles backups. Agents follow the [project rules](../AGENTS.md#catalogue-voyages).

After each acceptance the CLI automatically refreshes `sources/SOURCE/ingest.sqlite`.
It combines prior backup IDs with newly accepted and supported IDs, copies
their current full catalogue rows and compares every ID and value before
replacing the backup. Keep the prior backup intact between runs. These files
are local and Git-ignored.

**Recovery.** Restore full rows by ID to a fresh temporary catalogue in refresh
order, newest last. Inspect before replacing a damaged catalogue. Changes since
the last refresh need separate recovery. For a whole live database copy use
`sqlite3.Connection.backup()` to include committed WAL changes.

For a catalogue predating `source_dirs`, run `python -m hakluyt init` to add
the column. Then run `python -m hakluyt.ingest link-sources SOURCE [SOURCE ...]`
with the names of the matching source directories. This adds links by voyage ID
and refreshes the listed backups from the catalogue. Use only backups belonging
to that catalogue.

### Offsite backups

The [manual backup command](../README.md#back-up-the-catalogue) uses
[restic](https://restic.readthedocs.io/en/stable/030_preparing_a_new_repo.html#backblaze-b2)
over the B2 S3-compatible API. The repository is under `hakluyt/` in the bucket.

Each new snapshot includes both `data/` and `sources/` recursively.
The script uses SQLite to copy `data/hakluyt.sqlite` and any other
`.sqlite` file with a journal, WAL or shared-memory file. Committed changes
go into the database copy and the temporary files stay behind. Other files
keep their original contents. The script checks every staged `.sqlite` file
and stops before upload if it detects a lock or a change during staging.
The [generated map](EXTRACTION.md#offline-build) lives outside these directories.

**Setup.** Install restic. Run `python3 scripts/backup.py configure BUCKET`
with your private bucket name. Enter its S3 endpoint, a bucket-specific
read/write key ID and application key, and a separate restic password.
The script stores these in `~/.config/hakluyt/backup.json` (mode 600).
Save the restic password in a password manager. You can replace the B2 key
if you lose it. You still need the restic password to decrypt the backup.
Run `python3 scripts/backup.py init` once for a new repository only.

**Browse.** List snapshots, the contents of two directories, or the whole
file tree without restoring it. Replace `latest` with any snapshot ID.

```sh
python3 scripts/backup.py snapshots
python3 scripts/backup.py ls latest /sources /data
python3 scripts/backup.py ls latest | less
```

Use `cat` with a file path from `ls` to stream its contents to standard
output. A directory path produces a tar archive.

```sh
python3 scripts/backup.py cat latest /data/gazetteer/places.csv | less
```

**Recovery.** On a replacement machine, configure the same bucket and password
and skip `init`. Restore to an empty directory. Substitute a snapshot ID for
`latest` to recover an earlier version.

```sh
target="$(mktemp -d)"
python3 scripts/backup.py restore latest --verify --target "$target"
sqlite3 -readonly "$target/data/hakluyt.sqlite" 'PRAGMA integrity_check; SELECT count(*) FROM voyages;'
echo "$target"
```

Inspect the restored `data/` and `sources/` before replacing any working files.
The temporary paths in the snapshot listing refer to staging directories.

## Account inventory

Use `python -m hakluyt.ingest --accounts INVENTORY COMMAND` (`voyage-ingest`).
Defaults point to Hakluyt XI. Supply your own paths. These commands never
write voyages.

| Command | Use |
| --- | --- |
| `doctor --source TEXT --db DATABASE` | Check text, schema and writable directories locally |
| `init --source TEXT --reference CITATION --contents-heading HEADING` | Seed from Roman-numbered contents, preserving existing inventory |
| `headings --source TEXT --from-line N` | Suggest headings for inspection |
| `list --limit N --offset N`, `list --section ID`, `status` | Inspect entries or progress |
| `mark SECTION --lines A-B --decision include --status located` | Save inclusive bounds and progress |
| `packet SECTION ... -o FILE` | Combine excerpts and citations in a new file |
| `check FILE` | Validate candidate JSON array fields, types, required values and IDs |

Inventory JSON has a relative `source` path, `reference` and `accounts` array.
Each entry holds a unique `section`, `title`, `start_line`, `end_line`, `notes`,
`voyage_ids` and two progress fields.

- `decision` — pending, include, support, exclude or uncertain.
- `status` — pending, located, drafted, reviewed or done.

`mark --notes` replaces notes. Repeat `--voyage-id` to replace the full ID list.
Exclusions need reasons and completed inclusions need IDs.

## Failures and costs

Check call and spending limits before each request, including work in flight.
After the pilot, run at most two interpreter sessions concurrently. Never
overlap turns in a session. Accept batches one at a time.
The CLI reports tokens. The coordinator enforces budgets. Estimate cost
from pilot usage per entry and remaining entries. Allow for corrections
separately. Update the forecast using actual usage at the chosen batch size.

Use [dated prices](https://developers.openai.com/api/docs/pricing) for ordinary
input, cached reads, writes by lifetime and output. Subtract reads and writes
from total input to get ordinary input. Reasoning is included in output.
[Cache keys](https://developers.openai.com/api/docs/guides/prompt-caching)
do not guarantee hits.

A lost response may still cost money. Check API usage before retrying an
empty session with `batch ... --retry --send`. Report unknown charges separately.
Never replay completed calls. Clear a stale lock only after its process stops.

## Completion log

Update the [overview and run entry](LOGS.md). Preserve prior results. Record
date, citation, coverage, decisions, added and updated IDs and counts,
exclusions, holds, the CLI's verification result and working-file links including
`prompt.md` and `ingest.sqlite`. Include actual usage, model, tier, pricing
date, estimated cost and exclusions. Keep detailed decisions in source files.
