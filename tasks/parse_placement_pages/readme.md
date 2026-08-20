# Parse placement pages

This task converts heterogeneous Economics PhD placement pages into a common tabular dataset.

## Inputs

Source HTML/PDF files come from `download_placement_pages`. The validated default sample contains Penn State, Washington, named Indiana records, Texas A&M, Pittsburgh, Erasmus University Rotterdam, and Copenhagen Business School. Each current parser produces at least one person-level record; aggregation stops with an error if a supported source unexpectedly becomes empty.

## Outputs

Each school-specific parser produces a CSV with the common schema:

- `school`
- `student_name`
- `year_on_job_market`
- `first_job_institution`
- `job_title`
- `fields_of_research_study`

The final target combines the school-level files into:

`../output/placement_pages.csv`

`combine_csvs.py` reads each input with `csv.DictReader`, rejects empty school-level inputs, and writes a single header, avoiding repeated header rows during aggregation.

## Validation

`validate_output.py` checks the combined dataset for:

- the expected schema;
- blank school or student-name fields;
- repeated header rows;
- exact duplicate rows;
- an empty final dataset.

`make` produces `placement_pages.validated` only after these checks pass. UC Davis, NUS, and UCSB are excluded from this default validation path.

## Optional manual-source parsers

The UC Davis and NUS parser code and Makefile rules remain available as examples for manually acquired sources. After supplying the documented input files, build both optional school-level CSVs with:

```bash
make optional-manual-sources
```

This optional target does not add those CSVs to `placement_pages.csv`; changing the default sample requires an explicit edit to `PLACEMENT_CSVS`.

## Optional placement-only parsers

The UCSB page is downloaded automatically, but it reports placement institutions and titles by year without identifying individual students. The Indiana page mixes named recent records with older institution-only outcomes; the named records remain in the default `indiana.csv`, while the older outcomes are separated from the person-level aggregate.

Build the optional UCSB and Indiana placement-only CSVs with:

```bash
make optional-placement-only-sources
```

This target produces `ucsb.csv` and `indiana_placement_only.csv` without adding either file to the default person-level aggregate or validation path. The underlying parser rules remain explicit examples for sources that do not support person-level identification.

## Why school-specific parsers?

Placement pages differ substantially across institutions in layout, year labeling, title/institution ordering, multi-placement formatting, and file type. School-specific parsers make those assumptions explicit and auditable rather than hiding them in one opaque scraper.
