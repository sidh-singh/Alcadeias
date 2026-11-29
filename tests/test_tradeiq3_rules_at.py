"""
AlphaTrend's rule module (``backtesting/research/tradeiq3_rules_at.py``): the rows of PREREG 6.8 with their tokens,
statuses and counts (6.12), the series they read (3.5), their Execs under the video's protocol (4.2) with the exit and
stop tokens of 4.5, and their causality (7.5 item 2).

(a) The grid: every row of 6.8's table, written here from the plan's text, and nothing else (76 on gold, 78 on BTC,
    none on the claim markets); ``C.check_counts`` on all six grid symbols; the ids, statuses, series and volume
    sources; the reads of 3.5 per row and 6.12's split of the eligible rows (2 not examinable: the 1D E200 rows).
(b) Hand-made bars with an injected AlphaTrend output (port A's contract, set through the Context's cache, so every
    event, line and price is known by hand), one test per row family of 6.8, every trade checked exactly through the
    shim's ``run_exec3``: the base set (a label opens, the opposite label exits and reverses, a same-side label is
    busy, LO, the S2 stop and then flat until the next label, a filter that refuses the short while the sell label
    still exits, the 4H and 1D fills); the exits (XT2, XT3, XBE, XTL on the line for both sides, a crossed level);
    AT-C (the Confirmed alarms, not the labels); AT-X (XAX); AT-R (the RSI switch's labels); SA (the script's SMA(14)
    ATR, a candidate without it opening nothing); AT-ALT (a repeated label after a stop: AT re-enters, AT-ALT waits);
    AT-TICK (BTC's tick-volume labels, not the Binance ones).
(c) The wiring with the real port on synthetic markets: port A on 2.3's volume (gold's tick volume, BTC's Binance
    volume from synthetic klines, computed here independently), the RSI switch, the exports for the combo module;
    every row's Exec against an expectation built here from port A and 4.2 / 4.5 (not from ``signal_exec``); AT-ALT
    on a hand-built market whose real labels repeat a side; the series values (3.5's merge check) equal what the
    rows read.
(d) Causality: ``C.assert_causal`` on every rule kind and token (synthetic gold-like and BTC markets: the gold-like
    market keeps gold's weekends, so cuts fall at a weekend's close and at the Sunday stub a Monday 1D bar merges); a
    planted one-bar peek is caught.
(e) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check through the memory lock
    with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_AT=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_at.py -k real
(f) Words, refusals, the warm-up, 7.12's pairs (AT-R against AT), and (g) no loader or scorer of studies 1-2 here
    (PREREG 3.3).

Synthetic markets start on 2021-03-01, inside study 4's open span [2021-01-01, 2026-11-13), so the shim's guard
admits them; no store, no Binance file and no real-market P/L. Section (e) loads the real bars through the shim's
``load3`` and prints nothing but pass or fail (PREREG 3.4, 11 item 9).
"""

from __future__ import annotations

import ast
import os
from pathlib import Path

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_at as AT
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_at as A
from backtesting.research import tradeiq3_rules_common as C

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC = C.GOLD, C.BTC
MIN = {"1H": 60, "4H": 240, "1D": 1440}      # M1 bars per signal bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_AT"                 # the opt-in of section (e), run through heavy.sh

ROWS = {s: {v.id: v for v in A.variants(s)} for s in C.SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 5.4's common filter set and 6.8's table, restated from the plan's text
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
      "1D": ("F0", "E200", "F1", "ADX20", "D50")}


def plan_rows(symbol):
    """{id: status} of every row 6.8 gives ``symbol``."""
    rows = {}

    def add(tf, rule, side, filt, exit, stop, status):
        vid = f"{symbol}|{tf}|AT|{rule}|{side}|{filt}|{exit}|{stop}"
        assert vid not in rows
        rows[vid] = status
    for tf in ("1H", "4H", "1D"):                                    # AT, the base set: 38
        for side in ("LS", "LO"):
            for f in CF[tf]:
                add(tf, "AT", side, f, "X0", "S2", "eligible")
    for side in ("LS", "LO"):                                        # AT, the exits: 16
        for f in ("F0", "E200"):
            for x in ("XT2", "XT3", "XBE", "XTL"):
                add("4H", "AT", side, f, x, "S2", "eligible")
    for tf in ("1H", "4H", "1D"):
        for side in ("LS", "LO"):
            add(tf, "AT-C", side, "F0", "X0", "S2", "eligible")      # AT-C: 6
            add(tf, "AT", side, "F0", "XAX", "S2", "eligible")       # AT-X: 6 (its id is AT's with XAX)
            add(tf, "AT-R", side, "F0", "X0", "S2", "eligible")      # AT-R: 6
    for side in ("LS", "LO"):
        add("4H", "AT", side, "F0", "X0", "SA", "sensitivity")       # AT with its own SMA(14) ATR stop: 2
        add("4H", "AT-ALT", side, "F0", "X0", "S2", "sensitivity")   # AT-ALT: 2
        if symbol == BTC:
            add("4H", "AT-TICK", side, "F0", "X0", "S2", "sensitivity")   # AT-TICK: 2 (BTC only)
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_8s_table_and_nothing_else(symbol):
    vs = A.variants(symbol)
    want = plan_rows(symbol)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == len(want) == {GOLD: 76, BTC: 78}[symbol]                  # 6.8's total
    assert sum(1 for s in want.values() if s == "eligible") == 72               # "72 eligible"
    assert A.plan_counts(symbol) == {("AT", "eligible"): 72, ("AT", "sensitivity"): {GOLD: 4, BTC: 6}[symbol]}
    C.check_counts("at", symbol, vs)
    assert C.expected_rows("at", symbol) == {"eligible": 72, "sensitivity": {GOLD: 4, BTC: 6}[symbol]}
    for v in vs:
        p = v.params
        assert (v.symbol, v.family, v.script, p["module"], p["signal"]) == (symbol, "AT", "AT", "at", "at")
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
        rule = p["rule"]
        assert p["series"] == ({"AT-C": ("AT-C",), "AT-R": ("AT-R",), "AT-ALT": ("AT-ALT",)}.get(rule, ("AT",)))
        assert p["volume"] == ("tick" if rule == "AT-TICK" else "auto")
    v = C.video_ids(symbol, "at")
    assert v["K"] == f"{symbol}|4H|AT|AT|LS|E200|X0|S2" and set(v.values()) <= set(want)   # "K = E200. This is ours"


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS + C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_the_claim_and_transfer_markets(symbol):
    assert A.variants(symbol) == [] and A.plan_counts(symbol) == {}              # 6.11: ST and the six only
    if symbol in C.CLAIM_SYMBOLS:
        C.check_counts("at", symbol, [])
    with pytest.raises(ValueError):
        A.variants("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("at", s, A.variants(s))
    assert sum(len(A.variants(s)) for s in C.GRID_SYMBOLS) == 76 + 78


def test_a_the_reads_of_every_row():
    R = C.Read
    for symbol in C.SYMBOLS:
        for v in A.variants(symbol):
            reads = C.reads_of(v)
            rule, tf, filt = v.params["rule"], v.tf, v.params["filter"]
            assert reads[0] == R("ATR(14)", tf, "")                               # the S2 stop and R14
            sig = {"AT": R("AT", tf, "auto"), "AT-TICK": R("AT", tf, "tick"), "AT-C": R("AT-C", tf, "auto"),
                   "AT-R": R("AT-R", tf, ""), "AT-ALT": R("AT-ALT", tf, "auto")}[rule]
            assert reads[1] == sig
            own = () if filt == "F0" else tuple(R(k, t, "") for k, t in F3.series_of(filt, tf))
            assert reads[2:] == own                                               # XTL, XAX, SA read AT's own
            assert C.warmup(sig) == {"AT": 17, "AT-C": 18, "AT-R": 77, "AT-ALT": 17}[sig.key]   # 3.5's W
    alt, at = C.get("AT-ALT"), C.get("AT")                                        # derived from "AT: labels, line"
    assert alt.tfs == ("4H",) and alt.w == {"4H": at.w["4H"]} == {"4H": 17} and alt.compute is not None
    assert (alt.merge, alt.exact, alt.volume, alt.zero_run, alt.row) == (at.merge, at.exact, at.volume, at.zero_run,
                                                                         at.row) == (True, ("at",), True, 14, at.row)
    with pytest.raises(ValueError):
        C.warmup(C.Read("AT-ALT", "1H", "auto"))                                 # its rows are 4H only (6.8)
    assert C.get("AT-C").compute is not None and C.get("AT-R").compute is not None and not C.get("AT-R").volume


# 3.5's expected bar counts at the required windows' starts (gold e1 and e2, BTC e1); DATA.md's counts decide
BARS_AT_START = {GOLD: {"1H": 5700, "4H": 1450, "1D": 246}, BTC: {"1H": 7580, "4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_of_the_eligible_rows(symbol):
    """6.12: AT has 72 eligible rows per symbol, 70 selectable and 2 not examinable: the two 1D rows with E200 (EMA(200)
    of 1D needs 461 bars, 3.5). Every other eligible row's reads fit the bars expected before the required windows."""
    late = []
    for v in A.variants(symbol):
        if v.params["status"] != "eligible":
            continue
        if any(C.warmup(r) > BARS_AT_START[symbol][r.tf] for r in C.reads_of(v)):
            late.append(v.id)
    assert sorted(late) == sorted(f"{symbol}|1D|AT|AT|{s}|E200|X0|S2" for s in ("LS", "LO"))


# ───────────────────────────── hand-made bars and an injected AlphaTrend output ─────────────────────────────

def market(o, h, l, c, sp=0.02, symbol=GOLD, n=None, klines=None, t=None):
    """A shim market (``TMarket3``) of M1 bars, by default continuous from T0: signal bar b of tf holds minutes
    MIN[tf] b .. MIN[tf] (b + 1) - 1, so a decision at its close fills at minute MIN[tf] (b + 1) (the minute arithmetic
    holds only then); ``t``: the bars' own open times (a market with weekends, ``walk(..., weekends=True)``).
    ``klines`` (BTC): synthetic Binance 1h volumes, set as ``set_klines3`` sets them."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    k = len(o)
    tt = T0 + 60 * np.arange(k, dtype=np.int64) if t is None else np.asarray(t, np.int64)
    mk = S.TMarket3(symbol, {"t": tt, "o": o, "h": h, "l": l, "c": c,
                             "spread_mean": np.full(k, float(sp)), "n": np.ones(k) if n is None else np.asarray(n)})
    if klines is not None:
        hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange(len(klines), dtype=np.int64)
        mk._binance = {"t": hours, "volume": np.asarray(klines, np.float64), "off_hour": np.zeros(len(hours), bool)}
        mk.klines = {"root": "synthetic", "last_day": "2021-12-31"}
    return mk


def flat(nbars, tf, p=100.0, w=0.02):
    """M1 arrays of ``nbars`` bars of ``tf`` at one price: open = close = p, high p + w, low p - w (ATR(14) = 2w)."""
    k = nbars * MIN[tf]
    o = np.full(k, p)
    return [o, o + w, o - w, o.copy()]


def fake_at(n, buy=(), sell=(), cbuy=(), csell=(), line=None, atr=0.04):
    """An output of port A's contract (``tradeiq3_ind_at.KEYS``): the given labels (BUY / SELL, and the Potential
    alarms equal to them), Confirmed alarms, line and script ATR; every other key na / False."""
    out = {}
    for k in AT.KEYS:
        if k in AT.FLOAT_KEYS:
            out[k] = np.full(n, NAN)
        elif k in AT.INT_KEYS:
            out[k] = np.full(n, AT.NA_INT, np.int64)
        elif k == "color":
            out[k] = np.full(n, -1, np.int8)
        else:
            out[k] = np.zeros(n, bool)
    for key, bars in (("BUY", buy), ("potential_buy", buy), ("SELL", sell), ("potential_sell", sell),
                      ("confirmed_buy", cbuy), ("confirmed_sell", csell)):
        out[key][list(bars)] = True
    if line is not None:
        out["at"] = np.asarray(line, np.float64)
    out["atr"] = np.broadcast_to(np.asarray(atr, np.float64), (n,)).copy()
    return out


def inject(ctx, tf, out, volume="auto", switch="mfi"):
    got = ctx.get(A.MODULE, tf, A.port_params(volume, switch), lambda: out)
    assert got is out
    return out


def hand(arrays, tf, sp=0.02, symbol=GOLD, klines=None, **events):
    """The Context3 of the market of ``arrays`` with a fake AlphaTrend output injected on ``tf`` ("auto", MFI)."""
    ctx = S.Context3(market(*arrays, sp=sp, symbol=symbol, klines=klines))
    inject(ctx, tf, fake_at(len(ctx.bars(tf)), **events))
    return ctx


def run(ctx, ex, cost=1.0):
    mk = ctx.mk
    return S.run_exec3(mk, ex, int(mk.t[0]), int(mk.t[-1]) + 60, cost)


def rows(r):
    tr = r.trades
    return [(int(a), int(b), int(c), round(float(d), 9), round(float(e), 9), str(f))
            for a, b, c, d, e, f in zip(tr.side, tr.entry_ix, tr.exit_ix, tr.entry, tr.exit, tr.reason)]


def r9(x):
    return round(float(x), 9)


def end_of(ctx):
    return len(ctx.mk.t) - 1                       # a position still open at the end closes at the last M1 close


# ───────────────────────────── (b) one test per row family of 6.8, every trade by hand ─────────────────────────────

def test_b_the_base_set_a_label_opens_the_opposite_label_exits_and_reverses():
    """AT, the base set (4.2): XAUUSDm|1H|AT|AT|LS|F0|X0|S2 on flat bars at 100 (spread 0.02): BUY at bar 20 opens a
    long at the ask (100.02) at minute 60 x 21; the BUY of bar 25 is busy (reading 2); SELL at 30 closes it at the
    bid at minute 1860 and opens a short there; BUY at 40 closes the short at the ask and reverses; the last long
    closes at the window's end. LO: the sell only exits."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 25, 40), sell=(30,))
    v = V("XAUUSDm|1H|AT|AT|LS|F0|X0|S2")
    ex = A.build(v, ctx)
    atr = np.asarray(ctx.atr("1H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events"
    assert E.bar.tolist() == [20, 25, 30, 40] and E.side.tolist() == [1, 1, -1, 1]
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar])                       # S2: 2 x ATR(14) from the fill
    assert np.isnan(E.target_r).all() and np.isnan(E.be_r).all() and np.isnan(E.stop_level).all()
    assert np.flatnonzero(ex.exit_long).tolist() == [30] and np.flatnonzero(ex.exit_short).tolist() == [20, 25, 40]
    r = run(ctx, ex)
    end = end_of(ctx)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    assert r.counts["busy"] == 1 and r.counts["taken"] == 3
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # S2: R14 is R (4.4)
    assert r.trades.r.iloc[0] == pytest.approx(-0.02 / (2.0 * atr[20]))
    lo = A.build(V("XAUUSDm|1H|AT|AT|LO|F0|X0|S2"), ctx)
    assert lo.exit_short is None and (lo.entries.side == 1).all()
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_after_the_s2_stop_the_row_is_flat_until_the_next_label():
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5                         # a low far below the S2 stop (100.02 - 2 x ATR(14))
    ctx = hand(bars, "1H", buy=(20,), sell=(30,), )
    atr = np.asarray(ctx.atr("1H", 14))
    r = run(ctx, A.build(V("XAUUSDm|1H|AT|AT|LS|F0|X0|S2"), ctx))
    stop = 100.02 - 2.0 * atr[20]
    # the stop fills at its level inside the M1 bar, less one spread (4.1); the next trade is the sell label's
    assert rows(r) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"),
                       (-1, 1860, end_of(ctx), 100.0, 100.02, "end")]


def test_b_the_base_set_a_filter_refuses_the_short_and_the_sell_still_exits():
    """XAUUSDm|1H|AT|AT|LS|E200|X0|S2 on a rising market (the close above its EMA(200) from bar 1): the filter allows
    longs only (5.3), so the SELL label exits the long and opens nothing (reading 3), as the LO row does."""
    k = 80 * 60
    p = 100.0 + 0.0001 * np.arange(k)
    ctx = hand([p, p + 0.02, p - 0.02, p.copy()], "1H", buy=(20, 40), sell=(30,))
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = A.build(V("XAUUSDm|1H|AT|AT|LS|E200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40] and np.flatnonzero(ex.exit_long).tolist() == [30]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"),
            (1, 2460, end, r9(o[2460] + 0.02), r9(c[end]), "end")]
    assert rows(run(ctx, ex)) == want
    assert rows(run(ctx, A.build(V("XAUUSDm|1H|AT|AT|LO|F0|X0|S2"), ctx))) == want


@pytest.mark.parametrize("tf", ["4H", "1D"])
def test_b_the_base_set_on_4h_and_1d_fills_at_the_open_after_the_bars_close(tf):
    m = MIN[tf]
    ctx = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
    r = run(ctx, A.build(V(f"XAUUSDm|{tf}|AT|AT|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(ctx), 100.0, 100.02, "end")]


def test_b_the_exits_xt2_and_xt3_targets_from_the_fill():
    """AT, the exits (4.5): XT2's target at 2 x the initial risk from the fill is touched by a high of 100.22 at minute
    5140; XT3's (3 x) is not, and the long runs to the sell label."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.22
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + 2 * risk < 100.22 < 100.02 + 3 * risk
    end = end_of(ctx)
    xt2 = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|XT2|S2"), ctx)
    assert (xt2.entries.target_r == 2.0).all()
    assert rows(run(ctx, xt2)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target"),
                                   (-1, 9840, end, 100.0, 100.02, "end")]
    xt3 = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|XT3|S2"), ctx)
    assert (xt3.entries.target_r == 3.0).all()
    assert rows(run(ctx, xt3)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (-1, 9840, end, 100.0, 100.02, "end")]


def test_b_the_exits_xbe_moves_the_stop_to_the_fill_from_the_next_m1_bar():
    """XBE (4.5): a high of 100.12 at minute 5140 is 1R above the fill (100.02 + 2 x ATR(14)): the stop moves to the
    fill from the next M1 bar, whose open (100.0) is already below it: a gap stop there, less one spread."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.12
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + risk <= 100.12
    xbe = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|XBE|S2"), ctx)
    assert (xbe.entries.be_r == 1.0).all()
    assert rows(run(ctx, xbe))[0] == (1, 5040, 5141, 100.02, 99.98, "gap stop")
    assert rows(run(ctx, A.build(V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2"), ctx)))[0] == (1, 5040, 9840, 100.02, 100.0,
                                                                                  "signal")


def test_b_the_exits_xtl_trails_the_alphatrend_line_on_both_sides():
    """XTL (4.5): the AlphaTrend line is the trailing level of longs and shorts alike. The decision bar's own line
    (bar 20: 100.5, which would exit at once) is not used; bar 21's 99.95 applies from the open of bar 22 (minute
    5280) and a low of 99.9 at minute 5530 stops the long there (99.95 less a spread). The short from the sell of bar
    40 trails bar 41's 100.05 from minute 10080; a high of 100.1 (ask 100.12) stops it at minute 10110."""
    bars = flat(60, "4H")
    bars[2][240 * 23 + 10] = 99.9
    bars[1][240 * 42 + 30] = 100.1
    n = 60
    line = np.full(n, NAN)
    line[20], line[21], line[41] = 100.5, 99.95, 100.05
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), line=line)
    ex = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|XTL|S2"), ctx)
    assert np.array_equal(ex.tighten_long, line, equal_nan=True) and np.array_equal(ex.tighten_short, line,
                                                                                    equal_nan=True)
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 5040, 5530, 100.02, 99.93, "stop"), (-1, 9840, 10110, 100.0, 100.07, "stop"),
                                  (1, 12240, end, 100.02, 100.0, "end")]
    lo = A.build(V("XAUUSDm|4H|AT|AT|LO|F0|XTL|S2"), ctx)
    assert lo.tighten_short is None and rows(run(ctx, lo))[0] == (1, 5040, 5530, 100.02, 99.93, "stop")


def test_b_the_exits_xtl_a_level_already_crossed_at_the_open_is_a_market_exit():
    n = 60
    line = np.full(n, NAN)
    line[23] = 100.5                                 # at or above the bid (100.0) at the open of bar 24 (minute 5760)
    ctx = hand(flat(n, "4H"), "4H", buy=(20,), sell=(40,), line=line)
    r = run(ctx, A.build(V("XAUUSDm|4H|AT|AT|LS|F0|XTL|S2"), ctx))
    assert rows(r)[0] == (1, 5040, 5760, 100.02, 100.0, "signal") and r.counts["tighten_exits"] == 1


def test_b_at_c_trades_the_confirmed_alarms_not_the_labels():
    """AT-C (6.8): the Confirmed alarms as both entries and exits. The labels are at 20 / 30 / 40; the alarms at 21 /
    31 (the labels one bar later) and 50 (a raw sell on its own bar fires it; spec step 10), none after the label of
    40 (the w = v + 2 case). AT-C trades the alarms only."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 40), sell=(30,), cbuy=(21, 50), csell=(31,))
    end = end_of(ctx)
    atc = A.build(V("XAUUSDm|1H|AT|AT-C|LS|F0|X0|S2"), ctx)
    assert np.flatnonzero(atc.buy).tolist() == [21, 50] and np.flatnonzero(atc.sell).tolist() == [31]
    assert rows(run(ctx, atc)) == [(1, 1320, 1920, 100.02, 100.0, "signal"), (-1, 1920, 3060, 100.0, 100.02, "signal"),
                                   (1, 3060, end, 100.02, 100.0, "end")]
    at = A.build(V("XAUUSDm|1H|AT|AT|LS|F0|X0|S2"), ctx)
    assert [t[:3] for t in rows(run(ctx, at))] == [(1, 1260, 1860), (-1, 1860, 2460), (1, 2460, end)]
    lo = A.build(V("XAUUSDm|1H|AT|AT-C|LO|F0|X0|S2"), ctx)
    assert rows(run(ctx, lo)) == [(1, 1320, 1920, 100.02, 100.0, "signal"), (1, 3060, end, 100.02, 100.0, "end")]


def test_b_at_x_exits_at_a_close_across_the_line():
    """AT-X (XAX, 4.5): also out at the close of the first bar after the decision bar whose close (100.0) lies below
    the line (a long) or above it (a short), filled at the next M1 open. The decision bar's own cross (bar 20) is
    ignored; bar 24's exits the long at minute 1500; the short from the sell of bar 40 exits after bar 41."""
    n = 80
    line = np.full(n, NAN)
    line[20], line[21:24], line[24], line[41] = 100.5, 99.5, 100.5, 99.5
    ctx = hand(flat(n, "1H"), "1H", buy=(20, 50), sell=(40,), line=line)
    ex = A.build(V("XAUUSDm|1H|AT|AT|LS|F0|XAX|S2"), ctx)
    c = ctx.bars("1H").c
    with np.errstate(invalid="ignore"):
        assert np.array_equal(ex.exit_long, ex.sell | (c < line)) and np.array_equal(ex.exit_short, ex.buy | (c > line))
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 1260, 1500, 100.02, 100.0, "signal"), (-1, 2460, 2520, 100.0, 100.02, "signal"),
                                  (1, 3060, end, 100.02, 100.0, "end")]
    x0 = A.build(V("XAUUSDm|1H|AT|AT|LS|F0|X0|S2"), ctx)
    assert [t[:3] for t in rows(run(ctx, x0))] == [(1, 1260, 2460), (-1, 2460, 3060), (1, 3060, end)]


def test_b_at_r_trades_the_rsi_switchs_labels():
    """AT-R (6.8): the labels of the script's no-volume switch (port A with novolumedata), not the MFI's."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20,), sell=(30,))
    inject(ctx, "1H", fake_at(80, buy=(24,), sell=(35,)), switch="rsi")
    r = run(ctx, A.build(V("XAUUSDm|1H|AT|AT-R|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 1500, 2160, 100.02, 100.0, "signal"), (-1, 2160, end_of(ctx), 100.0, 100.02, "end")]
    assert [t[:3] for t in rows(run(ctx, A.build(V("XAUUSDm|1H|AT|AT|LS|F0|X0|S2"), ctx)))][0] == (1, 1260, 1860)


def test_b_sa_stops_at_2_x_the_scripts_own_atr():
    """SA (4.5): the stop is 2 x AlphaTrend's own ATR (the SMA(14) of the true range, here 0.06) from the fill. A low of
    99.92 at minute 5090 stops the S2 row (100.02 - 2 x ATR(14)) but not the SA row (100.02 - 0.12). The sell of bar
    40 has no script ATR: SA drops that candidate before the harness (4.2 step 3), so the long still exits there and
    the row is flat until the buy of bar 50."""
    bars = flat(70, "4H")
    bars[2][5090] = 99.92
    atr_at = np.full(70, 0.06)
    atr_at[40] = NAN
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), atr=atr_at)
    atr = np.asarray(ctx.atr("4H", 14))
    assert 100.02 - 2 * atr[20] > 99.92 > 100.02 - 0.12
    end = end_of(ctx)
    sa = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|X0|SA"), ctx)
    assert sa.entries.bar.tolist() == [20, 50] and np.allclose(sa.entries.stop_dist, 0.12)
    assert sa.dropped["no_stop"].tolist() == [40]
    assert rows(run(ctx, sa)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    s2 = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2"), ctx)
    assert rows(run(ctx, s2)) == [(1, 5040, 5090, 100.02, r9(100.02 - 2 * atr[20] - 0.02), "stop"),
                                  (-1, 9840, 12240, 100.0, 100.02, "signal"), (1, 12240, end, 100.02, 100.0, "end")]


def test_b_at_alt_a_repeated_label_is_not_a_signal():
    """AT-ALT (6.8): the labels BUY 20, SELL 30, SELL 40, BUY 50; the short from 30 is stopped by a high at minute
    7930. AT re-enters short at the repeated SELL of 40 (reading 2: after a stop, the next label of either side);
    AT-ALT drops it and waits for the BUY of 50."""
    bars = flat(70, "4H")
    bars[1][7930] = 100.5
    ctx = hand(bars, "4H", buy=(20, 50), sell=(30, 40))
    atr = np.asarray(ctx.atr("4H", 14))
    stop = 100.0 + 2.0 * atr[30]
    end = end_of(ctx)
    at = rows(run(ctx, A.build(V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2"), ctx)))
    assert at == [(1, 5040, 7440, 100.02, 100.0, "signal"), (-1, 7440, 7930, 100.0, r9(stop + 0.02), "stop"),
                  (-1, 9840, 12240, 100.0, 100.02, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    alt = A.build(V("XAUUSDm|4H|AT|AT-ALT|LS|F0|X0|S2"), ctx)
    assert np.flatnonzero(alt.buy).tolist() == [20, 50] and np.flatnonzero(alt.sell).tolist() == [30]
    assert rows(run(ctx, alt)) == [at[0], at[1], (1, 12240, end, 100.02, 100.0, "end")]
    # LO: a repeated BUY after a stop
    bars = flat(70, "4H")
    bars[2][5530] = 99.5
    ctx = hand(bars, "4H", buy=(20, 30), sell=(40,))
    lo = rows(run(ctx, A.build(V("XAUUSDm|4H|AT|AT-ALT|LO|F0|X0|S2"), ctx)))
    at_lo = rows(run(ctx, A.build(V("XAUUSDm|4H|AT|AT|LO|F0|X0|S2"), ctx)))
    assert [t[:3] + t[5:] for t in at_lo] == [(1, 5040, 5530, "stop"), (1, 7440, 9840, "signal")]
    assert lo == at_lo[:1]


def test_b_at_tick_reads_btcs_tick_volume_labels():
    """AT-TICK (6.8, 2.3): BTC's rows read the Binance volume ("auto"); AT-TICK the Exness tick volume. With different
    labels injected on the two sources, each row trades its own (BTC: 30,000 +- 2, spread 1)."""
    ctx = S.Context3(market(*flat(60, "4H", p=30000.0, w=2.0), sp=1.0, symbol=BTC, klines=np.ones(60 * 4)))
    inject(ctx, "4H", fake_at(60, buy=(20,), sell=(30,)))
    inject(ctx, "4H", fake_at(60, buy=(24,), sell=(34,)), volume="tick")
    end = end_of(ctx)
    at = rows(run(ctx, A.build(V("BTCUSDm|4H|AT|AT|LS|F0|X0|S2"), ctx)))
    tick = rows(run(ctx, A.build(V("BTCUSDm|4H|AT|AT-TICK|LS|F0|X0|S2"), ctx)))
    assert at == [(1, 5040, 7440, 30001.0, 30000.0, "signal"), (-1, 7440, end, 30000.0, 30001.0, "end")]
    assert tick == [(1, 6000, 8400, 30001.0, 30000.0, "signal"), (-1, 8400, end, 30000.0, 30001.0, "end")]


# ───────────────────────────── (c) the wiring with the real port ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, klines_seed=None):
    """A shim market of a random walk on swings of about 23, 4.3 and 0.9 days (the AT line changes mode on every
    timeframe), tick counts 1-59 per M1 bar; ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC as gold is;
    ``klines_seed`` (BTC): synthetic Binance 1h volumes, lognormal, unrelated to the tick counts."""
    rng = np.random.default_rng(seed)
    t = int(T0) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    k = len(t)
    x = (t - t[0]) / DAY
    c = (p0 + 0.03 * p0 * np.sin(2 * np.pi * x / 23.0) + 0.0125 * p0 * np.sin(2 * np.pi * x / 4.3)
         + 0.004 * p0 * np.sin(2 * np.pi * x / 0.9) + np.cumsum(rng.normal(0.0, 0.00006 * p0, k)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.00015 * p0, k))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.00015 * p0, k))
    n = rng.integers(1, 60, k).astype(np.float64)
    kl = None
    if klines_seed is not None:
        kl = np.random.default_rng(klines_seed).lognormal(3.0, 1.0, days * 24)
        kl[np.random.default_rng(klines_seed + 1).choice(len(kl), 12, replace=False)] = 0.0   # hours without a kline
    return market(o, h, l, c, sp=sp, symbol=symbol, n=n, klines=kl, t=t)


@pytest.fixture(scope="module")
def gold():
    return S.Context3(walk(240, 41))


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(240, 42, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=43))


def binance_of(ctx, tf):
    """BTC's Binance volume on ``ctx.bars(tf)``, computed here from the synthetic klines (PREREG 2.3: a 1H bar gets the
    volume of the kline of its open hour, 0 without one; 4H and 1D the sums of their 1H bars)."""
    kl = ctx.mk._binance
    h1 = ctx.bars("1H")
    j = np.searchsorted(kl["t"], h1.t)
    jj = np.minimum(j, len(kl["t"]) - 1)
    v1 = np.where((j < len(kl["t"])) & (kl["t"][jj] == h1.t), kl["volume"][jj], 0.0)
    if tf == "1H":
        return v1
    b = ctx.bars(tf)
    own = np.searchsorted(b.t, h1.t, side="right") - 1
    return np.bincount(own, weights=v1, minlength=len(b))


def port(ctx, tf, volume="auto", switch="mfi"):
    """Port A called directly with the inputs 6.8 and 2.3 give the rows."""
    b = ctx.bars(tf)
    if switch == "rsi":
        return AT.at(b.o, b.h, b.l, b.c, novolumedata=True)
    if volume == "tick" or not ctx.symbol.startswith("BTC"):
        return AT.at(b.o, b.h, b.l, b.c, np.asarray(b.vol, np.float64))
    return AT.at(b.o, b.h, b.l, b.c, binance_of(ctx, tf))


def same(a, b):
    return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=np.asarray(a).dtype.kind == "f")


@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_port_on_2_3s_volume_and_the_exports(gold, btc, tf):
    for ctx in (gold, btc):
        for volume, switch in (("auto", "mfi"), ("tick", "mfi"), ("auto", "rsi")):
            got = A.at_of(ctx, tf, volume, switch)
            want = port(ctx, tf, volume, switch)
            assert tuple(got) == AT.KEYS and all(same(got[k], want[k]) for k in AT.KEYS), (ctx.symbol, volume, switch)
            assert all(not x.flags.writeable for x in got.values())
            assert A.at_of(ctx, tf, volume, switch) is got                      # cached
        o = A.at_of(ctx, tf)
        buy, sell = A.main_signal(ctx, tf)
        assert buy is o["BUY"] and sell is o["SELL"] and A.at_line(ctx, tf) is o["at"]
        assert A.lines(ctx, tf)[0] is o["at"] and A.lines(ctx, tf)[1] is o["at"]
        assert A.at_of(ctx, tf, "tick", "rsi") is A.at_of(ctx, tf, "auto", "rsi")   # the RSI switch reads no volume
    # BTC: the Binance labels are not the tick labels (the sources differ), and the klines' path is the shim's only
    assert not same(A.main_signal(btc, tf)[0], A.main_signal(btc, tf, "tick")[0])
    plain = M.Context(btc.mk)
    with pytest.raises(TypeError):
        A.at_of(plain, tf)                                                       # study 2's Context: refused (3.3)
    assert same(A.at_of(plain, tf, "tick")["BUY"], A.at_of(btc, tf, "tick")["BUY"])


def alt_by_loop(buy, sell):
    """AT-ALT by a plain loop over the bars: a label of the side of the label before it is dropped."""
    kb, ks, last = np.zeros(len(buy), bool), np.zeros(len(sell), bool), 0
    for t in range(len(buy)):
        if buy[t] or sell[t]:
            side = 1 if buy[t] else -1
            (kb if side == 1 else ks)[t] = side != last
            last = side
    return kb, ks


def expected_exec(ctx, v):
    """A row's Exec as 4.2 and 4.5 define it, built here from port A (not from ``signal_exec``): its events, the
    entries (LS both sides, LO longs; the filter's side at the decision close; ATR(14) and, for SA, the script's ATR
    positive), the stop, target and break-even, the exit masks (the opposite events, unfiltered; XAX's closes across
    the line) and the trailing levels (XTL: the line on both sides)."""
    p = v.params
    rule, tf = p["rule"], v.tf
    o = port(ctx, tf, p["volume"], "rsi" if rule == "AT-R" else "mfi")
    buy, sell = (o["confirmed_buy"], o["confirmed_sell"]) if rule == "AT-C" else (o["BUY"], o["SELL"])
    if rule == "AT-ALT":
        buy, sell = alt_by_loop(buy, sell)
    b = ctx.bars(tf)
    n = len(b)
    atr = np.asarray(ctx.atr(tf, 14))
    al, ash = (np.ones(n, bool), np.ones(n, bool)) if p["filter"] == "F0" else F3.allow(ctx, tf, p["filter"])
    cand = buy | (sell if p["side"] == "LS" else np.zeros(n, bool))
    bars = np.flatnonzero(cand)
    side = np.where(buy[bars], 1, -1)
    ok = np.where(side == 1, al[bars], ash[bars])
    with np.errstate(invalid="ignore"):
        ok &= np.isfinite(atr[bars]) & (atr[bars] > 0)
        if p["stop"] == "SA":
            ok &= np.isfinite(o["atr"][bars]) & (o["atr"][bars] > 0)
    bars, side = bars[ok], side[ok]
    stop = 2.0 * (o["atr"] if p["stop"] == "SA" else atr)[bars]
    xl, xs = sell.copy(), buy.copy() if p["side"] == "LS" else None
    if p["exit"] == "XAX":
        with np.errstate(invalid="ignore"):
            xl |= b.c < o["at"]
            if xs is not None:
                xs |= b.c > o["at"]
    tl = ts = None
    if p["exit"] == "XTL":
        tl, ts = o["at"], (o["at"] if p["side"] == "LS" else None)
    return {"buy": buy, "sell": sell, "bar": bars, "side": side, "stop_dist": stop, "exit_long": xl, "exit_short": xs,
            "tighten_long": tl, "tighten_short": ts,
            "target_r": {"XT2": 2.0, "XT3": 3.0}.get(p["exit"], NAN), "be_r": 1.0 if p["exit"] == "XBE" else NAN}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_rows_exec_is_4_2_and_4_5_on_the_port(gold, btc, symbol):
    ctx = gold if symbol == GOLD else btc
    for v in A.variants(symbol):
        ex = A.build(v, ctx)
        want = expected_exec(ctx, v)
        E = ex.entries
        assert ex.label == v.id and ex.tf == v.tf and ex.tokens == {k: v.params[k] for k in ("side", "filter", "exit",
                                                                                             "stop")}, v.id
        assert same(ex.buy, want["buy"]) and same(ex.sell, want["sell"]), v.id
        assert same(E.bar, want["bar"]) and same(E.side, want["side"]), v.id
        assert np.array_equal(E.stop_dist, want["stop_dist"]), v.id
        assert np.array_equal(E.target_r, np.full(len(E), want["target_r"]), equal_nan=True), v.id
        assert np.array_equal(E.be_r, np.full(len(E), want["be_r"]), equal_nan=True), v.id
        assert np.isnan(E.stop_level).all() and np.isnan(E.target_level).all() and np.isnan(E.risk).all(), v.id
        assert same(ex.exit_long, want["exit_long"]), v.id
        assert (ex.exit_short is None) == (want["exit_short"] is None), v.id
        if want["exit_short"] is not None:
            assert same(ex.exit_short, want["exit_short"]), v.id
        for k in ("tighten_long", "tighten_short"):
            assert (getattr(ex, k) is None) == (want[k] is None), (v.id, k)
            if want[k] is not None:
                assert same(getattr(ex, k), want[k]), (v.id, k)
        assert ex.tighten_be is None and ex.legs == M.ONE_LEG, v.id
        assert len(E) > 0 or v.tf == "1D", v.id                                   # the rows trade on these bars


def bars_market(o, h, l, c, v, tf, sp=0.02):
    """A shim market whose ``tf`` bars are exactly (o, h, l, c, v): in bar b the M1 closes walk linearly from o[b] to
    c[b], its second minute carries the high and its third the low; each M1 bar holds v[b] / MIN[tf] ticks."""
    m = MIN[tf]
    o, h, l, c, v = (np.asarray(x, np.float64) for x in (o, h, l, c, v))
    step = np.arange(1, m + 1) / m
    cl = o[:, None] + (c - o)[:, None] * step[None, :]
    cl[:, -1] = c
    op = np.concatenate([o[:, None], cl[:, :-1]], axis=1)
    hi, lo = np.maximum(op, cl), np.minimum(op, cl)
    hi[:, 1], lo[:, 2] = h, l
    n = np.repeat((v / m)[:, None], m, axis=1)
    return market(op.ravel(), hi.ravel(), lo.ravel(), cl.ravel(), sp=sp, n=n.ravel())


def repeat_design():
    """4H bars (o, h, l, c, v) whose real AlphaTrend labels repeat a side (spec step 9's w = v + 1 case at period 14):
    a zigzag of one-dollar steps (each bar's range 2 beyond its body), every bar's volume 4^b, so that each bar's own
    money flow sets its mode; a raw buy at v0 and, after a 20-dollar gap down at v0 + 1, a raw sell on the next bar;
    then a rise (the raw buy it gives is not labelled) and a fall whose raw sell repeats the SELL label."""
    o, c = [2000.0], [2000.0]

    def steps(k, s):
        for _ in range(k):
            o.append(c[-1])
            c.append(c[-1] + s)
    for k, s in ((20, 1), (20, -1), (20, 1), (20, -1), (17, 1)):
        steps(k, s)
    v0 = len(c) - 1
    o.append(c[-1] - 20.0)
    c.append(c[-1] - 20.0)
    for k, s in ((24, 1), (24, -1), (24, 1)):
        steps(k, s)
    o, c = np.array(o), np.array(c)
    return v0, o, np.maximum(o, c) + 2.0, np.minimum(o, c) - 2.0, c, 4.0 ** np.arange(len(c))


def test_c_at_alt_on_a_market_whose_labels_repeat():
    v0, o, h, l, c, vol = repeat_design()
    ctx = S.Context3(bars_market(o, h, l, c, vol, "4H"))
    b = ctx.bars("4H")
    assert np.array_equal(b.o, o) and np.array_equal(b.h, h) and np.array_equal(b.l, l) and np.array_equal(b.c, c)
    out = A.at_of(ctx, "4H")
    buys, sells = np.flatnonzero(out["BUY"]).tolist(), np.flatnonzero(out["SELL"]).tolist()
    assert out["raw_buy"][v0] and out["raw_sell"][v0 + 1] and v0 in buys and v0 + 1 in sells
    labels = sorted([(t, 1) for t in buys] + [(t, -1) for t in sells])
    repeats = [t for (t, s), (_, s0) in zip(labels[1:], labels[:-1]) if s == s0]
    assert repeats and all(s == -1 for t, s in labels if t in repeats)            # a SELL repeats a SELL
    alt = A.build(V("XAUUSDm|4H|AT|AT-ALT|LS|F0|X0|S2"), ctx)
    kb, ks = alt_by_loop(out["BUY"], out["SELL"])
    assert same(alt.buy, kb) and same(alt.sell, ks) and not ks[repeats].any() and ks.sum() == len(sells) - len(repeats)
    at = A.build(V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2"), ctx)

    def keyed(r):
        tr = r.trades
        return [(int(a), int(s), int(e), int(x), str(w)) for a, s, e, x, w in zip(tr.bar, tr.side, tr.entry_ix,
                                                                                   tr.exit_ix, tr.reason)]
    ra, rb = keyed(run(ctx, at)), keyed(run(ctx, alt))
    # the short from v0 + 1 is stopped by the rise, so AT is flat at the repeated SELL and enters there
    assert any(t[0] == v0 + 1 and t[4] in ("stop", "gap stop") for t in ra)
    assert {t[0] for t in ra} - {t[0] for t in rb} == set(repeats)
    assert rb == [t for t in ra if t[0] not in repeats]


def test_c_the_series_values_are_what_the_rows_read(gold, btc):
    """3.5's merge check compares ``C.series_values`` of a row's reads: for each rule kind they are the events (and
    the line) the row's Exec reads. AT-ALT's run B (from a later bar) counts its labels from its own start."""
    cases = [(gold, "XAUUSDm|1H|AT|AT|LS|F0|XAX|S2"), (gold, "XAUUSDm|4H|AT|AT|LS|F0|XTL|S2"),
             (gold, "XAUUSDm|1D|AT|AT-C|LS|F0|X0|S2"), (gold, "XAUUSDm|4H|AT|AT-R|LO|F0|X0|S2"),
             (gold, "XAUUSDm|4H|AT|AT-ALT|LS|F0|X0|S2"), (btc, "BTCUSDm|4H|AT|AT-TICK|LS|F0|X0|S2"),
             (btc, "BTCUSDm|1H|AT|AT|LS|F0|X0|S2"), (btc, "BTCUSDm|4H|AT|AT-C|LO|F0|X0|S2")]
    for ctx, vid in cases:
        v = V(vid)
        ex = A.build(v, ctx)
        got = C.series_values(ctx, C.reads_of(v)[1])
        kb, ks = ("confirmed_buy", "confirmed_sell") if v.params["rule"] == "AT-C" else ("BUY", "SELL")
        assert same(got[kb], ex.buy) and same(got[ks], ex.sell), vid
        if "at" in got:
            assert same(got["at"], A.at_line(ctx, v.tf, v.params["volume"])), vid
        if v.params["exit"] == "XTL":
            assert same(got["at"], ex.tighten_long), vid
        if v.params["exit"] == "XAX":
            assert same(got["xax_long"] | ex.sell, ex.exit_long) and same(got["xax_short"] | ex.buy, ex.exit_short)
    b = gold.bars("4H")
    full = C.series_values(gold, C.Read("AT-ALT", "4H", "auto"))
    k = len(b) // 3
    late = C.series_values(gold, C.Read("AT-ALT", "4H", "auto"), start=k)
    o = AT.at(b.o[k:], b.h[k:], b.l[k:], b.c[k:], np.asarray(b.vol, np.float64)[k:])
    assert all(same(late[x], y) for x, y in zip(("BUY", "SELL"), alt_by_loop(o["BUY"], o["SELL"])))
    assert same(late["at"], o["at"]) and len(full["BUY"]) == len(b)


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD = ("XAUUSDm|1H|AT|AT|LS|F0|X0|S2", "XAUUSDm|1H|AT|AT|LS|STH|X0|S2", "XAUUSDm|1H|AT|AT|LO|F2-4H|X0|S2",
               "XAUUSDm|4H|AT|AT|LS|D50|X0|S2", "XAUUSDm|4H|AT|AT|LS|ADX20|X0|S2", "XAUUSDm|1D|AT|AT|LS|E200|X0|S2",
               "XAUUSDm|4H|AT|AT|LS|E200|XTL|S2", "XAUUSDm|4H|AT|AT|LO|F0|XT2|S2", "XAUUSDm|4H|AT|AT|LS|E200|XBE|S2",
               "XAUUSDm|4H|AT|AT|LS|F0|XT3|S2", "XAUUSDm|1H|AT|AT|LS|F0|XAX|S2", "XAUUSDm|4H|AT|AT|LS|F0|X0|SA",
               "XAUUSDm|1D|AT|AT-C|LS|F0|X0|S2", "XAUUSDm|1H|AT|AT-C|LO|F0|X0|S2", "XAUUSDm|4H|AT|AT-R|LS|F0|X0|S2",
               "XAUUSDm|4H|AT|AT-ALT|LS|F0|X0|S2", "XAUUSDm|4H|AT|AT-ALT|LO|F0|X0|S2")
CAUSAL_BTC = ("BTCUSDm|1H|AT|AT|LS|F0|X0|S2", "BTCUSDm|4H|AT|AT|LS|E200|XTL|S2", "BTCUSDm|4H|AT|AT|LS|STH|X0|S2",
              "BTCUSDm|4H|AT|AT-TICK|LS|F0|X0|S2", "BTCUSDm|4H|AT|AT-C|LS|F0|X0|S2", "BTCUSDm|1D|AT|AT|LO|F0|XAX|S2",
              "BTCUSDm|4H|AT|AT-ALT|LS|F0|X0|S2", "BTCUSDm|4H|AT|AT|LO|F0|X0|SA")


@pytest.fixture(scope="module")
def gold_like():
    mk = walk(120, 44, weekends=True)            # gold's sessions: Sunday stubs merge into Monday's 1D bar
    d1 = mk.tbars("1D")
    # the fixture keeps its calendar: 17 weekends shut (no Saturday minute) and Sunday stubs merged (two-day 1D bars)
    assert int((np.diff(mk.t) > 40 * 3600).sum()) == 17 and not ((mk.t // DAY + 3) % 7 == 5).any()
    assert ((d1.tc - d1.t) == 2 * DAY).any()
    return mk


@pytest.mark.parametrize("vid", CAUSAL_GOLD)
def test_d_every_gold_rule_kind_is_causal(gold_like, vid):
    v = V(vid)
    full = A.build(v, S.Context3(gold_like))
    assert len(full.entries) >= 3, vid                                            # decisions to test
    C.assert_causal(gold_like, lambda c: A.build(v, c), samples=5)
    C.assert_causal(gold_like, lambda c: A.build(v, c), at=full.entries.bar[full.entries.bar < len(full.buy) - 1][::3])


@pytest.mark.parametrize("vid", CAUSAL_BTC)
def test_d_every_btc_rule_kind_is_causal_on_binance_and_tick_volume(btc, vid):
    mk = btc.mk                                    # its synthetic klines: the cut keeps them, Context3 reads them
    v = V(vid)
    assert len(A.build(v, S.Context3(mk)).entries) >= 3, vid
    C.assert_causal(mk, lambda c: A.build(v, c), samples=5)


def test_d_a_planted_one_bar_peek_is_caught(gold_like):
    """A row that trades the NEXT bar's labels is caught by the same check (the cut at t removes the bar it read)."""
    v = V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2")

    def peek(c):
        buy, sell = A.main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-1], ns[:-1] = buy[1:], sell[1:]
        return C.exec_of(c, v, nb, ns)
    with pytest.raises(AssertionError):
        C.assert_causal(gold_like, peek, samples=5)
    assert C.truncation_check(gold_like, lambda c: A.build(v, c), samples=5, values=False) == []


# ───────────────────────────── (e) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = {
    GOLD: ("XAUUSDm|1H|AT|AT|LS|F0|X0|S2", "XAUUSDm|4H|AT|AT|LS|E200|XTL|S2", "XAUUSDm|1D|AT|AT|LO|D50|X0|S2",
           "XAUUSDm|4H|AT|AT|LS|STH|X0|S2", "XAUUSDm|4H|AT|AT|LS|F0|XAX|S2", "XAUUSDm|4H|AT|AT|LS|F0|X0|SA",
           "XAUUSDm|4H|AT|AT-C|LS|F0|X0|S2", "XAUUSDm|1H|AT|AT-R|LS|F0|X0|S2", "XAUUSDm|4H|AT|AT-ALT|LS|F0|X0|S2"),
    BTC: ("BTCUSDm|1H|AT|AT|LS|F0|X0|S2", "BTCUSDm|4H|AT|AT|LS|E200|XTL|S2", "BTCUSDm|1D|AT|AT|LO|D50|X0|S2",
          "BTCUSDm|4H|AT|AT|LS|STH|X0|S2", "BTCUSDm|4H|AT|AT|LS|F0|XAX|S2", "BTCUSDm|4H|AT|AT|LS|F0|X0|SA",
          "BTCUSDm|4H|AT|AT-C|LS|F0|X0|S2", "BTCUSDm|1H|AT|AT-R|LS|F0|X0|S2", "BTCUSDm|4H|AT|AT-ALT|LS|F0|X0|S2",
          "BTCUSDm|4H|AT|AT-TICK|LS|F0|X0|S2"),
}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_e_real_markets_truncation_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of each symbol, from the data start to 2026-11-13 (the shim's ``load3``; nothing at
    or after the cut), one row of every rule kind and token, at sampled bars, with ``values=False``. It loads real bars,
    so it runs only when asked for, through the agents' lock for memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_AT=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_at.py -k real

    Without TRADEIQ3_REAL_AT=1 it skips before the store is touched. It reports pass or fail only: no bar, value,
    count or date (PREREG 3.4, 11 item 9), and no profit or loss is computed."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"the real-market truncation check: run it through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        if not set(store.available_months(symbol)):
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        try:
            mk = S.load3(symbol)
        except FileNotFoundError:
            pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    failed = []
    for vid in REAL_ROWS[symbol]:
        v = V(vid)
        try:
            C.assert_causal(mk, lambda c, v=v: A.build(v, c), samples=2, seed=20261129, values=False)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{vid} ({type(e).__name__})")
    if failed:
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (f) words, refusals, the warm-up ─────────────────────────────

@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_f_describe_every_row(symbol):
    seen = set()
    for v in A.variants(symbol):
        s = A.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.EXIT_WORDS[p["exit"]], C.STOP_WORDS[p["stop"]],
                     C.FILTER_WORDS[p["filter"]], f"on {v.tf} bars", "AlphaTrend"):
            assert part in s, (v.id, part)
        rule = p["rule"]
        assert ("Confirmed" in s) is (rule == "AT-C") and ("RSI(14)" in s) is (rule == "AT-R"), v.id
        assert ("repeated" in s) is (rule == "AT-ALT"), v.id
        vol = {"AT-R": "no volume is read", "AT-TICK": "Exness BTC tick volume"}.get(
            rule, "Binance BTCUSDT spot volume" if symbol == BTC else "gold's tick volume")
        assert vol in s, v.id
        assert s not in seen, v.id
        seen.add(s)
        assert A.describe(v) == C.describe_row(v, A.signal_words(v))


def test_f_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    v = V("XAUUSDm|4H|AT|AT|LS|F0|X0|S2")
    with pytest.raises(ValueError):
        A.build(V("BTCUSDm|4H|AT|AT|LS|F0|X0|S2"), gold)                         # a BTC row on gold's context
    for bad in (M.Variant("XAUUSDm|4H|AT|AT-TICK|LS|F0|X0|S2", GOLD, "4H", "AT", "AT"),       # AT-TICK: BTC only
                M.Variant("XAUUSDm|1H|AT|AT-ALT|LS|F0|X0|S2", GOLD, "1H", "AT", "AT"),        # AT-ALT: 4H only
                M.Variant("XAUUSDm|4H|AT|AT|LS|F0|X0|S2", GOLD, "1H", "AT", "AT"),             # id and tf disagree
                M.Variant("EURUSDm|4H|AT|AT|LS|F0|X0|S2", "EURUSDm", "4H", "AT", "AT")):       # 6.11: no AT rows
        with pytest.raises(ValueError):
            A.build(bad, gold)
    with pytest.raises(TypeError):
        A.row_of("XAUUSDm|4H|AT|AT|LS|F0|X0|S2")
    forged = M.Variant(v.id, GOLD, "4H", "AT", "AT", True, "", {**v.params, "exit": "XTL"})
    assert A.row_of(forged).params["exit"] == "X0"                               # the canonical row's settings
    tv = C.transfer_variant(V("BTCUSDm|4H|AT|AT|LS|E200|XTL|S2"), "XAGUSDm")      # 7.10, after both freezes
    got = A.row_of(tv)
    assert got.id == tv.id and got.params["from_id"] == "BTCUSDm|4H|AT|AT|LS|E200|XTL|S2"
    assert "Binance" not in A.describe(tv) and "the market's tick volume" in A.describe(tv)    # 2.3: tick there
    with pytest.raises(ValueError):
        A.build(tv, gold)                                                        # not gold's row
    bad = M.Variant(tv.id, "XAGUSDm", "4H", "AT", "AT", False, "", {**tv.params, "from_id": "XAUUSDm|4H|AT|AT|LS|"
                                                                                           "F0|X9|S2"})
    with pytest.raises(ValueError):
        A.row_of(bad)


def test_f_warm_computes_what_build_reads(btc):
    ctx = S.Context3(btc.mk)
    vs = A.variants(BTC)
    A.warm(ctx, vs)
    before = set(ctx.cache)
    for v in vs:
        A.build(v, ctx)
    assert set(ctx.cache) == before                                              # nothing new to compute
    with pytest.raises(ValueError):
        A.warm(ctx, A.variants(GOLD)[:1])


def test_f_alternate_keeps_the_first_label_of_each_run():
    n = 12
    buy, sell = np.zeros(n, bool), np.zeros(n, bool)
    buy[[1, 3, 9]], sell[[5, 6, 7]] = True, True
    kb, ks = A.alternate(buy, sell)
    assert np.flatnonzero(kb).tolist() == [1, 9] and np.flatnonzero(ks).tolist() == [5]
    assert all(same(x, y) for x, y in zip((kb, ks), alt_by_loop(buy, sell)))
    assert not kb.flags.writeable and not ks.flags.writeable
    with pytest.raises(ValueError):
        A.alternate(buy | sell, sell)                                            # a bar with both labels
    rng = np.random.default_rng(7)
    for _ in range(50):                                                          # against the loop, and causal
        side = rng.choice([-1, 0, 0, 0, 1], 200)
        b, s = side == 1, side == -1
        kb, ks = A.alternate(b, s)
        assert all(same(x, y) for x, y in zip((kb, ks), alt_by_loop(b, s)))
        t = int(rng.integers(1, 200))
        cb, cs = A.alternate(b[:t], s[:t])
        assert same(cb, kb[:t]) and same(cs, ks[:t])


def test_f_the_7_12_pairs_at_r_against_at():
    """7.12 ("the controls against their script's main rule with the same tokens: ... AT-R against AT ... (does volume
    help?)"; 6.10's C5): each AT-R row against the AT row of the same timeframe, side and tokens, on gold and BTC, both
    rows of the grid; none on the claim and transfer markets (reading 10)."""
    for s in C.SYMBOLS:
        pr = A.pairs(s)
        assert [(a, b) for a, b, _ in pr] == [(f"{s}|{tf}|AT|AT-R|{side}|F0|X0|S2", f"{s}|{tf}|AT|AT|{side}|F0|X0|S2")
                                              for tf in C.TFS for side in ("LS", "LO")]
        assert all(w == "AT-R against AT: does volume help? (the RSI switch in place of the MFI; C5)" for _, _, w in pr)
        assert all(a in ROWS[s] and b in ROWS[s] for a, b, _ in pr)
        assert all(V(a).params["rule"] == "AT-R" and V(b).params["rule"] == "AT" for a, b, _ in pr)
        assert all(C.tokens(V(a))[4:] == C.tokens(V(b))[4:] and V(a).tf == V(b).tf for a, b, _ in pr)
    for s in C.CLAIM_SYMBOLS + C.TRANSFER_SYMBOLS:
        assert A.pairs(s) == []


def test_f_the_cache_keys_and_their_checks():
    assert A.port_params() == {"series": "AT", "switch": "mfi", "volume": "auto"}
    assert A.port_params("tick", "rsi") == A.port_params("auto", "rsi") == {"series": "AT", "switch": "rsi",
                                                                            "volume": ""}
    for bad in (dict(volume="binance"), dict(switch="cci")):
        with pytest.raises(ValueError):
            A.port_params(**bad)
    with pytest.raises(ValueError):
        A.at_of(None, "15m")


# ───────────────────────────── (g) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_at.py", "tests/test_tradeiq3_rules_at.py"])
def test_g_no_loader_or_scorer_of_studies_1_2_is_called(path):
    """PREREG 3.3: no loader or scorer of tradeiq_market, tradeiq2_market, external or store is called here, and no
    module attribute of theirs is assigned (``tests/test_tradeiq3_static.py`` scans every study 4 file; this is the
    module's own check)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    mods = {"M", "TM", "X", "store", "M2", "F2", "external", "tradeiq_market", "tradeiq2_market"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in mods:
                assert node.func.attr not in FORBIDDEN, f"{path}:{node.lineno}: {node.func.value.id}.{node.func.attr}"
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id in mods:
                    raise AssertionError(f"{path}:{node.lineno}: assigns {tgt.value.id}.{tgt.attr}")
