"""Shared session state so all pages see the same data."""
import streamlit as st
from utils.appliances import DEFAULT_RATE_PER_KWH

DEMO_APPLIANCES = [
    {"name": "Aircon (1.0 HP window)", "watts": 900, "qty": 1, "hours": 6},
    {"name": "Refrigerator", "watts": 150, "qty": 1, "hours": 24},
    {"name": "Electric fan (stand)", "watts": 55, "qty": 2, "hours": 8},
    {"name": "LED TV (32-43 in)", "watts": 60, "qty": 1, "hours": 5},
    {"name": "Rice cooker", "watts": 600, "qty": 1, "hours": 1},
    {"name": "Laptop", "watts": 65, "qty": 2, "hours": 6},
]
DEMO_HISTORY = [  # (month number, kWh, bill in PHP)
    {"month": 5, "kwh": 240.0, "bill": 3672.0},
    {"month": 6, "kwh": 228.0, "bill": 3488.0},
    {"month": 7, "kwh": 215.0, "bill": 3290.0},
    {"month": 8, "kwh": 210.0, "bill": 3213.0},
    {"month": 9, "kwh": 205.0, "bill": 3137.0},
    {"month": 10, "kwh": 198.0, "bill": 3029.0},
]


def init_state():
    st.session_state.setdefault("appliances", [])
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("rate", DEFAULT_RATE_PER_KWH)


def load_demo():
    st.session_state["appliances"] = [dict(a) for a in DEMO_APPLIANCES]
    st.session_state["history"] = [dict(h) for h in DEMO_HISTORY]
    st.session_state["rate"] = DEFAULT_RATE_PER_KWH
