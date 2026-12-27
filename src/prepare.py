"""Turn the VGChartz title-platform table into tidy, Tableau-ready records."""
import argparse
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

REGIONS = {"NA_Sales": "North America", "EU_Sales": "Europe", "JP_Sales": "Japan", "Other_Sales": "Other"}
REQUIRED = {"Rank", "Name", "Platform", "Year", "Genre", "Publisher", "Global_Sales", *REGIONS}
FIELDS = ["release_id", "title", "platform", "release_year", "genre", "publisher", "region", "units_millions"]

def amount(value):
    try:
        number = Decimal(value)
        if not number.is_finite() or number < 0:
            raise ValueError(value)
        return number
    except (InvalidOperation, TypeError):
        raise ValueError(value)

def prepare(input_file, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    seen = set()
    totals = Counter()
    valid = []
    long = []
    with input_file.open(encoding="utf-8-sig", newline="") as infile:
        reader = csv.DictReader(infile)
        if not REQUIRED.issubset(reader.fieldnames or []):
            raise ValueError("Missing expected columns: " + ", ".join(sorted(REQUIRED - set(reader.fieldnames or []))))
        for row in reader:
            counts["input_rows"] += 1
            release = row["Rank"].strip()
            if not release or release in seen:
                counts["invalid_or_duplicate_rank"] += 1
                continue
            if not all(row[x].strip() for x in ("Name", "Platform", "Genre")):
                counts["missing_dimensions"] += 1
                continue
            try:
                values = {key: amount(row[key]) for key in (*REGIONS, "Global_Sales")}
            except ValueError:
                counts["invalid_sales"] += 1
                continue
            year = row["Year"].strip()
            year = int(year) if year.isdigit() and 1980 <= int(year) <= 2016 else ""
            if not year:
                counts["missing_or_out_of_scope_year"] += 1
            if abs(sum(values[key] for key in REGIONS) - values["Global_Sales"]) > Decimal("0.03"):
                counts["regional_global_difference_over_0_03m"] += 1
            seen.add(release)
            counts["retained_releases"] += 1
            base = dict(release_id=release, title=row["Name"].strip(), platform=row["Platform"].strip(), release_year=year, genre=row["Genre"].strip(), publisher=row["Publisher"].strip() or "Unknown")
            if base["publisher"] == "N/A":
                base["publisher"] = "Unknown"
            valid.append(dict(base, reported_global_units_millions=str(values["Global_Sales"])))
            for key, region in REGIONS.items():
                long.append(dict(base, region=region, units_millions=str(values[key])))
                totals[region] += values[key]
    if not valid:
        raise ValueError("Input contains no valid records")
    for name, rows, fields in [
        ("regional_sales.csv", long, FIELDS),
        ("releases.csv", valid, list(valid[0]))
    ]:
        with (output_dir / name).open("w", encoding="utf-8", newline="") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    report = dict(counts, tidy_rows=len(long), regional_totals_millions={key: str(value) for key, value in totals.items()})
    (output_dir / "quality_report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.input, args.output), indent=2))
