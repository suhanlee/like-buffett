PACKAGE_NAME ?= like-buffett-skill
DIST_DIR ?= dist

.PHONY: validate test sample-report sample-score sample-valuation package

validate:
	python scripts/validate_project.py .

test:
	python tests/test_score_companies.py
	python tests/test_calculate_intrinsic_value.py
	python tests/test_validate_sources.py

sample-score:
	python scripts/score_companies.py examples/sample_companies.csv --output /tmp/screening_scores.csv

sample-report:
	python scripts/build_report_from_cards.py examples/sample_company_cards.json --output /tmp/sample_compounder_report.md
	python scripts/validate_sources.py /tmp/sample_compounder_report.md

sample-valuation:
	python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --output /tmp/sample_intrinsic_value.json
	python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --format markdown --output /tmp/sample_intrinsic_value.md

package:
	rm -rf "$(DIST_DIR)/$(PACKAGE_NAME)" "$(DIST_DIR)/$(PACKAGE_NAME).zip"
	mkdir -p "$(DIST_DIR)"
	rsync -a \
		--exclude ".git/" \
		--exclude ".gstack/" \
		--exclude "dist/" \
		--exclude "__pycache__/" \
		--exclude "*.pyc" \
		--exclude ".DS_Store" \
		./ "$(DIST_DIR)/$(PACKAGE_NAME)/"
	cd "$(DIST_DIR)" && COPYFILE_DISABLE=1 zip -X -r "$(PACKAGE_NAME).zip" "$(PACKAGE_NAME)" >/dev/null
	@echo "Wrote $(DIST_DIR)/$(PACKAGE_NAME).zip"
