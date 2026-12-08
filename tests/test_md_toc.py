# python-kind: test
"""Tests for tools/md_toc.py.

Run from the repository root with:
python3 -m unittest discover -s tests
"""

from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins" / "markdown-utilities" / "tools" / "md_toc.py"
TIMEOUT_SECONDS = 30


def load_script() -> types.ModuleType:
    """Import the script, which is not part of a package.

    Returns:
        The script as a module.
    """
    spec = importlib.util.spec_from_file_location("md_toc", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MD_TOC = load_script()


def run_cli(*args: str) -> subprocess.CompletedProcess:
    """Run the script as a separate process.

    Args:
        *args: The command line arguments for the script.

    Returns:
        The finished process, whatever its exit status.
    """
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=TIMEOUT_SECONDS,
    )


class HeadingsTest(unittest.TestCase):
    """Finding headings."""
    def test_finds_hash_headings_with_their_levels(self):
        """Each heading is found with its level."""
        lines = ["# Title", "text", "## One", "### Two"]
        self.assertEqual(
            MD_TOC.headings(lines), [(1, "Title"), (2, "One"), (3, "Two")]
        )

    def test_ignores_headings_inside_a_code_fence(self):
        """A backtick fence hides a heading."""
        lines = ["## Real", "```", "## Not a heading", "```", "## Also real"]
        self.assertEqual(
            MD_TOC.headings(lines), [(2, "Real"), (2, "Also real")]
        )

    def test_a_tilde_fence_is_also_skipped(self):
        """A tilde fence hides a heading."""
        lines = ["~~~", "## hidden", "~~~", "## shown"]
        self.assertEqual(MD_TOC.headings(lines), [(2, "shown")])

    def test_a_hash_without_a_space_is_not_a_heading(self):
        """A space must follow the hashes."""
        self.assertEqual(MD_TOC.headings(["#nospace", "##also"]), [])


class SlugTest(unittest.TestCase):
    """Making anchors."""
    def test_lowercases_and_joins_words_with_hyphens(self):
        """Words are lower case and hyphenated."""
        self.assertEqual(MD_TOC.slug("Why it is useful"), "why-it-is-useful")

    def test_drops_punctuation(self):
        """Punctuation is left out."""
        self.assertEqual(MD_TOC.slug("What's new? (2026)"), "whats-new-2026")

    def test_uses_the_label_of_a_link(self):
        """A link counts as its label."""
        self.assertEqual(MD_TOC.slug("See [the guide](x.md)"), "see-the-guide")

    def test_drops_code_marks(self):
        """Backticks are left out."""
        self.assertEqual(MD_TOC.slug("Run `make test`"), "run-make-test")


class BuildTest(unittest.TestCase):
    """Building the list."""
    def test_nests_deeper_headings_under_their_parent(self):
        """A deeper heading is indented."""
        lines = ["## One", "### Two", "## Three"]
        self.assertEqual(
            MD_TOC.build(lines, 2, 4),
            ["- [One](#one)", "  - [Two](#two)", "- [Three](#three)"],
        )

    def test_duplicate_headings_get_numbered_anchors(self):
        """A repeated heading is numbered."""
        lines = ["## Notes", "## Notes", "## Notes"]
        self.assertEqual(
            MD_TOC.build(lines, 2, 4),
            [
                "- [Notes](#notes)",
                "- [Notes](#notes-1)",
                "- [Notes](#notes-2)",
            ],
        )

    def test_the_level_range_limits_what_is_listed(self):
        """Only levels in range are listed."""
        lines = ["# Title", "## Kept", "#### Too deep", "##### Deeper still"]
        self.assertEqual(MD_TOC.build(lines, 2, 3), ["- [Kept](#kept)"])

    def test_link_labels_and_code_marks_are_kept_as_plain_text(self):
        """An entry holds plain text."""
        lines = ["## A [Link](x.md) and `code`"]
        self.assertEqual(
            MD_TOC.build(lines, 2, 4),
            ["- [A Link and code](#a-link-and-code)"],
        )

    def test_a_heading_inside_a_fence_is_not_listed(self):
        """A fenced heading is not listed."""
        lines = ["## Real", "```", "## fake", "```"]
        self.assertEqual(MD_TOC.build(lines, 2, 4), ["- [Real](#real)"])


class PlaceTest(unittest.TestCase):
    """Placing the list in a file."""
    TOC = ("- [One](#one)",)

    def test_replaces_the_list_between_markers(self):
        """The old list is replaced."""
        lines = ["# T", MD_TOC.START, "old", MD_TOC.END, "after"]
        self.assertEqual(
            MD_TOC.place(lines, list(self.TOC)),
            [
                "# T",
                MD_TOC.START,
                "",
                "- [One](#one)",
                "",
                MD_TOC.END,
                "after",
            ],
        )

    def test_inserts_under_the_first_heading_when_there_are_no_markers(self):
        """Markers are added under the title."""
        lines = ["# T", "intro", "## One"]
        self.assertEqual(
            MD_TOC.place(lines, list(self.TOC)),
            [
                "# T",
                "",
                MD_TOC.START,
                "",
                "- [One](#one)",
                "",
                MD_TOC.END,
                "intro",
                "## One",
            ],
        )

    def test_one_marker_without_the_other_is_an_error(self):
        """A lone marker is refused."""
        with self.assertRaises(MD_TOC.MarkerError):
            MD_TOC.place(["# T", MD_TOC.START], list(self.TOC))

    def test_markers_in_the_wrong_order_are_an_error(self):
        """Reversed markers are refused."""
        with self.assertRaises(MD_TOC.MarkerError):
            MD_TOC.place([MD_TOC.END, MD_TOC.START], list(self.TOC))


class CommandLineTest(unittest.TestCase):
    """Running the script."""
    DOC = "# Title\n\nintro\n\n## One\n\n### Two\n\n## Three\n"

    def write_doc(self, text: str) -> pathlib.Path:
        """Write a Markdown file that is removed after the test.

        Args:
            text: The content of the file.

        Returns:
            The path of the file.
        """
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = pathlib.Path(folder.name) / "doc.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_prints_the_list_without_changing_the_file(self):
        """Without --write the file is kept."""
        path = self.write_doc(self.DOC)
        result = run_cli(str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["- [One](#one)", "  - [Two](#two)", "- [Three](#three)"],
        )
        self.assertEqual(path.read_text(encoding="utf-8"), self.DOC)

    def test_write_is_idempotent(self):
        """A second write changes nothing."""
        path = self.write_doc(self.DOC)
        self.assertEqual(run_cli(str(path), "--write").returncode, 0)
        once = path.read_text(encoding="utf-8")
        self.assertEqual(run_cli(str(path), "--write").returncode, 0)
        self.assertEqual(path.read_text(encoding="utf-8"), once)
        self.assertEqual(once.count(MD_TOC.START), 1)

    def test_write_after_a_heading_changes_refreshes_the_list(self):
        """A new heading is picked up."""
        path = self.write_doc(self.DOC)
        run_cli(str(path), "--write")
        text = path.read_text(encoding="utf-8") + "\n## Four\n"
        path.write_text(text, encoding="utf-8")
        run_cli(str(path), "--write")
        self.assertIn("- [Four](#four)", path.read_text(encoding="utf-8"))

    def test_a_marker_error_exits_and_keeps_the_file(self):
        """A bad marker is reported and the file is not changed."""
        text = self.DOC + MD_TOC.START + "\n"
        path = self.write_doc(text)
        result = run_cli(str(path), "--write")
        self.assertEqual(result.returncode, 1)
        self.assertIn("md_toc: one marker", result.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_a_missing_file_exits_with_an_error(self):
        """A missing file is reported."""
        result = run_cli("/nonexistent/none.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("md_toc:", result.stderr)
