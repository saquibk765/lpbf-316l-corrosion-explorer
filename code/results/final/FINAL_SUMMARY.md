# Final models: plain-language summary (Task 03, Part 0)

> **Status:** Part 0 is finished. With the model fixed in advance, ΔEcorr is no longer better than chance (p = 0.13). **User decision (2026-11-24): option A.** ΔEpit is the main Compare result; ΔEcorr is shown as "Exploratory".

## 1. Fixed-model check (no picking the best afterwards)

In round 2, the Part B model was chosen *after* seeing the results (the best of 8 options), which makes the p-values look better than they are. Here **one model was chosen in advance (GPR with Δx features)** and the same leave-one-series-out test was re-run. Random Forest (Δx) was run as a second fixed choice. Permutation test: 2000 shuffles. Direction accuracy 0.5 = coin flip.

| Target | Scenario | GPR (fixed) direction acc. (unweighted / weighted) | Spearman ρ | p | Series > 0.5 | RF (Δx) acc. | RF p |
|---|---|---|---|---|---|---|---|
| **ΔEpit** | all series | **0.66** / 0.56 | 0.43 | **0.008** | 5/8 | 0.62 | 0.050 |
| ΔEpit | without P12 | 0.67 / 0.63 | 0.43 | **0.019** | 5/7 | 0.65 | 0.030 |
| **ΔEcorr** | all series | **0.58** / 0.55 | 0.22 | **0.129 (n.s.)** | 5/9 | 0.62 | 0.041 |
| ΔEcorr | without P12 | 0.53 / 0.55 | 0.04 | 0.370 (n.s.) | 3/8 | 0.61 | 0.099 |
| Δlog icorr | all series | 0.42 / 0.54 | −0.23 | 0.874 (n.s.) | 3/6 | 0.52 | 0.380 |

What this means:
- **ΔEpit passes.** The claim "the model gets the direction right about **66 %** of the time in unseen labs" holds with a model fixed in advance.
- **ΔEcorr fails with GPR.** The round-2 figure (66 %) came partly from picking the best option. Random Forest gets 62 % (p = 0.041), but choosing it *now* because it passes would bring back the same selection bias. The honest reading is that **the ΔEcorr direction signal is weak and depends on the model choice.**
- **Δlog icorr is not predictable** (confirmed).

## 2. Are the GPR error bars trustworthy? (calibration)

Out-of-fold predictions: P12 models from the 10×5-fold CV (770 predictions each); Δ models from leave-one-series-out. Ideal coverage: 68 % inside ±1σ and 95 % inside ±2σ.

| Model file | inside ±1σ | inside ±2σ | sigma_scale |
|---|---|---|---|
| abs_P12__Epit | 0.60 | 0.91 | 1.0 |
| abs_P12__Ecorr | 0.62 | 0.91 | 1.0 |
| abs_P12__log10_icorr | 0.64 | 0.93 | 1.0 |
| abs_P12__CR_mpy | 0.68 | 0.88 | 1.0 |
| rel__dEpit | 0.75 | 0.96 | 1.0 |
| rel__dEcorr | 0.58 | **0.74** | 1.0 |

All ±1σ coverages are at or above 55 %, so no correction was needed (`sigma_scale = 1.0`). The absolute P12 bands are slightly too narrow (60–68 % instead of 68 %), which is acceptable. The ΔEcorr band misses large changes: only 74 % fall inside ±2σ. Plot: `figures/gpr_calibration.png`.

## 3. Final model files (`models/saved/final/`)

| File | What it answers | Inside the file |
|---|---|---|
| `abs_P12__Epit.joblib` | absolute Epit, P12-like conditions | `model` = Ridge (raw), best CV R² 0.08; `gpr` = GPR (raw + physics) for mean ± σ |
| `abs_P12__Ecorr.joblib` | absolute Ecorr | Ridge (raw) + GPR |
| `abs_P12__log10_icorr.joblib` | absolute log icorr | RF (raw + physics), R² 0.18 + GPR |
| `abs_P12__CR_mpy.joblib` | corrosion rate (mpy) | RF (raw + physics), R² 0.14 + GPR |
| `rel__dEpit.joblib` | Epit change between two settings | fixed GPR (Δx), 66 % direction accuracy, p = 0.008 |
| `rel__dEcorr.joblib` | Ecorr change between two settings | fixed GPR (Δx), 58 %, **not significant (pending decision)** |

Each file is a dict with `model`, `features`, `target`, `train_ranges`, `cv_mae`, `cv_r2`, `n_train` and `notes`, plus `gpr`, `gpr_features` and `sigma_scale` (absolute files) or `centring` and the direction metrics (relative files). Every model is refitted on all of its rows; the CV numbers come from the earlier cross-validation. No cross-lab absolute icorr model and no Δlog icorr model are included.

## 4. Story figure

`figures/summary_story.png`. **Suggested caption:** *"Random-split scores (dark) look strong, but collapse when whole papers are held out (hatched). Even inside one lab, honest CV explains < 20 % of the variation (grey). The CorrosionOptiMap-style mixup-then-split protocol inflates R² again (dotted). What does transfer to unseen labs is the direction of the Epit change (right)."*

## 5. Headline findings for the report

1. **Absolute corrosion values do not transfer between labs.** Leave-one-paper-out R² is below 0 for every target, while random CV reaches 0.67–0.85. The lab offset (surface, electrolyte, scan rate, cleaning) is larger than any process effect.
2. **Even within one lab, process parameters explain only 5–18 %** of the variation in Epit, Ecorr, icorr and CR (P12, honest grouped CV). Repeat-sample scatter is about as large as the process effect.
3. **Augmenting the data before the split inflates R²** from about 0.1–0.2 to 0.5–0.8 on the same data. That accounts for most of the gap to the published R² > 0.89.
4. **The direction of the Epit change does transfer:** about 66 % correct pairwise ordering in unseen labs (p = 0.008, model fixed in advance). Ecorr and icorr changes do not transfer reliably.
5. **Laser power is the most consistent lever for Epit:** about +50 mV per +50 W across the literature series (95 % CI +6 to +95 mV). Within several series, the lowest-VED sample has the lowest Epit, which fits lack-of-fusion porosity.

## Decision on ΔEcorr in the app (chosen: A)

- **A. Epit only (recommended):** the Compare tab shows ΔEpit with its 66 % confidence. ΔEcorr is either left out or shown under an "Exploratory: not better than chance" label.
- **B. Whole Compare tab marked "Exploratory".**
- **C. Use Random Forest for ΔEcorr.** Not recommended, because choosing the model after seeing that it passes brings back the selection bias.
