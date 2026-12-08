import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils import BLUE_RAMP, TARGET_INFO, grid_predictions, iso_ved_curves, load_p12_samples

H_VALUES = [0.05, 0.06, 0.07, 0.10, 0.15, 0.20, 0.25]
T_VALUES = [20, 30, 40]
MEASURED_COL = {"Epit": "Epit_V_SCE", "Ecorr": "Ecorr_V_SCE", "icorr": "log10_icorr", "CR": "CR_mpy"}
COLORBAR = {"Epit": "Epit (V vs SCE)", "Ecorr": "Ecorr (V vs SCE)", "icorr": "log10 icorr (A/cm²)",
            "CR": "Corrosion rate (mpy)"}
SIGMA_BAR = {"Epit": "σ Epit (V)", "Ecorr": "σ Ecorr (V)", "icorr": "σ log10 icorr (decades)", "CR": "σ CR (mpy)"}


def ramp(colors):
    return [[i / (len(colors) - 1), c] for i, c in enumerate(colors)]


def base_figure(P, v, z, title, h, t, show_iso, show_points=True, target=None, key_suffix=""):
    fig = go.Figure(go.Heatmap(x=P, y=v, z=z, colorscale=ramp(BLUE_RAMP), colorbar=dict(title=title),
                               hovertemplate="P %{x:.0f} W<br>v %{y:.0f} mm/s<br>" + title + " %{z:.3g}<extra></extra>"))
    if show_iso:
        for L, PP, vv in iso_ved_curves(h, t, P):
            m = (vv >= v.min()) & (vv <= v.max())
            if m.sum() < 2:
                continue
            fig.add_trace(go.Scatter(x=PP[m], y=vv[m], mode="lines", line=dict(color="#1f1f1e", dash="dash", width=1.2),
                                     name=f"VED {L}", hoverinfo="skip", showlegend=False))
            fig.add_annotation(x=PP[m][-1], y=vv[m][-1], text=f"{L} J/mm³", showarrow=False, font=dict(size=10),
                               xanchor="left", yanchor="bottom", bgcolor="rgba(255,255,255,0.7)")
    if show_points:
        s = load_p12_samples()
        same = np.isclose(s.h_mm, h) & np.isclose(s.t_mm, t)
        col = MEASURED_COL.get(target)
        def hover(df):
            return [f"{r.sample_id}<br>P {r.P_W:.0f} W, v {r.v_mm_s:.0f} mm/s<br>h {r.h_mm} mm, t {r.t_mm * 1000:.0f} µm"
                    + (f"<br>measured: {getattr(r, col):.3g}" if col else "") for r in df.itertuples()]
        fig.add_trace(go.Scatter(x=s.P_W[~same], y=s.v_mm_s[~same], mode="markers", name="P12 sample, other h/t",
                                 marker=dict(size=7, color="rgba(0,0,0,0)", line=dict(color="#5f5e5a", width=1)),
                                 hovertext=hover(s[~same]), hoverinfo="text"))
        fig.add_trace(go.Scatter(x=s.P_W[same], y=s.v_mm_s[same], mode="markers", name="P12 sample, this h and t",
                                 marker=dict(size=10, color="#1f1f1e", line=dict(color="white", width=1.5)),
                                 hovertext=hover(s[same]), hoverinfo="text"))
    fig.update_layout(template="plotly_white", height=520, margin=dict(l=10, r=10, t=30, b=10),
                      xaxis_title="Laser power P (W)", yaxis_title="Scan speed v (mm/s)",
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0))
    fig.update_xaxes(range=[P.min(), P.max()]); fig.update_yaxes(range=[v.min(), v.max()])
    return fig


def render(abs_models):
    st.markdown("Model predictions for **P12-like conditions** over the training range of laser power and scan "
                "speed, with hatch and layer thickness held fixed. Dots are the 77 measured P12 samples (filled = same "
                "hatch and layer as the map). Hover over the map to read values.")
    c = st.columns([1.3, 1, 1, 1.4])
    target = c[0].selectbox("Property", list(abs_models), format_func=lambda k: TARGET_INFO[k]["label"], key="pm_target")
    h = c[1].selectbox("Hatch spacing (mm)", H_VALUES, index=3, key="pm_h")
    t_um = c[2].selectbox("Layer thickness (µm)", T_VALUES, index=1, key="pm_t")
    with c[3]:
        show_sigma = st.toggle("Show uncertainty map (σ)", key="pm_sigma")
        show_iso = st.toggle("Show iso-VED lines", value=True, key="pm_iso")
    t = t_um / 1000
    P, v, mu, sd = grid_predictions(target, h, t)
    if show_sigma:
        fig = base_figure(P, v, sd, SIGMA_BAR[target], h, t, show_iso, target=target)
        st.caption("Darker = the model is less sure. Uncertainty is lowest near the measured samples.")
    else:
        fig = base_figure(P, v, mu, COLORBAR[target], h, t, show_iso, target=target)
        better = TARGET_INFO[target]["better"]
        st.caption(f"Darker = higher value ({better} is better for this property). "
                   f"Remember: within P12, process parameters explain only ~{max(abs_models[target]['cv_r2'], 0) * 100:.0f}"
                   f" % of the variation (best model), so treat the map as a trend, not a precise value.")
    st.plotly_chart(fig, width="stretch")
