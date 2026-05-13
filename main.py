"""
Full pipeline: Recorder -> Assessor -> Treasurer -> scored lead list.

Usage:
    python main.py              # last 30 days
    python main.py --days 7     # last 7 days
"""

import argparse
import pandas as pd

from scrapers.recorder import scrape_recorder
from scrapers.assessor import scrape_assessor
from scrapers.treasurer import scrape_treasurer


SCORE_WEIGHTS = {
    "year_built_old": 3,      # built before 1980
    "individual_buyer": 2,    # buyer is a person, not LLC
    "different_mailing": 2,   # mailing address != property address
    "large_property": 1,      # square footage above median in dataset
}


def score_lead(row: pd.Series, median_sqft: float) -> int:
    score = 0
    try:
        if int(row.get("year_built", 9999)) < 1980:
            score += SCORE_WEIGHTS["year_built_old"]
    except (ValueError, TypeError):
        pass

    buyer = str(row.get("buyer_name", "")).upper()
    if not any(term in buyer for term in ("LLC", "INC", "CORP", "TRUST", "LP")):
        score += SCORE_WEIGHTS["individual_buyer"]

    prop_addr = str(row.get("property_address", "")).lower().split(",")[0]
    mail_addr = str(row.get("mailing_address", "")).lower().split(",")[0]
    if prop_addr and mail_addr and prop_addr != mail_addr:
        score += SCORE_WEIGHTS["different_mailing"]

    try:
        if float(str(row.get("square_footage", 0)).replace(",", "")) > median_sqft:
            score += SCORE_WEIGHTS["large_property"]
    except (ValueError, TypeError):
        pass

    return score


def priority(score: int) -> str:
    if score >= 6:
        return "high"
    if score >= 4:
        return "medium"
    return "low"


def run(days_back: int = 30):
    print(f"Step 1: Pulling Recorder transactions (last {days_back} days)...")
    transactions = scrape_recorder(days_back=days_back)
    if not transactions:
        print("No transactions found. Exiting.")
        return
    print(f"  Found {len(transactions)} transactions.")

    addresses = [t["property_address"] for t in transactions]

    print("Step 2: Enriching with Assessor data...")
    assessor_data = scrape_assessor(addresses)
    assessor_map = {r["address"]: r for r in assessor_data}

    print("Step 3: Looking up ownership via Treasurer...")
    parcel_numbers = [r.get("parcel_number", "") for r in assessor_data if r.get("parcel_number")]
    treasurer_data = scrape_treasurer(parcel_numbers)
    treasurer_map = {r["parcel_number"]: r for r in treasurer_data}

    print("Step 4: Building scored lead list...")
    rows = []
    for t in transactions:
        addr = t["property_address"]
        assessor = assessor_map.get(addr, {})
        parcel = assessor.get("parcel_number", "")
        treasurer = treasurer_map.get(parcel, {})

        rows.append({
            "address": addr,
            "buyer_name": t.get("buyer_name", ""),
            "seller_name": t.get("seller_name", ""),
            "recording_date": t.get("recording_date", ""),
            "parcel_number": parcel,
            "year_built": assessor.get("year_built", ""),
            "square_footage": assessor.get("square_footage", ""),
            "property_type": assessor.get("property_type", ""),
            "assessed_value": assessor.get("assessed_value", ""),
            "owner_name": treasurer.get("owner_name", ""),
            "mailing_address": treasurer.get("mailing_address", ""),
            "status": "new",
        })

    df = pd.DataFrame(rows)

    sqft_values = pd.to_numeric(
        df["square_footage"].str.replace(",", "", regex=False), errors="coerce"
    )
    median_sqft = sqft_values.median() or 0

    df["score"] = df.apply(lambda row: score_lead(row, median_sqft), axis=1)
    df["priority"] = df["score"].apply(priority)

    df = df.sort_values("score", ascending=False)

    df.to_csv("leads.csv", index=False)
    high = (df["priority"] == "high").sum()
    print(f"\nDone. {len(df)} total leads ({high} high-priority) saved to leads.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=30, help="Days back to pull from Recorder")
    args = parser.parse_args()
    run(days_back=args.days)
