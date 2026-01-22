"""Plotly figure helpers for AI usage reporting."""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


COLOR_SEQUENCE = [
    '#2E86AB',
    '#F6AE2D',
    '#F26419',
    '#7B2CBF',
    '#2B9E7E',
]


def build_pie_chart(counts: Dict[str, int], title: str) -> go.Figure:
    """Build a Plotly pie chart from category counts."""

    labels = list(counts.keys())
    values = [counts[label] for label in labels]

    fig = px.pie(
        names=labels,
        values=values,
        title=title,
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_traces(textinfo='percent+label')
    fig.update_layout(margin=dict(t=60, l=20, r=20, b=20))
    return fig


def build_stacked_bar(
    frame: pd.DataFrame,
    category_columns: List[str],
    title: str,
) -> go.Figure:
    """Build a stacked bar chart of category counts by chapter."""

    fig = px.bar(
        frame,
        x='Chapter',
        y=category_columns,
        title=title,
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_layout(barmode='stack', xaxis_title='Chapter', yaxis_title='Users')
    fig.update_layout(margin=dict(t=60, l=40, r=20, b=40))
    return fig


def format_table(frame: pd.DataFrame) -> pd.DataFrame:
    """Format numeric columns for HTML display."""

    formatted = frame.copy()
    for column in formatted.columns:
        if column.startswith('%'):
            formatted[column] = formatted[column].map(lambda value: f'{value:.1f}%')
    return formatted
