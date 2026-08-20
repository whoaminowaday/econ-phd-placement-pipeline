#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup

FIELDNAMES = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]

SCHOOL = "University of California Davis"


def clean(text):
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_year(phd_date: str) -> str:
    # Handles Jun-25, Dec-24, Jun 2019
    m = re.search(r"(\d{4})$", phd_date)
    if m:
        return m.group(1)

    m = re.search(r"(\d{2})$", phd_date)
    if m:
        return str(2000 + int(m.group(1)))

    return ""


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []

    # Find all rows in tables
    for row in soup.find_all("tr"):
        cells = row.find_all("td")

        # UC Davis rows typically have 5 columns:
        # Last | First | Date | Placement | Title
        if len(cells) < 4:
            continue

        last = clean(cells[0].get_text())
        first = clean(cells[1].get_text())
        phd_date = clean(cells[2].get_text())
        placement = clean(cells[3].get_text())
        title = ""

        if len(cells) >= 5:
            title = clean(cells[4].get_text())

        # Skip header rows
        if last.lower() == "last name":
            continue

        if not first or not last or not placement:
            continue

        year = extract_year(phd_date)

        records.append({
            "school": SCHOOL,
            "student_name": f"{first} {last}",
            "year_on_job_market": year,
            "first_job_institution": placement,
            "job_title": title,
            "fields_of_research_study": "",
        })

    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    html = Path(args.input).read_text(encoding="utf-8", errors="replace")
    rows = extract_records(html)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
