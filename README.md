# Digital Signal Processing and Telecommunications
**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** — 2026 revised digital teaching edition

[English textbook](textbook/Digital_Signal_Processing_and_Telecommunications.pdf) · [Vietnamese textbook](textbook/Xu_ly_tin_hieu_so_va_vien_thong.pdf) · [Interactive laboratory](https://kimphuctran.github.io/digital-signal-processing-telecommunications/) · [Academic website](https://sites.google.com/view/kim-phuc-tran)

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
- 5G-Advanced, IMT-2030, edge intelligence and HCLM.

## Experiments
```bash
python -m pip install -r requirements.txt
python labs/run_all.py
```
16 reproducible figures and numeric checks (seed 2026), 18 solved chapter exercises and an integrated project. All data are synthetic. [Colab notebook](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/DSP_Telecommunications_Lab.ipynb).
Rebuild the PDF sources using XeLaTeX: `python src/build.py` from the repository root, after running the experiments.

## Research continuity
Sampling, estimation and source coding provide the conceptual basis for communication-efficient industrial AI. Modern chapters connect task-relative compression to [TEX-KNOW](https://github.com/kimphuctran/TEX-KNOW), decision protection under uncertainty to [MIPST-KNOW](https://github.com/kimphuctran/MIPST-KNOW), and paired validation, calibration and governed updates to [HCLM](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE). See also [Automatic Control Theory](https://github.com/kimphuctran/automatic-control-theory), [Machine Learning at UBS](https://github.com/kimphuctran/machine-learning-ubs) and [Industrial Automatic Control Devices](https://github.com/kimphuctran/industrial-automatic-control-devices).
