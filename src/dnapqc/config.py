from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class OutputConfig:
    raw_dir: str
    figures_dir: str
    tables_dir: str
    logs_dir: str
    report_path: str


@dataclass
class ExperimentConfig:
    fast_mode: bool
    power_watts: dict[str, float]
    confidence_level: float
    bootstrap_samples: int
    linear_probability_bit_sample: int
    differential_trials: int
    avalanche_trials: int
    key_sensitivity_trials: int
    include_ascon: bool


@dataclass
class AppConfig:
    seed: int
    n_blocks: int
    repeats: int
    block_bytes: int
    output: OutputConfig
    experiment: ExperimentConfig


DEFAULT_CONFIG_PATH = Path("configs/default.yaml")


def load_config(path: str | Path) -> AppConfig:
    cfg_path = Path(path)
    with cfg_path.open("r", encoding="utf-8") as f:
        raw: dict[str, Any] = yaml.safe_load(f)

    output = OutputConfig(**raw["output"])
    experiment = ExperimentConfig(**raw["experiment"])
    return AppConfig(
        seed=int(raw["seed"]),
        n_blocks=int(raw["n_blocks"]),
        repeats=int(raw["repeats"]),
        block_bytes=int(raw["block_bytes"]),
        output=output,
        experiment=experiment,
    )
