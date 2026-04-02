"""Streamlit dashboard for job market trend analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from analyzer import get_all_jobs, jobs_over_time, save_jobs, top_companies, top_locations, top_skills
from scraper import scrape_jobs


st.set_page_config(page_title="Job Market Trend Analyzer", layout="wide")
st.title("📊 Job Market Trend Analyzer")
st.caption("Track hiring patterns from the Real Python fake jobs board.")


def apply_filters(df: pd.DataFrame, selected_skills: list[str], location_query: str) -> pd.DataFrame:
    """Apply sidebar filters to the job listings DataFrame."""
    filtered_df = df.copy()

    if not filtered_df.empty and selected_skills and "All" not in selected_skills:
        filtered_df = filtered_df[filtered_df["skill"].isin(selected_skills)]

    if not filtered_df.empty and location_query:
        filtered_df = filtered_df[
            filtered_df["location"].str.contains(location_query, case=False, na=False)
        ]

    return filtered_df


def metric_value(series: pd.Series, fallback: str = "N/A") -> str:
    """Return the top index label from a counts series."""
    if series.empty:
        return fallback
    return str(series.idxmax())


def render_chart(title: str, chart_data: pd.Series, chart_kind: str) -> None:
    """Render a Plotly chart or a graceful empty state."""
    st.subheader(title)
    if chart_data.empty:
        st.info("No data available for this chart yet.")
        return

    plot_df = chart_data.rename_axis("label").reset_index(name="count")

    if chart_kind == "skills":
        figure = px.bar(plot_df, x="label", y="count", labels={"label": "Skill", "count": "Jobs"})
    elif chart_kind == "locations":
        plot_df = plot_df.sort_values("count", ascending=True)
        figure = px.bar(
            plot_df,
            x="count",
            y="label",
            orientation="h",
            labels={"label": "Location", "count": "Jobs"},
        )
    elif chart_kind == "companies":
        figure = px.bar(plot_df, x="label", y="count", labels={"label": "Company", "count": "Jobs"})
    else:
        figure = px.line(
            plot_df.sort_values("label"),
            x="label",
            y="count",
            markers=True,
            labels={"label": "Date Posted", "count": "Jobs"},
        )

    figure.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(figure, use_container_width=True)


with st.sidebar:
    st.header("Filters")
    scrape_clicked = st.button("🔄 Scrape Latest Jobs", use_container_width=True)

    initial_df = get_all_jobs()
    skill_options = ["All"]
    if not initial_df.empty and "skill" in initial_df.columns:
        skill_options.extend(sorted(initial_df["skill"].dropna().unique().tolist()))

    selected_skills = st.multiselect(
        "Filter by Skill",
        options=skill_options,
        default=["All"],
    )
    location_query = st.text_input("Search by Location")


if scrape_clicked:
    with st.spinner("Scraping latest job listings..."):
        scraped_jobs = scrape_jobs()
        inserted_count = save_jobs(scraped_jobs)

    if scraped_jobs and inserted_count:
        st.success(f"Saved {inserted_count} job listings to the database.")
    elif not scraped_jobs:
        st.warning("No jobs were scraped. Please try again later.")
    else:
        st.warning("No new job listings were saved.")


jobs_df = get_all_jobs()

if jobs_df.empty:
    st.info("No job listings found yet. Use the sidebar button to scrape the latest jobs.")
    st.stop()

available_skills = ["All"] + sorted(jobs_df["skill"].dropna().unique().tolist())
if set(skill_options) != set(available_skills):
    selected_skills = [skill for skill in selected_skills if skill in available_skills] or ["All"]

filtered_jobs = apply_filters(jobs_df, selected_skills, location_query.strip())

if filtered_jobs.empty:
    st.warning("No job listings match the current filters. Try broadening your search.")
    with st.expander("📋 All Job Listings"):
        st.dataframe(filtered_jobs, use_container_width=True)
    st.stop()

skill_counts = top_skills(filtered_jobs)
location_counts = top_locations(filtered_jobs)
company_counts = top_companies(filtered_jobs)
time_counts = jobs_over_time(filtered_jobs)

kpi_columns = st.columns(4)
kpi_columns[0].metric("Total Jobs Found", f"{len(filtered_jobs):,}")
kpi_columns[1].metric("Top Skill in Demand", metric_value(skill_counts))
kpi_columns[2].metric("Top Hiring Location", metric_value(location_counts))
kpi_columns[3].metric("Top Hiring Company", metric_value(company_counts))

left_column, right_column = st.columns(2)

with left_column:
    render_chart("Top 10 Skills in Demand", skill_counts.head(10), "skills")
    render_chart("Top 10 Companies Hiring", company_counts.head(10), "companies")

with right_column:
    render_chart("Top 10 Hiring Locations", location_counts.head(10), "locations")
    render_chart("Job Postings Over Time", time_counts, "timeline")

with st.expander("📋 All Job Listings"):
    display_columns = ["title", "company", "location", "date_posted", "skill", "scraped_at"]
    available_columns = [column for column in display_columns if column in filtered_jobs.columns]
    st.dataframe(filtered_jobs[available_columns], use_container_width=True)
