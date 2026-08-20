#!/usr/bin/env python3
import argparse
import csv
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

SCHOOL = "Copenhagen Business School"


def clean(x):
    if not x:
        return ""
    return " ".join(str(x).split())


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []

    for tr in soup.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 4:
            continue

        name = clean(tds[0].get_text())
        year = clean(tds[1].get_text())
        institution = clean(tds[2].get_text())
        position = clean(tds[3].get_text())

        if name.lower() == "name":
            continue

        if not name or not year:
            continue

        records.append(
            {
                "school": SCHOOL,
                "student_name": name,
                "year_on_job_market": year,
                "first_job_institution": institution,
                "job_title": position,
                "fields_of_research_study": "",
            }
        )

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
