"""
End-to-end tests for Jyutjyu CLI.

Tests the full CLI workflow with real dictionary data.
"""

import unittest
import subprocess
import sys
import os
from pathlib import Path


DATA_DIR = Path(__file__).parent.parent.parent.parent / "Jyutjyu" / "public" / "dictionaries"


def has_data_dir():
    return DATA_DIR.exists() and (DATA_DIR / "index.json").exists()


@unittest.skipUnless(has_data_dir(), f"Data directory not found: {DATA_DIR}")
class TestE2E(unittest.TestCase):
    """End-to-end tests with real data."""

    @classmethod
    def setUpClass(cls):
        cls.cli_cmd = [
            sys.executable, "-m", "jyutjyu_cli.cli",
            "-d", str(DATA_DIR)
        ]

    def _run_cli(self, *args):
        cmd = self.cli_cmd + list(args)
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        return result

    def test_help(self):
        result = self._run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("search", result.stdout)
        self.assertIn("entry", result.stdout)
        self.assertIn("dict", result.stdout)

    def test_dict_list(self):
        result = self._run_cli("dict", "list")
        self.assertEqual(result.returncode, 0)
        self.assertIn("gz-practical-classified", result.stdout)

    def test_search_headword(self):
        result = self._run_cli("search", "你好", "--limit", "5")
        self.assertEqual(result.returncode, 0)
        self.assertIn("你好", result.stdout)

    def test_search_jyutping(self):
        result = self._run_cli("search", "nei5 hou2", "--limit", "5")
        self.assertEqual(result.returncode, 0)
        self.assertTrue("你好" in result.stdout or "nei5 hou2" in result.stdout.lower())

    def test_search_json_output(self):
        result = self._run_cli("--json", "search", "你好", "--limit", "1")
        self.assertEqual(result.returncode, 0)
        self.assertIn('"results"', result.stdout)

    def test_entry_by_id(self):
        result = self._run_cli("entry", "gz-practical-classified_000001")
        self.assertEqual(result.returncode, 0)
        self.assertIn("哋", result.stdout)

    def test_word_lookup(self):
        result = self._run_cli("word", "你好")
        self.assertEqual(result.returncode, 0)

    def test_suggest(self):
        result = self._run_cli("suggest", "你", "--limit", "5")
        self.assertEqual(result.returncode, 0)

    def test_random(self):
        result = self._run_cli("random", "--count", "3")
        self.assertEqual(result.returncode, 0)

    def test_browse(self):
        result = self._run_cli("browse", "--limit", "10")
        self.assertEqual(result.returncode, 0)

    def test_browse_with_initial(self):
        result = self._run_cli("browse", "--initial", "n", "--limit", "5")
        self.assertEqual(result.returncode, 0)


@unittest.skipUnless(has_data_dir(), f"Data directory not found: {DATA_DIR}")
class TestClientWithRealData(unittest.TestCase):
    """Test client with real dictionary data."""

    def test_load_index(self):
        from jyutjyu_cli.core.client import JyutjyuClient, ClientConfig
        
        config = ClientConfig(data_dir=str(DATA_DIR))
        client = JyutjyuClient(config)
        
        dicts = client.get_dictionaries()
        self.assertTrue(len(dicts) > 0)
        
        gz_dict = next((d for d in dicts if d.id == "gz-practical-classified"), None)
        self.assertIsNotNone(gz_dict)
        self.assertEqual(gz_dict.entries_count, 7549)

    def test_search(self):
        from jyutjyu_cli.core.client import JyutjyuClient, ClientConfig
        
        config = ClientConfig(data_dir=str(DATA_DIR))
        client = JyutjyuClient(config)
        
        response = client.search("你好", limit=5)
        self.assertTrue(response.total > 0)
        self.assertTrue(len(response.results) > 0)
        self.assertEqual(response.query, "你好")


if __name__ == "__main__":
    unittest.main()
