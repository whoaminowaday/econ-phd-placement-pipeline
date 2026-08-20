#!/usr/bin/env python3
import argparse
import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString

FIELDNAMES = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]

SCHOOL = "Pennsylvania State University"

TITLE_PREFIX_RE = re.compile(
    r"^(Visiting Assistant Professor(?: \(Teaching\))?|"
    r"Principal Quantitative Modeler|"
    r"Post Doctorate Fellow|"
    r"Assistant Professor|"
    r"Data Scientist)(?=\s|$)(.*)$",
    re.IGNORECASE,
)


def clean_text(text: str) -> str:
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def looks_like_year(text: str) -> bool:
    return bool(re.fullmatch(r"\d{4}", text))


def parse_placement_text(text: str) -> tuple[str, str]:
    text = clean_text(text)

    if "|" in text:
        left, right = text.split("|", 1)
        title = clean_text(left)
        institution = clean_text(right)
        return institution, title

    # The 2026 section uses a slash instead of a pipe and sometimes places a
    # department between the title and institution. Keep that department with
    # the institution while separating the leading job title.
    if "/" in text:
        left, right = text.split("/", 1)
        match = TITLE_PREFIX_RE.match(clean_text(left))
        if match:
            title = clean_text(match.group(1))
            institution_parts = [clean_text(match.group(2)), clean_text(right)]
            institution = " / ".join(part for part in institution_parts if part)
            return institution, title

    return text, ""


def text_until_next_name(name_tag, next_name_tag, content) -> str:
    pieces = []

    for element in name_tag.next_elements:
        if element is next_name_tag:
            break
        if content not in element.parents:
            break
        if not isinstance(element, NavigableString):
            continue
        if name_tag in element.parents:
            continue

        text = clean_text(str(element))
        if text:
            pieces.append(text)

    return clean_text(" ".join(pieces))


def extract_records(html: str):
    soup = BeautifulSoup(html, "html.parser")
    records = []

    # Names are bold within each year accordion, and the following markup holds
    # that person's placement. Using those record-level markers avoids both
    # footer text and false negatives for institution-only placements.
    for item in soup.select(".jet-accordion__item"):
        label = item.select_one(".jet-toggle__label-text")
        content = item.select_one(".jet-toggle__content-inner")
        if label is None or content is None:
            continue

        year = clean_text(label.get_text(" ", strip=True))
        if not looks_like_year(year):
            continue

        name_tags = content.find_all(["strong", "b"])
        for index, name_tag in enumerate(name_tags):
            student_name = clean_text(name_tag.get_text(" ", strip=True))
            next_name_tag = name_tags[index + 1] if index + 1 < len(name_tags) else None
            placement_text = text_until_next_name(name_tag, next_name_tag, content)
            if not student_name or not placement_text:
                continue

            institution, title = parse_placement_text(placement_text)
            if not institution:
                continue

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
