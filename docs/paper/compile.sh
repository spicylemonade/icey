#!/bin/bash
# Compile LaTeX research paper

echo "Compiling ice friction research paper..."

# Check if pdflatex is installed
if ! command -v pdflatex &> /dev/null; then
    echo "Warning: pdflatex not found. Please install a LaTeX distribution (TeX Live, MiKTeX, etc.)"
    echo "On Ubuntu/Debian: sudo apt-get install texlive-full"
    echo "On macOS: brew install mactex"
    exit 1
fi

# Compile twice for references
pdflatex -interaction=nonstopmode ice_friction_research.tex
pdflatex -interaction=nonstopmode ice_friction_research.tex

# Clean up auxiliary files
rm -f *.aux *.log *.out *.toc

echo "Compilation complete! Output: ice_friction_research.pdf"
