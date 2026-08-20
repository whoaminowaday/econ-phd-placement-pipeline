.PHONY: all optional-manual-sources

all: | ../output
all: \
  ../output/psu_placement_page.html \
  ../output/washington_placement_page.html \
  ../output/ucsb_placement_page.html \
  ../output/indiana_placement_page.html \
  ../output/tamu_placement_page.html \
  ../output/pitt_placement_page.pdf \
  ../output/eur_placement_page.html \
  ../output/cbs_placement_page.html

optional-manual-sources: \
  ../output/ucdavis_placement_page.html \
  ../output/nus_placement_page.html

include ../../generic.make

UA = "Mozilla/5.0"

../output/psu_placement_page.html: | ../output
	curl -L -A $(UA) "https://econ.la.psu.edu/ph-d-program/initial-placements-of-ph-d-graduates/" -o $@

../output/ucdavis_placement_page.html: | ../output
	@test -f $@ || { echo "UC Davis blocks or does not reliably permit automated retrieval. Save the public placement page manually as $@ and rerun make."; exit 1; }

../output/washington_placement_page.html: | ../output
	curl -L -A $(UA) "https://econ.washington.edu/job-placement" -o $@

../output/ucsb_placement_page.html: | ../output
	curl -L -A $(UA) "https://econ.ucsb.edu/programs/graduate/placement" -o $@

../output/indiana_placement_page.html: | ../output
	curl -L -A $(UA) "https://economics.indiana.edu/graduate/job-placement-by-year.html" -o $@

../output/tamu_placement_page.html: | ../output
	curl -L -A $(UA) "https://artsci.tamu.edu/economics/academics/graduate/phd-program/job-market-candidate-placement.html" -o $@

../output/pitt_placement_page.pdf: | ../output
	curl -L -A $(UA) "https://www.econ.pitt.edu/sites/default/files/assets/PhD%20Resources%20%28Forms%29/Econ%20Job%20Placement%20Outcomes%202001-present.pdf" -o $@

../output/nus_placement_page.html: | ../output
	@test -f $@ || { echo "NUS blocks or does not reliably permit automated retrieval. Save the public placement page manually as $@ and rerun make."; exit 1; }

../output/eur_placement_page.html: | ../output
	curl -L -A $(UA) "https://www.eur.nl/en/ese/research/phd/phd-placements" -o $@

../output/cbs_placement_page.html: | ../output
	curl -L -A $(UA) "https://www.cbs.dk/en/research/departments/department-economics#4311-placements-of-our-recent-phd-candidates" -o $@
