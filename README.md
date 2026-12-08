# Markdown utilities

Small tools for working with Markdown files, packaged as a Claude Code plugin. The first tool adds a table of contents to a Markdown file.

## What is here

| Path | What it is |
|---|---|
| [plugins/markdown-utilities/tools/md_toc.py](plugins/markdown-utilities/tools/md_toc.py) | The table of contents tool. It uses only the Python standard library. |
| [plugins/markdown-utilities/skills/md-toc/SKILL.md](plugins/markdown-utilities/skills/md-toc/SKILL.md) | A skill that tells Claude Code how to run the tool. |
| [plugins/markdown-utilities/.claude-plugin/plugin.json](plugins/markdown-utilities/.claude-plugin/plugin.json) | The plugin manifest. |
| [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json) | The marketplace entry that lists the plugin. |
| [tests/test_md_toc.py](tests/test_md_toc.py) | The tests for the tool. |

## Requirements

- Python 3.9 or later, with `python3` on the path. The tool has no other dependencies.

## Add a table of contents

Print the list without changing the file:

```bash
python3 plugins/markdown-utilities/tools/md_toc.py FILE.md
```

Write it into the file:

```bash
python3 plugins/markdown-utilities/tools/md_toc.py FILE.md --write
```

Options:

| Option | Meaning | Default |
|---|---|---|
| `--write` | Write the list into the file. Without it, the list is printed. | Off |
| `--min-level N` | The shallowest heading to include. | 2, which leaves out the title |
| `--max-level N` | The deepest heading to include. | 4 |

### Where the list goes

With `--write`, the list goes between two markers:

```markdown
<!-- toc -->

- [One](#one)

<!-- tocstop -->
```

If the file has no markers, the script adds them under the first heading. Running it again replaces the old list, so it is safe to repeat after you change headings.

If a file has one marker but not the other, the script stops with an error. Fix the markers, then run it again.

### What it handles

- Headings inside a fenced code block (``` or ~~~) are ignored.
- Links in a heading are reduced to their text, so `[guide](x.md)` becomes `guide`.
- Duplicate headings get numbered anchors (`notes`, `notes-1`, `notes-2`), which matches GitHub.
- Deeper headings are nested under the nearest shallower one.

### Limits

- Anchors follow GitHub's rules for ordinary text. Unusual characters in headings may give anchors that differ from GitHub's.
- The tool reads only ATX headings (lines that start with `#`). It does not read underlined headings.

## Use it as a Claude Code plugin

Add this repository as a marketplace, then install the plugin, from a terminal:

```bash
claude plugin marketplace add JonBelinfante/markdown-utilities
claude plugin install markdown-utilities@markdown-utilities
```

Once installed, ask Claude Code to add or refresh a table of contents in a file. The `md-toc` skill runs the tool with `python3` and uses `${CLAUDE_PLUGIN_ROOT}` to find it.

## Run the tests

From the repository root:

```bash
python3 -m unittest discover -s tests -v
```

The tests use only the standard library, so they run on the same Python that runs the tool. They have passed on Python 3.9 and 3.12 to 3.14, but have not been run on 3.10 or 3.11.

## Questions, feedback and contributions

Feedback and suggestions are welcome. For a concern about a contents list, open an issue (there is a form for it). For questions, ideas and general feedback, start a [discussion](https://github.com/JonBelinfante/markdown-utilities/discussions). The maintainer reads both, and a change to the tool is the maintainer's decision.

Changes are not accepted at this point. Only collaborators can open a pull request. The project is under the Apache License 2.0, so anyone may clone it, fork it and change their copy. [CONTRIBUTING.md](CONTRIBUTING.md) says the same. To report a vulnerability, see [SECURITY.md](SECURITY.md).

The history was scanned for secrets with gitleaks 8.30.1 on 8 December 2026 and no leaks were found.

## Authorship and citation

This project is designed and directed by Jon Belinfante. The idea, the requirements and every decision are his. The code is written by Claude (Anthropic) as a coding assistant, working to that design and under his review.

To cite the project, use [CITATION.cff](CITATION.cff). GitHub shows it as "Cite this repository".

## Licence

The tool is open source under the [Apache License 2.0](LICENSE). Anyone may use, modify and redistribute it, including commercially, under the terms of the licence. Keep the [NOTICE](NOTICE) file when you share it.
