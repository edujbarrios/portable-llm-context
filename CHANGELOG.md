# Changelog

## 0.5.0

- Add optional lossless image data URIs and `image_from_file()` for explicitly accessible PNG, JPEG, GIF and WebP files.
- Preserve images in Markdown, JSON, compact exports, imports and context merging.
- Validate base64, image signatures and per-image size; include image payloads in export budgets and inspection.
- Extend the extraction prompt with safe file-access and missing-image guidance. No automatic chat-history or image retrieval is claimed.
- Keep text-only context schema 1.0 output unchanged; older readers cannot import the new optional image field.

## 0.4.0

- Import pasted JSON with `parse_context()` and directly through `export()` and `merge_contexts()`.
- Reject duplicate JSON object keys to prevent silent overwrites.
- Add `inspect_context()` for section counts and measured character and UTF-8 byte sizes of standard and compact exports.
- Strengthen extraction guidance for identifiers, uncertainty and completed work.
- Reorganize the README around the one-prompt workflow, compatibility, examples and contributions.
- Add nine regression tests and project metadata links.

## 0.3.0

- Add lossless compact Markdown and JSON serialization.
- Support compact exports with the existing hard character budget and JSON loader.
- Extend heuristic redaction to private-key blocks, URL credentials,
  selected secret query parameters, JWT-like tokens and additional credential labels.
- Improve the reusable prompt for terminal-based coding agents.
- Add regression tests for privacy, compact output and round-trip compatibility.
- Remove Python-version and monthly-download badges from the README.

## 0.2.0

- Initial published release: structured context, simplified export API,
  Markdown and JSON, heuristic redaction, exact deduplication and context merging.
