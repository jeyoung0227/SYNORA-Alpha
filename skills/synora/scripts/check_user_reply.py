"""Check a researcher-facing draft for links before sending it."""

import argparse
import re
import sys
from pathlib import Path


LINK = re.compile(
    r"\[[^\]\n]+\]\s*(?:\([^\n]+\)|\[[^\]\n]*\])|(?:https?://|file://|www\.|\bdoi\.org/)\S+|<a\s+[^>]*href\s*=",
    re.I,
)
REFERENCE = re.compile(r"^\s*\[[^\]]+\]:\s*\S")
TRAILING_LINK = re.compile(r"(?:\[[^\]]+\]\([^()\n]+\)|<?https?://[^\s<>]+>?)", re.I)
ORCA_VISUAL = re.compile(r"^\s*::orca-visual\{")


def violations(draft, allow_trailing_links=False):
    """Return line numbers for unsupported links and require an explanation."""
    lines = draft.splitlines()
    last = len(lines)
    if allow_trailing_links:
        while last and (not lines[last - 1].strip() or TRAILING_LINK.fullmatch(lines[last - 1].strip())):
            last -= 1
    if not any(line.strip() and not ORCA_VISUAL.match(line) for line in lines[:last]):
        raise ValueError("Put the substantive explanation in the reply alongside any visual or link.")
    return [str(number) for number, line in enumerate(lines[:last], 1)
            if LINK.search(line) or REFERENCE.match(line)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", help="Local Markdown draft, or - for standard input")
    parser.add_argument("--allow-trailing-links", action="store_true",
                        help="Allow separate final lines for a requested link or required external action")
    args = parser.parse_args()
    try:
        draft = sys.stdin.read() if args.draft == "-" else Path(args.draft).read_text(encoding="utf-8")
        lines = violations(draft, args.allow_trailing_links)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if lines:
        parser.exit(2, f"Move the necessary facts into the reply and remove inline links on lines {', '.join(lines)}.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
