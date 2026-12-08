import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import grid_predictions, load_csv
from views.process_map import H_VALUES, T_VALUES, base_figure


def _coef(df, target, with_p12, model, term):
    r = df[(df.target == target) & (df.with_P12 == with_p12) & (df.model == model) & (~df.test_conditions)
           & (df.term == term)].iloc[0]
    return r.coef, r.ci_low, r.ci_high, r.p_value


def render(abs_models):
    st.warning("**Guidance, not a guarantee. Verify experimentally.** The models are too weak to name a single "
               "optimal point, so this tab shows a *window* instead.", icon="⚠️")
    st.markdown("#### 1. Window on the P12 map")
    st.markdown("Shaded area = settings where the P12 model predicts **Epit in the top 25 %** of the map, **corrosion "
                "rate in the lower 50 %**, *and* the Epit uncertainty is **below its median** (the model is fairly sure).")
    c = st.columns([1, 1, 2])
    h = c[0].selectbox("Hatch spacing (mm)", H_VALUES, index=3, key="win_h")
    t_um = c[1].selectbox("Layer thickness (µm)", T_VALUES, index=1, key="win_t")
    t = t_um / 1000
    P, v, ep, ep_sd = grid_predictions("Epit", h, t)
    _, _, cr, _ = grid_predictions("CR", h, t)
    mask = (ep >= np.quantile(ep, 0.75)) & (cr <= np.quantile(cr, 0.5)) & (ep_sd <= np.median(ep_sd))

    fig = base_figure(P, v, ep, "Epit (V vs SCE)", h, t, show_iso=True, target="Epit")
    fig.add_trace(go.Heatmap(x=P, y=v, z=np.where(mask, 1.0, np.nan), showscale=False, hoverinfo="skip",
                             colorscale=[[0, "rgba(235,104,52,0.55)"], [1, "rgba(235,104,52,0.55)"]], name="window"))
    fig.add_trace(go.Contour(x=P, y=v, z=mask.astype(float), showscale=False, hoverinfo="skip",
                             contours=dict(start=0.5, end=0.5, size=1, coloring="none"),
                             line=dict(color="#eb6834", width=2.5), name="recommended window", showlegend=True))
    st.plotly_chart(fig, width="stretch")

    if mask.any():
        PP, VV = np.meshgrid(P, v)
        ved = PP / (VV * h * t)
        st.markdown(f"Window covers **{mask.mean() * 100:.0f} %** of this map: P ≈ {PP[mask].min():.0f}–{PP[mask].max():.0f} W, "
                    f"v ≈ {VV[mask].min():.0f}–{VV[mask].max():.0f} mm/s, VED ≈ {ved[mask].min():.0f}–{ved[mask].max():.0f} J/mm³. "
                    f"Predicted Epit there: {ep[mask].min():.2f}–{ep[mask].max():.2f} V; CR {cr[mask].min():.1f}–{cr[mask].max():.1f} mpy.")
    else:
        st.info("No setting meets all three conditions for this hatch and layer thickness. Try another combination.")

    st.markdown("#### 2. Robust trends across labs (mixed-effects model, random intercept per series)")
    me = load_csv("round2/mixed_effects_coefficients.csv")
    p_c, p_lo, p_hi, p_p = _coef(me, "Epit_V_SCE", False, "M3_P_v", "P50")
    v_c, v_lo, v_hi, _ = _coef(me, "Epit_V_SCE", True, "M1_VED", "VED10")
    st.table(pd.DataFrame({
        "Trend": ["Raise laser power by 50 W (literature papers)",
                  "Raise VED by 10 J/mm³ (all series)",
                  "Avoid the lowest VED in your range"],
        "Effect on Epit": [f"{p_c * 1000:+.0f} mV", f"{v_c * 1000:+.0f} mV", "lowest-VED sample often has the lowest Epit"],
        "95 % confidence interval": [f"{p_lo * 1000:+.0f} to {p_hi * 1000:+.0f} mV (p = {p_p:.2f})",
                                     f"{v_lo * 1000:+.0f} to {v_hi * 1000:+.0f} mV (no clear average trend)",
                                     "seen in P04-BD, P05, P06 (−0.27 to −0.35 V vs series mean); not consistent everywhere"],
    }).set_index("Trend"))
    st.caption("Note: inside the P12 lab (20–170 W) the model's trend with power is slightly *negative*; the "
               "+50 W literature trend comes from papers working at 150–500 W. Power effects may depend on the range.")
    st.caption("Physics: too little energy leaves lack-of-fusion pores, which act as pit initiation sites; very high "
               "energy can cause keyhole pores. The +50 W effect is an average over papers whose power ranges "
               "differ, so it may not hold far outside 150–500 W.")
