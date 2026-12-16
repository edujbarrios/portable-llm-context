import json
import tempfile
import unittest
from pathlib import Path

from portable_llm_context import Context, export_context, export_prompt, load_context


class ContextTests(unittest.TestCase):
    def test_markdown_and_unicode(self):
        result = export_context({"summary": "Conversación", "goals": ["Continuar"]})
        self.assertIn("Conversación", result)
        self.assertIn("- Continuar", result)

    def test_deduplication(self):
        context = Context("summary", facts=["A", " A ", "B"])
        self.assertEqual(context.facts, ("A", "B"))

    def test_roundtrip(self):
        context = Context("summary", decisions=["MIT"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "context.json"
            result = export_context(context, format="json", path=path)
            self.assertEqual(json.loads(result)["schema_version"], "1.0")
            self.assertEqual(load_context(path), context)

    def test_invalid_input(self):
        for data in ({}, {"summary": " "}, {"summary": "x", "facts": "a"},
                     {"summary": "x", "extra": 1},
                     {"summary": "x", "schema_version": "9"}):
            with self.subTest(data=data), self.assertRaises((ValueError, TypeError)):
                export_context(data)

    def test_budget_does_not_write(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "context.md"
            with self.assertRaises(ValueError):
                export_context({"summary": "long"}, path=path, max_chars=1)
            self.assertFalse(path.exists())

    def test_formats(self):
        self.assertEqual(export_context({"summary": "x"}, format="md"),
                         export_context({"summary": "x"}))
        with self.assertRaises(ValueError):
            export_context({"summary": "x"}, format="xml")

    def test_prompt(self):
        self.assertIn("print(export(context))", export_prompt())


if __name__ == "__main__":
    unittest.main()
