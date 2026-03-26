FakeJobs Scraper
Web scraping with Python, Selenium & BeautifulSoup
Target: https://realpython.github.io/fake-jobs/   |   Language: Python 3.10+   |   Output: CSV + SQLite

1. Overview
This project scrapes all 100 job listings from the Real Python fake-jobs practice site and stores them in two formats: a CSV file for quick inspection and a SQLite database for queryable, duplicate-free storage.
The scraper is built using a three-file architecture so that each concern is isolated. Changing the target site only requires editing config.py — the other files stay untouched.
2. Project Structure

File	Purpose
config.py	Central settings: URL, CSS selectors, delays, file paths
scraper.py	Main engine: Selenium driver, scroll handler, BS4 parser, loop
storage.py	Helpers: write to CSV, create SQLite table, insert with dedup
query_data.py	Post-run analysis: filter jobs, group by state, preview CSV
data/jobs.csv	Output: all scraped records, append-safe
data/jobs.db	Output: SQLite database, UNIQUE constraint prevents duplicates

3. Requirements
Python packages
•	selenium — controls the Chrome browser
•	beautifulsoup4 — parses rendered HTML
•	webdriver-manager — auto-downloads the correct ChromeDriver

Install all dependencies
pip install selenium beautifulsoup4 webdriver-manager

System requirement
•	Google Chrome must be installed on your machine
•	Python 3.10 or higher is recommended

4. Quick Start
Step 1 — Clone or download the project folder.
git clone https://github.com/yourname/fakejobs-scraper.git
Step 2 — Install dependencies.
pip install selenium beautifulsoup4 webdriver-manager
Step 3 — Run the scraper.
python scraper.py
Step 4 — (Optional) Query the results.
python query_data.py

5. Expected Terminal Output
[INFO] Launching Chrome -> https://realpython.github.io/fake-jobs/
[INFO] Page loaded, parsing HTML ...
[INFO] Found 100 listings
[CSV]  v 100 records saved -> data/jobs.csv
[DB]   v 100/100 new rows inserted -> data/jobs.db

-- Preview (first 5 of 100) ----------------------------
  Senior Python Developer       | Payne, Roberts and Davis | Stewartbury, AA
  Energy engineer               | Vasquez-Davidson         | Christopherville, AA
  ... and 95 more rows in data/jobs.csv & data/jobs.db

6. Configuration (config.py)
All settings live in config.py. This is the only file you edit when switching to a new target site.

Confirmed CSS selectors for this site

Key	CSS Selector	Extracts
job_cards	div.card	One card per job listing
title	h2.title.is-5	Job title text
company	h3.subtitle.is-6.company	Employer / company name
location	p.location	City and state
date	time	Posting date
job_link	footer a[href*='/jobs/']	Apply URL (dedup key)

Other settings
•	TARGET_URL — the page to scrape
•	MAX_PAGES — set to 1 for this single-page site; increase for paginated sites
•	PAGE_LOAD_WAIT — seconds Selenium waits for the first card to appear (default: 10)
•	SCROLL_PAUSE — pause between scroll steps for lazy-loaded pages (default: 1)
•	CSV_PATH / DB_PATH — where output files are written

7. How It Works
scraper.py
•	build_driver() — launches headless Chrome with a real user-agent string
•	scroll_to_bottom() — scrolls until page height stops growing, triggering lazy-loaded content
•	WebDriverWait — holds execution until job cards appear in the DOM, avoiding timing errors
•	parse_page() — passes driver.page_source (fully rendered HTML) to BeautifulSoup
•	The main loop calls all the above per page, then hands results to storage.py
storage.py
•	save_to_csv() — appends rows to CSV; writes the header only when the file is new
•	create_table() — creates the SQLite table if it does not exist
•	save_to_db() — uses INSERT OR IGNORE so re-running the script never creates duplicates
•	The url column is declared UNIQUE in SQLite — this is the deduplication key
query_data.py
•	Counts all rows in the database
•	Filters jobs whose title contains 'Python'
•	Groups all jobs by the two-letter state code in their location
•	Prints the first three rows from the CSV as a sanity check

8. Output Schema
Both the CSV and the SQLite table share the same five data fields, plus metadata added by storage.py.

Column	Type	Description
title	TEXT	Job title e.g. Senior Python Developer
company	TEXT	Employer name e.g. Payne, Roberts and Davis
location	TEXT	City and state e.g. Stewartbury, AA
date	TEXT	Posting date e.g. 2021-04-08
url	TEXT	Full apply URL — UNIQUE key for deduplication
scraped_at	DATETIME	Timestamp inserted automatically by SQLite (DB only)


9. Adapting to Other Sites
Because all site-specific values are isolated in config.py, switching targets is a five-step process:

1.	Open the target page in Chrome and press F12 to open DevTools.
2.	Use the Inspector to identify the CSS selectors for each field.
3.	Update TARGET_URL and SELECTORS in config.py.
4.	If the site is paginated, set MAX_PAGES and add a page parameter to the URL.
5.	Run python scraper.py and verify the preview output.


10. Troubleshooting

Problem	Fix
SessionNotCreatedException	Chrome version mismatch — run: pip install --upgrade webdriver-manager
No cards found on page 1	Selectors changed — re-inspect the site and update config.py
0 rows inserted into DB	All URLs already exist in the DB — this is correct behaviour on re-runs
ModuleNotFoundError: selenium	Run: pip install selenium beautifulsoup4 webdriver-manager
PermissionError on data/jobs.csv	Close the file in Excel/Numbers before running the script again


11. Legal & Ethical Notes
•	This scraper targets a purpose-built practice site — scraping it is explicitly intended and safe.
•	For real sites, always check robots.txt before scraping.
•	Use polite delays (SCROLL_PAUSE, time.sleep) to avoid overloading servers.
•	Do not scrape personal data without a legal basis under applicable data protection law.

Built as a learning project — Python automation series
