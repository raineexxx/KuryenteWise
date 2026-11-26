import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.state import init_state
from utils.theme import inject_css, hero, style_fig, PALETTE
from utils.estimator import build_table

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
init_state()
inject_css()
hero("Dashboard", "See which appliances drive your bill.")

apps = st.session_state["appliances"]
if not apps:
    st.info("Add appliances on the home page, or load the demo data.")
    st.stop()

table = build_table(apps, st.session_state["rate"])
c = st.columns(2)
bar = px.bar(table.sort_values("kWh/month"), x="kWh/month", y="Appliance", orientation="h",
             title="Consumption per appliance (kWh/month)", color_discrete_sequence=PALETTE)
c[0].plotly_chart(style_fig(bar), width="stretch")
pie = px.pie(table, names="Appliance", values="Cost (PHP)", title="Share of monthly cost", hole=0.45,
             color_discrete_sequence=PALETTE)
c[1].plotly_chart(style_fig(pie), width="stretch")
top = table.sort_values("Cost (PHP)", ascending=False).iloc[0]
st.success(f"**{top['Appliance']}** is your biggest cost: PHP {top['Cost (PHP)']:,.0f} per month.")

st.subheader("Monthly trend")
hist = st.session_state["history"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
if not hist:
    st.info("Add your past bills in **Bill History & Prediction** (or load the demo data) to see the trend.")
else:
    labels = [MONTHS[h["month"] - 1] for h in hist]
    t = st.columns(2)
    f1 = go.Figure(go.Scatter(x=labels, y=[h["kwh"] for h in hist], mode="lines+markers", name="kWh"))
    f1.update_layout(title="Consumption per month (kWh)", height=340)
    t[0].plotly_chart(style_fig(f1), width="stretch")
    f2 = go.Figure(go.Bar(x=labels, y=[h["bill"] for h in hist], name="Bill"))
    f2.update_layout(title="Bill per month (PHP)", height=340)
    t[1].plotly_chart(style_fig(f2), width="stretch")
