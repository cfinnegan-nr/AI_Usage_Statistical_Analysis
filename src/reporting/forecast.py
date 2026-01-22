"""Forecast generation for AI usage reporting."""

from __future__ import annotations

import calendar
import logging
from typing import List

import pandas as pd

LOGGER = logging.getLogger(__name__)

FORECAST_MONTHS = [
    (2026, 1, 'Jan'),
    (2026, 2, 'Feb'),
    (2026, 3, 'Mar'),
]

FORECAST_COLUMNS = [
    'Workbench Questions',
    'API Normal (Non-Cursor)',
    'GitHub Requests',
    'Cursor Total Requests',
]


def build_forecast_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    """Build forecast rows for Jan/Feb/Mar 2026 based on latest user data."""

    latest = _latest_per_user(frame)
    forecasts = []

    for year, month, label in FORECAST_MONTHS:
        multiplier = _forecast_multiplier(month_index=month)
        forecast = latest.copy()
        for column in FORECAST_COLUMNS:
            forecast[column] = (forecast[column] * multiplier).round(0)

        forecast['Year'] = year
        forecast['Month'] = label
        forecast['MonthNumber'] = month
        forecast['MonthKey'] = f'{year:04d}-{month:02d}'
        forecast['MonthLabel'] = f'{calendar.month_abbr[month]} {year}'
        forecast['Total Requests'] = (
            forecast['Workbench Questions']
            + forecast['API Normal (Non-Cursor)']
            + forecast['GitHub Requests']
            + forecast['Cursor Total Requests']
        )
        forecasts.append(forecast)

    combined = pd.concat(forecasts, ignore_index=True)
    LOGGER.info(
        'Forecast generated for %s users across %s months',
        combined['Email'].nunique(),
        len(FORECAST_MONTHS),
    )
    return combined


def _latest_per_user(frame: pd.DataFrame) -> pd.DataFrame:
    """Select the latest month entry per user to use as forecast base."""

    sorted_frame = frame.sort_values(['Year', 'MonthNumber'])
    latest = sorted_frame.groupby('Email', as_index=False).tail(1).copy()
    LOGGER.info('Using %s rows as forecast baseline', len(latest))
    return latest


def _forecast_multiplier(month_index: int) -> float:
    """Compute cumulative forecast multipliers for Jan/Feb/Mar 2026."""

    if month_index == 1:
        return 1.5
    if month_index == 2:
        return 1.5 * 1.15
    if month_index == 3:
        return 1.5 * 1.15 * 1.15
    return 1.0
