"""Portable context handoffs with no runtime dependencies."""
from .core import Context, export_context, load_context, parse_context
from .prompts import export_prompt
from .handoff import export, merge_contexts, inspect_context

from .images import image_from_file

__version__ = "0.5.0"
__all__ = ["Context", "export_context", "load_context", "parse_context",
           "export_prompt", "export", "merge_contexts", "inspect_context", "image_from_file"]
