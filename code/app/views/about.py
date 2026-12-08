import pandas as pd
import streamlit as st

from utils import MASTER


def render(rel_models):
    acc = rel_models["Epit"]["direction_accuracy_unweighted"]
    st.subheader("What this app does")
    st.markdown(f"""
This app links **laser powder bed fusion (LPBF) process parameters** (laser power, scan speed, hatch spacing,
layer thickness) to the **corrosion behaviour of 316L stainless steel**. It is built on a curated literature
dataset of **12 sources and 135 corrosion-tested LPBF samples** (11 papers plus the 77-sample CorrosionOptiMap study).
All models were trained beforehand; the app only loads them.

The main lesson from the modelling is simple: **absolute corrosion values do not transfer between labs, but the
direction of a change does (for Epit).** Each lab's surface preparation, electrolyte, scan rate and cleaning step
shift the results more than the process parameters do. So the app offers two separate, honest modes.
Even inside one lab, process parameters explain less than 20 % of the scatter, so treat every number as guidance,
not a guarantee.
""")

    st.subheader("Two prediction modes")
    st.table(pd.DataFrame({
        "Mode": ["Predict (P12-like conditions)", "Compare two settings (any lab)"],
        "Answers": ["What absolute Epit, Ecorr, icorr and corrosion rate to expect",
                    "Will Epit go up or down if I change my process from a baseline?"],
        "Use when": ["Your test matches the P12 study: EOS M100, as-printed surface, simulated brine, 2 mV/s",
                     "You have your own lab and baseline and want to know the direction of change"],
        "Reliability": ["Low: explains ~5–18 % of the variation; GPR ± band shown",
                        f"Direction right ≈ {acc * 100:.0f} % of the time in unseen labs (Epit); "
                        "Ecorr exploratory only"],
    }).set_index("Mode"))

    st.subheader("Other tabs")
    st.markdown("""
- **Process map**: predicted value (and model uncertainty) over a laser power × scan speed grid.
- **Recommended window**: where the P12 model expects high Epit, low corrosion rate *and* is fairly sure.
- **Data explorer**: filter and plot the full master dataset, with links to every paper.
- **Model performance**: the figures behind all the claims above.
""")

    st.subheader("Sources")
    st.markdown(f"""
- Master dataset: `{MASTER.name}` (sheet *Master Data*, 158 rows; folder `Papers/Extracted Data/`)
- Report: *link to be added*
- Competitor study: Karaki et al., *npj Materials Degradation* 9 (2025) 148,
  [doi:10.1038/s41529-025-00694-4](https://doi.org/10.1038/s41529-025-00694-4)
""")
