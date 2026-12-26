# v0.2.2 — Docs, packing fallback, and paper build

Maintenance release after v0.2.1.

## Changes

- Python Guillotine packing now follows the C++ helper's rotation rule
- Paper PDF build vendors `IEEEtran.cls` and `cite.sty`, and CI installs `texlive-publishers`
- CI runs ruff, mypy, and a test pass without the C++ helper
- README, contributing guide, city-preset example, and paper-build notes updated
- GUI hint texts follow the system palette; README includes a GUI demo recording

## Quick start

```bash
git clone https://github.com/linux-ram/mmwave-v2i-sim.git
cd mmwave-v2i-sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt
pip install -e ".[dev,gui]"
python -m mmwave_v2i_sim.cli --gui
```

## Full feature set

See [RELEASE_NOTES_v0.2.1.md](RELEASE_NOTES_v0.2.1.md) and [RELEASE_NOTES_v0.2.md](RELEASE_NOTES_v0.2.md).
