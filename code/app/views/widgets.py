"""Small UI helpers shared by several tabs."""
import numpy as np
import streamlit as st


def linked_input(label, key, lo, hi, default, step, num_lo, num_hi, fmt="%.3g", help=None):
    """Slider (limited to ~training range) + number box (wider, so users can go outside on purpose).
    The number box is the value used; moving either one updates the other."""
    sk, nk = f"{key}_slider", f"{key}_num"
    if nk not in st.session_state:
        st.session_state[nk] = float(default)
        st.session_state[sk] = float(np.clip(default, lo, hi))

    def from_slider():
        st.session_state[nk] = st.session_state[sk]

    def from_number():
        st.session_state[sk] = float(np.clip(st.session_state[nk], lo, hi))

    c1, c2 = st.columns([3, 1.2])
    c1.slider(label, float(lo), float(hi), step=float(step), key=sk, on_change=from_slider, help=help, format=fmt)
    c2.number_input(f"{label} (exact)", float(num_lo), float(num_hi), step=float(step), key=nk,
                    on_change=from_number, format=fmt)
    return float(st.session_state[nk])


def badge(text, color, bg):
    return (f"<span style='display:inline-block;padding:4px 12px;border-radius:999px;"
            f"background:{bg};color:{color};font-weight:600;font-size:1.05rem'>{text}</span>")
