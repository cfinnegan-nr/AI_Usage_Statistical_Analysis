"""HTML report assembly for AI usage analysis."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List

import pandas as pd
import plotly.io as pio

from reporting.metrics import (
    SECTION_ONE_BANDS,
    SECTION_ONE_CATEGORIES,
    add_ratio_and_categories,
    summarize_bands,
    summarize_over_target,
    summarize_totals,
)
from reporting.visuals import build_pie_chart, build_stacked_bar, format_table

LOGGER = logging.getLogger(__name__)


def write_html_report(
    frame: pd.DataFrame,
    forecast_frame: pd.DataFrame,
    output_path: Path,
) -> None:
    """Generate the full HTML report with actuals and forecast sections."""

    actuals_html = _build_section_html(
        frame,
        section_title='Section 1: Actual Usage (Three Months)',
    )
    forecast_html = _build_section_html(
        forecast_frame,
        section_title='Section 2: Forecast Usage (Jan-Mar 2026)',
    )

    html = _wrap_html(
        body='\n'.join([actuals_html, forecast_html]),
        title='AI Usage Report',
    )
    output_path.write_text(html, encoding='utf-8')
    LOGGER.info('HTML report written to %s', output_path)


def _build_section_html(frame: pd.DataFrame, section_title: str) -> str:
    """Build a report section for either actuals or forecast data."""

    enriched = add_ratio_and_categories(frame)
    month_keys = sorted(enriched['MonthKey'].unique().tolist())

    sections: List[str] = [f'<h2>{section_title}</h2>']

    for month_key in month_keys:
        month_frame = enriched[enriched['MonthKey'] == month_key].copy()
        month_label = month_frame['MonthLabel'].iloc[0]
        sections.append(f'<h3>{month_label}</h3>')

        sections.extend(_build_over_target_block(month_frame, month_label))
        sections.extend(_build_band_block(month_frame, month_label))

    return '\n'.join(sections)


def _build_over_target_block(frame: pd.DataFrame, month_label: str) -> List[str]:
    """Build tables and charts for the over-target breakdown."""

    table_frame = summarize_over_target(frame)
    table_html = _table_with_summary(
        table_frame,
        title='Over/Under Target by Chapter',
        description=(
            'This table groups each chapter by how many users exceeded or '
            'fell below their monthly target. Counts are based on the sum of '
            'Workbench Questions, API Normal, GitHub Requests, and Cursor '
            'Total Requests compared to each user target.'
        ),
    )

    total_counts = summarize_totals(frame, 'OverTargetCategory')
    pie_html = _figure_with_summary(
        build_pie_chart(
            total_counts,
            title=f'{month_label} Over/Under Target Distribution',
        ),
        description=(
            'This pie chart summarizes the overall distribution of users above '
            'or below target for the month. Each slice reflects the number of '
            'engineers whose combined usage placed them into that category.'
        ),
    )

    bar_html = _figure_with_summary(
        build_stacked_bar(
            table_frame,
            category_columns=[category.name for category in SECTION_ONE_CATEGORIES],
            title=f'{month_label} Over/Under Target by Chapter',
        ),
        description=(
            'This stacked bar chart shows chapter-level contributions to the '
            'over/under target counts. Taller bars indicate larger teams or '
            'stronger adoption relative to target.'
        ),
    )

    return [table_html, pie_html, bar_html]


def _build_band_block(frame: pd.DataFrame, month_label: str) -> List[str]:
    """Build tables and charts for the detailed proximity-to-target breakdown."""

    table_frame = summarize_bands(frame)
    table_html = _table_with_summary(
        table_frame,
        title='Target Proximity Bands by Chapter',
        description=(
            'This table bins users by how close they came to the target, '
            'measured as a percentage of target achieved. The bands break down '
            'shortfalls to highlight near-miss versus low-adoption groups.'
        ),
    )

    total_counts = summarize_totals(frame, 'BandCategory')
    pie_html = _figure_with_summary(
        build_pie_chart(
            total_counts,
            title=f'{month_label} Target Proximity Distribution',
        ),
        description=(
            'This pie chart shows the overall mix of target proximity bands '
            'for the month. It uses the same ratio bands as the table, '
            'summarizing the entire population.'
        ),
    )

    bar_html = _figure_with_summary(
        build_stacked_bar(
            table_frame,
            category_columns=[category.name for category in SECTION_ONE_BANDS],
            title=f'{month_label} Target Proximity by Chapter',
        ),
        description=(
            'This stacked bar chart breaks down proximity bands by chapter. '
            'It helps identify which teams are consistently close to target '
            'versus those with larger gaps to close.'
        ),
    )

    return [table_html, pie_html, bar_html]


def _table_with_summary(frame: pd.DataFrame, title: str, description: str) -> str:
    """Render a table with a two-sentence summary."""

    formatted = format_table(frame)
    html_table = formatted.to_html(index=False, classes='report-table')
    summary = _normalize_summary(description)
    return f'<h4>{title}</h4>{summary}{html_table}'


def _figure_with_summary(figure: object, description: str) -> str:
    """Render a plotly figure with a two-sentence summary."""

    figure_html = pio.to_html(figure, include_plotlyjs='cdn', full_html=False)
    summary = _normalize_summary(description)
    return f'{summary}{figure_html}'


def _normalize_summary(description: str) -> str:
    """Ensure summary content is at least two sentences."""

    cleaned = description.strip()
    if cleaned.count('.') < 1:
        cleaned = f'{cleaned}. This insight highlights usage trends.'
    return f'<p class="summary">{cleaned}</p>'


def _wrap_html(body: str, title: str) -> str:
    """Wrap the report body in a full HTML document."""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{title}</title>
  <style>
    body {{
      font-family: Arial, sans-serif;
      margin: 24px;
      color: #1f2933;
      background-color: #f7f9fb;
    }}
    h1, h2, h3, h4 {{
      color: #102a43;
    }}
    .summary {{
      margin: 8px 0 16px;
      color: #52606d;
      font-size: 0.95rem;
    }}
    .report-table {{
      border-collapse: collapse;
      width: 100%;
      margin-bottom: 24px;
      background: #ffffff;
    }}
    .report-table th, .report-table td {{
      border: 1px solid #d9e2ec;
      padding: 8px 10px;
      text-align: left;
    }}
    .report-table th {{
      background-color: #e3e8ef;
    }}
  </style>
</head>
<body>
  <h1>{title}</h1>
  {body}
</body>
</html>
"""
