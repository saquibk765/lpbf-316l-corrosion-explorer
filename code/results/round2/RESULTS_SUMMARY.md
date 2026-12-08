# Round 2 results: plain-language summary

*Scripts: `round2_within_P12.py` (Part A), `round2_relative_trends.py` (Part B), `round2_mixed_effects.py` (Part B6). All numbers come from the CSVs in this folder (`random_state = 42`).*

## What was tested

Round 1 showed that **absolute** corrosion values don't transfer between labs: leave-one-paper-out R² was below 0 for every target. Round 2 asks two smaller questions that are easier to answer:

- **Part A: inside one lab.** Using only the 77 CorrosionOptiMap (P12) samples, how well do P, v, h and t predict Epit, Ecorr, icorr and corrosion rate?
- **Part B: changes, in a lab the model has never seen.** Remove each lab's offset by centring the results inside each "series" (same lab, same test, only process changes). Then check whether the model can tell which sample in an unseen series corrodes more or less.
- **Part C: icorr.** **log10 icorr is dropped from the cross-lab absolute model.** icorr differs by about 100× between the as-printed brine tests (P12) and the polished-NaCl papers. That difference comes from surface area, surface state and test method, not from the process, so a cross-lab absolute icorr model mostly learns the lab. icorr is kept in Part A and Part B. (The round-1 icorr model files are kept for the record but must not be used in the app.)

---

## Part A: within one lab (P12, 77 rows)

Repeated 5-fold CV, 10 repeats. The two rows with identical settings (P12-013 / P12-038) are always placed in the same fold. Each cell shows R² mean ± sd over the repeats. "Mean" is the predict-the-average baseline.

| Target | Mean baseline | Best model (features) | Best R² | Best MAE |
|---|---|---|---|---|
| Epit (V) | −0.03 | Ridge (raw P, v, h, t) | **0.08 ± 0.02** | 0.098 V |
| Ecorr (V) | −0.04 | Ridge (raw) | **0.05 ± 0.05** | 0.063 V |
| log10 icorr | −0.03 | Random Forest (raw + physics) | **0.18 ± 0.04** | 0.17 decades |
| Corrosion rate (mpy) | −0.03 | Random Forest (raw + physics) | **0.14 ± 0.06** | 7.1 mpy |

Physics descriptors (VED, LED = P/v, SED = P/(v·h), build rate) help a little for icorr and CR, and not at all for Epit or Ecorr. hatch/spot was not used, because spot = 40 µm on every row, so it carries no extra information.

**Learning curve** (`figures/within_P12_learning_curve.png`): with 20 → 60 training rows, icorr and CR R² rise slowly (about 0 → 0.10–0.14). Epit and Ecorr stay flat at or below 0. More data from the same lab would help icorr and CR a little, and Epit and Ecorr hardly at all.

**SHAP** for the best models: Epit and Ecorr are driven mostly by P, then t. icorr and CR are driven mostly by VED, then t and SED/LED.

### Comparison with CorrosionOptiMap (reported R² > 0.89)

Our within-lab R² (0.05–0.18) is far below their reported R² > 0.89. Their models are different (stacking ensembles), so the numbers are not directly comparable. But reading their code (`Main_Code_*.ipynb`) shows the main reason for the gap. **They create two "local mixup" copies of the 77 rows *before* the random 80/20 train/test split.** With Beta(0.1, 0.1), most mixed rows are almost copies of a real sample, so the test set contains near-duplicates of training rows.

Putting our own models through their protocol shows the effect (`within_P12_mixup_protocol_check.csv`, single 80/20 split):

| Target | Model | R², no mixup | R², their protocol (mixup, then split) |
|---|---|---|---|
| Epit | Random Forest | 0.21 | **0.57** |
| Ecorr | Random Forest | −0.02 | **0.53** |
| log10 icorr | Random Forest | 0.16 | **0.83** |
| CR (mpy) | Random Forest | 0.13 | **0.81** |

The same data and model gain +0.35 to +0.68 in R² from the protocol alone. Their high R² mostly measures interpolation between near-copies, not prediction for new process settings. Experimental scatter also limits what any model can do: the one repeated setting (P12-013 vs P12-038) differs by 0.17 V in Epit (the P12 sd is 0.13 V) and by 2.5 vs 15.3 mpy in CR. That is only one pair, so treat it as a hint.

---

## Part B: within-series trends, unseen series

Leave-one-series-out CV. The target is Δy = y − series mean. "Direction accuracy" is the share of sample pairs inside the held-out series that the model puts in the right order (0.5 = coin flip). "Unweighted" counts each series equally. "Weighted" weights by series size, so P12 (77 rows) dominates it. The p-value comes from a permutation test: measured values are shuffled inside each series 2000 times.

| Target | Best model (features) | Series | Dir. acc. unweighted | Dir. acc. weighted | Spearman ρ (unw.) | Series > 0.5 | p (perm.) |
|---|---|---|---|---|---|---|---|
| ΔEpit | GPR (Δx) | 8 | **0.66** | 0.56 | 0.43 | 5/8 | **0.008** |
| ΔEcorr | Random Forest (log-ratio) | 9 | **0.66** | 0.64 | 0.36 | 7/9 | **0.013** |
| Δlog10 icorr | Ridge (Δx) | 6 | 0.55 | 0.60 | 0.14 | 4/6 | 0.26 (n.s.) |

**Without P12:** ΔEpit 0.67 (p = 0.014), ΔEcorr 0.62 (p = 0.058), Δlog icorr 0.54 (n.s.). **With P07 added:** ΔEpit 0.64, Δlog icorr up to 0.61 at best (log-ratio Ridge), but icorr is still inconsistent across series.

Pooled R² on Δy stays near 0 (best 0.08). The models get the **order** right more often than chance, but not the **size** of the change. Scaling the target (z-scores) did not help. Two caveats:
- Each "best" model was picked from 8 model × feature combinations by direction accuracy, so the p-values are somewhat optimistic.
- The Epit GPR trained on the literature series predicts a flat line for P12, so its Epit ranking skill comes from the literature series (strong on P04, P05 and P08; wrong on P11).

**ΔEpit vs relative VED** (`figures/relative_pdp_dEpit_vs_logVED.png`): the model's average curve is nearly flat. In several literature series (P04-BD, P05, P06), the **lowest-VED sample has the lowest Epit**, by −0.27 to −0.35 V. That fits lack-of-fusion porosity, but the effect isn't consistent enough for the model to learn it as a general rule.

### Part B6: mixed-effects slopes (random intercept per series)

These are the average trends across labs. The full table, with and without test conditions, is in `mixed_effects_coefficients.csv`.

| Target | Effect | Slope [95 % CI] | Note |
|---|---|---|---|
| Epit | +50 W laser power, **without P12** | **+50 mV** [+6, +95] (p = 0.03) | v and VED slopes are not significant |
| Epit | +10 J/mm³ VED, all series | −1 mV [−9, +7] | no average VED trend |
| Ecorr | +10 J/mm³ VED, all series | **+4.9 mV** [+1.5, +8.3] (p = 0.005) | disappears without P12, so it is a P12 effect |
| log icorr | +10 J/mm³ VED, all series | **−0.024 decades** [−0.036, −0.013] (p < 0.001) | mainly P12; without P12 the curve is significantly curved (an optimum VED) |

---

## What it means

- **Absolute values don't transfer between labs, and that is now explained, not just observed.** The lab offset (surface, electrolyte, scan rate, cleaning step) is larger than any process effect.
- **Even inside one lab, process parameters explain only 5–18 % of the variation** in P12 under honest CV. Experimental scatter is about as large as the process effect.
- **CorrosionOptiMap's R² > 0.89 is mostly a result of their protocol.** Mixup before the split puts near-copies into the test set. Their pipeline applied to our models raises R² from about 0.1–0.2 to 0.5–0.8. This is a strong, citable point for the report, but word it carefully and factually, since it's based on their public code.
- **Direction is more transferable than size.** In unseen series, the models order Epit and Ecorr correctly about 66 % of the time (above chance, p ≈ 0.01), but can't predict how big the change will be.
- **icorr changes are not predictable across labs** (p = 0.26). icorr depends too much on surface preparation and test details.
- **Laser power is the most consistent lever for Epit.** Without P12, +50 W gives about +50 mV, matching the P04 and P05 trends. A low VED within a series often comes with low Epit, which fits lack-of-fusion porosity.
- **P12 behaves differently from the polished-sample papers.** It drives the Ecorr and icorr VED slopes, and the literature-trained Epit model can't rank its samples.
- **For the report:** the honest conclusion is that *process → corrosion* models from literature data can give qualitative direction, but not reliable numbers, unless test conditions are standardised. That is a useful finding.

---

## Which model to use in the app

| User question | Model file (`models/saved/round2/`) | What to show |
|---|---|---|
| "What absolute Epit / Ecorr / icorr / CR will I get **in P12-like conditions** (EOS M100, as-printed, simulated brine, 2 mV/s)?" | `P12__Epit_V_SCE.joblib`, `P12__Ecorr_V_SCE.joblib`, `P12__log10_icorr.joblib`, `P12__CR_mpy.joblib` (Part A) | prediction + a clear note that CV R² is only 0.05–0.18; for uncertainty, use GPR or the CV MAE as the error bar; warn outside `train_ranges` |
| "**How will my result change** if I change P or v from my baseline?" | `relative__Epit_V_SCE.joblib`, `relative__Ecorr_V_SCE.joblib` (Part B) | predicted direction (up/down) with "≈ 66 % direction accuracy in unseen labs"; centre the user's baseline and new setting as one series (see the `centring` entry in the file) |
| Δ icorr | `relative__log10_icorr.joblib` exists but **should not be offered**: no better than chance | — |
| Absolute icorr across labs | round-1 `log10_icorr__*.joblib`: **do not use** (Part C) | — |

## Output files
- Part A: `within_P12_metrics.csv` (mean ± sd), `within_P12_metrics_per_repeat.csv`, `within_P12_best_models.csv`, `within_P12_learning_curve.csv`, `within_P12_shap_importance_<target>.csv`, `within_P12_mixup_protocol_check.csv`, `figures/within_P12_*.png`
- Part B: `relative_metrics.csv` (all scenarios, target and feature variants), `relative_per_series.csv`, `relative_best_models.csv`, `relative_permutation_test.csv`, `mixed_effects_coefficients.csv`, `figures/relative_*.png`
