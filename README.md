# KuryenteWise
AI Electricity Bill Predictor and Energy-Saving Advisor for Filipino Households.
Course: Applications Development and Emerging Technologies (BSIT-3B)
Members: Joanah Loraine S. Mante, Angelie G. Opon

## Run locally (Windows)
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Optional: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your keys.
The app works without any keys (rule-based tips, session-only data).

## Training and testing data
The forecast model learns from combined data (as in the paper):
1. **UCI real data** (a French home, monthly kWh). Download "Individual household electric power consumption",
   then run: `python scripts/prepare_uci.py path\\to\\household_power_consumption.txt` (creates `data/uci_monthly.csv`;
   commit that small file, never the 130 MB raw file).
2. **Simulated Cebu households** (40 lower-income + 40 middle-income, 24 months) in `data/ph_households_simulated.csv`,
   built from the appliance wattage table. Re-create with `python scripts/generate_ph_households.py`.
   This data is SIMULATED from assumptions (hot Apr-May, cooler Dec-Feb, duty cycles). Always call it simulated.
3. **Real Cebu bills (recommended for validation).** Ask 5-10 households for 6-12 months of kWh (no names or addresses).
   Save as `data/ph_households_real.csv` with columns `household_id,year_month,kwh` (e.g. `H1,2026-05,212`), see
   `data/ph_households_real_TEMPLATE.csv`. These are used for testing only and appear in the evaluation table as RealCebu.
The Model evaluation box reports MAE, MAPE and R2 separately for each test set, so real and simulated results are never mixed.

## Supabase (persistent storage)
1. Create a free project at supabase.com, open SQL Editor and run `supabase_schema.sql`.
2. Copy the Project URL and the anon public key into `.streamlit/secrets.toml` (SUPABASE_URL, SUPABASE_KEY).
3. On the home page open "Save / load your data", type a profile code, and Save / Load.
No personal information is stored.

## Deploy (Streamlit Community Cloud)
Push to GitHub > share.streamlit.io > New app > select repo, main file `app.py` > Advanced settings > Secrets
(paste the contents of secrets.toml).

## User guide
1. Click **Load Demo Data** (or add your own appliances and rate).
2. Home: estimated monthly bill.
3. **Bill History & Prediction**: add past months, see the next-month forecast and model MAE / R2.
4. **Dashboard**: per-appliance charts and monthly trend.
5. **AI Advisor**: tips in English, Cebuano or Tagalog, plus chat.
6. **What If Simulator**: change daily hours and see the projected bill.
7. **Report**: download the summary (HTML, Markdown, CSV).

## Libraries / AI
Streamlit, pandas, NumPy, scikit-learn (Random Forest, Linear Regression), Plotly, Google Gemini API, Supabase.
