"""Golden QA dataset validation and building."""

from .core import (
    GoldenIssue,
    GoldenReport,
    build_dataset,
    load_and_validate,
    validate_lines,
    validate_record,
)

__version__ = "0.1.0"
__all__ = [
    "GoldenIssue",
    "GoldenReport",
    "build_dataset",
    "load_and_validate",
    "validate_lines",
    "validate_record",
]
