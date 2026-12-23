# Hakluyt

Hakluyt catalogues documented voyages by water of any date, purpose or
distance, from local river crossings to ocean expeditions. The
[collection log](docs/LOGS.md) covers Hakluyt's *Principal Navigations*,
vols. I–XVI, and Dutch-Asiatic Shipping.

See [scope and next sources](docs/DATA.md) and the [voyages table](docs/SCHEMA.md).

## Workflows

**Ingestion** adds source evidence to SQLite. **Map extraction** reads
SQLite and builds DuckDB and Parquet files for the map and timeline.
Give Codex the coordinator prompt. For place research, the coordinator
chooses targets and delegates to subagents on your Codex plan.

| Task | Coordinator prompt | Worker prompt |
| --- | --- | --- |
| Ingest narratives | [ingest_unstructured.md](prompts/ingest_unstructured.md) | [interpret_narrative.md](prompts/interpret_narrative.md) |
| Ingest structured records | [ingest_structured.md](prompts/ingest_structured.md) | [interpret_structured.md](prompts/interpret_structured.md) |
| Extract map and timeline data | [extract_coordinator.md](prompts/extract_coordinator.md) | [extract_worker.md](prompts/extract_worker.md) |
| Research missing places | [gazetteer_coordinator.md](prompts/gazetteer_coordinator.md) | [Subagent brief](prompts/gazetteer_coordinator.md#subagent-brief) |
| Run paid gazetteer batches | [gazetteer_api_coordinator.md](prompts/gazetteer_api_coordinator.md) | [Identify](prompts/gazetteer_identify.md), [select](prompts/gazetteer_select.md), [audit](prompts/gazetteer_audit.md) |

The [offline build](docs/EXTRACTION.md#offline-build) generates
`build/hakluyt/` from the Hakluyt catalogue, reviewed extraction,
[date readings](docs/EXTRACTION.md#date-readings) and live gazetteer.
The catalogue holds the corrected dates and citations. Edit
[call aliases](docs/GAZETTEER.md#draft-decisions) to update the map.

## CLI

Run from the repository with Python 3.10+ and SQLite. The shell commands
need no extra packages. Use `python -m hakluyt --help` for options.

```sh
python -m hakluyt init
python -m hakluyt search route:Lisbon --limit 10
python -m hakluyt search 'flag:?' --count
python -m hakluyt --db data/das.sqlite search '#553' --json
```

`init` creates missing directories and tables and preserves existing rows.
The CLI and Python API default to `data/hakluyt.sqlite` relative to the
current directory. For Dutch-Asiatic Shipping, put `--db data/das.sqlite`
before the command. For example, `python -m hakluyt --db data/das.sqlite get 553`.
Git ignores both catalogues. [Back them up manually](#back-up-the-catalogue)
after adding sources.

### One-off searches

`search` and `explore` use the same queries. Quote `#` and `?` in the shell.

| Query | Matches |
| --- | --- |
| `Drake` | Text anywhere, ignoring case and preserving accents |
| `'#553'` | Exact catalogue ID |
| `route:Goa` | Text in a [field](docs/SCHEMA.md) |
| `flag:` | Recorded flag or allegiance |
| `'flag:?'` | Missing flag or allegiance |

`search` lists IDs and titles in a terminal and returns full JSON records
when piped or redirected. Force either with `--brief` or `--json`.
Results follow ID order, 20 per page by default. Use `--limit` and `--offset`
to paginate or `--count` for the total across all pages.

Use `--literal` to search for text like `'#553'` verbatim. A repeated
`--field` searches for literal text in any of the named fields.

### Create and edit

Try a fictional voyage in a fresh database. Its first ID will be 1.

```sh
db="$(mktemp -d)/example.sqlite"
python -m hakluyt --db "$db" init
python -m hakluyt --db "$db" create <<'JSON'
{
  "title": "Example trading voyage, c. 1610",
  "start_date": "c. 1610",
  "route": "Lisbon\nGoa\nLisbon",
  "references": "Fictional example."
}
JSON
echo '{"end_date":"1612"}' | python -m hakluyt --db "$db" set 1
python -m hakluyt --db "$db" get 1
```

- `create` and `set` read one JSON object from stdin or `--file PATH`. Use
  strings even for dates and counts. New rows need `title` and `references`.
  `record_scope` defaults to `vessel` and also accepts `fleet`.
- `create` assigns the ID. `set ID` patches supplied fields or creates a missing
  ID. A supplied `id` must match. Blank strings or `null` clear optional fields.

These commands return a JSON object on stdout. Runtime errors return JSON
on stderr and exit 1. Usage errors exit 2.

### Terminal explorer

Install [Textual](https://textual.textualize.io/) in the project environment
and browse either catalogue read-only.

```sh
python -m pip install -e '.[explore]'
voyages explore
voyages --db data/das.sqlite explore '#553'
```

Press `/` to search, then Enter to browse matches. Use ↑/↓ to move, `r` for
a random match and Enter to read the full record. Esc returns to the list
or clears a search. Press `d` to switch between Hakluyt and DAS with the
same search, or `q` to quit.

The explorer loads the selected catalogue into memory when you open it or
switch databases.

## Python API

```python
from hakluyt import VoyageDB

VoyageDB.initialize()
with VoyageDB() as db:
    matches = db.search("lisbon", fields=["route"], limit=10)
    record = db.get(1)  # None if absent
```

Pass a path to both calls for another database. Each `db.create(row)` or
`db.set(id, changes)` commits atomically. Invalid values raise `ValueError`.

## Ingest a source

Choose the [ingestion workflow](#workflows). Specify the source, coverage,
whether to resume and any spending limits.

Use [`prepare`, `batch`, `accept` and `progress`](docs/INGESTION.md#prepare)
with `python -m hakluyt.ingest`. Python maps clear fields. Each batch gets
a fresh interpreter session covering every entry. Codex reads the pilot
directly, [sizes the remaining batches](docs/INGESTION.md#size-the-remaining-batches)
using token usage and draft quality, then sees only summaries.

See [text preparation](docs/SOURCES.md) and
[source backups](docs/INGESTION.md#source-instructions-and-backups).

Optional installation with `python -m pip install -e .` in a virtual environment
adds `voyages`, `voyage-sources`, `voyage-ingest`, `voyage-extract`,
`voyage-gazetteer` and `voyage-agents`.

## Back up the catalogue

You handle backups yourself. Codex only runs them on explicit request.
To back up the catalogue manually, run this from the repository root.

```sh
python3 scripts/backup.py backup
```

This sends an encrypted snapshot of all of `data/` and `sources/` to
Backblaze B2, including both catalogues, extraction records and the
gazetteer. The script checks every staged `.sqlite` file and keeps all
snapshots. Allow temporary space for both directories.
See [setup and recovery](docs/INGESTION.md#offsite-backups).
