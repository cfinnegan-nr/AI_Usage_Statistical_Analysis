"""CLI entrypoint for AI usage analysis reporting."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = PROJECT_ROOT / 'src'
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from reporting.models import DataValidationError
from reporting.pipeline import generate_report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='Generate AI usage analysis HTML report.',
    )
    parser.add_argument(
        '--input-csv',
        type=Path,
        default=Path('fs-eng-ai-usage-trends.csv'),
        help='Path to the input CSV file.',
    )
    parser.add_argument(
        '--output-html',
        type=Path,
        default=Path('fs-ai-usage-report.html'),
        help='Path to the output HTML report.',
    )
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging verbosity for diagnostics.',
    )
    return parser


def _configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    )


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    _configure_logging(args.log_level)

    try:
        generate_report(args.input_csv, args.output_html)
    except DataValidationError as exc:
        logging.getLogger(__name__).error('Validation failed: %s', exc)
        return 1
    except OSError as exc:
        logging.getLogger(__name__).error('File system error: %s', exc)
        return 2
    except ValueError as exc:
        logging.getLogger(__name__).error('Unexpected value: %s', exc)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
