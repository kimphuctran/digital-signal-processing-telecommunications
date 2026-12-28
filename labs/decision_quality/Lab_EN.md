% DSP telemetry: from an industrial sensor to a governed inspection decision
% Practical laboratory — English edition
% 28 December 2026

> **Synthetic simulation only.** This exercise extends the read-only [source at commit 4ccb7fca](https://github.com/kimphuctran/digital-signal-processing-telecommunications/blob/4ccb7fca/labs/link_project.py); Git blob `dd085450009c196191c3b04a4dfc2f742fb02a4f`. It is not a measured industrial or textile experiment. The original script and published textbooks are preserved; this is a separate teaching companion. All limits and costs below are teaching assumptions, not validated operating requirements.

## 1. Learning objectives and laboratory procedure

In 2–3 hours, students should be able to decode a signed ADC word, compute its FFT-based feature, derive a QPSK–OFDM packet duration, distinguish quantization loss from physical-channel loss, compute decision errors and asymmetric cost, and decide whether an update is acceptable under a finite-sample risk gate.

Use the included self-contained notebook in Colab or run `python decision_link_lab.py` from the package directory. The supplied full run comprises eight exploration seeds (101–108), 768 independent records per seed, hence 6,144 common source records per condition; training uses seed 31 (2,000 records), and independent audit uses seed 88001 (4,096 records). The same labels and signals are used for raw, features and alarm within a seed. Use `results/config.json` for the exact parameters.

## 2. Synthetic signal and the common rule

The 160 samples in each record span 10 ms at 16 kHz. A binary **latent synthetic fault label** has probability 0.20. The signal is

$$x[j]=0.35\cos(2\pi 1000j/16000+\phi_1)+a\cos(2\pi 2000j/16000+\phi_2)+\eta[j],$$

where phases are independently uniform, $a=U(0.03,0.17)+0.09Y$ and $\eta\sim N(0,0.04^2)$. The original source quantizes to a signed 12-bit ADC; reconstructed signal values are $q/2048$, where $q$ is a clipped signed integer. The label is not derived by thresholding the measured signal: class overlap is intentional.

The FFT resolution is $16000/160=100$ Hz. The four features are RMS and single-sided amplitudes at FFT bins 10, 20, and 30 (1, 2, and 3 kHz). The common discriminant is the third feature (2 kHz):

$$s=\frac{2}{160}|X[20]|,\qquad d_\tau=\mathbf{1}\{s\ge\tau\}.$$

Decision 1 means request inspection, not proof of a fault. Train the threshold on the original 16-bit feature score using the grid 0.12–0.22 and ordinary classification error; the frozen incumbent is 0.15 and the candidate is 0.17. No classifier, feature extractor or threshold is jointly optimized for a mode. The expected different score locations at nominal precision are raw receiver, feature receiver, or sensor edge for alarm.

![Source signal and FFT. The displayed windows illustrate two synthetic labels, not a population separation.](figures/05_source_fft.png)

## 3. Controlled representation and physical layer

| Mode | Transmitted information | Receiver decision |
|:---|:---|:---|
| Raw | 160 signed ADC words, default 12 bits | Unpack two's complement, reconstruct waveform, extract 2 kHz amplitude, threshold |
| Features | Four unsigned fixed-point values, default 16 bits | Decode third feature, threshold |
| Alarm | One semantic bit in one physical byte | Interpret nonzero alarm byte as inspection |

The alarm cannot support receiver-side re-thresholding or waveform/feature diagnosis. Raw retains the sampled signal, although not the original analog signal. Features retains the four descriptors, not reconstructable waveform. That flexibility is valuable but **not quantified** by this fixed-rule experiment.

All modes use the *unchanged* physical layer: 64-point OFDM, 48 data tones and 4 pilots, QPSK (2 coded bits/data tone), 8-sample cyclic prefix, 500 ksample/s complex baseband, Hamming(7,4), 2-byte sequence field plus CRC-16 (2 bytes). Static normalized multipath $h=[1,0,0,0.35]/\sqrt{1+0.35^2}$, perfect timing and known channel equalization. Complex AWGN has total variance $10^{-\mathrm{SNR}_{dB}/10}$ for unit-energy QPSK tones; the swept quantity is this nominal per-tone SNR, not measured link SNR or $E_b/N_0$. With channel gain variation, post-equalizer SNR differs by tone.

For payload of $P$ bytes:

$$B=8(P+4),\quad B_c=7B/4,\quad L=\left\lceil B_c/96\right\rceil,\quad T_{air}=L\frac{64+8}{500000}\times1000\ \mathrm{ms}.$$

| Mode | Payload bytes | Uncoded frame bits | Coded bits | OFDM symbols | Air time (ms) | Acquisition + air (ms) |
|:---|---:|---:|---:|---:|---:|---:|
| Raw | 240 | 1952 | 3416 | 36 | 5.184 | 15.184 |
| Features | 8 | 96 | 168 | 2 | 0.288 | 10.288 |
| Alarm | 1 | 40 | 70 | 1 | 0.144 | 10.144 |

Raw/feature air-time ratio = 18, raw/alarm = 36. These are configuration-derived durations, not measured end-to-end delays. Preamble, MAC, waiting, retransmissions, computing, serialization outside this framing, clock synchronization and inspection time are excluded. All three default packets fit within the 10 ms acquisition interval under this isolated link.

## 4. Factorial controls and metrics

The link sweep uses SNR = 0, 4, 8, 12, 16, 20 dB and a noiseless reference at default precision. At 12 dB, all three are also exposed to independent Bernoulli packet erasures of probability 0, 1%, 5%, 10%. One uniform draw per source record, reused across modes and loss levels, produces paired and nested injected loss. PHY noise is independent across mode/condition seed streams; the two alarm threshold counterfactuals use identical random numbers. Every invalid CRC or injected erasure forces inspection. No retry or packet imputation is performed. CRC does not guarantee perfect detection; zero undetected errors in the observed nominal sweep is not a zero-risk claim.

The quantization sweep isolates reduced precision on the same initial 12-bit ADC data: re-quantized raw at 4/8/12 bits, four feature words at 4/8/16 bits, and fixed one-bit semantic alarm. For raw, scale is $2^{b-1}$; round, clip to signed range, and encode two's complement. For features, $Q_b(v)=\mathrm{round}[(2^b-1)\,\mathrm{clip}(v,0,1)]/(2^b-1)$. Compare noiseless and 12 dB results, not different recording populations. Changing bits also changes payload/PHY length; the noiseless contrast isolates representation-induced decision changes, while the noisy contrast additionally includes the length effect. Noiseless raw versus features agrees empirically at 12 and 16 bits, respectively, in this dataset; that is not a mathematical equivalence for all inputs.

For each seed report error $=(FN+FP)/n$, FNR $=FN/n_+$, FPR $=FP/n_-$, availability, CRC rejection, post-Hamming BER and EVM. The mean across seeds and sample SD describe Monte Carlo dispersion, not a confidence interval. The paired differences (mode minus features) are computed *within* each seed. Unavailability is the union of CRC rejection and injected loss, not their sum.

## 5. Observed decision-quality results

### Default widths, 12 dB and no extra erasure

| Mode | Error (%) | FNR (%) | FPR (%) | CRC rejection (%) | Illustrative cost/record |
|:---|---:|---:|---:|---:|---:|
| Raw | 11.30 | 32.62 | 5.89 | 4.51 | 0.9767 |
| Features | 8.14 | 33.48 | 1.71 | 0.42 | 0.7062 |
| Alarm | 7.96 | 33.82 | 1.40 | 0.08 | 0.7022 |

At 12 dB the paired error difference raw–features is +3.158 percentage points (seed SD 0.581 pp), alarm–features is −0.179 pp (SD 0.208 pp). Lower alarm error in this setting is not decisive evidence of superior industrial performance. The source's simple task is solved with one score; the long raw frame has more exposure to bit errors, so inspection fallback is invoked more often. Low FNR for raw partly reflects conservative fallback, not better diagnosis. At 16 dB and above every mode has 7.94% mean error; mean FNR is still 33.97%. This is residual source/threshold error, not channel error.

![SNR sweep; mean ± SD across eight seeds.](figures/01_snr.png)

At 8 dB the respective CRC rejection rates are 99.27%, 24.01%, 12.74%. Raw has FNR near zero because almost every record is inspected; FPR reaches 99.45%, so this behavior is not good discrimination. At 0 dB raw and features request inspection on every record. An actual plant may not have enough inspection capacity for this fail-safe policy.

### Controlled injected loss at 12 dB

| Extra erasure | Raw error (%) | Feature error (%) | Alarm error (%) |
|---:|---:|---:|---:|
| 0% | 11.30 | 8.14 | 7.96 |
| 1% | 11.88 | 8.77 | 8.59 |
| 5% | 15.04 | 11.96 | 11.80 |
| 10% | 18.51 | 15.66 | 15.49 |

At 10% injected erasure, the raw unavailable rate is 14.80%, features 11.08% and alarm 10.76%; the actual erasure frequency is a random finite-sample realization. The FNR can *decrease* while total error and inspection burden increase. Under iid erasure, if all missing records are inspected, the theoretical conditional error rates satisfy $FNR_p=(1-p)FNR_0$ and $FPR_p=p+(1-p)FPR_0$; finite counts will vary.

![Injected loss at 12 dB.](figures/02_packet_loss.png)

### Quantization vs frame exposure

| Mode | Bits/value | Air time (ms) | Noiseless error (%) | Error at 12 dB (%) |
|:---|---:|---:|---:|---:|
| Raw | 4 | 1.872 | 8.58 | 9.78 |
| Raw | 8 | 3.456 | 7.96 | 10.16 |
| Raw | 12 | 5.184 | 7.94 | 11.30 |
| Features | 4 | 0.144 | 8.58 | 8.64 |
| Features | 8 | 0.288 | 7.94 | 8.11 |
| Features | 16 | 0.288 | 7.94 | 8.14 |
| Alarm | 1 semantic | 0.144 | 7.94 | 7.96 |

Reducing raw width from 12 to 4 bits changes about 1.94% of pre-link decisions relative to the nominal 16-bit feature decision, while CRC rejection at 12 dB drops from 4.51% to 1.63%. The noisy error decreases even as the noiseless error increases. Therefore, transmission robustness and representation precision must be assessed separately. At 8 versus 16 feature bits, equal air duration is caused by OFDM padding; different numbers of coded bits are protected by CRC, so identical air duration does not imply identical rejection probability.

![Quantization: fixed source, two channel settings. Alarm is a fixed semantic bit, not an ordinary continuous quantizer.](figures/03_quantization.png)

## 6. Illustrative cost and HCLM risk gate

Cost per record, in chosen dimensionless teaching units, is
$$C=10\mathbf{1}\{FN\}+1\mathbf{1}\{FP\}+0.05T_{air}+0.25\mathbf{1}\{\text{unavailable}\}.$$
The last term is an assumed extra fallback-handling cost, beyond the false-positive penalty. A true-positive inspection has no explicit cost in this simplified model. No energy measurement, human labor, or actual industrial currency is implied. Inspect `cost_sensitivity.csv` for FN costs 1/5/10/20 and air costs 0/0.05/0.2 per ms. For instance, at 12 dB and no extra loss with false-negative cost 20 and air cost 0.05, features cost 1.3833 and alarm 1.3858; the default ranking reverses. A lower expected cost alone never bypasses the risk gate.

For governance, freeze a common incumbent reference $A$ (local nominal 16-bit quantized score, threshold 0.15, no link) and a received candidate $B_m$ (threshold 0.17) per mode. This is a conservative teaching comparator, not a claim that the no-link architecture is the actual incumbent. Define
$$H_m=\mathbf{1}\{A=Y,B_m\ne Y\},\qquad R_m=\mathbf{1}\{A\ne Y,B_m=Y\}.$$
Then paired excess error $\Delta_m=\Pr(H_m=1)-\Pr(R_m=1)$, regardless of correlation. For counts $k,n$, one-sided Clopper–Pearson bounds are beta quantiles $U(k,n)=\mathrm{Beta}^{-1}(1-\alpha';k+1,n-k)$ and $L(k,n)=\mathrm{Beta}^{-1}(\alpha';k,n-k+1)$, with the appropriate 0/1 endpoints. Certify the following predeclared *illustrative* limits on a separate synthetic audit:

* $U(H_m)\le 0.05$ (unconditional harmful changes);
* $U(FNR_m)\le 0.25$ using only actual positive labels in the denominator;
* $U(H_m)-L(R_m)\le 0$ (non-increase in overall error).

Use $\alpha'=0.05/9$ for nine simultaneous one-sided bounds, three per mode. Bonferroni requires no independence across modes or between overlapping paired counts. Exact binomial coverage assumes independent records under the fixed synthetic operating model. Bounds do not extend to drift, burst channels, unseen plants, or post-selection tuning. The audit is a pre-specified one-shot teaching test (12 dB, 2% added iid erasure), with the candidate threshold learned on an independent training set; 4,096 synthetic records contain 783 positives. The held-out reference error is 16.38%, and its FNR is 21.58%.

| Mode | Audit error (%) | Harmful / corrected | Harm UCB (%) | FNR point / UCB (%) | Excess UCB (pp) | Gate |
|:---|---:|:---|---:|:---|---:|:---|
| Raw | 12.45 | 288 / 449 | 8.11 | 34.74 / 39.20 | −1.65 | HOLD |
| Features | 9.30 | 170 / 460 | 5.007 | 35.12 / 39.60 | −5.00 | HOLD |
| Alarm | 9.13 | 165 / 462 | 4.87 | 35.25 / 39.73 | −5.18 | HOLD |

The features harm bound is 0.050074, slightly **above** 0.05; do not make a pass/fail decision after rounding. All three pass the overall excess-error criterion but fail the conditional missed-fault criterion. HOLD means do not authorize deployment of this candidate on the basis of this experiment; keep the incumbent as a comparator, investigate/retrain on separate data, seek human review and a fresh audit. This does not certify the incumbent either. Do not retry until passing on the same audit data.

![Nominal airtime/error and audit-bound margin relative to each risk limit. A positive margin fails that limit.](figures/04_tradeoff_audit.png)

## 7. Exercises with worked solutions

### Exercise 1 — OFDM accounting

Derive the raw and alarm airtimes; explain why one semantic alarm bit does not yield 1/1920 of raw airtime. Calculate airtime for four 4-bit features.

**Solution.** Raw: $P=160\times12/8=240$ B, $B=1952$, $B_c=3416$ and $L=36$; 36 × 0.144 = 5.184 ms. Alarm: $P=1$ B, $B=40$, $B_c=70$, $L=1$; 0.144 ms. Header, CRC, Hamming and padding dominate the small packet. Four 4-bit features yield P = 2 bytes, B = 48, coded bits = 84, one symbol, 0.144 ms.

### Exercise 2 — FFT feature and quantizer

Identify the 2 kHz bin and encode signed 4-bit values −8, −1, 0, 7. For feature score 0.17, calculate its 4-bit quantized score; what happens with threshold 0.17?

**Solution.** Bin 20. The two's-complement words are 1000, 1111, 0000, 0111. For the feature, $\mathrm{round}(15\times0.17)=3$, decoded value 0.2; still inspected. For 0.169, rounding also yields 0.2, hence a decision flip is possible even with no PHY noise. Do not mistake raw ADC re-quantization for a fresh high-resolution sensor measurement.

### Exercise 3 — Diagnose a misleading improvement

At 8 dB, raw's FNR is about 0.24%. Why is it a poor system relative to alarm? Derive the FNR/FPR equations for independent erasure.

**Solution.** Nearly all raw frames fail CRC and trigger inspection, so normal records are also flagged (FPR 99.45%). A positive record is missed only if it was missed without the added loss *and* not erased: $(1-p)FNR_0$. A normal record is flagged if erased or if not erased and already flagged, giving $p+(1-p)FPR_0$. Hence error rate and inspection load can increase as FNR decreases.

### Exercise 4 — Cost and threshold

Given 1,000 records with 200 positives, 60 FN, 20 FP, 30 unavailable records, and airtime 0.288 ms, calculate the teaching cost. Explain the effect of replacing FN cost 10 with 20. From the training set only, compute a cost-weighted threshold and propose a new independent audit.

**Solution.** $(10\times60+20+0.25\times30)/1000+0.05\times0.288=0.6419$. With cost 20, the value increases by 0.6 to 1.2419. One may search the original threshold grid by mean $20 FN+FP$ in training (code below), but must not tune using the reserved audit. A new audit seed, fixed operating point and predeclared limits are necessary.

```python
import numpy as np
import link_project_original as base
y, _, f = base.source(np.random.default_rng(31), 2000)
s = base.score(f)
grid = np.arange(12, 23)/100
objective = [np.mean(20*(y & (s<t)) + (~y & (s>=t))) for t in grid]
print(grid[np.argmin(objective)])
```

This prints 0.12 with the supplied grid; it may over-inspect. A plant should include capacity and all inspection costs, not simply choose this threshold.

### Exercise 5 — Paired risk and audit

Using the alarm audit, calculate the point excess-error estimate, and decide whether the candidate can pass if overall risk improves.

**Solution.** $(165-462)/4096=-0.07251$ (−7.25 pp). The simultaneous upper bound is −5.18 pp, but the FNR upper bound is 39.73%, exceeding 25%. The decision remains HOLD. For 0 harmful observations in $n$ iid records, $U=1-(\alpha')^{1/n}$, not zero; sample size and uncertainty matter.

### Exercise 6 — Research design, not research duplication

Propose a real lab extension to measure latency, packet loss and decision cost, without overlapping TEX-KNOW.

**Solution.** Replay timestamped vibration/current waveforms with independently adjudicated fault labels through two SDRs or an equivalent testbed. Record payload length, CRC, timestamps (clock synchronization required), retries and processing time. Use matched windows across modes, true loss and burst correlations, device/day-separated train and test splits, operator capacity and actual costs; declare the risk gate before audit. Use grouped or time-dependent uncertainty methods if records are correlated. The research question is physical transport and ADC/feature precision effects on a fixed decision, not knowledge access, adaptive queries, textile inspection learning systems, or information-sharing optimization. This simulation alone validates none of those real-world claims.

## 8. Interpretation and limitations

Only a synthetic shift in one spectral component is considered; the alarm task has intentionally low-dimensional structure. Perfect channel knowledge, exact synchronization, static multipath and iid erasure are optimistic. Header sequence numbers are local to batches of 128 and there is no reordering or sequence supervision; no security/authentication model is provided. Power consumption, actual radio delay, computational burden, burst losses, sensor drift, multiclass diagnosis and industrial fault prevalence are unmeasured. The simulation demonstrates DSP/communications trade-offs and a bounded decision-audit illustration; it is not evidence that alarm should replace raw telemetry in a real factory.
