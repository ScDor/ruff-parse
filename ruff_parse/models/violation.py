"""Models for Ruff JSON diagnostics."""

from typing import Any

from pydantic import BaseModel, Field, RootModel


class _Location(BaseModel):
    column: int
    row: int


class _Edit(BaseModel):
    content: str
    end_location: _Location
    location: _Location


class _Fix(BaseModel):
    applicability: str
    edits: tuple[_Edit, ...]
    message: str | None


class Violation(BaseModel):
    """One diagnostic, including any suggested edits."""

    cell: Any  # Preserve notebook metadata unchanged.
    code: str
    end_location: _Location
    file_name: str = Field(alias="filename")
    fix: _Fix | None
    location: _Location
    message: str
    noqa_row: int
    url: str


class _ViolationList(RootModel):
    root: list[Violation]


def parse_violations(json_output: str) -> list[Violation]:
    """Parse diagnostics in report order."""
    return _ViolationList.model_validate_json(json_output).root
