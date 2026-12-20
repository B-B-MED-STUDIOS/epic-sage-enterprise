.PHONY: all annex-a annex-b cli-spec clean

OUTPUT_DIR := output
DOCS_DIR   := docs
PANDOC     := pandoc
FLAGS      := --highlight-style=tango --toc --toc-depth=3 -V geometry:margin=1in

all: annex-a annex-b cli-spec
	@echo "✅ All documents generated in $(OUTPUT_DIR)/"

annex-a:
	@mkdir -p $(OUTPUT_DIR)
	$(PANDOC) $(DOCS_DIR)/annex-a-volume-1.md \
		-o $(OUTPUT_DIR)/Annex-A-Volume-1.docx \
		$(FLAGS) \
		--metadata title="ANNEX A — VOLUME ONE: System Blueprint & Architecture"
	@echo "✅ Annex A generated"

annex-b:
	@mkdir -p $(OUTPUT_DIR)
	$(PANDOC) $(DOCS_DIR)/annex-b-volume-2.md \
		-o $(OUTPUT_DIR)/Annex-B-Volume-2.docx \
		$(FLAGS) \
		--metadata title="ANNEX B — VOLUME TWO: Governance and Oversight Framework"
	@echo "✅ Annex B generated"

cli-spec:
	@mkdir -p $(OUTPUT_DIR)
	$(PANDOC) $(DOCS_DIR)/med-operator-cli-spec.md \
		-o $(OUTPUT_DIR)/MED-Operator-CLI-Sovereign-Spec.docx \
		$(FLAGS) \
		--metadata title="M.E.D Operator CLI — Sovereign Core Specification"
	@echo "✅ CLI Spec generated"

clean:
	rm -rf $(OUTPUT_DIR)
	@echo "🧹 Output directory cleaned"
