# config.py
# Settings for: https://realpython.github.io/fake-jobs/
# Selectors confirmed from live page (Bulma CSS framework)

TARGET_URL = "https://realpython.github.io/fake-jobs/"

# CSS selectors — confirmed from live HTML inspection
SELECTORS = {
    "job_cards": "div.card",
    "title": "h2.title.is-5",
    "company": "h3.subtitle.is-6.company",
    "location": "p.location",
    "date": "time",
    "job_link": "footer a[href*='/jobs/']",
}

# This site is a single static page — no pagination, no lazy loading
# Selenium still ensures JS-rendered content is fully loaded
SCROLL_PAUSE = 1
PAGE_LOAD_WAIT = 10  # seconds to wait for first card to appear
MAX_PAGES = 1  # single-page site

# Storage paths
CSV_PATH = "data/jobs.csv"
DB_PATH = "data/jobs.db"
DB_TABLE = "job_listings"