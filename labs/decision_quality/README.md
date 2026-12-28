# DSP telemetry decision-quality lab / Lab chất lượng quyết định qua truyền thông DSP

**Synthetic educational simulation / Mô phỏng giáo dục, không phải dữ liệu thực.**  
Source: [link_project.py at commit 4ccb7fca](https://github.com/kimphuctran/digital-signal-processing-telecommunications/blob/4ccb7fca/labs/link_project.py), as requested for 28 December 2026. The read-only snapshot `link_project_original.py` has Git blob SHA `dd085450009c196191c3b04a4dfc2f742fb02a4f`. The source snapshot remains unchanged; the extension is published separately.

## Start here / Bắt đầu

* **Colab**: [Open the self-contained notebook in Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/DSP_Decision_Quality_EN_VI.ipynb) and Run all. It contains both source modules and needs no repository access; the default run reproduces the full simulated experiment.
* **Local Python**: open this folder, install dependencies, and run:
  ```bash
  python -m pip install -r requirements.txt
  python link_project_original.py
  python decision_link_lab.py
  ```
  Quick check: `python decision_link_lab.py --seeds 2 --records 128 --audit-records 256 --outdir quick_check`. Do not interpret that small audit as a replacement for the supplied full run.
* **Teaching material**: read `Lab_EN.md` or `Lab_VI.md` (including worked solutions); `Lab_EN.html` and `Lab_VI.html` are illustrated online editions.
* **Results**: `results/config.json` records fixed seeds, assumptions, thresholds and library versions. `per_seed.csv` contains counts and rates; `aggregate.csv` contains mean and seed SD, not confidence intervals. `paired_nominal.csv` compares the same records across modes. `cost_sensitivity.csv` varies hypothetical unit prices. `audit_raw.csv` and `audit_bounds.csv` are from the independent synthetic audit. `original_baseline.txt` is the output of the unchanged original script.
* **Figures**: five PNGs, generated from the Python run; no real measurements.

## File semantics / Ý nghĩa dữ liệu

`error` = (FN+FP)/n; `fnr` = FN/positives; `fpr` = FP/negatives. Decision 1 means request inspection; every CRC rejection or injected erasure forces inspection. `harmful` and `corrected` compare the candidate policy after transmission to a common incumbent reference (16-bit local feature score, threshold 0.15, no link). `old_link_harmful`, `old_link_corrected`, `joint_both_correct`, `joint_both_wrong` instead compare old and new thresholds within each mode over its link. `quantized_error` and `quantization_disagree` are measured before the link; `channel_policy_disagree` is measured after rejection/erasure fallback. `crc_loss` and `extra_erasure` can overlap; `unavailable` is their union. `ber` is the post-Hamming BER on the uncoded frame, including overhead, before CRC filtering. `expected_exact_goodput_kbps` is original exact payload goodput multiplied by (1 - injected loss probability); it is an expectation adjustment, not measured application throughput. `latency_lower_ms` is signal acquisition plus air time ONLY.

**Research boundary / Ranh giới nghiên cứu:** this is a teaching experiment in physical-layer coding, packet duration, quantization and decision risk. It contains no textile dataset, ontology, agent-based adaptive access/query, learning architecture comparison, or TEX-KNOW claims. The HCLM gate is an illustrative one-shot statistical rule, not a complete implementation or validation of HCLM.

## Reproduction

The original function `source` is unchanged. The extension adds bit unpacking and feature extraction after decoding, a common decision rule, quantization sweeps and controlled iid packet erasure. It invokes the original PHY in bounded batches (128 rows, sequence numbers local to batches). A noiseless round-trip assertion covers every mode and bit depth, and the per-record paired error identity is tested. For audit, nominal operating point is 12 dB and 2% independent extra loss, not an operating point selected on audit results. No retraining on audit records. All supplied data are synthetic.

The script/tested environment does not simulate MAC contention, radio calibration, measured packet delay, hardware energy, or industrial production fault behavior. Known channel, perfect timing, static multipath, normalized noise level and independent draws are instructional assumptions.
