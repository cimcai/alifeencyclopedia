# Compiling the LaTeX Document

The LaTeX document `mutation_entropy_comparison.tex` is ready to compile. Here are your options:

## Option 1: Install BasicTeX (Recommended)

BasicTeX is a smaller LaTeX distribution (~100MB):

```bash
brew install --cask basictex
eval "$(/usr/libexec/path_helper)"  # Restart terminal or run this
```

Then compile:
```bash
cd docs
pdflatex mutation_entropy_comparison.tex
pdflatex mutation_entropy_comparison.tex  # Run twice for references
```

Or use the provided script:
```bash
./compile_latex.sh
```

## Option 2: Use Overleaf Online (Easiest)

1. Go to https://www.overleaf.com
2. Sign up (free account)
3. Create a new project
4. Upload `mutation_entropy_comparison.tex`
5. Upload all images from `data/processed/mutation_analysis/`:
   - `mutation_high_order_entropy_comparison.png`
   - `mutation_shannon_entropy_comparison.png`
   - `mutation_time_series_comparison.png`
   - `mutation_percentage_change_heatmap.png`
   - `mutation_computational_cost_comparison.png`
6. Click "Recompile"

## Option 3: Install Full MacTeX

For full LaTeX distribution (~4GB):

```bash
brew install --cask mactex
```

Then compile as in Option 1.

## Image Paths

The LaTeX file uses relative paths: `../data/processed/mutation_analysis/`

If compiling locally, make sure you're in the `docs/` directory.
If using Overleaf, you'll need to adjust paths or upload images to the same directory as the .tex file.
