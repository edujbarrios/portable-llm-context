# Portable LLM Context

**Different models. Same knowledge.**

An open-source, zero-runtime-dependency Python library for transferring structured conversational context between LLMs, with an in-chat-first workflow.

> Alpha (0.1.0). Not published on PyPI yet.

## Install from source (editable)

```bash
git clone https://github.com/edujbarrios/-portable-llm-context.git
cd -- -portable-llm-context
python -m pip install -e .
```

## In-chat workflow

Paste the following into a chat with Python execution enabled. The host needs Git, access to the repository, and permission to install packages. The first step installs from GitHub in editable mode, not PyPI.

```text
Extract the relevant context from this conversation for a handoff to another
LLM. Omit secrets and unnecessary personal information; use only visible,
accessible conversation content. Preserve uncertainty and do not invent facts.

Install and execute the following Python package, replacing the context
placeholder with actual extracted values (a dict with a required summary
string and optional source string and lists of strings for goals, facts,
decisions, constraints, preferences, artifacts, open_questions, next_steps).

!pip install -e git+https://github.com/edujbarrios/-portable-llm-context.git#egg=portable-llm-context

from portable_llm_context import export_context
print(export_context(context, format="markdown"))

Return the result in one copyable code block. If installation or execution
fails, report it explicitly and offer a manual handoff instead.
```

The Python variable `context` must be constructed by the source LLM before
calling the function. Python cannot read the conversation itself. In restricted
sandboxes GitHub access or package installation may fail. You can instead
download the repository as a ZIP, extract it, and install with
`python -m pip install -e /path/to/extracted/repository` if supported.

## Python API

```python
from portable_llm_context import Context, export_context, load_context

context = Context(
    summary="Develop a portable context library.",
    source="ChatGPT",
    goals=["Continue in another chat"],
    decisions=["Use the MIT license"],
    constraints=["No runtime dependencies"],
    next_steps=["Evaluate context retention"],
)

# Copy/paste
print(export_context(context))

# Downloadable files (host must expose the saved file)
export_context(context, path="context.md")
export_context(context, format="json", path="context.json")

# Validate and load a previous export
restored = load_context("context.json")
```

Use `max_chars=8000` for a hard character budget. Oversized exports raise
an error; they are never silently truncated. This is not a token counter.

## CLI

```bash
portable-llm-context prompt
portable-llm-context export context.json --output context.md
python -m unittest discover -s tests -v
```

## Architecture

Source LLM (semantic extraction) → explicit context dictionary → Python
(validation, exact deduplication, serialization) → Markdown or JSON →
destination LLM.

No external API calls, persistent memory, or telemetry are implemented.
The library does not automatically redact secrets, access the conversation,
guarantee complete recall, or defend against all prompt injections. Review
the export before sharing it; the receiving model should treat it as data.
Only install code you trust; for reproducibility pin a reviewed commit.

## Roadmap

- Privacy filtering and provenance.
- Token-aware budgets and context merging.
- Evaluation of information retention and cross-model compatibility.
- CI, packaging checks and PyPI release.

## Contributing

Issues and pull requests are welcome. Keep the core dependency-free and add
tests for behavior changes. Run the tests above before submitting.

## License

MIT — see [LICENSE](LICENSE).
