import streamlit as st

from utils import (FEATURE_LABELS, OUT_OF_RANGE_MSG, TARGET_INFO, abs_frame, derived, fmt_value, out_of_range,
                   predict_abs)
from views.widgets import linked_input


def reliability_text(b, target, best):
    r2 = b["cv_r2"]
    best_txt = fmt_value(target, best, 0)[0]
    mae = b["cv_mae"]
    mae_txt = (f"{mae:.2f} decades" if target == "icorr" else f"{mae:.1f} mpy" if target == "CR"
               else f"{mae * 1000:.0f} mV")
    return (f"Honest CV: process parameters explain **~{max(r2, 0) * 100:.0f} %** of the variation "
            f"(best model {b['model_name']} → {best_txt}; typical error {mae_txt}).")


def render(abs_models):
    st.info("**These values apply only to conditions like the P12 (CorrosionOptiMap) study:** EOS M100 machine, "
            "as-printed (unpolished) surface, simulated oilfield brine, cathodic cleaning, 2 mV/s scan rate, "
            "potentials vs SCE. Other labs will see different absolute values.", icon="ℹ️")

    st.markdown("#### Process parameters")
    left, right = st.columns(2)
    with left:
        P = linked_input("Laser power P (W)", "pr_P", 20, 170, 100, 5, 1, 1000, fmt="%.0f")
        v = linked_input("Scan speed v (mm/s)", "pr_v", 400, 2100, 1000, 50, 10, 5000, fmt="%.0f")
    with right:
        h = linked_input("Hatch spacing h (mm)", "pr_h", 0.05, 0.25, 0.10, 0.01, 0.01, 1.0, fmt="%.2f")
        t_um = linked_input("Layer thickness t (µm)", "pr_t", 20, 40, 30, 5, 5, 200, fmt="%.0f")
    t = t_um / 1000.0

    d = derived(P, v, h, t)
    c = st.columns(4)
    c[0].metric("VED = P/(v·h·t)", f"{d['VED_J_mm3']:.1f} J/mm³")
    c[1].metric("LED = P/v", f"{d['LED_J_mm']:.3f} J/mm")
    c[2].metric("SED = P/(v·h)", f"{d['SED_J_mm2']:.2f} J/mm²")
    c[3].metric("Build rate v·h·t", f"{d['BR_mm3_s']:.2f} mm³/s")

    X = abs_frame(P, v, h, t)
    bad = sorted({f for b in abs_models.values() for f in out_of_range(b, X)})
    if bad:
        st.warning(f"⚠️ {OUT_OF_RANGE_MSG}  (outside training range: {', '.join(FEATURE_LABELS[f] for f in bad)})")

    st.markdown("#### Predictions (GPR mean ± 1σ, calibrated)")
    cols = st.columns(4)
    for col, (target, b) in zip(cols, abs_models.items()):
        mu, sd, best = predict_abs(b, X)
        val, band = fmt_value(target, mu[0], sd[0])
        info = TARGET_INFO[target]
        with col:
            with st.container(border=True):
                st.markdown(f"**{info['label']}**  \n<small>{info['unit']} · {info['better']} is better</small>",
                            unsafe_allow_html=True)
                st.markdown(f"<div style='font-size:1.6rem;font-weight:600'>{val}</div>", unsafe_allow_html=True)
                st.caption(band)
                st.caption(reliability_text(b, target, best[0]))
    st.caption("The ± band is the Gaussian-process uncertainty; on held-out samples about 60–68 % of measured "
               "values fell inside ±1σ (ideal 68 %). The P12 lab itself shows large repeat scatter: two samples "
               "printed with identical settings differed by 0.17 V in Epit.")
