"""
Lake County Assessor scraper (XSoft Engage portal).
Looks up property data by address and returns parcel details.

Portal: https://engage.xsoftinc.com/lake

Run: python -m scrapers.assessor
"""

import pandas as pd
from playwright.sync_api import sync_playwright

ASSESSOR_URL = "https://engage.xsoftinc.com/lake"


def scrape_assessor(addresses: list[str], headless: bool = False) -> list[dict]:
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        for address in addresses:
            page.goto(ASSESSOR_URL)
            page.wait_for_load_state("networkidle")

            # --- Enter address in search box ---
            # TODO: inspect the portal search input and adjust selector
            search_input = page.get_by_placeholder("Search by address or parcel")  # adjust placeholder text
            search_input.fill(address)
            search_input.press("Enter")
            page.wait_for_load_state("networkidle")

            # --- Click into the first result ---
            # TODO: verify the result list item selector
            first_result = page.locator(".search-result-item").first  # adjust class name
            if not first_result.is_visible():
                print(f"No result for: {address}")
                continue
            first_result.click()
            page.wait_for_load_state("networkidle")

            # --- Extract parcel detail fields ---
            # TODO: inspect the detail page and update each selector/label below
            def get_field(label: str) -> str:
                try:
                    # Common pattern on XSoft portals: label in one cell, value in the next
                    locator = page.get_by_text(label, exact=False).locator("xpath=following-sibling::*[1]")
                    return locator.inner_text().strip()
                except Exception:
                    return ""

            results.append({
                "address": address,
                "parcel_number": get_field("Parcel"),         # TODO: confirm label text
                "year_built": get_field("Year Built"),
                "square_footage": get_field("Total Area"),    # TODO: confirm label text
                "property_type": get_field("Property Class"), # TODO: confirm label text
                "assessed_value": get_field("Net Assessed"),  # TODO: confirm label text
            })

        browser.close()

    return results


if __name__ == "__main__":
    # Replace with real addresses from recorder output
    test_addresses = [
        "123 Main St, Gary, IN",
        "456 Oak Ave, Hammond, IN",
    ]
    records = scrape_assessor(test_addresses)
    if records:
        df = pd.DataFrame(records)
        df.to_csv("assessor_output.csv", index=False)
        print(f"Saved {len(df)} records to assessor_output.csv")
    else:
        print("No records found.")
