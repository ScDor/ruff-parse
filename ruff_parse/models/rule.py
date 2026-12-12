"""Ruff rule metadata."""

import json
from enum import Enum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, RootModel


class FixAvailability(Enum):
    """Availability of automatic fixes."""

    ALWAYS = "Fix is always available."
    SOMETIMES = "Fix is sometimes available."
    NOT = "Fix is not available."

    @property
    def one_word(self) -> str:
        """Return a short label for display."""
        match self:
            case FixAvailability.ALWAYS:
                return "Always"
            case FixAvailability.SOMETIMES:
                return "Sometimes"
            case FixAvailability.NOT:
                return "No"
            case _:
                raise ValueError


class Rule(BaseModel):
    """A coded rule from the Ruff catalog."""

    class Config:
        """Keep rule objects immutable."""

        frozen = True
        use_enum_values: Literal[True]

    name: str
    code: str
    linter: str
    summary: str
    message_formats: tuple[str, ...]
    fix: FixAvailability = Field(alias="fix")
    explanation: str
    preview: bool

    def as_dict(self) -> dict[str, Any]:
        """Return the summary columns for display."""
        return {
            "Code": self.code,
            "Name": self.name,
            "Fixable": self.fix.one_word,
            "Preview": self.preview,
            "Linter": self.linter,
        }

    @property
    def is_fixable(self) -> bool:
        """Check whether Ruff can fix some instances."""
        return self.fix in {FixAvailability.ALWAYS, FixAvailability.SOMETIMES}


class RuleList(RootModel):
    """Validate a JSON array of rules."""

    root: list[Rule]


def parse_rules(output: str) -> set[Rule]:
    """Parse rule metadata from JSON."""
    Path("aaa.json").write_text(output)
    output = json.dumps(json.loads(output)[:3])
    print(output)  # noqa: T201 - preserve existing stdout behavior
    return set(RuleList.model_validate_json(output).root)
