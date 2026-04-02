"""Database and analysis helpers for the job market analyzer."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Mapping

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "jobs.db"
TABLE_NAME = "job_listings"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection and ensure the schema exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            date_posted TEXT NOT NULL,
            skill TEXT NOT NULL,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    return connection


def save_jobs(jobs: Iterable[Mapping[str, str]]) -> int:
    """Insert scraped jobs into the database and return the number inserted."""
    jobs = list(jobs)
    if not jobs:
        return 0

    rows = [
        (
            job["title"],
            job["company"],
            job["location"],
            job["date_posted"],
            job["skill"],
        )
        for job in jobs
    ]

    with get_connection() as connection:
        connection.executemany(
            f"""
            INSERT INTO {TABLE_NAME} (title, company, location, date_posted, skill)
            VALUES (?, ?, ?, ?, ?)
            """,
            rows,
        )
        connection.commit()

    return len(rows)


def get_all_jobs() -> pd.DataFrame:
    """Return all job listings as a pandas DataFrame."""
    with get_connection() as connection:
        dataframe = pd.read_sql_query(
            f"SELECT * FROM {TABLE_NAME} ORDER BY scraped_at DESC, id DESC",
            connection,
        )
    return dataframe


def _empty_series(name: str) -> pd.Series:
    return pd.Series(dtype="int64", name=name)


def top_skills(df: pd.DataFrame) -> pd.Series:
    """Return job counts by skill."""
    if df.empty or "skill" not in df.columns:
        return _empty_series("count")
    return df["skill"].value_counts()


def top_locations(df: pd.DataFrame) -> pd.Series:
    """Return the top 10 locations by job count."""
    if df.empty or "location" not in df.columns:
        return _empty_series("count")
    return df["location"].value_counts().head(10)


def top_companies(df: pd.DataFrame) -> pd.Series:
    """Return the top 10 companies by job count."""
    if df.empty or "company" not in df.columns:
        return _empty_series("count")
    return df["company"].value_counts().head(10)


def jobs_over_time(df: pd.DataFrame) -> pd.Series:
    """Return job counts grouped by posted date."""
    if df.empty or "date_posted" not in df.columns:
        return _empty_series("count")
    return df["date_posted"].value_counts().sort_index()
