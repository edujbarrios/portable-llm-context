"""Lossless embedding of explicitly available image files (no network access)."""
import base64
import binascii
from pathlib import Path

MAX_IMAGE_BYTES = 10 * 1024 * 1024
_MAX_ENCODED = 4 * ((MAX_IMAGE_BYTES + 2) // 3)


def _mime(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Unsupported image signature (expected PNG, JPEG, GIF or WebP)")


def image_from_file(path):
    """Return a data URI from an explicit local image path, at most 10 MiB.

    Checks the format signature, not full image decodability. Never fetches
    remote URLs or discovers files. Review image contents before sharing.
    """
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("Image exceeds 10 MiB")
    return "data:" + _mime(data) + ";base64," + base64.b64encode(data).decode("ascii")


def _images(values):
    if not isinstance(values, (list, tuple)):
        raise TypeError("images must be a list or tuple of image data URIs")
    result = []
    for value in values:
        if not isinstance(value, str):
            raise TypeError("Each image must be a data URI string")
        prefix, sep, payload = value.partition(",")
        if not sep or prefix not in (
            "data:image/png;base64", "data:image/jpeg;base64",
            "data:image/gif;base64", "data:image/webp;base64",
        ):
            raise ValueError("Expected a supported base64 image data URI")
        if len(payload) > _MAX_ENCODED:
            raise ValueError("Image exceeds 10 MiB")
        try:
            data = base64.b64decode(payload, validate=True)
        except (ValueError, binascii.Error):
            raise ValueError("Invalid image base64") from None
        if len(data) > MAX_IMAGE_BYTES:
            raise ValueError("Image exceeds 10 MiB")
        if prefix != "data:" + _mime(data) + ";base64":
            raise ValueError("Image MIME type does not match signature")
        if base64.b64encode(data).decode("ascii") != payload:
            raise ValueError("Image base64 must be canonical")
        result.append(value)
    return tuple(dict.fromkeys(result))
