# Job Market Trend Analyzer

A small Python project that scrapes job listings from the Real Python fake jobs board, stores them in SQLite, and explores hiring trends in a Streamlit dashboard.

## Project Structure

```text
job-market-analyzer/
├── data/
│   └── jobs.db
├── scraper.py
├── analyzer.py
├── app.py
├── requirements.txt
└── README.md
```

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install the dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

Start the Streamlit dashboard:

```bash
streamlit run app.py
```

Use the `🔄 Scrape Latest Jobs` button in the sidebar to pull job listings into the database.

## Notes

- The SQLite database is created automatically at `data/jobs.db`.
- The project uses only built-in `sqlite3` for database storage.
- Re-scraping appends additional rows, which is useful for trend snapshots over time.
