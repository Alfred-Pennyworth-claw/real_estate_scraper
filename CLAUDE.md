# Andre App

Identify recent property buyers who are most likely to need home services, score them, and produce a prioritized call list.

## Workflow Overview

### Step 1: Pull Recent Transactions (Recorder)

Source: Lake County Recorder

1. Open the public document search.
2. Filter by document type: Warranty Deed.
3. Set date range: last 7–30 days.
4. Record: buyer name, seller name, property address, recording date.

**Output:** Raw transaction list.

---

### Step 2: Get Property Data (Assessor + GIS)

Sources: Lake County Assessor, Lake County GIS

For each property:
1. Look up the parcel using address or map.
2. Record: parcel number, year built, square footage, property type, assessed value.

**Output:** Enriched property dataset.

---

### Step 3: Confirm Ownership and Mailing Address (Treasurer)

Source: Lake County Treasurer portal

For each parcel:
1. Search by parcel number or address.
2. Record: owner name (confirm matches deed), mailing address.

**Output:** Ownership and mailing data.

---

### Step 4: Lead Scoring

Assign points per record:

| Criterion | Points |
|---|---|
| Year built before 1980 | +3 |
| Buyer is an individual (not LLC) | +2 |
| Mailing address differs from property | +2 |
| Sale price vs. assessed value gap (if known) | +2 |
| Larger property (higher square footage) | +1 |

Priority tiers:
- **High:** score ≥ 6
- **Medium:** score 4–5
- **Low:** score < 4

---

### Step 5: Database

Use Google Sheets or Airtable with these fields:

- Address
- Buyer name
- Mailing address
- Year built
- Square footage
- Assessed value
- Buyer type (individual or LLC)
- Score
- Status (new / contacted / closed)

---

### Step 6: Automated Workflow

Weekly process (Zapier or manual):
1. Pull new deeds from Recorder.
2. Add new records to database.
3. Enrich with Assessor and GIS data.
4. Add ownership data from Treasurer.
5. Apply scoring formula.
6. Filter leads with score ≥ 6.

**Output:** Weekly high-priority call list.

---

### Step 7: Call Strategy

Contact leads within 0–30 days after purchase.

Opening script:
> "I saw you recently purchased a property on [street]. A lot of homes in that area typically need [service]. Are you already working with someone or still planning that out?"

Focus: reference location, reference common needs, ask a simple question.

---

### Step 8: Target Service Categories

Services with high immediate demand after purchase:
- Roofing
- HVAC
- Landscaping
- Cleaning
- Painting
- Flooring

---

### Step 9: Scaling (Once Consistent)

1. Expand date range, tracking weekly.
2. Track repeat buyers.
3. Build segmented lists (homeowners vs. investors).
4. Package lists for resale to local businesses.

---

## Outcome

A continuously updated list of recent buyers, ranked by likelihood to need services, ready for direct human outreach.
