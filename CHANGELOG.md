# Changelog

## 1.1.0 (2026-12-08)

**Upgrade from 1.0.0.** With `--write`, 1.0.0 empties a file that has one marker without the other, or has the markers in the wrong order. It prints an error, but the content is already gone. This version leaves such a file as it was.

`md_toc.py` and its test now conform to the Python standard, version 2.

| Gap | Tidy-up |
|---|---|
| `PYT-ERR-008`: an exit outside `main()`. | `place` raises `MarkerError`, and `main` exits. |
| `PYT-FUNC-001`: a function over the complexity limit. | The marker search is now `positions` and `marker_span`. |
| `PYT-STRUCT-003` and `PYT-STRUCT-004`: the entry points, and statements at module level. | `main` returns the exit status. The test loads the script in a function and has no entry point of its own. |
| `PYT-IO-003`: the test ran a process with no time limit. | The process stops after 30 seconds. |
| `PYT-CLS-003`: a mutable class attribute in the test. | It is a tuple. |
| `PYT-IDIOM-002`, `PYT-NUM-001`, `PYT-NUM-002` and `PYT-RE-003`: formatting, unnamed values and patterns. | f-strings, named constants and patterns compiled once. |
| Header, layout, type annotation and docstring rules. | Added or rewrapped. |

Changes in behaviour:

- A bad marker no longer empties the file.
- Code that imports `place` must now catch `MarkerError`, not `SystemExit`.
- Code that imports `main` now receives the exit status.
- `python3 tests/test_md_toc.py` no longer runs the tests. Use `python3 -m unittest discover -s tests`.

Gaps still open:

- The tests have not been run on Python 3.10 or 3.11.

## 1.0.0 (2026-12-08)

The first public version.

- `md_toc.py` adds or refreshes a table of contents in a Markdown file, using the Python standard library only.
- A Claude Code plugin with a skill called `md-toc` that runs it.
- A licence, a citation file, a contributing policy, a security policy and a form for concerns about a contents list.
