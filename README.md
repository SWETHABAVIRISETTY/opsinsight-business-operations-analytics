# OpsInsight — Business Operations Analytics Platform

A portfolio project designed around business-process operations: service volume, resolution, SLA compliance, quality/rework, team workload and customer experience.

## Why this project is relevant

WNS Intelligent Business Operations work can involve business processes, operational data, service levels, quality and continuous improvement. OpsInsight demonstrates how a junior analyst can turn case-level operational data into measurable KPIs, interactive analysis and practical observations.

## Features

- Interactive dashboard with total cases, resolution rate, SLA compliance, average resolution time and customer rating.
- Filters for date range, process, region and priority.
- Daily workload and case-status visualizations.
- Process-level SLA, rework and customer-rating analysis.
- Team workload comparison, with a reminder not to treat raw volume as a complete employee appraisal.
- Automated operational observations based on the selected data.
- CSV upload with required-column validation.
- Data-quality checks and filtered CSV export.
- Optional SQLite save of the currently loaded dataset.
- Included synthetic sample dataset so the app runs immediately.

## Technology

- Python
- Streamlit (interactive user interface)
- Pandas (data cleaning and analysis)
- Plotly (interactive charts)
- SQLite (local dataset persistence)

## Run on Windows 10/11

1. Install Python 3.10 or newer from https://www.python.org/downloads/ . During setup, select **Add Python to PATH**.
2. Extract the ZIP file.
3. Open the extracted `OpsInsight_WNS_Project` folder.
4. Double-click `run_windows.bat`.
5. Wait while dependencies install. Streamlit should open the dashboard in your browser. If it does not, open the URL printed in the terminal (usually http://localhost:8501).

### Manual run (optional)

Open Command Prompt in the project folder and run:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## CSV format for your own data

The uploaded CSV must contain these columns:

| Column | Meaning | Example |
|---|---|---|
| case_id | Unique case identifier | CASE-1001 |
| date | Case date | 2026-11-01 |
| process | Business process | Customer Support |
| region | Operating region | South |
| agent | Team member label | Agent 01 |
| priority | Case priority | High |
| status | Current status | Closed / Open / Pending |
| resolution_hours | Time spent to resolve (hours) | 4.5 |
| sla_hours | Allowed SLA time (hours) | 8 |
| customer_rating | Customer score from 1 to 5 | 4 |
| rework | Whether the case needed rework | True / False |
| channel | Intake channel | Email / Phone / Chat |

Use only data you are authorized to use. Do not upload customer names, phone numbers, email addresses, account numbers or other personal/confidential information.

## Suggested interview explanation

**Project:** OpsInsight — Business Operations Analytics Platform

“I built OpsInsight using Python, Streamlit, Pandas, Plotly and SQLite. It analyzes operational case data and displays KPIs such as resolution rate, SLA compliance, average resolution time, rework rate and customer ratings. Users can filter by date, process, region and priority, upload a CSV, inspect data quality and export filtered records. The dashboard also highlights areas that may need operational attention. I used synthetic data for the demonstration, so the project does not expose real customer information.”

## Important honesty note

The included records are synthetic sample data, not WNS data and not results from a real company. Describe this as an independently developed portfolio project. Do not claim that it was deployed at WNS or used with live customer records.
