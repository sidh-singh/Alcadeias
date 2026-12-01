"""Weak months of the six demo designs (8-year backtests, monthly % returns): seasonality, market conditions, overlap."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from backtesting.data import store

D = "backtest_results/compare/data/final10__curves_8y.csv.gz"
COLS = [("final10:XAUUSDm|V3-lite", "G V3-lite", "XAUUSDm"), ("final10:XAUUSDm|Top 2", "G Top 2", "XAUUSDm"),
        ("final10:XAUUSDm|Top 1", "G Top 1", "XAUUSDm"), ("final10:BTCUSDm|Turtle [alt] + bot votes", "B Turtle S2", "BTCUSDm"),
        ("final10:BTCUSDm|Turtle + bot votes", "B Turtle S1", "BTCUSDm"), ("final10:BTCUSDm|Top 2", "B Top 2", "BTCUSDm")]
c = pd.read_csv(D, parse_dates=["date"])
R = {}
for sid, name, _ in COLS:
    x = c[c.series_id == sid].set_index("date").equity_usd.sort_index()
    me = x.resample("M").last(); prev = me.shift(1); prev.iloc[0] = 2000.0
    R[name] = 100 * (me / prev - 1)
R = pd.DataFrame(R).iloc[1:-1]            # drop the two part-months (Nov 2018, Nov 2026)

# market conditions per month (UTC daily closes)
mk = {}
for sym in ("XAUUSDm", "BTCUSDm"):
    m1 = store.load_m1(sym, "2018-10-01", "2026-11-14")
    d1 = store.resample_bars(m1, 86400)
    s = pd.Series(d1["c"], index=pd.to_datetime(d1["t"], unit="s")).sort_index()
    r = np.log(s).diff().dropna()
    g = r.groupby(r.index.to_period("M"))
    f = pd.DataFrame({"move %": 100 * g.sum(), "chop (1-ER)": 1 - g.sum().abs() / g.apply(lambda v: v.abs().sum()),
                      "daily vol %": 100 * g.std()})
    f["reversal"] = (np.sign(f["move %"]) != np.sign(f["move %"].shift())).astype(float)
    f.index = f.index.to_timestamp("M")
    mk[sym] = f

print(f"months: {len(R)} ({R.index[0]:%b %Y} - {R.index[-1]:%b %Y}); halves split at Nov 2022\n")
print("=== 1. Losing months and the market that month (Spearman rho with the bot's monthly return; * |rho| >= .25) ===")
half = R.index < pd.Timestamp("2022-11-01")
for _, name, sym in COLS:
    f = mk[sym].reindex(R.index)
    parts = []
    for col in ("chop (1-ER)", "daily vol %", "move %", "reversal"):
        h = []
        for sel in (half, ~half):
            rho = spearmanr(R[name][sel], f[col][sel], nan_policy="omit")[0]
            h.append(f"{rho:+.2f}{'*' if abs(rho) >= .25 else ' '}")
        parts.append(f"{col} {h[0]}/{h[1]}")
    loss = R[name] < 0
    print(f"{name:11} lose {loss.mean()*100:.0f}% of months | " + " | ".join(parts))
print("   (each pair: 2018-22 / 2022-26; chop near 1 = the month went nowhere)")

print("\n=== 2. Choppiest third of months vs most trending third (average monthly return %, 2018-22 / 2022-26) ===")
for _, name, sym in COLS:
    f = mk[sym].reindex(R.index)
    q = f["chop (1-ER)"].quantile([1/3, 2/3])
    out = []
    for lab, sel in (("trending", f["chop (1-ER)"] <= q.iloc[0]), ("choppy", f["chop (1-ER)"] > q.iloc[1])):
        out.append(f"{lab} {R[name][sel & half].mean():+.1f}% / {R[name][sel & ~half].mean():+.1f}%")
    print(f"{name:11} " + " | ".join(out))

print("\n=== 3. Calendar month: average return % over 8 years (and how many of the 8 lost) ===")
cal = R.groupby(R.index.month)
tab = pd.DataFrame({n: [f"{cal.get_group(m)[n].mean():+5.1f} ({(cal.get_group(m)[n] < 0).sum()}/{len(cal.get_group(m))})"
                        for m in range(1, 13)] for n in R.columns}, index=[pd.Timestamp(2020, m, 1).strftime("%b") for m in range(1, 13)])
print(tab.to_string())
# is any calendar month weak in BOTH halves for most bots?
print("\nmonths below zero on average in both halves:",
      {n: [pd.Timestamp(2020, m, 1).strftime("%b") for m in range(1, 13)
           if R[n][half & (R.index.month == m)].mean() < 0 and R[n][~half & (R.index.month == m)].mean() < 0] for n in R.columns})

print("\n=== 4. Do they lose together? correlation of monthly returns ===")
print(R.corr().round(2).to_string())
print("\n=== 5. After a strong month (top quarter), the next month's average return %, vs all months ===")
for n in R.columns:
    top = R[n] >= R[n].quantile(.75)
    nxt = R[n].shift(-1)[top].mean()
    print(f"{n:11} after a strong month {nxt:+.1f}% vs average {R[n].mean():+.1f}%; after a losing month {R[n].shift(-1)[R[n] < 0].mean():+.1f}%")
