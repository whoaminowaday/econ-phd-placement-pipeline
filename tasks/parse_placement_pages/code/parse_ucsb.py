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

SCHOOL = "University of California, Santa Barbara"


def clean(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("\xa0", " ")
    text = text.replace("•", "")
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_year_header(line):
    line = clean(line)
    return bool(re.fullmatch(r"\d{4}\s*-\s*\d{4}", line))


def extract_year(line):
    line = clean(line)
    m = re.fullmatch(r"(\d{4})\s*-\s*(\d{4})", line)
    return m.group(2) if m else ""


def split_inst_title(line):
    line = clean(line)
    m = re.match(r"^(.*?)\s*-\s*(.+)$", line)
    if not m:
        return "", ""
    return clean(m.group(1)), clean(m.group(2))


def looks_like_new_entry(line):
    line = clean(line)
    if not line:
        return False
    if is_year_header(line):
        return False
    if line in {"Placement Outcomes", "Job Market Candidates"}:
        return False
    if line.startswith("-"):
        return False
    return True


def extract_records(html):
    soup = BeautifulSoup(html, "html.parser")
    lines = [clean(x) for x in soup.get_text("\n").splitlines()]
    lines = [x for x in lines if x]

    records = []
    current_year = ""
    in_section = False

    pending_inst = ""
    pending_title = ""

    def flush_pending():
        nonlocal pending_inst, pending_title
        if pending_inst and current_year:
            records.append(
                {
                    "school": SCHOOL,
                    "student_name": "",
                    "year_on_job_market": current_year,
                    "first_job_institution": clean(pending_inst),
                    "job_title": clean(pending_title),
                    "fields_of_research_study": "",
                }
            )
        pending_inst = ""
        pending_title = ""

    i = 0
    while i < len(lines):
        line = lines[i]

        if not in_section:
            if line == "Placement Outcomes":
                in_section = True
            i += 1
            continue

        if line == "Job Market Candidates":
            flush_pending()
            break

        if is_year_header(line):
            flush_pending()
            current_year = extract_year(line)
            i += 1
            continue

        if not current_year:
            i += 1
            continue

        # Case 1: all on one line: Institution - Title
        inst, title = split_inst_title(line)
        if inst and title:
            flush_pending()
            pending_inst = inst
            pending_title = title
            i += 1

            # absorb wrapped title lines until next entry/year
            while i < len(lines):
                nxt = lines[i]
                if nxt == "Job Market Candidates" or is_year_header(nxt):
                    break
                nxt_inst, nxt_title = split_inst_title(nxt)
                if looks_like_new_entry(nxt) and (nxt_inst or nxt_title or not nxt.startswith("-")):
                    break
                if nxt.startswith("-"):
                    nxt = clean(re.sub(r"^\-\s*", "", nxt))
                pending_title = clean((pending_title + " " + nxt).strip())
                i += 1

            flush_pending()
            continue

        # Case 2: Institution on one line, title starts next line with dash
        if looks_like_new_entry(line):
            flush_pending()
            pending_inst = line
            pending_title = ""
            i += 1

            while i < len(lines):
                nxt = lines[i]

                if nxt == "Job Market Candidates" or is_year_header(nxt):
                    break

                # next entry begins
                nxt_inst, nxt_title = split_inst_title(nxt)
                if pending_title and looks_like_new_entry(nxt) and (nxt_inst or nxt_title or not nxt.startswith("-")):
                    break

                if nxt.startswith("-"):
                    nxt = clean(re.sub(r"^\-\s*", "", nxt))

                if pending_title:
                    pending_title = clean(pending_title + " " + nxt)
                else:
                    pending_title = nxt

                i += 1

                # stop once next line clearly looks like a new entry
                if i < len(lines):
                    peek = lines[i]
                    peek_inst, peek_title = split_inst_title(peek)
                    if peek == "Job Market Candidates" or is_year_header(peek):
                        break
                    if pending_title and looks_like_new_entry(peek) and (peek_inst or peek_title or not peek.startswith("-")):
                        break

            flush_pending()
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
