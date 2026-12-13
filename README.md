Check one saved PX line for a 16-bit preference and two absolute domain names.

[![Checks](https://github.com/bde-labs/px-rr-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/px-rr-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

Run directly from the repository:

```sh
uvx --from git+https://github.com/bde-labs/px-rr-check px-rr-check samples/clean.txt
```

Or install with pipx:

```sh
pipx install git+https://github.com/bde-labs/px-rr-check
px-rr-check samples/clean.txt
```

From a checkout, use `python3 -B -m px_rr_check samples/clean.txt`. The output is:

```text
preference: 10
map822: rfc822.sample.test.
mapx400: x400.sample.test.
```

## What it checks

The input is one UTF-8 line containing an optional PX type, a preference from 0 to 65535, and two absolute domain names. The checker validates name labels and escapes and prints normalized presentation names. Errors print a fixed error line and return status 1. Usage or file read errors return status 2.

## Scope and non-goals

This checks one saved line. It does not query DNS, rank records, translate X.400 attributes, or compare names to an owner name.

## Contributing

Issues, fixtures, and pull requests are welcome. Run `bash check` from the project directory before submitting changes.
