"""Regression tests for compact exports and expanded privacy filtering."""
import json
import tempfile
import unittest
from pathlib import Path

from portable_llm_context import Context, export, export_context, load_context


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.context = Context("Fictional research plan", source="Example",
                               facts=["A café", "Multiline\nfact"],
                               constraints=["Keep the evidence"])

    def test_compact_json_roundtrip(self):
        standard = export_context(self.context, format="json")
        compact = export_context(self.context, format="json", mode="compact")
        self.assertLess(len(compact), len(standard))
        self.assertNotIn("goals", json.loads(compact))
        self.assertEqual(Context.from_dict(json.loads(compact)), self.context)

    def test_compact_markdown_retains_content(self):
        standard = export_context(self.context)
        compact = export_context(self.context, mode="compact")
        self.assertLess(len(compact), len(standard))
        for value in ("Fictional research plan", "Example", "A café",
                      "Multiline\n  fact", "Keep the evidence"):
            self.assertIn(value, compact)

    def test_character_budget_applied_after_compaction(self):
        compact = export(self.context, format="json", mode="compact")
        self.assertEqual(export(self.context, format="json", mode="compact",
                                max_chars=len(compact)), compact)
        with self.assertRaises(ValueError):
            export(self.context, format="json", mode="compact",
                   max_chars=len(compact) - 1)

    def test_compact_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "compact.json"
            export(self.context, format="json", mode="compact", path=path)
            self.assertEqual(load_context(path), self.context)

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            export(self.context, mode="unknown")
        with self.assertRaises(ValueError):
            export(mode="compact")


class PrivacyTests(unittest.TestCase):
    def test_private_key_block(self):
        data = {"summary": "Example",
                "artifacts": ["-----BEGIN RSA PRIVATE KEY-----\n"
                              "fictional-key-material\n"
                              "-----END RSA PRIVATE KEY-----\nKeep this note"]}
        result = export(data)
        self.assertNotIn("fictional-key-material", result)
        self.assertIn("[PRIVATE_KEY_REDACTED]", result)
        self.assertIn("Keep this note", result)

    def test_url_credentials_and_query(self):
        data = {"summary": "https://demo:fake-pass@example.org/a?token=abc123&lang=en"}
        result = export(data)
        self.assertNotIn("fake-pass", result)
        self.assertNotIn("abc123", result)
        self.assertIn("example.org/a", result)
        self.assertIn("lang=en", result)

    def test_json_like_secrets_and_jwt(self):
        data = {"summary": 'Example "client_secret": "fake-secret-value"',
                "facts": ["eyJhbGciOiJub25lIn0.eyJzdWIiOiJkZW1vIn0.signature"]}
        result = export(data, format="json", mode="compact")
        self.assertNotIn("fake-secret-value", result)
        self.assertNotIn("eyJhbGci", result)
        self.assertIn("[TOKEN_REDACTED]", result)
        self.assertIn("[SECRET_REDACTED]", result)

    def test_privacy_opt_out_preserves_input(self):
        data = {"summary": "https://demo:fake-pass@example.org/a?token=abc123"}
        self.assertIn("fake-pass", export(data, privacy=False))
        self.assertIn("abc123", export(data, privacy=False))


if __name__ == "__main__":
    unittest.main()
