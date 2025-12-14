#!/bin/bash
# Compile LaTeX research paper

cd "$(dirname "$0")"

echo "Compiling LaTeX document..."

# Run pdflatex multiple times for references
pdflatex -interaction=nonstopmode ice_friction_research_paper.tex
pdflatex -interaction=nonstopmode ice_friction_research_paper.tex

# Clean up auxiliary files
rm -f *.aux *.log *.out *.toc *.bbl *.blg

echo "✓ PDF generated: ice_friction_research_paper.pdf"

# Check if PDF was created
if [ -f ice_friction_research_paper.pdf ]; then
    echo "✓ Compilation successful!"
    echo "  File size: $(ls -lh ice_friction_research_paper.pdf | awk '{print $5}')"
else
    echo "✗ Compilation failed - PDF not found"
    exit 1
fi
