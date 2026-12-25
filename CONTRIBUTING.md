# Contributing

Thanks for your interest in mmwave-v2i-sim. Bug reports, fixes and small improvements are welcome.

## Development setup

Python 3.11 or newer is required.

```bash
git clone https://github.com/linux-ram/mmwave-v2i-sim.git
cd mmwave-v2i-sim
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt
pip install -e ".[dev,gui]"
```

The C++ packing helper is optional. To build it:

```bash
c++ -std=c++17 -O2 vendor/RectangleBinPack/2drbp_parity.cpp \
  vendor/RectangleBinPack/GuillotineBinPack.cpp vendor/RectangleBinPack/Rect.cpp \
  -o vendor/RectangleBinPack/2drbp_parity
```

## Checks

CI runs these commands on Ubuntu with Python 3.11:

```bash
ruff check .
mypy src tests
pytest -q -rs
c++ -std=c++17 -O2 vendor/RectangleBinPack/2drbp_parity.cpp \
  vendor/RectangleBinPack/GuillotineBinPack.cpp vendor/RectangleBinPack/Rect.cpp \
  -o vendor/RectangleBinPack/2drbp_parity
pytest -q
python scripts/generate_validation_report.py
test -f artifacts/validation/validation_report.json
```

The first `pytest` run happens before the helper is built, so it tests the Python Guillotine packer. The second run tests the C++ helper. Please run the same checks before opening a pull request.

If you change the simulator, the numerical results of the default run and the batch sweep should stay the same unless the change is meant to alter them. Say so in the pull request if they change.

## Where the code is

| Path | Contents |
|------|----------|
| `src/mmwave_v2i_sim/sim_engine/` | Default engine: routes, line of sight, resource blocks, packing, trim-loss plot, session export |
| `src/mmwave_v2i_sim/ui/app.py` | Desktop GUI (PySide6 with matplotlib figures) |
| `src/mmwave_v2i_sim/cli.py` | Command-line entry point for the GUI, single runs and the batch sweep |
| `src/mmwave_v2i_sim/core/`, `channel/`, `mobility/`, `scheduling/` | Older research engine |
| `src/mmwave_v2i_sim/analysis/validation.py` | Validation report |
| `configs/` | Scenario YAML files |
| `assets/` | Bundled routes and base station data |
| `vendor/RectangleBinPack/` | C++ packing sources and helper programs |
| `tests/` | pytest suite |

### The two engines

`sim_engine` is the default engine. The GUI and `python -m mmwave_v2i_sim.cli` always use it, and it follows the original MATLAB simulator: bundled street routes, route-based line-of-sight probability, and 2D packing of resource requests.

The research engine in `core/` is older. It uses synthetic city grids, several base stations, the city presets and 28/39 GHz channel settings, and it is selected by configs whose `matlab.engine` is `legacy_research`. It is reached through `scripts/demo_city_presets.py`, `scripts/bench_scale.py` and `scripts/generate_validation_report.py`, not through the CLI. The CLI reads only the `matlab` section of a config, so passing a research-engine config to the CLI still runs `sim_engine`.

## Proposing a change

1. Open an issue describing the bug or the change, unless it is a trivial fix.
2. Fork the repository and create a branch.
3. Make the change, add or update a test where it makes sense, and run the checks above.
4. Open a pull request that explains what changed and why, and links the issue.
