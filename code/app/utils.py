"""Shared helpers for the app: load saved models (no training here), build features,
range checks, cached data loading. Paths are relative to the project root."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]          # D:\Corrosion Term Project
CODE = ROOT / "code"
MODELS = CODE / "models" / "saved" / "final"
RESULTS = CODE / "results"
MASTER = ROOT / "Papers" / "Extracted Data" / "Master_Dataset_316L_LPBF_Corrosion.xlsx"
TABLE = CODE / "data" / "processed" / "model_table.csv"

ABS_FILES = {"Epit": "abs_P12__Epit.joblib", "Ecorr": "abs_P12__Ecorr.joblib",
             "icorr": "abs_P12__log10_icorr.joblib", "CR": "abs_P12__CR_mpy.joblib"}
REL_FILES = {"Epit": "rel__dEpit.joblib", "Ecorr": "rel__dEcorr.joblib"}

TARGET_INFO = {   # label, unit, how to format, which direction is "good"
    "Epit": dict(label="Pitting potential Epit", unit="V vs SCE", better="higher"),
    "Ecorr": dict(label="Corrosion potential Ecorr", unit="V vs SCE", better="higher"),
    "icorr": dict(label="Corrosion current density icorr", unit="A/cm²", better="lower"),
    "CR": dict(label="Corrosion rate", unit="mpy", better="lower"),
}
FEATURE_LABELS = {"P_W": "laser power", "v_mm_s": "scan speed", "h_mm": "hatch spacing", "t_mm": "layer thickness",
                  "VED_J_mm3": "VED", "LED_J_mm": "LED", "SED_J_mm2": "SED", "BR_mm3_s": "build rate"}

# palette (validated default): blue sequential ramp, categorical slots 1-3
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"
OUT_OF_RANGE_MSG = "Outside the data the model was trained on; prediction is an extrapolation."


# ------------------------------------------------------------------ loading
@st.cache_resource
def load_models():
    abs_m = {k: joblib.load(MODELS / f) for k, f in ABS_FILES.items()}
    rel_m = {k: joblib.load(MODELS / f) for k, f in REL_FILES.items()}
    return abs_m, rel_m


@st.cache_data
def load_master():
    return pd.read_excel(MASTER, sheet_name="Master Data", header=1)


@st.cache_data
def load_paper_list():
    pl = pd.read_excel(MASTER, sheet_name="Paper List", header=2)
    return pl[pl["Paper ID"].astype(str).str.match(r"P\d\d")].reset_index(drop=True)


@st.cache_data
def load_p12_samples():
    d = pd.read_csv(TABLE)
    d = d[d.group == "P12"].copy()
    m = load_master()[["Sample ID", "Corrosion rate (mpy)"]].rename(
        columns={"Sample ID": "sample_id", "Corrosion rate (mpy)": "CR_mpy"})
    d = d.merge(m, on="sample_id", how="left")
    d["icorr_A_cm2"] = 10 ** d.log10_icorr
    return d


@st.cache_data
def load_csv(rel_path: str):
    return pd.read_csv(RESULTS / rel_path)


# ------------------------------------------------------------------ features
def derived(P, v, h, t):
    """P [W], v [mm/s], h [mm], t [mm] -> energy densities and build rate."""
    return {"VED_J_mm3": P / (v * h * t), "LED_J_mm": P / v, "SED_J_mm2": P / (v * h), "BR_mm3_s": v * h * t}


def abs_frame(P, v, h, t):
    """Feature frame for the absolute P12 models (scalars or arrays)."""
    P, v, h, t = (np.atleast_1d(np.asarray(a, dtype=float)) for a in (P, v, h, t))
    df = pd.DataFrame({"P_W": P, "v_mm_s": v, "h_mm": h, "t_mm": t})
    for k, val in derived(df.P_W, df.v_mm_s, df.h_mm, df.t_mm).items():
        df[k] = val
    return df


def out_of_range(bundle, X: pd.DataFrame, cols=None):
    """Names of features where any row is outside the model's training min/max."""
    rng = bundle["train_ranges"]
    cols = cols or [c for c in X.columns if c in rng]
    bad = []
    for c in cols:
        lo, hi = rng[c]["min"], rng[c]["max"]
        tol = 1e-9 * max(abs(lo), abs(hi), 1)
        if ((X[c] < lo - tol) | (X[c] > hi + tol)).any():
            bad.append(c)
    return bad


def predict_abs(bundle, X: pd.DataFrame):
    """GPR mean and calibrated sigma, plus the best-CV model's point prediction."""
    mu, sd = bundle["gpr"].predict(X[bundle["gpr_features"]], return_std=True)
    best = bundle["model"].predict(X[bundle["features"]])
    return mu, sd * bundle["sigma_scale"], best


def rel_frame(settings):
    """settings: list of dicts with P, v, h, t (t in mm). Centre on the mean of these settings,
    exactly as stored in the model file ('centring'): d_x = x - mean(x)."""
    df = pd.DataFrame(settings)
    for k, val in derived(df.P_W, df.v_mm_s, df.h_mm, df.t_mm).items():
        df[k] = val
    base = ["P_W", "v_mm_s", "h_mm", "t_mm", "VED_J_mm3", "LED_J_mm", "SED_J_mm2"]
    return pd.DataFrame({f"d_{x}": df[x] - df[x].mean() for x in base})


def predict_change(bundle, baseline: dict, new: dict):
    """Predicted change new - baseline and its sd (from the GPR covariance), in target units."""
    X = rel_frame([baseline, new])[bundle["features"]]
    mu, cov = bundle["model"].predict(X, return_cov=True)
    change = mu[1] - mu[0]
    var = cov[0, 0] + cov[1, 1] - 2 * cov[0, 1]
    return float(change), float(np.sqrt(max(var, 0)) * bundle["sigma_scale"]), X


# ------------------------------------------------------------------ grids
@st.cache_data
def grid_predictions(target: str, h: float, t: float, n: int = 60):
    abs_m, _ = load_models()
    b = abs_m[target]
    r = b["train_ranges"]
    P = np.linspace(r["P_W"]["min"], r["P_W"]["max"], n)
    v = np.linspace(r["v_mm_s"]["min"], r["v_mm_s"]["max"], n)
    PP, VV = np.meshgrid(P, v)
    X = abs_frame(PP.ravel(), VV.ravel(), np.full(PP.size, h), np.full(PP.size, t))
    mu, sd, _ = predict_abs(b, X)
    return P, v, mu.reshape(PP.shape), sd.reshape(PP.shape)


def to_display(target, mu):
    """Model space -> display units (icorr model predicts log10 icorr)."""
    return 10 ** mu if target == "icorr" else mu


def fmt_value(target, mu, sd):
    if target == "icorr":
        return f"{10 ** mu:.2e} A/cm²", f"range {10 ** (mu - sd):.1e} – {10 ** (mu + sd):.1e} (±1σ)"
    if target == "CR":
        return f"{mu:.1f} mpy", f"± {sd:.1f} mpy (±1σ)"
    return f"{mu:.3f} V", f"± {sd * 1000:.0f} mV (±1σ)"


def iso_ved_curves(h, t, P, levels=(50, 75, 100, 150)):
    """v = P / (VED h t) for each VED level -> list of (VED, P array, v array)."""
    return [(L, P, P / (L * h * t)) for L in levels]
