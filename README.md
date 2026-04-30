# DNA-PQC-Light Reproducible Artifact

This project implements and evaluates the DNA-PQC-Light framework from the paper in this workspace.

## What this artifact includes

- DNA-PQC-Light encryption and decryption pipeline for 128-bit blocks
- Kyber-style MLWE key encapsulation abstraction:
  - Preferred: OQS-backed KEM if available
  - Fallback: educational MLWE-style deterministic KEM (clearly labeled)
- Reproducible experiment runner with deterministic seeds
- Unit and integration tests
- Figures (PNG and SVG), raw data (CSV/JSON), tables (CSV/Markdown), and final report (Markdown)

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

Run all experiments, plots, tables, and report:

```powershell
dnapqc run-all --config configs/default.yaml
```

Run tests:

```powershell
pytest
```

## Output locations

- Raw experiment data: `data/raw/`
- Figures: `results/figures/`
- Tables: `results/tables/`
- Logs: `results/logs/`
- Final report: `report/final_report.md`

## Important honesty note

This artifact does not hardcode paper-reported benchmark values. All metrics are computed from executed code and labeled as measured, estimated, or unverified.
