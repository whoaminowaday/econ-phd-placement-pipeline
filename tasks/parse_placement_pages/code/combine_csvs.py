#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

FIELDNAMES = [
    "school",
    "student_name",
    "year_on_job_market",
    "first_job_institution",
    "job_title",
    "fields_of_research_study",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = []
    for input_file in args.inputs:
        path = Path(input_file)
        source_count = 0
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            missing = [field for field in FIELDNAMES if field not in (reader.fieldnames or [])]
            if missing:
                raise SystemExit(f"{path} is missing required columns: {missing}")
            for row in reader:
                source_count += 1
                rows.append({field: row.get(field, "") for field in FIELDNAMES})
        if source_count == 0:
            raise SystemExit(f"{path} contains no placement records")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
