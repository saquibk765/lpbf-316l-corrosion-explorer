import pandas as pd
import plotly.express as px
import streamlit as st

from utils import AQUA, BLUE, ORANGE, load_master, load_paper_list

FILTERS = [("Paper", "Paper"), ("Surface state (simple)", "Surface state"), ("Electrolyte", "Electrolyte"),
           ("Quality flag", "Quality flag"), ("Material type", "Material type")]
SYMBOLS = ["square", "triangle-up", "diamond", "triangle-down", "cross", "x", "triangle-left",
           "triangle-right", "hexagon", "star", "pentagon"]


def paper_style(papers):
    """P12 = blue circle; literature papers alternate orange/aqua, each with its own marker
    (3-colour cap for scatter plots; identity carried by colour + shape + legend)."""
    lit = sorted(p for p in papers if not str(p).startswith("P12"))
    cmap, smap = {}, {}
    for p in papers:
        if str(p).startswith("P12"):
            cmap[p], smap[p] = BLUE, "circle"
    for i, p in enumerate(lit):
        cmap[p], smap[p] = (ORANGE if i % 2 == 0 else AQUA), SYMBOLS[i % len(SYMBOLS)]
    return cmap, smap


def for_display(df):
    """Columns that mix text and numbers (e.g. Temperature 'RT' / 25) are shown as text, so the table
    renders cleanly. Display only - the data itself is not changed."""
    out = df.copy()
    for c in out.columns:
        if out[c].dtype == object:
            out[c] = out[c].map(lambda x: "" if pd.isna(x) else str(x))
    return out


def render():
    df = load_master()
    st.markdown(f"The full master dataset: **{len(df)} rows** (all samples, including wrought references and samples "
                f"without corrosion tests). Filters start with everything selected.")
    cols = st.columns(len(FILTERS))
    sel = df.copy()
    for c, (col, lab) in zip(cols, FILTERS):
        vals = df[col].astype(str).where(df[col].notna(), "(blank)")
        opts = sorted(vals.unique())
        chosen = c.multiselect(lab, opts, default=opts, key=f"ex_{col}")
        sel = sel[vals.loc[sel.index].isin(chosen)]
    st.caption(f"Showing **{len(sel)} of {len(df)}** rows.")
    st.dataframe(for_display(sel), width="stretch", height=320, hide_index=True)

    st.markdown("#### Scatter plot")
    num = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    c1, c2 = st.columns(2)
    x = c1.selectbox("x axis", num, index=num.index("VED calculated = P/(v*h*t) (J/mm3)"), key="ex_x")
    y = c2.selectbox("y axis", num, index=num.index("Epit (V vs SCE)"), key="ex_y")
    plot = sel.dropna(subset=[x, y])
    if plot.empty:
        st.info("No rows have both of these values with the current filters.")
    else:
        cmap, smap = paper_style(df.Paper.unique())
        fig = px.scatter(plot, x=x, y=y, color="Paper", symbol="Paper", color_discrete_map=cmap, symbol_map=smap,
                         hover_data=["Sample ID", "Surface state (simple)", "Electrolyte", "Quality flag"],
                         category_orders={"Paper": sorted(df.Paper.unique())})
        fig.update_traces(marker=dict(size=9, line=dict(color="white", width=1)))
        fig.update_layout(template="plotly_white", height=480, margin=dict(l=10, r=10, t=10, b=10),
                          legend_title_text="Paper")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"{len(plot)} points. P12 (CorrosionOptiMap) in blue; literature papers in orange/teal with "
                   f"distinct markers. Click a legend entry to hide that paper.")

    st.markdown("#### Papers")
    pl = load_paper_list()
    show = pl[["Paper ID", "Citation", "DOI", "What the study varied / did", "AM rows with corrosion data",
               "Electrolyte", "Surface state"]]
    st.dataframe(show, width="stretch", hide_index=True,
                 column_config={"DOI": st.column_config.LinkColumn("DOI"),
                                "Citation": st.column_config.TextColumn(width="large")})
