"""JSON input and output for working with the catalogue from a shell."""

import argparse
import json
from pathlib import Path
import sqlite3
import sys

from .db import DEFAULT_DB, TEXT_FIELDS, VoyageDB


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Query and edit the voyage catalogue.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB,
                        help=f"SQLite file (default: {DEFAULT_DB}, relative to current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create the database and table; keep existing records.")
    get = commands.add_parser("get", help="Return a voyage by id.")
    get.add_argument("id", type=int)
    create = commands.add_parser("create", help="Create a voyage and allocate an id.")
    update = commands.add_parser("set", help="Patch fields by id, or create that id if absent.")
    update.add_argument("id", type=int)
    for command in (create, update):
        command.add_argument("--file", default="-", metavar="PATH",
                             help="JSON object file; '-' reads stdin (the default).")
    search = commands.add_parser("search", help="Search for a literal substring, ignoring case.")
    search.add_argument("query")
    search.add_argument("--field", action="append", choices=TEXT_FIELDS, dest="fields",
                        help="Search this column only; repeat to search several (OR).")
    search.add_argument("--limit", type=int, default=20, help="Maximum results (default: 20).")
    search.add_argument("--offset", type=int, default=0, help="Skip this many matches.")
    return parser


def _read_record(filename: str) -> dict:
    if filename == "-":
        if sys.stdin.isatty():
            raise ValueError("provide a JSON object on stdin or use --file PATH")
        value = json.load(sys.stdin)
    else:
        with Path(filename).open(encoding="utf-8") as source:
            value = json.load(source)
    if not isinstance(value, dict):
        raise ValueError("input must be a JSON object")
    return value


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            result = {"database": str(VoyageDB.initialize(args.db)), "table": "voyages"}
        else:
            with VoyageDB(args.db) as db:
                if args.command == "get":
                    result = db.get(args.id)
                    if result is None:
                        raise ValueError(f"voyage {args.id} not found")
                elif args.command == "create":
                    result = db.create(_read_record(args.file))
                elif args.command == "set":
                    result = db.set(args.id, _read_record(args.file))
                else:
                    result = db.search(args.query, fields=args.fields,
                                       limit=args.limit, offset=args.offset)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, sqlite3.Error) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0
