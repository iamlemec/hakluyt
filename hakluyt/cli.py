"""Shell commands and the optional interactive catalogue explorer."""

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
    query_help = ("Use field: for recorded values or field:? for missing ones. Choose from "
                  + ", ".join(TEXT_FIELDS) + ".")
    explore = commands.add_parser(
        "explore", help="Browse voyages in a read-only terminal UI.",
        description="Browse a catalogue read-only. Use / to search and d to switch catalogues.",
        epilog=query_help,
    )
    explore.add_argument("query", nargs="?", default="",
                         help="Initial search, e.g. Lisbon, route:Goa, flag: or '#553'.")
    get = commands.add_parser("get", help="Return a voyage by id.")
    get.add_argument("id", type=int)
    create = commands.add_parser("create", help="Create a voyage and allocate an id.")
    update = commands.add_parser("set", help="Patch fields by id, or create that id if absent.")
    update.add_argument("id", type=int)
    for command in (create, update):
        command.add_argument("--file", default="-", metavar="PATH",
                             help="JSON object file; '-' reads stdin (the default).")
    search = commands.add_parser(
        "search", help="Find voyages by text, field or ID.",
        description="Search once. Output is brief in a terminal and JSON when piped or redirected.",
        epilog=query_help,
    )
    search.add_argument("query", help="Case-insensitive text, e.g. Lisbon, route:Goa or '#553'.")
    search.add_argument("--field", action="append", choices=TEXT_FIELDS, dest="fields",
                        metavar="NAME", help="Search literally in this field. Repeat for OR.")
    search.add_argument("--literal", action="store_true", help="Treat # and field prefixes as text.")
    search.add_argument("--limit", type=int, default=20, help="Maximum results (default: 20).")
    search.add_argument("--offset", type=int, default=0, help="Skip this many matches.")
    output = search.add_mutually_exclusive_group()
    output.add_argument("--brief", action="store_true", help="Print one ID and title per line.")
    output.add_argument("--json", action="store_true", help="Print full records as a JSON array.")
    output.add_argument("--count", action="store_true", help="Count all matches, ignoring pagination.")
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


def _search(db: VoyageDB, args: argparse.Namespace):
    filters = dict(fields=args.fields, literal=args.literal)
    if args.count:
        return db.count_matches(args.query, **filters)
    rows = db.search(args.query, limit=args.limit, offset=args.offset, **filters)
    if args.json or (not args.brief and not sys.stdout.isatty()):
        return rows

    for row in rows:
        title = " ".join(row["title"].splitlines())
        print(f'{row["id"]:>5}  {title}')
    if not args.brief:
        if not rows:
            print("No matches on this page." if args.offset else "No matches.")
        elif args.offset or len(rows) == args.limit:
            total = db.count_matches(args.query, **filters)
            if total > len(rows):
                print(f"Showing {args.offset + 1}–{args.offset + len(rows)} of {total:,} matches.")
    return None


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            result = {"database": str(VoyageDB.initialize(args.db)), "table": "voyages"}
        elif args.command == "explore":
            try:
                from .explore import Explorer
            except ModuleNotFoundError as error:
                if error.name not in ("textual", "rich"):
                    raise
                raise ValueError(
                    "install the explorer with python -m pip install -e '.[explore]'"
                ) from error
            if not (sys.stdin.isatty() and sys.stdout.isatty()):
                raise ValueError("explore requires an interactive terminal")
            app = Explorer(args.db, args.query)
            app.run()
            return app.return_code or 0
        else:
            with VoyageDB(args.db, read_only=args.command in ("get", "search")) as db:
                if args.command == "get":
                    result = db.get(args.id)
                    if result is None:
                        raise ValueError(f"voyage {args.id} not found")
                elif args.command == "create":
                    result = db.create(_read_record(args.file))
                elif args.command == "set":
                    result = db.set(args.id, _read_record(args.file))
                else:
                    result = _search(db, args)
                    if result is None:
                        return 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, sqlite3.Error) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0
