"""Metric computation and aggregation helpers for AI usage reporting."""

from __future__ import annotations

import logging
from typing import Dict, List

import pandas as pd

from reporting.models import CategoryDefinition

LOGGER = logging.getLogger(__name__)

SECTION_ONE_CATEGORIES: List[CategoryDefinition] = [
    CategoryDefinition('Exceeded Target by 50%+', 1.5, None),
    CategoryDefinition('Exceeded Target < 50%', 1.0, 1.499999),
    CategoryDefinition('Below Target', None, 0.999999),
]

# Percentage bands are expressed as ratios of actual/target.
SECTION_ONE_BANDS: List[CategoryDefinition] = [
    CategoryDefinition('Met or Exceeded Target', 1.0, None),
    CategoryDefinition('Within 0.1% to 15% of Target', 0.85, 0.999999),
    CategoryDefinition('Within 15.1% to 30% of Target', 0.70, 0.849999),
    CategoryDefinition('Within 30.1% to 50% of Target', 0.50, 0.699999),
    CategoryDefinition('Less than 50.1% of Target', None, 0.499999),
]


def add_ratio_and_categories(frame: pd.DataFrame) -> pd.DataFrame:
    """Add ratio and category columns used in the report."""

    updated = frame.copy()
    updated['Target'] = updated['Target'].replace(0, pd.NA)
    updated['TargetRatio'] = (updated['Total Requests'] / updated['Target']).fillna(0)

    updated['OverTargetCategory'] = updated['TargetRatio'].apply(
        lambda ratio: _match_category(ratio, SECTION_ONE_CATEGORIES)
    )
    updated['BandCategory'] = updated['TargetRatio'].apply(
        lambda ratio: _match_category(ratio, SECTION_ONE_BANDS)
    )

    return updated


def summarize_over_target(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize categories for the over/under target table."""

    return _summarize_by_chapter(
        frame,
        category_column='OverTargetCategory',
        category_labels=[category.name for category in SECTION_ONE_CATEGORIES],
    )


def summarize_bands(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize categories for the detailed target proximity table."""

    return _summarize_by_chapter(
        frame,
        category_column='BandCategory',
        category_labels=[category.name for category in SECTION_ONE_BANDS],
    )


def summarize_totals(frame: pd.DataFrame, category_column: str) -> Dict[str, int]:
    """Summarize total counts across all users for a specific category column."""

    totals = frame[category_column].value_counts().to_dict()
    return {label: int(totals.get(label, 0)) for label in sorted(totals.keys())}


def _summarize_by_chapter(
    frame: pd.DataFrame,
    category_column: str,
    category_labels: List[str],
) -> pd.DataFrame:
    """Aggregate categories by chapter, including team size and percentages."""

    group = frame.groupby('Chapter', dropna=False)
    summary_rows = []

    for chapter, group_frame in group:
        team_size = group_frame['Email'].nunique()
        manager_value = _resolve_manager(group_frame)
        category_counts = (
            group_frame[category_column]
            .value_counts()
            .reindex(category_labels, fill_value=0)
        )
        summary = {
            'Chapter': chapter,
            'Manager': manager_value,
            'Team Size': team_size,
        }
        summary.update(category_counts.to_dict())

        if category_column == 'OverTargetCategory':
            above_target = (
                category_counts.get('Exceeded Target by 50%+', 0)
                + category_counts.get('Exceeded Target < 50%', 0)
            )
            summary['% On or Above Target'] = _safe_pct(above_target, team_size)
            summary['% Below Target'] = _safe_pct(category_counts.get('Below Target', 0), team_size)
        else:
            summary['% On or Above Target'] = _safe_pct(
                category_counts.get('Met or Exceeded Target', 0),
                team_size,
            )
            summary['% Below Target'] = _safe_pct(
                team_size - category_counts.get('Met or Exceeded Target', 0),
                team_size,
            )

        summary_rows.append(summary)

    summary_frame = pd.DataFrame(summary_rows)
    return summary_frame.sort_values('Chapter')


def _safe_pct(numerator: int, denominator: int) -> float:
    """Compute percentage with zero-safe handling."""

    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100.0, 1)


def _resolve_manager(group_frame: pd.DataFrame) -> str:
    """Resolve the manager for a chapter, warning if multiple are found."""

    managers = group_frame['Manager'].dropna().unique().tolist()
    if not managers:
        return 'Unknown'
    if len(managers) == 1:
        return managers[0]

    LOGGER.warning(
        'Multiple managers found for chapter %s: %s',
        group_frame['Chapter'].iloc[0],
        managers,
    )
    return '; '.join(sorted(managers))


def _match_category(ratio: float, categories: List[CategoryDefinition]) -> str:
    """Match a ratio to the first category definition that accepts it."""

    for category in categories:
        if category.matches(ratio):
            return category.name
    LOGGER.warning('No category match for ratio %.3f', ratio)
    return 'Unclassified'
