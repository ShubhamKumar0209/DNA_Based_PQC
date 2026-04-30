from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .config import AppConfig


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _to_markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "(no rows)"
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = [str(row[c]) for c in df.columns]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def build_final_report(config: AppConfig) -> Path:
    table_dir = Path(config.output.tables_dir)
    fig_dir = Path(config.output.figures_dir)
    raw_dir = Path(config.output.raw_dir)
    report_path = Path(config.output.report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    benchmark_summary = _read_csv(table_dir / "benchmark_summary.csv")
    security_metrics = _read_csv(table_dir / "security_metrics.csv")
    baseline_df = _read_csv(table_dir / "baseline_comparison.csv")
    significance_df = _read_csv(table_dir / "runtime_significance.csv")

    metadata = {}
    metadata_path = raw_dir / "run_metadata.json"
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    disclosures = metadata.get("disclosures", [])

    lines: list[str] = []
    lines.append("# DNA-PQC-Light Reproducible Evaluation Report")
    lines.append("")
    lines.append("## Methodology")
    lines.append("- Implemented full DNA-PQC-Light pipeline on 128-bit blocks with DNA mapping 00->A, 01->C, 10->G, 11->T.")
    lines.append("- Implemented MLWE/Kyber-style key encapsulation abstraction with OQS preference and educational fallback.")
    lines.append("- Benchmarked runtime, memory, correctness, and estimated energy over repeated runs.")
    lines.append("- Computed security metrics from generated ciphertext datasets only (no paper value hardcoding).")
    lines.append("- Included confidence intervals via bootstrap and t-tests for runtime comparisons.")
    lines.append("")

    lines.append("## Reproducibility Details")
    lines.append(f"- Seed: {config.seed}")
    blocks_effective = metadata.get("n_blocks_effective", config.n_blocks)
    repeats_effective = metadata.get("repeats_effective", config.repeats)
    lines.append(f"- Blocks per run (effective): {blocks_effective}")
    lines.append(f"- Repeats (effective): {repeats_effective}")
    if blocks_effective != config.n_blocks or repeats_effective != config.repeats:
        lines.append(f"- Requested workload: {config.n_blocks} blocks x {config.repeats} repeats")
    lines.append(f"- Block size: {config.block_bytes} bytes")
    if metadata:
        lines.append(f"- KEM scheme used by full model: {metadata.get('kem_scheme_full', 'unknown')} ({metadata.get('kem_mode_full', 'unknown')})")
    lines.append("- Energy values are explicitly marked as estimates from runtime and configured power assumptions.")
    lines.append("")

    lines.append("## Figures")
    lines.append(f"- Architecture: {fig_dir / 'architecture_diagram.png'}")
    lines.append(f"- Flowchart: {fig_dir / 'encryption_flowchart.png'}")
    lines.append(f"- Runtime comparison: {fig_dir / 'runtime_comparison.png'}")
    lines.append(f"- Memory comparison: {fig_dir / 'memory_comparison.png'}")
    lines.append(f"- Energy comparison: {fig_dir / 'energy_comparison.png'}")
    lines.append(f"- Security metrics: {fig_dir / 'security_metrics_comparison.png'}")
    lines.append(f"- Cipher histogram: {fig_dir / 'ciphertext_histogram.png'}")
    lines.append(f"- Plaintext-cipher scatter: {fig_dir / 'plaintext_cipher_scatter.png'}")
    lines.append(f"- Ablation: {fig_dir / 'ablation_study.png'}")
    lines.append("")

    lines.append("## Results")
    if not benchmark_summary.empty:
        lines.append("### Benchmark Summary")
        lines.append(_to_markdown_table(benchmark_summary))
        lines.append("")
    if not security_metrics.empty:
        lines.append("### Security Metrics")
        lines.append(_to_markdown_table(security_metrics))
        lines.append("")
    if not baseline_df.empty:
        lines.append("### Baseline Comparison")
        lines.append(_to_markdown_table(baseline_df))
        lines.append("")
    if not significance_df.empty:
        lines.append("### Runtime Significance (t-test vs dna_pqc_light)")
        lines.append(_to_markdown_table(significance_df))
        lines.append("")

    lines.append("## Novelty Claims: Evidence Mapping")
    lines.append("- Claim: Three-layer DNA + MLWE architecture. Evidence: architecture and flowchart figures.")
    lines.append("- Claim: Lightweight behavior. Evidence: runtime, memory, and energy comparison plots and benchmark tables.")
    lines.append("- Claim: DNA-level confusion/diffusion. Evidence: differential probability, linear bias, avalanche, entropy, and autocorrelation metrics.")
    lines.append("- Claim: Hybrid advantage over ablations. Evidence: ablation figure plus per-variant security and performance tables.")
    lines.append("- Claim: Competitive against baselines. Evidence: baseline comparison table and significance tests.")
    lines.append("")

    lines.append("## Discussion: Supported vs Unverified")
    lines.append("- Supported (measured): claims tied directly to generated metrics and plots in this run.")
    lines.append("- Unverified: any claim requiring direct microcontroller hardware measurements not performed in this Python runtime.")
    lines.append("- Unverified: claims requiring external datasets or protocols not implemented in this artifact.")
    lines.append("")

    lines.append("## Limitations and Threats to Validity")
    lines.append("- Educational fallback MLWE module is not production-grade cryptography.")
    lines.append("- Python runtime performance differs from embedded C implementations.")
    lines.append("- Energy is model-based estimate unless hardware telemetry is integrated.")
    lines.append("- Baseline availability may vary by package support in local environment.")
    lines.append("")

    lines.append("## Disclosures")
    if disclosures:
        for d in disclosures:
            lines.append(f"- {d}")
    else:
        lines.append("- No additional environment disclosures recorded.")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
