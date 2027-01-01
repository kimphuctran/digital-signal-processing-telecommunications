# Digital Signal Processing and Telecommunications
**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** — 2026 revised digital teaching edition

[English textbook](textbook/Digital_Signal_Processing_and_Telecommunications.pdf) · [Vietnamese textbook](textbook/Xu_ly_tin_hieu_so_va_vien_thong.pdf) · [Interactive laboratory](https://kimphuctran.github.io/digital-signal-processing-telecommunications/) · [Academic website](https://sites.google.com/view/kim-phuc-tran)

## Chapters 19–24 · Fourier mixing and HCLM

Which signals disappear when a Transformer keeps only the real part of a two-dimensional Fourier transform? Move a pulse, inspect the coefficients, then test how far a learning step can go before it exceeds the risk limit.

[Open the interactive lab](https://kimphuctran.github.io/digital-signal-processing-telecommunications/research.html?lang=en) · [Run in Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/Fourier_HCLM.ipynb) · [ATRAF / FATRAF (2022)](https://doi.org/10.1016/j.compind.2022.103692) · [HCLM v4 (2026)](https://arxiv.org/abs/2605.22940v4)

The simplified experiment uses synthetic data. It illustrates the architecture and does not reproduce the performance reported in the paper.

## Capstone companion · DSP telemetry and decision quality

The new bilingual teaching practical extends the original QPSK–OFDM sensor-link exercise (commit `4ccb7fca`). It compares raw samples, features and alarms on matched synthetic data, evaluates SNR, quantization, packet loss and asymmetric costs, and adds a separate illustrative HCLM risk audit. Eight exploration seeds (6,144 records per condition) and an independent 4,096-record audit are included, with five figures and six worked exercises. The physical layer and the existing 24-chapter textbooks are preserved.

[English practical](https://kimphuctran.github.io/digital-signal-processing-telecommunications/labs/decision_quality/Lab_EN.html) · [Vietnamese practical](https://kimphuctran.github.io/digital-signal-processing-telecommunications/labs/decision_quality/Lab_VI.html) · [Run in Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/DSP_Decision_Quality_EN_VI.ipynb) · [Python, CSV results and figures](labs/decision_quality/)

All source data, link behavior and audit results are simulated; airtimes are configuration-derived, not measured industrial latency. Costs and risk limits are illustrative teaching assumptions.

## Teaching and publication

I taught this course from 2009 to 2012 and developed and completed the textbook between 2013 and 2018. In 2026, I revised the text, updated the references and published the digital edition.

## Courses taught in Vietnam

From 2009 to 2018, I taught the following courses at Phan Chau Trinh University (PCT) and Dong A University (UDA).

- [Engineering Mathematics](https://github.com/kimphuctran/engineering-mathematics)
- [Circuit Theory](https://github.com/kimphuctran/automatic-control-theory/tree/master/circuit-theory)
- [Automatic Control Theory](https://github.com/kimphuctran/automatic-control-theory)
- [Industrial Automatic Control Devices](https://github.com/kimphuctran/industrial-automatic-control-devices)
- [Digital Signal Processing and Telecommunications (including information theory)](https://github.com/kimphuctran/digital-signal-processing-telecommunications)

## Course structure
- Discrete-time signals, sampling, PCM, convolution, Z transform, DFT/FFT, filters and stochastic processes.
- Shannon entropy, source and channel coding, mutual information, capacity and modulation.
- Synchronization, equalization, OFDM, MIMO and adaptive channel estimation.
- 5G-Advanced, IMT-2030 and edge intelligence.
- STFT and Haar wavelets, two-dimensional Fourier mixing, industrial anomaly detection and federated estimation.
- Shannon information, an observable log-determinant proxy, constrained learning steps and paired risk audits.
- A capstone comparing raw samples, features and alarms over the same coded QPSK–OFDM sensor link.

## Experiments
```bash
python -m pip install -r requirements.txt
python labs/run_all.py
python labs/research.py
python labs/link_project.py
python labs/decision_quality/decision_link_lab.py --outdir labs/decision_quality
```

The 24 chapters include worked examples and exercises. The first two scripts generate 20 figures and save numerical checks in [results.json](results.json) and [research_results.json](research_results.json). The third prints airtime, error counts and newly missed events. All data are synthetic. [Foundations notebook](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/DSP_Telecommunications_Lab.ipynb).

## Build the two books

This independent teaching edition uses the Springer Nature monograph LaTeX class. Obtain the unmodified `SNmono.cls` from the [official template](https://www.overleaf.com/latex/templates/template-for-springer-nature-monographs/jkmjvjrkqrpb) and place it in `src/` or your TeX search path. The class is not redistributed here. Install XeLaTeX with the packages listed in `src/monograph.tex` and the Liberation Serif, Sans and Mono fonts. From the repository root run `python src/build.py` with Python 3.11 or later. Each book takes three passes. Use `python src/build.py --source-only` to regenerate the two main TeX files without compiling. Edit the chapter tables and files in `src/extensions/` before rebuilding.

## Project history

During 2016–2023, my work on industrial signals gave me new ways to teach the sampling and estimation ideas in my 2009–2012 course. In the lab accompanying the 2026 digital edition, I invite students to move a pulse and see which information survives a Fourier transform when they keep only the real part.

— Kim Phuc Tran

## Research continuity
Sampling, estimation and source coding provide the conceptual basis for communication-efficient industrial AI. Modern chapters connect task-relative compression to [TEX-KNOW](https://github.com/kimphuctran/TEX-KNOW), decision protection under uncertainty to [MIPST-KNOW](https://github.com/kimphuctran/MIPST-KNOW), and paired validation, calibration and governed updates to [HCLM](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE). See also [Automatic Control Theory](https://github.com/kimphuctran/automatic-control-theory), [Machine Learning at UBS](https://github.com/kimphuctran/machine-learning-ubs) and [Industrial Automatic Control Devices](https://github.com/kimphuctran/industrial-automatic-control-devices).
