# AI Usage Report

Generate an HTML report with tables and charts that summarize AI tool usage and
forecasted trends.

## Setup

```shell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the report

```shell
.venv\Scripts\python.exe fs-ai_usage_analysis.py
```

The report is written to `fs-ai-usage-report.html` in the project root.

## Optional arguments

```shell
.venv\Scripts\python.exe fs-ai_usage_analysis.py ^
  --input-csv fs-eng-ai-usage-trends.csv ^
  --output-html fs-ai-usage-report.html ^
  --log-level INFO
```

## Notes

- The input CSV must include the required columns used by the report pipeline.
- Forecast months (Jan/Feb/Mar 2026) are generated from the latest month per user.
