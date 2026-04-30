from __future__ import annotations

import logging
import time
import tracemalloc
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import ttest_ind

from .baselines import AsconBaseline, PqcXorHybridBaseline, SpeckBaseline
from .config import AppConfig
from .metrics import (
    autocorrelation_lag1,
    avalanche_plaintext,
    bootstrap_ci,
    differential_probability,
    key_sensitivity,
    linear_probability_bias,
    plaintext_cipher_correlation,
    shannon_entropy_bytes,
)
from .pipeline import DnaPqcLightCipher
from .plotting import (
    generate_all_static_diagrams,
    plot_ablation,
    plot_benchmark_bars,
    plot_cipher_histogram,
    plot_plaintext_cipher_scatter,
    plot_security_metrics,
)
from .utils import ensure_dir, save_json, seed_everything, stable_hash


@dataclass
class RunArtifacts:
    benchmark_rows_path: Path
    benchmark_summary_path: Path
    security_metrics_path: Path
    baseline_comparison_path: Path
    significance_path: Path
    report_hint_path: Path


def _markdown_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = [str(row[c]) for c in df.columns]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def _save_table(df: pd.DataFrame, csv_path: Path, md_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(_markdown_table(df), encoding="utf-8")


def _generate_plaintexts(n_blocks: int, block_bytes: int, seed: int) -> list[bytes]:
    rng = np.random.default_rng(seed)
    arr = rng.integers(0, 256, size=(n_blocks, block_bytes), dtype=np.uint8)
    return [bytes(row.tolist()) for row in arr]


def _encrypt_decrypt(algo_name: str, algo: Any, block: bytes, counter: int) -> tuple[Any, bytes]:
    if algo_name == "ascon128":
        packet = algo.encrypt_block(block, counter=counter)
        recovered = algo.decrypt_block(packet)
        return packet, recovered
    packet = algo.encrypt_block(block)
    recovered = algo.decrypt_block(packet)
    return packet, recovered


def _collect_ciphertext_bytes(packet: Any) -> bytes:
    if hasattr(packet, "ciphertext"):
        return packet.ciphertext
    raise ValueError("Packet does not contain ciphertext")


def _summary_with_ci(
    rows_df: pd.DataFrame,
    metric: str,
    bootstrap_samples: int,
    confidence: float,
    seed: int,
) -> pd.DataFrame:
    out = []
    for algo, group in rows_df.groupby("algorithm"):
        vals = group[metric].astype(float).tolist()
        mean, low, high = bootstrap_ci(vals, n_bootstrap=bootstrap_samples, confidence=confidence, seed=seed)
        out.append({"algorithm": algo, "metric": metric, "mean": round(mean, 6), "ci_low": round(low, 6), "ci_high": round(high, 6)})
    return pd.DataFrame(out)


def run_full_experiment(config: AppConfig) -> RunArtifacts:
    seed_everything(config.seed)

    raw_dir = ensure_dir(config.output.raw_dir)
    fig_dir = ensure_dir(config.output.figures_dir)
    table_dir = ensure_dir(config.output.tables_dir)
    log_dir = ensure_dir(config.output.logs_dir)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "experiment.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    logging.info("Starting DNA-PQC-Light reproducible experiment run")

    effective_blocks = config.n_blocks
    effective_repeats = config.repeats
    if config.experiment.fast_mode:
        effective_blocks = min(config.n_blocks, 200)
        effective_repeats = min(config.repeats, 3)
        logging.info(
            "Fast mode enabled: reducing workload from %s blocks x %s repeats to %s blocks x %s repeats",
            config.n_blocks,
            config.repeats,
            effective_blocks,
            effective_repeats,
        )

    plaintexts = _generate_plaintexts(effective_blocks, config.block_bytes, config.seed)

    dna_pqc = DnaPqcLightCipher(seed=config.seed, prefer_oqs=True, variant="full")
    dna_only = DnaPqcLightCipher(seed=config.seed, prefer_oqs=True, variant="dna_only")
    mlwe_only = DnaPqcLightCipher(seed=config.seed, prefer_oqs=True, variant="mlwe_only")

    algorithms: dict[str, Any] = {
        "dna_pqc_light": dna_pqc,
        "dna_only": dna_only,
        "mlwe_only": mlwe_only,
        "speck64_128": SpeckBaseline(seed=config.seed),
        "pqc_xor_hybrid": PqcXorHybridBaseline(seed=config.seed, prefer_oqs=True),
    }

    disclosures: list[str] = []

    if config.experiment.include_ascon:
        try:
            algorithms["ascon128"] = AsconBaseline(seed=config.seed)
        except Exception as exc:
            disclosures.append(f"ASCON-128 baseline unavailable in this environment: {exc}")

    benchmark_rows: list[dict[str, Any]] = []
    ciphertext_dump: dict[str, list[dict[str, str]]] = {}

    for algo_name, algo in algorithms.items():
        logging.info("Benchmarking algorithm: %s", algo_name)
        ciphertext_dump[algo_name] = []
        for rep in range(effective_repeats):
            correct = 0
            tracemalloc.start()
            t0 = time.perf_counter()
            packets = []
            for idx, pt in enumerate(plaintexts):
                packet, recovered = _encrypt_decrypt(algo_name, algo, pt, counter=(rep * effective_blocks + idx))
                packets.append(packet)
                if recovered == pt:
                    correct += 1
            elapsed = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            power = float(config.experiment.power_watts.get(algo_name, 0.1))
            row = {
                "algorithm": algo_name,
                "repeat": rep,
                "runtime_ms_total": elapsed * 1000.0,
                "runtime_ms_per_block": (elapsed * 1000.0) / effective_blocks,
                "peak_memory_kb": peak / 1024.0,
                "energy_j_per_block_est": (elapsed * power) / effective_blocks,
                "correctness_rate": correct / effective_blocks,
            }
            benchmark_rows.append(row)

            if rep == 0:
                for pt, packet in zip(plaintexts, packets):
                    ciphertext_dump[algo_name].append(
                        {
                            "plaintext_hex": pt.hex(),
                            "ciphertext_hex": _collect_ciphertext_bytes(packet).hex(),
                        }
                    )

    for algo_name, records in ciphertext_dump.items():
        pd.DataFrame(records).to_csv(raw_dir / f"ciphertexts_{algo_name}.csv", index=False)

    benchmark_df = pd.DataFrame(benchmark_rows)
    benchmark_rows_path = table_dir / "benchmark_rows.csv"
    benchmark_df.to_csv(benchmark_rows_path, index=False)

    runtime_summary = _summary_with_ci(
        benchmark_df,
        metric="runtime_ms_per_block",
        bootstrap_samples=config.experiment.bootstrap_samples,
        confidence=config.experiment.confidence_level,
        seed=config.seed,
    )
    memory_summary = _summary_with_ci(
        benchmark_df,
        metric="peak_memory_kb",
        bootstrap_samples=config.experiment.bootstrap_samples,
        confidence=config.experiment.confidence_level,
        seed=config.seed + 1,
    )
    energy_summary = _summary_with_ci(
        benchmark_df,
        metric="energy_j_per_block_est",
        bootstrap_samples=config.experiment.bootstrap_samples,
        confidence=config.experiment.confidence_level,
        seed=config.seed + 2,
    )

    benchmark_summary = pd.concat([runtime_summary, memory_summary, energy_summary], ignore_index=True)
    benchmark_summary_path = table_dir / "benchmark_summary.csv"
    _save_table(benchmark_summary, benchmark_summary_path, table_dir / "benchmark_summary.md")

    fixed_key = stable_hash(b"dna-pqc-fixed-session", digest_size=16)

    def full_enc(block: bytes) -> bytes:
        return dna_pqc.encrypt_block(block, fixed_session_key=fixed_key).ciphertext

    def full_enc_with_key(block: bytes, key: bytes) -> bytes:
        return dna_pqc.encrypt_block(block, fixed_session_key=key).ciphertext

    def dna_only_enc(block: bytes) -> bytes:
        return dna_only.encrypt_block(block).ciphertext

    def mlwe_only_enc(block: bytes) -> bytes:
        return mlwe_only.encrypt_block(block, fixed_session_key=fixed_key).ciphertext

    fixed_cipher_sets = {
        "dna_pqc_light": [full_enc(p) for p in plaintexts],
        "dna_only": [dna_only_enc(p) for p in plaintexts],
        "mlwe_only": [mlwe_only_enc(p) for p in plaintexts],
    }

    security_rows: list[dict[str, Any]] = []

    for algo_name, cts in fixed_cipher_sets.items():
        stream = b"".join(cts)
        security_rows.append({"algorithm": algo_name, "metric": "entropy", "value": shannon_entropy_bytes(stream), "note": "measured"})
        security_rows.append({"algorithm": algo_name, "metric": "autocorrelation", "value": autocorrelation_lag1(stream), "note": "measured"})
        security_rows.append(
            {
                "algorithm": algo_name,
                "metric": "plaintext_cipher_correlation",
                "value": plaintext_cipher_correlation(plaintexts, cts),
                "note": "measured",
            }
        )

    security_rows.append(
        {
            "algorithm": "dna_pqc_light",
            "metric": "differential_probability",
            "value": differential_probability(
                full_enc,
                block_size=config.block_bytes,
                trials=config.experiment.differential_trials,
                seed=config.seed,
            ),
            "note": "measured",
        }
    )
    security_rows.append(
        {
            "algorithm": "dna_pqc_light",
            "metric": "linear_probability_bias",
            "value": linear_probability_bias(
                plaintexts,
                fixed_cipher_sets["dna_pqc_light"],
                sample_bits=config.experiment.linear_probability_bit_sample,
            ),
            "note": "measured",
        }
    )
    security_rows.append(
        {
            "algorithm": "dna_pqc_light",
            "metric": "avalanche_plaintext",
            "value": avalanche_plaintext(
                full_enc,
                block_size=config.block_bytes,
                trials=config.experiment.avalanche_trials,
                seed=config.seed + 1,
            ),
            "note": "measured",
        }
    )
    security_rows.append(
        {
            "algorithm": "dna_pqc_light",
            "metric": "key_sensitivity",
            "value": key_sensitivity(
                full_enc_with_key,
                block_size=config.block_bytes,
                trials=config.experiment.key_sensitivity_trials,
                seed=config.seed + 2,
                base_key=fixed_key,
            ),
            "note": "measured",
        }
    )

    for algo_name in ["dna_only", "mlwe_only"]:
        enc_fn = dna_only_enc if algo_name == "dna_only" else mlwe_only_enc
        security_rows.append(
            {
                "algorithm": algo_name,
                "metric": "differential_probability",
                "value": differential_probability(
                    enc_fn,
                    block_size=config.block_bytes,
                    trials=config.experiment.differential_trials,
                    seed=config.seed + 3,
                ),
                "note": "measured",
            }
        )
        security_rows.append(
            {
                "algorithm": algo_name,
                "metric": "linear_probability_bias",
                "value": linear_probability_bias(
                    plaintexts,
                    fixed_cipher_sets[algo_name],
                    sample_bits=config.experiment.linear_probability_bit_sample,
                ),
                "note": "measured",
            }
        )
        security_rows.append(
            {
                "algorithm": algo_name,
                "metric": "avalanche_plaintext",
                "value": avalanche_plaintext(
                    enc_fn,
                    block_size=config.block_bytes,
                    trials=config.experiment.avalanche_trials,
                    seed=config.seed + 4,
                ),
                "note": "measured",
            }
        )

    security_df = pd.DataFrame(security_rows)
    security_metrics_path = table_dir / "security_metrics.csv"
    _save_table(security_df, security_metrics_path, table_dir / "security_metrics.md")

    baseline_rows = []
    runtime_mean = runtime_summary.set_index("algorithm")["mean"].to_dict()
    mem_mean = memory_summary.set_index("algorithm")["mean"].to_dict()
    energy_mean = energy_summary.set_index("algorithm")["mean"].to_dict()
    q_resistance = {
        "dna_pqc_light": "Yes",
        "dna_only": "No",
        "mlwe_only": "Yes",
        "speck64_128": "No",
        "ascon128": "No",
        "pqc_xor_hybrid": "Yes (educational hybrid)",
    }

    for algo_name in runtime_mean:
        baseline_rows.append(
            {
                "scheme": algo_name,
                "enc_time_ms_per_block": round(runtime_mean[algo_name], 6),
                "peak_memory_kb": round(mem_mean.get(algo_name, float("nan")), 6),
                "energy_j_per_block_est": round(energy_mean.get(algo_name, float("nan")), 9),
                "q_resistant": q_resistance.get(algo_name, "Unverified"),
                "disclosure": "Measured in Python; hardware microcontroller figures are estimated via power model.",
            }
        )

    baseline_df = pd.DataFrame(baseline_rows)
    baseline_comparison_path = table_dir / "baseline_comparison.csv"
    _save_table(baseline_df, baseline_comparison_path, table_dir / "baseline_comparison.md")

    significance_rows = []
    ref = benchmark_df[benchmark_df["algorithm"] == "dna_pqc_light"]["runtime_ms_per_block"].astype(float)
    for algo_name, grp in benchmark_df.groupby("algorithm"):
        vals = grp["runtime_ms_per_block"].astype(float)
        if algo_name == "dna_pqc_light":
            p_val = 1.0
        else:
            _, p_val = ttest_ind(ref, vals, equal_var=False)
        significance_rows.append({"algorithm": algo_name, "runtime_vs_dna_pqc_light_p_value": float(p_val)})
    significance_df = pd.DataFrame(significance_rows)
    significance_path = table_dir / "runtime_significance.csv"
    _save_table(significance_df, significance_path, table_dir / "runtime_significance.md")

    plot_benchmark_bars(
        runtime_summary,
        metric="runtime_ms_per_block",
        ylabel="ms per 128-bit block",
        title="Runtime Comparison",
        out_base=fig_dir / "runtime_comparison",
    )
    plot_benchmark_bars(
        memory_summary,
        metric="peak_memory_kb",
        ylabel="Peak memory (KB)",
        title="Memory Footprint Comparison",
        out_base=fig_dir / "memory_comparison",
    )
    plot_benchmark_bars(
        energy_summary,
        metric="energy_j_per_block_est",
        ylabel="Estimated energy per block (J)",
        title="Energy Estimation Comparison",
        out_base=fig_dir / "energy_comparison",
    )
    plot_security_metrics(security_df, fig_dir / "security_metrics_comparison")
    plot_cipher_histogram(fixed_cipher_sets["dna_pqc_light"], fig_dir / "ciphertext_histogram")
    plot_plaintext_cipher_scatter(plaintexts, fixed_cipher_sets["dna_pqc_light"], fig_dir / "plaintext_cipher_scatter")
    plot_ablation(runtime_summary, security_df, fig_dir / "ablation_study")
    generate_all_static_diagrams(str(fig_dir))

    run_metadata = {
        "seed": config.seed,
        "n_blocks_requested": config.n_blocks,
        "repeats_requested": config.repeats,
        "n_blocks_effective": effective_blocks,
        "repeats_effective": effective_repeats,
        "block_bytes": config.block_bytes,
        "kem_scheme_full": dna_pqc.keypair.scheme,
        "kem_mode_full": dna_pqc.keypair.mode,
        "disclosures": disclosures,
        "notes": [
            "All metrics in tables are computed from executed code in this run.",
            "Energy values are estimates derived from runtime and configured power assumptions.",
            "Hardware microcontroller measurements are not directly measured in this Python artifact.",
        ],
    }
    report_hint_path = raw_dir / "run_metadata.json"
    save_json(report_hint_path, run_metadata)

    logging.info("Experiment run completed.")

    return RunArtifacts(
        benchmark_rows_path=benchmark_rows_path,
        benchmark_summary_path=benchmark_summary_path,
        security_metrics_path=security_metrics_path,
        baseline_comparison_path=baseline_comparison_path,
        significance_path=significance_path,
        report_hint_path=report_hint_path,
    )
