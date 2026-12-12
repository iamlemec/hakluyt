# Hakluyt

A compact catalogue of Age of Sail voyages. The Python API and CLI use SQLite and the Python standard library, with no runtime dependencies. Python 3.10 or newer is required.

Initial collection work focuses on early long-distance voyages between continents, undertaken to explore routes or reach distant trading destinations. The first source is [Hakluyt's *Principal Navigations*, Volume XI: Africa](sources/hakluyt/README.md), with a [collection ingestion plan](docs/INGESTION.md). Whaling and sealing are deferred; the broader catalogue window remains 1450–1850.

The data plan is in [DATA.md](docs/DATA.md), and the 30-column table is documented in [SCHEMA.md](docs/SCHEMA.md).

## CLI

Run from the repository with `python -m hakluyt`. The default database is `data/voyages.sqlite`, relative to the current directory. To use another file, put `--db PATH` before the command. Read and write commands require an initialized database.

```sh
python -m hakluyt init
python -m hakluyt --db /tmp/example-voyages.sqlite init
```

`init` creates the parent directory and table as needed and preserves existing records. The local database is ignored by Git; back it up separately.

Create a record from a UTF-8 JSON file:

```sh
python -m hakluyt create --file /tmp/voyage.json
```

Or pass JSON through stdin. This is a fictional example, suitable for the temporary database:

```sh
python -m hakluyt --db /tmp/example-voyages.sqlite create <<'JSON'
{
  "title": "Example trading voyage, c. 1610",
  "ship_name": "Example",
  "start_date": "c. 1610",
  "route": "Lisbon\nGoa\nLisbon",
  "references": "Fictional example for demonstrating the CLI."
}
JSON
```

`create` allocates an ID and returns the full record. New records require nonblank `title` and `references`; `record_scope` defaults to `vessel`. Other fields default to null. Use the returned ID for subsequent commands:

```sh
python -m hakluyt --db /tmp/example-voyages.sqlite get 1
python -m hakluyt --db /tmp/example-voyages.sqlite set 1 <<'JSON'
{"end_date": "1612", "notes": "Return date uncertain."}
JSON
python -m hakluyt --db /tmp/example-voyages.sqlite search Lisbon
python -m hakluyt --db /tmp/example-voyages.sqlite search Lisbon --field route --limit 10
```

- `set ID` changes only supplied fields. Omitted fields retain their values; JSON `null` clears an optional field. If the ID is absent, `set` creates it and requires the same fields as `create`.
- `set` accepts a full record returned by `get`, including its matching `id`. A conflicting ID is rejected. `create` does not accept an explicit ID.
- Text values must be strings or null, including dates, sizes, and counts. Blank optional strings become null; blank required fields and unknown column names are rejected. `record_scope` must be `vessel` or `fleet`.
- `search` matches a literal substring across all text columns, including notes and references. Matching ignores Unicode case but preserves accents; `%` and `_` are literal characters, not wildcards. Repeated `--field` options match any selected field.
- Search results are full records ordered by ID. The default page size is 20; use `--limit` and `--offset` to page through matches. An empty result is `[]`. Searches scan the table; no auxiliary index is maintained.
- Successful commands write JSON to stdout. `get`, `create`, and `set` return an object; `search` returns an array. Runtime errors write `{"error": "..."}` to stderr and exit with status 1. Argument errors use the usual argparse help/error text and status 2; success is status 0.

Use `python -m hakluyt --help` or `python -m hakluyt set --help` for options. To install the shorter `voyages` command in a virtual environment:

```sh
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/voyages --help
```

## Python API

```python
from hakluyt import VoyageDB

VoyageDB.initialize("/tmp/example-voyages.sqlite")
with VoyageDB("/tmp/example-voyages.sqlite") as db:
    voyage = db.create({
        "title": "Another fictional voyage",
        "references": "Example only.",
    })
    db.set(voyage["id"], {"route": "Lisbon\nGoa"})
    record = db.get(voyage["id"])  # None if not found
    matches = db.search("lisbon", fields=["route"], limit=10)
```

Each `create` or `set` commits atomically. Validation errors raise `ValueError`; missing database files raise `FileNotFoundError`; SQLite errors propagate normally. Use a context manager to close the connection. No historical data is bundled or invented by the API.

## Source extraction

Use `python -m hakluyt.sources` (or `voyage-sources` after installing) to extract PDF text, OCR scans, search text, read bounded excerpts, and prepare or run agent tasks. Python remains standard-library-only; PDF extraction uses Poppler, OCR additionally needs Tesseract and language data, and the optional agent launcher uses a configured Codex CLI.

```sh
python -m hakluyt.sources doctor
python -m hakluyt.sources pdf /path/to/book.pdf --pages 12-24 -o /tmp/book.txt
python -m hakluyt.sources search /tmp/book.txt "Bantam" --context 3
python -m hakluyt.sources read /tmp/book.txt --pages 15-17
```

See [SOURCES.md](docs/SOURCES.md) for dependencies, OCR, agent prompts, and the acquisition workflow. Extracted text stays in ordinary files; these commands do not import records into SQLite.

## Conversational ingestion

`python -m hakluyt.ingest` manages a readable account list, bounded source packets,
and candidate checks. `python -m hakluyt.agents` runs persistent API conversations
with fixed `prompt_cache_key` values, local history, and token/cache usage reports.
Only `agents turn` without `--dry-run` makes a paid call. It needs an
`OPENAI_API_KEY` in the process environment and HTTPS access to the OpenAI API.
Workers receive text and return drafts; the coordinating conversation handles
review, duplicate reconciliation, and writes through the existing database CLI.

See [setup and commands](docs/INGESTION.md). To ingest a
source in a new conversation, ask it to read and execute
the [unstructured-source prompt](prompts/ingest_unstructured.md) for narrative
accounts or the [structured-source prompt](prompts/ingest_structured.md) for
tabular datasets and exports. Specify the source, coverage, and whether to resume
prior work or start a clean run. Both workflows calibrate before expanding,
save source-specific instructions in `sources/SOURCE/prompt.md`, and preserve
each source's accepted rows with their catalogue IDs in
`sources/SOURCE/ingest.sqlite` under the
[source-backup convention](docs/INGESTION.md#source-instructions-and-backups).

Completed source summaries, token usage, and estimated API costs are recorded in
[docs/LOGS.md](docs/LOGS.md).

## Checks

Existing tests are available when a change warrants them; they are not a routine
gate. Follow `AGENTS.md` and prefer a focused CLI check for ordinary edits.

```sh
python -m unittest discover -s tests -v
```
