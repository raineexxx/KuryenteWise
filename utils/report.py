"""Builds the downloadable KuryenteWise report (Markdown and HTML)."""
from datetime import date

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _md_table(df):
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def build_markdown(table, rate, est_kwh, history, pred_kwh, method, tips, tips_source):
    out = [f"# KuryenteWise Report", f"Generated: {date.today():%B %d, %Y}", "",
           "## 1. Appliance usage and estimated bill",
           f"Electricity rate: PHP {rate:,.2f} per kWh", "", _md_table(table), "",
           f"**Estimated monthly usage:** {est_kwh:,.1f} kWh  ",
           f"**Estimated monthly bill:** PHP {est_kwh * rate:,.2f}", ""]
    top = table.sort_values("Cost (PHP)", ascending=False).head(3)
    out += ["**Biggest energy consumers:** " + ", ".join(
        f"{r['Appliance']} (PHP {r['Cost (PHP)']:,.0f})" for _, r in top.iterrows()), ""]
    out += ["## 2. Bill history"]
    if history:
        out += ["| Month | kWh | Bill (PHP) |", "|---|---|---|"]
        out += [f"| {MONTHS[h['month'] - 1]} | {h['kwh']:,.1f} | {h['bill']:,.2f} |" for h in history]
    else:
        out += ["No bill history entered."]
    out += ["", "## 3. Next-month prediction",
            f"**Predicted usage:** {pred_kwh:,.1f} kWh  ",
            f"**Predicted bill:** PHP {pred_kwh * rate:,.2f}  ", f"Method: {method}", "",
            "## 4. Energy-saving recommendations", tips, f"\n_Source: {tips_source}_"]
    return "\n".join(out)


def build_html(table, rate, est_kwh, history, pred_kwh, method, tips, tips_source):
    import html as h

    def tbl(df):
        return df.to_html(index=False, border=0, classes="t")

    hist = "<p>No bill history entered.</p>"
    if history:
        rows = "".join(f"<tr><td>{MONTHS[x['month'] - 1]}</td><td>{x['kwh']:,.1f}</td><td>{x['bill']:,.2f}</td></tr>"
                       for x in history)
        hist = f"<table class='t'><tr><th>Month</th><th>kWh</th><th>Bill (PHP)</th></tr>{rows}</table>"
    tips_html = "<br>".join(h.escape(t).replace("**", "") for t in tips.splitlines() if t.strip())
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>KuryenteWise Report</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:820px;margin:30px auto;padding:0 16px;color:#1b2420}}
h1{{color:#b8860b}}h2{{border-bottom:2px solid #F9E04B;padding-bottom:4px;margin-top:28px}}
table.t{{border-collapse:collapse;width:100%}}.t th,.t td{{border:1px solid #ccc;padding:6px 10px;text-align:left}}
.t th{{background:#f4f4ee}}.big{{font-size:1.1rem}}</style></head><body>
<h1>KuryenteWise Report</h1><p>Generated: {date.today():%B %d, %Y} &middot; Rate: PHP {rate:,.2f}/kWh</p>
<h2>1. Appliance usage and estimated bill</h2>{tbl(table)}
<p class="big"><b>Estimated usage:</b> {est_kwh:,.1f} kWh &nbsp; <b>Estimated bill:</b> PHP {est_kwh * rate:,.2f}</p>
<h2>2. Bill history</h2>{hist}
<h2>3. Next-month prediction</h2>
<p class="big"><b>Predicted usage:</b> {pred_kwh:,.1f} kWh &nbsp; <b>Predicted bill:</b> PHP {pred_kwh * rate:,.2f}</p>
<p>Method: {h.escape(method)}</p>
<h2>4. Energy-saving recommendations</h2><p>{tips_html}</p><p><i>Source: {h.escape(tips_source)}</i></p>
</body></html>"""
