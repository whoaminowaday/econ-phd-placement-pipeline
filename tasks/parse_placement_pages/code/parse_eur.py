#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag

FIELDNAMES = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]

SCHOOL = "Erasmus University Rotterdam"


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_year_header(text):
    text = clean(text)
    return bool(re.fullmatch(r"20\d{2}", text))


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []
    seen = set()
    current_year = ""

    # Walk the DOM in order so each table is tied to the nearest preceding year header
    for tag in soup.find_all(True):
        if not isinstance(tag, Tag):
            continue

        tag_text = clean(tag.get_text(" ", strip=True))

        if is_year_header(tag_text):
            current_year = tag_text
            continue

        if tag.name != "table":
            continue

        if not current_year:
            continue

        for row in tag.find_all("tr"):
            cells = row.find_all(["td", "th"])
            vals = [clean(c.get_text(" ", strip=True)) for c in cells]

            if len(vals) < 2:
                continue

            # skip header rows
            if vals[0] in {"Name", "NAME"}:
                continue
            if vals[0] in {"Academic placements", "Other placements"}:
                continue

            name = vals[0]
            institution = vals[1]

            # country is optional / sometimes present as 3rd col
            country = vals[2] if len(vals) >= 3 else ""

            if not name or not institution:
                continue

            full_institution = institution
            if country:
                full_institution = clean(f"{institution}, {country}")

            key = (current_year, name, full_institution)
            if key in seen:
                continue
            seen.add(key)

            records.append(
                {
                    "school": SCHOOL,
                    "student_name": name,
                    "year_on_job_market": current_year,
                    "first_job_institution": full_institution,
                    "job_title": "",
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
