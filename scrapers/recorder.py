"""
Lake County Recorder scraper.
Pulls Warranty Deed transactions within a given date range.

Requires a registered account at https://www.lcrecorder.com/
Set RECORDER_EMAIL and RECORDER_PASSWORD in your .env file.

Run: python -m scrapers.recorder
"""

import os
from datetime import date, timedelta

import pandas as pd
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

load_dotenv()

RECORDER_URL = "https://www.lcrecorder.com/"


def scrape_recorder(days_back: int = 30, headless: bool = False) -> list[dict]:
    end_date = date.today()
    start_date = end_date - timedelta(days=days_back)
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(RECORDER_URL)
        page.wait_for_load_state("networkidle")

        # --- Login ---
        # TODO: open browser with headless=False, inspect login page, and verify these selectors
        page.get_by_role("link", name="Login").click()
        page.wait_for_load_state("networkidle")
        page.get_by_label("Email").fill(os.environ["RECORDER_EMAIL"])
        page.get_by_label("Password").fill(os.environ["RECORDER_PASSWORD"])
        page.get_by_role("button", name="Login").click()
        page.wait_for_load_state("networkidle")

        # --- Navigate to Advanced Search ---
        # TODO: verify the link text for Advanced Search
        page.get_by_role("link", name="Advanced Search").click()
        page.wait_for_load_state("networkidle")

        # --- Fill search form ---
        # TODO: inspect the Advanced Search form and adjust selectors below
        page.get_by_label("Document Type").select_option(label="Warranty Deed")
        page.get_by_label("Start Date").fill(start_date.strftime("%m/%d/%Y"))
        page.get_by_label("End Date").fill(end_date.strftime("%m/%d/%Y"))
        page.get_by_role("button", name="Search").click()
        page.wait_for_load_state("networkidle")

        # --- Paginate and collect rows ---
        while True:
            # TODO: inspect the results table and adjust the row/cell selectors
            rows = page.locator("table tbody tr").all()
            for row in rows:
                cells = row.locator("td").all_inner_texts()
                if len(cells) < 4:
                    continue
                results.append({
                    # TODO: confirm column order from the actual table headers
                    "buyer_name": cells[0].strip(),
                    "seller_name": cells[1].strip(),
                    "property_address": cells[2].strip(),
                    "recording_date": cells[3].strip(),
                })

            # TODO: adjust the "Next" button selector if pagination differs
            next_btn = page.get_by_role("link", name="Next")
            if not next_btn.is_visible():
                break
            next_btn.click()
            page.wait_for_load_state("networkidle")

        browser.close()

    return results


if __name__ == "__main__":
    records = scrape_recorder(days_back=30)
    if records:
        df = pd.DataFrame(records)
        df.to_csv("recorder_output.csv", index=False)
        print(f"Saved {len(df)} records to recorder_output.csv")
    else:
        print("No records found.")
