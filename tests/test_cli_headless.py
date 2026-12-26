from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest


def _run_cli(*extra: str, output: Path) -> dict[str, object]:
    cmd = [
        sys.executable,
        "-m",
        "mmwave_v2i_sim.cli",
        "--config",
        "configs/scenario_default.yaml",
        "--output",
        str(output),
        *extra,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return cast(dict[str, object], json.loads(output.read_text(encoding="utf-8")))


@pytest.mark.parametrize("contents", [None, "matlab: [", "matlab: {p_los_thresh: 2}"])
def test_bad_config_reports_a_short_error(tmp_path: Path, contents: str | None) -> None:
    config = tmp_path / "scenario.yaml"
    if contents is not None:
        config.write_text(contents, encoding="utf-8")
    output = tmp_path / "result.json"
    result = subprocess.run(
        [sys.executable, "-m", "mmwave_v2i_sim.cli", "--config", str(config), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert str(config) in result.stderr
    assert "Traceback" not in result.stderr
    assert not output.exists()


def test_headless_sim_engine_export(tmp_path: Path) -> None:
    out = tmp_path / "run_summary.json"
    artifact = _run_cli(output=out)
    assert artifact["engine"] == "sim_engine"
    assert artifact["n_vehicle"] == 10
    steps_run = artifact["steps_run"]
    assert isinstance(steps_run, int)
    assert steps_run >= 1
    assert "trim_history" in artifact
    assert isinstance(artifact["trim_history"], list)


def test_headless_sim_engine_is_deterministic(tmp_path: Path) -> None:
    a = _run_cli(output=tmp_path / "a.json")
    b = _run_cli(output=tmp_path / "b.json")
    assert a == b


def test_batch_density_sweep_export(tmp_path: Path) -> None:
    out = tmp_path / "batch.json"
    artifact = _run_cli("--batch", output=out)
    assert artifact["engine"] == "sim_engine"
    assert artifact["n_vehicle"] == [1, 2, 5, 10, 50]
    mean_trim_loss = artifact["mean_trim_loss"]
    std_trim_loss = artifact["std_trim_loss"]
    assert isinstance(mean_trim_loss, list) and isinstance(std_trim_loss, list)
    assert len(mean_trim_loss) == 5
    assert len(std_trim_loss) == 5


def test_batch_mode_writes_file_and_prints_same_json(tmp_path: Path) -> None:
    """Batch mode runs end to end: exit code 0, JSON file written, stdout matches it."""
    out = tmp_path / "nested" / "batch_summary.json"
    out.parent.mkdir()
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "mmwave_v2i_sim.cli",
            "--config",
            "configs/scenario_default.yaml",
            "--output",
            str(out),
            "--batch",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert out.is_file()
    artifact = json.loads(out.read_text(encoding="utf-8"))
    assert json.loads(proc.stdout) == artifact
    assert set(artifact) == {"engine", "n_vehicle", "mean_trim_loss", "std_trim_loss"}
    assert artifact["n_vehicle"] == [1, 2, 5, 10, 50]
    mean = artifact["mean_trim_loss"]
    std = artifact["std_trim_loss"]
    assert isinstance(mean, list) and isinstance(std, list)
    assert len(mean) == len(std) == 5
    assert all(isinstance(v, float) and 0.0 <= v <= 1.0 for v in mean)
    assert all(isinstance(v, float) and v >= 0.0 for v in std)
