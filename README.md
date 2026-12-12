# ruff-parse

Python models and parsers for Ruff output.

## Development

Use mise 2026.12.7. After reviewing and trusting the project configuration,
run `mise install` and `mise run install-hooks`. This installs the locked uv
environment and local hk hooks.

| Command | Purpose |
| --- | --- |
| `mise run focus ruff_parse/main.py` | Check working copies of specified files without fixing or staging. Omit paths to select staged files. |
| `mise run fix --all` | Apply available fixes without staging them. |
| `mise run test -q` | Run the parser tests with the locked Ruff executable. |
| `mise run check` | Run the same full checks as pre-push and CI. |

Pre-commit checks file hygiene, syntax, TOML ordering, Ruff lint and formatting.
The full gate also runs ty, tests and a package build with wheel validation.
jscpd checks the package and tests against a zero-clone baseline.

The declared minimum is Python 3.10, but the existing parser imports
`tomllib` from Python 3.11. Development uses Python 3.12. The ty baseline
records existing diagnostics, including this import. New diagnostics fail.
Strict expected failures track catalog truncation and configuration parsing.
