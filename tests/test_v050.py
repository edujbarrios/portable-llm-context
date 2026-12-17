"""Regression tests for lossless, explicit image handoffs."""
import base64
import json
import tempfile
import unittest
from pathlib import Path

from portable_llm_context import (
    Context, export, image_from_file, inspect_context, merge_contexts,
    parse_context, load_context, export_prompt,
)
from portable_llm_context.images import MAX_IMAGE_BYTES

# A tiny PNG fixture, independent of external packages.
PAYLOAD = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jfYQAAAAASUVORK5CYII="
PNG = base64.b64decode(PAYLOAD)
URI = "data:image/png;base64," + PAYLOAD


class ImageTests(unittest.TestCase):
    def test_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "image.png"
            path.write_bytes(PNG)
            self.assertEqual(image_from_file(path), URI)
            data = Context("Design", images=[image_from_file(path)])
            out = Path(folder) / "context.json"
            export(data, format="json", path=out)
            self.assertEqual(load_context(out), data)
            self.assertEqual(base64.b64decode(load_context(out).images[0].split(",")[1]), PNG)

    def test_formats_and_privacy(self):
        data = {"summary": "Contact example@example.org", "images": [URI]}
        for mode in ("standard", "compact"):
            result = export(data, format="json", mode=mode)
            self.assertEqual(parse_context(result).images, (URI,))
            self.assertNotIn("example@example.org", result)
            self.assertIn(URI, export(data, mode=mode))

    def test_merge_and_dedup(self):
        first = Context("First", images=[URI, URI])
        second = Context("Second", images=[URI])
        self.assertEqual(merge_contexts(first, second).images, (URI,))

    def test_invalid_images(self):
        for value in ("https://example.org/a.png", "data:image/png;base64,!",
                      URI.replace("image/png", "image/jpeg"),
                      "data:image/png;base64,YQ==", 123):
            with self.subTest(value=value), self.assertRaises((ValueError, TypeError)):
                Context("Design", images=[value])
        with self.assertRaises(TypeError):
            Context("Design", images=URI)

    def test_other_image_signatures(self):
        for mime, data in (("jpeg", b"\xff\xd8\xff"), ("gif", b"GIF89a"),
                           ("webp", b"RIFF\x00\x00\x00\x00WEBP")):
            uri = "data:image/" + mime + ";base64," + base64.b64encode(data).decode("ascii")
            self.assertEqual(Context("Example", images=[uri]).images, (uri,))

    def test_size_limits_and_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "image.png"
            with self.assertRaises(FileNotFoundError):
                image_from_file(path)
            with path.open("wb") as stream:
                stream.write(PNG)
                stream.truncate(MAX_IMAGE_BYTES + 1)
            with self.assertRaises(ValueError):
                image_from_file(path)
        with self.assertRaises(ValueError):
            Context("Example", images=["data:image/png;base64," + "A" * (4 * ((MAX_IMAGE_BYTES + 2) // 3) + 4)])

    def test_budget_and_inspection(self):
        data = {"summary": "Design", "images": [URI]}
        result = export(data, format="json")
        self.assertEqual(inspect_context(data, format="json")["standard_chars"], len(result))
        self.assertEqual(inspect_context(data)["section_counts"]["images"], 1)
        with self.assertRaises(ValueError):
            export(data, format="json", max_chars=len(result) - 1)

    def test_legacy_and_prompt(self):
        self.assertNotIn("images", json.loads(export({"summary": "Text"}, format="json")))
        self.assertIn("image_from_file", export_prompt())


if __name__ == "__main__":
    unittest.main()
