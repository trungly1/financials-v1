#!/usr/bin/env python3
"""
Compare V1 and V2 daily financial JSON responses.
Outputs a combined CSV (and optionally an HTML table) showing
sales count, dataComplete, and match status per date.

Usage:
    python3 compare.py              # CSV only
    python3 compare.py --html       # CSV + HTML
"""

import json
import csv
import argparse
from pathlib import Path

V1_DIR = Path("financials")
V2_DIR = Path("financials_v2")
CSV_OUT = "comparison.csv"
HTML_OUT = "comparison.html"


def parse_files(directory: Path, prefix: str) -> dict:
    """Read all JSON files in a directory and return {date_str: {sales_count, dataComplete}}."""
    results = {}
    for f in sorted(directory.glob(f"{prefix}*.json")):
        # Extract date from filename: dailyFinancials_2026-03-09.json -> 2026-03-09
        date_str = f.stem.split("_", 1)[-1]
        with open(f) as fh:
            data = json.load(fh)
        results[date_str] = {
            "sales_count": len(data.get("sales", [])),
            "dataComplete": data.get("dataComplete"),
        }
    return results


def build_rows(v1: dict, v2: dict) -> list[dict]:
    """Merge V1 and V2 data into a sorted list of comparison rows."""
    all_dates = sorted(set(v1.keys()) | set(v2.keys()))
    rows = []
    for date in all_dates:
        v1d = v1.get(date, {})
        v2d = v2.get(date, {})
        v1_sales = v1d.get("sales_count", "—")
        v1_complete = v1d.get("dataComplete", "—")
        v2_sales = v2d.get("sales_count", "—")
        v2_complete = v2d.get("dataComplete", "—")
        sales_match = v1_sales == v2_sales
        complete_match = v1_complete == v2_complete
        rows.append({
            "date": date,
            "v1_sales": v1_sales,
            "v1_dataComplete": v1_complete,
            "v2_sales": v2_sales,
            "v2_dataComplete": v2_complete,
            "sales_match": sales_match,
            "complete_match": complete_match,
            "full_match": sales_match and complete_match,
        })
    return rows


def write_csv(rows: list[dict], path: str):
    fields = ["date", "v1_sales", "v1_dataComplete", "v2_sales", "v2_dataComplete",
              "sales_match", "complete_match", "full_match"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV written to {path}")


def write_html(rows: list[dict], path: str):
    header = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>V1 vs V2 Comparison</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 2rem; }
table { border-collapse: collapse; width: 100%; font-size: 13px; font-family: 'SF Mono', Consolas, monospace; }
th { padding: 8px 10px; text-align: left; border-bottom: 2px solid #444; font-weight: 600; }
td { padding: 6px 10px; border-bottom: 1px solid #ddd; }
.mismatch { background: #fef3cd; }
.bad { color: #a32d2d; font-weight: 600; }
.ok { color: #639922; }
</style>
</head>
<body>
<h2>V1 vs V2 daily financials comparison</h2>
<table>
<thead>
<tr>
  <th>Date</th>
  <th>V1 sales</th><th>V1 dataComplete</th>
  <th>V2 sales</th><th>V2 dataComplete</th>
  <th>Match</th>
</tr>
</thead>
<tbody>
"""
    body = ""
    for r in rows:
        cls = "" if r["full_match"] else ' class="mismatch"'
        icon = '<span class="ok">&#10003;</span>' if r["full_match"] else '<span class="bad">&#10007;</span>'

        def cell(val, match):
            if not match:
                return f'<td class="bad">{val}</td>'
            return f"<td>{val}</td>"

        body += f'<tr{cls}>'
        body += f'<td><strong>{r["date"]}</strong></td>'
        body += cell(r["v1_sales"], r["sales_match"])
        body += cell(r["v1_dataComplete"], r["complete_match"])
        body += cell(r["v2_sales"], r["sales_match"])
        body += cell(r["v2_dataComplete"], r["complete_match"])
        body += f"<td>{icon}</td>"
        body += "</tr>\n"

    footer = "</tbody></table></body></html>"

    with open(path, "w") as f:
        f.write(header + body + footer)
    print(f"HTML written to {path}")


def main():
    parser = argparse.ArgumentParser(description="Compare V1 and V2 financial JSON responses")
    parser.add_argument("--html", action="store_true", help="Also generate an HTML comparison table")
    args = parser.parse_args()

    v1 = parse_files(V1_DIR, "dailyFinancials_")
    v2 = parse_files(V2_DIR, "sales-daily_")
    rows = build_rows(v1, v2)

    write_csv(rows, CSV_OUT)
    if args.html:
        write_html(rows, HTML_OUT)

    # Print summary
    mismatches = [r for r in rows if not r["full_match"]]
    print(f"\n{len(rows)} days compared, {len(mismatches)} mismatches")
    if mismatches:
        for r in mismatches:
            flags = []
            if not r["sales_match"]:
                flags.append(f"sales: V1={r['v1_sales']} vs V2={r['v2_sales']}")
            if not r["complete_match"]:
                flags.append(f"dataComplete: V1={r['v1_dataComplete']} vs V2={r['v2_dataComplete']}")
            print(f"  {r['date']}: {', '.join(flags)}")


if __name__ == "__main__":
    main()
