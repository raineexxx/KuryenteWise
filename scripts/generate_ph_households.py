"""Generate SIMULATED Cebu household electricity data: data/ph_households_simulated.csv

!! This data is SIMULATED from assumptions. It is NOT measured bills. Always label it as simulated. !!

Households: 40 lower-income + 40 middle-income, 24 months (2024-11 to 2026-10), monthly kWh.
How it is built (all assumptions, change them below if you have better numbers):
  * Each household owns a random set of appliances (probabilities differ by segment), taken from
    utils/appliances.py wattages, with hours/day per appliance.
  * Fans and aircon run more in the hot months (COOL_FACTOR, hottest Apr-May, coolest Dec-Feb).
  * Compressor appliances do not draw full power all day (DUTY): fridge 40%, aircon 60%, dispenser 50%.
  * Monthly noise (about 5%), occasional visitor/heat-wave months (+25%), small slow trend per household.
  * appliance_est_kwh = the SAME naive formula the app uses (watts x qty x hours x 30 / 1000, no duty cycle),
    so the model can learn how far a user's appliance estimate usually is from the real bill.
Run from the project folder:   python scripts/generate_ph_households.py
"""
import calendar
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from utils.appliances import COMMON_APPLIANCES as W  # noqa: E402

rng = np.random.default_rng(2026)

# name: (probability of owning, qty range, hours/day range)
LOWER = {
    "LED light bulb": (1.0, (3, 5), (4, 6)),
    "Electric fan (stand)": (0.95, (1, 2), (6, 10)),
    "LED TV (32-43 in)": (0.8, (1, 1), (3, 6)),
    "Phone charger": (1.0, (1, 3), (2, 3)),
    "Rice cooker": (0.7, (1, 1), (0.5, 1.0)),
    "Refrigerator": (0.35, (1, 1), (24, 24)),
}
MIDDLE = {
    "LED light bulb": (1.0, (8, 12), (4, 6)),
    "Electric fan (stand)": (0.9, (2, 3), (6, 10)),
    "Ceiling fan": (0.4, (1, 2), (6, 10)),
    "LED TV (32-43 in)": (1.0, (1, 2), (4, 6)),
    "Refrigerator": (0.97, (1, 1), (24, 24)),
    "Rice cooker": (1.0, (1, 1), (1.0, 1.5)),
    "Washing machine": (0.7, (1, 1), (0.5, 1.0)),
    "Laptop": (0.85, (1, 3), (4, 8)),
    "Phone charger": (1.0, (2, 4), (2, 3)),
    "Aircon (1.0 HP window)": (0.45, (1, 1), (4, 8)),
    "Water dispenser": (0.4, (1, 1), (24, 24)),
    "Electric iron": (0.6, (1, 1), (0.2, 0.4)),
    "Microwave oven": (0.3, (1, 1), (0.1, 0.3)),
    "Desktop computer": (0.3, (1, 1), (3, 8)),
}
DUTY = {"Refrigerator": 0.4, "Aircon (1.0 HP window)": 0.6, "Water dispenser": 0.5}
COOLING = {"Electric fan (stand)", "Ceiling fan", "Aircon (1.0 HP window)"}
COOL_FACTOR = {1: .80, 2: .82, 3: .95, 4: 1.15, 5: 1.25, 6: 1.05,
               7: .95, 8: .95, 9: .95, 10: .92, 11: .85, 12: .80}
MONTHS = pd.period_range("2024-11", "2026-10", freq="M")


def make_household(hid, segment, catalog):
    owned = {}
    for name, (p, q, h) in catalog.items():
        if rng.random() < p:
            owned[name] = (int(rng.integers(q[0], q[1] + 1)), round(float(rng.uniform(*h)) * 2) / 2 or 0.5)
    est = sum(W[n] * q * h * 30 / 1000 for n, (q, h) in owned.items())  # naive app-style estimate
    trend = rng.normal(0, 0.004)  # slow drift per month
    rows = []
    for i, per in enumerate(MONTHS):
        days = calendar.monthrange(per.year, per.month)[1]
        kwh = 0.0
        for n, (q, h) in owned.items():
            hours = h * (COOL_FACTOR[per.month] if n in COOLING else 1.0)
            kwh += W[n] * q * min(hours, 24) * DUTY.get(n, 1.0) * days / 1000
        kwh *= (1 + trend) ** i * rng.lognormal(0, 0.05)
        if rng.random() < 0.04:
            kwh *= 1.25  # visitors / heat wave
        rows.append(dict(household_id=hid, segment=segment, year_month=str(per), month=per.month,
                         kwh=round(kwh, 1), appliance_est_kwh=round(est, 1)))
    return rows


rows = []
for i in range(1, 41):
    rows += make_household(f"L{i:02d}", "lower", LOWER)
for i in range(1, 41):
    rows += make_household(f"M{i:02d}", "middle", MIDDLE)
df = pd.DataFrame(rows)
out = ROOT / "data" / "ph_households_simulated.csv"
out.parent.mkdir(exist_ok=True)
df.to_csv(out, index=False)
print(f"Saved {len(df)} rows ({df['household_id'].nunique()} households) to {out}")
print(df.groupby("segment")["kwh"].describe()[["mean", "min", "50%", "max"]].round(1))
print("Average kWh by month (all households):")
print(df.groupby("month")["kwh"].mean().round(1).to_string())
