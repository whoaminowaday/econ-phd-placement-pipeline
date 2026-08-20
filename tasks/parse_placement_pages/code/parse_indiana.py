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

SCHOOL = "Indiana University Bloomington"
SUBSETS = ("person", "placement-only", "all")


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("’", "'")
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_year_header(line):
    line = clean(line)
    return bool(re.fullmatch(r"\d{4}", line))


def parse_recent_line(line):
    """
    Recent years look like:
    Name, Institution, "Thesis...", Chair: ...
    We only keep name and institution.
    """
    line = clean(line)
    parts = [clean(x) for x in line.split(",")]

    if len(parts) < 2:
        return "", ""

    name = parts[0]
    institution = parts[1]

    return name, institution


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    lines = [clean(x) for x in soup.get_text("\n").splitlines()]
    lines = [x for x in lines if x]

    records = []
    current_year = ""
    in_section = False

    for line in lines:
        if not in_section:
            if line == "Job placement by year":
                in_section = True
            continue

        if is_year_header(line):
            current_year = line
            continue

        if not current_year:
            continue

        # Skip main page labels if repeated in flattened text
        if line in {"Job Placement", "Job placement by year"}:
            continue

        # Newer years: has commas and starts with name
        if "," in line and int(current_year) >= 2021:
            name, institution = parse_recent_line(line)
            if name and institution:
                records.append(
                    {
                        "school": SCHOOL,
                        "student_name": name,
                        "year_on_job_market": current_year,
                        "first_job_institution": institution,
                        "job_title": "",
                        "fields_of_research_study": "",
                    }
                )
            continue

        # Older years: institution only
        records.append(
            {
                "school": SCHOOL,
                "student_name": "",
                "year_on_job_market": current_year,
                "first_job_institution": line,
                "job_title": "",
                "fields_of_research_study": "",
            }
        )

    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument(
        "--subset",
        choices=SUBSETS,
        default="person",
        help="Write named person records, institution-only outcomes, or all parsed rows.",
    )
    args = ap.parse_args()

    html = Path(args.input).read_text(encoding="utf-8", errors="replace")
    rows = extract_records(html)
    if args.subset == "person":
        rows = [row for row in rows if row["student_name"].strip()]
    elif args.subset == "placement-only":
        rows = [row for row in rows if not row["student_name"].strip()]

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
