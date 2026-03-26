# scraper.py
# Target  : https://realpython.github.io/fake-jobs/
# Structure: config.py → storage.py → scraper.py  (original 3-file layout)

import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from config import (
    TARGET_URL, SELECTORS,
    SCROLL_PAUSE, PAGE_LOAD_WAIT, MAX_PAGES,
)
from storage import save_to_csv, get_connection, create_table, save_to_db


# ── 1. Browser setup ───────────────────────────────────────────────────
def build_driver() -> webdriver.Chrome:
    """Headless Chrome that mimics a real browser visit."""
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
    )
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


# ── 2. Scroll handler ──────────────────────────────────────────────────
def scroll_to_bottom(driver: webdriver.Chrome, pause: float = SCROLL_PAUSE) -> None:
    """
    Scroll until page height stops growing.
    fake-jobs is fully static so this completes in one pass,
    but the function is kept for compatibility with lazy-loaded sites.
    """
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height


# ── 3. Parse one page ──────────────────────────────────────────────────
def parse_page(html: str) -> list[dict]:
    """
    Extract job fields using confirmed Bulma CSS selectors:
      div.card                       — one card per job
      h2.title.is-5                  — job title
      h3.subtitle.is-6.company       — company name
      p.location                     — city / state
      time                           — posting date
      footer a[href*='/jobs/']       — apply URL (unique per job → dedup key)
    """
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select(SELECTORS["job_cards"])
    results = []

    for card in cards:
        def text(sel: str) -> str:
            el = card.select_one(sel)
            return el.get_text(strip=True) if el else "N/A"

        link_el = card.select_one(SELECTORS["job_link"])
        url = link_el["href"] if link_el else "N/A"

        results.append({
            "title": text(SELECTORS["title"]),
            "company": text(SELECTORS["company"]),
            "location": text(SELECTORS["location"]),
            "date": text(SELECTORS["date"]),
            "url": url,
        })

    # Drop cards where title wasn't found (e.g. banner / ad cards)
    return [r for r in results if r["title"] != "N/A"]


# ── 4. Main scrape loop ────────────────────────────────────────────────
def run_scraper() -> None:
    driver = build_driver()
    conn = get_connection()
    create_table(conn)

    all_records: list[dict] = []

    try:
        # fake-jobs is a single page so MAX_PAGES = 1 in config.py
        # The loop is kept so the structure mirrors the original design
        for page in range(1, MAX_PAGES + 1):
            url = TARGET_URL
            print(f"\n[Page {page}] Loading: {url}")

            driver.get(url)

            # Wait until at least one job card is present in the DOM
            try:
                WebDriverWait(driver, PAGE_LOAD_WAIT).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, SELECTORS["job_cards"])
                    )
                )
            except Exception:
                print(f"  No cards found on page {page}, stopping.")
                break

            # Trigger any lazy-loaded content (no-op on this static site)
            scroll_to_bottom(driver)

            records = parse_page(driver.page_source)
            if not records:
                print("  Empty page, stopping.")
                break

            print(f"  ✓ Found {len(records)} listings")
            all_records.extend(records)

            time.sleep(1)  # polite pause between pages

    finally:
        driver.quit()

    if all_records:
        save_to_csv(all_records)
        save_to_db(all_records, conn)

    conn.close()

    # ── Terminal preview ───────────────────────────────────────────────
    print(f"\n── Preview (first 5 of {len(all_records)}) " + "─" * 30)
    for j in all_records[:5]:
        print(f"  {j['title']:<45} | {j['company']:<30} | {j['location']}")
    if len(all_records) > 5:
        print(f"  … and {len(all_records) - 5} more rows in data/jobs.csv & data/jobs.db")

    print(f"\n✓ Done — {len(all_records)} total records collected.")


if __name__ == "__main__":
    run_scraper()