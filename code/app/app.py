"""LPBF 316L Corrosion Explorer - entry point.

Run from the project root:   code\\.venv\\Scripts\\streamlit run code\\app\\app.py
The app only LOADS models from code/models/saved/final/ (no training here).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so 'utils' and 'views' import from any cwd

import streamlit as st

st.set_page_config(page_title="LPBF 316L Corrosion Explorer", page_icon="🔬", layout="wide")

from utils import load_models  # noqa: E402
from views import about, compare, explorer, performance, predict, process_map, window  # noqa: E402

st.title("LPBF 316L Corrosion Explorer")
st.caption("Process parameters → corrosion, built on 12 sources / 135 samples")

abs_models, rel_models = load_models()

tabs = st.tabs(["About", "Predict (P12-like)", "Compare two settings", "Process map", "Recommended window",
                "Data explorer", "Model performance"])
with tabs[0]:
    about.render(rel_models)
with tabs[1]:
    predict.render(abs_models)
with tabs[2]:
    compare.render(rel_models)
with tabs[3]:
    process_map.render(abs_models)
with tabs[4]:
    window.render(abs_models)
with tabs[5]:
    explorer.render()
with tabs[6]:
    performance.render()
