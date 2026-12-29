import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from search_script import search_strings_in_files


class SearchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.first = self.folder / "first.txt"
        self.first.write_text("Foo foo bar", encoding="utf-8")
        self.second = self.folder / "second.txt"
        self.second.write_text("bar", encoding="utf-8")

    def run_cli(self, folder, *queries):
        script = Path(__file__).resolve().parents[1] / "search_script.py"
        return subprocess.run(
            [sys.executable, str(script), str(folder), "--json", "--strings", *queries],
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_generator_reused_for_each_file_with_original_query_and_priority(self):
        queries = (item for item in ["none", "FOO", "BAR"])
        matches = search_strings_in_files(str(self.folder), queries, case_sensitive=False)
        self.assertCountEqual(
            matches, [("FOO", str(self.first), 2), ("BAR", str(self.second), 1)]
        )

    def test_empty_needle_rejected_even_after_a_valid_match(self):
        for queries in ([""], ["Foo", ""]):
            with self.subTest(queries=queries), self.assertRaises(ValueError):
                search_strings_in_files(str(self.folder), queries)

    def test_space_is_a_valid_literal_query(self):
        matches = search_strings_in_files(str(self.folder), [" "])
        self.assertEqual(matches, [(" ", str(self.first), 2)])

    def test_missing_folder(self):
        with self.assertRaises(FileNotFoundError):
            search_strings_in_files(str(self.folder / "missing"), ["Foo"])

    def test_file_instead_of_folder(self):
        with self.assertRaises(NotADirectoryError):
            search_strings_in_files(str(self.first), ["Foo"])

    def test_cli_bad_inputs_report_errors_without_success_json(self):
        for folder, query, hint in (
            (self.folder / "missing", "Foo", "missing"),
            (self.first, "Foo", "first.txt"),
            (self.folder, "", "empty"),
        ):
            with self.subTest(folder=folder, query=query):
                result = self.run_cli(folder, query)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(hint, result.stderr.lower())
                self.assertNotIn("Traceback", result.stderr)

    def test_valid_no_match_still_returns_json_array(self):
        result = self.run_cli(self.folder, "absent")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
