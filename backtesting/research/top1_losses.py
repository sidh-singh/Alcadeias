"""Top 1 (gold): where do its losing trades happen (study of 30 Nov 2026), and does switching away after losses help?

Discovery = trades opened before 2023-01-01 (Nov 2018 - Dec 2022); test = 2023-01-01 .. 2026-11-13.
Every rule below uses only information available at the trade's open time (closed bars, closed trades).
P&L is per 0.01-lot unit (basket P&L / its sizing units), so compounding does not distort the comparison.
"""
import sys, time
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
A, Z = "2018-11-13", "2026-11-13"
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")
KEYS = ("xau_top1", "xau_v3lite", "xau_top2")
PUB8Y = {"xau_top1": 15167.68, "xau_v3lite": 11957.0, "xau_top2": 8545.0}   # final10__metrics.csv, 8y

# ---------------------------------------------------------------- 1. the runs (cached)
cache = {k: OUT / f"baskets_{k}.csv" for k in KEYS}
if not all(p.exists() for p in cache.values()):
    from backtesting.research import bot_filters as BF
    from backtesting.engine import fast
    t0 = time.time()
    prep = fast.prepare("XAUUSDm", A, Z, list(BF.TFS_PREP), mode="sec")
    print(f"prepare {prep.n_rows:,} rows in {time.time()-t0:.0f}s", flush=True)
    for k in KEYS:
        t1 = time.time()
        res = fast.run(BF.design_cfg(k, A, Z), prep, light=False)
        b = res.baskets.copy()
        b.to_csv(cache[k], index=False)
        print(f"{k}: {len(b)} baskets, final ${res.scalars['final_equity']:,.2f} (published 8y ${PUB8Y[k]:,.2f}), "
              f"{time.time()-t1:.0f}s", flush=True)
        del res
    del prep

def load(k):
    b = pd.read_csv(cache[k], parse_dates=["open_time", "close_time"])
    for c in ("open_time", "close_time"):
        if b[c].dt.tz is None:
            b[c] = b[c].dt.tz_localize("UTC")
    b["pnl_u"] = b["pnl"] / b["units"].clip(lower=1)
    b["win"] = b["pnl"] > 0
    b["period"] = np.where(b["open_time"] < SPLIT, "D", "T")
    return b.sort_values("open_time").reset_index(drop=True)

B = {k: load(k) for k in KEYS}

# ---------------------------------------------------------------- 2. market conditions at each open (closed bars only)
from backtesting.data import store
m1 = store.load_m1("XAUUSDm", "2018-01-01", Z)
def bars(tf):
    b = store.resample_bars(m1, tf) if tf > 60 else m1
    d = pd.DataFrame({k: b[k] for k in ("t", "o", "h", "l", "c", "n")})
    d["end"] = d["t"] + tf
    return d
def wilder(x, n=14):
    return x.ewm(alpha=1.0 / n, adjust=False).mean()
def atr_adx(d):
    pc, ph, pl = d.c.shift(), d.h.shift(), d.l.shift()
    tr = np.maximum(d.h - d.l, np.maximum((d.h - pc).abs(), (d.l - pc).abs()))
    atr = wilder(tr)
    up, dn = d.h - ph, pl - d.l
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pdi = 100 * wilder(pd.Series(pdm, index=d.index)) / atr
    mdi = 100 * wilder(pd.Series(mdm, index=d.index)) / atr
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return atr, wilder(dx.fillna(0))
H1, H4, D1 = bars(3600), bars(14400), bars(86400)
H1["atr"], H1["adx"] = atr_adx(H1)
H4["atr"], H4["adx"] = atr_adx(H4)
D1["atr"], _ = atr_adx(D1)
H1["sma200"] = H1.c.rolling(200).mean()
D1["sma200"] = D1.c.rolling(200).mean()
D1["sma50_slope"] = D1.c.rolling(50).mean().diff(5)
H1["vol_rel"] = H1.n / H1.n.shift(1).rolling(20).mean()
H1["rng_rel"] = (H1.h - H1.l) / H1.atr
H1["atr_rank"] = H1.atr.rolling(720).rank(pct=True)          # vs the last 30 days of hours
H1["atr_pct"] = 100 * H1.atr / H1.c
M1 = pd.DataFrame({"end": m1["t"] + 60, "spread": m1["spread_mean"]})

def at(frame, cols, ts):
    i = np.searchsorted(frame["end"].values, ts, side="right") - 1
    out = frame[cols].iloc[np.clip(i, 0, None)].reset_index(drop=True)
    out.loc[i < 0, :] = np.nan
    return out

def features(b):
    ts = (b["open_time"].astype("int64") // 10**9).values
    side = np.where(b["side"] == "BUY", 1, -1)
    f = pd.DataFrame(index=b.index)
    h1 = at(H1, ["atr_pct", "adx", "vol_rel", "rng_rel", "atr_rank", "c", "sma200"], ts)
    h4 = at(H4, ["adx"], ts); d1 = at(D1, ["c", "sma200", "sma50_slope", "atr"], ts)
    f["H1 ATR % of price"] = h1["atr_pct"].values
    f["H1 ATR rank (30d)"] = h1["atr_rank"].values
    f["H1 ADX"] = h1["adx"].values
    f["H4 ADX"] = h4["adx"].values
    f["H1 tick volume vs 20h avg"] = h1["vol_rel"].values
    f["last H1 range / ATR"] = h1["rng_rel"].values
    f["spread (M1)"] = at(M1, ["spread"], ts)["spread"].values
    f["with H1 MA200 trend"] = np.where(np.sign(h1["c"] - h1["sma200"]).values == side, "with", "against")
    f["with D1 MA200 trend"] = np.where(np.sign(d1["c"] - d1["sma200"]).values == side, "with", "against")
    f["with D1 MA50 slope"] = np.where(np.sign(d1["sma50_slope"]).values == side, "with", "against")
    hr = b["open_time"].dt.hour
    f["session (UTC hour)"] = pd.cut(hr, [-1, 6, 11, 15, 20, 24], labels=["Asia 0-6", "London 7-11", "LDN/NY 12-15",
                                                                          "NY 16-20", "late 21-23"]).astype(str)
    f["weekday"] = b["open_time"].dt.day_name().str[:3]
    f["side"] = b["side"]
    return f

F = {k: features(B[k]) for k in KEYS}
t1, f1 = B["xau_top1"], F["xau_top1"]

# ---------------------------------------------------------------- 3. Top 1's own losses
def stats(x):
    p = x["pnl_u"]
    gw, gl = p[p > 0].sum(), -p[p < 0].sum()
    return dict(n=len(p), net=p.sum(), win=100 * (p > 0).mean() if len(p) else np.nan,
                avg_win=p[p > 0].mean(), avg_loss=p[p < 0].mean(), pf=gw / gl if gl > 0 else np.nan)
def streaks(x):
    s = x.sort_values("close_time")["win"].values; best = cur = 0
    for w in s:
        cur = 0 if w else cur + 1; best = max(best, cur)
    return best
print("\n=== Top 1 per 0.01-lot unit (Discovery = Nov 2018-Dec 2022, Test = 2023-Nov 2026) ===")
for per, x in (("D", t1[t1.period == "D"]), ("T", t1[t1.period == "T"]), ("all", t1)):
    s = stats(x)
    print(f"{per:>3}: {s['n']} trades, net ${s['net']:,.0f}, win {s['win']:.0f}%, avg win ${s['avg_win']:.2f}, "
          f"avg loss ${s['avg_loss']:.2f}, PF {s['pf']:.2f}, longest losing streak {streaks(x)}")
print("exit reasons of losing trades (all years):",
      t1[~t1.win]["reason"].value_counts().head(6).to_dict())
print("losses: median hold %.1f h (wins %.1f h); median worst floating loss $%.1f (wins $%.1f)" % (
    t1[~t1.win].duration_s.median() / 3600, t1[t1.win].duration_s.median() / 3600,
    (t1[~t1.win].mae / t1[~t1.win].units.clip(lower=1)).median(), (t1[t1.win].mae / t1[t1.win].units.clip(lower=1)).median()))

# streak behaviour: does a loss predict the next loss?
t1s = t1.sort_values("close_time").reset_index(drop=True)
def prior_losses(b):
    """consecutive losses among trades CLOSED before each trade's open."""
    order = b.sort_values("close_time")
    ct, w = order["close_time"].values, order["win"].values
    run = np.zeros(len(w) + 1, int)
    for i, x in enumerate(w):
        run[i + 1] = 0 if x else run[i] + 1
    j = np.searchsorted(ct, b["open_time"].values, side="right")
    return run[j]
t1["prior_losses"] = prior_losses(t1)
print("\nnext-trade result after k consecutive losses (k = closed losses just before the trade opens):")
for per in ("D", "T"):
    x = t1[t1.period == per]
    parts = []
    for k in (0, 1, 2, 3, 4):
        y = x[(x.prior_losses == k) if k < 4 else (x.prior_losses >= 4)]
        parts.append(f"k={k}{'+' if k == 4 else ''}: n={len(y)} win {100 * y.win.mean():.0f}% avg ${y.pnl_u.mean():.2f}")
    print(f"  {per}: " + " | ".join(parts))

# condition buckets: cut points from Discovery only
print("\n=== Top 1 by market condition at entry: avg P&L per trade (n) — Discovery | Test ===")
cands = []
for col in f1.columns:
    v = f1[col]
    if v.dtype == object:
        groups = sorted(v.dropna().unique()); keyf = lambda s, g=None: s
        labels = groups
        def bucket(s, groups=groups): return s
        bins = None
    else:
        qs = np.nanquantile(v[t1.period == "D"], [0.2, 0.4, 0.6, 0.8])
        bins = np.r_[-np.inf, qs, np.inf]
        labels = [f"Q{i+1}" for i in range(5)]
    line = []
    for lab_i, lab in enumerate(labels):
        if bins is None:
            mask = v == lab
            name = lab
        else:
            mask = (v > bins[lab_i]) & (v <= bins[lab_i + 1])
            name = f"{lab}({bins[lab_i]:.3g}..{bins[lab_i+1]:.3g})" if lab_i not in (0, 4) else (
                f"Q1(<={bins[1]:.3g})" if lab_i == 0 else f"Q5(>{bins[4]:.3g})")
        d = t1[mask & (t1.period == "D")].pnl_u; t = t1[mask & (t1.period == "T")].pnl_u
        tst = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
        line.append(f"{name}: {d.mean():+.1f}({len(d)}) | {t.mean():+.1f}({len(t)})")
        cands.append(dict(feature=col, bucket=name, mask=mask, d_mean=d.mean(), d_n=len(d), d_t=tst,
                          t_mean=t.mean(), t_n=len(t)))
    print(f"- {col}:\n    " + "\n    ".join(line))

# ---------------------------------------------------------------- 4. switching rules, judged on Discovery and Test
def curve_stats(taken):
    """taken: DataFrame of trades taken (pnl_u, close_time). Net, max DD of cumulative P&L, worst week."""
    if len(taken) == 0:
        return dict(n=0, net=0.0, dd=0.0, worst_week=0.0)
    x = taken.sort_values("close_time")
    cum = x.pnl_u.cumsum().values
    dd = np.max(np.maximum.accumulate(np.r_[0, cum]) - np.r_[0, cum])
    wk = x.set_index("close_time").pnl_u.resample("W-SUN").sum()
    return dict(n=len(x), net=x.pnl_u.sum(), dd=dd, worst_week=wk.min())

def pause_rule(k, alt=None):
    """After k consecutive losses (closed), stop taking Top 1 until a skipped ('shadow') Top 1 trade closes in profit;
    while paused, take the alternative's trades that open in the pause (if alt)."""
    order = t1.sort_values("open_time").reset_index(drop=True)
    events = []                     # paused intervals [start, end)
    take = np.ones(len(order), bool)
    closed = []                     # (close_time, win) of Top 1 trades, all of them (shadow included)
    paused_since = None
    run = 0
    hist = order.sort_values("close_time")[["close_time", "win"]].values
    hi = 0
    for i, r in order.iterrows():
        # update streak with trades closed before this open
        while hi < len(hist) and hist[hi][0] <= r.open_time:
            ct, w = hist[hi]
            if paused_since is not None and w and ct > paused_since:
                events.append((paused_since, ct)); paused_since = None; run = 0
            elif paused_since is None:
                run = 0 if w else run + 1
                if run >= k:
                    paused_since = ct
            hi += 1
        if paused_since is not None:
            take[i] = False
    while paused_since is not None and hi < len(hist):      # a pause still open after the last open ends at its shadow win
        ct, w = hist[hi]
        if w and ct > paused_since:
            events.append((paused_since, ct)); paused_since = None
        hi += 1
    if paused_since is not None:
        events.append((paused_since, pd.Timestamp(Z, tz="UTC")))
    taken = order[take]
    if alt is not None:
        a = B[alt]
        inside = np.zeros(len(a), bool)
        for s, e in events:
            inside |= (a.open_time >= s).values & (a.open_time < e).values
        taken = pd.concat([taken, a[inside]])
    return taken, events

def weekly_rule(alt=None):
    """If Top 1's closed P&L last calendar week (Mon-Sun, by close time) was below 0, skip Top 1 this week
    (and take the alternative's trades that open this week, if alt)."""
    per = lambda s: s.dt.tz_convert(None).dt.to_period("W-SUN")          # Mon 00:00 .. Sun 23:59 UTC
    wk = t1.groupby(per(t1.close_time)).pnl_u.sum()
    bad_next = set(wk[wk < 0].index + 1)
    taken = t1[~per(t1.open_time).isin(bad_next)]
    if alt is not None:
        a = B[alt]
        taken = pd.concat([taken, a[per(a.open_time).isin(bad_next)]])
    return taken

def show(name, taken):
    row = [name]
    for per in ("D", "T"):
        x = taken[taken.period == per]
        s = curve_stats(x)
        row.append(f"{s['n']:4d} tr  net ${s['net']:7,.0f}  maxDD ${s['dd']:6,.0f}  worst wk ${s['worst_week']:6,.0f}")
    print(f"{row[0]:<44} D: {row[1]}   T: {row[2]}")

print("\n=== Switching rules (per 0.01-lot unit; D = Nov 2018-Dec 2022, T = 2023-Nov 2026) ===")
show("Top 1 alone", t1)
show("V3-lite alone", B["xau_v3lite"])
show("Top 2 alone", B["xau_top2"])
for k in (2, 3):
    tk, ev = pause_rule(k)
    show(f"after {k} losses: pause until a shadow win", tk)
    for alt, nm in (("xau_v3lite", "V3-lite"), ("xau_top2", "Top 2")):
        show(f"after {k} losses: switch to {nm} till shadow win", pause_rule(k, alt)[0])
show("losing week -> skip Top 1 next week", weekly_rule())
for alt, nm in (("xau_v3lite", "V3-lite"), ("xau_top2", "Top 2")):
    show(f"losing week -> {nm} next week", weekly_rule(alt))

# condition rules chosen on Discovery only: the worst buckets with t <= -2 and n >= 40 (at most 2)
bad = sorted([c for c in cands if c["d_n"] >= 40 and c["d_t"] <= -2.0], key=lambda c: c["d_t"])[:2]
print("\nconditions chosen on Discovery (avg < 0, t <= -2, n >= 40):",
      [f"{c['feature']} {c['bucket']} (D {c['d_mean']:+.1f}/trade, t {c['d_t']:.1f}, n {c['d_n']}; T {c['t_mean']:+.1f}, n {c['t_n']})" for c in bad] or "none")
for c in bad:
    show(f"skip when {c['feature']} {c['bucket'][:12]}", t1[~c["mask"]])
pd.DataFrame([{k: v for k, v in c.items() if k != "mask"} for c in cands]).to_csv(OUT / "buckets.csv", index=False)
t1.assign(**{c: f1[c] for c in f1.columns}).to_csv(OUT / "top1_trades_features.csv", index=False)
print("\nfiles:", OUT)
