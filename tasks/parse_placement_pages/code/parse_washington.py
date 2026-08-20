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

SCHOOL = "University of Washington"


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_year_header(line):
    line = clean(line)
    return bool(re.fullmatch(r"(AY\s+)?\d{4}\s*-\s*(\d{4}|\d{2})", line, flags=re.I))


def extract_year(line):
    line = clean(line)

    m = re.fullmatch(r"(?:AY\s+)?(\d{4})\s*-\s*(\d{4})", line, flags=re.I)
    if m:
        return m.group(2)

    m = re.fullmatch(r"(?:AY\s+)?(\d{4})\s*-\s*(\d{2})", line, flags=re.I)
    if m:
        return m.group(1)[:2] + m.group(2)

    return ""


def tokenize_name(text):
    text = clean(text)
    text = text.replace(",", " ")
    parts = [p.strip(".,;:()[]{}\"'") for p in text.split()]
    return [p for p in parts if p]


def looks_like_person_name(text):
    text = clean(text)
    if not text:
        return False
    if text.startswith("-"):
        return False
    if "[" in text or "]" in text:
        return False

    parts = tokenize_name(text)
    if len(parts) < 2 or len(parts) > 6:
        return False

    bad_words = {
        "University", "College", "Bank", "Institute", "Department", "Ministry",
        "School", "Commission", "Authority", "Center", "Centre", "Economics",
        "Economist", "Professor", "Assistant", "Associate", "Lecturer",
        "Postdoc", "Post-doc", "Amazon", "Meta", "Google", "Microsoft",
        "Freddie", "Fannie", "World", "Analysis", "Group", "PwC", "EY",
        "JP", "Morgan", "Keystone", "CyberAgent", "Coco", "Robotics",
        "Case", "Western", "Reserve", "Certilytics", "Pinterest", "Texas",
        "Tech", "Stanford", "Policy", "Research", "Korea", "Finance",
        "Postal", "Regulatory", "Treasury", "Mathematica", "Forecast",
        "Urban", "Brookings", "OSC", "Vocational", "Systems", "Bear",
        "Stearns", "Goldman", "Sachs", "William", "Mary", "Hong",
        "Kong", "Institute", "Monetary", "Economics", "Studies",
    }

    uppercase_like = 0
    for token in parts:
        if any(ch.isdigit() for ch in token):
            return False
        if token in bad_words:
            return False
        if not token[0].isalpha():
            return False
        if token[0].isupper():
            uppercase_like += 1

    return uppercase_like >= 2


def looks_like_name_fragment(text):
    text = clean(text)
    if not text:
        return False
    if " " in text:
        return False
    if text.startswith("-"):
        return False
    if "[" in text or "]" in text:
        return False
    if any(ch.isdigit() for ch in text):
        return False

    token = text.strip(".,;:()[]{}\"'")
    if not token:
        return False
    if not token[0].isalpha():
        return False
    if not token[0].isupper():
        return False

    bad_tokens = {
        "University", "College", "Bank", "Institute", "Department", "Ministry",
        "School", "Commission", "Authority", "Center", "Centre", "Economics",
        "Economist", "Professor", "Assistant", "Associate", "Lecturer",
        "Amazon", "Meta", "Google", "Microsoft", "World", "Analysis",
        "Group", "PwC", "EY", "JP", "Morgan", "Keystone", "CyberAgent",
        "Coco", "Robotics", "Case", "Western", "Reserve", "Certilytics",
        "Pinterest", "Texas", "Tech", "Stanford", "Policy", "Research",
        "Korea", "Finance", "Postal", "Regulatory", "Treasury",
        "Mathematica", "Forecast", "Urban", "Brookings", "OSC",
        "Bear", "Stearns", "Goldman", "Sachs",
    }
    return token not in bad_tokens


def split_full_record(line):
    line = clean(line)
    m = re.match(r"^(.*?)\s*-\s*(.+)$", line)
    if not m:
        return "", ""

    left = clean(m.group(1))
    right = clean(m.group(2))

    if not left or not right:
        return "", ""

    if not looks_like_person_name(left):
        return "", ""

    return left, right


def split_name_dash_only(line):
    line = clean(line)
    m = re.match(r"^(.*?)\s*-\s*$", line)
    if not m:
        return ""

    left = clean(m.group(1))
    if not looks_like_person_name(left):
        return ""

    return left


def add_record(records, seen, year, name, employer):
    name = clean(name)
    employer = clean(employer)

    if not year or not name or not employer:
        return

    key = (SCHOOL, name, year, employer)
    if key in seen:
        return

    seen.add(key)
    records.append(
        {
            "school": SCHOOL,
            "student_name": name,
            "year_on_job_market": year,
            "first_job_institution": employer,
            "job_title": "",
            "fields_of_research_study": "",
        }
    )


def line_starts_new_record(lines, idx):
    if idx >= len(lines):
        return False

    line = clean(lines[idx])
    if not line:
        return False

    if is_year_header(line):
        return True

    if line.startswith("________________________________________________"):
        return True

    # Pattern: Name / - / Employer
    if idx + 1 < len(lines) and clean(lines[idx + 1]) == "-" and looks_like_person_name(line):
        return True

    # Pattern: Name - / Employer
    if re.fullmatch(r".*-\s*$", line) and line != "-":
        name = clean(re.sub(r"\s*-\s*$", "", line))
        if looks_like_person_name(name):
            return True

    # Pattern: Name - Employer
    left, right = split_full_record(line)
    if left and right:
        return True

    return False


def collect_employer(lines, start_idx):
    parts = []
    i = start_idx

    while i < len(lines):
        line = clean(lines[i])

        if not line:
            i += 1
            continue

        if is_year_header(line) or line.startswith("________________________________________________"):
            break

        if line_starts_new_record(lines, i):
            break

        if line == "-":
            i += 1
            continue

        if line.startswith("-"):
            line = clean(re.sub(r"^\-\s*", "", line))

        parts.append(line)
        i += 1

    return clean(" ".join(parts)), i


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    lines = [clean(x) for x in soup.get_text("\n").splitlines()]
    lines = [x for x in lines if x]

    records = []
    seen = set()

    started = False
    current_year = ""
    i = 0

    while i < len(lines):
        line = lines[i]

        if not started:
            if "Our 2006 - 2025 PhD graduates are listed by academic year" in line:
                started = True
            i += 1
            continue

        if line.startswith("________________________________________________"):
            break

        if is_year_header(line):
            current_year = extract_year(line)
            i += 1
            continue

        if not current_year:
            i += 1
            continue

        # Case 1: split two-line broken surname fragment
        # Felipe Carneiro De Figuered
        # o - Ambev Tech, Brazil
        if looks_like_name_fragment(line) and i + 1 < len(lines):
            nxt = clean(lines[i + 1])
            m = re.match(r"^([a-z]+)\s*-\s*(.+)$", nxt)
            if m:
                full_name = clean(line + m.group(1))
                employer = clean(m.group(2))
                if looks_like_person_name(full_name):
                    add_record(records, seen, current_year, full_name, employer)
                    i += 2
                    continue

        # Case 2: Name / - / Employer...
        if i + 1 < len(lines) and clean(lines[i + 1]) == "-" and looks_like_person_name(line):
            employer, j = collect_employer(lines, i + 2)
            add_record(records, seen, current_year, line, employer)
            i = j
            continue

        # Case 3: Name - / Employer...
        if re.fullmatch(r".*-\s*$", line) and line != "-":
            name = clean(re.sub(r"\s*-\s*$", "", line))
            if looks_like_person_name(name):
                employer, j = collect_employer(lines, i + 1)
                add_record(records, seen, current_year, name, employer)
                i = j
                continue

        # Case 4: Name - Employer
        left, right = split_full_record(line)
        if left and right:
            add_record(records, seen, current_year, left, right)
            i += 1
            continue

        i += 1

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
