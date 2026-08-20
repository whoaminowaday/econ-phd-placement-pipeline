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

SCHOOL = "National University of Singapore"

TITLE_PATTERNS = [
    "Visiting Postdoctoral Research Fellow",
    "Postdoctoral Research Fellow",
    "Postdoctoral Associate",
    "Postdoctoral Fellow",
    "Post-Doctoral Fellow",
    "Teaching Assistant",
    "Research Assistant",
    "Research Fellow",
    "Lead Economist",
    "Data Scientist",
    "Senior Analyst",
    "Assistant Professor",
    "Associate Professor",
    "Visiting Fellow",
    "Lecturer",
    "Economist",
    "Manager",
    "Instructor",
    "Customer Insights & Business Analyst",
]

TITLE_PATTERNS = sorted(TITLE_PATTERNS, key=len, reverse=True)


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def cleaned_strings(tag):
    return [clean(x) for x in tag.stripped_strings if clean(x)]


def looks_like_year(text):
    return bool(re.fullmatch(r"20\d{2}", clean(text)))


def remove_from_markers(parts):
    out = []
    for p in parts:
        if re.fullmatch(r"From\s+20\d{2}", p):
            continue
        out.append(p)
    return out


def choose_placement_parts(parts):
    parts = [clean(x) for x in parts if clean(x)]
    if not parts:
        return []

    # Prefer 1st Appointment block if present
    for i, p in enumerate(parts):
        if p == "1st Appointment":
            return remove_from_markers(parts[i + 1:])

        if p.startswith("1st Appointment"):
            rest = clean(p[len("1st Appointment"):])
            chosen = []
            if rest:
                chosen.append(rest)
            chosen.extend(parts[i + 1:])
            return remove_from_markers(chosen)

    return remove_from_markers(parts)


def split_title_institution(parts):
    parts = [clean(x) for x in parts if clean(x)]
    if not parts:
        return "", ""

    first = parts[0]

    for title in TITLE_PATTERNS:
        if first == title:
            institution = clean(" ".join(parts[1:]))
            return institution, title

        if first.startswith(title + " "):
            institution = clean(first[len(title):].strip() + " " + " ".join(parts[1:]))
            return clean(institution), title

    return clean(" ".join(parts)), ""


def valid_name(name):
    name = clean(name)
    if not name:
        return False
    if name in {"Name", "Placement", "Year of Graduation"}:
        return False
    if "PhD Placements" in name:
        return False
    return True


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []
    seen = set()

    # Parse as table rows
    for tr in soup.find_all("tr"):
        cells = tr.find_all(["td", "th"])
        if len(cells) < 3:
            continue

        name = clean(cells[0].get_text(" ", strip=True))
        year = clean(cells[1].get_text(" ", strip=True))

        if not valid_name(name):
            continue
        if not looks_like_year(year):
            continue

        placement_parts = cleaned_strings(cells[2])
        placement_parts = choose_placement_parts(placement_parts)
        institution, title = split_title_institution(placement_parts)

        key = (name, year, institution, title)
        if key in seen:
            continue
        seen.add(key)

        records.append(
            {
                "school": SCHOOL,
                "student_name": name,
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
