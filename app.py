import streamlit as st
from utils.appliances import COMMON_APPLIANCES
from utils.estimator import build_table, total_kwh
from utils.state import init_state, load_demo
from utils.theme import inject_css, landing_hero, feature_cards
from utils import db

st.set_page_config(page_title="KuryenteWise", page_icon="⚡", layout="wide")
init_state()
inject_css()

landing_hero()
feature_cards()

top = st.columns([1, 1, 2])
if top[0].button("Load Demo Data", type="primary", width="stretch"):
    load_demo()
    st.rerun()
if top[1].button("Clear All", width="stretch"):
    st.session_state["appliances"], st.session_state["history"] = [], []
    st.rerun()
st.session_state["rate"] = top[2].number_input("Electricity rate (PHP per kWh) — check your latest bill",
                                               min_value=1.0, value=float(st.session_state["rate"]), step=0.1)

with st.expander("Save / load your data (Supabase)"):
    if db.is_enabled():
        code = st.text_input("Profile code (any nickname, no personal info)", key="profile_code")
        b = st.columns(2)
        if b[0].button("Save to cloud", width="stretch"):
            ok, msg = db.save_profile(code, st.session_state["appliances"], st.session_state["history"], st.session_state["rate"])
            (st.success if ok else st.error)(msg)
        if b[1].button("Load from cloud", width="stretch"):
            data, msg = db.load_profile(code)
            if data:
                st.session_state["appliances"] = data["appliances"]
                st.session_state["history"] = data["history"]
                st.session_state["rate"] = float(data["rate"])
                st.rerun()
            else:
                st.error(msg)
    else:
        st.caption("Cloud storage is not configured. Add SUPABASE_URL and SUPABASE_KEY to .streamlit/secrets.toml "
                   "(see README). Your data stays in this browser session only.")

st.subheader("1. Add your appliances")
with st.form("add_appliance", clear_on_submit=True):
    c = st.columns([3, 1.3, 1, 1.3, 1.3])
    name = c[0].selectbox("Appliance", list(COMMON_APPLIANCES) + ["Other (custom)"])
    custom = c[0].text_input("Custom name (if Other)")
    watts = c[1].number_input("Watts (leave 0 = default)", min_value=0, value=0)
    qty = c[2].number_input("Qty", min_value=1, value=1)
    hours = c[3].number_input("Hours/day", min_value=0.0, max_value=24.0, value=4.0, step=0.5)
    c[4].write("")
    submitted = c[4].form_submit_button("Add", width="stretch")
    if submitted:
        label = custom.strip() if name.startswith("Other") and custom.strip() else name
        w = watts or COMMON_APPLIANCES.get(name, 100)
        st.session_state["appliances"].append({"name": label, "watts": w, "qty": int(qty), "hours": float(hours)})
        st.rerun()

apps = st.session_state["appliances"]
if not apps:
    st.info("No appliances yet. Add one above or tap **Load Demo Data**.")
    st.stop()

rate = st.session_state["rate"]
table = build_table(apps, rate)
st.dataframe(table, width="stretch", hide_index=True)
rm = st.selectbox("Remove an appliance", ["—"] + [a["name"] for a in apps])
if rm != "—":
    st.session_state["appliances"].remove(next(a for a in apps if a["name"] == rm))
    st.rerun()

st.subheader("2. Estimated monthly bill")
kwh = total_kwh(apps)
m = st.columns(3)
m[0].metric("Estimated usage", f"{kwh:,.1f} kWh")
m[1].metric("Estimated bill", f"PHP {kwh * rate:,.2f}")
m[2].metric("Biggest consumer", table.sort_values("kWh/month").iloc[-1]["Appliance"])
st.caption("Formula: kWh = (watts x qty x hours/day x 30) / 1000; Bill = kWh x rate. "
           "Next: open **Bill History & Prediction** in the sidebar.")
