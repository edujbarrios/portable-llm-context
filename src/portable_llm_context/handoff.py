"""Small, in-chat-first API and deterministic privacy helpers."""
import re
from .core import Context, SECTIONS, export_context, parse_context
from .prompts import export_prompt

_PATTERNS = (
    # Process multiline private keys before individual credential patterns.
    (re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----[\s\S]*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY-----|$)"), "[PRIVATE_KEY_REDACTED]"),
    (re.compile(r"(?i)(\b[a-z][a-z0-9+.-]*://)[^/\s@]+:[^/\s@]+@"), r"\1[USERINFO_REDACTED]@"),
    (re.compile(r"(?i)([?&](?:api[_-]?key|access[_-]?token|token|password|secret|signature|x-amz-signature)=)[^&#\s]+"), r"\1[SECRET_REDACTED]"),
    (re.compile(r"(?i)\bBearer[ \t]+[A-Za-z0-9._~+/\-=]{8,}"), "Bearer [REDACTED]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"), "[TOKEN_REDACTED]"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b"), "[SECRET_REDACTED]"),
    (re.compile(r"""(?i)(\b(?:api[_ -]?key|password|passwd|secret|access[_ -]?token|refresh[_ -]?token|client[_ -]?secret)\b["']?[ \t]*[:=][ \t]*)(?:"[^"\r\n]*"|'[^'\r\n]*'|[^\s,;&#]+)"""), r"\1[SECRET_REDACTED]"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "[EMAIL_REDACTED]"),
)


def _redact(value):
    for pattern, replacement in _PATTERNS:
        value = pattern.sub(replacement, value)
    return value


def _context(value):
    if isinstance(value, Context):
        return value
    if isinstance(value, str):
        return parse_context(value)
    return Context.from_dict(value)


def _private(context):
    data = context.to_dict()
    for key in ("summary", "source"):
        data[key] = _redact(data[key])
    for key, _ in SECTIONS:
        data[key] = [_redact(item) for item in data[key]]
    # Binary image data is deliberately not altered by text redaction.
    return Context.from_dict(data)


def export(context=None, *, format="markdown", path=None, privacy=True,
           max_chars=None, mode="standard"):
    """Return copyable context, or extraction instructions if no context is supplied.

    Accept a Context, mapping, or serialized JSON string. A source LLM must
    supply the actual context. Privacy filtering is heuristic and cannot
    guarantee that all sensitive information is removed. Explicitly supplied
    images are preserved verbatim; privacy filtering cannot redact pixels or
    embedded metadata.
    """
    if type(privacy) is not bool:
        raise TypeError("privacy must be a bool")
    if context is None:
        if (path is not None or format != "markdown" or max_chars is not None
                or not privacy or mode != "standard"):
            raise ValueError("Supply context before selecting export options")
        return export_prompt()
    context = _context(context)
    if privacy:
        context = _private(context)
    return export_context(context, format=format, path=path,
                          max_chars=max_chars, mode=mode)


def inspect_context(context, *, format="markdown", privacy=True):
    """Measure standard and compact exports without returning context contents.

    Counts describe the supplied, optionally redacted context only; they
    are not estimates of conversation length or tokenizer usage.
    """
    if type(privacy) is not bool:
        raise TypeError("privacy must be a bool")
    value = _context(context)
    if privacy:
        value = _private(value)
    standard = export_context(value, format=format)
    compact = export_context(value, format=format, mode="compact")
    fields = {field: len(getattr(value, field)) for field, _ in SECTIONS}
    if value.images:
        fields["images"] = len(value.images)
    return {
        "format": "markdown" if format == "md" else format,
        "privacy_enabled": privacy,
        "section_counts": fields,
        "total_items": sum(fields.values()),
        "standard_chars": len(standard),
        "compact_chars": len(compact),
        "standard_bytes": len(standard.encode("utf-8")),
        "compact_bytes": len(compact.encode("utf-8")),
        "chars_saved": len(standard) - len(compact),
    }


def merge_contexts(*contexts):
    """Combine explicit contexts without guessing which conflicting claim is true.

    Each source summary is retained; section entries are deduplicated exactly.
    Review the result for contradictions. No semantic reconciliation is claimed.
    """
    if not contexts:
        raise ValueError("At least one context is required")
    values = [_context(value) for value in contexts]
    if len(values) == 1:
        return values[0]
    return Context(
        summary="\n\n".join(
            f"Context {index} ({value.source or 'unspecified source'}):\n{value.summary}"
            for index, value in enumerate(values, 1)
        ),
        source="Multiple contexts",
        images=tuple(image for value in values for image in value.images),
        **{field: tuple(item for value in values for item in getattr(value, field))
           for field, _ in SECTIONS},
    )
