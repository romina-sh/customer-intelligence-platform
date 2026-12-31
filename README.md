# Customer Intelligence Platform

An offline retail dashboard for exploring sales, repeat purchases and customer segments. Python builds a single HTML file with interactive month and segment filters, monthly sales bars and a CSV export.

![Customer intelligence dashboard with synthetic data](preview.png)

## Explore the demo

Download the repository via **Code → Download ZIP**, extract it and open [index.html](index.html) in a browser. The demo contains 1,600 synthetic customers. Select a segment and compare its monthly sales, order volume and average order value. Export CSV downloads the filtered month-by-segment rows.

## Analyze your own sales

Use Python 3.10+ from the repository root. No packages, database or API keys required.

    python src/build.py --csv "path/to/online_retail_II.csv"

Open local.html. It contains aggregate results for the entire input, even when filtered. Keep it private. The source CSV and local report are excluded from Git by default.

Use a Latin-1 CSV with GBP prices and these required columns. Each customer and invoice pair should identify a single order within one month.

    Customer ID,Invoice,InvoiceDate,Quantity,Price
    1001,500001,12/01/2025 09:30,2,14.95

Dates use month/day/year and a 24-hour clock. Blank IDs, cancelled invoices beginning with C, invalid dates and nonpositive prices or quantities are excluded. Repeated lines count toward gross sales. Returns are excluded, so figures differ from net revenue.

## Interpret the dashboard

Segments use recency in days at the last purchase date in the dataset, distinct invoice count and total spend. These are configurable business rules in src/build.py. They do not predict churn.

| Recency | Other criteria | Segment |
| --- | --- | --- |
| Over 90 days | At least 3 orders | At risk |
| Over 90 days | Fewer than 3 orders | Dormant |
| 0–90 days | At least 5 orders and £1,000 spend | Champions |
| 0–90 days | Other repeat buyers | Returning |
| 0–90 days | Single purchase | One order |

Filters show historical purchases of the final groups. Customer counts remain fixed. Exported active customers are distinct within each month and should not be summed across months. Months with no valid purchases anywhere in the input are omitted.

## Development

Edit src/template.html or src/build.py and regenerate the demo. Node.js 20+ is optional for the filter smoke test.

    python src/build.py
    python -m unittest discover -s tests
    node tests/dashboard.cjs

## Author

Romina Shokouhyniaky


## Copyright

Copyright © 2026 Romina Shokouhyniaky. All rights reserved.

[Scope and third-party materials](COPYRIGHT.md)
