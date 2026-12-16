# Portable LLM Context

**Different models. Same knowledge.**

[![PyPI](https://img.shields.io/pypi/v/portable-llm-context?logo=pypi&logoColor=white)](https://pypi.org/project/portable-llm-context/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

### Tested on

[![Claude](https://img.shields.io/badge/Tested%20on-Claude-D97757?logo=claude&logoColor=white)](https://claude.ai/)
[![Claude Code](https://img.shields.io/badge/Tested%20on-Claude%20Code-D97757?logo=claude&logoColor=white)](https://claude.com/product/claude-code)
[![OpenAI Codex](https://img.shields.io/badge/Tested%20on-OpenAI%20Codex-111111)](https://openai.com/codex/)

Compatibility is based on maintainer testing; package installation depends on the host's Python and network permissions.

> **OpenAI compatibility:** Tested successfully in Codex. The standard ChatGPT chat environment is currently unsupported for the Python-based workflow: installation from PyPI failed in our tests due to network/package availability restrictions. A manual text handoff remains possible, but it does not execute this library.

An open-source Python library for transferring structured context between LLM conversations. No extra API keys, no external services, and no runtime dependencies.

> Alpha (0.3.0). Package installation requires a published version and a compatible Python environment.

## Transfer your context in one prompt

Copy this entire block into a supported chat or coding agent (Claude, Claude Code, or Codex):

```text
Extract the relevant context from this conversation for another LLM.
Use only accessible conversation content. Preserve goals, facts, decisions,
constraints, preferences, references, open questions and next steps.
Omit secrets and unnecessary personal data. Do not invent missing information.

Run the following Python code, constructing the context dictionary from
the conversation (summary is a string; optional source is a string; goals,
facts, decisions, constraints, preferences, artifacts, open_questions and
next_steps are lists of strings).

!pip install portable-llm-context

from portable_llm_context import export
print(export(context))

Return the result in one copyable code block. If installation fails, report
the error and offer a clearly labeled manual handoff.
```

Copy the resulting text into a new chat. No terminal or manual dictionary
construction is needed from the user. The source LLM must supply the
context; Python cannot access chat history on its own. Some chat sandboxes
cannot install external packages. In terminal-based agents, use
`python -m pip install portable-llm-context` instead of notebook-style `!pip`
if needed. Review the result before sharing it.

## Python API (optional)

```bash
pip install portable-llm-context
```

```python
from portable_llm_context import export

# Fictional example
context = {
    "summary": "Plan a three-day visit to Lisbon.",
    "goals": ["Explore the city on foot"],
    "constraints": ["Budget below EUR 400"],
    "next_steps": ["Choose accommodation"],
}

print(export(context))
export(context, path="context.md")
export(context, format="json", path="context.json")
```

Privacy filtering is enabled by default for `export(context)`. It masks
recognizable email addresses, private-key blocks, URL credentials,
selected secret query parameters, bearer tokens, JWT-like tokens and
selected credential patterns. It is not a comprehensive PII detector. Use `privacy=False` only when appropriate.
`max_chars` enforces a hard character budget without silent truncation.
Calling `export()` without context returns an extraction prompt, not
conversation data. The original `export_context` API remains compatible
and does not automatically redact data.

## Compact exports (optional)

Reduce formatting overhead without discarding supplied context:

```python
print(export(context, mode="compact"))
print(export(context, format="json", mode="compact"))
```

Compact Markdown reduces blank lines around headings. Compact JSON removes
indentation and empty optional fields while retaining all populated fields;
it can be loaded by the same JSON API. Use `max_chars` to enforce a hard
character budget after redaction and formatting. No semantic compression,
token counting, or guaranteed token savings are claimed.

## Combine context

```python
from portable_llm_context import export, merge_contexts

combined = merge_contexts(
    {"summary": "Fictional travel plan", "goals": ["Visit a museum"]},
    {"summary": "Fictional budget plan", "constraints": ["Budget EUR 400"]},
)
print(export(combined))
```

Exact duplicates within sections are removed. Conflicting claims are
preserved for review rather than automatically reconciled.

## Development

```bash
git clone https://github.com/edujbarrios/portable-llm-context.git
cd portable-llm-context
python -m pip install -e .
python -m unittest discover -s tests -v
```

The optional CLI remains available for developers. Run
`portable-llm-context --help` for details. The JSON-to-Markdown command
also accepts `--mode compact`. For default privacy filtering use the
`export()` Python API.

## Limitations

The source LLM performs semantic extraction; the package validates,
deduplicates, applies optional heuristic redaction and serializes explicit
data. It does not retrieve inaccessible chat history, guarantee full recall,
perform semantic compression, or guarantee protection against prompt injection.
No telemetry or additional API calls are implemented.

## License

MIT — see [LICENSE](LICENSE). Contributions are welcome.
