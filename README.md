# Economics PhD Placement Data Pipeline

This repository is a research-code sample demonstrating a reproducible workflow for collecting, parsing, standardizing, and validating Economics PhD placement data from heterogeneous public sources.

## What it demonstrates

- automated acquisition of public HTML and PDF sources
- school-specific parsers for heterogeneous page structures
- reproducible task dependencies with Make
- standardized output schemas
- validation checks for malformed rows, duplicate headers, and duplicate records
- separation of automatically reproducible sources from optional manual sources

## Pipeline

The workflow has two stages:

1. `tasks/download_placement_pages`  
   Downloads public placement pages and documents.

2. `tasks/parse_placement_pages`  
   Parses source-specific formats into standardized CSV files, combines them, and validates the final dataset.

The default sample uses only sources that can be acquired automatically. Sources requiring manual browser downloads are retained as optional examples and are excluded from the default build.

## Output schema

The combined dataset contains:

- `school`
- `student_name`
- `year_on_job_market`
- `first_job_institution`
- `job_title`
- `fields_of_research_study`

## Running the sample

Create a Python environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
