import streamlit as st

from utils import OUT_OF_RANGE_MSG, out_of_range, predict_change
from views.widgets import badge

PRESETS = {   # (baseline, new, note with measured Epit)
    "Custom": None,
    "Zhang 2024 (P04, BD surface): 200 W → 375 W":
        (dict(P=200, v=900, h=0.15, t=30), dict(P=375, v=900, h=0.15, t=30), "measured Epit 0.45 → 1.26 V vs SCE (↑)"),
    "Collazo 2022 (P08): VED 122 → 93 J/mm³ (faster scan, finer hatch)":
        (dict(P=370, v=400, h=0.19, t=40), dict(P=370, v=625, h=0.16, t=40), "measured Epit 0.50 → 1.14 V vs SCE (↑)"),
    "Sander 2017 (P11): 165 W → 285 W at 960 mm/s":
        (dict(P=165, v=960, h=0.11, t=40), dict(P=285, v=960, h=0.11, t=40), "measured Epit 0.73 → 0.60 V vs SCE (↓)"),
}


def _apply_preset():
    p = PRESETS[st.session_state["cmp_preset"]]
    if p is None:
        return
    for side, vals in zip(["b", "n"], p[:2]):
        for k, v in vals.items():
            st.session_state[f"cmp_{side}_{k}"] = float(v)


def _setting(col, side, title, defaults):
    with col:
        st.markdown(f"##### {title}")
        out = {}
        for k, lab, lo, hi, step, fmt in [("P", "Laser power P (W)", 1.0, 1000.0, 5.0, "%.0f"),
                                          ("v", "Scan speed v (mm/s)", 10.0, 5000.0, 25.0, "%.0f"),
                                          ("h", "Hatch spacing h (mm)", 0.01, 1.0, 0.01, "%.2f"),
                                          ("t", "Layer thickness t (µm)", 5.0, 200.0, 5.0, "%.0f")]:
            key = f"cmp_{side}_{k}"
            if key not in st.session_state:
                st.session_state[key] = float(defaults[k])
            out[k] = st.number_input(lab, lo, hi, step=step, key=key, format=fmt)
        return dict(P_W=out["P"], v_mm_s=out["v"], h_mm=out["h"], t_mm=out["t"] / 1000.0)


def _result_card(b, target, base, new, exploratory=False):
    change, sd, X = predict_change(b, base, new)
    acc, p = b["direction_accuracy_unweighted"], b["direction_p_value"]
    up_txt = "higher (better pitting resistance)" if target == "Epit" else "higher (more noble)"
    dn_txt = "lower (worse pitting resistance)" if target == "Epit" else "lower (more active)"
    if exploratory:
        html = badge(("↑ " + up_txt) if change > 0 else ("↓ " + dn_txt), "#5f5e5a", "#ecebe7")
    elif change > 0:
        html = badge("↑ " + up_txt, "#0b5d0b", "#d9f0d9")
    else:
        html = badge("↓ " + dn_txt, "#8a1f1f", "#f8dcdc")
    with st.container(border=True):
        title = "Pitting potential Epit" if target == "Epit" else "Corrosion potential Ecorr"
        if exploratory:
            st.markdown(f"**{title}** &nbsp; <span style='background:#fff3cd;color:#7a5a00;padding:2px 8px;"
                        f"border-radius:6px;font-size:0.8rem'>EXPLORATORY: not better than chance (p = {p:.2f})</span>",
                        unsafe_allow_html=True)
        else:
            st.markdown(f"**{title}**")
        st.markdown(f"<div style='opacity:{0.55 if exploratory else 1}'>{html}</div>", unsafe_allow_html=True)
        if exploratory:
            st.caption(f"With the model fixed in advance, Ecorr direction was right {acc * 100:.0f} % of the time in "
                       f"unseen labs. That is not significantly better than a coin flip (50 %), so don't rely on this.")
        else:
            st.markdown(f"**Confidence:** in unseen labs this model got the direction right "
                        f"**≈ {acc * 100:.0f} %** of the time (coin flip = 50 %; permutation test p = {p:.3f}).")
        if abs(change) < sd:
            st.caption("The predicted change is smaller than its uncertainty, so the direction here is a weak call.")
        st.markdown(f"<div style='color:#8a8984'>Predicted change: {change * 1000:+.0f} mV ± {sd * 1000:.0f} mV "
                    f"<i>(rough estimate; size of change is not reliable)</i></div>", unsafe_allow_html=True)
        bad = out_of_range(b, X)
        if bad:
            st.warning(f"⚠️ {OUT_OF_RANGE_MSG} (the difference between the two settings is larger than any "
                       f"within-study difference in the training data: {', '.join(c[2:] for c in bad)})")


def render(rel_models):
    st.markdown("Enter your **baseline** process and a **new** process. The model predicts whether the result goes "
                "**up or down**, learned from within-study trends in 8 literature series. It works for any lab, "
                "because only the *difference* between the two settings is used.")
    c1, c2 = st.columns([2, 1])
    c1.selectbox("Load an example pair from the literature (optional)", list(PRESETS), key="cmp_preset",
                 on_change=_apply_preset)
    c2.selectbox("Your test environment (information only; the change models don't use it)",
                 ["NaCl solution", "Simulated brine", "PBS / body fluid", "Other / not sure"], key="cmp_env")
    note = PRESETS.get(st.session_state.get("cmp_preset", "Custom"))
    if note:
        st.caption(f"Measured in the paper: {note[2]}. The final model was trained on all series, including this "
                   f"one, so this is a sanity check rather than a test. The model gets the direction wrong about "
                   f"1 time in 3, and it misses some of these examples.")

    default_b, default_n = dict(P=200, v=900, h=0.15, t=30), dict(P=375, v=900, h=0.15, t=30)
    a, b = st.columns(2)
    base = _setting(a, "b", "Baseline setting", default_b)
    new = _setting(b, "n", "New setting", default_n)

    if all(base[k] == new[k] for k in base):
        st.info("The two settings are identical, so there is no change to predict.")
        return
    st.markdown("#### Predicted direction of change")
    r1, r2 = st.columns(2)
    with r1:
        _result_card(rel_models["Epit"], "Epit", base, new)
    with r2:
        _result_card(rel_models["Ecorr"], "Ecorr", base, new, exploratory=True)
    st.caption("How it works: the two settings are treated as one small 'series'. Each process feature "
               "(P, v, h, t, VED, LED, SED) is centred on the mean of the two, exactly as during training, and the "
               "fixed Gaussian-process model predicts the change. Corrosion current is not offered: its changes "
               "were not predictable across labs.")
