"""Typed models and constants for the AI usage reporting pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List


class DataValidationError(ValueError):
    """Raised when the input dataset is missing required columns or fields."""


@dataclass(frozen=True)
class MonthKey:
    """Represents a unique year-month key."""

    year: int
    month: int

    @property
    def key(self) -> str:
        return f'{self.year:04d}-{self.month:02d}'


@dataclass(frozen=True)
class CategoryDefinition:
    """Defines a named category based on an inclusive ratio range."""

    name: str
    min_ratio: float | None
    max_ratio: float | None

    def matches(self, ratio: float) -> bool:
        if self.min_ratio is not None and ratio < self.min_ratio:
            return False
        if self.max_ratio is not None and ratio > self.max_ratio:
            return False
        return True


def normalize_required_columns(columns: Iterable[str]) -> List[str]:
    """Normalize columns to a list for validation error messaging."""

    return [str(column) for column in columns]
