"""Tests for tools/md_toc.py. Run from the repository root with: python3 -m unittest discover -s tests"""

from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins" / "markdown-utilities" / "tools" / "md_toc.py"

spec = importlib.util.spec_from_file_location("md_toc", SCRIPT)
md_toc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md_toc)


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


class HeadingsTest(unittest.TestCase):
    def test_finds_hash_headings_with_their_levels(self):
        lines = ["# Title", "text", "## One", "### Two"]
        self.assertEqual(md_toc.headings(lines), [(1, "Title"), (2, "One"), (3, "Two")])

    def test_ignores_headings_inside_a_code_fence(self):
        lines = ["## Real", "```", "## Not a heading", "```", "## Also real"]
        self.assertEqual(md_toc.headings(lines), [(2, "Real"), (2, "Also real")])

    def test_a_tilde_fence_is_also_skipped(self):
        lines = ["~~~", "## hidden", "~~~", "## shown"]
        self.assertEqual(md_toc.headings(lines), [(2, "shown")])

    def test_a_hash_without_a_space_is_not_a_heading(self):
        self.assertEqual(md_toc.headings(["#nospace", "##also"]), [])


class SlugTest(unittest.TestCase):
    def test_lowercases_and_joins_words_with_hyphens(self):
        self.assertEqual(md_toc.slug("Why it is useful"), "why-it-is-useful")

    def test_drops_punctuation(self):
        self.assertEqual(md_toc.slug("What's new? (2026)"), "whats-new-2026")

    def test_uses_the_label_of_a_link(self):
        self.assertEqual(md_toc.slug("See [the guide](x.md)"), "see-the-guide")

    def test_drops_code_marks(self):
        self.assertEqual(md_toc.slug("Run `make test`"), "run-make-test")


class BuildTest(unittest.TestCase):
    def test_nests_deeper_headings_under_their_parent(self):
        lines = ["## One", "### Two", "## Three"]
        self.assertEqual(
            md_toc.build(lines, 2, 4),
            ["- [One](#one)", "  - [Two](#two)", "- [Three](#three)"],
        )

    def test_duplicate_headings_get_numbered_anchors(self):
        lines = ["## Notes", "## Notes", "## Notes"]
        self.assertEqual(
            md_toc.build(lines, 2, 4),
            ["- [Notes](#notes)", "- [Notes](#notes-1)", "- [Notes](#notes-2)"],
        )

    def test_the_level_range_limits_what_is_listed(self):
        lines = ["# Title", "## Kept", "#### Too deep", "##### Deeper still"]
        self.assertEqual(md_toc.build(lines, 2, 3), ["- [Kept](#kept)"])

    def test_link_labels_and_code_marks_are_kept_as_plain_text(self):
        lines = ["## A [Link](x.md) and `code`"]
        self.assertEqual(
            md_toc.build(lines, 2, 4),
            ["- [A Link and code](#a-link-and-code)"],
        )

    def test_a_heading_inside_a_fence_is_not_listed(self):
        lines = ["## Real", "```", "## fake", "```"]
        self.assertEqual(md_toc.build(lines, 2, 4), ["- [Real](#real)"])


class PlaceTest(unittest.TestCase):
    TOC = ["- [One](#one)"]

    def test_replaces_the_list_between_markers(self):
        lines = ["# T", md_toc.START, "old", md_toc.END, "after"]
        self.assertEqual(
            md_toc.place(lines, self.TOC),
            ["# T", md_toc.START, "", "- [One](#one)", "", md_toc.END, "after"],
        )

    def test_inserts_under_the_first_heading_when_there_are_no_markers(self):
        lines = ["# T", "intro", "## One"]
        self.assertEqual(
            md_toc.place(lines, self.TOC),
            ["# T", "", md_toc.START, "", "- [One](#one)", "", md_toc.END, "intro", "## One"],
        )

    def test_one_marker_without_the_other_is_an_error(self):
        with self.assertRaises(SystemExit):
            md_toc.place(["# T", md_toc.START], self.TOC)

    def test_markers_in_the_wrong_order_are_an_error(self):
        with self.assertRaises(SystemExit):
            md_toc.place([md_toc.END, md_toc.START], self.TOC)


class CommandLineTest(unittest.TestCase):
    DOC = "# Title\n\nintro\n\n## One\n\n### Two\n\n## Three\n"

    def write_doc(self, text: str) -> pathlib.Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = pathlib.Path(folder.name) / "doc.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_prints_the_list_without_changing_the_file(self):
        path = self.write_doc(self.DOC)
        result = run_cli(str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["- [One](#one)", "  - [Two](#two)", "- [Three](#three)"],
        )
        self.assertEqual(path.read_text(encoding="utf-8"), self.DOC)

    def test_write_is_idempotent(self):
        path = self.write_doc(self.DOC)
        self.assertEqual(run_cli(str(path), "--write").returncode, 0)
        once = path.read_text(encoding="utf-8")
        self.assertEqual(run_cli(str(path), "--write").returncode, 0)
        self.assertEqual(path.read_text(encoding="utf-8"), once)
        self.assertEqual(once.count(md_toc.START), 1)

    def test_write_after_a_heading_changes_refreshes_the_list(self):
        path = self.write_doc(self.DOC)
        run_cli(str(path), "--write")
        path.write_text(path.read_text(encoding="utf-8") + "\n## Four\n", encoding="utf-8")
        run_cli(str(path), "--write")
        self.assertIn("- [Four](#four)", path.read_text(encoding="utf-8"))

    def test_a_missing_file_exits_with_an_error(self):
        result = run_cli("/nonexistent/none.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("md_toc:", result.stderr)


if __name__ == "__main__":
    unittest.main()
