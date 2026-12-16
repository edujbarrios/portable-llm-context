"""Command-line tools for prompt generation and JSON context export."""
import argparse
import sys
from .core import export_context, load_context
from .prompts import export_prompt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prompt", help="Print the in-chat extraction prompt")
    convert = commands.add_parser("export", help="Convert a JSON context")
    convert.add_argument("input")
    convert.add_argument("--format", choices=("markdown", "json"), default="markdown")
    convert.add_argument("--output")
    convert.add_argument("--max-chars", type=int)
    convert.add_argument("--mode", choices=("standard", "compact"), default="standard")
    args = parser.parse_args()
    if args.command == "prompt":
        print(export_prompt())
        return
    try:
        result = export_context(
            load_context(args.input), format=args.format,
            path=args.output, max_chars=args.max_chars, mode=args.mode,
        )
        if args.output is None:
            print(result)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
