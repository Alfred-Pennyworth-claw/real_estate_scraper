# real_estate_scraper

Identifies recent property buyers in Lake County, Indiana who are most likely to need home services. Pulls public records from three county portals, scores each lead, and outputs a prioritized call list as a CSV.

---

## File Structure

```
real_estate_scraper/
├── main.py                  # Full pipeline: scrape → enrich → score → leads.csv
├── requirements.txt         # Python dependencies
├── .env.example             # Template for credentials (copy to .env)
├── CLAUDE.md                # Project context and workflow documentation
└── scrapers/
    ├── recorder.py          # Step 1 — Warranty Deed transactions (Lake County Recorder)
    ├── assessor.py          # Step 2 — Parcel/property details (Lake County Assessor)
    └── treasurer.py         # Step 3 — Owner name + mailing address (Lake County Treasurer)
```

---

## How It Works

The pipeline runs in three steps, then scores and ranks every lead.

### Step 1 — Recorder (`scrapers/recorder.py`)
Logs into the [Lake County Recorder](https://www.lcrecorder.com/) and pulls all **Warranty Deed** filings within a given date range. Extracts:
- Buyer name
- Seller name
- Property address
- Recording date

### Step 2 — Assessor (`scrapers/assessor.py`)
Searches the [Lake County Assessor portal](https://engage.xsoftinc.com/lake) for each address found in Step 1. Extracts:
- Parcel number
- Year built
- Square footage
- Property type
- Assessed value

### Step 3 — Treasurer (`scrapers/treasurer.py`)
Searches the [Lake County Treasurer portal](https://in-lake.publicaccessnow.com/) by parcel number to confirm ownership. Extracts:
- Owner name
- Mailing address

### Step 4 — Lead Scoring (`main.py`)
Each record is scored on five criteria:

| Criterion | Points |
|---|---|
| Year built before 1980 | +3 |
| Buyer is an individual (not LLC/Corp/Trust) | +2 |
| Mailing address differs from property address | +2 |
| Sale price vs. assessed value gap | +2 |
| Square footage above median in the dataset | +1 |

Priority tiers:

| Score | Priority |
|---|---|
| ≥ 6 | High |
| 4 – 5 | Medium |
| < 4 | Low |

Output is saved to `leads.csv`, sorted high-to-low by score.

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure credentials

The Recorder portal requires a registered account. Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```
RECORDER_EMAIL=your_email@example.com
RECORDER_PASSWORD=your_password
```

> `.env` is gitignored and will never be committed.

---

## Usage

### Full pipeline

```bash
python main.py              # pulls last 30 days
python main.py --days 7     # pulls last 7 days
```

Produces `leads.csv` with all fields merged and a `score` and `priority` column added.

### Run a single scraper

Each scraper can be run standalone for testing:

```bash
python -m scrapers.recorder     # outputs recorder_output.csv
python -m scrapers.assessor     # outputs assessor_output.csv (uses test addresses)
python -m scrapers.treasurer    # outputs treasurer_output.csv (uses test parcel numbers)
```

---

## Calibrating Selectors

All three sites are JavaScript-rendered. The scrapers use Playwright to drive a real browser, but the CSS/ARIA selectors targeting form fields and result tables are marked with `# TODO` comments and need to be verified against the live DOM before the scripts will work end-to-end.

**To calibrate:**

1. Run any scraper with `headless=False` (the default).
2. When the browser opens, use DevTools (`F12`) to inspect the form fields and result tables.
3. Update the selectors in the scraper file to match what you find.

The most common things to verify:
- Login form field labels (`Email`, `Password`)
- Advanced Search filter labels (`Document Type`, `Start Date`, `End Date`)
- Result table column order
- Parcel detail page field labels (`Year Built`, `Total Area`, etc.)

---

## Target Service Categories

Once you have a scored call list, focus outreach on services with high immediate demand after purchase:

- Roofing · HVAC · Landscaping · Cleaning · Painting · Flooring

Suggested opening:
> *"I saw you recently purchased a property on [street]. A lot of homes in that area typically need [service]. Are you already working with someone or still planning that out?"*
