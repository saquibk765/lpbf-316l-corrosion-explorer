# LPBF 316L Corrosion Explorer (Streamlit app)

## Run
From the project root (`D:\Corrosion Term Project`):
```
code\.venv\Scripts\streamlit run code\app\app.py
```
The browser opens at http://localhost:8501. The app **only loads** the saved models in `code\models\saved\final\`; it never trains. If those files are missing, run `code\models\final_models.py` first. The light theme is set in `.streamlit\config.toml` in the project root.

## Tabs
| Tab | What it does |
|---|---|
| **About** | What the app is, the data (12 sources / 135 samples), the main lesson, the two prediction modes |
| **Predict (P12-like)** | P, v, h, t (slider + exact box) → absolute Epit, Ecorr, icorr, corrosion rate with GPR ± 1σ and the honest CV R². Valid only for P12-like tests (EOS M100, as-printed, simulated brine, 2 mV/s) |
| **Compare two settings** | Baseline vs new setting → direction of the Epit change (≈ 66 % right in unseen labs) and a rough size. Ecorr is shown greyed as *Exploratory*. Includes three literature example pairs |
| **Process map** | P × v heatmap of a chosen property for fixed h and t, the 77 P12 samples overlaid, an uncertainty (σ) toggle and iso-VED lines |
| **Recommended window** | Region with high predicted Epit, low CR and low uncertainty, plus the cross-lab trends from the mixed-effects model (with CIs) |
| **Data explorer** | Filter the full master sheet (158 rows), scatter any two columns coloured by paper, paper list with DOI links |
| **Model performance** | The story figure, parity plots, learning curve, direction accuracy and calibration, each with a short explanation |

## Files
- `app.py`: entry point and tabs
- `utils.py`: model loading (`st.cache_resource`), feature building, range checks, grids
- `views/`: one module per tab (named `views`, not `pages`, so Streamlit doesn't add a second page menu)
- `test_app.py`: automated checks (`python -X utf8 code\app\test_app.py`); results in `TEST_LOG.md`

## Limitations
- Absolute predictions are weak even inside one lab (CV R² 0.05–0.18) and apply only to P12-like conditions.
- The direction of the Epit change is right about 2 times in 3; the **size** of the change is not reliable.
- ΔEcorr is not better than chance with the model fixed in advance, so it is shown as exploratory only. Δicorr and cross-lab absolute icorr are not offered.
- P12 and literature trends with laser power differ in sign (different power ranges). The recommended window is guidance, not a guarantee.
- The out-of-range warning checks each input against the training min/max separately. A combination can still be unusual even when each value is inside its range.
