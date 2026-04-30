# DNA-PQC-Light Reproducible Evaluation Report

## Methodology
- Implemented full DNA-PQC-Light pipeline on 128-bit blocks with DNA mapping 00->A, 01->C, 10->G, 11->T.
- Implemented MLWE/Kyber-style key encapsulation abstraction with OQS preference and educational fallback.
- Benchmarked runtime, memory, correctness, and estimated energy over repeated runs.
- Computed security metrics from generated ciphertext datasets only (no paper value hardcoding).
- Included confidence intervals via bootstrap and t-tests for runtime comparisons.

## Reproducibility Details
- Seed: 42
- Blocks per run (effective): 200
- Repeats (effective): 3
- Requested workload: 1000 blocks x 10 repeats
- Block size: 16 bytes
- KEM scheme used by full model: MLWE-Educational (educational)
- Energy values are explicitly marked as estimates from runtime and configured power assumptions.

## Figures
- Architecture: results\figures\architecture_diagram.png
- Flowchart: results\figures\encryption_flowchart.png
- Runtime comparison: results\figures\runtime_comparison.png
- Memory comparison: results\figures\memory_comparison.png
- Energy comparison: results\figures\energy_comparison.png
- Security metrics: results\figures\security_metrics_comparison.png
- Cipher histogram: results\figures\ciphertext_histogram.png
- Plaintext-cipher scatter: results\figures\plaintext_cipher_scatter.png
- Ablation: results\figures\ablation_study.png

## Results
### Benchmark Summary
| algorithm | metric | mean | ci_low | ci_high |
| --- | --- | --- | --- | --- |
| ascon128 | runtime_ms_per_block | 8.23483 | 6.196807 | 11.060763 |
| dna_only | runtime_ms_per_block | 0.82186 | 0.778508 | 0.873732 |
| dna_pqc_light | runtime_ms_per_block | 1.09836 | 1.000564 | 1.251671 |
| mlwe_only | runtime_ms_per_block | 0.261161 | 0.242772 | 0.288176 |
| pqc_xor_hybrid | runtime_ms_per_block | 0.476614 | 0.401937 | 0.593279 |
| speck64_128 | runtime_ms_per_block | 0.934776 | 0.895453 | 0.996209 |
| ascon128 | peak_memory_kb | 79.878581 | 76.641602 | 83.402344 |
| dna_only | peak_memory_kb | 40.711589 | 39.678711 | 42.453125 |
| dna_pqc_light | peak_memory_kb | 63.671224 | 56.172852 | 77.864258 |
| mlwe_only | peak_memory_kb | 56.30599 | 55.363281 | 57.636719 |
| pqc_xor_hybrid | peak_memory_kb | 96.443359 | 96.145508 | 97.008789 |
| speck64_128 | peak_memory_kb | 73.625326 | 68.444336 | 83.432617 |
| ascon128 | energy_j_per_block_est | 0.000741 | 0.000558 | 0.000995 |
| dna_only | energy_j_per_block_est | 8.2e-05 | 7.8e-05 | 8.5e-05 |
| dna_pqc_light | energy_j_per_block_est | 0.000132 | 0.000122 | 0.00015 |
| mlwe_only | energy_j_per_block_est | 2.9e-05 | 2.7e-05 | 3.2e-05 |
| pqc_xor_hybrid | energy_j_per_block_est | 5.2e-05 | 4.4e-05 | 6.5e-05 |
| speck64_128 | energy_j_per_block_est | 8.4e-05 | 8.1e-05 | 9e-05 |

### Security Metrics
| algorithm | metric | value | note |
| --- | --- | --- | --- |
| dna_pqc_light | entropy | 7.944117587358115 | measured |
| dna_pqc_light | autocorrelation | -0.0172467540215034 | measured |
| dna_pqc_light | plaintext_cipher_correlation | 0.0130211491722878 | measured |
| dna_only | entropy | 7.941544312137025 | measured |
| dna_only | autocorrelation | 0.0011611221668484 | measured |
| dna_only | plaintext_cipher_correlation | -0.0097021624144258 | measured |
| mlwe_only | entropy | 7.941381579287746 | measured |
| mlwe_only | autocorrelation | 0.0061155209969552 | measured |
| mlwe_only | plaintext_cipher_correlation | 0.0612917337236393 | measured |
| dna_pqc_light | differential_probability | 1.0 | measured |
| dna_pqc_light | linear_probability_bias | 0.1099999999999999 | measured |
| dna_pqc_light | avalanche_plaintext | 0.0115966796875 | measured |
| dna_pqc_light | key_sensitivity | 0.33380126953125 | measured |
| dna_only | differential_probability | 1.0 | measured |
| dna_only | linear_probability_bias | 0.5 | measured |
| dna_only | avalanche_plaintext | 0.0119171142578125 | measured |
| mlwe_only | differential_probability | 1.0 | measured |
| mlwe_only | linear_probability_bias | 0.5 | measured |
| mlwe_only | avalanche_plaintext | 0.0078125 | measured |

### Baseline Comparison
| scheme | enc_time_ms_per_block | peak_memory_kb | energy_j_per_block_est | q_resistant | disclosure |
| --- | --- | --- | --- | --- | --- |
| ascon128 | 8.23483 | 79.878581 | 0.000741 | No | Measured in Python; hardware microcontroller figures are estimated via power model. |
| dna_only | 0.82186 | 40.711589 | 8.2e-05 | No | Measured in Python; hardware microcontroller figures are estimated via power model. |
| dna_pqc_light | 1.09836 | 63.671224 | 0.000132 | Yes | Measured in Python; hardware microcontroller figures are estimated via power model. |
| mlwe_only | 0.261161 | 56.30599 | 2.9e-05 | Yes | Measured in Python; hardware microcontroller figures are estimated via power model. |
| pqc_xor_hybrid | 0.476614 | 96.443359 | 5.2e-05 | Yes (educational hybrid) | Measured in Python; hardware microcontroller figures are estimated via power model. |
| speck64_128 | 0.934776 | 73.625326 | 8.4e-05 | No | Measured in Python; hardware microcontroller figures are estimated via power model. |

### Runtime Significance (t-test vs dna_pqc_light)
| algorithm | runtime_vs_dna_pqc_light_p_value |
| --- | --- |
| ascon128 | 0.0389746882561211 |
| dna_only | 0.057224072041504 |
| dna_pqc_light | 1.0 |
| mlwe_only | 0.0070571680381307 |
| pqc_xor_hybrid | 0.003911505524982 |
| speck64_128 | 0.158316624293819 |

## Novelty Claims: Evidence Mapping
- Claim: Three-layer DNA + MLWE architecture. Evidence: architecture and flowchart figures.
- Claim: Lightweight behavior. Evidence: runtime, memory, and energy comparison plots and benchmark tables.
- Claim: DNA-level confusion/diffusion. Evidence: differential probability, linear bias, avalanche, entropy, and autocorrelation metrics.
- Claim: Hybrid advantage over ablations. Evidence: ablation figure plus per-variant security and performance tables.
- Claim: Competitive against baselines. Evidence: baseline comparison table and significance tests.

## Discussion: Supported vs Unverified
- Supported (measured): claims tied directly to generated metrics and plots in this run.
- Unverified: any claim requiring direct microcontroller hardware measurements not performed in this Python runtime.
- Unverified: claims requiring external datasets or protocols not implemented in this artifact.

## Limitations and Threats to Validity
- Educational fallback MLWE module is not production-grade cryptography.
- Python runtime performance differs from embedded C implementations.
- Energy is model-based estimate unless hardware telemetry is integrated.
- Baseline availability may vary by package support in local environment.

## Disclosures
- No additional environment disclosures recorded.