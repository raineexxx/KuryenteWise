import streamlit as st
from utils.state import init_state
from utils.theme import inject_css, hero
from utils.estimator import build_table, total_kwh
from utils.ai_advisor import rule_based_tips
from utils.report import build_markdown, build_html
from models.predictor import predict_next

st.set_page_config(page_title="Report", page_icon="📄", layout="wide")
init_state()
inject_css()
hero("Downloadable Report", "Summary of your usage, prediction and recommendations.")

apps = st.session_state["appliances"]
if not apps:
    st.info("Add appliances on the home page, or load the demo data.")
    st.stop()

rate = st.session_state["rate"]
history = st.session_state["history"]
table = build_table(apps, rate)
est = total_kwh(apps)
pred, method = predict_next(history, est)

tips = st.session_state.get("last_tips")
if tips:
    tips_source = st.session_state.get("last_tips_source", "AI Advisor")
else:
    tips, tips_source = rule_based_tips(table, rate), "Rule-based tips (open AI Advisor and click Generate tips to include AI tips)"

md = build_markdown(table, rate, est, history, pred, method, tips, tips_source)
html = build_html(table, rate, est, history, pred, method, tips, tips_source)

c = st.columns(3)
c[0].download_button("Download report (HTML)", html, "kuryentewise_report.html", "text/html", type="primary", width="stretch")
c[1].download_button("Download report (Markdown)", md, "kuryentewise_report.md", "text/markdown", width="stretch")
c[2].download_button("Download appliance table (CSV)", table.to_csv(index=False), "kuryentewise_appliances.csv",
                     "text/csv", width="stretch")
st.caption("Tip: open the HTML file in your browser and choose Print > Save as PDF.")
st.divider()
st.markdown(md)
