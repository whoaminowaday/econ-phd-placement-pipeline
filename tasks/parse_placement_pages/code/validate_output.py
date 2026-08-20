#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

REQUIRED = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--stamp", required=True)
    args = parser.parse_args()

    path = Path(args.input)
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != REQUIRED:
            raise SystemExit(f"Unexpected columns in {path}: {reader.fieldnames}; expected {REQUIRED}")

        seen = set()
        count = 0
        for line_no, row in enumerate(reader, start=2):
            count += 1
            if not row["school"].strip():
                raise SystemExit(f"Blank school at {path}:{line_no}")
            if not row["student_name"].strip():
                raise SystemExit(f"Blank student_name at {path}:{line_no}")
            if row["school"].strip().lower() == "school" or row["student_name"].strip().lower() == "student_name":
                raise SystemExit(f"Repeated header detected at {path}:{line_no}")

            key = tuple(row[field].strip() for field in REQUIRED)
            if key in seen:
                raise SystemExit(f"Exact duplicate row detected at {path}:{line_no}: {key}")
            seen.add(key)

        if count == 0:
            raise SystemExit(f"No placement records found in {path}")

    stamp = Path(args.stamp)
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(f"validated {count} rows\n", encoding="utf-8")


if __name__ == "__main__":
    main()
