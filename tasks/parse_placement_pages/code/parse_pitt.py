#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

import pdfplumber

FIELDNAMES = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]

SCHOOL = "University of Pittsburgh"


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("–", "-").replace("—", "-").replace("‐", "-").replace("-", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_position(text):
    text = clean(text)
    if not text:
        return "", ""

    parts = [clean(x) for x in text.split(",") if clean(x)]
    if not parts:
        return "", ""

    if len(parts) == 1:
        return parts[0], ""

    title = parts[0]
    institution = ", ".join(parts[1:])
    return institution, title


def extract_records(pdf_path):
    records = []
    current_year = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if not table:
                    continue

                for row in table:
                    if not row:
                        continue

                    cells = [clean(c) for c in row]

                    # pad short rows
                    while len(cells) < 5:
                        cells.append("")

                    year_cell, name_cell, position_cell, _, _ = cells[:5]

                    # skip header
                    if year_cell == "Year" and name_cell == "Name":
                        continue

                    # skip blank separator rows
                    if not any(cells):
                        continue

                    if year_cell:
                        current_year = year_cell

                    if not current_year or not name_cell:
                        continue

                    institution, title = split_position(position_cell)

                    records.append(
                        {
                            "school": SCHOOL,
                            "student_name": name_cell,
                            "year_on_job_market": current_year,
                            "first_job_institution": institution,
                            "job_title": title,
                            "fields_of_research_study": "",
                        }
                    )

    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    rows = extract_records(args.input)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
