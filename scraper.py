"""Utilities for scraping the Real Python fake jobs board."""

from __future__ import annotations

from typing import Dict, List

import requests
from bs4 import BeautifulSoup


FAKE_JOBS_URL = "https://realpython.github.io/fake-jobs/"
REQUEST_TIMEOUT = 10


def classify_skill(title: str) -> str:
    """Classify a skill based on keywords in the job title."""
    normalized_title = title.lower()

    if "python" in normalized_title:
        return "Python"
    if "data" in normalized_title:
        return "Data"
    if "django" in normalized_title:
        return "Django"
    if "software" in normalized_title:
        return "Software"
    return "Other"


def scrape_jobs() -> List[Dict[str, str]]:
    """Scrape job listings and return normalized job dictionaries."""
    try:
        response = requests.get(FAKE_JOBS_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException:
        return []

    try:
        soup = BeautifulSoup(response.text, "html.parser")
        job_cards = soup.select("div.card-content")
    except Exception:
        return []

    jobs: List[Dict[str, str]] = []
    for card in job_cards:
        title_element = card.select_one("h2.title")
        company_element = card.select_one("h3.subtitle")
        location_element = card.select_one("p.location")
        date_element = card.select_one("time")

        if not all([title_element, company_element, location_element, date_element]):
            continue

        title = title_element.get_text(strip=True)
        company = company_element.get_text(strip=True)
        location = location_element.get_text(" ", strip=True)
        date_posted = (
            date_element.get("datetime", "").strip()
            or date_element.get_text(strip=True)
        )

        if not all([title, company, location, date_posted]):
            continue

        jobs.append(
            {
                "title": title,
                "company": company,
                "location": location,
                "date_posted": date_posted,
                "skill": classify_skill(title),
            }
        )

    return jobs


if __name__ == "__main__":
    scraped_jobs = scrape_jobs()
    print(f"Scraped {len(scraped_jobs)} jobs.")
