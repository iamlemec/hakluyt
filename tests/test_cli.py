import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "voyages.sqlite"

    def run_cli(self, *arguments, input=None):
        return subprocess.run(
            [sys.executable, "-m", "hackluyt", "--db", str(self.path), *arguments],
            input=input, capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
        )

    def success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def test_cli_roundtrip_file_stdin_search_and_errors(self):
        self.success(self.run_cli("init"))
        source = Path(self.directory.name) / "record.json"
        source.write_text(json.dumps({
            "title": "São João's voyage", "route": "Lisbon\nGoa", "references": "Source, p. 7",
        }), encoding="utf-8")
        created = self.success(self.run_cli("create", "--file", str(source)))
        voyage_id = str(created["id"])
        self.assertEqual(self.success(self.run_cli("get", voyage_id)), created)
        updated = self.success(self.run_cli("set", voyage_id, input='{"notes": "Edited"}'))
        self.assertEqual(updated["route"], "Lisbon\nGoa")
        self.assertEqual(updated["notes"], "Edited")
        self.assertEqual(self.success(self.run_cli("search", "GOA", "--field", "route")), [updated])
        self.assertEqual(self.success(self.run_cli("search", "no match")), [])
        for arguments, payload in ((["get", "999"], None), (["set", voyage_id], "{bad json"),
                                   (["create"], "[]"), (["set", voyage_id], '{"typo": "bad"}')):
            with self.subTest(arguments=arguments, payload=payload):
                result = self.run_cli(*arguments, input=payload)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("error", json.loads(result.stderr))
        self.assertEqual(self.success(self.run_cli("get", voyage_id)), updated)

    def test_missing_database_is_an_error_not_an_empty_catalogue(self):
        result = self.run_cli("search", "Lisbon")
        self.assertEqual(result.returncode, 1)
        self.assertIn("run init first", json.loads(result.stderr)["error"])
        self.assertFalse(self.path.exists())

    def test_argument_errors_and_help(self):
        self.assertEqual(self.run_cli("get", "not-an-id").returncode, 2)
        help_result = self.run_cli("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("search", help_result.stdout)
