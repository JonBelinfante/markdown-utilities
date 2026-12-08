#!/usr/bin/env python3
# python-kind: script
"""Add a table of contents to a Markdown file.

Usage:
    python3 tools/md_toc.py FILE.md            print the contents list
    python3 tools/md_toc.py FILE.md --write    put it in the file

With --write the list goes between <!-- toc --> and <!-- tocstop -->,
or under the first heading if the file has no markers. Running it again
replaces the old list.

Exit codes:
    0  the list was printed or written
    1  the file could not be read, or its markers are wrong
    2  the command line is wrong
"""

from __future__ import annotations

import argparse
import re
import sys

START = "<!-- toc -->"
END = "<!-- tocstop -->"
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
NOT_IN_ANCHOR = re.compile(r"[^\w\- ]")
ENCODING = "utf-8"
SHALLOWEST_LEVEL = 2
DEEPEST_LEVEL = 4
NEWLINE = "\n"


class MarkerError(Exception):
    """The table of contents markers are unpaired or out of order."""


def headings(lines: list[str]) -> list[tuple[int, str]]:
    """Find each hash heading outside a code fence.

    Args:
        lines: The lines of the Markdown file.

    Returns:
        The level and text of each heading, in file order.
    """
    found, fence = [], ""
    for line in lines:
        opening = FENCE.match(line)
        if opening:
            mark = opening.group(1)[0]
            fence = "" if fence == mark else (fence or mark)
        elif not fence and HEADING.match(line):
            match = HEADING.match(line)
            found.append((len(match.group(1)), match.group(2)))
    return found


def plain(text: str) -> str:
    """Reduce links to their labels and drop code marks.

    Args:
        text: The text of a heading.

    Returns:
        The text as it reads on the page.
    """
    return LINK.sub(r"\1", text).replace("`", "")


def slug(text: str) -> str:
    """Make the GitHub anchor for a heading.

    Args:
        text: The text of a heading.

    Returns:
        The anchor, without the leading hash.
    """
    return NOT_IN_ANCHOR.sub("", plain(text).lower()).replace(" ", "-")


def build(lines: list[str], low: int, high: int) -> list[str]:
    """Build the nested contents list.

    Args:
        lines: The lines of the Markdown file.
        low: The shallowest heading level to list.
        high: The deepest heading level to list.

    Returns:
        The lines of the contents list.
    """
    seen, parents, out = {}, [], []
    for level, text in headings(lines):
        base = slug(text)
        count = seen.get(base, 0)
        seen[base] = count + 1
        anchor = base if count == 0 else f"{base}-{count}"
        if not low <= level <= high:
            continue
        while parents and parents[-1] >= level:
            parents.pop()
        indent = "  " * len(parents)
        out.append(f"{indent}- [{plain(text)}](#{anchor})")
        parents.append(level)
    return out


def positions(lines: list[str], marker: str) -> list[int]:
    """Find the lines that hold only a marker.

    Args:
        lines: The lines of the Markdown file.
        marker: The marker to look for.

    Returns:
        The position of each such line.
    """
    return [i for i, line in enumerate(lines) if line.strip() == marker]


def marker_span(lines: list[str]) -> tuple[int, int] | None:
    """Find the lines that hold the two markers.

    Args:
        lines: The lines of the Markdown file.

    Returns:
        The positions of the markers, or None if there are neither.

    Raises:
        MarkerError: One marker is missing, or they are out of order.
    """
    starts = positions(lines, START)
    ends = positions(lines, END)
    if starts and ends and starts[0] < ends[0]:
        return starts[0], ends[0]
    if starts or ends:
        problem = (
            "one marker without the other, or the markers are out of order"
        )
        raise MarkerError(problem)
    return None


def place(lines: list[str], toc: list[str]) -> list[str]:
    """Put the list between the markers, or under the first heading.

    Args:
        lines: The lines of the Markdown file.
        toc: The lines of the contents list.

    Returns:
        The new lines of the file.

    Raises:
        MarkerError: One marker is missing, or they are out of order.
    """
    block = [START, "", *toc, "", END]
    span = marker_span(lines)
    if span:
        start, end = span
        return lines[:start] + block + lines[end + 1 :]
    first = next(
        (i for i, line in enumerate(lines) if HEADING.match(line)), -1
    )
    return [*lines[: first + 1], "", *block, *lines[first + 1 :]]


def parse_arguments() -> argparse.Namespace:
    """Read the command line.

    Returns:
        The file name and the options.
    """
    parser = argparse.ArgumentParser(
        description="Add a table of contents to a Markdown file."
    )
    parser.add_argument("file")
    parser.add_argument(
        "--write",
        action="store_true",
        help="write the list into the file",
    )
    parser.add_argument(
        "--min-level",
        type=int,
        default=SHALLOWEST_LEVEL,
        help="shallowest heading (default 2)",
    )
    parser.add_argument(
        "--max-level",
        type=int,
        default=DEEPEST_LEVEL,
        help="deepest heading (default 4)",
    )
    return parser.parse_args()


def main() -> int:
    """Print the list, or write it into the file.

    Returns:
        The exit status.
    """
    args = parse_arguments()
    try:
        with open(args.file, encoding=ENCODING) as handle:
            lines = handle.read().splitlines()
    except OSError as error:
        sys.exit(f"md_toc: {error}")
    toc = build(lines, args.min_level, args.max_level)
    if not args.write:
        print(NEWLINE.join(toc))
        return 0
    try:
        placed = place(lines, toc)
    except MarkerError as error:
        sys.exit(f"md_toc: {error}")
    with open(args.file, "w", encoding=ENCODING) as handle:
        handle.write(NEWLINE.join(placed) + NEWLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
