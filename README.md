# mmwave-v2i-sim

A Python simulator of the link layer of a millimeter-wave vehicle-to-infrastructure (V2I) network, for researchers and students who want to study how vehicle resource requests fit into a time-frequency resource grid without a MATLAB license.

The simulator moves vehicles along street routes, decides which vehicles have line of sight to the base station, and packs each line-of-sight vehicle's resource request into a two-dimensional resource block. It reports trim loss, the fraction of the resource block left unused. It runs from the command line or in a desktop GUI, and a fixed random seed makes runs repeatable.

![Desktop GUI playing one full run with 10 vehicles](docs/images/gui_demo.gif)

The recording shows the default scenario (10 vehicles, seed 12345, Guillotine packing) from the first step to the end of the 119-step run, when the trim-loss trend is drawn.

## Quick start

Python 3.11 or newer is required. The GUI needs a desktop session.

```bash
git clone https://github.com/linux-ram/mmwave-v2i-sim.git
cd mmwave-v2i-sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt
pip install -e ".[dev,gui]"
python -m mmwave_v2i_sim.cli --gui
```

### Optional C++ packing helper

Guillotine packing is written in Python. If a small C++ helper built from the vendored RectangleBinPack sources is present, the simulator calls it instead. Both give the same packing result (checked on 5,000 seeded random cases), so the helper is optional. To build it, you need a C++17 compiler:

```bash
c++ -std=c++17 -O2 vendor/RectangleBinPack/2drbp_parity.cpp \
  vendor/RectangleBinPack/GuillotineBinPack.cpp vendor/RectangleBinPack/Rect.cpp \
  -o vendor/RectangleBinPack/2drbp_parity
```

MaxRects packing can also use a C++ helper, `2drbp_maxrects`; see [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

### Tests

```bash
python -m pytest -q
```

With the helper built, the run on Linux with Python 3.13 ended with `76 passed`. Without the helper, one test that compares against the helper is skipped: `75 passed, 1 skipped`.

## Command-line runs

One run of the default scenario:

```bash
python -m mmwave_v2i_sim.cli --config configs/scenario_default.yaml
```

The command prints a JSON summary and writes it to `artifacts/run_summary.json`. The start of the output, with the 119 per-step values left out:

```text
{
  "engine": "sim_engine",
  "final_trim_loss": 0.293078287528,
  "n_vehicle": 10,
  "seed": 12345,
  "steps_run": 119,
  "trim_history": [ ... ]
}
```

Batch density sweep over 1, 2, 5, 10 and 50 vehicles, 5 trials each:

```bash
python -m mmwave_v2i_sim.cli --batch
```

```text
{
  "engine": "sim_engine",
  "mean_trim_loss": [
    0.7484230138514487,
    0.7222526029603293,
    0.5264024153246185,
    0.4592600734643765,
    0.27019237123417145
  ],
  "n_vehicle": [
    1,
    2,
    5,
    10,
    50
  ],
  "std_trim_loss": [
    0.02110871889418403,
    0.02022783282843198,
    0.017427198214319293,
    0.007908142590773853,
    0.006425658255932096
  ]
}
```

Mean trim loss falls as more vehicles share the resource block.

Other commands:

| Command | What it does |
|---------|--------------|
| `python scripts/demo_city_presets.py` | Runs the Boston, San Francisco and RTP city presets of the research engine |
| `python scripts/generate_validation_report.py` | Writes `artifacts/validation/validation_report.md` |
| `bash scripts/build_paper.sh` | Rebuilds the technical report PDF (needs Tectonic or pdfLaTeX) |

## How it works

1. Vehicles follow the 50 bundled street routes. Each vehicle advances one route sample per step.
2. At each step, a route-based probability decides whether each vehicle has line of sight to the base station. Vehicles at or above the line-of-sight threshold (0.5 by default) request resources.
3. Each request is a rectangle in time and frequency. The rectangles are packed into the resource block with Guillotine, Shelf or MaxRects packing.
4. Trim loss is the fraction of the resource block area that stays empty after packing.

The GUI shows the map, the packing of the current step, the playback and parameter controls, and the trim-loss trend over completed runs. Session data can be saved as a ZIP file with JSON, CSV and a NumPy workspace. See [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

The code has two engines. `sim_engine` is the default engine used by the GUI and the command line, and follows the original MATLAB simulator. `core/`, with `channel/`, `mobility/` and `scheduling/`, is an older research engine with synthetic city grids, city presets and 28/39 GHz channel settings. It is used by `scripts/demo_city_presets.py`, `scripts/bench_scale.py` and the validation report.

## Validation

`artifacts/validation/validation_report.md` reports two sets of checks.

- The `sim_engine` checks pass: trim loss stays between 0 and 1, it changes with the number of vehicles, and it is not zero at 50 vehicles.
- The research engine checks do not all pass: `trim_loss_trend_monotonic_soft` is false, because trim loss in that engine falls as the number of vehicles grows, while the comparison trend rises. That comparison trend is an illustrative formula in `analysis/validation.py`, not output measured from the MATLAB simulator. The report marks the research engine block as informational, so the overall result is still reported as passing.

The report does not compare numbers with the original MATLAB simulator side by side.

## Limitations

- The channel model is simplified. `sim_engine` uses a route-based line-of-sight probability, and the research engine uses a geometric line-of-sight and path-loss model. Neither is a full 3GPP TR 38.901 model.
- The GUI supports up to 50 vehicles.
- Routes come from the bundled dataset unless the optional `osmnx` extra is installed.
- More detail is in [docs/assumptions_limitations.md](docs/assumptions_limitations.md).

## Original MATLAB version

This simulator is a Python version of the MATLAB simulator [mmWave-V2I-2DRBP](https://github.com/linux-ram/mmWave-V2I-2DRBP), also published on MATLAB File Exchange as [entry 84948](https://www.mathworks.com/matlabcentral/fileexchange/84948).

## Citation

If you use this simulator, cite the software and, if relevant, the technical report "A Modular Python Simulator for mmWave Vehicle-to-Infrastructure Link-Layer Research". The report is self-written and not peer reviewed. [CITATION.cff](CITATION.cff) and [docs/CITATION.md](docs/CITATION.md) have BibTeX entries, and the PDF is [paper/main.pdf](paper/main.pdf).

## License and credits

The code in this repository is under the MIT license. See [LICENSE](LICENSE).

Vendored code:

- `vendor/RectangleBinPack/`: Guillotine bin packing sources by Jukka Jylanki, released to the public domain (the file headers say so).
- `paper/IEEEtran.cls`: IEEEtran LaTeX class V1.8b by Michael Shell and earlier contributors, under the LaTeX Project Public License 1.3.
- `paper/cite.sty`: cite.sty version 5.5 by Donald Arseneau, which may be freely used, copied or modified if its copyright notice is kept.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).
