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

SCHOOL = "Texas A&M University"


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_class_header(text):
    text = clean(text)
    return bool(re.fullmatch(r"Class of \d{4}\s*-\s*\d{4}", text))


def extract_year(text):
    text = clean(text)
    m = re.fullmatch(r"Class of (\d{4})\s*-\s*(\d{4})", text)
    return m.group(2) if m else ""


def first_part_looks_like_title(part):
    part = clean(part).lower()
    if not part:
        return False

    title_keywords = [
        "assistant professor",
        "associate professor",
        "professor",
        "instructional assistant professor",
        "lecturer",
        "economist",
        "senior economist",
        "research economist",
        "postdoc",
        "post-doc",
        "postdoctoral",
        "fellow",
        "research fellow",
        "scientist",
        "research scientist",
        "instructor",
        "analyst",
        "sr analyst",
        "senior analyst",
        "vp",
        "vice president",
        "assistant vp",
    ]

    return any(k in part for k in title_keywords)


def first_part_looks_like_institution(part):
    part = clean(part)
    if not part:
        return False

    institution_keywords = [
        "university",
        "college",
        "bank",
        "citibank",
        "federal reserve",
        "world bank",
        "department",
        "institute",
        "school",
        "bureau",
        "ministry",
        "office",
        "commission",
        "economics",
        "hospital",
        "health",
        "capital",
        "partners",
        "group",
        "inc",
        "llc",
        "ltd",
        "corp",
        "corporation",
    ]

    lower = part.lower()
    return any(k in lower for k in institution_keywords)


def split_placement(text):
    text = clean(text)
    if not text:
        return "", ""

    parts = [clean(x) for x in text.split(",") if clean(x)]
    if not parts:
        return "", ""

    if len(parts) == 1:
        return parts[0], ""

    first = parts[0]

    # Normal case: Title, Institution
    if first_part_looks_like_title(first):
        title = first
        institution = ", ".join(parts[1:])
        return clean(institution), clean(title)

    # Exception case: Institution, Title...
    if first_part_looks_like_institution(first):
        institution = first
        title = ", ".join(parts[1:])
        return clean(institution), clean(title)

    # Fallback: if first token is short and role-like, treat as title-first
    if len(first.split()) <= 4:
        title = first
        institution = ", ".join(parts[1:])
        return clean(institution), clean(title)

    # Otherwise treat as institution-first
    institution = first
    title = ", ".join(parts[1:])
    return clean(institution), clean(title)


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []

    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        header_index = None
        year = ""

        for index, row in enumerate(rows):
            row_text = clean(row.get_text(" ", strip=True))
            if is_class_header(row_text):
                header_index = index
                year = extract_year(row_text)
                break

        if header_index is None or not year:
            continue

        for row in rows[header_index + 1 :]:
            cells = row.find_all(["td", "th"])
            vals = [clean(c.get_text(" ", strip=True)) for c in cells]

            if len(vals) < 2:
                continue

            if vals[0] == "Name" and vals[1] == "Placement":
                continue

            student_name = vals[0]
            placement = vals[1]

            if not student_name or not placement:
                continue

            institution, title = split_placement(placement)

            records.append(
                {
                    "school": SCHOOL,
                    "student_name": student_name,
                    "year_on_job_market": year,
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

    html = Path(args.input).read_text(encoding="utf-8", errors="replace")
    rows = extract_records(html)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
