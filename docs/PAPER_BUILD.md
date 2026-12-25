# IEEE paper build

## Prerequisites

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**PDF engine (pick one):**

- **Tectonic** (recommended on macOS): `brew install tectonic`
- **pdfLaTeX**: TeX Live / MacTeX (`pdflatex` on `PATH`)

`paper/IEEEtran.cls` and `paper/cite.sty` are included in the repository, so a small
TeX install such as TinyTeX can build the PDF without extra LaTeX packages.

## One-command build

From the repository root:

```bash
bash scripts/build_paper.sh
```

This regenerates GUI preview figures for the paper, then compiles `paper/main.tex` with **Tectonic** if available, otherwise **pdfLaTeX**.

The build regenerates `docs/images/preview_map.png`, `docs/images/preview_packing.png`, `paper/figures/fig_gui_map.png`, `paper/figures/fig_gui_packing.png` and `paper/main.pdf`, so `git status` can show changes to these committed files after a build. The committed `paper/main.pdf` was built with Tectonic, and pdfLaTeX gives different fonts and line breaks. Commit the regenerated files only when the change is intended.

## Figures only

```bash
python scripts/generate_readme_assets.py
python scripts/generate_paper_figures.py
```

## Output artifacts

| Path | Description |
|------|-------------|
| `paper/figures/fig_gui_map.png` | Figure 1 style map preview |
| `paper/figures/fig_gui_packing.png` | Figure 2 style packing preview |
| `paper/main.pdf` | IEEE-style technical report (committed for citation) |

## CI

The [Paper PDF workflow](https://github.com/linux-ram/mmwave-v2i-sim/actions/workflows/paper.yml) also builds `main.pdf` on Ubuntu with TeX Live (including `texlive-publishers`) and uploads an artifact.

## Citing the paper

See [CITATION.md](CITATION.md) for BibTeX entries using the exact title in `paper/main.tex`.
