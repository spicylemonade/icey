# Makefile for Ice Slipperiness Research Paper

.PHONY: all data figures paper clean

# Main targets
all: data figures paper

# Generate computational data
data:
	@echo "Generating thermodynamic data..."
	python3 scripts/surface_free_energy.py

# Generate all figures
figures: data
	@echo "Generating figures..."
	python3 scripts/generate_figures.py

# Compile LaTeX paper
paper: figures
	@echo "Compiling LaTeX paper..."
	pdflatex -interaction=nonstopmode ice_slipperiness_paper.tex
	@echo "Second pass for references..."
	pdflatex -interaction=nonstopmode ice_slipperiness_paper.tex
	@echo "Paper compiled: ice_slipperiness_paper.pdf"

# View the paper (Linux)
view: paper
	xdg-open ice_slipperiness_paper.pdf 2>/dev/null || evince ice_slipperiness_paper.pdf 2>/dev/null || echo "Please open ice_slipperiness_paper.pdf manually"

# Clean auxiliary files
clean:
	rm -f *.aux *.log *.out *.toc *.bbl *.blg

# Clean everything including PDF
distclean: clean
	rm -f ice_slipperiness_paper.pdf
	rm -f data/*.dat
	rm -f figures/*.pdf figures/*.png

# Help
help:
	@echo "Ice Slipperiness Paper Makefile"
	@echo "==============================="
	@echo ""
	@echo "Targets:"
	@echo "  all       - Generate data, figures, and compile paper (default)"
	@echo "  data      - Generate thermodynamic data"
	@echo "  figures   - Generate all figures"
	@echo "  paper     - Compile LaTeX paper to PDF"
	@echo "  view      - Open compiled PDF"
	@echo "  clean     - Remove auxiliary LaTeX files"
	@echo "  distclean - Remove all generated files including PDF"
	@echo "  help      - Show this help message"
