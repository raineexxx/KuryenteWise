"""Convert the raw UCI 'household_power_consumption.txt' (about 130 MB) into data/uci_monthly.csv (tiny).

1. Download "Individual household electric power consumption" from the UCI repository and unzip it.
2. Run from the project folder:
       python scripts/prepare_uci.py path/to/household_power_consumption.txt
Global_active_power is in kW sampled every minute, so kWh = sum(kW) / 60.
Months with less than 90% valid readings (the first and last partial months) are dropped.
"""
import sys
from pathlib import Path

import pandas as pd

src = Path(sys.argv[1] if len(sys.argv) > 1 else "household_power_consumption.txt")
out = Path(__file__).resolve().parent.parent / "data" / "uci_monthly.csv"

df = pd.read_csv(src, sep=";", na_values=["?"], usecols=["Date", "Global_active_power"], low_memory=False)
df["Date"] = pd.to_datetime(df["Date"], format="%d/%m/%Y")
df["ym"] = df["Date"].dt.to_period("M")
g = df.groupby("ym")["Global_active_power"]
res = pd.DataFrame({"kwh": g.sum() / 60.0, "valid": g.count()})
res["expected"] = res.index.map(lambda p: p.days_in_month * 24 * 60)
res = res[res["valid"] >= 0.9 * res["expected"]]
res = res.reset_index()
res["month"] = res["ym"].dt.month
res["year_month"] = res["ym"].astype(str)
out.parent.mkdir(exist_ok=True)
res[["year_month", "month", "kwh"]].round(2).to_csv(out, index=False)
print(f"Saved {len(res)} months to {out}")
print(res[["year_month", "kwh"]].round(1).to_string(index=False))
