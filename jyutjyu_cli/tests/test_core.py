"""
Unit tests for Jyutjyu CLI core modules.
"""

import unittest
from jyutjyu_cli.core.models import (
    DictionaryEntry,
    DictionaryInfo,
    DictionaryMeta,
    Headword,
    Phonetic,
    Sense,
    Dialect,
    EntryType,
)
from jyutjyu_cli.core.search import SearchEngine
from jyutjyu_cli.core.output import (
    format_entry,
    to_json,
    strip_ansi,
)
from jyutjyu_cli.utils.opencc import to_simplified, to_traditional
from jyutjyu_cli.utils.jyutping import (
    normalize_jyutping,
    compare_jyutping,
    is_valid_jyutping,
)


class TestModels(unittest.TestCase):
    """Test data model classes."""

    def test_headword_from_dict(self):
        data = {
            "display": "你好",
            "search": "你好",
            "normalized": "你好",
            "is_placeholder": False
        }
        hw = Headword.from_dict(data)
        self.assertEqual(hw.display, "你好")
        self.assertEqual(hw.search, "你好")
        self.assertEqual(hw.normalized, "你好")
        self.assertFalse(hw.is_placeholder)

    def test_phonetic_from_dict(self):
        data = {
            "original": "nei5 hou2",
            "jyutping": ["nei5 hou2"]
        }
        p = Phonetic.from_dict(data)
        self.assertEqual(p.original, "nei5 hou2")
        self.assertEqual(p.jyutping, ["nei5 hou2"])

    def test_sense_from_dict(self):
        data = {
            "definition": "打招呼用語",
            "label": "動詞",
            "examples": [
                {"text": "你好嗎？", "translation": "How are you?"}
            ]
        }
        s = Sense.from_dict(data)
        self.assertEqual(s.definition, "打招呼用語")
        self.assertEqual(s.label, "動詞")
        self.assertEqual(len(s.examples), 1)
        self.assertEqual(s.examples[0].text, "你好嗎？")

    def test_dictionary_entry_from_dict(self):
        data = {
            "id": "test_001",
            "source_book": "測試詞典",
            "dialect": {"name": "廣州"},
            "headword": {
                "display": "你好",
                "search": "你好",
                "normalized": "你好",
                "is_placeholder": False
            },
            "phonetic": {
                "original": "nei5 hou2",
                "jyutping": ["nei5 hou2"]
            },
            "entry_type": "word",
            "senses": [
                {"definition": "打招呼用語"}
            ],
            "keywords": ["你好", "nei5hou2"]
        }
        entry = DictionaryEntry.from_dict(data)
        self.assertEqual(entry.id, "test_001")
        self.assertEqual(entry.source_book, "測試詞典")
        self.assertEqual(entry.headword.display, "你好")
        self.assertEqual(entry.entry_type, EntryType.WORD)
        self.assertEqual(len(entry.senses), 1)

    def test_dictionary_entry_to_dict(self):
        hw = Headword(display="你好", search="你好", normalized="你好")
        p = Phonetic(original="nei5 hou2", jyutping=["nei5 hou2"])
        d = Dialect(name="廣州")
        s = Sense(definition="打招呼用語")
        
        entry = DictionaryEntry(
            id="test_001",
            source_book="測試詞典",
            dialect=d,
            headword=hw,
            phonetic=p,
            entry_type=EntryType.WORD,
            senses=[s],
            keywords=["你好"],
            meta={}
        )
        
        result = entry.to_dict()
        self.assertEqual(result["id"], "test_001")
        self.assertEqual(result["headword"]["display"], "你好")

    def test_dictionary_info_from_dict(self):
        data = {
            "id": "test-dict",
            "name": {"zh-Hans": "測試詞典", "zh-Hant": "測試詞典"},
            "dialect": "廣州",
            "entries_count": 100,
            "file": "test.json"
        }
        info = DictionaryInfo.from_dict(data)
        self.assertEqual(info.id, "test-dict")
        self.assertEqual(info.get_localized_name(), "測試詞典")
        self.assertEqual(info.entries_count, 100)


class TestSearchEngine(unittest.TestCase):
    """Test search engine scoring."""

    def setUp(self):
        self.engine = SearchEngine()
        self.entries = [
            self._create_entry("id1", "你好", "nei5 hou2", ["你好"]),
            self._create_entry("id2", "你好嗎", "nei5 hou2 maa3", ["你好嗎"]),
            self._create_entry("id3", "早晨", "zou2 san4", ["早晨"]),
            self._create_entry("id4", "您好", "nei5 hou2", ["您好"]),
        ]

    def _create_entry(self, entry_id, headword, jyutping, keywords):
        hw = Headword(display=headword, search=headword, normalized=headword)
        p = Phonetic(original=jyutping, jyutping=[jyutping])
        d = Dialect(name="廣州")
        s = Sense(definition="測試釋義")
        return DictionaryEntry(
            id=entry_id,
            source_book="測試",
            dialect=d,
            headword=hw,
            phonetic=p,
            entry_type=EntryType.WORD,
            senses=[s],
            keywords=keywords,
            meta={}
        )

    def test_exact_match(self):
        results = self.engine.search(self.entries, "你好", limit=10)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].entry.headword.display, "你好")
        self.assertEqual(results[0].score, 100.0)

    def test_jyutping_match(self):
        results = self.engine.search(self.entries, "nei5 hou2", limit=10)
        self.assertTrue(len(results) >= 2)
        self.assertEqual(results[0].score, 70.0)

    def test_no_match(self):
        results = self.engine.search(self.entries, "xyz", limit=10)
        self.assertEqual(len(results), 0)


class TestOutputFormatting(unittest.TestCase):
    """Test output formatters."""

    def test_format_entry(self):
        entry = self._create_test_entry()
        output = format_entry(entry)
        self.assertIn("你好", output)
        self.assertIn("nei5 hou2", output)

    def test_format_entry_json(self):
        entry = self._create_test_entry()
        json_str = to_json(entry)
        self.assertIn('"id": "test_001"', json_str)
        self.assertIn('你好', json_str)

    def test_strip_ansi(self):
        text = "\033[1;33m你好\033[0m"
        result = strip_ansi(text)
        self.assertEqual(result, "你好")

    def _create_test_entry(self):
        hw = Headword(display="你好", search="你好", normalized="你好")
        p = Phonetic(original="nei5 hou2", jyutping=["nei5 hou2"])
        d = Dialect(name="廣州")
        s = Sense(definition="打招呼用語")
        return DictionaryEntry(
            id="test_001",
            source_book="測試詞典",
            dialect=d,
            headword=hw,
            phonetic=p,
            entry_type=EntryType.WORD,
            senses=[s],
            keywords=["你好"],
            meta=DictionaryMeta()
        )


class TestOpenCC(unittest.TestCase):
    """Test Chinese character conversion."""

    def test_to_simplified(self):
        result = to_simplified("你好們")
        self.assertEqual(result, "你好们")

    def test_to_traditional(self):
        result = to_traditional("你好们")
        self.assertEqual(result, "你好們")


class TestJyutping(unittest.TestCase):
    """Test jyutping utilities."""

    def test_normalize_jyutping(self):
        self.assertEqual(normalize_jyutping("NEI5 HOU2"), "nei5 hou2")
        self.assertEqual(normalize_jyutping("  nei5  hou2  "), "nei5 hou2")

    def test_compare_jyutping(self):
        self.assertTrue(compare_jyutping("nei5 hou2", "nei5 hou2"))
        self.assertTrue(compare_jyutping("nei5 hou2", "nei5 hou2", ignore_tone=True))
        self.assertFalse(compare_jyutping("nei5 hou2", "zou2 san4"))

    def test_is_valid_jyutping(self):
        self.assertTrue(is_valid_jyutping("nei5 hou2"))
        self.assertTrue(is_valid_jyutping("zou2 san4"))


if __name__ == "__main__":
    unittest.main()
