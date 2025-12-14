#!/bin/bash
# Script to compile LaTeX paper
# Note: Requires LaTeX installation (texlive, miktex, etc.)

echo "Attempting to compile ice_slipperiness_paper.tex..."

cd docs

if command -v pdflatex &> /dev/null; then
    echo "Using pdflatex..."
    pdflatex -interaction=nonstopmode ice_slipperiness_paper.tex
    pdflatex -interaction=nonstopmode ice_slipperiness_paper.tex  # Run twice for references
    echo "PDF generated: docs/ice_slipperiness_paper.pdf"
elif command -v xelatex &> /dev/null; then
    echo "Using xelatex..."
    xelatex -interaction=nonstopmode ice_slipperiness_paper.tex
    xelatex -interaction=nonstopmode ice_slipperiness_paper.tex
    echo "PDF generated: docs/ice_slipperiness_paper.pdf"
else
    echo "ERROR: No LaTeX compiler found!"
    echo "Please install TeXLive, MikTeX, or another LaTeX distribution."
    echo ""
    echo "On Ubuntu/Debian: sudo apt-get install texlive-full"
    echo "On macOS: brew install --cask mactex"
    echo ""
    echo "The LaTeX source is available at: docs/ice_slipperiness_paper.tex"
    echo "You can compile it on a system with LaTeX installed or use Overleaf."
    exit 1
fi
