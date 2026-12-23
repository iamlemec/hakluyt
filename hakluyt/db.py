"""The single-table SQLite store described in docs/SCHEMA.md."""

from collections.abc import Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
import sqlite3


DEFAULT_DB = Path("data/hakluyt.sqlite")
TEXT_FIELDS = (
    "title", "record_scope", "expedition", "ship_name", "ship_type", "rig",
    "propulsion", "size", "ship_details", "flag", "home_port", "owner",
    "operator", "sponsor", "captain", "master", "other_people", "start_date",
    "end_date", "route", "purpose", "collection", "inclusion_note", "cargo",
    "people_aboard", "outcome", "ship_fate", "notes", "references", "source_dirs",
)
REQUIRED_FIELDS = ("title", "record_scope", "references")
Voyage = dict[str, str | int | None]


def _column(name: str) -> str:
    # Callers only pass names from TEXT_FIELDS or the fixed primary key.
    return f'"{name}"'


def parse_query(query: str) -> tuple[str, str]:
    """Return the explorer field and term. An empty field searches all text."""
    query = query.strip().casefold()
    if query.startswith("#") and query[1:].isdigit():
        return "id", query[1:]
    name, colon, value = query.partition(":")
    if colon and name in TEXT_FIELDS:
        return name, value.strip()
    return "", query


def _search_filter(query: str, fields: Sequence[str] | None, literal: bool):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("search query must be a nonblank string")
    if fields is None and not literal:
        field, query = parse_query(query)
        if field == "id":
            return "CAST(id AS TEXT) = ?", (query,)
        if field:
            if query in ("", "?"):
                op = "=" if query == "?" else "!="
                return f"coalesce({_column(field)}, '') {op} ''", ()
            fields = (field,)
    if fields is None:
        fields = TEXT_FIELDS
    if isinstance(fields, str) or not fields:
        raise ValueError("fields must be a nonempty sequence of column names")
    for name in fields:
        if name not in TEXT_FIELDS:
            raise ValueError(f"unknown search field: {name!r}")
    conditions = " OR ".join(f"instr(casefold({_column(name)}), ?) > 0" for name in fields)
    return conditions, (query.casefold(),) * len(fields)


def _create_sql() -> str:
    columns = ['"id" INTEGER PRIMARY KEY CHECK ("id" > 0)']
    for name in TEXT_FIELDS:
        column = f"{_column(name)} TEXT"
        if name in REQUIRED_FIELDS:
            column += " NOT NULL"
        if name == "record_scope":
            column += " DEFAULT 'vessel' CHECK (record_scope IN ('vessel', 'fleet'))"
        elif name in REQUIRED_FIELDS:
            column += f" CHECK (length(trim({_column(name)})) > 0)"
        columns.append(column)
    return f"CREATE TABLE IF NOT EXISTS voyages ({', '.join(columns)})"


def _validate_id(voyage_id: int) -> None:
    if type(voyage_id) is not int or not 1 <= voyage_id <= 2**63 - 1:
        raise ValueError("id must be a positive 64-bit integer")


def _source_dirs(names: Sequence[str]) -> str:
    """Store unique directory names relative to sources/, one per line."""
    names = sorted(set(names))
    for name in names:
        if (not name.strip() or name in (".", "..") or "/" in name or "\\" in name
                or "\0" in name or name.splitlines() != [name]):
            raise ValueError(f"invalid source directory name: {name!r}")
    return "\n".join(names)


def _values(data: Mapping, voyage_id: int | None = None) -> dict[str, str | None]:
    if not isinstance(data, Mapping):
        raise ValueError("record must be a JSON object / mapping of field names to values")
    values = {}
    for name, value in data.items():
        if name == "id":
            if voyage_id is None:
                raise ValueError("create assigns an id; use set to choose an id")
            if type(value) is not int or value != voyage_id:
                raise ValueError("payload id must match the requested id")
            continue
        if name not in TEXT_FIELDS:
            raise ValueError(f"unknown voyage field: {name!r}")
        if value is not None and not isinstance(value, str):
            raise ValueError(f"{name} must be a string or null")
        if isinstance(value, str) and not value.strip():
            value = None
        if name in REQUIRED_FIELDS and value is None:
            raise ValueError(f"{name} must not be blank or null")
        if name == "record_scope" and value not in ("vessel", "fleet"):
            raise ValueError("record_scope must be 'vessel' or 'fleet'")
        if name == "source_dirs" and value:
            value = _source_dirs(value.splitlines())
        values[name] = value
    return values


class VoyageDB:
    """An existing catalogue. Use initialize() once, then a context manager."""

    @staticmethod
    def initialize(path: str | Path = DEFAULT_DB) -> Path:
        """Create the directory and table if needed; preserve existing records."""
        path = Path(path).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path)
        try:
            with connection:
                connection.execute(_create_sql())
                columns = {row[1] for row in connection.execute("PRAGMA table_info(voyages)")}
                if "source_dirs" not in columns:
                    connection.execute("ALTER TABLE voyages ADD COLUMN source_dirs TEXT")
        finally:
            connection.close()
        return path

    def __init__(self, path: str | Path = DEFAULT_DB, *, read_only: bool = False):
        self.path = Path(path).expanduser().resolve()
        if not self.path.is_file():
            raise FileNotFoundError(f"database does not exist: {self.path}; run init first")
        mode = "ro" if read_only else "rw"
        self._connection = sqlite3.connect(self.path.as_uri() + f"?mode={mode}", uri=True)
        self._connection.row_factory = sqlite3.Row
        self._connection.create_function(
            "casefold", 1, lambda value: value.casefold() if value is not None else "",
            deterministic=True,
        )
        try:
            columns = {row[1] for row in self._connection.execute("PRAGMA table_info(voyages)")}
            if not {"id", *TEXT_FIELDS} <= columns:
                raise ValueError("missing voyage columns; run init first")
        except (sqlite3.Error, ValueError):
            self.close()
            raise

    def __enter__(self) -> "VoyageDB":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def close(self) -> None:
        self._connection.close()

    @contextmanager
    def transaction(self):
        """Commit related creates and updates together, or roll back all of them."""
        if self._connection.in_transaction:
            yield
            return
        with self._connection:
            self._connection.execute("BEGIN IMMEDIATE")
            yield

    def get(self, voyage_id: int) -> Voyage | None:
        """Return a full record, or None when the id is absent."""
        _validate_id(voyage_id)
        row = self._connection.execute(
            "SELECT * FROM voyages WHERE id = ?", (voyage_id,)
        ).fetchone()
        return dict(row) if row is not None else None

    def _insert(self, values: dict[str, str | None], voyage_id: int | None = None) -> int:
        missing = [name for name in ("title", "references") if name not in values]
        if missing:
            raise ValueError(f"new voyages require: {', '.join(missing)}")
        fields = dict(values)
        if voyage_id is not None:
            fields["id"] = voyage_id
        columns = ", ".join(map(_column, fields))
        placeholders = ", ".join("?" for _ in fields)
        cursor = self._connection.execute(
            f"INSERT INTO voyages ({columns}) VALUES ({placeholders})", tuple(fields.values())
        )
        return cursor.lastrowid

    def create(self, data: Mapping) -> Voyage:
        """Create a voyage with an allocated id; title and references are required."""
        values = _values(data)
        with self.transaction():
            voyage_id = self._insert(values)
            record = self.get(voyage_id)
        return record

    def set(self, voyage_id: int, data: Mapping) -> Voyage:
        """Patch supplied fields, or insert at this id if absent. Null clears a field."""
        _validate_id(voyage_id)
        values = _values(data, voyage_id)
        if not values:
            raise ValueError("set requires at least one field besides id")
        assignments = ", ".join(f"{_column(name)} = ?" for name in values)
        with self.transaction():
            cursor = self._connection.execute(
                f"UPDATE voyages SET {assignments} WHERE id = ?",
                (*values.values(), voyage_id),
            )
            if cursor.rowcount == 0:
                self._insert(values, voyage_id)
            record = self.get(voyage_id)
        return record

    def search(
        self, query: str, *, fields: Sequence[str] | None = None,
        limit: int = 20, offset: int = 0, literal: bool = True,
    ) -> list[Voyage]:
        """Search text ignoring case. Set literal=False to enable explorer syntax."""
        conditions, params = _search_filter(query, fields, literal)
        if type(limit) is not int or not 1 <= limit <= 2**63 - 1:
            raise ValueError("limit must be a positive 64-bit integer")
        if type(offset) is not int or not 0 <= offset <= 2**63 - 1:
            raise ValueError("offset must be a nonnegative 64-bit integer")
        rows = self._connection.execute(
            f"SELECT * FROM voyages WHERE {conditions} ORDER BY id LIMIT ? OFFSET ?",
            (*params, limit, offset),
        ).fetchall()
        return [dict(row) for row in rows]

    def count_matches(
        self, query: str, *, fields: Sequence[str] | None = None, literal: bool = True,
    ) -> int:
        """Count all search matches without reading the records into Python."""
        conditions, params = _search_filter(query, fields, literal)
        return self._connection.execute(
            f"SELECT count(*) FROM voyages WHERE {conditions}", params
        ).fetchone()[0]
