"""End-to-end pipeline orchestration for AI usage analysis."""

from __future__ import annotations

import logging
from pathlib import Path

from reporting.data_loader import load_usage_data
from reporting.forecast import build_forecast_dataset
from reporting.report_writer import write_html_report

LOGGER = logging.getLogger(__name__)


def generate_report(csv_path: Path, output_path: Path) -> None:
    """Generate the AI usage HTML report from a CSV input."""

    LOGGER.info('Starting report generation for %s', csv_path)
    usage_frame = load_usage_data(csv_path)
    forecast_frame = build_forecast_dataset(usage_frame)
    write_html_report(usage_frame, forecast_frame, output_path)
    LOGGER.info('Report generation completed')
