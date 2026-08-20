# Download placement pages

This task acquires source placement pages used by the downstream `parse_placement_pages` task.

The default `all` target downloads the seven sources in the validated person-level sample—Penn State, Washington, Indiana, Texas A&M, Pittsburgh, Erasmus University Rotterdam, and Copenhagen Business School—plus the optional placement-only UCSB page. University websites that block or otherwise do not reliably permit automated requests are kept outside the default runnable sample rather than requiring manual intervention or attempting to bypass access controls.

## Optional manual-source examples

The Makefile retains optional targets for two manually supplied source files:

- **UC Davis**: save the source page as `../output/ucdavis_placement_page.html`
- **NUS**: save the source page as `../output/nus_placement_page.html`

These files are not prerequisites of `all`. To check for both optional files after saving them, run:

```bash
make optional-manual-sources
```

The optional target stops with an error if either file is missing. Once a source file is present, its school-specific downstream parser remains available, but its output is not included in the default aggregate or validation path.

When manually retrieving a source, use the public page listed in the Makefile, preserve the page contents without editing them, and record the retrieval date in project notes or the research logbook. If a site later permits reliable automated access, the manual rule can be replaced with an automated downloader.

This design is intentional: the default sample remains fully runnable while the repository preserves examples of how manual-only sources can be handled without brittle or evasive workarounds.
