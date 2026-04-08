# Lightspeed K-Series Financial Data Puller

Pulls daily financial data from the Lightspeed K-Series API (V1 and V2 endpoints) and saves each day's response as a JSON file.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your token, business location ID, and desired date range.

## Usage

```bash
# V1 - dailyFinancials endpoint
python3 app.py
# V2 - sales-daily endpoint
python3 app_v2.py
```

Output is saved to `./financials/` (V1) and `./financials_v2/` (V2).

## Configuration

All config lives in `.env`. See `.env.example` for the full list of variables. Both scripts share the same `.env` file — only the base URL differs between V1 and V2.

## Analysis

Requires `jq`. These commands help compare V1 and V2 responses side by side.

### Summary — extract `dataComplete` and `nextStartOfDayAsIso8601`

Generates a quick overview of each day's completion status per endpoint.

```bash
echo "V1" > v1_summary.txt
for f in financials/dailyFinancials_*.json; do
  jq -r '"  \"nextStartOfDayAsIso8601\": \"\(.nextStartOfDayAsIso8601)\",\n  \"dataComplete\": \(.dataComplete)\n"' "$f" >> v1_summary.txt
done

echo "V2" > v2_summary.txt
for f in financials_v2/sales-daily_*.json; do
  jq -r '"  \"nextStartOfDayAsIso8601\": \"\(.nextStartOfDayAsIso8601)\",\n  \"dataComplete\": \(.dataComplete)\n"' "$f" >> v2_summary.txt
done
```

### Empty — detect days with missing sales data

Checks the `sales` array length in each JSON file and groups results by empty vs non-empty, including the `dataComplete` flag for cross-referencing.

```bash
# V1
echo "V1 - Empty sales days:" > v1_empty.txt
for f in financials/dailyFinancials_*.json; do
  count=$(jq '.sales | length' "$f")
  if [ "$count" -eq 0 ]; then
    echo "  $(basename "$f"): sales=[], dataComplete=$(jq '.dataComplete' "$f")" >> v1_empty.txt
  fi
done

echo "" >> v1_empty.txt
echo "V1 - Non-empty sales days:" >> v1_empty.txt
for f in financials/dailyFinancials_*.json; do
  count=$(jq '.sales | length' "$f")
  if [ "$count" -gt 0 ]; then
    echo "  $(basename "$f"): sales count=$count, dataComplete=$(jq '.dataComplete' "$f")" >> v1_empty.txt
  fi
done

# V2
echo "V2 - Empty sales days:" > v2_empty.txt
for f in financials_v2/sales-daily_*.json; do
  count=$(jq '.sales | length' "$f")
  if [ "$count" -eq 0 ]; then
    echo "  $(basename "$f"): sales=[], dataComplete=$(jq '.dataComplete' "$f")" >> v2_empty.txt
  fi
done

echo "" >> v2_empty.txt
echo "V2 - Non-empty sales days:" >> v2_empty.txt
for f in financials_v2/sales-daily_*.json; do
  count=$(jq '.sales | length' "$f")
  if [ "$count" -gt 0 ]; then
    echo "  $(basename "$f"): sales count=$count, dataComplete=$(jq '.dataComplete' "$f")" >> v2_empty.txt
  fi
done
```

## Troubleshooting

Both scripts use `load_dotenv(override=True)`, so the `.env` file should always take priority over your shell environment. If for some reason the script is still using stale values (e.g. a wrong business location ID), your shell may have exported those variables in a previous session. Clear them before running:

```bash
unset BASE_URL BUSINESS_LOCATION_ID AUTH_TOKEN INCLUDE_PARAMS START_DATE END_DATE SLEEP_SECONDS V1_BASE_URL V2_BASE_URL
python3 app.py
```
