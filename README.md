# Hakluyt

Hakluyt catalogues documented voyages by water of any date, purpose or
distance, from local river crossings to ocean expeditions. The
[collection log](docs/LOGS.md) covers Hakluyt's *Principal Navigations*,
vols. I–XVI, and Dutch-Asiatic Shipping.

See [scope and next sources](docs/DATA.md) and the [voyages table](docs/SCHEMA.md).

## CLI

Run from the repository with Python 3.10+ and SQLite. No Python packages
are required. Use `python -m hakluyt --help` for options.

```sh
python -m hakluyt init
python -m hakluyt search Lisbon --field route --limit 10
python -m hakluyt search hakluyt_vol12 --field source_dirs --limit 10
```

`init` creates missing directories and tables and preserves existing rows.
The default database is `data/voyages.sqlite` relative to the current directory.
Git ignores it. [Back it up manually](#back-up-the-catalogue) after adding sources.
Put `--db PATH` before the command
to use another file.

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
- `search` finds literal substrings across all text or any repeated `--field`.
  It ignores case and preserves accents. Results follow ID order, 20 per page
  by default. Use `--limit` and `--offset` to paginate.

Success returns JSON on stdout. Search returns an array, other commands an
object. Runtime errors return JSON on stderr and exit 1. Usage errors exit 2.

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

Ask Codex to run the [narrative](prompts/ingest_unstructured.md) or
[structured](prompts/ingest_structured.md) prompt. Specify the source,
coverage, whether to resume and any spending limits.

Use [`prepare`, `batch`, `accept` and `progress`](docs/INGESTION.md#prepare)
with `python -m hakluyt.ingest`. Python maps clear fields. Each batch gets
a fresh interpreter session covering every entry. Codex reads the pilot
directly, [sizes the remaining batches](docs/INGESTION.md#size-the-remaining-batches)
using token usage and extraction quality, then sees only summaries.

See [text preparation](docs/SOURCES.md) and
[source backups](docs/INGESTION.md#source-instructions-and-backups).

Optional installation with `python -m pip install -e .` in a virtual environment
adds `voyages`, `voyage-sources`, `voyage-ingest` and `voyage-agents`.

## Back up the catalogue

You handle backups yourself. Codex only runs them on explicit request.
To back up the catalogue manually, run this from the repository root.

```sh
python3 scripts/backup.py backup
```

This sends an encrypted snapshot of `sources/`, `data/agent-sessions/` and
a checked SQLite copy of `data/voyages.sqlite` to Backblaze B2. Allow temporary
space for one full copy. The script keeps all snapshots.
See [setup and recovery](docs/INGESTION.md#offsite-backups).
