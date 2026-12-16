import json
import tempfile
import unittest
from pathlib import Path

from portable_llm_context import Context, export, merge_contexts


class HandoffTests(unittest.TestCase):
    def test_no_context_returns_prompt(self):
        self.assertIn("!pip install portable-llm-context", export())
        self.assertIn("dictionary", export())

    def test_privacy_default(self):
        data = {"summary": "Contact example@example.com",
                "facts": ["api_key=synthetic-example-secret",
                          "Bearer abcdefgh12345678"]}
        result = export(data, format="json")
        self.assertNotIn("example@example.com", result)
        self.assertNotIn("synthetic-example-secret", result)
        self.assertNotIn("abcdefgh12345678", result)
        self.assertIn("[EMAIL_REDACTED]", result)
        self.assertIn("[SECRET_REDACTED]", result)
        self.assertIn("example@example.com", data["summary"])

    def test_privacy_opt_out(self):
        self.assertIn("example@example.com",
                      export({"summary": "example@example.com"}, privacy=False))

    def test_merge_retains_conflicts(self):
        a = Context("First", source="A", decisions=["Use X"], facts=["Shared"])
        b = Context("Second", source="B", decisions=["Use Y"], facts=["Shared"])
        merged = merge_contexts(a, b)
        self.assertEqual(merged.facts, ("Shared",))
        self.assertEqual(merged.decisions, ("Use X", "Use Y"))
        self.assertIn("First", merged.summary)
        self.assertIn("Second", merged.summary)

    def test_merge_empty(self):
        with self.assertRaises(ValueError):
            merge_contexts()

    def test_file_export_and_budget(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "context.json"
            with self.assertRaises(ValueError):
                export({"summary": "hello"}, path=path, max_chars=1)
            self.assertFalse(path.exists())
            result = export({"summary": "hello"}, format="json", path=path)
            self.assertEqual(path.read_text(encoding="utf-8"), result)
            self.assertEqual(json.loads(result)["summary"], "hello")

    def test_no_context_options_rejected(self):
        with self.assertRaises(ValueError):
            export(path="context.md")

    def test_invalid_privacy(self):
        with self.assertRaises(TypeError):
            export({"summary": "hello"}, privacy="false")


if __name__ == "__main__":
    unittest.main()
