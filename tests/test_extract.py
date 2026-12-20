import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from hakluyt import agents, columnar, extract
from hakluyt.db import VoyageDB

try:
    import duckdb
except ImportError:
    duckdb = None


class ExtractionTests(unittest.TestCase):
    def test_readings(self):
        self.assertEqual(columnar._bounds("443 BCE"), (-4419899, -4418769))
        self.assertEqual(columnar._bounds("1700-02"), (17000201, 17000228))
        self.assertEqual(columnar._bounds("1700-02", "Julian"), (17000201, 17000229))
        row = dict(calls=[columnar.CAPE], source_dirs=["das"], start_date=None, end_date=None,
                   notes="DAS Cape arrival: 18-04-1675.\nDAS Cape departure: 01-05-1675.")
        events, span = columnar._timeline(row, [])
        self.assertEqual(span, (16750418, 16750501, "partial", False))
        self.assertEqual(events["arrival", 1], (16750418, 16750418, "18-04-1675"))
        self.assertNotIn(("start", None), events)
        row.update(start_date="1675", end_date="1676", notes="DAS Cape departure: 08-04-1170.")
        self.assertEqual(columnar._timeline(row, [])[1], (16750101, 16761231, "endpoints", True))
        row["calls"].append(columnar.CAPE)
        self.assertEqual(len(list(columnar._defaults(row))), 2)

    def test_reject_unsupported_changes(self):
        target = dict(calls=["A"], start_date="about 1650")
        for change in ({"calls": [{"call_no": 2, "ambiguous": True}]},
                       {"calls": [{"call_no": 1, "latitude": 0}]},
                       {"dates": [{"event": "start", "text": "1651", "date": "1651"}]},
                       {"dates": [{"event": "start", "text": "1650", "date": "1650-02-30"}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                columnar.annotations(target, change)

    def cli(self, *args, fails=False):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = extract.main(list(args))
        self.assertEqual(code, int(fails), err.getvalue())
        return json.loads((err if fails else out).getvalue())

    @unittest.skipUnless(duckdb, "requires the extract extra")
    def test_review_and_build(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        prompt = extract.WORKER_PROMPT.resolve()
        os.chdir(tmp.name)
        with patch.object(extract, "WORKER_PROMPT", prompt), patch.object(agents, "_post") as post:
            self.review_and_build(post)

    def review_and_build(self, post):
        db = VoyageDB.initialize("test.sqlite")
        with VoyageDB(db) as cat:
            cat.set(7, dict(title="Test", references="p. 1", source_dirs="test", start_date="about 1550",
                            end_date="1552 or 1553", notes="Arrival in May 1551 or July 1551.",
                            route="A\nB\nA\nMissing\nB\nA"))
            cat.set(10, dict(title="Fleet", references="p. 2", record_scope="fleet"))
        Path("places.csv").write_text(
            "place_id,place_name,place_type,country,longitude,latitude,location_source,notes\n"
            "a,First,point,,0,2,atlas,Fort.\nb,Second,point,,-3,4,atlas,Port.\n", encoding="utf-8")
        Path("aliases.csv").write_text(
            "scope,label,place_id,identification_source,notes\n"
            "test,A,a,p. 1,\ntest,B,b,p. 1,\n", encoding="utf-8")
        self.cli("prepare", "trial", "--db", str(db), "--size", "1")
        self.cli("prepare", "trial", "--remaining", "--size", "5", fails=True)
        self.assertFalse(self.cli("batch", "trial", "1")["network_called"])
        packet = Path("data/extraction/trial/1/packet.json")
        original = packet.read_bytes()
        packet.write_bytes(b'{"targets":[]}')
        self.cli("batch", "trial", "1", "--send", fails=True)
        packet.write_bytes(original)
        post.assert_not_called()
        reply = {"checked": [7], "general_issues": [], "patches": [
            {"id": 7, "calls": [{"call_no": 6, "from_previous": "gap"}],
             "dates": [{"event": "start", "text": "about 1550", "date": "1550", "qualifier": "about"},
                       {"event": "end", "text": "1552", "date": "1552"},
                       {"event": "end", "text": "1553", "date": "1553"},
                       {"event": "arrival", "call_no": 3, "text": "May 1551", "date": "1551-05"},
                       {"event": "arrival", "call_no": 3, "text": "July 1551", "date": "1551-07"}]}]}
        for i in ("1", "2"):
            post.return_value = {"status": "completed", "output": [
                {"type": "message", "content": [{"type": "output_text", "text": json.dumps(reply)}]}],
                "usage": {"input_tokens": 1000, "output_tokens": 200,
                          "input_tokens_details": {"cached_tokens": 200, "cache_write_tokens": 400}}}
            self.cli("batch", "trial", i, "--send")
            self.cli("batch", "trial", i, "--send")
            self.cli("accept", "trial", i)
            if i == "1":
                self.cli("prepare", "trial", "--remaining", "--size", "5")
                reply.update(checked=[10], patches=[])
        self.assertEqual(post.call_count, 2)
        self.assertEqual(self.cli("progress", "trial")["estimated_usd"], 0.00764)
        result = self.cli("build", "trial", "--places", "places.csv", "--out", "out")
        self.assertEqual(result["schema_version"], 2)
        self.assertNotIn("dates", result["coverage"])
        with contextlib.closing(duckdb.connect("out/voyages.duckdb", read_only=True)) as dest:
            self.assertEqual(dest.execute("SELECT table_name FROM duckdb_tables() ORDER BY 1").fetchall(),
                             [("areas",), ("calls",), ("places",), ("voyages",)])
            self.assertEqual(dest.execute("""
                SELECT arrival_min, arrival_max, arrival_text, departure_min FROM calls
                WHERE call_no IN (1, 3) ORDER BY call_no""").fetchall(),
                [(None, None, None, None), (15510501, 15510731, "May 1551\nJuly 1551", None)])
            self.assertEqual(dest.execute("""
                SELECT start_min, start_max, start_text, end_min, end_max, end_text
                FROM 'out/voyages.parquet' WHERE voyage_id = 7""").fetchone(),
                (15500101, 15501231, "about 1550", 15520101, 15531231, "1552 or 1553"))
            self.assertEqual(dest.execute("SELECT count(*) FROM legs").fetchone(), (2,))
            rows = dest.execute("SELECT voyage_id, first_key, route FROM 'out/voyages.parquet' "
                                "ORDER BY voyage_id").fetchall()
        self.assertEqual(rows[1], (10, None, []))
        self.assertEqual(rows[0][:2], (7, 15500101))
        self.assertEqual([p["lon"] for p in rows[0][2]], [0, -3, 0, -3, 0])
        self.assertTrue(all(p["approximate"] for p in rows[0][2]))
        self.assertEqual([p["break_before"] for p in rows[0][2]], [True, False, False, True, True])
        with VoyageDB(db) as cat:
            self.assertEqual(cat.get(7)["start_date"], "about 1550")
            cat.set(7, {"route": "A"})
        self.cli("build", "trial", "--places", "places.csv", "--out", "stale", fails=True)
        self.assertFalse(Path("stale").exists())
