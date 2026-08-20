.PHONY: all optional-manual-sources optional-placement-only-sources

all: ../output/placement_pages.csv ../output/placement_pages.validated

include ../../generic.make

PYTHON := python3
PLACEMENT_CSVS := ../output/psu.csv ../output/washington.csv ../output/indiana.csv ../output/tamu.csv ../output/pitt.csv ../output/eur.csv ../output/cbs.csv
OPTIONAL_MANUAL_CSVS := ../output/ucdavis.csv ../output/nus.csv
OPTIONAL_PLACEMENT_ONLY_CSVS := ../output/ucsb.csv ../output/indiana_placement_only.csv

optional-manual-sources: $(OPTIONAL_MANUAL_CSVS)
optional-placement-only-sources: $(OPTIONAL_PLACEMENT_ONLY_CSVS)

../output/placement_pages.csv: $(PLACEMENT_CSVS) combine_csvs.py Makefile | ../output
	$(PYTHON) combine_csvs.py --inputs $(PLACEMENT_CSVS) --output $@

../output/placement_pages.validated: ../output/placement_pages.csv validate_output.py | ../output
	$(PYTHON) validate_output.py --input $< --stamp $@

../output/psu.csv: ../input/psu_placement_page.html parse_psu.py | ../output
	$(PYTHON) parse_psu.py --input $< --output $@

../output/ucdavis.csv: ../input/ucdavis_placement_page.html parse_ucdavis.py | ../output
	$(PYTHON) parse_ucdavis.py --input $< --output $@

../output/washington.csv: ../input/washington_placement_page.html parse_washington.py | ../output
	$(PYTHON) parse_washington.py --input $< --output $@

../output/ucsb.csv: ../input/ucsb_placement_page.html parse_ucsb.py | ../output
	$(PYTHON) parse_ucsb.py --input $< --output $@

../output/indiana.csv: ../input/indiana_placement_page.html parse_indiana.py | ../output
	$(PYTHON) parse_indiana.py --input $< --output $@ --subset person

../output/indiana_placement_only.csv: ../input/indiana_placement_page.html parse_indiana.py | ../output
	$(PYTHON) parse_indiana.py --input $< --output $@ --subset placement-only

../output/tamu.csv: ../input/tamu_placement_page.html parse_tamu.py | ../output
	$(PYTHON) parse_tamu.py --input $< --output $@

../output/pitt.csv: ../input/pitt_placement_page.pdf parse_pitt.py | ../output
	$(PYTHON) parse_pitt.py --input $< --output $@

../output/nus.csv: ../input/nus_placement_page.html parse_nus.py | ../output
	$(PYTHON) parse_nus.py --input $< --output $@

../output/eur.csv: ../input/eur_placement_page.html parse_eur.py | ../output
	$(PYTHON) parse_eur.py --input $< --output $@

../output/cbs.csv: ../input/cbs_placement_page.html parse_cbs.py | ../output
	$(PYTHON) parse_cbs.py --input $< --output $@

../input/psu_placement_page.html: ../../download_placement_pages/output/psu_placement_page.html | ../input
	ln -s $< $@
../input/ucdavis_placement_page.html: ../../download_placement_pages/output/ucdavis_placement_page.html | ../input
	ln -s $< $@
../input/washington_placement_page.html: ../../download_placement_pages/output/washington_placement_page.html | ../input
	ln -s $< $@
../input/ucsb_placement_page.html: ../../download_placement_pages/output/ucsb_placement_page.html | ../input
	ln -s $< $@
../input/indiana_placement_page.html: ../../download_placement_pages/output/indiana_placement_page.html | ../input
	ln -s $< $@
../input/tamu_placement_page.html: ../../download_placement_pages/output/tamu_placement_page.html | ../input
	ln -s $< $@
../input/pitt_placement_page.pdf: ../../download_placement_pages/output/pitt_placement_page.pdf | ../input
	ln -s $< $@
../input/nus_placement_page.html: ../../download_placement_pages/output/nus_placement_page.html | ../input
	ln -s $< $@
../input/eur_placement_page.html: ../../download_placement_pages/output/eur_placement_page.html | ../input
	ln -s $< $@
../input/cbs_placement_page.html: ../../download_placement_pages/output/cbs_placement_page.html | ../input
	ln -s $< $@
