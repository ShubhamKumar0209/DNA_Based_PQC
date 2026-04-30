from __future__ import annotations

from dnapqc.config import AppConfig, ExperimentConfig, OutputConfig
from dnapqc.experiments import run_full_experiment


def test_experiment_smoke(tmp_path) -> None:
    out = OutputConfig(
        raw_dir=str(tmp_path / "raw"),
        figures_dir=str(tmp_path / "figures"),
        tables_dir=str(tmp_path / "tables"),
        logs_dir=str(tmp_path / "logs"),
        report_path=str(tmp_path / "report.md"),
    )
    exp = ExperimentConfig(
        fast_mode=True,
        power_watts={
            "dna_pqc_light": 0.12,
            "dna_only": 0.10,
            "mlwe_only": 0.11,
            "speck64_128": 0.09,
            "pqc_xor_hybrid": 0.11,
            "ascon128": 0.09,
        },
        confidence_level=0.95,
        bootstrap_samples=100,
        linear_probability_bit_sample=16,
        differential_trials=32,
        avalanche_trials=32,
        key_sensitivity_trials=32,
        include_ascon=False,
    )
    cfg = AppConfig(seed=7, n_blocks=30, repeats=2, block_bytes=16, output=out, experiment=exp)

    artifacts = run_full_experiment(cfg)

    assert artifacts.benchmark_rows_path.exists()
    assert artifacts.benchmark_summary_path.exists()
    assert artifacts.security_metrics_path.exists()
    assert artifacts.baseline_comparison_path.exists()
