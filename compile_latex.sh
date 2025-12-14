#!/bin/bash
# Compile LaTeX document to PDF

cd "$(dirname "$0")/docs"

# Check if pdflatex is available
if ! command -v pdflatex &> /dev/null; then
    echo "LaTeX is not installed."
    echo ""
    echo "To install BasicTeX (recommended, ~100MB):"
    echo "  brew install --cask basictex"
    echo "  eval \"\$(/usr/libexec/path_helper)\"  # Restart terminal or run this"
    echo ""
    echo "Or install full MacTeX (~4GB):"
    echo "  brew install --cask mactex"
    echo ""
    echo "Alternatively, you can use Overleaf online:"
    echo "  1. Go to https://www.overleaf.com"
    echo "  2. Create a new project"
    echo "  3. Upload mutation_entropy_comparison.tex"
    echo "  4. Upload images from data/processed/mutation_analysis/"
    echo "  5. Compile"
    echo ""
    exit 1
fi

echo "Compiling LaTeX document..."
pdflatex -interaction=nonstopmode mutation_entropy_comparison.tex
pdflatex -interaction=nonstopmode mutation_entropy_comparison.tex  # Run twice for references

if [ -f mutation_entropy_comparison.pdf ]; then
    echo ""
    echo "✓ PDF compiled successfully: docs/mutation_entropy_comparison.pdf"
    ls -lh mutation_entropy_comparison.pdf
else
    echo ""
    echo "✗ Compilation failed. Check mutation_entropy_comparison.log for errors."
    exit 1
fi
