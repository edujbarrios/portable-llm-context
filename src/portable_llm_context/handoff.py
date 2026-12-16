"""Small, in-chat-first API and deterministic privacy helpers."""
import re
from .core import Context, SECTIONS, export_context
from .prompts import export_prompt

_PATTERNS = (
    (re.compile(r"(?i)\bBearer[ \t]+[A-Za-z0-9._~+/\-=]{8,}"), "Bearer [REDACTED]"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}|AKIA[A-Z0-9]{16})\b"), "[SECRET_REDACTED]"),
    (re.compile(r"(?i)(\b(?:api[_ -]?key|password|passwd|secret|access[_ -]?token)\b[ \t]*[:=][ \t]*)(?:\"[^\"\r\n]+\"|'[^'\r\n]+'|[^\s,;]+)"), r"\1[SECRET_REDACTED]"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "[EMAIL_REDACTED]"),
)


def _redact(value):
    for pattern, replacement in _PATTERNS:
        value = pattern.sub(replacement, value)
    return value


def _context(value):
    return value if isinstance(value, Context) else Context.from_dict(value)


def _private(context):
    data = context.to_dict()
    for key in ("summary", "source"):
        data[key] = _redact(data[key])
    for key, _ in SECTIONS:
        data[key] = [_redact(item) for item in data[key]]
    return Context.from_dict(data)


def export(context=None, *, format="markdown", path=None, privacy=True,
           max_chars=None):
    """Return copyable context, or extraction instructions if no context is supplied.

    A source LLM must supply the actual context. Privacy filtering is heuristic
    and cannot guarantee that all sensitive information is removed.
    """
    if type(privacy) is not bool:
        raise TypeError("privacy must be a bool")
    if context is None:
        if path is not None or format != "markdown" or max_chars is not None or not privacy:
            raise ValueError("Supply context before selecting export options")
        return export_prompt()
    context = _context(context)
    if privacy:
        context = _private(context)
    return export_context(context, format=format, path=path, max_chars=max_chars)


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
        **{field: tuple(item for value in values for item in getattr(value, field))
           for field, _ in SECTIONS},
    )
