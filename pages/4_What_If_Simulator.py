import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils.state import init_state
from utils.theme import inject_css, hero, style_fig
from utils.estimator import appliance_kwh

st.set_page_config(page_title="What-If Simulator", page_icon="🧪", layout="wide")
init_state()
inject_css()
hero("What-If Simulator", "Change daily hours (e.g. aircon 2 hours less) and see the projected bill right away.")

apps = st.session_state["appliances"]
if not apps:
    st.info("Add appliances on the home page, or load the demo data.")
    st.stop()

rate = st.session_state["rate"]
st.caption("Move the sliders to set the NEW hours per day for each appliance.")
new_hours = []
cols = st.columns(2)
for i, a in enumerate(apps):
    with cols[i % 2]:
        new_hours.append(st.slider(f"{a['name']} (now {a['hours']:g} h/day)", 0.0, 24.0, float(a["hours"]), 0.5,
                                   key=f"wi_{i}_{a['name']}_{a['hours']}"))

rows = []
for a, nh in zip(apps, new_hours):
    old = appliance_kwh(a["watts"], a["qty"], a["hours"])
    new = appliance_kwh(a["watts"], a["qty"], nh)
    rows.append({"Appliance": a["name"], "Hours now": a["hours"], "Hours new": nh,
                 "kWh now": round(old, 1), "kWh new": round(new, 1), "Bill now": old * rate, "Bill new": new * rate})
df = pd.DataFrame(rows)
old_total, new_total = df["Bill now"].sum(), df["Bill new"].sum()
kwh_old, kwh_new = df["kWh now"].sum(), df["kWh new"].sum()

m = st.columns(3)
m[0].metric("Current bill", f"PHP {old_total:,.2f}")
m[1].metric("Projected bill", f"PHP {new_total:,.2f}", f"{new_total - old_total:+,.2f} PHP", delta_color="inverse")
m[2].metric("Usage change", f"{kwh_new - kwh_old:+,.1f} kWh", f"{(kwh_new - kwh_old) / kwh_old * 100:+.1f}%" if kwh_old else None,
            delta_color="inverse")

fig = go.Figure()
fig.add_bar(x=df["Appliance"], y=df["Bill now"], name="Current")
fig.add_bar(x=df["Appliance"], y=df["Bill new"], name="Projected")
fig.update_layout(barmode="group", height=380, yaxis_title="PHP / month")
st.plotly_chart(style_fig(fig), width="stretch")

if new_total < old_total:
    st.success(f"This change would save about **PHP {old_total - new_total:,.0f} per month** "
               f"(about PHP {(old_total - new_total) * 12:,.0f} per year).")
elif new_total > old_total:
    st.warning(f"This change would add about **PHP {new_total - old_total:,.0f} per month** to your bill.")
