from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from hackluyt import TEXT_FIELDS, VoyageDB


class VoyageDBTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "nested" / "voyages #?.sqlite"
        VoyageDB.initialize(self.path)
        self.db = VoyageDB(self.path)
        self.addCleanup(self.db.close)

    def create(self, **fields):
        return self.db.create({"title": "Test voyage", "references": "Test source, p. 4", **fields})

    def test_schema_matches_documentation_and_has_one_table(self):
        document = (Path(__file__).resolve().parents[1] / "docs/SCHEMA.md").read_text()
        columns = re.findall(r"^\| `([^`]+)` \| `(INTEGER|TEXT)`", document, re.MULTILINE)
        with sqlite3.connect(self.path) as connection:
            actual = connection.execute("PRAGMA table_info(voyages)").fetchall()
            tables = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        self.assertEqual(columns, [(column[1], column[2]) for column in actual])
        self.assertEqual(tables, [("voyages",)])

    def test_create_defaults_and_persistence_after_reinitialization(self):
        row = self.create(ship_name="São João", route="Lisbon\nGoa\nLisbon", start_date="c. 1610")
        self.assertEqual(row["record_scope"], "vessel")
        self.assertEqual(set(row), {"id", *TEXT_FIELDS})
        self.assertIsNone(row["end_date"])
        VoyageDB.initialize(self.path)
        with VoyageDB(self.path) as reopened:
            self.assertEqual(reopened.get(row["id"]), row)

    def test_set_patches_and_null_clears_without_changing_other_fields(self):
        row = self.create(captain="First captain", notes="Old note", cargo="Pepper")
        updated = self.db.set(row["id"], {"notes": None, "cargo": "  ", "end_date": "1612"})
        self.assertEqual(updated["captain"], "First captain")
        self.assertEqual(updated["title"], row["title"])
        self.assertIsNone(updated["notes"])
        self.assertIsNone(updated["cargo"])
        self.assertEqual(updated["end_date"], "1612")

    def test_set_creates_explicit_id_and_accepts_get_output(self):
        row = self.db.set(42, {"title": "Fleet voyage", "references": "Source", "record_scope": "fleet"})
        self.assertEqual(row["id"], 42)
        row["master"] = "New master"
        self.assertEqual(self.db.set(42, row), row)
        self.assertGreater(self.create()["id"], 42)

    def test_invalid_writes_leave_existing_record_unchanged(self):
        row = self.create()
        bad_patches = [
            {"title": None}, {"references": "  "}, {"start_date": 1610},
            {"record_scope": "squadron"}, {"route": ["Lisbon"]},
            {"title": "New title", "typo": "bad"}, {"id": row["id"] + 1},
        ]
        for patch in bad_patches:
            with self.subTest(patch=patch):
                with self.assertRaises(ValueError):
                    self.db.set(row["id"], patch)
                self.assertEqual(self.db.get(row["id"]), row)

    def test_failed_insert_rolls_back_and_connection_remains_usable(self):
        with self.assertRaises(ValueError):
            self.db.set(10, {"cargo": "Pepper"})
        self.assertIsNone(self.db.get(10))
        self.db.set(10, {"title": "Valid", "references": "Source"})
        self.assertEqual(self.db.get(10)["title"], "Valid")

    def test_required_fields_and_payload_shape(self):
        for data in ({}, {"title": "Only a title"}, {"references": "Only a source"}, [],
                     {"id": 1, "title": "Title", "references": "Source"}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.db.create(data)
        self.assertEqual(self.db.search("Source"), [])

    def test_unicode_literal_search_and_field_filter(self):
        route_match = self.create(route="SÃO TOMÉ\nLisbon", cargo="50% cotton; grade_A", notes="O'Brien")
        title_match = self.create(title="Lisbon voyage")
        self.assertEqual(self.db.search("são tomé"), [route_match])
        self.assertEqual(self.db.search("Lisbon"), [route_match, title_match])
        self.assertEqual(self.db.search("lisbon", fields=["route"]), [route_match])
        self.assertEqual(self.db.search("lisbon", fields=["route", "title"]), [route_match, title_match])
        for text in ("%", "_", "O'Brien"):
            self.assertEqual(self.db.search(text), [route_match])
        self.assertEqual(self.db.search("' OR 1=1 --"), [])

    def test_search_order_pagination_and_validation(self):
        for voyage_id in (9, 2, 6):
            self.db.set(voyage_id, {"title": "Match", "references": "Source"})
        self.assertEqual([row["id"] for row in self.db.search("match", limit=1, offset=1)], [6])
        self.assertEqual(self.db.search("match", offset=3), [])
        for arguments in ({"limit": 0}, {"offset": -1}, {"fields": []},
                          {"fields": "title"}, {"fields": ['title") OR 1=1 --']}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                self.db.search("match", **arguments)
        with self.assertRaises(ValueError):
            self.db.search("  ")

    def test_absent_and_invalid_ids(self):
        self.assertIsNone(self.db.get(100))
        for voyage_id in (0, -1, True, "1", 2**63):
            with self.subTest(voyage_id=voyage_id), self.assertRaises(ValueError):
                self.db.get(voyage_id)

    def test_opening_missing_database_does_not_create_file(self):
        path = Path(self.directory.name) / "missing.sqlite"
        with self.assertRaises(FileNotFoundError):
            VoyageDB(path)
        self.assertFalse(path.exists())
