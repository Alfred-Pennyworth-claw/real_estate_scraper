"""
Lake County Treasurer scraper.
Looks up owner name and mailing address by parcel number or property address.

Portal: https://in-lake.publicaccessnow.com/PropertyTax/TaxSearch.aspx

Run: python -m scrapers.treasurer
"""

import pandas as pd
from playwright.sync_api import sync_playwright

TREASURER_SEARCH_URL = "https://in-lake.publicaccessnow.com/PropertyTax/TaxSearch.aspx"


def scrape_treasurer(parcels: list[str], headless: bool = False) -> list[dict]:
    """
    Look up each parcel number (or address) and return owner + mailing address.
    Pass parcel numbers when available; the portal also accepts street addresses.
    """
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        for parcel in parcels:
            page.goto(TREASURER_SEARCH_URL)
            page.wait_for_load_state("networkidle")

            # --- Choose search type and enter query ---
            # The portal supports: Owner Name, Parcel Number, Address
            # TODO: inspect the search form — there may be radio buttons or a dropdown
            #       to select search type before filling the input.
            search_input = page.get_by_label("Parcel Number")  # TODO: verify label text
            search_input.fill(parcel)
            page.get_by_role("button", name="Search").click()
            page.wait_for_load_state("networkidle")

            # --- Click into the first result if a list is returned ---
            # TODO: the portal may go directly to a detail page or show a list first
            first_result = page.locator("table tbody tr").first
            if first_result.is_visible():
                first_result.locator("a").first.click()
                page.wait_for_load_state("networkidle")

            # --- Extract owner and mailing address ---
            # TODO: inspect the detail page and update selectors/label text below
            def get_field(label: str) -> str:
                try:
                    locator = page.get_by_text(label, exact=False).locator("xpath=following-sibling::*[1]")
                    return locator.inner_text().strip()
                except Exception:
                    return ""

            results.append({
                "parcel_number": parcel,
                "owner_name": get_field("Owner Name"),       # TODO: confirm label text
                "mailing_address": get_field("Mailing Address"),  # TODO: confirm label text
            })

        browser.close()

    return results


if __name__ == "__main__":
    # Replace with real parcel numbers from assessor output
    test_parcels = [
        "45-01-234-567-000",
        "45-02-345-678-000",
    ]
    records = scrape_treasurer(test_parcels)
    if records:
        df = pd.DataFrame(records)
        df.to_csv("treasurer_output.csv", index=False)
        print(f"Saved {len(df)} records to treasurer_output.csv")
    else:
        print("No records found.")
