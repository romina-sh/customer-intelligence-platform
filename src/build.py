"""Build a standalone dashboard from an Online Retail transaction CSV."""
import argparse
import csv
import json
import random
from collections import defaultdict
from datetime import datetime, date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def demo():
    rng = random.Random(42)
    for customer in range(1600):
        start = rng.randrange(365)
        repeat = rng.choice([1, 1, 2, 4, 8, 15])
        for order in range(repeat):
            day = date(2025, 1, 1) + timedelta(days=start + order * rng.randint(12, 38))
            if day.year == 2025:
                yield {"Customer ID": str(customer), "Invoice": f"{customer}-{order}",
                       "InvoiceDate": day.strftime("%m/%d/%Y %H:%M"),
                       "Price": str(rng.randint(400, 18000)/100), "Quantity": str(rng.randint(1, 5))}


def segment(recency, frequency, spend):
    if recency > 90:
        return "At risk" if frequency >= 3 else "Dormant"
    if frequency >= 5 and spend >= 1000:
        return "Champions"
    return "Returning" if frequency >= 2 else "One order"


def analyze(rows):
    orders = defaultdict(Decimal)
    skipped = 0
    for row in rows:
        try:
            customer = row["Customer ID"].strip()
            invoice = row["Invoice"].strip()
            day = datetime.strptime(row["InvoiceDate"], "%m/%d/%Y %H:%M").date()
            qty, price = Decimal(row["Quantity"]), Decimal(row["Price"])
            if (not customer or not invoice or invoice.upper().startswith("C")
                    or not qty.is_finite() or not price.is_finite() or min(qty, price) <= 0):
                raise ValueError
        except (ValueError, InvalidOperation, AttributeError, TypeError):
            skipped += 1
            continue
        orders[day, customer, invoice] += qty * price
    if not orders:
        raise ValueError("No valid purchases. Check the README for date and column formats.")
    end = max(key[0] for key in orders)
    customers = defaultdict(lambda: [0, Decimal(0), set()])
    for (day, customer, invoice), amount in sorted(orders.items()):
        profile = customers[customer]
        profile[0] = (end - day).days
        profile[1] += amount
        profile[2].add(invoice)
    groups = {}
    counts = defaultdict(int)
    for customer, (age, spend, invoices) in customers.items():
        name = segment(age, len(invoices), spend)
        groups[customer] = name
        counts[name] += 1
    monthly = defaultdict(lambda: [Decimal(0), set(), set()])
    for (day, customer, invoice), amount in orders.items():
        bucket = monthly[day.isoformat()[:7], groups[customer]]
        bucket[0] += amount
        bucket[1].add((customer, invoice))
        bucket[2].add(customer)
    return dict(end=str(end), excluded=skipped, counts=dict(counts),
                rows=[dict(month=m, segment=s, sales=float(v.quantize(Decimal(".01"))),
                           orders=len(i), active=len(c))
                      for (m, s), (v, i, c) in sorted(monthly.items())])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if args.csv:
        with args.csv.open(encoding="latin1", newline="") as stream:
            data = analyze(csv.DictReader(stream))
    else:
        data = analyze(demo())
    data["demo"] = not args.csv
    target = ROOT / ("local.html" if args.csv else "index.html")
    page = (ROOT / "src/template.html").read_text(encoding="utf8")
    target.write_text(page.replace("__DATA__", json.dumps(data)), encoding="utf8")
    print(target, sum(data["counts"].values()), "customers,", data["excluded"], "excluded rows")


if __name__ == "__main__":
    main()
