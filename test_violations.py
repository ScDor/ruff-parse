from unittest import TestCase

from ruff_parse import parse_violations


class TestParseViolations(TestCase):
    def test_syntax_error_in_path_with_spaces(self):
        # Adapted from Ruff 0.5.5's JSON syntax_errors snapshot.
        (error,) = parse_violations(
            """[{
                "cell": null,
                "code": null,
                "end_location": {"column": 1, "row": 4},
                "filename": "my project/syntax errors.py",
                "fix": null,
                "location": {"column": 12, "row": 3},
                "message": "SyntaxError: Expected ')', found newline",
                "noqa_row": null,
                "url": null
            }]"""
        )

        # The project uses no pytest dependency, so use unittest's assertion.
        self.assertEqual(  # noqa: PT009
            (error.file_name, error.message, error.code, error.noqa_row, error.url),
            (
                "my project/syntax errors.py",
                "SyntaxError: Expected ')', found newline",
                None,
                None,
                None,
            ),
        )
