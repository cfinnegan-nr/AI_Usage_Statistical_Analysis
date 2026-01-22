"""Data loading, normalization, and validation for AI usage CSV input."""

from __future__ import annotations

import calendar
import logging
from pathlib import Path
from typing import Dict, List

import pandas as pd

from reporting.models import DataValidationError

LOGGER = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    'Manager',
    'Year',
    'Month',
    'Email',
    'Chapter',
    'Target',
    'Workbench Questions',
    'API Normal (Non-Cursor)',
    'GitHub Requests',
    'Cursor Total Requests',
]

NUMERIC_COLUMNS = [
    'Target',
    'Workbench Questions',
    'API Normal (Non-Cursor)',
    'GitHub Requests',
    'Cursor Total Requests',
]

MONTH_LOOKUP: Dict[str, int] = {
    name.lower(): idx for idx, name in enumerate(calendar.month_name) if name
}
MONTH_LOOKUP.update({abbr.lower(): idx for idx, abbr in enumerate(calendar.month_abbr) if abbr})


def _parse_month(value: object) -> int:
    """Convert month values into a numeric month (1-12)."""

    if isinstance(value, (int, float)) and not pd.isna(value):
        month = int(value)
        if 1 <= month <= 12:
            return month
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized.isdigit():
            month = int(normalized)
            if 1 <= month <= 12:
                return month
        if normalized in MONTH_LOOKUP:
            return MONTH_LOOKUP[normalized]
    raise DataValidationError(f'Unrecognized month value: {value}')


def _validate_columns(frame: pd.DataFrame) -> None:
    """Validate the required columns exist in the dataset."""

    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise DataValidationError(
            f'Missing required columns: {", ".join(missing)}'
        )


def load_usage_data(csv_path: Path) -> pd.DataFrame:
    """Load and normalize the raw usage CSV into a DataFrame."""

    try:
        frame = pd.read_csv(csv_path)
    except FileNotFoundError as exc:
        raise DataValidationError(f'CSV not found: {csv_path}') from exc
    except pd.errors.ParserError as exc:
        raise DataValidationError(f'CSV parse error: {exc}') from exc

    _validate_columns(frame)

    # Normalize month/year to ensure consistent grouping.
    frame = frame.copy()
    frame['MonthNumber'] = frame['Month'].apply(_parse_month)
    frame['Year'] = pd.to_numeric(frame['Year'], errors='coerce').fillna(0).astype(int)

    # Normalize categorical fields to keep grouping stable.
    frame['Chapter'] = frame['Chapter'].fillna('Unassigned').astype(str).str.strip()
    frame['Manager'] = frame['Manager'].fillna('Unknown').astype(str).str.strip()
    frame['Email'] = frame['Email'].fillna('').astype(str).str.strip().str.lower()

    # Coerce numeric usage columns to integers with zeros for missing values.
    for column in NUMERIC_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors='coerce').fillna(0)

    frame['Total Requests'] = (
        frame['Workbench Questions']
        + frame['API Normal (Non-Cursor)']
        + frame['GitHub Requests']
        + frame['Cursor Total Requests']
    )

    # Create stable month labels for the report.
    frame['MonthKey'] = frame.apply(
        lambda row: f"{int(row['Year']):04d}-{int(row['MonthNumber']):02d}",
        axis=1,
    )
    frame['MonthLabel'] = frame.apply(
        lambda row: f"{calendar.month_abbr[int(row['MonthNumber'])]} {int(row['Year'])}",
        axis=1,
    )

    _log_basic_diagnostics(frame)

    return frame


def _log_basic_diagnostics(frame: pd.DataFrame) -> None:
    """Emit diagnostic information about the loaded dataset."""

    LOGGER.info('Loaded %s rows from CSV', len(frame))
    LOGGER.info(
        'Detected months: %s',
        ', '.join(sorted(frame['MonthKey'].unique().tolist())),
    )
    LOGGER.info(
        'Unique users: %s',
        frame['Email'].nunique(),
    )
    LOGGER.info(
        'Total requests (all rows): %.0f',
        frame['Total Requests'].sum(),
    )
