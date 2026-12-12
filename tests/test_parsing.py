"""Regression tests for the public parsers and local Ruff integration."""

import json
import subprocess
from pathlib import Path

import pytest

from ruff_parse import parse_configured_rules, parse_rules, parse_violations


def test_rule_metadata(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Parse a single rule from the pinned Ruff in an isolated directory."""
    monkeypatch.chdir(tmp_path)
    output = subprocess.check_output(
        ["ruff", "rule", "F401", "--output-format=json"],  # noqa: S607 - test the pinned executable
        text=True,
    )
    (rule,) = parse_rules(f"[{output}]")
    assert rule.code == "F401"
    assert rule.name == "unused-import"
    assert rule.is_fixable


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="Catalog is truncated to three rules"
)
def test_catalog(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Check catalog completeness in an isolated working directory."""
    monkeypatch.chdir(tmp_path)
    output = subprocess.check_output(
        ["ruff", "rule", "--all", "--output-format=json"],  # noqa: S607 - test the pinned executable
        text=True,
    )
    rules = parse_rules(output)
    assert {rule.code for rule in rules} == {
        entry["code"] for entry in json.loads(output) if entry["code"] is not None
    }


@pytest.mark.parametrize(
    ("filename", "section"),
    [
        ("pyproject.toml", "[tool.ruff.lint]"),
        ("ruff.toml", "[lint]"),
        (".ruff.toml", ""),
    ],
)
@pytest.mark.xfail(
    strict=True, raises=TypeError, reason="Configuration parser omits the rule catalog"
)
def test_selectors(tmp_path: Path, filename: str, section: str) -> None:
    """Resolve categories and explicit ignores with both configuration layouts."""
    path = tmp_path / filename
    path.write_text(f'{section}\nselect = ["F"]\nignore = ["F401"]\n')
    config = parse_configured_rules(path)
    assert {rule.code for rule in config.ignored_rules} == {"F401"}
    assert config.ignored_rules < config.selected_rules
    assert all(rule.code.startswith("F") for rule in config.selected_rules)


def test_missing_settings(tmp_path: Path) -> None:
    """Keep fallback selectors and strict error handling."""
    path = tmp_path / "pyproject.toml"
    path.write_text("[project]")
    assert set(map(str, parse_configured_rules(path).all_rules)) == {"E", "F"}
    with pytest.raises(ValueError, match="could not find"):
        parse_configured_rules(path, default_if_missing_section=False)
    path.write_text("[broken")
    with pytest.raises(ValueError, match="could not parse toml"):
        parse_configured_rules(path)


def test_diagnostics() -> None:
    """Preserve the filename alias and nested diagnostic fields."""
    location = {"row": 1, "column": 1}
    diagnostic = {
        "filename": "example.py",
        "cell": None,
        "code": "F401",
        "location": location,
        "end_location": location,
        "fix": None,
        "message": "unused import",
        "noqa_row": 1,
        "url": "https://example.org",
    }
    (violation,) = parse_violations(json.dumps([diagnostic]))
    assert violation.file_name == "example.py"
    assert violation.model_dump(by_alias=True) == diagnostic
