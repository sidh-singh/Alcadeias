"""
Study 4's SMB rule rows (``backtesting/research/tradeiq3_rules_smb.py``): PREREG 6.6 with 3.5, 4.1-4.5, 5.3-5.5, 6,
6.11, 6.12, 7.1-7.2 and claims 55-57 of 8.2-8.3.

(a) The grid, restated here from 6.6's table: 71 rows on gold and on BTC (68 eligible, 3 sensitivity), V(SMB) and
    K(SMB) on each claim market (6.11), none on a transfer market; ids, family, statuses, series and volume sources;
    the grid's check (``tradeiq3_rules_common.check_counts``) on all six symbols; the video's rows; what each row reads
    for the warm-up rule (3.5); which variants ``build`` accepts.
(b) The series: SMB's is port A on the context's bars with the plan's inputs (every key bit for bit), with the events
    and the plan's levels on event bars (6.6's formulas); the registry's computes (events, state, exact levels; the
    channel's events), causal and with run B; SMB-CH's events by hand and against a plain transcription.
(c) The trades on hand-built markets through the shim (``run_exec3``), one test per row family of 6.6's table: the
    base set (LS and LO: the next M1 open, S2, the opposite event exits and reverses, same-side events busy, after a
    stop the next event of either side), the filters (VOL, ADX20 and ADX >= 20 exactly; every CF filter, ADX20 and
    ADX20GE gate the F0 entries and never close), the exits XT2, XT3 and XBE, SMB-X1's absolute stop and target and
    its drops, SMB-X3's three legs, SMB-CH's channel breaks, and the claim-market rows V and K.
(d) Every row of gold and BTC builds and runs through the shim at x1.0, x1.5 and x2.0 (R14 finite, the events equal
    to ``events_in``).
(e) Causality (7.5 item 2): every rule kind passes the truncation test on synthetic markets; the look-ahead pivot
    reading is caught; the real-market check runs only when asked for, through the memory lock, pass or fail only.
(f) The claims: whipsaw stretches by hand, claim 55's counts against a plain transcription, claim 56's seeded draws
    (a skip gates the entry only) executed by the harness, claim 57's episode check on hand-made trades, the three
    extras' rows on a synthetic evidence with their information flag (reading 9: graded on cw, information on every
    other window, an e1 row's note saying so), and the guard (3.3): each extra driven with e0, e1, e2 and the forward
    window, refused (or, for claim 57's episode, nothing computed) while the guard's folders hold no FINALISTS.md,
    open once both are frozen (tmp folders).
(g) The words of every row, ``warm`` and ``main_signal``, and the hygiene of both files (PREREG 3.3).

Synthetic markets only (PREREG 3.3), from 2021-03-01 or 2022-05-01, inside study 4's open span [2021-01-01,
2026-11-13), so every guard passes, and one from 2020-06-01, inside e1, which (f)'s guard test executes on only once
both tmp folders are frozen: no store, no Binance file, no real-market profit or loss. The one test that reads
real bars, (e)'s truncation check, loads gold and BTC through the shim's ``load3`` only when TRADEIQ3_REAL_SMB=1, under
the lock for memory-heavy jobs (PREREG 3.6), and prints only whether it passed (``values=False``; 3.4, 11 item 9):

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_SMB=1 \
        python3 -m pytest -q tests/test_tradeiq3_rules_smb.py -k real
"""

from __future__ import annotations

import ast
import hashlib
import os
import zlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_smb as A
from backtesting.research import tradeiq3_ind_st as ST
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_smb as R

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC = C.GOLD, C.BTC
REAL_ENV = "TRADEIQ3_REAL_SMB"                # the opt-in of the real-market truncation check (through heavy.sh)


# ───────────────────────────── synthetic markets ─────────────────────────────

def m1_flat(hours, p=100.0, sp=0.02, start=T0):
    """M1 bars round the clock from ``start``, all at one price: open = close = p, high p + 0.02, low p - 0.02, spread
    ``sp``, one tick each. Every 1H, 4H and 1D bar has a true range of 0.04, so ATR(14) is 0.04 from its 14th bar and
    S2 is 0.08: a long fills at p + sp (the ask) with its stop near p - 0.06, a short at p with its stop near p + 0.08,
    and no stop is reached (the bid low is p - 0.02, the ask high p + 0.04). The arrays are edited before ``market``."""
    k = 60 * hours
    o = np.full(k, float(p))
    return {"t": int(start) + 60 * np.arange(k, dtype=np.int64), "o": o, "h": o + 0.02, "l": o - 0.02, "c": o.copy(),
            "spread_mean": np.full(k, sp), "n": np.ones(k)}


def m1_levels(levels, sp=0.02):
    """M1 bars round the clock from T0, hour h at the price ``levels[h]`` (open = close = the level, high + 0.02, low -
    0.02): the 1H bars step from one level to the next."""
    p = np.repeat(np.asarray(levels, np.float64), 60)
    return {"t": T0 + 60 * np.arange(len(p), dtype=np.int64), "o": p.copy(), "h": p + 0.02, "l": p - 0.02,
            "c": p.copy(), "spread_mean": np.full(len(p), sp), "n": np.ones(len(p))}


def walk(days, seed, symbol=GOLD, per=(60.0, 9.0, 1.6), amp=(90.0, 30.0, 9.0), base=2000.0, sp=0.2, noise=0.15,
         start=T0, klines=False):
    """M1 bars of a random walk on swings of ``per`` days (so SMB's 25-bar swings and its breaks occur on 1H, 4H and
    1D), round the clock, tick counts 1-59, as the shim's TMarket3 in its Context3. ``klines``: synthetic Binance 1h
    klines set on the market as ``set_klines3`` sets them (BTC's volume, 2.3)."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    n = len(t)
    x = (t - t[0]) / DAY
    scale = base / 2000.0
    c = base + scale * (sum(a * np.sin(2 * np.pi * x / q) for a, q in zip(amp, per))
                        + np.cumsum(rng.normal(0.0, noise, n)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + scale * np.abs(rng.normal(0.0, 0.3, n))
    l = np.minimum(o, c) - scale * np.abs(rng.normal(0.0, 0.3, n))
    mk = S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, sp),
                             "n": rng.integers(1, 60, n).astype(np.float64)})
    if klines:
        hours = (int(t[0]) // 3600) * 3600 + 3600 * np.arange(days * 24, dtype=np.int64)
        mk._binance = {"t": hours, "volume": 1.0 + rng.integers(0, 40, len(hours)).astype(np.float64),
                       "off_hour": np.zeros(len(hours), bool)}
        mk.klines = {"root": "synthetic", "last_day": str(M.utc(int(hours[-1])).date())}
    return mk


def market(m1, symbol=GOLD):
    return S.Context3(S.TMarket3(symbol, {k: np.asarray(v).copy() for k, v in m1.items()}))


def hand_smb(n, buys=(), sells=(), levels=None):
    """A port-shaped SMB series (the port's keys and dtypes) with bullish events at ``buys``, bearish ones at
    ``sells`` and, per event bar, the plan's levels (tp, tp1, tp2, sl), held from that bar on as the port holds them
    (0.0 before the first)."""
    out = {k: np.zeros(n, A.DTYPES[k]) for k in A.KEYS}
    for k in ("piv_hi", "piv_lo", "prev_high", "prev_low", "prev_high_index", "prev_low_index"):
        out[k] = np.full(n, NAN)
    out["range"], out["dist"] = np.full(n, 0.04), np.full(n, 0.04) / 3
    out["high_broken"][list(buys)] = True
    out["low_broken"][list(sells)] = True
    lv = dict(levels or {})
    held = (0.0, 0.0, 0.0, 0.0)
    for t in range(n):
        held = lv.get(t, held)
        for k, x in zip(("tp", "tp1", "tp2", "sl"), held):
            out[k][t] = x
    return out


def run(ctx, ex, cost=1.0):
    mk = ctx.mk
    return S.run_exec3(mk, ex, int(mk.t[0]), int(mk.t[-1]) + 60, cost)


def trades(r):
    tr = r.trades
    return [(int(s), int(e), int(x), str(w)) for s, e, x, w in zip(tr.side, tr.entry_ix, tr.exit_ix, tr.reason)]


def row(symbol, tf, rule="SMB", side="LS", filt="F0", exit="X0", stop="S2"):
    vid = "|".join((symbol, tf, "SMB", rule, side, filt, exit, stop))
    return {v.id: v for v in R.variants(symbol)}[vid]


def same(a, b) -> bool:
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype.kind == "f":
        return a.shape == b.shape and b.dtype.kind == "f" and np.array_equal(a.view(np.uint64), b.view(np.uint64))
    return a.shape == b.shape and np.array_equal(a, b)


@pytest.fixture(scope="module")
def gold():
    """500 days of a gold-like walk: SMB events on 1H, 4H and 1D, channel breaks on all three."""
    return S.Context3(walk(500, 5))


@pytest.fixture(scope="module")
def gold_d1():
    """600 days, for the 1D rows (about eight SMB events on 1D)."""
    return S.Context3(walk(600, 7, per=(52.0, 8.0, 1.5)))


def chop_walk(days, seed, jump=60.0, every=4, blocks=((100, 160), (300, 370), (500, 540), (700, 760))):
    """``walk``'s gold-like path with chop blocks on 4H: inside each block of 4H bars the level jumps by +``jump``,
    then back, every ``every`` bars (gaps of several ATR, so ST (10, 3) flips at each jump while its ATR lags: whipsaw
    stretches for claim 55)."""
    src = walk(days, seed)
    t, c = src.t, src.c.copy()
    bar4 = (t - t[0]) // (4 * 3600)
    off = np.zeros(len(t))
    for a, z in blocks:
        js = np.arange(a, z, every)
        for k, j in enumerate(js):
            off[bar4 >= j] += jump if k % 2 == 0 else -jump
        if len(js) % 2 == 1:
            off[bar4 >= z] -= jump
    h, l, o = src.h + off, src.l + off, np.concatenate(([c[0] + off[0]], (c + off)[:-1]))
    c = c + off
    h, l = np.maximum(h, np.maximum(o, c)), np.minimum(l, np.minimum(o, c))
    return S.TMarket3(GOLD, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": src.sp, "n": src.n})


@pytest.fixture(scope="module")
def chop():
    """140 days with five whipsaw stretches on 4H (one of them without an SMB event)."""
    return S.Context3(chop_walk(140, 5))


@pytest.fixture(scope="module")
def btc():
    """BTC on a walk with synthetic Binance klines (VOL reads them through Context3, 2.3)."""
    return S.Context3(walk(300, 11, symbol=BTC, base=40000.0, sp=5.0, klines=True))


# ───────────────────────────── (a) the grid (6, 6.6, 6.11, 6.12) ─────────────────────────────

# 6.6's table, restated: (rule, sides, timeframes, filters, exits, stop, rows, status); the base set's filters are 5.4's
PLAN_CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
           "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"), "1D": ("F0", "E200", "F1", "ADX20", "D50")}
PLAN_TABLE = (
    ("SMB", ("LS", "LO"), ("1H", "4H", "1D"), "CF", ("X0",), "S2", 38, "eligible"),
    ("SMB", ("LS", "LO"), ("4H",), ("F0", "ADX20"), ("XT2", "XT3", "XBE"), "S2", 12, "eligible"),
    ("SMB-X1", ("LS", "LO"), ("1H", "4H", "1D"), ("F0",), ("XP",), "SP", 6, "eligible"),
    ("SMB-CH", ("LS", "LO"), ("1H", "4H", "1D"), ("F0",), ("X0",), "S2", 6, "eligible"),
    ("SMB", ("LS", "LO"), ("1H", "4H", "1D"), ("VOL",), ("X0",), "S2", 6, "eligible"),
    ("SMB-X3", ("LS", "LO"), ("4H",), ("F0",), ("XP",), "SP", 2, "sensitivity"),
    ("SMB", ("LS",), ("4H",), ("ADX20GE",), ("X0",), "S2", 1, "sensitivity"),
)


def plan_ids(symbol):
    out = {}
    for rule, sides, tfs, filters, exits, stop, n, status in PLAN_TABLE:
        ids = [f"{symbol}|{tf}|SMB|{rule}|{side}|{f}|{x}|{stop}" for tf in tfs for side in sides
               for f in (PLAN_CF[tf] if filters == "CF" else filters) for x in exits]
        assert len(ids) == n
        out.update({i: status for i in ids})
    return out


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_6s_table(symbol):
    vs = R.variants(symbol)
    want = plan_ids(symbol)
    assert len(vs) == len(want) == 71                                 # 6.6's total, 6.12's SMB row
    assert {v.id: v.params["status"] for v in vs} == want
    assert len({v.id for v in vs}) == 71
    for v in vs:
        assert (v.symbol, v.family, v.script, v.params["module"], v.params["signal"]) == (symbol, "SMB", "SMB",
                                                                                           "smb", "smb")
        assert v.eligible is (v.params["status"] == "eligible") and C.tokens(v).family == "SMB"
        assert v.params["volume"] == "auto"
        assert v.params["series"] == (("SMB-CH",) if v.params["rule"] == "SMB-CH" else ("SMB",))
    assert sum(v.eligible for v in vs) == 68 and R.plan_counts(symbol) == {("SMB", "eligible"): 68,
                                                                            ("SMB", "sensitivity"): 3}
    assert R.plan_counts(symbol) == R.expected_counts(symbol)
    C.check_counts("smb", symbol, vs)
    # 6.12: of the 68 eligible rows, the two that read EMA(200) on 1D (461 bars, 3.5) are the not-examinable ones
    e200_1d = [v.id for v in vs if v.eligible and C.Read("EMA(200)", "1D", "") in C.reads_of(v)]
    assert sorted(e200_1d) == [f"{symbol}|1D|SMB|SMB|{s}|E200|X0|S2" for s in ("LO", "LS")]
    # the video's rows (6, 8.1) are rows of the base set; K8 is ADX20 with LS
    vid = C.video_ids(symbol, "smb")
    assert vid["K"] == f"{symbol}|4H|SMB|SMB|LS|ADX20|X0|S2" and set(vid.values()) <= set(want)


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS)
def test_a_the_claim_markets_have_v_and_k(symbol):
    vs = R.variants(symbol)
    assert [v.id for v in vs] == [f"{symbol}|4H|SMB|SMB|LS|F0|X0|S2", f"{symbol}|4H|SMB|SMB|LS|ADX20|X0|S2"]
    assert all(v.params["status"] == "claim-market information" and not v.eligible for v in vs)
    assert R.plan_counts(symbol) == {("SMB", "claim-market information"): 2} == R.expected_counts(symbol)
    C.check_counts("smb", symbol, vs)


def test_a_transfer_markets_unknown_symbols_and_rows_build_accepts():
    for s in C.TRANSFER_SYMBOLS:
        assert R.variants(s) == [] and R.expected_counts(s) == {}
    with pytest.raises(ValueError):
        R.variants("XAUUSD")
    with pytest.raises(ValueError):
        R.expected_counts("XAUUSD")
    v = row(GOLD, "4H", "SMB-X1", "LO", "F0", "XP", "SP")
    assert R.row_of(v) == v and dict(R.row_of(v).params) == dict(v.params)
    tv = C.transfer_variant(v, "XAGUSDm")                     # 7.10: the frozen row on a transfer market
    assert R.row_of(tv) == v
    bad = M.Variant(tv.id, tv.symbol, tv.tf, tv.script, tv.family, False, tv.info,
                    {**tv.params, "from_id": row(BTC, "4H", "SMB-X1", "LO", "F0", "XP", "SP").id.replace("4H", "1H")})
    with pytest.raises(ValueError):
        R.row_of(bad)                                          # its frozen row has other tokens
    combo = C.variant(GOLD, "4H", "combo", "SMB", exit="XAT", signal="smb")
    with pytest.raises(ValueError):
        R.row_of(combo)                                        # COMBO rows are the combo module's (reading 8)
    edited = M.Variant(v.id, v.symbol, v.tf, v.script, v.family, v.eligible, v.info, {**v.params, "note": "x"})
    with pytest.raises(ValueError):
        R.row_of(edited)
    with pytest.raises(TypeError):
        R.row_of(v.id)


@pytest.mark.parametrize("tf", C.TFS)
def test_a_what_each_row_reads_for_the_warm_up_rule(tf):
    Rd = C.Read
    for v in R.variants(GOLD):
        if v.tf != tf:
            continue
        reads = C.reads_of(v)
        assert reads[0] == Rd("ATR(14)", tf, "")
        assert reads[1] == (Rd("SMB-CH", tf, "") if v.params["rule"] == "SMB-CH" else Rd("SMB", tf, ""))
        f = v.params["filter"]
        assert reads[2:] == tuple(Rd(k, t, "auto" if C.get(k).volume else "") for k, t in F3.series_of(f, tf))
        if f == "VOL":
            assert reads[2:] == (Rd("SMA(20) of volume", tf, "auto"),)
        if f in ("ADX20", "ADX20GE"):
            assert reads[2:] == (Rd("ADX(14, 14)", tf, ""),) and C.warmup(reads[2]) == 90
    assert C.warmup(Rd("SMB", tf, "")) == 50 and C.get("SMB").merge                       # 3.5's table
    assert C.warmup(Rd("SMB-CH", tf, "")) == 51 and not C.get("SMB-CH").merge
    assert C.get("SMB").exact == ("tp", "tp1", "tp2", "sl") and not C.get("SMB").volume


# ───────────────────────────── (b) the series ─────────────────────────────

@pytest.mark.parametrize("tf", C.TFS)
def test_b_the_series_is_port_a_on_the_contexts_bars(gold, tf):
    b = gold.bars(tf)
    port = A.smb(b.o, b.h, b.l, b.c)                   # the script's defaults: horizon 25, 'Candle Close'
    s = R.series(gold, tf)
    for k in A.KEYS:
        assert same(s[k], port[k]), k
        assert not s[k].flags.writeable
    assert R.series(gold, tf) is s                                     # cached
    buy, sell = s["buy"], s["sell"]
    assert same(buy, port["high_broken"]) and same(sell, port["low_broken"]) and not (buy & sell).any()
    assert buy.sum() >= 3 and sell.sum() >= 3
    ev = np.flatnonzero(buy | sell)
    assert same(R.main_signal(gold, tf)[0], buy) and same(R.main_signal(gold, tf)[1], sell)
    for k in ("tp", "tp1", "tp2", "sl"):
        p = s[f"plan_{k}"]
        assert same(p[ev], port[k][ev]) and np.isnan(np.delete(p, ev)).all()
    # 6.6's levels, in its order, from the broken level L and the range v of the bars after the swing bar
    for t in ev.tolist():
        up = bool(buy[t])
        L = s["prev_high"][t] if up else s["prev_low"][t]
        sw = int(s["prev_high_index"][t] if up else s["prev_low_index"][t])
        assert s["level"][t] == L and s["length"][t] == t - sw >= 26
        v = b.h[sw + 1:t + 1].max() - b.l[sw + 1:t + 1].min()
        dist = v / 3
        assert s["range"][t] == v and s["dist"][t] == dist
        d = 1.0 if up else -1.0
        assert s["tp"][t] == (L + dist if up else L - dist)
        assert s["tp1"][t] == (L + (dist * 2) / 3 if up else L - (dist * 2) / 3)
        assert s["tp2"][t] == (L + (dist * 1) / 3 if up else L - (dist * 1) / 3)
        assert s["sl"][t] == (L - dist / 1 if up else L + dist / 1)
        assert d * (b.c[t] - L) > 0                                   # a close strictly beyond the broken level
    tab = R.event_table(gold, tf)
    assert tab.bar.tolist() == ev.tolist() and (tab.span >= 26).all()


def test_b_use_series_puts_a_hand_made_series_and_refuses_a_second(gold):
    ctx = market(m1_flat(40))
    n = len(ctx.bars("1H"))
    R.use_series(ctx, "1H", hand_smb(n, (20,), (30,), {20: (101.0, 100.6, 100.3, 99.0)}))
    s = R.series(ctx, "1H")
    assert s["buy"].tolist().count(True) == 1 and s["plan_tp"][20] == 101.0 and np.isnan(s["plan_tp"][21])
    with pytest.raises(ValueError):
        R.use_series(ctx, "1H", hand_smb(n))
    with pytest.raises(ValueError):
        R.use_series(market(m1_flat(40)), "1H", {k: x for k, x in hand_smb(n).items() if k != "tp"})
    with pytest.raises(ValueError):                   # a bar with both events: never under 'Candle Close'
        R.use_series(market(m1_flat(40)), "1H", hand_smb(n, (20,), (20,)))


def test_b_the_registry_computes_events_state_and_the_exact_levels(gold):
    """3.5: SMB's compute gives the events, the state (the side of the last event) and the exact levels (reading 1);
    SMB-CH's its events; each F's flag ``valid`` (from bar 50 and 51: DATA.md part 2's F). Both causal (a prefix of
    the bars gives a prefix of the values) and with run B."""
    for key, names in (("SMB", {"buy", "sell", "state", "tp", "tp1", "tp2", "sl", "valid"}),
                       ("SMB-CH", {"buy", "sell", "valid"})):
        spec = C.get(key)
        assert spec.compute is not None and spec.compute_ctx is None
        for tf in C.TFS:
            b = gold.bars(tf)
            out = C.series_values(gold, C.Read(key, tf, ""))
            assert set(out) == names, key
            first = 50 if key == "SMB" else 51               # F's flag (DATA.md part 2): 3.5's W 50 and 51
            assert same(out["valid"], np.arange(len(b)) >= first) and not (out["buy"] | out["sell"])[:50].any()
            if key == "SMB":
                port = A.smb(b.o, b.h, b.l, b.c)
                assert same(out["buy"], port["high_broken"]) and same(out["sell"], port["low_broken"])
                assert same(out["state"], port["prev_breakout_dir"]) and set(np.unique(out["state"])) <= {-1, 0, 1}
                for k in ("tp", "tp1", "tp2", "sl"):
                    assert same(out[k], port[k])
            else:
                ch = R.channel_events(b.h, b.l, b.c)
                assert same(out["buy"], ch["buy"]) and same(out["sell"], ch["sell"])
            k = len(b) * 2 // 3
            cut = spec.compute(b.o[:k], b.h[:k], b.l[:k], b.c[:k], None, b.t[:k], tc=b.tc[:k], tf=tf,
                               symbol=GOLD, tick=0.001)
            for name, a in out.items():
                assert same(cut[name], a[:k]), (key, tf, name)
            s0 = len(b) // 4
            late = C.series_values(gold, C.Read(key, tf, ""), start=s0)
            want = spec.compute(b.o[s0:], b.h[s0:], b.l[s0:], b.c[s0:], None, b.t[s0:], tc=b.tc[s0:], tf=tf,
                                symbol=GOLD, tick=0.001)
            assert all(same(want[nm], late[nm]) for nm in names) and len(late["buy"]) == len(b) - s0


def channel_plain(h, l, c, n=50):
    """A plain-Python transcription of 6.6's SMB-CH: close[t] > the highest high of bars t - n .. t - 1 and not so at
    t - 1 (bullish); the mirror with the lowest low (bearish)."""
    m = len(c)
    up, dn = [False] * m, [False] * m
    for t in range(m):
        if t >= n:
            up[t] = c[t] > max(h[t - n:t])
            dn[t] = c[t] < min(l[t - n:t])
    buy = [up[t] and not (t > 0 and up[t - 1]) for t in range(m)]
    sell = [dn[t] and not (t > 0 and dn[t - 1]) for t in range(m)]
    return np.array(buy, bool), np.array(sell, bool)


def test_b_the_channel_events_by_hand_and_against_a_transcription():
    # length 3: bars 0-2 make the channel; bar 3 closes above its high (an event), bar 4 again (no new event: it held
    # at bar 3), bar 5 closes exactly on the channel high (no event: strict), bar 6 above it again (an event)
    h = np.array([10.0, 10.5, 10.2, 11.0, 11.5, 11.5, 12.5, 12.0, 9.0])
    l = np.array([9.0, 9.5, 9.6, 10.0, 10.8, 11.0, 11.5, 11.0, 8.0])
    c = np.array([9.5, 10.0, 10.0, 10.9, 11.4, 11.5, 12.4, 11.2, 8.5])
    e = R.channel_events(h, l, c, 3)
    assert np.flatnonzero(e["buy"]).tolist() == [3, 6] and np.flatnonzero(e["sell"]).tolist() == [8]
    assert np.isnan(e["hi"][:3]).all() and e["hi"][3] == 10.5 and e["hi"][5] == 11.5 and not e["up"][5]
    assert e["lo"][7] == 10.8 and e["lo"][8] == 11.0 and e["dn"].tolist() == [False] * 8 + [True]
    for x in (0, -1, 2.0, True):
        with pytest.raises(ValueError):
            R.channel_events(h, l, c, x)
    rng = np.random.default_rng(4)
    for k in range(40):
        n = int(rng.integers(0, 400))
        grid = (0.5, 1.0, None)[k % 3]                         # coarse grids make ties common
        c = 100 + np.cumsum(rng.normal(0, 1, n))
        h, l = c + np.abs(rng.normal(0, 0.6, n)), c - np.abs(rng.normal(0, 0.6, n))
        if grid:
            c, h, l = (np.round(x / grid) * grid for x in (c, h, l))
        e = R.channel_events(h, l, c)
        pb, ps = channel_plain(list(h), list(l), list(c))
        assert same(e["buy"], pb) and same(e["sell"], ps), k
        assert not e["buy"][:50].any() and not e["sell"][:50].any()


# ───────────────────────────── (c) the trades on hand-built markets (4.2, 4.5) ─────────────────────────────

def test_c_the_base_set_trades_the_events_as_4_2_says():
    """X0 with S2 on hand-made events: the next M1 open (a buy at the ask, a sell at the bid), S2 = 2 x ATR(14) at the
    decision bar, the opposite event exits and reverses at that open, same-side events are busy, after a stop the next
    event of either side enters (a same-side one here), LO takes only longs and a sell only exits."""
    m1 = m1_flat(120)
    dip = 60 * 70 + 30
    m1["l"][dip] = 99.80                               # under the long's stop (about 99.94): a stop inside the M1 bar
    last = len(m1["t"]) - 1
    for side in ("LS", "LO"):
        ctx = market(m1)
        n = len(ctx.bars("1H"))
        R.use_series(ctx, "1H", hand_smb(n, (20, 25, 60, 85), (40, 45, 100)))
        v = row(GOLD, "1H", side=side)
        ex = R.build(v, ctx)
        atr = np.asarray(ctx.atr("1H", 14))
        bars = ex.entries.bar
        assert bars.tolist() == ([20, 25, 40, 45, 60, 85, 100] if side == "LS" else [20, 25, 60, 85])
        assert same(ex.entries.stop_dist, 2.0 * atr[bars]) and np.isnan(ex.entries.target_r).all()
        assert ex.label == v.id and same(ex.exit_long, ex.sell) and (ex.exit_short is None) is (side == "LO")
        r = run(ctx, ex)
        if side == "LS":
            assert trades(r) == [(1, 60 * 21, 60 * 41, "signal"), (-1, 60 * 41, 60 * 61, "signal"),
                                 (1, 60 * 61, dip, "stop"), (1, 60 * 86, 60 * 101, "signal"),
                                 (-1, 60 * 101, last, "end")]
            assert r.counts["busy"] == 2 and r.counts["candidates"] == 7
        else:
            assert trades(r) == [(1, 60 * 21, 60 * 41, "signal"), (1, 60 * 61, dip, "stop"),
                                 (1, 60 * 86, 60 * 101, "signal")]
            assert r.counts["busy"] == 1
        tr = r.trades
        ask = m1["o"] + m1["spread_mean"]
        for i, (sd, e, x, why) in enumerate(trades(r)):
            assert tr.entry.iloc[i] == (ask[e] if sd == 1 else m1["o"][e])              # the ask / the bid
            if why == "signal":
                assert tr.exit.iloc[i] == (m1["o"][x] if sd == 1 else ask[x])
            if why == "stop":                           # the stop level, one spread of slippage against the trade
                stop = ask[e] - 2.0 * atr[int(tr.bar.iloc[i])]
                assert np.isclose(tr.exit.iloc[i], stop - m1["spread_mean"][x], rtol=0, atol=1e-9)
        assert np.allclose(tr.r, tr.pnl / (r.m.k * 2.0 * atr[tr.bar.to_numpy()]), rtol=1e-12)   # S2: R is R14
        assert np.allclose(tr.r.to_numpy(), tr.r14.to_numpy(), rtol=1e-12)


def test_c_vol_gates_the_entry_and_never_closes():
    """SMB with VOL (C5): the event bar's tick volume strictly above its SMA(20), the bar included, allows both sides
    (gold's tick volume, 2.3); a refused sell still closes the long (reading 3)."""
    m1 = m1_flat(120)
    for hr in (30, 70):
        m1["n"][60 * hr:60 * hr + 60] = 3.0               # 180 ticks in those hours, 60 elsewhere
    ctx = market(m1)
    n = len(ctx.bars("1H"))
    R.use_series(ctx, "1H", hand_smb(n, (30, 70), (50,)))
    vol, sma = F3.volume(ctx, "1H"), F3.volume_sma(ctx, "1H")
    assert vol[30] > sma[30] and vol[70] > sma[70] and vol[50] == sma[50]          # bar 50: on its mean, refused
    last = len(m1["t"]) - 1
    r = run(ctx, R.build(row(GOLD, "1H", filt="VOL"), ctx))
    assert trades(r) == [(1, 60 * 31, 60 * 51, "signal"), (1, 60 * 71, last, "end")]
    r = run(ctx, R.build(row(GOLD, "1H", filt="F0"), ctx))
    assert trades(r) == [(1, 60 * 31, 60 * 51, "signal"), (-1, 60 * 51, 60 * 71, "signal"), (1, 60 * 71, last, "end")]
    r = run(ctx, R.build(row(GOLD, "1H", side="LO", filt="VOL"), ctx))
    assert trades(r) == [(1, 60 * 31, 60 * 51, "signal"), (1, 60 * 71, last, "end")]


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_filter_gates_the_f0_entries_and_never_closes(symbol, gold, btc):
    """5.5: on every filtered row (CF, VOL, ADX20 of the exits, ADX20GE) the entries are the F0 row's whose side the
    filter (``tradeiq3_filters.allow``) allows at the decision close, and the exits are the F0 row's."""
    ctx = gold if symbol == GOLD else btc
    rows = [v for v in R.variants(symbol) if v.params["rule"] == "SMB" and v.params["filter"] != "F0"]
    assert {v.params["filter"] for v in rows} == {"E200", "F1", "F2-4H", "F2-1D", "ADX20", "D50", "STH", "VOL",
                                                  "ADX20GE"}
    seen = 0
    for v in rows:
        p = v.params
        base = row(symbol, v.tf, side=p["side"], exit=p["exit"])
        e0, ex = R.build(base, ctx), R.build(v, ctx)
        al, ash = F3.allow(ctx, v.tf, p["filter"])
        ok = np.where(e0.entries.side == 1, al[e0.entries.bar], ash[e0.entries.bar])
        assert ex.entries.bar.tolist() == e0.entries.bar[ok].tolist(), v.id
        assert same(ex.entries.stop_dist, e0.entries.stop_dist[ok]), v.id
        assert same(ex.exit_long, e0.exit_long) and (ex.exit_short is None or same(ex.exit_short, e0.exit_short))
        seen += int((~ok).sum())
    assert seen > 0                                        # some filter refused some entry


def test_c_adx_gates_the_entries_exactly():
    """ADX20 (K8 and the base set's ADX20 rows) and ADX >= 20 (the sensitivity row): ADX(14, 14) of the 4H bars at the
    decision close (study 2's DMI, 5.3). The market is flat for 30 4H bars (ADX does not exist to bar 27, then lies
    below 20) and then rises 0.5 per 4H bar (ADX far above 20): the events of the flat part open nothing, those of the
    trend trade as the base set's, and the short entered there ends at its S2 stop."""
    k, sp = 240 * 130, 0.02
    c = 100.0 + (0.5 / 240) * np.maximum(np.arange(k) - 240 * 30 + 1, 0)
    o = np.concatenate(([100.0], c[:-1]))
    m1 = {"t": T0 + 60 * np.arange(k, dtype=np.int64), "o": o, "h": np.maximum(o, c) + 0.01,
          "l": np.minimum(o, c) - 0.01, "c": c, "spread_mean": np.full(k, sp), "n": np.ones(k)}
    last = k - 1
    for filt, side in (("ADX20GE", "LS"), ("ADX20", "LO"), ("ADX20", "LS")):
        ctx = market(m1)
        n = len(ctx.bars("4H"))
        R.use_series(ctx, "4H", hand_smb(n, (25, 30, 60, 100), (80,)))
        adx = F3.adx_line(ctx, "4H")
        assert np.isnan(adx[25]) and adx[30] < 20 and min(adx[60], adx[80], adx[100]) > 20
        ex = R.build(row(GOLD, "4H", side=side, filt=filt), ctx)
        assert ex.entries.bar.tolist() == ([60, 80, 100] if side == "LS" else [60, 100])
        r = run(ctx, ex)
        if side == "LO":
            assert trades(r) == [(1, 240 * 61, 240 * 81, "signal"), (1, 240 * 101, last, "end")]
            continue
        e = 240 * 81
        stop = o[e] + 2.0 * np.asarray(ctx.atr("4H", 14))[80]          # the short: the bid fill + S2
        j = e + int(np.argmax(m1["h"][e:] + sp >= stop))                 # its stop triggers on the ask high
        why = "gap stop" if o[j] + sp >= stop else "stop"
        assert trades(r) == [(1, 240 * 61, e, "signal"), (-1, e, j, why), (1, 240 * 101, last, "end")]
        x = r.trades.exit.iloc[1]
        assert np.isclose(x, (o[j] + sp if why == "gap stop" else stop) + sp, rtol=0, atol=1e-9)    # + slippage
        assert r.trades.r.iloc[1] < -1.0                                  # a full stop and its slippage: below -1R


def test_c_the_exit_variants_xt2_xt3_xbe():
    """4.5 on the 4H rows: XT2 / XT3 a target at 2 x / 3 x the initial risk from the fill (a limit), XBE the stop at the
    fill once the bid high has gone 1R in favour (from the next M1 bar; that bar's open below the fill is a gap
    stop)."""
    m1 = m1_flat(240)                                   # 60 4H bars
    spike = 240 * 25 + 100
    m1["h"][spike] = 100.20                             # the long's fill 100.02, 1R = 0.08: XT2 100.18, XT3 100.26
    last = len(m1["t"]) - 1
    want = {"XT2": [(1, 240 * 21, spike, "target"), (-1, 240 * 41, last, "end")],
            "XT3": [(1, 240 * 21, 240 * 41, "signal"), (-1, 240 * 41, last, "end")],
            "XBE": [(1, 240 * 21, spike + 1, "gap stop"), (-1, 240 * 41, last, "end")]}
    for side in ("LS", "LO"):
        for x, tr in want.items():
            ctx = market(m1)
            n = len(ctx.bars("4H"))
            R.use_series(ctx, "4H", hand_smb(n, (20,), (40,)))
            ex = R.build(row(GOLD, "4H", side=side, exit=x), ctx)
            atr = np.asarray(ctx.atr("4H", 14))
            E = ex.entries
            assert same(E.stop_dist, 2.0 * atr[E.bar])
            if x == "XBE":
                assert np.isnan(E.target_r).all() and (E.be_r == 1.0).all()
            else:
                assert (E.target_r == {"XT2": 2.0, "XT3": 3.0}[x]).all() and np.isnan(E.be_r).all()
            r = run(ctx, ex)
            assert trades(r) == (tr if side == "LS" else tr[:1]), (side, x)
            t0 = r.trades.iloc[0]
            if x == "XT2":
                assert np.isclose(t0.exit, t0.entry + 2.0 * 2.0 * atr[20], rtol=0, atol=1e-9)
            if x == "XBE":                                  # the break-even stop gapped: the open, less a spread
                assert np.isclose(t0.exit, m1["o"][spike + 1] - m1["spread_mean"][spike + 1], rtol=0, atol=1e-12)


def test_c_smb_x1_trades_the_plan_levels_and_drops_entries_beyond_them():
    """SMB-X1 (6.6; XP with SP, 4.1, 4.4): the stop at SL and the target at TP, absolute levels from the fill, out also
    at the opposite event; an entry whose fill is at or beyond its target or its stop is dropped and makes nothing
    busy; R is measured on |fill - SL|, R14 on 2 x ATR(14)."""
    m1 = m1_flat(120)
    m1["h"][60 * 25 + 30] = 100.35                      # reaches the first long's TP (100.30)
    m1["l"][60 * 45 + 30] = 99.65                       # the short's TP (99.70): the ask low 99.67 reaches it
    levels = {20: (100.30, 100.20, 100.10, 99.80), 40: (99.70, 99.80, 99.90, 100.10),
              60: (100.01, 100.008, 100.004, 99.50),      # TP below the fill (100.02): dropped
              70: (100.50, 100.40, 100.30, 100.05),       # SL above the fill: dropped
              80: (100.50, 100.40, 100.30, 99.50), 90: (99.00, 99.30, 99.60, 101.00)}
    last = len(m1["t"]) - 1
    for side in ("LS", "LO"):
        ctx = market(m1)
        n = len(ctx.bars("1H"))
        R.use_series(ctx, "1H", hand_smb(n, (20, 60, 70, 80), (40, 90), levels))
        v = row(GOLD, "1H", "SMB-X1", side, "F0", "XP", "SP")
        ex = R.build(v, ctx)
        E = ex.entries
        i20 = int(np.flatnonzero(E.bar == 20)[0])
        assert (E.stop_level[i20], E.target_level[i20]) == (99.80, 100.30) and np.isnan(E.stop_dist).all()
        r = run(ctx, ex)
        if side == "LS":
            assert trades(r) == [(1, 60 * 21, 60 * 25 + 30, "target"), (-1, 60 * 41, 60 * 45 + 30, "target"),
                                 (1, 60 * 81, 60 * 91, "signal"), (-1, 60 * 91, last, "end")]
        else:
            assert trades(r) == [(1, 60 * 21, 60 * 25 + 30, "target"), (1, 60 * 81, 60 * 91, "signal")]
        assert r.counts["dropped_target"] == 1 and r.counts["dropped_stop"] == 1 and r.counts["busy"] == 0
        tr = r.trades
        atr = np.asarray(ctx.atr("1H", 14))
        assert tr.exit.iloc[0] == 100.30 and np.isclose(tr.r.iloc[0], (100.30 - tr.entry.iloc[0])
                                                         / (tr.entry.iloc[0] - 99.80), rtol=1e-12)
        assert np.isclose(tr.r14.iloc[0], (100.30 - tr.entry.iloc[0]) / (2.0 * atr[20]), rtol=1e-12)
        if side == "LS":
            assert tr.exit.iloc[1] == 99.70 and np.isclose(tr.pnl.iloc[1], 100.00 - 99.70, rtol=1e-12)


def test_c_smb_x3_three_legs_at_tp2_tp1_and_tp():
    """SMB-X3 (6.6): three equal legs of one third with the targets TP2, TP1 and TP and the stop SL, out also at the
    opposite event; one trade row per position, its P/L the legs' weighted sum; an entry whose fill is at or beyond any
    of the three targets is dropped (4.1)."""
    m1 = m1_flat(240)
    spike = 240 * 25 + 100
    m1["h"][spike] = 100.25                             # TP2 100.10 and TP1 100.20 are reached, TP 100.30 is not
    levels = {20: (100.30, 100.20, 100.10, 99.80), 40: (99.70, 99.80, 99.90, 100.20),
              50: (100.50, 100.40, 100.01, 99.50)}        # TP2 below the fill (100.02): the entry is dropped
    for side in ("LS", "LO"):
        ctx = market(m1)
        n = len(ctx.bars("4H"))
        R.use_series(ctx, "4H", hand_smb(n, (20, 50), (40,), levels))
        ex = R.build(row(GOLD, "4H", "SMB-X3", side, "F0", "XP", "SP"), ctx)
        assert [g.weight for g in ex.legs] == [1 / 3] * 3 and sum(g.weight for g in ex.legs) == 1.0
        i20 = int(np.flatnonzero(ex.entries.bar == 20)[0])
        assert [float(np.asarray(g.target_level)[i20]) for g in ex.legs] == [100.10, 100.20, 100.30]
        assert ex.entries.stop_level[i20] == 99.80
        r = run(ctx, ex)
        want = [(1, 240 * 21, 240 * 41, "signal")] + ([(-1, 240 * 41, 240 * 51, "signal")] if side == "LS" else [])
        assert trades(r) == want and r.counts["dropped_target"] == 1
        t0 = r.trades.iloc[0]
        assert t0.reasons == "target|target|signal"
        fill = t0.entry
        assert np.isclose(t0.pnl, ((100.10 - fill) + (100.20 - fill) + (m1["o"][240 * 41] - fill)) / 3, rtol=1e-12)
        legs = [p for _, p in r.legs]
        assert [int(p.xix[0]) for p in legs] == [spike, spike, 240 * 41]


def test_c_smb_ch_trades_its_channel_breaks():
    """SMB-CH (6.6) on a hand-built market whose hourly level steps up at hour 60 (a close above the highest high of
    the 50 bars before) and down at hour 130 (below the lowest low): the base set's protocol on those two events."""
    m1 = m1_levels([100.00] * 60 + [100.05] * 70 + [100.02] * 70)
    ctx = market(m1)
    e = R.channel(ctx, "1H")
    assert np.flatnonzero(e["buy"]).tolist() == [60] and np.flatnonzero(e["sell"]).tolist() == [130]
    last = len(m1["t"]) - 1
    r = run(ctx, R.build(row(GOLD, "1H", "SMB-CH"), ctx))
    assert trades(r) == [(1, 60 * 61, 60 * 131, "signal"), (-1, 60 * 131, last, "end")]
    tr = r.trades
    assert [round(x, 10) for x in tr.entry] == [100.07, 100.02] and [round(x, 10) for x in tr.exit] == [100.02, 100.04]
    r = run(ctx, R.build(row(GOLD, "1H", "SMB-CH", "LO"), ctx))
    assert trades(r) == [(1, 60 * 61, 60 * 131, "signal")]


def test_c_the_claim_market_rows_v_and_k_build_and_run():
    """6.11: V(SMB) and K(SMB) on a claim market (its own contract and tick volume): K's entries are V's that ADX20
    allows."""
    mk = walk(200, 13, symbol="EURUSDm", base=1.1, sp=0.00002)
    ctx = S.Context3(mk)
    v, k = R.variants("EURUSDm")
    ev, ek = R.build(v, ctx), R.build(k, ctx)
    al, _ = F3.allow(ctx, "4H", "ADX20")
    assert len(ev.entries) >= 6
    assert ek.entries.bar.tolist() == ev.entries.bar[al[ev.entries.bar]].tolist()
    for ex in (ev, ek):
        r = run(ctx, ex)
        assert len(r.trades) > 0 and np.isfinite(r.trades.r14).all() and r.m.k == 1000.0


# ───────────────────────────── (d) every row through the shim ─────────────────────────────

@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_d_every_row_builds_and_runs_at_three_costs(symbol, gold, btc):
    ctx = gold if symbol == GOLD else btc
    mk = ctx.mk
    a_s, z_s = int(mk.t[0]), int(mk.t[-1]) + 60
    traded = 0
    for v in R.variants(symbol):
        ex = R.build(v, ctx)
        assert isinstance(ex, C.SignalExec) and ex.tf == v.tf and ex.label == v.id
        assert dict(ex.tokens) == {k: v.params[k] for k in ("side", "filter", "exit", "stop")}
        x1 = None
        for cost in (1.0, 1.5, 2.0):
            r = S.run_exec3(mk, ex, a_s, z_s, cost)
            s = S.scores3(r, x1=x1 if cost == 2.0 else None, inputs=C.score_inputs(ex))
            x1 = r if cost == 1.0 else x1
            assert s["trades"] == len(r.trades) and np.isfinite(r.trades.r14).all(), v.id
            assert s["events"] == C.events_in(ex, ctx.bars(v.tf), a_s, z_s), v.id
        traded += len(r.trades) > 0
    assert traded >= 60


# ───────────────────────────── (e) causality (7.5 item 2) ─────────────────────────────

CAUSAL = (("1H", "SMB", "LS", "F0", "X0", "S2"), ("1H", "SMB", "LO", "STH", "X0", "S2"),
          ("4H", "SMB", "LS", "E200", "X0", "S2"), ("4H", "SMB", "LS", "F0", "XT2", "S2"),
          ("4H", "SMB", "LO", "ADX20", "XBE", "S2"), ("1H", "SMB-X1", "LS", "F0", "XP", "SP"),
          ("4H", "SMB-X1", "LO", "F0", "XP", "SP"), ("4H", "SMB-X3", "LS", "F0", "XP", "SP"),
          ("1H", "SMB-CH", "LS", "F0", "X0", "S2"), ("4H", "SMB-CH", "LO", "F0", "X0", "S2"),
          ("4H", "SMB", "LS", "VOL", "X0", "S2"), ("4H", "SMB", "LS", "ADX20GE", "X0", "S2"),
          ("4H", "SMB", "LS", "ADX20", "XT3", "S2"), ("1H", "SMB", "LS", "D50", "X0", "S2"),
          ("4H", "SMB", "LO", "F2-1D", "X0", "S2"))


@pytest.mark.parametrize("tokens", CAUSAL, ids=lambda t: "|".join(t))
def test_e_every_rule_kind_is_causal_on_a_synthetic_market(tokens, gold):
    v = row(GOLD, *tokens)
    mk = gold.mk
    full = R.build(v, gold)
    assert len(full.entries) >= 5
    C.assert_causal(mk, lambda c: R.build(v, c), samples=3)
    C.assert_causal(mk, lambda c: R.build(v, c), at=full.entries.bar[::max(1, len(full.entries) // 4)].tolist())


@pytest.mark.parametrize("rule, side, filt, exit, stop", [("SMB", "LS", "F0", "X0", "S2"),
                                                         ("SMB-X1", "LS", "F0", "XP", "SP"),
                                                         ("SMB-CH", "LO", "F0", "X0", "S2"),
                                                         ("SMB", "LO", "VOL", "X0", "S2")])
def test_e_the_1d_rows_are_causal_at_every_entry(rule, side, filt, exit, stop, gold_d1):
    v = row(GOLD, "1D", rule, side, filt, exit, stop)
    full = R.build(v, gold_d1)
    assert len(full.entries) >= 3
    C.assert_causal(gold_d1.mk, lambda c: R.build(v, c), at=full.entries.bar.tolist())


def test_e_btc_vol_reads_the_binance_volume_causally(btc):
    v = row(BTC, "4H", filt="VOL")
    full = R.build(v, btc)
    assert len(full.entries) >= 5
    C.assert_causal(btc.mk, lambda c: R.build(v, c), samples=3)        # the cut keeps the klines (Context3)


def test_e_the_look_ahead_pivot_reading_is_caught(gold):
    """The port's look-ahead reading (pivots installed on their own bar, 25 bars early) as a rule: the truncation test
    finds it, where the module's own build passes at the same bars."""
    v = row(GOLD, "4H")

    def peek(c):
        b = c.bars("4H")
        o = A.smb(b.o, b.h, b.l, b.c, pivot_bar="candidate")
        return C.exec_of(c, v, o["high_broken"], o["low_broken"])
    full = peek(gold)
    at = full.entries.bar[::3].tolist()
    bad = C.truncation_check(gold.mk, peek, at=at)
    assert bad and "entries.bar" in {m.what for m in bad}
    assert C.truncation_check(gold.mk, lambda c: R.build(v, c), at=at) == []


REAL_ROWS = ("{s}|1H|SMB|SMB|LS|F0|X0|S2", "{s}|4H|SMB|SMB|LS|ADX20|XBE|S2", "{s}|4H|SMB|SMB-X1|LS|F0|XP|SP",
             "{s}|4H|SMB|SMB-X3|LO|F0|XP|SP", "{s}|1D|SMB|SMB-CH|LS|F0|X0|S2", "{s}|4H|SMB|SMB|LO|VOL|X0|S2")


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_e_real_markets_truncation_through_the_lock(symbol):
    """7.5 item 2's "sampled bars of the real ones": one row of each rule kind on the shim's market from the data start
    to 2026-11-13 (BTC with its Binance klines), decisions unchanged when the bars after t are removed. Run only through
    heavy.sh with TRADEIQ3_REAL_SMB=1; ``values=False``, so a failure says only that it failed (3.4, 11 item 9). Any
    error, ``load3``'s included, is reported by the row (or "load3") and its type only, once, after the loop and
    outside every ``except`` block: no traceback, no argument of the frame that raised it (the bars of the whole
    span), no chained message. A missing store skips."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"the real-market truncation check: run it through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    failed = []
    try:
        mk = S.load3(symbol)
    except FileNotFoundError:                     # its message names store months: a skip prints none of it
        pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    except Exception as e:                        # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
        failed.append(f"load3 ({type(e).__name__})")
    else:
        canon = {v.id: v for v in R.variants(symbol)}
        for pat in REAL_ROWS:
            v = canon[pat.format(s=symbol)]
            try:
                C.assert_causal(mk, lambda c, v=v: R.build(v, c), values=False, samples=3)
            except Exception as e:                # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
                failed.append(f"{v.id} ({type(e).__name__})")
        del mk
    if failed:                                    # outside the handlers: nothing chained, no traceback, no funcargs
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)} (values=False: nothing more is "
                    "printed; PREREG 3.4, 11 item 9)", pytrace=False)


# ───────────────────────────── (f) the claims (8.1-8.3) ─────────────────────────────

def test_f_whipsaw_stretches_by_hand():
    n = 100
    mask = np.zeros(n, bool)
    mask[10:90] = True
    ev = np.zeros(n, bool)
    ev[[12, 15, 20]] = True                     # the runs [j, j + 19] holding all three: j = 10 .. 12 (the mask's first
    ev[[60, 79]] = True                         # bar is 10); 60 and 79 lie 19 apart: one run holds both, 2 events
    st = R.whipsaw_stretches(ev, mask)
    assert st.tolist() == [[10, 31]]            # runs [10, 29], [11, 30], [12, 31] merged
    ev[62] = True                               # now the run [60, 79] holds three
    assert R.whipsaw_stretches(ev, mask).tolist() == [[10, 31], [60, 79]]
    ev2 = np.zeros(n, bool)
    ev2[[30, 31, 32, 52, 53, 54]] = True        # runs at 13 .. 30 and 35 .. 52: they share bars 35 .. 49, one stretch
    assert R.whipsaw_stretches(ev2, mask).tolist() == [[13, 71]]
    ev3 = np.zeros(n, bool)
    ev3[[30, 31, 32, 51, 52, 53]] = True        # runs 13 .. 30 and 34 .. 51: [13, 49] and [34, 70] overlap too
    assert R.whipsaw_stretches(ev3, mask).tolist() == [[13, 70]]
    ev4 = np.zeros(n, bool)
    ev4[[29, 30, 31, 70, 71, 72]] = True        # runs 12 .. 29 -> [12, 48]; 53 .. 70 -> [53, 89]: apart
    assert R.whipsaw_stretches(ev4, mask).tolist() == [[12, 48], [53, 89]]
    assert R.whipsaw_stretches(ev, np.zeros(n, bool)).shape == (0, 2)
    gap = mask.copy()
    gap[50] = False
    with pytest.raises(ValueError):
        R.whipsaw_stretches(ev, gap)


def claim55_plain(ctx, a, z):
    """Claim 55 transcribed with loops: the 4H bars decided in [a, z), every run of 20 of them, ST's flips, SMB's
    events and spans."""
    b = ctx.bars("4H")
    a_s, z_s = M.s_of(a), M.s_of(z)
    idx = [i for i in range(len(b)) if b.tc[i] > a_s and b.ex[i] < len(b.m1_t) and b.m1_t[b.ex[i]] < z_s]
    st = ST.st(b.o, b.h, b.l, b.c)
    st_ev = st["buy"] | st["sell"]
    o = A.smb(b.o, b.h, b.l, b.c)
    smb_ev = o["high_broken"] | o["low_broken"]
    runs = [(idx[j], idx[j + 19]) for j in range(len(idx) - 19) if sum(st_ev[idx[j]:idx[j + 19] + 1]) >= 3]
    stretches = []
    for s0, s1 in runs:
        if stretches and s0 <= stretches[-1][1]:
            stretches[-1][1] = s1
        else:
            stretches.append([s0, s1])
    quiet = sum(1 for s0, s1 in stretches if not smb_ev[s0:s1 + 1].any())
    spans = [int(o["length"][i]) for i in idx if smb_ev[i]]
    return len(stretches), quiet, spans


@pytest.mark.parametrize("first, last", [(60, -1), (90, -40), (330, -200)])
def test_f_claim55_counts_equal_a_plain_transcription(chop, first, last):
    b = chop.bars("4H")
    a, z = str(M.utc(int(b.t[first]))), str(M.utc(int(b.tc[last])))
    x = R.claim55_stats(chop, a, z)
    n, q, spans = claim55_plain(chop, a, z)
    assert (x["stretches"], x["quiet"]) == (n, q) and n >= 2
    assert x["smb_events"] == len(spans) and x["span_median"] == float(np.median(spans)) and x["span_min"] >= 26
    assert x["bars"] == int(R.decided(b, a, z).sum())
    st = x["stretch_bars"]
    assert (st[:, 1] - st[:, 0] >= 19).all() and (st[1:, 0] > st[:-1, 1]).all()     # runs of 20, merged, apart
    if (first, last) == (60, -1):
        assert n == 5 and 0 < q < n                       # quiet and non-quiet stretches both occur here


def test_f_the_skip_gate_is_seeded_as_8_2_says_and_gates_the_entry_only():
    vid = "XAUUSDm|4H|SMB|SMB|LS|F0|X0|S2"
    n = 300
    rng = np.random.default_rng(1)
    buy = rng.random(n) < 0.05
    sell = ~buy & (rng.random(n) < 0.05)
    ev = np.flatnonzero(buy | sell)
    for d in (0, 1, 999):
        gl, gs = R.skip_gate(vid, buy, sell, d)
        mine = np.random.default_rng([20261128, zlib.crc32(vid.encode("utf-8")), d])
        keep = mine.random(len(ev)) < 0.5
        assert same(gl[ev], keep) and same(gs, gl) and gl[np.setdiff1d(np.arange(n), ev)].all()
        assert not gl.flags.writeable
    assert not same(R.skip_gate(vid, buy, sell, 0)[0], R.skip_gate(vid, buy, sell, 1)[0])
    kept = np.mean([R.skip_gate(vid, buy, sell, d)[0][ev].mean() for d in range(200)])
    assert 0.45 < kept < 0.55
    for bad in (-1, 1.0, True):
        with pytest.raises(ValueError):
            R.skip_gate(vid, buy, sell, bad)
    # on a hand-built market: the skipped sell of bar 40 still closes the long, and the row is flat until bar 60
    m1 = m1_flat(120)
    ctx = market(m1)
    nb = len(ctx.bars("1H"))
    R.use_series(ctx, "1H", hand_smb(nb, (20, 60), (40,)))
    v = row(GOLD, "1H")
    g = np.ones(nb, bool)
    g[40] = False
    r = run(ctx, R.build(v, ctx, gate=(np.ones(nb, bool), g)))
    assert trades(r) == [(1, 60 * 21, 60 * 41, "signal"), (1, 60 * 61, len(m1["t"]) - 1, "end")]


def test_f_claim56_draws_are_executed_by_the_harness(gold):
    v = row(GOLD, "4H")
    b = gold.bars("4H")
    a, z = str(M.utc(int(b.t[100]))), str(M.utc(int(b.tc[-1])))
    x = R.claim56_stats(gold, v, a, z, draws=8)
    ex = R.build(v, gold)
    r0 = S.run_exec3(gold.mk, ex, a, z, 1.0)
    R0 = r0.trades.r.to_numpy()
    assert x["trades"] == len(R0) >= 8 and np.isclose(x["total_r"], R0.sum())
    assert np.isclose(x["best5_r"], np.sort(R0)[::-1][:5].sum())
    assert np.isclose(x["best5_share"], x["best5_r"] / x["total_r"]) if x["total_r"] > 0 else np.isnan(x["best5_share"])
    for d in range(8):
        rd = S.run_exec3(gold.mk, R.build(v, gold, gate=R.skip_gate(v.id, ex.buy, ex.sell, d)), a, z, 1.0)
        assert x["draw_totals"][d] == R.total_r(rd)
    assert x["draws_le0"] == int((x["draw_totals"] <= 0).sum()) and x["share_le0"] == x["draws_le0"] / 8
    assert len(set(np.round(x["draw_totals"], 9))) > 1                  # the draws differ


def hand_trades(rows, tc):
    """Trades of the harness's shape (the columns the episode check reads) from (side, decided at, entry, exit,
    hold days, R, reason) rows; ``tc``: the close times of the bars, one per row in order."""
    cols = ("side", "entry", "exit", "hold_h", "r", "reason")
    df = pd.DataFrame([dict(zip(cols, (r[0], r[2], r[3], 24.0 * r[4], r[5], r[6]))) for r in rows])
    df["bar"] = [int(np.searchsorted(tc, M.s_of(r[1]))) for r in rows]
    return df


def test_f_the_episode_check_of_claim_57():
    spec = R.EPISODES[57]
    tc = np.asarray([M.s_of(d) for d in ("2022-05-30", "2022-06-10", "2022-07-08", "2022-07-12", "2022-08-01")],
                    np.int64)
    good = [(1, "2022-05-30", 30000.0, 29000.0, 3.0, -1.0, "stop"),
            (-1, "2022-06-10", 27700.0, 22000.0, 27.0, 4.9, "signal"),
            (1, "2022-07-08", 21000.0, 20500.0, 0.6, -1.0, "stop")]
    x = R.episode_check(hand_trades(good, tc), tc, spec, BTC)
    assert x["holds"] and x["candidates"] == 1 and all(x["best"]["parts"].values())
    # each part on its own: a fill 3% away, a 40-day hold, an exit 3% away, R 5.7 (more than 1.125 from 4.5), and a
    # next trade that ends at a signal
    for i, (k, val) in enumerate((("entry", 28400.0), ("hold", 40.0), ("exit", 22800.0), ("r", 5.7))):
        rows = [list(t) for t in good]
        rows[1][{"entry": 2, "hold": 4, "exit": 3, "r": 5}[k]] = val
        x = R.episode_check(hand_trades([tuple(t) for t in rows], tc), tc, spec, BTC)
        part = {"entry": "fill", "hold": "hold", "exit": "exit", "r": "r"}[k]
        assert not x["holds"] and not x["best"]["parts"][part] and sum(x["best"]["parts"].values()) == 4, k
    rows = [list(t) for t in good]
    rows[2][6] = "signal"
    assert not R.episode_check(hand_trades([tuple(t) for t in rows], tc), tc, spec, BTC)["holds"]
    rows = [list(t) for t in good]
    rows[1][1] = "2022-07-08"                                # decided in July: no candidate
    tc2 = np.asarray([M.s_of(d) for d in ("2022-05-30", "2022-07-08", "2022-07-12")], np.int64)
    x = R.episode_check(hand_trades([tuple(t) for t in rows], tc2), tc2, spec, BTC)
    assert x["candidates"] == 0 and not x["holds"] and x["best"] is None
    assert R.episode_check(hand_trades(good, tc).iloc[:0], tc, spec, BTC)["holds"] is False


def evidence(ctxs, span, windows=("cw",)):
    return SimpleNamespace(symbols=list(ctxs), context=lambda s: ctxs[s], span=lambda w, s: span, windows=windows)


E1_NOTE = "information (8.1: the claims on e1)"      # reading 9: an e1 row's note starts so


def same_but_window(x, y) -> bool:
    """Two claim rows equal on every key but window, note and information (floats by value, two NaN equal)."""
    keys = set(x) - {"window", "note", "information"}
    if keys != set(y) - {"window", "note", "information"}:
        return False
    nan = lambda a: isinstance(a, float) and np.isnan(a)                       # noqa: E731
    return all(x[k] == y[k] or (nan(x[k]) and nan(y[k])) for k in keys)


def test_f_the_claim_extras_rows_on_a_synthetic_evidence(chop):
    gold = chop
    b = gold.bars("4H")
    span = (str(M.utc(int(b.t[60]))), str(M.utc(int(b.tc[-1]))))
    ev = evidence({GOLD: gold}, span)
    keys = {"claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start", "end",
            "information"}
    r55 = R.claim55(ev)
    assert [r["claim"] for r in r55] == [55, 55] and [r["class"] for r in r55] == ["M", "C"]
    x = R.claim55_stats(gold, *span)
    assert r55[0]["stretches"] == x["stretches"] > 0 and r55[0]["holds"] == (x["quiet"] > x["stretches"] / 2)
    assert r55[1]["holds"] is True and r55[1]["span_min"] >= 26                    # settled by the code
    r56 = R.claim56(ev, draws=4)
    assert [r["class"] for r in r56] == ["B", "B"] and r56[1]["draws"] == 4
    for r in r55 + r56:
        assert keys <= set(r) and r["symbol"] == GOLD and r["window"] == "cw"
        assert r["verdict"] in ("holds", "does not hold") or r["verdict"].startswith("cannot be tested here (")
        assert r["start"] >= span[0][:10] and r["end"][:10] <= span[1][:10]       # nothing outside the window
        assert r["information"] is False and not r["note"].startswith("information")   # reading 9: cw is graded
    # reading 9 (8.1): after both freezes the same table on e1 is information. A window named e1 over the same
    # synthetic span inside dv gives the same rows, marked information, each note starting with 8.1's words
    on_e1 = evidence({GOLD: gold}, span, windows=("e1",))
    e1 = R.claim55(on_e1) + R.claim56(on_e1, draws=4)
    assert len(e1) == 4 and all(r["window"] == "e1" and r["information"] is True for r in e1)
    for r, c in zip(e1, r55 + r56):
        assert r["note"] == f"{E1_NOTE}; {c['note']}" and same_but_window(r, c), r["part"]
    half = R.claim55(evidence({GOLD: gold}, span, windows=("cw-a",)))           # a half of cw: information too
    assert all(r["information"] is True and not r["note"].startswith("information") for r in half)
    assert R.claim57(ev) == []                                                   # the episode is BTC's
    # claim 57 on a BTC market that holds June 2022 (synthetic prices: the episode is not found, the row is made)
    mk = walk(61, 17, symbol=BTC, base=30000.0, sp=5.0, start=M.s_of("2022-05-01"))
    ev57 = evidence({BTC: S.Context3(mk)}, ("2022-05-01", "2022-07-01"))
    rows = R.claim57(ev57)
    assert len(rows) == 1 and rows[0]["class"] == "E" and rows[0]["holds"] is False and rows[0]["claim"] == 57
    assert rows[0]["verdict"] == "does not hold" and rows[0]["candidates"] >= 0
    assert rows[0]["information"] is False and keys <= set(rows[0])
    e1_57 = R.claim57(evidence({BTC: S.Context3(mk)}, ("2022-05-01", "2022-07-01"), windows=("e1",)))
    assert len(e1_57) == 1 and e1_57[0]["information"] is True and same_but_window(e1_57[0], rows[0])
    assert e1_57[0]["note"] == f"{E1_NOTE}; {rows[0]['note']}"
    rows = R.claim57(evidence({BTC: S.Context3(mk)}, ("2022-05-01", "2022-06-20")))
    assert rows[0]["holds"] is None and rows[0]["verdict"].startswith("cannot be tested here")


# PREREG 3.3: the tests "drive every guarded entry point of 4.1, each claim extra and the placebo with e0, e1, e2 and
# the forward window": refused while either FINALISTS.md is missing or does not match, open once both match
SEALED = ("e0", "e1", "e2", "fwd")


@pytest.fixture
def folders(tmp_path, monkeypatch):
    """Both studies' folders as the shim's guard reads them: empty tmp folders, so the seal is closed whatever the
    repository holds (``freeze_both`` opens it). The one monkeypatching of this file, the one the study's static scan
    allows a test (the guard's two folders, ``STUDY_DIR`` and ``ROUND2_DIR``)."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    return SimpleNamespace(s4=s4, r2=r2)


def freeze_both(f) -> None:
    """Both tmp folders frozen: FINALISTS.md and a matching FINALISTS.md.sha256 (PREREG 7.5)."""
    for d in (f.s4, f.r2):
        text = "# Finalists\n\nFinalists: 0\n"
        (d / "FINALISTS.md").write_text(text, encoding="utf-8")
        (d / "FINALISTS.md.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "  FINALISTS.md\n")


def windows_of(symbol):
    """The sealed windows the plan defines for ``symbol`` (e2 is gold's only, 3.1)."""
    return tuple(w for w in SEALED if w != "e2" or symbol == GOLD)


def on(ctxs, windows, span=None):
    """The driver's evidence on ``windows``; without ``span`` the extras take the windows' own spans (window_span3)."""
    ev = SimpleNamespace(symbols=list(ctxs), context=lambda s: ctxs[s], windows=tuple(windows))
    if span is not None:
        ev.span = lambda w, s: span
    return ev


def test_f_claim55_refuses_every_sealed_window_before_both_freezes_and_opens_after(gold, btc, folders):
    """3.3 on claim 55's extra: its counts pass the shim's score guard before any bar is read, so before both freezes
    e0, e1, e2 (gold) and the forward window raise SealedError, through ``claim55_stats`` and through ``claim55`` on the
    windows' own spans, while cw still runs. Once both folders are frozen the same calls give the two rows (no bar of
    these 2021-2022 markets is decided inside those windows, so neither part can be tested there)."""
    assert not S.both_frozen()
    with pytest.raises(ValueError):
        S.window_span3("e2", BTC)                                    # e2 is gold's only
    for s, ctx in ((GOLD, gold), (BTC, btc)):
        for w in windows_of(s):
            with pytest.raises(S.SealedError):
                R.claim55_stats(ctx, *S.window_span3(w, s))
            with pytest.raises(S.SealedError):
                R.claim55(on({s: ctx}, (w,)))
        assert [r["window"] for r in R.claim55(on({s: ctx}, ("cw",)))] == ["cw", "cw"]
    freeze_both(folders)
    assert S.both_frozen()
    for s, ctx in ((GOLD, gold), (BTC, btc)):
        for w in windows_of(s):
            rows = R.claim55(on({s: ctx}, (w,)))
            assert [(r["claim"], r["window"], r["symbol"]) for r in rows] == [(55, w, s)] * 2
            assert all(r["holds"] is None and r["start"] == r["end"] == "" for r in rows), w
            assert all(r["information"] is True and r["note"].startswith(E1_NOTE) is (w == "e1") for r in rows), w
            assert R.claim55_stats(ctx, *S.window_span3(w, s))["bars"] == 0


@pytest.fixture(scope="module")
def gold_2020():
    """Gold-like bars from 2020-06-01 to 2020-12-18 (synthetic): a span inside e1 that the market holds, so that an
    extra can execute there once both folders are frozen."""
    return S.Context3(walk(200, 9, start=M.s_of("2020-06-01")))


def test_f_claim56_refuses_every_sealed_window_before_both_freezes_and_opens_after(gold, gold_2020, folders):
    """3.3 on claim 56's extra, which executes V(SMB) through the shim's ``run_exec3``: before both freezes every
    sealed window of gold raises SealedError (on its own span, and on a span inside e1 that the evidence gives and the
    market holds); once both folders are frozen the e1 span gives the two rows."""
    inside = ("2020-09-01", "2020-12-01")                                    # inside e1 (2018-11-13 to 2021-01-01)
    for w in windows_of(GOLD):
        with pytest.raises(S.SealedError):
            R.claim56(on({GOLD: gold}, (w,)), draws=2)
    with pytest.raises(S.SealedError):
        R.claim56(on({GOLD: gold_2020}, ("e1",), inside), draws=2)
    freeze_both(folders)
    rows = R.claim56(on({GOLD: gold_2020}, ("e1",), inside), draws=2)
    assert [(r["claim"], r["window"], r["class"]) for r in rows] == [(56, "e1", "B")] * 2 and rows[1]["draws"] == 2
    assert all(r["start"] == "" or inside[0] <= r["start"][:10] <= r["end"][:10] <= inside[1] for r in rows)
    assert all(r["information"] is True and r["note"].startswith(f"{E1_NOTE}; ") for r in rows)     # reading 9


def test_f_claim57_computes_nothing_on_a_sealed_window(btc, gold, folders):
    """3.3 on claim 57's extra: no sealed window of BTC (e0, e1, fwd) holds the episode's June 2022, so before both
    freezes, as after, each gets one row that cannot be tested there, from the dates alone; nothing is executed (any
    ``run_exec3`` on these spans would raise SealedError while the seal is closed). e2 is not BTC's; gold has no claim
    57 row."""
    want = "cannot be tested here (the episode lies outside the window)"
    for frozen in (False, True):
        if frozen:
            freeze_both(folders)
        assert S.both_frozen() is frozen
        for w in windows_of(BTC):
            rows = R.claim57(on({BTC: btc}, (w,)))
            assert len(rows) == 1 and rows[0]["window"] == w and rows[0]["holds"] is None, w
            assert rows[0]["verdict"] == want and rows[0]["start"] == rows[0]["end"] == "", w
            assert rows[0]["information"] is True and (rows[0]["note"] == E1_NOTE) is (w == "e1"), w
        with pytest.raises(ValueError):
            R.claim57(on({BTC: btc}, ("e2",)))
        assert R.claim57(on({GOLD: gold}, ("e1",))) == []


# ───────────────────────────── (g) words, warm, hygiene ─────────────────────────────

def test_g_every_row_reads_in_words():
    for s in C.GRID_SYMBOLS:
        for v in R.variants(s):
            text = R.describe(v)
            p = v.params
            assert R.SIGNAL_WORDS[p["rule"]] in text and C.STOP_WORDS[p["stop"]] in text, v.id
            assert C.EXIT_WORDS[p["exit"]] in text and C.SIDE_WORDS[p["side"]] in text, v.id
            assert C.FILTER_WORDS[p["filter"]] in text and f"{v.tf} bars" in text, v.id
            assert ("Status:" in text) is (p["status"] != "eligible"), v.id
            assert ("Binance BTCUSDT" in text) is (p["filter"] == "VOL" and s == BTC), v.id
    x3 = R.describe(row(GOLD, "4H", "SMB-X3", "LS", "F0", "XP", "SP"))
    assert "0.03 lot per unit" in x3 and "TP2" in x3 and "a sensitivity" in x3
    assert "TP = L + v / 3" in R.describe(row(GOLD, "1D", "SMB-X1", "LO", "F0", "XP", "SP"))
    assert "50 bars" in R.describe(row(GOLD, "4H", "SMB-CH"))
    assert "gold's tick volume" in R.describe(row(GOLD, "4H", filt="VOL"))
    assert "XAGUSDm tick volume" in R.describe(C.transfer_variant(row(BTC, "4H", filt="VOL"), "XAGUSDm"))


def test_g_warm_fills_the_cache_that_build_reads(gold):
    ctx = S.Context3(gold.mk)
    vs = [v for v in R.variants(GOLD) if v.tf == "4H"]
    R.warm(ctx, vs + R.variants("EURUSDm"))                          # another symbol's rows are left alone
    s, e = R.series(ctx, "4H"), R.channel(ctx, "4H")
    assert R.series(ctx, "4H") is s and R.channel(ctx, "4H") is e
    assert R.build(vs[0], ctx).entries.bar.tolist() == R.build(vs[0], gold).entries.bar.tolist()
    with pytest.raises(ValueError):
        R.build(R.variants(BTC)[0], ctx)                             # a row of another symbol


FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}
INJECTABLE = ("STUDY_DIR", "ROUND2_DIR")       # the guard's folders a test may point elsewhere (static scan, rule 3)


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_smb.py", "tests/test_tradeiq3_rules_smb.py"])
def test_g_no_loader_or_scorer_of_studies_1_2_is_called(path):
    """PREREG 3.3: study 4's code calls no loader or scorer of tradeiq_market, tradeiq2_market, external or store, and
    assigns to no module attribute of theirs (the shim's static test is the study's; this is the module's own). No
    monkeypatching either, but the one the static scan allows a test: ``monkeypatch.setattr(S, "STUDY_DIR" |
    "ROUND2_DIR", ...)``, the guard's two folders (the sealed-window tests of the claim extras, 3.3)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    mods = {"M", "TM", "X", "store", "M2", "F2", "external", "tradeiq_market", "tradeiq2_market"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in mods:
                assert node.func.attr not in FORBIDDEN, f"{path}:{node.lineno}: {node.func.value.id}.{node.func.attr}"
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "monkeypatch":
                folders = (path.startswith("tests/") and node.func.attr == "setattr" and len(node.args) >= 2
                           and isinstance(node.args[0], ast.Name) and node.args[0].id == "S"
                           and isinstance(node.args[1], ast.Constant) and node.args[1].value in INJECTABLE)
                if not folders:
                    raise AssertionError(f"{path}:{node.lineno}: monkeypatch")
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id in mods:
                    raise AssertionError(f"{path}:{node.lineno}: assigns {tgt.value.id}.{tgt.attr}")
