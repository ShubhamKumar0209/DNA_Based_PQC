from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .utils import ensure_dir


plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.labelsize": 10,
    }
)


def _save_dual(fig: plt.Figure, out_base: Path) -> None:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_base.with_suffix(".png"), bbox_inches="tight")
    fig.savefig(out_base.with_suffix(".svg"), bbox_inches="tight")
    plt.close(fig)


def create_architecture_diagram(figures_dir: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.axis("off")

    layers = [
        (0.05, 0.25, 0.25, 0.5, "DNA Encoding Layer\nBinary -> DNA\nSubstitution/Mutation"),
        (0.375, 0.25, 0.25, 0.5, "Post-Quantum Key Layer\nMLWE/Kyber-style KEM\nK1|K2|K3|K4"),
        (0.70, 0.25, 0.25, 0.5, "Lightweight Protocol Layer\nCrossover/Shift\nCiphertext Output"),
    ]

    colors = ["#d9f0ff", "#e8f7d4", "#ffe9cc"]
    for (x, y, w, h, txt), c in zip(layers, colors):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=c, ec="#333333", lw=1.5)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center")

    arrows = [((0.30, 0.5), (0.375, 0.5)), ((0.625, 0.5), (0.70, 0.5))]
    for (x0, y0), (x1, y1) in arrows:
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="->", mutation_scale=15, lw=1.5))

    ax.text(0.01, 0.9, "DNA-PQC-Light Three-Layer Architecture", fontsize=13, weight="bold")
    _save_dual(fig, Path(figures_dir) / "architecture_diagram")


def create_flowchart_diagram(figures_dir: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.axis("off")

    steps = [
        "Input 128-bit Plaintext",
        "Binary -> DNA Encoding",
        "MLWE Session Key Generation",
        "Split Key: K1,K2,K3,K4",
        "DNA Substitution (K1)",
        "DNA Mutation (K2)",
        "DNA Crossover (K3)",
        "DNA Cyclic Shift (K4)",
        "DNA -> Binary Ciphertext",
    ]

    x = 0.5
    ys = np.linspace(0.9, 0.1, len(steps))
    for i, (y, step) in enumerate(zip(ys, steps)):
        box = FancyBboxPatch((x - 0.25, y - 0.035), 0.5, 0.07, boxstyle="round,pad=0.02", fc="#f2f7ff", ec="#1f4e79")
        ax.add_patch(box)
        ax.text(x, y, step, ha="center", va="center")
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x, y - 0.04), (x, ys[i + 1] + 0.04), arrowstyle="->", mutation_scale=12, lw=1.2))

    ax.text(0.02, 0.96, "Encryption Flowchart", fontsize=13, weight="bold")
    _save_dual(fig, Path(figures_dir) / "encryption_flowchart")


def plot_benchmark_bars(summary_df: pd.DataFrame, metric: str, ylabel: str, title: str, out_base: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    order = summary_df.sort_values("mean", ascending=True)
    x = np.arange(len(order))
    ax.bar(x, order["mean"], yerr=[order["mean"] - order["ci_low"], order["ci_high"] - order["mean"]], capsize=4)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels(order["algorithm"], rotation=25, ha="right")
    ax.grid(axis="y", alpha=0.2)
    _save_dual(fig, out_base)


def plot_security_metrics(security_df: pd.DataFrame, out_base: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    piv = security_df.pivot(index="metric", columns="algorithm", values="value").fillna(0.0)
    x = np.arange(len(piv.index))
    width = 0.22
    for idx, col in enumerate(piv.columns):
        ax.bar(x + (idx - (len(piv.columns) - 1) / 2) * width, piv[col].values, width=width, label=col)
    ax.set_xticks(x)
    ax.set_xticklabels(piv.index, rotation=20, ha="right")
    ax.set_title("Security Metric Comparison")
    ax.set_ylabel("Value")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)
    _save_dual(fig, out_base)


def plot_cipher_histogram(ciphertexts: list[bytes], out_base: Path) -> None:
    data = np.frombuffer(b"".join(ciphertexts), dtype=np.uint8)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hist(data, bins=32, color="#4c78a8", edgecolor="white")
    ax.set_title("Ciphertext Byte Distribution")
    ax.set_xlabel("Byte Value")
    ax.set_ylabel("Frequency")
    ax.grid(axis="y", alpha=0.2)
    _save_dual(fig, out_base)


def plot_plaintext_cipher_scatter(plaintexts: list[bytes], ciphertexts: list[bytes], out_base: Path) -> None:
    p_vals = []
    c_vals = []
    for p, c in zip(plaintexts, ciphertexts):
        n = min(len(p), len(c))
        p_vals.extend(p[:n])
        c_vals.extend(c[:n])

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(p_vals, c_vals, s=6, alpha=0.25, color="#2a9d8f")
    ax.set_title("Plaintext vs Ciphertext Byte Correlation")
    ax.set_xlabel("Plaintext Byte")
    ax.set_ylabel("Ciphertext Byte")
    ax.grid(alpha=0.15)
    _save_dual(fig, out_base)


def plot_ablation(runtime_df: pd.DataFrame, security_df: pd.DataFrame, out_base: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    runtime_subset = runtime_df[runtime_df["algorithm"].isin(["dna_only", "mlwe_only", "dna_pqc_light"])].copy()
    runtime_subset = runtime_subset.sort_values("mean")
    axes[0].bar(runtime_subset["algorithm"], runtime_subset["mean"], color=["#8ecae6", "#ffb703", "#219ebc"])
    axes[0].set_title("Ablation: Runtime (ms/block)")
    axes[0].set_ylabel("ms/block")
    axes[0].grid(axis="y", alpha=0.2)

    sec = security_df[security_df["algorithm"].isin(["dna_only", "mlwe_only", "dna_pqc_light"])].copy()
    sec = sec[sec["metric"].isin(["entropy", "differential_probability", "linear_probability_bias", "avalanche_plaintext"])].copy()
    if not sec.empty:
        piv = sec.pivot(index="metric", columns="algorithm", values="value").fillna(0)
        x = np.arange(len(piv.index))
        width = 0.25
        for idx, col in enumerate(piv.columns):
            axes[1].bar(x + (idx - 1) * width, piv[col].values, width=width, label=col)
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(piv.index, rotation=20, ha="right")
        axes[1].set_title("Ablation: Security Metrics")
        axes[1].legend()
        axes[1].grid(axis="y", alpha=0.2)

    _save_dual(fig, out_base)


def generate_all_static_diagrams(figures_dir: str) -> None:
    ensure_dir(figures_dir)
    create_architecture_diagram(figures_dir)
    create_flowchart_diagram(figures_dir)
