# 📊 Job Market Trend Analyzer

A Python tool that scrapes live job listings, stores hiring trends 
in SQLite, and visualizes in-demand skills, top locations, and 
top hiring companies via an interactive Streamlit dashboard.

## 🔍 Features
- One-click scraping with live data refresh button
- KPI cards: Total Jobs, Top Skill, Top Location, Top Company
- Top 10 skills in demand (bar chart)
- Top 10 hiring locations (horizontal bar chart)
- Top 10 companies actively hiring (bar chart)
- Job postings over time trend (line chart)
- Skill & location filters with full job listings table

## 🛠️ Tech Stack
Python | BeautifulSoup | Requests | SQLite | Pandas | Plotly | Streamlit

## 🚀 Live Demo
[Click here to view live dashboard](https://job-market-analyzer-zd6dxxktuhdgv7jctdb8m9.streamlit.app)

## ▶️ Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Hit the **🔄 Scrape Latest Jobs** button in the sidebar to load data.

## 📁 Data
- SQLite database auto-created at `data/jobs.db`
- Re-scraping appends snapshots — useful for tracking trends over time