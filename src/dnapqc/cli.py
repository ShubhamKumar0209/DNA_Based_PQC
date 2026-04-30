from __future__ import annotations

import argparse
from pathlib import Path

from .config import DEFAULT_CONFIG_PATH, load_config
from .experiments import run_full_experiment
from .pipeline import DnaPqcLightCipher
from .reporting import build_final_report
from .utils import stable_hash


def _cmd_run_experiments(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    artifacts = run_full_experiment(cfg)
    print("Experiment run complete.")
    print(f"Benchmark rows: {artifacts.benchmark_rows_path}")
    print(f"Benchmark summary: {artifacts.benchmark_summary_path}")
    print(f"Security metrics: {artifacts.security_metrics_path}")
    print(f"Baseline comparison: {artifacts.baseline_comparison_path}")
    print(f"Significance table: {artifacts.significance_path}")


def _cmd_build_report(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    report_path = build_final_report(cfg)
    print(f"Report generated: {report_path}")


def _cmd_run_all(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    run_full_experiment(cfg)
    report_path = build_final_report(cfg)
    print("Run-all completed.")
    print(f"Final report: {report_path}")


def _cmd_roundtrip_check(args: argparse.Namespace) -> None:
    cipher = DnaPqcLightCipher(seed=args.seed, prefer_oqs=True, variant=args.variant)
    plaintext = bytes.fromhex(args.plaintext_hex)
    fixed_key = stable_hash(b"cli-roundtrip", digest_size=16)

    if args.variant == "full":
        packet = cipher.encrypt_block(plaintext, fixed_session_key=fixed_key)
        recovered = cipher.decrypt_block(packet, fixed_session_key=fixed_key)
    elif args.variant == "mlwe_only":
        packet = cipher.encrypt_block(plaintext, fixed_session_key=fixed_key)
        recovered = cipher.decrypt_block(packet, fixed_session_key=fixed_key)
    else:
        packet = cipher.encrypt_block(plaintext)
        recovered = cipher.decrypt_block(packet)

    print(f"Ciphertext: {packet.ciphertext.hex()}")
    print(f"Recovered : {recovered.hex()}")
    print(f"Round-trip success: {recovered == plaintext}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DNA-PQC-Light reproducible artifact CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run-experiments", help="Run full experiment pipeline and generate data/tables/figures")
    p_run.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to YAML config")
    p_run.set_defaults(func=_cmd_run_experiments)

    p_report = sub.add_parser("build-report", help="Build Markdown report from generated artifacts")
    p_report.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to YAML config")
    p_report.set_defaults(func=_cmd_build_report)

    p_all = sub.add_parser("run-all", help="Run experiments and build report")
    p_all.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to YAML config")
    p_all.set_defaults(func=_cmd_run_all)

    p_rt = sub.add_parser("roundtrip-check", help="Quick correctness check for one block")
    p_rt.add_argument("--variant", default="full", choices=["full", "dna_only", "mlwe_only"], help="Cipher variant")
    p_rt.add_argument("--seed", type=int, default=42, help="Seed")
    p_rt.add_argument(
        "--plaintext-hex",
        default="00112233445566778899aabbccddeeff",
        help="16-byte plaintext hex",
    )
    p_rt.set_defaults(func=_cmd_roundtrip_check)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
