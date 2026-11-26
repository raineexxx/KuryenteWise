"""Next-month kWh prediction (Random Forest vs Linear Regression, compared with MAE, MAPE and R2).

TRAINING DATA (combined, as in the project paper)
  1. UCI "Individual Household Electric Power Consumption" monthly kWh  -> data/uci_monthly.csv  (REAL, French home)
       create with:  python scripts/prepare_uci.py <household_power_consumption.txt>
  2. Simulated Cebu households (40 lower-income + 40 middle-income), built from the appliance wattage table
       -> data/ph_households_simulated.csv   (SIMULATED from assumptions, NOT measured bills)
       create with:  python scripts/generate_ph_households.py
  3. Fallback: generic synthetic households, only if neither file exists.

EVALUATION (every score is reported per data set, so real and simulated are never mixed up)
  * UCI (real)            : the most recent 20% of UCI months, never used for training.
  * Simulated Cebu        : 20% of the simulated HOUSEHOLDS, held out completely (new households).
  * Real Cebu (optional)  : data/ph_households_real.csv, bills you collected. Used for testing only.
       columns: household_id, year_month (YYYY-MM), kwh   [optional: appliance_est_kwh]

DESIGN NOTES
  * The model predicts the RATIO next_month_kWh / average_of_last_3_months and multiplies back, so it works for a
    60 kWh lower-income home and a 400 kWh middle-income home alike.
  * Inputs: month of year (sin/cos), last month / 3-month average, appliance estimate / 3-month average.
  * UCI months are French, so their month-of-year is marked "unknown" (sin = cos = 0) and cannot teach a
    French season to Philippine forecasts. Philippine seasonality comes from the simulated households
    (assumption: hot Apr-May, cooler Dec-Feb), which is why real Cebu bills are still the best validation.
  * Only windows of 4 consecutive calendar months are used.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, r2_score

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
UCI_FILE = DATA_DIR / "uci_monthly.csv"
SIM_FILE = DATA_DIR / "ph_households_simulated.csv"
REAL_FILE = DATA_DIR / "ph_households_real.csv"

FEATURES = ["month_sin", "month_cos", "lag_ratio", "est_ratio"]
UCI_WEIGHT = 10.0  # one real UCI row counts as 10 simulated rows (there are far fewer UCI rows)

SEASON = {1: .93, 2: .95, 3: 1.05, 4: 1.12, 5: 1.15, 6: 1.08,
          7: 1.0, 8: .98, 9: .97, 10: .98, 11: .96, 12: 1.0}  # only for the generic fallback


def _features(next_month, lag1, avg3, est, season_known=True):
    ang = 2 * np.pi * next_month / 12
    s, c = (np.sin(ang), np.cos(ang)) if season_known else (0.0, 0.0)
    return [s, c, lag1 / avg3, est / avg3]


def _rows_to_frame(rows, weight=1.0):
    out = []
    for m, lag1, avg3, est, t, known in rows:
        d = dict(zip(FEATURES, _features(m, lag1, avg3, est, known)))
        d.update(avg3=avg3, target_kwh=t, target=t / avg3, weight=weight)
        out.append(d)
    return pd.DataFrame(out, columns=FEATURES + ["avg3", "target_kwh", "target", "weight"])


def _series_rows(months, kwhs, periods, est_fn, known=True):
    rows = []
    for i in range(3, len(kwhs)):
        if periods is not None and (periods[i] - periods[i - 3]).n != 3:
            continue
        avg3 = float(np.mean(kwhs[i - 3:i]))
        rows.append((int(months[i]), kwhs[i - 1], avg3, est_fn(avg3), kwhs[i], known))
    return rows


# ---------- loaders ----------
def _read_uci():
    if not UCI_FILE.exists():
        return None
    df = pd.read_csv(UCI_FILE)
    return df if {"month", "kwh"}.issubset(df.columns) and len(df) >= 8 else None


def _households(path):
    """Yields (household_id, DataFrame sorted by month) from a household CSV; None if file missing/invalid."""
    if not path.exists():
        return None
    df = pd.read_csv(path)
    if not {"household_id", "year_month", "kwh"}.issubset(df.columns):
        return None
    df = df.sort_values(["household_id", "year_month"])
    return [(hid, g.reset_index(drop=True)) for hid, g in df.groupby("household_id")]


def _household_rows(groups):
    rows = []
    for _, g in groups:
        periods = pd.PeriodIndex(g["year_month"], freq="M")
        months = [p.month for p in periods]
        if "appliance_est_kwh" in g.columns and g["appliance_est_kwh"].notna().all():
            est_const = float(g["appliance_est_kwh"].iloc[0])
            est_fn = lambda avg3, e=est_const: e  # noqa: E731
        else:
            est_fn = lambda avg3: avg3  # noqa: E731  (no appliance list: estimate = recent average)
        rows += _series_rows(months, g["kwh"].tolist(), periods, est_fn, known=True)
    return rows


def make_generic_synthetic(n=1500, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        base, est = rng.uniform(60, 600), 0
        est = base * rng.uniform(0.85, 1.15)
        start = int(rng.integers(1, 13))
        s = [base * SEASON[((start + i - 1) % 12) + 1] * rng.normal(1, 0.06) for i in range(8)]
        for i in range(3, 8):
            rows.append((((start + i - 1) % 12) + 1, s[i - 1], float(np.mean(s[i - 3:i])), est, s[i], True))
    cut = int(len(rows) * 0.8)
    return _rows_to_frame(rows[:cut]), _rows_to_frame(rows[cut:])


# ---------- training ----------
def _metrics(model, test, lag_baseline=False):
    pred = test["lag_ratio"] * test["avg3"] if lag_baseline else model.predict(test[FEATURES]) * test["avg3"]
    y = test["target_kwh"]
    return {"MAE": round(mean_absolute_error(y, pred), 2),
            "MAPE (%)": round(100 * mean_absolute_percentage_error(y, pred), 1),
            "R2": round(r2_score(y, pred), 3)}


@st.cache_resource(show_spinner="Training prediction model...")
def _train():
    train_parts, eval_sets, sources = [], {}, []

    uci = _read_uci()
    if uci is not None:
        periods = pd.PeriodIndex(uci["year_month"], freq="M") if "year_month" in uci.columns else None
        rng = np.random.default_rng(42)
        rows = _series_rows(uci["month"].tolist(), uci["kwh"].tolist(), periods,
                            lambda a: a * rng.uniform(0.9, 1.1), known=False)
        cut = max(1, int(len(rows) * 0.8))
        train_parts.append(_rows_to_frame(rows[:cut], UCI_WEIGHT))
        eval_sets["UCI"] = (_rows_to_frame(rows[cut:]), "real")
        sources.append(f"UCI real data ({len(uci)} months)")

    sim = _households(SIM_FILE)
    if sim is not None:
        test_g = [g for i, g in enumerate(sim) if i % 5 == 0]  # every 5th household is held out
        train_g = [g for i, g in enumerate(sim) if i % 5 != 0]
        train_parts.append(_rows_to_frame(_household_rows(train_g)))
        eval_sets["SimCebu"] = (_rows_to_frame(_household_rows(test_g)), "simulated")
        sources.append(f"{len(sim)} SIMULATED Cebu households (lower + middle income)")

    if not train_parts:
        tr, te = make_generic_synthetic()
        train_parts.append(tr)
        eval_sets["Generic"] = (te, "simulated")
        sources.append("generic SYNTHETIC fallback data")

    real = _households(REAL_FILE)
    if real is not None:
        fr = _rows_to_frame(_household_rows(real))
        if len(fr):
            eval_sets["RealCebu"] = (fr, "real")
            sources.append(f"{len(real)} REAL Cebu households used for testing only")

    train = pd.concat(train_parts, ignore_index=True)
    candidates = {"Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=1, n_jobs=-1),
                  "Linear Regression": LinearRegression()}
    metrics, scores, fitted = {}, {}, {}
    for name, m in candidates.items():
        m.fit(train[FEATURES], train["target"], sample_weight=train["weight"])
        fitted[name], metrics[name], mapes = m, {}, []
        for label, (te, _) in eval_sets.items():
            r = _metrics(m, te)
            metrics[name].update({f"{label} {k}": v for k, v in r.items()})
            mapes.append(r["MAPE (%)"])
        scores[name] = float(np.mean(mapes))  # choose the model with the lowest average % error
    metrics["Reference: same as last month"] = {}
    for label, (te, _) in eval_sets.items():
        metrics["Reference: same as last month"].update(
            {f"{label} {k}": v for k, v in _metrics(None, te, lag_baseline=True).items()})
    best = min(scores, key=scores.get)
    info = {"sources": sources, "n_train": len(train),
            "eval_sets": [{"label": k, "n": len(v[0]), "kind": v[1]} for k, v in eval_sets.items()],
            "has_real_uci": uci is not None, "has_sim": sim is not None, "has_real_ph": real is not None,
            "est_lo": float(train["est_ratio"].quantile(0.01)), "est_hi": float(train["est_ratio"].quantile(0.99))}
    return best, fitted[best], metrics, info


def get_model():
    name, model, metrics, _ = _train()
    return name, model, metrics


def get_training_info():
    return _train()[3]


def predict_next(history: list[dict], appliance_est: float):
    """Returns (predicted_kwh, method). Falls back to the appliance estimate if < 3 months of history."""
    if len(history) < 3:
        return appliance_est, "Appliance-based estimate (need 3+ months of history for ML forecast)"
    h = history[-3:]
    kwhs = [x["kwh"] for x in h]
    next_month = (h[-1]["month"] % 12) + 1
    avg3 = float(np.mean(kwhs))
    name, model, _, info = _train()
    est = float(np.clip(appliance_est, info["est_lo"] * avg3, info["est_hi"] * avg3)) if appliance_est else avg3
    X = pd.DataFrame([_features(next_month, kwhs[-1], avg3, est)], columns=FEATURES)
    return float(model.predict(X)[0]) * avg3, f"ML forecast ({name})"
