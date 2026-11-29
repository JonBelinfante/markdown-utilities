---
name: md-toc
description: Add or refresh a table of contents in a Markdown file by running the md_toc Python script. Use when asked to add a table of contents, contents list, or TOC to a Markdown file, or to update one after headings change.
---

# Adding a table of contents

The table of contents is made by `tools/md_toc.py`, a Python script with no dependencies. It needs Python 3.9 or later. Run it with `python3`. Do not write the list by hand.

## Run it

Print the list without changing the file:

```
python3 "${CLAUDE_PLUGIN_ROOT}/tools/md_toc.py" FILE.md
```

Write it into the file:

```
python3 "${CLAUDE_PLUGIN_ROOT}/tools/md_toc.py" FILE.md --write
```

Options:

- `--min-level N`: the shallowest heading to include. The default is 2, so the title (level 1) is left out.
- `--max-level N`: the deepest heading to include. The default is 4.

## Where the list goes

With `--write`, the list goes between `<!-- toc -->` and `<!-- tocstop -->`. If those markers are missing, the script adds them under the first heading. Running it again replaces the old list, so it is safe to repeat after editing headings.

If the file has only one of the two markers, the script stops with an error. Fix the markers by hand, then run it again.

## Steps

1. Run the script without `--write` and read the list it prints.
2. Run it again with `--write` on the file.
3. Check the file: the markers should sit where the list belongs, and the links should point at the headings.
