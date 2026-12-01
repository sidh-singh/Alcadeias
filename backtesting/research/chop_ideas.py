"""Owner's two ideas for choppy markets: (1) a smaller target when the market is choppy or quiet at entry;
(2) a DCA ladder in choppy markets. Test 1: can chop be seen in advance? Test 2: idea 1 on 8 years of real trades
(gold V3-lite, Top 2, Top 1), from each trade's best floating profit (MFE). Discovery 2018-22, test 2023-26."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from backtesting.data import store

REPO = ""   # run from the repository root
def er(c, n): return (c - c.shift(n)).abs() / c.diff().abs().rolling(n).sum()

print("=== 1. Can chop be seen in advance? (efficiency ratio: past window vs the next window of the same length) ===")
bars = {}
for sym in ("XAUUSDm", "BTCUSDm"):
    m1 = store.load_m1(sym, "2018-01-01", "2026-11-14")
    bars[sym] = m1
    for tf, n, lab in ((86400, 20, "20 days"), (14400, 30, "30 H4 bars (~5 days)")):
        b = store.resample_bars(m1, tf)
        c = pd.Series(b["c"])
        past, fut = er(c, n), er(c, n).shift(-n)
        ok = past.notna() & fut.notna()
        lo_p, lo_f = past[ok] <= past[ok].quantile(1/3), fut[ok] <= fut[ok].quantile(1/3)
        print(f"  {sym} {lab}: rank correlation past vs next {spearmanr(past[ok], fut[ok])[0]:+.2f}; "
              f"after a choppy window (lowest third) the next is choppy {100*lo_f[lo_p].mean():.0f}% of the time "
              f"(chance 33%), trending (top third) {100*(fut[ok] > fut[ok].quantile(2/3))[lo_p].mean():.0f}%")

print("\n=== 2. Idea 1: a smaller target (k x H1 ATR at entry) only on trades opened in chop or low volume ===")
m1 = bars["XAUUSDm"]
H1, H4 = store.resample_bars(m1, 3600), store.resample_bars(m1, 14400)
h1 = pd.DataFrame({"end": H1["t"] + 3600, "c": H1["c"], "h": H1["h"], "l": H1["l"], "n": H1["n"]})
pc = h1.c.shift()
h1["atr"] = np.maximum(h1.h - h1.l, np.maximum((h1.h - pc).abs(), (h1.l - pc).abs())).ewm(alpha=1/14, adjust=False).mean()
h1["vrel"] = h1.n / h1.n.shift(1).rolling(20).mean()
h4 = pd.DataFrame({"end": H4["t"] + 14400, "er": er(pd.Series(H4["c"]), 30)})
def at(d, col, ts):
    i = np.searchsorted(d["end"].values, ts, side="right") - 1
    return d[col].values[np.clip(i, 0, None)]
for key, name in (("xau_v3lite", "V3-lite"), ("xau_top2", "Top 2"), ("xau_top1", "Top 1")):
    b = pd.read_csv(REPO + f"backtest_results/top1_losses/baskets_{key}.csv", parse_dates=["open_time"])
    if b.open_time.dt.tz is None: b["open_time"] = b.open_time.dt.tz_localize("UTC")
    ts = (b.open_time.astype("int64") // 10**9).values
    u = b.units.clip(lower=1)
    p, mfe = b.pnl / u, b.mfe / u
    atr, vrel, erx = at(h1, "atr", ts), at(h1, "vrel", ts), at(h4, "er", ts)
    D = (b.open_time < pd.Timestamp("2023-01-01", tz="UTC")).values
    flags = {"choppy at entry": erx <= np.nanquantile(erx[D], 1/3),
             "low volume at entry": vrel < 0.8}
    base = {"D": p[D].sum(), "T": p[~D].sum()}
    print(f"\n{name}: original net per 0.01 lot  2018-22 ${base['D']:,.0f} | 2023-26 ${base['T']:,.0f}")
    for fl, mask in flags.items():
        for k in (0.5, 1.0, 1.5):
            tgt = k * atr * b.n_pos.values
            new = p.copy()
            hit = mask & (mfe.values >= tgt) & ~((p.values > 0) & (p.values <= tgt))
            new[hit] = tgt[hit]
            res = []
            for per, sel in (("2018-22", D), ("2023-26", ~D)):
                d = new[sel].sum() - p[sel].sum()
                saved = int((hit & sel & (p.values < 0)).sum()); cut = int((hit & sel & (p.values > 0)).sum())
                res.append(f"{per} {d:+7,.0f} ({saved} losers saved, {cut} winners cut)")
            print(f"  {fl:20} k={k:.1f}: " + " | ".join(res))
