"""Tests for paste-ready JSON import and export inspection."""
import json
import tempfile
import unittest
from pathlib import Path

from portable_llm_context import (
    Context, export, inspect_context, load_context, merge_contexts, parse_context,
)


class ImportTests(unittest.TestCase):
    def test_pasted_json_roundtrip(self):
        value = Context("Plan a fictional visit", facts=["Café", "Museum"])
        self.assertEqual(parse_context(value.to_json()), value)
        self.assertEqual(parse_context(value.to_json(compact=True)), value)
        self.assertEqual(export(value.to_json()), export(value))

    def test_duplicate_keys_rejected(self):
        for text in ('{"summary":"first","summary":"second"}',
                     '{"summary":"x","facts":[{"a":1,"a":2}]}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_context(text)

    def test_invalid_input_rejected(self):
        for text in ('[]', '{"summary":""}', '{"summary":"x","unknown":1}',
                     '{"summary":"x","schema_version":"2"}', 'not json', 1):
            with self.subTest(text=text), self.assertRaises((ValueError, TypeError)):
                parse_context(text)

    def test_load_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "context.json"
            path.write_text('{"summary":"a","summary":"b"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_context(path)

    def test_merge_accepts_json_text(self):
        first = Context("First", facts=["Shared"])
        combined = merge_contexts(first.to_json(), {"summary": "Second",
                                                    "facts": ["Shared", "New"]})
        self.assertEqual(combined.facts, ("Shared", "New"))
        self.assertIn("Second", combined.summary)

    def test_import_uses_default_privacy(self):
        result = export('{"summary":"Contact demo@example.org"}')
        self.assertNotIn("demo@example.org", result)


class InspectionTests(unittest.TestCase):
    def test_metrics_match_actual_serialization(self):
        context = Context("Café", goals=["Visit museum"], facts=["Budget EUR 30"])
        for fmt in ("markdown", "md", "json"):
            with self.subTest(format=fmt):
                report = inspect_context(context, format=fmt)
                standard = export(context, format=fmt)
                compact = export(context, format=fmt, mode="compact")
                self.assertEqual(report["standard_chars"], len(standard))
                self.assertEqual(report["compact_chars"], len(compact))
                self.assertEqual(report["standard_bytes"], len(standard.encode("utf-8")))
                self.assertEqual(report["compact_bytes"], len(compact.encode("utf-8")))
                self.assertEqual(report["chars_saved"], len(standard) - len(compact))
                self.assertEqual(report["total_items"], 2)

    def test_report_contains_no_context_strings(self):
        context = {"summary": "Contact demo@example.org",
                   "facts": ["synthetic private note"]}
        report = inspect_context(context, format="json")
        self.assertNotIn("demo@example.org", json.dumps(report))
        self.assertNotIn("synthetic private note", json.dumps(report))
        self.assertEqual(report["standard_chars"], len(export(context, format="json")))
        self.assertEqual(inspect_context(context, privacy=False)["standard_chars"],
                         len(export(context, privacy=False)))

    def test_invalid_options(self):
        with self.assertRaises(TypeError):
            inspect_context({"summary": "x"}, privacy=1)
        with self.assertRaises(ValueError):
            inspect_context({"summary": "x"}, format="xml")


if __name__ == "__main__":
    unittest.main()
