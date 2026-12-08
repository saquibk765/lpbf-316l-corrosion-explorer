import streamlit as st

from utils import RESULTS

FIGURES = [
    ("final/figures/summary_story.png", "The whole story in one figure",
     "Random 5-fold cross-validation (dark bars) makes the models look strong, because samples from the same paper "
     "end up in both training and testing. When whole papers are held out (hatched), R² drops below zero: absolute "
     "values don't transfer between labs. Inside one lab (P12, grey), honest CV explains less than 20 %. Augmenting "
     "the data before splitting, as CorrosionOptiMap did (dotted), inflates R² again. What does transfer is the "
     "direction of the Epit change (right panel)."),
    ("figures/r2_random_vs_lopo.png", "Round 1: random CV vs leave-one-paper-out",
     "Every model, for every target: blue = random 5-fold, orange = whole paper held out. The gap between the two "
     "is the main finding of round 1: the models learn 'which lab' rather than process physics."),
    ("figures/parity_Epit_V_SCE.png", "Round 1: parity plots for Epit",
     "Top row: random CV, points near the diagonal. Bottom row: the same models predicting a paper they have never "
     "seen. P04 (triangles) is predicted far too low because its 10 mV/s scan rate is unlike any other paper's."),
    ("round2/figures/within_P12_parity_Epit_V_SCE.png", "Round 2: within one lab (P12)",
     "Even with one machine and one test method, predictions cluster around the average: process parameters explain "
     "only a small part of the scatter between samples."),
    ("round2/figures/within_P12_learning_curve.png", "Round 2: would more data help?",
     "Test R² as the number of training samples grows. icorr and corrosion rate improve slowly; Epit and Ecorr stay "
     "flat, so more data of the same kind would hardly help them."),
    ("round2/figures/relative_direction_accuracy.png", "Round 2: direction accuracy per unseen series",
     "For each held-out series: the share of sample pairs the model put in the right order (dashed = coin flip). "
     "Epit and Ecorr are mostly above 0.5; icorr is not. The final app uses the GPR model, fixed in advance, for "
     "which ΔEpit holds up (66 %, p = 0.008) but ΔEcorr does not (58 %, p = 0.13)."),
    ("final/figures/gpr_calibration.png", "Final: are the error bars trustworthy?",
     "Expected vs observed coverage of the GPR uncertainty bands on held-out data. Points close to the diagonal mean "
     "the ± bands shown in the app can be trusted; the P12 bands are slightly too narrow (60–68 % inside ±1σ instead "
     "of 68 %), and the ΔEcorr band misses large changes."),
]


def render():
    st.markdown("The figures behind the app's claims, from round 1 (all papers), round 2 (within one lab and "
                "within-series trends) and the final checks. All scores are out-of-sample.")
    for path, title, text in FIGURES:
        p = RESULTS / path
        st.markdown(f"#### {title}")
        if p.exists():
            st.image(str(p), width="stretch")
        else:
            st.error(f"Figure not found: {path}. Run the scripts in code/models first.")
        st.caption(text)
        st.divider()
