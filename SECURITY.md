# Security policy

## Supported versions

The latest release is supported. A fix is made as a new release.

## Reporting a vulnerability

Please report a vulnerability privately, not as a public issue.

1. Open the **Security** tab of the repository and choose **Report a vulnerability**. That opens a private advisory that only you and the maintainer can read.
2. If that button is not there, open a public issue titled "Security: please contact me" and put **no details** in it. The maintainer will arrange a private way to receive them.

Say which version you used, what you did, what happened and what you expected. A small Markdown file that reproduces it is the most useful thing to send. The maintainer reads every report and replies when able, with no promised time. A confirmed problem is fixed in a new release and credited to you if you wish.

## What counts as a security problem

The tool reads one Markdown file and, with `--write`, rewrites it. A report of any of these is a security problem:

- The tool makes a network call.
- The tool changes a file without `--write`.
- The tool writes a file other than the one you name.
- The tool runs anything that it reads from a Markdown file.
- A release file does not match its published checksum.

## Verifying a download

Each release carries `md_toc.py.sha256` beside `md_toc.py`.

```
shasum -a 256 -c md_toc.py.sha256
```

## What is not a security problem

A contents list that is wrong or unclear is not a security problem. Open an ordinary issue (see [CONTRIBUTING.md](CONTRIBUTING.md)).
