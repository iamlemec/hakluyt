import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from hakluyt import agents, columnar, gazetteer as gaz
from hakluyt import gazetteer_review as review
from hakluyt import gazetteer_workers as workers, geography as geo
from hakluyt.db import VoyageDB

try:
    import duckdb
except ImportError:
    duckdb = None


def response(*items):
    return dict(status="completed", output=list(items), usage=dict(
        input_tokens=1000, output_tokens=100, input_tokens_details=dict(cached_tokens=0, cache_write_tokens=0)))


def message(**answer):
    return response(dict(type="message", content=[dict(type="output_text", text=json.dumps(answer))]))


def reading(target, name, rows=()):
    return dict(target=target, rows=list(rows), name=name, country="GB", feature="port", evidence="p. 1",
                place_id="", url="", queries=[])


def choice(group, record):
    return dict(group=group, record=record, supported=bool(record), point=bool(record), why="Route on p. 1.")


def decision(key, pid):
    return dict(calls=[key], place_id=pid, identification_source=f"voyage {key}", notes="Route evidence")


class ResearchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.root = self.base / "gazetteer"
        self.root.mkdir()
        self.run = self.root / "runs/test"
        self.places = self.root / "places.csv"
        self.aliases = self.root / "aliases.csv"
        self.places.write_text(
            "place_id,place_name,place_type,country,longitude,latitude,location_source,notes\n"
            "known,Known,point,,1,2,atlas,Port.\n")
        self.aliases.write_text("scope,label,place_id,identification_source,notes\n"
                                "hakluyt_vol1,Known,known,p. 3,\n")
        root = patch.object(gaz, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)

    def cli(self, *args, fails=False):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = gaz.main(list(args))
        self.assertEqual(status, int(fails), err.getvalue())
        if fails:
            return err.getvalue()
        return json.loads(out.getvalue()) if out.getvalue() else None

    def prepare(self, route="Known\nShared\nShared\nOther", size=2):
        path = VoyageDB.initialize(self.base / "example.sqlite")
        with VoyageDB(path) as db:
            db.set(7, dict(title="Test", references="p. 1", source_dirs="hakluyt_vol1", route=route))
        patches = {7: {"calls": [{"call_no": 2, "ambiguous": True, "suggestion": "A lead"}]}}
        columnar.build(columnar.catalogue(path), self.places, patches, self.base / "extract")
        return self.cli("prepare", "test", "--size", str(size), "--db", str(self.base / "extract/voyages.duckdb"))

    @unittest.skipUnless(duckdb, "requires the extract extra")
    def test_expedition_draft(self):
        self.prepare()
        db = ["--db", str(self.base / "extract/voyages.duckdb")]
        ref = self.root / "reference"
        ref.mkdir()
        with zipfile.ZipFile(ref / "GB.zip", "w") as z:
            z.writestr("GB.txt", "42\tIsle\tIsle\tShared\t2.1\t0.9\tT\tISL\tGB\t\n"
                       "43\tReef\tReef\t\t2.1\t1.1\tT\tRF\tGB\t\n")
        self.assertEqual(self.cli("queue", *db)[0]["possible_legs"], 3)
        self.assertEqual(self.cli("voyage", "7", *db)["calls"][1]["suggestion"], "A lead")
        self.assertEqual(self.cli("call", "7.2", *db)["matches"][0]["call"], "7.3")
        found = self.cli("find", "Shared", "--country", "GB", *db)["geonames"]
        near = self.cli("near", "7.1", "--country", "GB", "--feature", "island", "--bearing", "NW", *db)
        self.assertEqual([r["url"] for r in near["features"]], [found[0]["url"]])
        evidence = ["--source", "XVI p. 200", "--note", "Shared anchorage", *db]
        before = self.places.read_bytes(), self.aliases.read_bytes()
        self.cli("propose", "trip", "7.2", "7.3", "--new", "isle", "--name", "Isle",
                 "--type", "point", "--country", "GB", "--geonames", "42", *evidence)
        self.cli("propose", "trip", "7.4", "--defer", *evidence)
        self.cli("propose", "trip", "7.4", "--place", "isle", *evidence, fails=True)
        report = self.cli("review", "trip", "--voyages", "7", *db)
        self.assertEqual(report["assignment"], dict(unidentified=3, proposed=2, deferred=1, remaining=[]))
        self.assertEqual(report["after"], dict(identified=3, mapped=3, legs=2))
        self.assertEqual(report["deferred"], ["7.4"])
        self.assertEqual((self.places.read_bytes(), self.aliases.read_bytes()), before)
        replace = Path.replace

        def interrupt(path, dest):
            if dest == self.aliases:
                raise OSError("interrupted")
            return replace(path, dest)

        with patch.object(Path, "replace", interrupt):
            self.assertIn("interrupted", self.cli("apply", "trip", *db, fails=True))
        self.assertEqual((self.places.read_bytes(), self.aliases.read_bytes()), before)
        self.cli("apply", "trip", *db)
        self.assertEqual(gaz._rows(self.places)[-1]["longitude"], "0.9")
        self.assertEqual([a["scope"] for a in gaz._rows(self.aliases)], ["hakluyt_vol1", "7.2", "7.3"])
        self.cli("apply", "trip", *db, fails=True)

    @unittest.skipUnless(duckdb, "requires the extract extra")
    def test_corrections_and_stale_draft(self):
        self.prepare("Known\nShared\nKnown", size=1)
        db = ["--db", str(self.base / "extract/voyages.duckdb")]
        evidence = ["--source", "p. 1", "--note", "Check", *db]
        coords = ["--coords", "2", "3", "--location-source", "chart"]
        new = ["propose", "trip", "7.2", "--new", "coast", "--name", "Coast", "--type", "area"]
        self.cli(*new, *coords, *evidence, fails=True)
        self.cli(*new, *evidence)
        report = self.cli("propose", "trip", "--locate", "known", *coords, *evidence)
        self.assertEqual(report["coordinate_calls"], {"known": ["7.1", "7.3"]})
        self.assertEqual(report["after"], dict(identified=3, mapped=2, legs=0))
        self.cli("propose", "trip", "7.3", "--place", "coast", *evidence)
        self.aliases.write_text(self.aliases.read_text().replace("p. 3", "p. 4"))
        self.assertIn("changed", self.cli("apply", "trip", *db, fails=True))
        self.assertEqual(len(gaz._rows(self.places)), 1)

    @unittest.skipUnless(duckdb, "requires the extract extra")
    @patch.object(agents, "_post")
    def test_tools_retry_review_and_import(self, post):
        config = self.prepare()
        self.assertEqual((config["calls"], config["labels"], config["batches"]), (3, 2, 1))
        packet = self.run / "1/packet.json"
        original = packet.read_bytes()
        packet.write_text("{}")
        self.cli("research", "test", "1", "--send", fails=True)
        packet.write_bytes(original)
        preview = self.cli("research", "test", "1")
        self.assertEqual(preview["tools"], ["voyage", "passage", "web_search"])
        self.assertFalse(preview["network_called"])
        post.assert_not_called()
        reference = self.root / "reference"
        reference.mkdir()
        with zipfile.ZipFile(reference / "GB.zip", "w") as z:
            z.writestr("GB.txt", "42\tHarbour\tHarbour\tShared\t5.2\t-2.4\tH\tHBR\tGB\t\n")
        targets = {t["label"]: t["target"] for t in gaz._read(packet)["targets"]}
        groups = [reading(targets["Shared"], "Harbour", [1]), reading(targets["Shared"], "", [2]),
                  reading(targets["Other"], "Known")]
        calls = response(dict(type="web_search_call", action=dict(type="search")),
                         dict(type="function_call", name="voyage", call_id="b", arguments='{"voyage_id":7}'))
        post.side_effect = [calls, ValueError("transport failure"), message(groups=groups),
                            message(choices=[choice(1, 1), choice(2, 0), choice(3, 1)]),
                            message(choices=[choice(1, 1)])]
        self.cli("research", "test", "1", "--send", fails=True)
        self.cli("research", "test", "1", "--send", fails=True)
        self.assertEqual(post.call_count, 2)
        self.assertEqual(self.cli("progress", "test")["interrupted"], ["research test 1"])
        self.cli("research", "test", "1", "--send", "--retry")
        self.assertEqual(post.call_args_list[1], post.call_args_list[2])
        body = post.call_args.args[0]
        self.assertEqual(body["input"][-1]["call_id"], "b")
        self.assertEqual(body["max_tool_calls"], 2)
        self.cli("research", "test", "1", "--send")
        self.assertEqual(self.cli("rank", "test")["ranked"], 3)
        self.assertEqual(self.cli("select", "test")["tools"], [])
        self.assertEqual(post.call_count, 3)
        self.cli("select", "test", "--send")
        self.assertFalse(self.cli("audit", "test")["network_called"])
        self.cli("finish", "test", fails=True)
        self.cli("audit", "test", "--send")
        self.assertEqual(post.call_count, 5)
        self.cli("accept", "test", fails=True)
        summary = self.cli("finish", "test")
        self.assertEqual((summary["named"], summary["mapped"], summary["deferred"]), (2, 2, 1))
        self.assertEqual(summary["reviewed"], 1)
        self.assertFalse(summary["accepted"])
        draft = self.run / "checked.json"
        original = draft.read_bytes()
        changed = json.loads(original)
        changed["places"][0]["latitude"] = "42"
        draft.write_text(json.dumps(changed))
        self.assertIn("draft changed", self.cli("accept", "test", fails=True))
        draft.write_bytes(original)
        self.assertEqual(len(gaz._rows(self.places)), 1)
        self.assertEqual(len(gaz._rows(self.aliases)), 1)

        # Simulate a crash after places.csv was committed but before aliases.csv.
        replace = Path.replace

        def interrupt(path, dest):
            if dest == self.aliases:
                raise OSError("interrupted")
            return replace(path, dest)

        with patch.object(Path, "replace", interrupt):
            self.assertIn("interrupted", self.cli("accept", "test", fails=True))
        self.assertEqual(len(gaz._rows(self.places)), 2)
        self.assertEqual(len(gaz._rows(self.aliases)), 1)
        self.cli("accept", "test")
        self.cli("accept", "test", fails=True)
        self.assertEqual(len(gaz._rows(self.places)), 2)
        added = gaz._rows(self.places)[-1]
        self.assertEqual((added["place_name"], added["place_type"], added["longitude"]),
                         ("Harbour", "point", "-2.4"))
        self.assertTrue(added["notes"].startswith("Port. "))
        aliases = gaz._rows(self.aliases)[1:]
        self.assertEqual([(a["scope"], a["place_id"]) for a in aliases], [("7.2", "harbour"), ("7.4", "known")])
        progress = self.cli("progress", "test")
        self.assertTrue(progress["accepted"])
        self.assertEqual(progress["usage"]["input_tokens"], 4000)
        self.assertEqual(progress["tools"], {"search": 1, "voyage": 1})
        self.assertEqual(post.call_count, 5)

    @unittest.skipUnless(duckdb, "requires the extract extra")
    def test_sample_excludes_labels_from_saved_runs(self):
        self.prepare("Known\nShared\nShared\nOther\nLast", size=1)
        db = str(self.base / "extract/voyages.duckdb")
        self.cli("prepare", "next", "--db", db, "--exclude", "test", "--all")
        labels = [t["label"] for run in ("test", "next")
                  for t in gaz._read(self.run.parent / run / "1/packet.json")["targets"]]
        self.assertCountEqual(labels, ["Shared", "Other", "Last"])

    def test_place_type_and_optional_coordinates(self):
        header = self.places.read_text().splitlines()[0]
        for kind, lon, lat in [("site", "", ""), ("area", "1", "2"), ("point", "", "2")]:
            with self.subTest(kind=kind, lon=lon):
                self.places.write_text(f"{header}\nknown,Known,{kind},GB,{lon},{lat},atlas,\n")
                with self.assertRaisesRegex(ValueError, "invalid or duplicate place"):
                    columnar.gazetteer(self.places, [])

    @unittest.skipUnless(duckdb, "requires the extract extra")
    @patch.object(agents, "_post")
    def test_classify_stages_names_without_overwriting_places(self, post):
        with self.places.open("a") as f:
            f.write("road,Old Road,point,GB,,,atlas,Roadstead.\n")
        original = self.places.read_bytes()
        preview = self.cli("classify", "atlas", "1")
        self.assertEqual(preview["tools"], [])
        post.assert_not_called()
        post.return_value = message(places=[["known", "Known", "point"], ["road", "Old Roadstead", "point"]])
        self.cli("classify", "atlas", "--send")
        self.cli("classify", "atlas", "--send")
        self.assertEqual(post.call_count, 1)
        self.assertFalse(post.call_args.args[0]["tools"])
        self.assertTrue(self.cli("progress", "atlas")["finished"])
        self.assertEqual(self.places.read_bytes(), original)
        names = gaz._rows(self.root / "runs/atlas/names.csv")
        self.assertEqual(names[1], dict(place_id="road", place_name="Old Roadstead", place_type="point"))
        self.assertEqual(gaz._rows(self.places)[1]["place_name"], "Old Road")
        self.prepare()
        with contextlib.closing(duckdb.connect(str(self.base / "extract/voyages.duckdb"), read_only=True)) as db:
            self.assertEqual(db.execute("SELECT name, place_name, place_type, kind, longitude "
                                        "FROM places ORDER BY place_id").fetchall(),
                             [("Known", "Known", "point", "area", 1.0),
                              ("Old Road", "Old Road", "point", "area", None)])
        post.return_value = message(places=[["known", "Known", "point"]])
        self.assertIn("missing", self.cli("classify", "incomplete", "--send", fails=True))
        self.assertFalse((self.root / "runs/incomplete/names.csv").exists())

    @unittest.skipUnless(duckdb, "requires the extract extra")
    @patch.object(agents, "_post")
    def test_refine_samples_calls_and_preserves_matches(self, post):
        with self.places.open("a") as f:
            f.write("area,Area,area,GB,,,atlas,Region.\nregion,Region,area,GB,,,atlas,Region.\n")
        with self.aliases.open("a") as f:
            f.write("hakluyt_vol1,Area,area,p. 1,\nhakluyt_vol1,Region,region,p. 2,\n")
        self.prepare("Known\nOther\nArea\nArea\nRegion", size=1)
        gaps = self.base / "gaps.csv"
        gaps.write_text("voyage_id,call_no,label,place_id,reason\n"
                        "7,3,Area,area,Region or coast\n7,4,Area,area,Region or coast\n"
                        "7,5,Region,region,Region or coast\n")
        args = ["--db", str(self.base / "extract/voyages.duckdb"), "--refine", str(gaps)]
        info = self.cli("prepare", "pilot", *args, "--size", "1", "--control", "region")
        self.assertEqual((info["random_pool"], info["random_calls"], info["control_calls"]), (2, 1, 1))
        root = self.run.parent / "pilot"
        packet = gaz._read(root / "2/packet.json")
        key = packet["targets"][0]["calls"][0]["call"]
        self.assertEqual(packet["cohort"], "random")
        self.assertFalse(self.cli("research", "pilot", "2")["network_called"])
        post.assert_not_called()
        with self.assertRaisesRegex(ValueError, "different call"):
            gaz.check(packet, [dict(reading(1, "", [1]), call="7.5")])
        with self.assertRaisesRegex(ValueError, "repeated original"):
            gaz.check(packet, [dict(reading(1, "Area", [1]), call=key, place_id="area")])
        for n, call in enumerate(["7.5", key], 1):
            post.return_value = message(groups=[dict(reading(1, "", [1]), call=call)])
            self.cli("research", "pilot", str(n), "--send")
        self.cli("rank", "pilot")
        for n in ("1", "2"):
            self.assertFalse(self.cli("select", "pilot", n, "--send")["network_called"])
        self.assertEqual(post.call_count, 2)
        self.assertEqual(self.cli("finish", "pilot")["retained"], 2)
        retained = gaz._read(root / "checked.json")["retained"]
        self.assertEqual({a["scope"]: a["place_id"] for a in retained}, {"7.5": "region", key: "area"})
        self.assertIn("draft only", self.cli("accept", "pilot", fails=True))
        self.cli("prepare", "remaining", *args, "--all", "--exclude", "pilot")
        other = gaz._read(self.run.parent / "remaining/1/packet.json")
        self.assertEqual({key, other["targets"][0]["calls"][0]["call"]}, {"7.3", "7.4"})
        gaps.write_text(gaps.read_text().replace("7,3,Area,area", "7,3,Area,region"))
        self.assertIn("stale broad call", self.cli("prepare", "stale", *args, "--all", fails=True))

    def test_lookup_limit(self):
        calls = [dict(name="voyage", arguments='{"voyage_id":7}', call_id=str(i)) for i in range(2)]
        with patch.object(workers, "_lookup", return_value={"id": 7}) as lookup:
            outputs = workers._results(calls, {}, 1)
        lookup.assert_called_once()
        self.assertIn("limit reached", json.loads(outputs[1]["output"])["error"])

    @unittest.skipUnless(duckdb, "requires the extract extra")
    @patch.object(agents, "_post")
    def test_correction_and_conflict(self, post):
        self.prepare("Known\nShared", size=1)
        post.side_effect = [message(groups=[]), message(groups=[reading(1, "Known")]),
                            message(choices=[choice(1, 1)]), message(choices=[choice(1, 1)])]
        self.cli("research", "test", "1", "--send", fails=True)
        correction = self.base / "fix.md"
        correction.write_text("Return every call.")
        self.cli("research", "test", "1", "--correction", str(correction), "--send")
        self.assertEqual(post.call_args.args[0]["tools"], [])
        self.assertIn("Return every call.", str(post.call_args.args[0]["input"]))
        self.cli("rank", "test")
        self.cli("select", "test", "--send")
        self.cli("audit", "test", "--send")
        self.cli("finish", "test")
        with self.aliases.open("a") as f:
            f.write("7.2,Shared,known,different source,preserve\n")
        original = self.aliases.read_bytes()
        self.cli("accept", "test", fails=True)
        self.assertEqual(self.aliases.read_bytes(), original)

    def test_untrusted_results(self):
        packet = {"targets": [{"label": "A", "calls": [{"call": "1.1"}]}]}
        invented = dict(place_id="a", place_name="A", country="", feature="town", place_type="point",
                        point=True, location_source="https://example.org", notes="candidate")
        for places, decisions in [([invented], [decision("1.1", "a")]), ([], [decision("1.1", "unknown")]),
                                  ([], [decision("1.1", None)] * 2), ([], [decision("2.1", "known")])]:
            with self.assertRaises(ValueError):
                gaz._draft(packet, dict(places=places, decisions=decisions), {"turns": []})
        with self.assertRaises(ValueError):
            workers._lookup("passage", dict(volume=4, start=1, find=""), {1: {"source_dirs": ["hakluyt_vol3"]}})

    def test_web_evidence_only(self):
        url = "https://example.org/fort"
        search = dict(type="web_search_call", action=dict(type="search", sources=[dict(url=url)]))
        saved = {"turns": [dict(prompt="packet", response=response(search))]}
        packet = {"targets": [{"label": "The fort", "calls": [{"call": "1.1"}]}]}
        p = dict(place_id="fort", place_name="The fort", country="", feature="fort", place_type="point",
                 point=False, location_source=url, notes="Site lost")
        reply = dict(places=[p], decisions=[decision("1.1", "fort")])
        draft = gaz._draft(packet, reply, saved)
        self.assertEqual(draft["places"][0]["latitude"], "")
        self.assertEqual(draft["places"][0]["place_type"], "point")
        p["point"] = True
        with self.assertRaises(ValueError):
            gaz._draft(packet, reply, saved)

    def test_coast_and_ranking_before_limit(self):
        file = self.base / "coast.json"
        self.assertIsNone(geo.Shore(file).km((1, 2)))
        file.write_text(json.dumps({"features": [{"geometry": {
            "coordinates": [[179.9, -1], [-179.9, 1]]}}]}))
        shore = geo.Shore(file)
        self.assertLess(shore.km((-180, 0)), 0.1)
        self.assertEqual(shore.km((0, 0)), 51)
        self.assertAlmostEqual(geo.distance((179, 0), (-179, 0)), 222.39, places=1)
        records = [dict(url=str(n), name="Test", feature="PPL", population=10,
                        latitude=0, longitude=20) for n in range(14)]
        records.append(dict(records[0], url="port", longitude=180, population=50000))
        ranked = geo.rank({"test": records}, {"test": 3}, "port", shore, [(179, 0)])
        self.assertEqual((len(ranked), ranked[0]["url"], ranked[0]["neighbour_km"]), (12, "port", 111))
        self.assertIn("agadir", geo.terms(dict(name="Port de Agadir", queries=[]), "Santa Cruz"))
        self.assertIn("beare sound", geo.terms(dict(name="Bear Sound", queries=["Beare Sound"]), "Bear’s Sound"))

    def test_full_gazetteer_keeps_unresolved_occurrences_of_known_names(self):
        targets = [dict(label=name, calls=[dict(call=f"7.{n}", sources=["hakluyt_vol1"])])
                   for n, name in enumerate(["Known", "Other"], 1)]
        with patch.object(gaz, "_evidence", return_value=({}, targets)):
            gaz.prepare(self.run, self.base/"extract", [], 1, 7, full=True)
        packet = gaz._read(self.run/"1/packet.json")
        self.assertEqual({t["label"] for t in packet["targets"]}, {"Known", "Other"})
        self.assertEqual(packet["reviewed"][0]["place_id"], "known")

    def test_reply_requires_one_complete_object(self):
        def read(text):
            return workers.answer_from(response(dict(type="message", content=[dict(type="output_text", text=text)])))
        self.assertEqual(read('{"groups":[]}]}'), {"groups": []})
        for invalid in ('{"groups":[', '{"groups":[]} {"groups":[]}', '{"groups":[]} more'):
            with self.assertRaises(ValueError):
                read(invalid)

    def test_reviewed_place_link_and_withholding(self):
        packet = dict(targets=[dict(target=1, label="Old", calls=[dict(row=1, call="7.2")])],
                      reviewed=[dict(place_id="known")])
        p = dict(name="Known", place_id="known", country="", feature="port", evidence="Route.",
                 target=1, rows=[], queries=[], url="")
        gaz.check(packet, [p])
        with self.assertRaises(ValueError):
            gaz.check(packet, [dict(p, place_id="invented")])
        with self.assertRaises(ValueError):
            gaz.check(packet, [p, p])
        record = dict(place_id="known", feature="port", longitude=1, latitude=2)
        item = dict(group=1, proposal=p, label="Old", source="", anchors=[], records=[record])
        pick = dict(group=1, supported=True, record=1, point=True, why="The same port.")
        for point in (True, False):
            choices = review.selections([item], dict(choices=[dict(pick, point=point)]))
            reply, sources = review.decisions(packet, [item], choices)
            draft = gaz._draft(packet, reply, {"turns":[]}, name_sources=sources)
            if point:
                self.assertEqual(draft["places"], [])
                self.assertEqual(draft["aliases"][0]["place_id"], "known")
            else:
                self.assertEqual(draft["places"][0]["longitude"], "")
                self.assertNotEqual(draft["aliases"][0]["place_id"], "known")

    def test_feature_and_route_checks(self):
        p = dict(name="Bay", country="GB", feature="anchorage")
        record = dict(feature="ISL", latitude=5, longitude=2, coast_km=51, neighbour_km=3100)
        item = dict(group=1, label="Bay", proposal=p, anchors=[], records=[record])
        reply = dict(choices=[dict(group=1, supported=True, record=1, point=True, why="Check.")])
        pick = review.selections([item], reply)[1]
        self.assertTrue(pick["blocked"] and pick["named"])
        record["feature"] = "HBR"
        pick = review.selections([item], reply)[1]
        other = dict(pick, record=dict(record, longitude=30))
        flags = review.quality({1: (item, pick), 2: (item, other)})
        self.assertIn("different mappings for same name", flags[1])
        self.assertTrue(any("coast" in s for s in flags[2]))
        self.assertTrue(any("adjacent" in s for s in flags[1]))

    def test_name_and_point_are_independent(self):
        packet = dict(targets=[dict(label="Coast", calls=[dict(row=1, call="7.1")])])
        proposal = dict(name="Coast", country="", feature="region", evidence="Named coast.", target=1, rows=[])
        record = dict(url="https://www.geonames.org/42/", name="Coast", country="", feature="AREA", latitude=53, longitude=-2)
        group = dict(group=1, label="Coast", proposal=proposal, records=[record], source="")
        reply = dict(choices=[dict(group=1, record=1, supported=True, point=True, why="Named region.")])
        for kind in ("AREA", "ADM1", "ADMD", "PCLI", "RGN", "COUNTRY", "Administrative division"):
            record["feature"] = kind
            choice = review.selections([group], reply)
            self.assertTrue(choice[1]["named"] and choice[1]["blocked"])
            draft, _ = review.decisions(packet, [group], choice)
            # Direct worker replies must not bypass the guard in the selector.
            draft["places"][0]["point"] = True
            checked = gaz._draft(packet, draft, {"turns": []}, local_records=[record])
            self.assertEqual(checked["places"][0]["place_type"], "area")
            self.assertEqual(checked["places"][0]["latitude"], "")
            self.assertEqual(checked["places"][0]["longitude"], "")
            self.assertEqual(checked["aliases"][0]["scope"], "7.1")
        self.assertTrue(review.point_allowed({"feature": "PPLA2"}))
        reply["choices"][0].update(record=0, point=False)
        draft, sources = review.decisions(packet, [group], review.selections([group], reply))
        checked = gaz._draft(packet, draft, {"turns": []}, name_sources=sources)
        self.assertEqual(checked["places"][0]["location_source"], "voyage 7.1")
        with self.assertRaises(ValueError):
            gaz._draft(packet, draft, {"turns": []})
        draft["places"][0]["location_source"] = "voyage 7.2"
        with self.assertRaises(ValueError):
            gaz._draft(packet, draft, {"turns": []}, name_sources={"group-1": "voyage 7.2"})

    def test_unmapped_port_is_still_a_point(self):
        packet = dict(targets=[dict(label="Port", calls=[dict(row=1, call="7.1")])])
        p = dict(reading(1, "Port"), feature="port on the coast", place_type="point")
        item = dict(group=1, label="Port", proposal=p, records=[], source="")
        answer = dict(choices=[dict(group=1, record=0, supported=True, point=False, why="No position.")])
        reply, refs = review.decisions(packet, [item], review.selections([item], answer))
        row = gaz._draft(packet, reply, {"turns":[]}, name_sources=refs)["places"][0]
        self.assertEqual(set(row), set(columnar.PLACE_FIELDS.split()))
        self.assertEqual((row["place_type"], row["longitude"], row["latitude"]), ("point", "", ""))
