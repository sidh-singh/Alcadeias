"""
RMI Trend Sniper's rule module (``backtesting/research/tradeiq3_rules_rmi.py``): the rows of PREREG 6.3 and 6.11 with
their tokens, statuses and counts (6.12), the series they read (3.5), their Execs under the video's protocol (4.2)
with the exit and stop tokens of 4.5, their causality (7.5 item 2), and the claim extras (8.2 claim 33, claim 67's
and 7.12's RMI pairs, 8.4's statement).

(a) The grid: every row of 6.3's table, written here from the plan's text, and nothing else (69 on gold, 71 on BTC,
    V and K on each claim market, none on a transfer market); ``C.check_counts`` on all six grid symbols; the ids,
    statuses, series and volume sources; the reads of 3.5 per row and 6.12's split of the eligible rows (2 not
    examinable: the 1D E200 rows).
(b) Hand-made bars with an injected RMI output (port A's contract, set through the Context's cache, so every event
    and price is known by hand), one test per row family of 6.3, every trade checked exactly through the shim's
    ``run_exec3``: the base set (an event opens, the opposite event exits and reverses, LO, the S2 stop and then flat
    until the next event of the other side, a filter that refuses the short while the SELL still exits, the 4H and
    1D fills); the exits (XT2, XT3, XBE); RMI-ST (no stop: always in on LS, long or flat on LO; R on 2 x ATR(14));
    RMI-R (the RSI-only events, not the script's); O50 (RSI(14) above / below 50); RMI-TICK (BTC's tick-volume
    events, not the Binance ones); the claim-market rows V and K.
(c) The wiring with the real port on synthetic markets: port A on 2.3's volume (gold's tick volume, BTC's Binance
    volume from synthetic klines, computed here independently, a claim market's tick volume), the RSI-only line
    (RSI(14) in place of x, rebuilt here from study 1's helpers; no event reads volume), the filters O50 and ADX20GE
    by their definitions; every row's Exec against an expectation built here from port A and 4.2 / 4.5 (not from
    ``signal_exec``); RMI-ST's trades as a chain of reversals; the series values (3.5's merge check) equal what the
    rows read, run B included.
(d) Causality: ``C.assert_causal`` on every rule kind and token (synthetic gold-like, BTC and claim markets); a
    planted one-bar peek is caught.
(e) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check through the memory lock
    with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_RMI=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_rmi.py -k real
(f) Words, refusals, transfer copies, the warm-up and the cache keys; (g) no loader or scorer of studies 1-2 here
    (PREREG 3.3); (h) the claim extras, and claim 33 driven with e0, e1, e2 and the forward window (3.3): refused
    while the guard's folders hold no FINALISTS.md, e1 open once both are frozen (tmp folders).

Synthetic markets start on 2021-03-01, inside study 4's open span [2021-01-01, 2026-11-13), so the shim's guard
admits them, but for two from 2020-06-01, inside e1, which (h)'s guard test executes on only once both tmp folders
are frozen; no store, no Binance file and no real-market P/L. Section (e) loads the real bars through the shim's
``load3`` and prints nothing but pass or fail (PREREG 3.4, 11 item 9). RMI-R reads port A's ``osc="rsi"``; the tests
that compute it skip if that keyword is absent (``needs_osc``).
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import math
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq2_ind_coil as COIL
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_rmi as RMI
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_rmi as R

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
INF = float("inf")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, EUR = C.GOLD, C.BTC, "EURUSDm"
MIN = {"1H": 60, "4H": 240, "1D": 1440}      # M1 bars per signal bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_RMI"                # the opt-in of section (e), run through heavy.sh
HAS_OSC = "osc" in inspect.signature(RMI.rmi).parameters       # port A's RMI-R line (PREREG 6.3, 5.6)
needs_osc = pytest.mark.skipif(not HAS_OSC, reason="port A's rmi(..., osc='rsi') (RMI-R's line) is not there yet")

ROWS = {s: {v.id: v for v in R.variants(s)} for s in C.GRID_SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 5.4's common filter set and 6.3's table, restated from the plan's text
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
      "1D": ("F0", "E200", "F1", "ADX20", "D50")}


def plan_rows(symbol):
    """{id: status} of every row 6.3 (gold, BTC) or 6.11 (a claim market) gives ``symbol``."""
    rows = {}

    def add(tf, rule, side, filt, exit, stop, status):
        vid = f"{symbol}|{tf}|RMI|{rule}|{side}|{filt}|{exit}|{stop}"
        assert vid not in rows
        rows[vid] = status
    if symbol in C.CLAIM_SYMBOLS:                                    # 6.11: V(RMI) and K(RMI) = ADX20, 4H, LS
        add("4H", "RMI", "LS", "F0", "X0", "S2", "claim-market information")
        add("4H", "RMI", "LS", "ADX20", "X0", "S2", "claim-market information")
        return rows
    for tf in ("1H", "4H", "1D"):                                    # RMI, the base set: 38
        for side in ("LS", "LO"):
            for f in CF[tf]:
                add(tf, "RMI", side, f, "X0", "S2", "eligible")
    for side in ("LS", "LO"):                                        # RMI, the exits: 12 (K = ADX20)
        for f in ("F0", "ADX20"):
            for x in ("XT2", "XT3", "XBE"):
                add("4H", "RMI", side, f, x, "S2", "eligible")
    for tf in ("1H", "4H", "1D"):
        for side in ("LS", "LO"):
            add(tf, "RMI-ST", side, "F0", "X0", "S0", "eligible")    # RMI-ST, the state with no stop: 6
            add(tf, "RMI-R", side, "F0", "X0", "S2", "eligible")     # RMI-R, RSI(14) alone: 6
            add(tf, "RMI", side, "O50", "X0", "S2", "eligible")      # RMI with O50: 6
    add("4H", "RMI", "LS", "ADX20GE", "X0", "S2", "sensitivity")     # RMI with ADX >= 20: 1
    if symbol == BTC:
        for side in ("LS", "LO"):
            add("4H", "RMI-TICK", side, "F0", "X0", "S2", "sensitivity")   # RMI-TICK: 2 (BTC only)
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_3s_table_and_nothing_else(symbol):
    vs = R.variants(symbol)
    want = plan_rows(symbol)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == len(want) == {GOLD: 69, BTC: 71}[symbol]                  # 6.3's total
    assert sum(1 for s in want.values() if s == "eligible") == 68               # "68 eligible"
    assert R.plan_counts(symbol) == {("RMI", "eligible"): 68, ("RMI", "sensitivity"): {GOLD: 1, BTC: 3}[symbol]}
    C.check_counts("rmi", symbol, vs)
    assert C.expected_rows("rmi", symbol) == {"eligible": 68, "sensitivity": {GOLD: 1, BTC: 3}[symbol]}
    for v in vs:
        p = v.params
        assert (v.symbol, v.family, v.script, p["module"], p["signal"]) == (symbol, "RMI", "RMI", "rmi", "rmi")
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
        rule = p["rule"]
        assert p["series"] == (("RMI-R",) if rule == "RMI-R" else ("RMI",))
        assert p["volume"] == ("tick" if rule == "RMI-TICK" else "auto")
    v = C.video_ids(symbol, "rmi")
    assert v["V"] == f"{symbol}|4H|RMI|RMI|LS|F0|X0|S2" and v["K"] == f"{symbol}|4H|RMI|RMI|LS|ADX20|X0|S2"   # K4
    assert set(v.values()) <= set(want)


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS)
def test_a_the_claim_markets_have_v_and_k(symbol):
    vs = R.variants(symbol)
    assert {v.id: v.params["status"] for v in vs} == plan_rows(symbol)           # 6.11: 2 rows each
    C.check_counts("rmi", symbol, vs)
    assert R.plan_counts(symbol) == {("RMI", "claim-market information"): 2}
    assert all(not v.eligible and v.params["volume"] == "auto" for v in vs)       # 2.3: the market's tick volume
    assert [v.id for v in vs] == [C.video_ids(symbol, "rmi")[k] for k in ("V", "K")]


@pytest.mark.parametrize("symbol", C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_the_transfer_markets(symbol):
    assert R.variants(symbol) == [] and R.plan_counts(symbol) == {}              # 7.10: only frozen champions
    with pytest.raises(ValueError):
        R.variants("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("rmi", s, R.variants(s))
    assert sum(len(R.variants(s)) for s in C.SYMBOLS) == 69 + 71
    assert sum(len(R.variants(s)) for s in C.CLAIM_SYMBOLS) == 8                 # 2 of 6.11's 56 per market


def test_a_the_reads_of_every_row():
    Rd = C.Read
    for symbol in C.GRID_SYMBOLS:
        for v in R.variants(symbol):
            reads = C.reads_of(v)
            rule, tf, filt = v.params["rule"], v.tf, v.params["filter"]
            assert reads[0] == Rd("ATR(14)", tf, "")                              # the S2 stop, S0's R, R14
            sig = {"RMI": Rd("RMI", tf, "auto"), "RMI-ST": Rd("RMI", tf, "auto"), "RMI-TICK": Rd("RMI", tf, "tick"),
                   "RMI-R": Rd("RMI-R", tf, "")}[rule]
            assert reads[1] == sig
            own = () if filt == "F0" else tuple(Rd(k, t, "") for k, t in F3.series_of(filt, tf))
            assert reads[2:] == own
            assert C.warmup(sig) == 77                                            # 3.5: RSI(14) from bar 14 + 63
            if filt == "O50":
                assert reads[2:] == (Rd("RSI(14)", tf, ""),) and C.warmup(reads[2]) == 77
            if filt in ("ADX20", "ADX20GE"):
                assert reads[2:] == (Rd("ADX(14, 14)", tf, ""),) and C.warmup(reads[2]) == 90
    rmi, rr = C.get("RMI"), C.get("RMI-R")
    assert (rmi.merge, rmi.exact, rmi.volume, rmi.zero_run) == (True, (), True, 14)     # the MFI's window (Part 3)
    assert (rr.merge, rr.exact, rr.volume, rr.zero_run) == (True, (), False, 0)         # RMI-R reads no volume
    assert rmi.compute is not None and rr.compute is not None and rmi.row == rr.row == "RMI: events, state; RMI-R"


# 3.5's expected bar counts at the required windows' starts (gold e2, the shorter of e1 and e2; BTC e1)
BARS_AT_START = {GOLD: {"1H": 5700, "4H": 1450, "1D": 246}, BTC: {"1H": 7580, "4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_of_the_eligible_rows(symbol):
    """6.12: RMI has 68 eligible rows per symbol, 66 selectable and 2 not examinable: the two 1D rows with E200
    (EMA(200) of 1D needs 461 bars, 3.5). Every other eligible row's reads fit the bars expected before the required
    windows. Not eligible: 1 on gold, 3 on BTC (the sensitivities)."""
    late = []
    for v in R.variants(symbol):
        if v.params["status"] != "eligible":
            continue
        if any(C.warmup(r) > BARS_AT_START[symbol][r.tf] for r in C.reads_of(v)):
            late.append(v.id)
    assert sorted(late) == sorted(f"{symbol}|1D|RMI|RMI|{s}|E200|X0|S2" for s in ("LS", "LO"))
    assert sum(1 for v in R.variants(symbol) if not v.eligible) == {GOLD: 1, BTC: 3}[symbol]


# ───────────────────────────── hand-made bars and an injected RMI output ─────────────────────────────

def market(o, h, l, c, sp=0.02, symbol=GOLD, n=None, klines=None):
    """A shim market (``TMarket3``) of continuous M1 bars from T0: signal bar b of tf holds minutes MIN[tf] b ..
    MIN[tf] (b + 1) - 1, so a decision at its close fills at minute MIN[tf] (b + 1). ``klines`` (BTC): synthetic
    Binance 1h volumes, set as ``set_klines3`` sets them."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    k = len(o)
    mk = S.TMarket3(symbol, {"t": T0 + 60 * np.arange(k, dtype=np.int64), "o": o, "h": h, "l": l, "c": c,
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


def fake_rmi(n, buy=(), sell=()):
    """An output of port A's contract (``tradeiq3_ind_rmi.KEYS``): the given BUY / SELL events, the state they set
    (the side of the latest event, neither before the first) and the conditions equal to the events; every float key
    NaN."""
    out = {k: (np.zeros(n, bool) if k in RMI.BOOL_KEYS else np.full(n, NAN)) for k in RMI.KEYS}
    out["BUY"][list(buy)] = True
    out["SELL"][list(sell)] = True
    out["p_mom"], out["n_mom"] = out["BUY"].copy(), out["SELL"].copy()
    side = np.where(out["BUY"], 1, np.where(out["SELL"], -1, 0))
    last = np.maximum.accumulate(np.where(side != 0, np.arange(n), -1))
    state = np.where(last >= 0, side[np.maximum(last, 0)], 0)
    out["positive"], out["negative"] = state == 1, state == -1
    return out


def inject(ctx, tf, out, volume="auto", osc="rsi_mfi"):
    got = ctx.get(R.MODULE, tf, R.port_params(volume, osc), lambda: out)
    assert got is out
    return out


def hand(arrays, tf, sp=0.02, symbol=GOLD, klines=None, **events):
    """The Context3 of the market of ``arrays`` with a fake RMI output injected on ``tf`` (the script's line,
    "auto")."""
    ctx = S.Context3(market(*arrays, sp=sp, symbol=symbol, klines=klines))
    inject(ctx, tf, fake_rmi(len(ctx.bars(tf)), **events))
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


# ───────────────────────────── (b) one test per row family of 6.3, every trade by hand ─────────────────────────────

def test_b_the_base_set_an_event_opens_the_opposite_event_exits_and_reverses():
    """RMI, the base set (4.2): XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2 on flat bars at 100 (spread 0.02): the BUY of bar 20
    opens a long at the ask (100.02) at minute 60 x 21; the SELL of bar 30 closes it at the bid at minute 1860 and opens
    a short there; the BUY of bar 40 closes the short at the ask and reverses; the last long closes at the window's end.
    LO: the SELL only exits, and the next BUY enters again."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    v = V("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2")
    ex = R.build(v, ctx)
    atr = np.asarray(ctx.atr("1H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events"
    assert E.bar.tolist() == [20, 30, 40] and E.side.tolist() == [1, -1, 1]
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar]) and np.allclose(E.stop_dist, 0.08)   # S2: 2 x ATR(14)
    assert np.isnan(E.target_r).all() and np.isnan(E.be_r).all() and np.isnan(E.stop_level).all()
    assert np.isnan(E.risk).all() and E.tag.tolist() == [0, 1, 2]
    assert np.flatnonzero(ex.exit_long).tolist() == [30] and np.flatnonzero(ex.exit_short).tolist() == [20, 40]
    r = run(ctx, ex)
    end = end_of(ctx)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    assert r.counts["busy"] == 0 and r.counts["taken"] == 3
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # S2: R14 is R (4.4)
    assert r.trades.r.iloc[0] == pytest.approx(-0.02 / (2.0 * atr[20]))
    lo = R.build(V("XAUUSDm|1H|RMI|RMI|LO|F0|X0|S2"), ctx)
    assert lo.exit_short is None and (lo.entries.side == 1).all() and lo.entries.bar.tolist() == [20, 40]
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_after_the_s2_stop_the_row_is_flat_until_the_next_event():
    """4.2 step 6: a stopped long leaves the row flat; RMI's events alternate, so the next event is the SELL, of the
    other side: LS enters it short, LO waits for the BUY after it."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5                         # a low far below the S2 stop (100.02 - 2 x ATR(14))
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    stop = 100.02 - 2.0 * atr[20]
    end = end_of(ctx)
    r = run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2"), ctx))
    # the stop fills at its level inside the M1 bar, less one spread (4.1)
    assert rows(r) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"),
                       (-1, 1860, 2460, 100.0, 100.02, "signal"), (1, 2460, end, 100.02, 100.0, "end")]
    lo = run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LO|F0|X0|S2"), ctx))
    assert rows(lo) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_a_filter_refuses_the_short_and_the_sell_still_exits():
    """XAUUSDm|1H|RMI|RMI|LS|E200|X0|S2 on a rising market (the close above its EMA(200) from bar 1): the filter allows
    longs only (5.3), so the SELL exits the long and opens nothing (reading 3), as the LO row does."""
    k = 80 * 60
    p = 100.0 + 0.0001 * np.arange(k)
    ctx = hand([p, p + 0.02, p - 0.02, p.copy()], "1H", buy=(20, 40), sell=(30,))
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = R.build(V("XAUUSDm|1H|RMI|RMI|LS|E200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40] and np.flatnonzero(ex.exit_long).tolist() == [30]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"),
            (1, 2460, end, r9(o[2460] + 0.02), r9(c[end]), "end")]
    assert rows(run(ctx, ex)) == want
    assert rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LO|F0|X0|S2"), ctx))) == want


@pytest.mark.parametrize("tf", ["4H", "1D"])
def test_b_the_base_set_on_4h_and_1d_fills_at_the_open_after_the_bars_close(tf):
    m = MIN[tf]
    ctx = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
    r = run(ctx, R.build(V(f"XAUUSDm|{tf}|RMI|RMI|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(ctx), 100.0, 100.02, "end")]


def test_b_the_exits_xt2_and_xt3_targets_from_the_fill():
    """RMI, the exits (4.5): XT2's target at 2 x the initial risk from the fill is touched by a high of 100.22 at minute
    5140; XT3's (3 x) is not, and the long runs to the SELL."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.22
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + 2 * risk < 100.22 < 100.02 + 3 * risk
    end = end_of(ctx)
    xt2 = R.build(V("XAUUSDm|4H|RMI|RMI|LS|F0|XT2|S2"), ctx)
    assert (xt2.entries.target_r == 2.0).all()
    assert rows(run(ctx, xt2)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target"),
                                   (-1, 9840, end, 100.0, 100.02, "end")]
    xt3 = R.build(V("XAUUSDm|4H|RMI|RMI|LS|F0|XT3|S2"), ctx)
    assert (xt3.entries.target_r == 3.0).all()
    assert rows(run(ctx, xt3)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (-1, 9840, end, 100.0, 100.02, "end")]
    lo = R.build(V("XAUUSDm|4H|RMI|RMI|LO|F0|XT2|S2"), ctx)
    assert rows(run(ctx, lo)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target")]


def test_b_the_exits_xbe_moves_the_stop_to_the_fill_from_the_next_m1_bar():
    """XBE (4.5): a high of 100.12 at minute 5140 is 1R above the fill (100.02 + 2 x ATR(14)): the stop moves to the
    fill from the next M1 bar, whose open (100.0) is already below it: a gap stop there, less one spread."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.12
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + risk <= 100.12
    xbe = R.build(V("XAUUSDm|4H|RMI|RMI|LS|F0|XBE|S2"), ctx)
    assert (xbe.entries.be_r == 1.0).all() and np.isnan(xbe.entries.target_r).all()
    assert rows(run(ctx, xbe))[0] == (1, 5040, 5141, 100.02, 99.98, "gap stop")
    assert rows(run(ctx, R.build(V("XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2"), ctx)))[0] == (1, 5040, 9840, 100.02, 100.0,
                                                                                    "signal")


def test_b_rmi_st_trades_the_state_with_no_stop():
    """RMI-ST (6.3, S0): the same events with no stop. The low of 99.5 at minute 1390 that stops the S2 row (above)
    does not stop it, so the LS row is long while the state is positive and short while it is negative (always in
    from its first event), the LO row long or flat. R is measured on 2 x ATR(14) at the decision bar (4.4), and R14
    is R."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    end = end_of(ctx)
    st = R.build(V("XAUUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0"), ctx)
    E = st.entries
    assert E.bar.tolist() == [20, 30, 40] and np.isnan(E.stop_dist).all() and np.isnan(E.stop_level).all()
    assert np.array_equal(E.risk, 2.0 * atr[E.bar])
    r = run(ctx, st)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    assert r.trades.r.to_numpy() == pytest.approx([-0.02 / (2 * atr[20]), -0.02 / (2 * atr[30]),
                                                    -0.02 / (2 * atr[40])])
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())
    assert not r.trades.reason.isin(["stop", "gap stop"]).any()
    lo = R.build(V("XAUUSDm|1H|RMI|RMI-ST|LO|F0|X0|S0"), ctx)
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]
    s2 = rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2"), ctx)))
    assert s2[0][5] == "stop" and s2[0][2] == 1390                               # the S2 row is stopped there
    # 4.2 step 3: an event whose ATR(14) does not exist yet (bar 5) opens nothing, also for S0's risk, and makes
    # nothing busy: the BUY of bar 20 enters as before
    ctx = hand(flat(80, "1H"), "1H", buy=(5, 20), sell=(12, 30))
    assert np.isnan(np.asarray(ctx.atr("1H", 14))[[5, 12]]).all()
    st = R.build(V("XAUUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0"), ctx)
    assert st.entries.bar.tolist() == [20, 30] and st.dropped["no_atr"].tolist() == [5, 12]
    assert [t[:3] for t in rows(run(ctx, st))] == [(1, 1260, 1860), (-1, 1860, end_of(ctx))]


def test_b_rmi_r_trades_the_rsi_only_events():
    """RMI-R (6.3): the events of the RSI-only line (port A's osc='rsi', injected separately here), not the script's."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20,), sell=(30,))
    inject(ctx, "1H", fake_rmi(80, buy=(24,), sell=(35,)), osc="rsi")
    end = end_of(ctx)
    rr = R.build(V("XAUUSDm|1H|RMI|RMI-R|LS|F0|X0|S2"), ctx)
    assert np.flatnonzero(rr.buy).tolist() == [24] and np.flatnonzero(rr.sell).tolist() == [35]
    assert rows(run(ctx, rr)) == [(1, 1500, 2160, 100.02, 100.0, "signal"), (-1, 2160, end, 100.0, 100.02, "end")]
    assert [t[:3] for t in rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2"), ctx)))][0] == (1, 1260, 1860)
    assert rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI-R|LO|F0|X0|S2"), ctx))) == [(1, 1500, 2160, 100.02, 100.0,
                                                                                   "signal")]


def test_b_o50_another_oscillator_as_the_filter():
    """RMI with O50 (5.3): a long only while RSI(14) of the close is above 50, a short only below. On a rising market
    (RSI(14) = 100 from bar 14) the LS row is the LO row; on a falling one (RSI(14) = 0) it takes only the short, which
    the next BUY closes (reading 3)."""
    k = 80 * 60
    up = 100.0 + 0.0001 * np.arange(k)
    ctx = hand([up, up + 0.02, up - 0.02, up.copy()], "1H", buy=(20, 40), sell=(30,))
    rsi = I.rsi(ctx.bars("1H").c, 14)
    assert np.isnan(rsi[:14]).all() and (rsi[14:] == 100.0).all()
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    ls = R.build(V("XAUUSDm|1H|RMI|RMI|LS|O50|X0|S2"), ctx)
    assert ls.entries.bar.tolist() == [20, 40] and np.flatnonzero(ls.exit_long).tolist() == [30]
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"), (1, 2460, end, r9(o[2460] + 0.02),
                                                                         r9(c[end]), "end")]
    assert rows(run(ctx, ls)) == want
    assert rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LO|O50|X0|S2"), ctx))) == want
    dn = 100.0 - 0.0001 * np.arange(k)
    ctx = hand([dn, dn + 0.02, dn - 0.02, dn.copy()], "1H", buy=(20, 40), sell=(30,))
    assert (I.rsi(ctx.bars("1H").c, 14)[14:] == 0.0).all()
    o = ctx.mk.o
    ls = R.build(V("XAUUSDm|1H|RMI|RMI|LS|O50|X0|S2"), ctx)
    assert ls.entries.bar.tolist() == [30] and ls.entries.side.tolist() == [-1]
    assert rows(run(ctx, ls)) == [(-1, 1860, 2460, r9(o[1860]), r9(o[2460] + 0.02), "signal")]
    assert rows(run(ctx, R.build(V("XAUUSDm|1H|RMI|RMI|LO|O50|X0|S2"), ctx))) == []


def inject_line(ctx, tf, params, line):
    """A hand-made filter line (``tradeiq3_filters``' cached ADX or RSI line) put into the Context before any rule
    reads it; the caller checks that the filter then reads it."""
    line = np.asarray(line, np.float64)
    assert ctx.get("filter3_line", tf, params, lambda: line) is line
    return line


ADX_KEY = {"line": "ADX", "di": 14, "adx": 14}
RSI_KEY = {"line": "RSI", "n": 14}


def test_b_adx20_and_adx20ge_gate_both_sides_on_the_trend_strength():
    """RMI with ADX >= 20 (6.3, sensitivity) against K(RMI)'s ADX20 (5.3): both sides while ADX(14, 14) is above 20
    (ADX20) or at or above it (ADX20GE), neither otherwise; the opposite event still exits (reading 3). On flat 4H bars
    with a hand-made ADX line: 20.0 exactly at the BUY of bar 30, 25 at the SELL of bar 40, 15 at the BUY of bar 50.
    ADX20 refuses the first BUY (strict) and ADX20GE takes it; both take the short at 40, which the refused BUY of 50
    closes. The K exit row (ADX20 x XBE) is gated the same way."""
    n = 60
    adx = np.full(n, NAN)
    adx[27:] = 18.0
    adx[30], adx[40], adx[50] = 20.0, 25.0, 15.0
    ctx = hand(flat(n, "4H"), "4H", buy=(30, 50), sell=(40,))
    inject_line(ctx, "4H", ADX_KEY, adx)
    assert F3.adx_line(ctx, "4H") is not None and np.array_equal(F3.adx_line(ctx, "4H"), adx, equal_nan=True)
    gt, ge = F3.allow(ctx, "4H", "ADX20"), F3.allow(ctx, "4H", "ADX20GE")
    assert np.flatnonzero(gt[0]).tolist() == [40] and np.flatnonzero(ge[0]).tolist() == [30, 40]
    short = (-1, 9840, 12240, 100.0, 100.02, "signal")
    k = R.build(V("XAUUSDm|4H|RMI|RMI|LS|ADX20|X0|S2"), ctx)
    assert k.entries.bar.tolist() == [40] and np.flatnonzero(k.exit_short).tolist() == [30, 50]
    assert rows(run(ctx, k)) == [short]
    gte = R.build(V("XAUUSDm|4H|RMI|RMI|LS|ADX20GE|X0|S2"), ctx)
    assert gte.entries.bar.tolist() == [30, 40]
    assert rows(run(ctx, gte)) == [(1, 7440, 9840, 100.02, 100.0, "signal"), short]
    kx = R.build(V("XAUUSDm|4H|RMI|RMI|LS|ADX20|XBE|S2"), ctx)
    assert kx.entries.bar.tolist() == [40] and (kx.entries.be_r == 1.0).all() and rows(run(ctx, kx)) == [short]
    lo = R.build(V("XAUUSDm|4H|RMI|RMI|LO|ADX20|X0|S2"), ctx)
    assert len(lo.entries) == 0 and rows(run(ctx, lo)) == []                    # its only BUYs are refused


def test_b_o50_on_the_rsi_line_itself_a_tie_allows_neither_side():
    """O50 is strict (5.2: "A close exactly on a filter's line allows neither side"): with a hand-made RSI(14) line of
    50.0 at the BUY of bar 20, 40 at the SELL of bar 30 and 60 at the BUY of bar 40, the O50 row takes the short at 30
    and the long at 40 only; the tie at 20 opens nothing."""
    n = 80
    rsi = np.full(n, NAN)
    rsi[14:] = 55.0
    rsi[20], rsi[30], rsi[40] = 50.0, 40.0, 60.0
    ctx = hand(flat(n, "1H"), "1H", buy=(20, 40), sell=(30,))
    inject_line(ctx, "1H", RSI_KEY, rsi)
    assert np.array_equal(F3.rsi_line(ctx, "1H"), rsi, equal_nan=True)
    al, ash = F3.allow(ctx, "1H", "O50")
    assert not al[20] and not ash[20] and ash[30] and al[40]
    ex = R.build(V("XAUUSDm|1H|RMI|RMI|LS|O50|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [30, 40] and ex.entries.side.tolist() == [-1, 1]
    assert rows(run(ctx, ex)) == [(-1, 1860, 2460, 100.0, 100.02, "signal"), (1, 2460, end_of(ctx), 100.02, 100.0,
                                                                              "end")]


def test_b_rmi_tick_reads_btcs_tick_volume_events():
    """RMI-TICK (6.3, 2.3): BTC's rows read the Binance volume ("auto"); RMI-TICK the Exness tick volume. With different
    events injected on the two sources, each row trades its own (BTC: 30,000 +- 2, spread 1)."""
    ctx = S.Context3(market(*flat(60, "4H", p=30000.0, w=2.0), sp=1.0, symbol=BTC, klines=np.ones(60 * 4)))
    inject(ctx, "4H", fake_rmi(60, buy=(20,), sell=(30,)))
    inject(ctx, "4H", fake_rmi(60, buy=(24,), sell=(34,)), volume="tick")
    end = end_of(ctx)
    at = rows(run(ctx, R.build(V("BTCUSDm|4H|RMI|RMI|LS|F0|X0|S2"), ctx)))
    tick = rows(run(ctx, R.build(V("BTCUSDm|4H|RMI|RMI-TICK|LS|F0|X0|S2"), ctx)))
    assert at == [(1, 5040, 7440, 30001.0, 30000.0, "signal"), (-1, 7440, end, 30000.0, 30001.0, "end")]
    assert tick == [(1, 6000, 8400, 30001.0, 30000.0, "signal"), (-1, 8400, end, 30000.0, 30001.0, "end")]
    lo = rows(run(ctx, R.build(V("BTCUSDm|4H|RMI|RMI-TICK|LO|F0|X0|S2"), ctx)))
    assert lo == [(1, 6000, 8400, 30001.0, 30000.0, "signal")]


def test_b_the_claim_market_rows_v_and_k():
    """6.11: V(RMI) and K(RMI) on EURUSDm (flat at 1.1, spread 0.00002): V trades the injected events by the same
    protocol; K's ADX20 has no value on flat bars (no directional movement), so it allows neither side and K opens
    nothing (5.2), while its events are V's."""
    ctx = hand(flat(60, "4H", p=1.1, w=0.0002), "4H", sp=0.00002, symbol=EUR, buy=(20,), sell=(30,))
    end = end_of(ctx)
    v = R.build(V("EURUSDm|4H|RMI|RMI|LS|F0|X0|S2"), ctx)
    assert rows(run(ctx, v)) == [(1, 5040, 7440, r9(1.1 + 0.00002), 1.1, "signal"),
                                 (-1, 7440, end, 1.1, r9(1.1 + 0.00002), "end")]
    k = R.build(V("EURUSDm|4H|RMI|RMI|LS|ADX20|X0|S2"), ctx)
    assert len(k.entries) == 0 and np.array_equal(k.buy, v.buy) and np.array_equal(k.exit_long, v.exit_long)
    assert rows(run(ctx, k)) == []


# ───────────────────────────── (c) the wiring with the real port ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, klines_seed=None, slow=0.0, start=T0):
    """A shim market of a random walk on swings of about 23, 4.3 and 0.9 days (and ``slow`` x p0 on 45 days, which
    gives RMI events on 1D bars too), tick counts 1-59 per M1 bar, from ``start`` (UTC s); ``weekends``: shut from
    Friday 21:00 to Sunday 23:00 UTC as gold is; ``klines_seed`` (BTC): synthetic Binance 1h volumes, lognormal,
    unrelated to the tick counts, 12 hours without a kline."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    k = len(t)
    x = (t - t[0]) / DAY
    c = (p0 + slow * p0 * np.sin(2 * np.pi * x / 45.0) + 0.03 * p0 * np.sin(2 * np.pi * x / 23.0)
         + 0.0125 * p0 * np.sin(2 * np.pi * x / 4.3) + 0.004 * p0 * np.sin(2 * np.pi * x / 0.9)
         + np.cumsum(rng.normal(0.0, 0.00006 * p0, k)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.00015 * p0, k))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.00015 * p0, k))
    n = rng.integers(1, 60, k).astype(np.float64)
    mk = S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(k, float(sp)), "n": n})
    if klines_seed is not None:
        kl = np.random.default_rng(klines_seed).lognormal(3.0, 1.0, days * 24)
        kl[np.random.default_rng(klines_seed + 1).choice(len(kl), 12, replace=False)] = 0.0   # hours without a kline
        hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange(len(kl), dtype=np.int64)
        mk._binance = {"t": hours, "volume": kl, "off_hour": np.zeros(len(hours), bool)}
        mk.klines = {"root": "synthetic", "last_day": "2021-12-31"}
    return mk


@pytest.fixture(scope="module")
def gold():
    return S.Context3(walk(240, 41, slow=0.08))


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(240, 42, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=43, slow=0.08))


@pytest.fixture(scope="module")
def eur():
    return S.Context3(walk(160, 45, symbol=EUR, sp=0.00002, p0=1.1, weekends=True))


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


def port(ctx, tf, volume="auto", osc="rsi_mfi"):
    """Port A called directly with the inputs 6.3 and 2.3 give the rows (RMI-R: any volume, here the bars' own)."""
    b = ctx.bars(tf)
    if osc == "rsi":
        return RMI.rmi(b.o, b.h, b.l, b.c, np.asarray(b.vol, np.float64), osc="rsi")
    if volume == "tick" or not ctx.symbol.startswith("BTC"):
        return RMI.rmi(b.o, b.h, b.l, b.c, np.asarray(b.vol, np.float64))
    return RMI.rmi(b.o, b.h, b.l, b.c, binance_of(ctx, tf))


def same(a, b):
    return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=np.asarray(a).dtype.kind == "f")


EVENT_KEYS = ("BUY", "SELL", "positive", "negative", "p_mom", "n_mom")


@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_port_on_2_3s_volume_and_the_exports(gold, btc, eur, tf):
    for ctx in (gold, btc, eur):
        for volume in ("auto", "tick"):
            got = R.rmi_of(ctx, tf, volume)
            want = port(ctx, tf, volume)
            assert tuple(got) == RMI.KEYS and all(same(got[k], want[k]) for k in RMI.KEYS), (ctx.symbol, volume)
            assert all(not x.flags.writeable for x in got.values())
            assert R.rmi_of(ctx, tf, volume) is got                            # cached
        o = R.rmi_of(ctx, tf)
        buy, sell = R.main_signal(ctx, tf)
        assert buy is o["BUY"] and sell is o["SELL"]
        if not ctx.symbol.startswith("BTC"):
            assert R.rmi_of(ctx, tf, "tick") is not o and same(R.rmi_of(ctx, tf, "tick")["BUY"], o["BUY"])
    # BTC: the Binance events are not the tick events (the sources differ), and the klines' path is the shim's only
    assert not same(R.rmi_of(btc, tf)["rsi_mfi"], R.rmi_of(btc, tf, "tick")["rsi_mfi"])
    plain = M.Context(btc.mk)
    with pytest.raises(TypeError):
        R.rmi_of(plain, tf)                                                      # study 2's Context: refused (3.3)
    assert same(R.rmi_of(plain, tf, "tick")["BUY"], R.rmi_of(btc, tf, "tick")["BUY"])


@needs_osc
@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_rsi_only_line_is_rsi14_in_place_of_x(gold, btc, tf):
    """RMI-R (6.3; reading 2): RSI(14) of the close alone in place of x, every other part of the rule unchanged: its
    line is study 1's RSI(14) bit for bit (the RSI of the O50 filter), its events those of that line through the
    script's tests (rebuilt here: the EMA(5) seeded with the first close), and no event reads volume."""
    for ctx in (gold, btc):
        b = ctx.bars(tf)
        rr = R.rmi_of(ctx, tf, osc="rsi")
        assert R.rmi_of(ctx, tf, "tick", "rsi") is rr                            # one line whatever the source
        rsi = I.rsi(b.c, 14)
        assert same(rr["rsi_mfi"], rsi) and same(rr["rsi_mfi"], F3.rsi_line(ctx, tf))
        e = I.ema(b.c, 5, seed="first")
        ev = RMI.events(rsi, e - I.hist(e, 1), 66, 30)
        assert all(same(rr[k], ev[k]) for k in EVENT_KEYS)
        want = port(ctx, tf, osc="rsi")                                          # the bars' own volume
        assert all(same(rr[k], want[k]) for k in EVENT_KEYS + ("rsi_mfi",))
        for vol in (np.zeros(len(b)), np.random.default_rng(3).uniform(0, 9, len(b))):
            other = RMI.rmi(b.o, b.h, b.l, b.c, vol, osc="rsi")
            assert all(same(rr[k], other[k]) for k in EVENT_KEYS)
        if tf != "1D":
            assert rr["BUY"].any() and not same(rr["BUY"], R.rmi_of(ctx, tf)["BUY"])    # another line, other events
    plain = M.Context(btc.mk)
    assert same(R.rmi_of(plain, tf, osc="rsi")["BUY"], R.rmi_of(btc, tf, osc="rsi")["BUY"])   # needs no klines


@pytest.mark.parametrize("tf", C.TFS)
def test_c_o50_and_adx20ge_mean_what_5_3_says(gold, tf):
    """The filters of RMI's controls and its sensitivity, by their definitions (5.3): O50 a long while RSI(14) of the
    close is above 50 and a short while below; ADX20GE both sides while ADX(14, 14) is at or above 20 (study 2's DMI
    port), ADX20 while above."""
    b = gold.bars(tf)
    rsi = I.rsi(b.c, 14)
    adx = COIL.adx(b.h, b.l, b.c, 14, 14)
    with np.errstate(invalid="ignore"):
        assert all(same(x, y) for x, y in zip(F3.allow(gold, tf, "O50"), (rsi > 50.0, rsi < 50.0)))
        assert all(same(x, adx >= 20.0) for x in F3.allow(gold, tf, "ADX20GE"))
        assert all(same(x, adx > 20.0) for x in F3.allow(gold, tf, "ADX20"))


def expected_exec(ctx, v):
    """A row's Exec as 4.2 and 4.5 define it, built here from port A (not from ``signal_exec``): its events, the
    entries (LS both sides, LO longs; the filter's side at the decision close; ATR(14) positive), the stop (S2: 2 x
    ATR(14) from the fill) or, for S0, the risk 2 x ATR(14), the target and break-even multiples, the exit masks (the
    opposite events, unfiltered)."""
    p = v.params
    rule, tf = p["rule"], v.tf
    o = port(ctx, tf, p["volume"], R.OSC_OF[rule])
    buy, sell = o["BUY"], o["SELL"]
    n = len(ctx.bars(tf))
    atr = np.asarray(ctx.atr(tf, 14))
    al, ash = (np.ones(n, bool), np.ones(n, bool)) if p["filter"] == "F0" else F3.allow(ctx, tf, p["filter"])
    cand = buy | (sell if p["side"] == "LS" else np.zeros(n, bool))
    bars = np.flatnonzero(cand)
    side = np.where(buy[bars], 1, -1)
    ok = np.where(side == 1, al[bars], ash[bars])
    with np.errstate(invalid="ignore"):
        ok &= np.isfinite(atr[bars]) & (atr[bars] > 0)
    bars, side = bars[ok], side[ok]
    s0 = p["stop"] == "S0"
    return {"buy": buy, "sell": sell, "bar": bars, "side": side,
            "stop_dist": np.full(len(bars), NAN) if s0 else 2.0 * atr[bars],
            "risk": 2.0 * atr[bars] if s0 else np.full(len(bars), NAN),
            "exit_long": sell, "exit_short": buy if p["side"] == "LS" else None,
            "target_r": {"XT2": 2.0, "XT3": 3.0}.get(p["exit"], NAN), "be_r": 1.0 if p["exit"] == "XBE" else NAN}


@needs_osc
@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS[:3])
def test_c_every_rows_exec_is_4_2_and_4_5_on_the_port(gold, btc, eur, symbol):
    ctx = {GOLD: gold, BTC: btc, EUR: eur}[symbol]
    traded = 0
    for v in R.variants(symbol):
        ex = R.build(v, ctx)
        want = expected_exec(ctx, v)
        E = ex.entries
        assert ex.label == v.id and ex.tf == v.tf and ex.tokens == {k: v.params[k] for k in ("side", "filter", "exit",
                                                                                             "stop")}, v.id
        assert same(ex.buy, want["buy"]) and same(ex.sell, want["sell"]), v.id
        assert same(E.bar, want["bar"]) and same(E.side, want["side"]), v.id
        assert np.array_equal(E.stop_dist, want["stop_dist"], equal_nan=True), v.id
        assert np.array_equal(E.risk, want["risk"], equal_nan=True), v.id
        assert np.array_equal(E.target_r, np.full(len(E), want["target_r"]), equal_nan=True), v.id
        assert np.array_equal(E.be_r, np.full(len(E), want["be_r"]), equal_nan=True), v.id
        assert np.isnan(E.stop_level).all() and np.isnan(E.target_level).all(), v.id
        assert same(ex.exit_long, want["exit_long"]), v.id
        assert (ex.exit_short is None) == (want["exit_short"] is None), v.id
        if want["exit_short"] is not None:
            assert same(ex.exit_short, want["exit_short"]), v.id
        assert ex.tighten_long is None and ex.tighten_short is None and ex.tighten_be is None, v.id
        assert ex.legs == M.ONE_LEG and ex.wrong_side_long is None and ex.wrong_side_short is None, v.id
        traded += len(E) > 0
    assert traded >= len(R.variants(symbol)) - 4                                 # the rows trade on these bars


def test_c_rmi_st_is_a_chain_of_reversals_on_ls_and_long_or_flat_on_lo(gold):
    """RMI-ST on the synthetic gold market, every trade checked against 4.2 with no stop: on LS each trade ends at
    the next event's open, where the next one starts on the other side (always in from the first event), the last at
    the window's end; on LO each long runs from a BUY to the next SELL. No trade ends at a stop."""
    for tf in C.TFS:
        b = gold.bars(tf)
        buy, sell = R.main_signal(gold, tf)
        ev = np.flatnonzero((buy | sell) & (b.ex < len(gold.mk.t)))             # the events that fill
        ls = run(gold, R.build(V(f"XAUUSDm|{tf}|RMI|RMI-ST|LS|F0|X0|S0"), gold)).trades
        assert len(ls) == len(ev) > 0 and ls.bar.tolist() == ev.tolist(), tf
        assert ls.entry_ix.tolist() == b.ex[ev].tolist(), tf
        assert ls.exit_ix.iloc[:-1].tolist() == ls.entry_ix.iloc[1:].tolist(), tf
        assert (np.diff(ls.side.to_numpy()) != 0).all() and set(ls.reason.iloc[:-1]) == {"signal"}, tf
        assert ls.reason.iloc[-1] == "end" and ls.side.tolist() == np.where(buy[ev], 1, -1).tolist(), tf
        lo = run(gold, R.build(V(f"XAUUSDm|{tf}|RMI|RMI-ST|LO|F0|X0|S0"), gold)).trades
        longs = ev[buy[ev]]
        assert lo.bar.tolist() == longs.tolist() and (lo.side == 1).all(), tf
        for e, x in zip(lo.bar.tolist(), lo.exit_ix.tolist()):
            nxt = ev[ev > e]
            assert x == (b.ex[nxt[0]] if len(nxt) else len(gold.mk.t) - 1), tf
        assert not lo.reason.isin(["stop", "gap stop"]).any() and not ls.reason.isin(["stop", "gap stop"]).any()
        atr = np.asarray(gold.atr(tf, 14))
        risk = 2.0 * atr[ls.bar.to_numpy()]
        assert np.allclose(ls.r.to_numpy(), ls.pnl.to_numpy() / (gold.mk.k * risk))        # R on 2 x ATR(14), 4.4
        assert np.allclose(ls.r14.to_numpy(), ls.r.to_numpy())


@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS[:3])
def test_c_the_series_values_are_what_the_rows_read(gold, btc, eur, symbol):
    """3.5's merge check compares ``C.series_values`` of a row's reads: buy, sell and the state (+1 / -1 / 0) of the
    events the row's Exec reads, for every rule kind; run B (from a later bar) is the port on the bars from there,
    with the same volume. ``valid`` is F's flag (DATA.md part 2, 2.4): the line ``rsi_mfi`` exists, from bar 14."""
    ctx = {GOLD: gold, BTC: btc, EUR: eur}[symbol]
    for v in R.variants(symbol):
        if v.params["filter"] not in ("F0",) and v.params["rule"] == "RMI":
            continue
        if v.params["rule"] == "RMI-R" and not HAS_OSC:
            continue
        ex = R.build(v, ctx)
        got = C.series_values(ctx, C.reads_of(v)[1])
        assert set(got) == {"buy", "sell", "state", "valid"}, v.id
        line = R.events_of(ctx, v)[0]["rsi_mfi"]                     # F's flag: the line exists (reading 3)
        assert same(got["valid"], np.isfinite(line)) and int(np.argmax(got["valid"])) == 14, v.id
        assert same(got["buy"], ex.buy) and same(got["sell"], ex.sell), v.id
        o = R.events_of(ctx, v)[0]
        assert same(got["state"], np.where(o["positive"], 1, np.where(o["negative"], -1, 0))), v.id
        assert got["state"].dtype == np.int8 and set(np.unique(got["state"])) <= {-1, 0, 1}, v.id
    for tf in C.TFS:
        b = ctx.bars(tf)
        k = len(b) // 3
        late = C.series_values(ctx, C.Read("RMI", tf, "auto"), start=k)
        vol = (binance_of(ctx, tf) if symbol == BTC else np.asarray(b.vol, np.float64))[k:]
        want = R.discrete(RMI.rmi(b.o[k:], b.h[k:], b.l[k:], b.c[k:], vol))
        assert all(same(late[x], want[x]) for x in want) and len(late["buy"]) == len(b) - k
        assert late["state"][0] == 0                                            # run B starts with neither state
        if HAS_OSC:
            late_r = C.series_values(ctx, C.Read("RMI-R", tf, ""), start=k)
            want_r = R.discrete(RMI.rmi(b.o[k:], b.h[k:], b.l[k:], b.c[k:], np.ones(len(b) - k), osc="rsi"))
            assert all(same(late_r[x], want_r[x]) for x in want_r)


def test_c_the_state_of_the_series_is_the_side_of_the_latest_event(gold):
    for tf in C.TFS:
        s = C.series_values(gold, C.Read("RMI", tf, "auto"))
        side = np.where(s["buy"], 1, np.where(s["sell"], -1, 0))
        last = np.maximum.accumulate(np.where(side != 0, np.arange(len(side)), -1))
        assert same(s["state"], np.where(last >= 0, side[np.maximum(last, 0)], 0))
        ev = side[side != 0]
        assert (np.diff(ev) != 0).all()                                          # 6.3: they alternate


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD_LIKE = ("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2", "XAUUSDm|1H|RMI|RMI|LS|STH|X0|S2",
                    "XAUUSDm|1H|RMI|RMI|LO|F2-4H|X0|S2", "XAUUSDm|1H|RMI|RMI|LS|D50|X0|S2",
                    "XAUUSDm|4H|RMI|RMI|LS|E200|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|F1|X0|S2",
                    "XAUUSDm|4H|RMI|RMI|LS|ADX20|X0|S2",
                    "XAUUSDm|4H|RMI|RMI|LS|F0|XT2|S2", "XAUUSDm|4H|RMI|RMI|LO|ADX20|XT3|S2",
                    "XAUUSDm|4H|RMI|RMI|LS|F0|XBE|S2", "XAUUSDm|1H|RMI|RMI|LS|O50|X0|S2",
                    "XAUUSDm|4H|RMI|RMI|LO|O50|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|ADX20GE|X0|S2",
                    "XAUUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0", "XAUUSDm|4H|RMI|RMI-ST|LO|F0|X0|S0",
                    "XAUUSDm|4H|RMI|RMI-R|LS|F0|X0|S2", "XAUUSDm|1H|RMI|RMI-R|LO|F0|X0|S2")
# the 1D rows and F2-1D (SMA(200) of 1D) on the longer continuous market, where 1D has events and that SMA exists
CAUSAL_GOLD = ("XAUUSDm|1D|RMI|RMI|LS|E200|X0|S2", "XAUUSDm|1D|RMI|RMI|LS|F0|X0|S2", "XAUUSDm|1D|RMI|RMI|LO|D50|X0|S2",
               "XAUUSDm|1D|RMI|RMI-ST|LS|F0|X0|S0", "XAUUSDm|1D|RMI|RMI-R|LS|F0|X0|S2",
               "XAUUSDm|1D|RMI|RMI|LS|O50|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|F2-1D|X0|S2")
CAUSAL_BTC = ("BTCUSDm|1H|RMI|RMI|LS|F0|X0|S2", "BTCUSDm|4H|RMI|RMI|LS|STH|X0|S2", "BTCUSDm|4H|RMI|RMI|LS|E200|X0|S2",
              "BTCUSDm|4H|RMI|RMI-TICK|LS|F0|X0|S2", "BTCUSDm|4H|RMI|RMI-TICK|LO|F0|X0|S2",
              "BTCUSDm|4H|RMI|RMI|LS|ADX20|XBE|S2", "BTCUSDm|1D|RMI|RMI|LO|D50|X0|S2",
              "BTCUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0", "BTCUSDm|4H|RMI|RMI-R|LS|F0|X0|S2",
              "BTCUSDm|1H|RMI|RMI|LS|O50|X0|S2")
CAUSAL_EUR = ("EURUSDm|4H|RMI|RMI|LS|F0|X0|S2", "EURUSDm|4H|RMI|RMI|LS|ADX20|X0|S2")
_NEEDS_OSC = {vid for vid in CAUSAL_GOLD_LIKE + CAUSAL_GOLD + CAUSAL_BTC if "|RMI-R|" in vid}


def _osc(vids):
    return [pytest.param(vid, marks=needs_osc) if vid in _NEEDS_OSC else vid for vid in vids]


@pytest.fixture(scope="module")
def gold_like():
    return walk(160, 44, weekends=True)          # gold's sessions: Sunday stubs merge into Monday's 1D bar


@pytest.mark.parametrize("vid", _osc(CAUSAL_GOLD_LIKE))
def test_d_every_gold_rule_kind_is_causal(gold_like, vid):
    v = V(vid)
    full = R.build(v, S.Context3(gold_like))
    assert len(full.entries) >= 2, vid                                            # decisions to test
    C.assert_causal(gold_like, lambda c: R.build(v, c), samples=5)
    C.assert_causal(gold_like, lambda c: R.build(v, c), at=full.entries.bar[full.entries.bar < len(full.buy) - 1][::2])


@pytest.mark.parametrize("vid", _osc(CAUSAL_GOLD))
def test_d_the_gold_1d_and_f2_1d_rule_kinds_are_causal(gold, vid):
    v = V(vid)
    assert len(R.build(v, S.Context3(gold.mk)).entries) >= 1, vid
    C.assert_causal(gold.mk, lambda c: R.build(v, c), samples=5)


@pytest.mark.parametrize("vid", _osc(CAUSAL_BTC))
def test_d_every_btc_rule_kind_is_causal_on_binance_and_tick_volume(btc, vid):
    mk = btc.mk                                    # its synthetic klines: the cut keeps them, Context3 reads them
    v = V(vid)
    assert len(R.build(v, S.Context3(mk)).entries) >= 1, vid
    C.assert_causal(mk, lambda c: R.build(v, c), samples=5)


@pytest.mark.parametrize("vid", CAUSAL_EUR)
def test_d_the_claim_market_rows_are_causal(eur, vid):
    v = V(vid)
    assert len(R.build(v, S.Context3(eur.mk)).entries) >= 1, vid
    C.assert_causal(eur.mk, lambda c: R.build(v, c), samples=5)


def test_d_a_planted_one_bar_peek_is_caught(gold_like):
    """A row that trades the NEXT bar's events is caught by the same check (the cut at t removes the bar it read)."""
    v = V("XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2")

    def peek(c):
        buy, sell = R.main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-1], ns[:-1] = buy[1:], sell[1:]
        return C.exec_of(c, v, nb, ns)
    with pytest.raises(AssertionError):
        C.assert_causal(gold_like, peek, samples=5)
    assert C.truncation_check(gold_like, lambda c: R.build(v, c), samples=5, values=False) == []


# ───────────────────────────── (e) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = {
    GOLD: ("XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|ADX20|XT2|S2", "XAUUSDm|4H|RMI|RMI|LO|F0|XBE|S2",
           "XAUUSDm|1D|RMI|RMI|LO|D50|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|STH|X0|S2", "XAUUSDm|1H|RMI|RMI|LS|F2-4H|X0|S2",
           "XAUUSDm|4H|RMI|RMI|LS|O50|X0|S2", "XAUUSDm|4H|RMI|RMI|LS|ADX20GE|X0|S2",
           "XAUUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0", "XAUUSDm|4H|RMI|RMI-R|LS|F0|X0|S2"),
    BTC: ("BTCUSDm|1H|RMI|RMI|LS|F0|X0|S2", "BTCUSDm|4H|RMI|RMI|LS|ADX20|XT2|S2", "BTCUSDm|4H|RMI|RMI|LO|F0|XBE|S2",
          "BTCUSDm|1D|RMI|RMI|LO|D50|X0|S2", "BTCUSDm|4H|RMI|RMI|LS|STH|X0|S2", "BTCUSDm|1H|RMI|RMI|LS|F2-4H|X0|S2",
          "BTCUSDm|4H|RMI|RMI|LS|O50|X0|S2", "BTCUSDm|4H|RMI|RMI|LS|ADX20GE|X0|S2",
          "BTCUSDm|1H|RMI|RMI-ST|LS|F0|X0|S0", "BTCUSDm|4H|RMI|RMI-R|LS|F0|X0|S2",
          "BTCUSDm|4H|RMI|RMI-TICK|LS|F0|X0|S2"),
}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_e_real_markets_truncation_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of each symbol, from the data start to 2026-11-13 (the shim's ``load3``; nothing at
    or after the cut), one row of every rule kind and token, at sampled bars, with ``values=False``. It loads real bars,
    so it runs only when asked for, through the agents' lock for memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_RMI=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_rmi.py -k real

    Without TRADEIQ3_REAL_RMI=1 it skips before the store is touched. It reports pass or fail only: no bar, value,
    count or date (PREREG 3.4, 11 item 9), and no profit or loss is computed. Any error, ``load3``'s included, is
    reported by the row (or "load3") and its type only, after the loop, with no traceback and nothing chained."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"the real-market truncation check: run it through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        if not set(store.available_months(symbol)):
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        failed, mk = [], None
        try:
            mk = S.load3(symbol)
        except FileNotFoundError:
            pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"load3 ({type(e).__name__})")
    for vid in REAL_ROWS[symbol] if mk is not None else ():
        if "|RMI-R|" in vid and not HAS_OSC:
            continue
        v = V(vid)
        try:
            C.assert_causal(mk, lambda c, v=v: R.build(v, c), samples=2, seed=20261129, values=False)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{vid} ({type(e).__name__})")
    del mk
    if failed:                                    # outside the handlers: nothing chained, no traceback, no funcargs
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (f) words, refusals, the warm-up ─────────────────────────────

@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS)
def test_f_describe_every_row(symbol):
    seen = set()
    for v in R.variants(symbol):
        s = R.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.exit_words(p["exit"], p["stop"]), C.STOP_WORDS[p["stop"]],
                     C.FILTER_WORDS[p["filter"]], f"on {v.tf} bars", "RMI Trend Sniper", "66", "30", "EMA(5)"):
            assert part in s, (v.id, part)
        if p["stop"] == "S0":                                              # 4.5: no stop, so no word of one
            assert "out at the stop" not in s and "after a stop or a target" not in s, v.id
        rule = p["rule"]
        assert ("RSI(14) of the close alone" in s) is (rule == "RMI-R"), v.id
        assert ("green candles" in s) is (rule == "RMI-ST"), v.id
        vol = {"RMI-R": "no volume is read", "RMI-TICK": "Exness BTC tick volume"}.get(
            rule, {GOLD: "gold's tick volume", BTC: "Binance BTCUSDT spot volume"}.get(symbol, "the market's tick "
                                                                                                "volume"))
        assert vol in s, v.id
        assert s not in seen, v.id
        seen.add(s)
        assert R.describe(v) == C.describe_row(v, R.signal_words(v))


def test_f_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    v = V("XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2")
    with pytest.raises(ValueError):
        R.build(V("BTCUSDm|4H|RMI|RMI|LS|F0|X0|S2"), gold)                       # a BTC row on gold's context
    for bad in (M.Variant("XAUUSDm|4H|RMI|RMI-TICK|LS|F0|X0|S2", GOLD, "4H", "RMI", "RMI"),       # RMI-TICK: BTC only
                M.Variant("XAUUSDm|1H|RMI|RMI|LS|ADX20GE|X0|S2", GOLD, "1H", "RMI", "RMI"),        # ADX20GE: 4H only
                M.Variant("XAUUSDm|4H|RMI|RMI|LO|ADX20GE|X0|S2", GOLD, "4H", "RMI", "RMI"),        # ADX20GE: LS only
                M.Variant("XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2", GOLD, "1H", "RMI", "RMI"),             # id and tf disagree
                M.Variant("EURUSDm|1H|RMI|RMI|LS|F0|X0|S2", EUR, "1H", "RMI", "RMI"),              # 6.11: V and K only
                M.Variant("EURUSDm|4H|RMI|RMI-ST|LS|F0|X0|S0", EUR, "4H", "RMI", "RMI"),
                M.Variant("XAUUSDm|4H|RMI|RMI|LS|F0|XTL|S2", GOLD, "4H", "RMI", "RMI")):            # XTL: not RMI's
        with pytest.raises(ValueError):
            R.build(bad, gold)
    with pytest.raises(TypeError):
        R.row_of("XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2")
    forged = M.Variant(v.id, GOLD, "4H", "RMI", "RMI", True, "", {**v.params, "volume": "tick", "rule": "RMI-R"})
    assert R.row_of(forged).params["volume"] == "auto" and R.row_of(forged).params["rule"] == "RMI"   # canonical
    tv = C.transfer_variant(V("BTCUSDm|4H|RMI|RMI|LS|ADX20|X0|S2"), "XAGUSDm")      # 7.10, after both freezes
    got = R.row_of(tv)
    assert got.id == tv.id and got.params["from_id"] == "BTCUSDm|4H|RMI|RMI|LS|ADX20|X0|S2"
    assert "Binance" not in R.describe(tv) and "the market's tick volume" in R.describe(tv)    # 2.3: tick there
    with pytest.raises(ValueError):
        R.build(tv, gold)                                                        # not gold's row
    bad = M.Variant(tv.id, "XAGUSDm", "4H", "RMI", "RMI", False, "", {**tv.params, "from_id": "XAUUSDm|4H|RMI|RMI|"
                                                                                           "LS|F0|X9|S2"})
    with pytest.raises(ValueError):
        R.row_of(bad)


@needs_osc
def test_f_warm_computes_what_build_reads(btc):
    ctx = S.Context3(btc.mk)
    vs = R.variants(BTC)
    R.warm(ctx, vs)
    before = set(ctx.cache)
    for v in vs:
        R.build(v, ctx)
    assert set(ctx.cache) == before                                              # nothing new to compute
    with pytest.raises(ValueError):
        R.warm(ctx, R.variants(GOLD)[:1])


def test_f_the_cache_keys_and_their_checks():
    assert R.port_params() == {"series": "RMI", "osc": "rsi_mfi", "volume": "auto"}
    assert R.port_params("tick") == {"series": "RMI", "osc": "rsi_mfi", "volume": "tick"}
    assert R.port_params("tick", "rsi") == R.port_params("auto", "rsi") == {"series": "RMI", "osc": "rsi",
                                                                            "volume": ""}
    for bad in (dict(volume="binance"), dict(osc="mfi")):
        with pytest.raises(ValueError):
            R.port_params(**bad)
    with pytest.raises(ValueError):
        R.rmi_of(None, "15m")
    assert R.OSC_OF == {"RMI": "rsi_mfi", "RMI-ST": "rsi_mfi", "RMI-TICK": "rsi_mfi", "RMI-R": "rsi"}
    assert set(R.OSC_OF) == set(C.RULES["rmi"]) and R.RSI_ONLY_VOLUME == 1.0


def test_f_discrete_refuses_a_state_on_both_sides():
    out = fake_rmi(5, buy=(1,), sell=(3,))
    d = R.discrete(out)
    assert d["state"].tolist() == [0, 1, 1, -1, -1] and d["buy"].tolist() == [False, True, False, False, False]
    out["positive"] = np.ones(5, bool)
    with pytest.raises(AssertionError):
        R.discrete(out)


# ───────────────────────────── (g) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_rmi.py", "tests/test_tradeiq3_rules_rmi.py"])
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


# ───────────────────────────── (h) the claim extras (8.2 claim 33, claim 67, 7.12, 8.4) ─────────────────────────────

class Evidence:
    """The parts of the driver's evidence a claim extra reads: the markets graded, their contexts, the claim windows and
    a span per window (here the synthetic market's own span, which the shim's guard admits)."""

    def __init__(self, ctxs, windows=None):
        self.ctxs = dict(ctxs)
        self.symbols = tuple(self.ctxs)
        if windows is not None:
            self.windows = windows

    def context(self, symbol):
        return self.ctxs[symbol]

    def span(self, window, symbol):
        mk = self.ctxs[symbol].mk
        return int(mk.t[0]), int(mk.t[-1]) + 60


def pf_of(trades):
    """8.1's PF: gross R won / gross R lost over the trades with a finite R (inf without a loss, NaN without either)."""
    x = trades.r.to_numpy(np.float64)
    x = x[np.isfinite(x)]
    pos, neg = x[x > 0].sum(), -x[x < 0].sum()
    return pos / neg if neg > 0 else (INF if pos > 0 else NAN)


def test_h_claim33_pairs_are_the_adx20_and_o50_rows_ls():
    for s in C.SYMBOLS:
        got = R.claim33_pairs(s)
        assert [g[0] for g in got] == ["4H", "1H", "1D"] and [g[3] for g in got] == ["D", "information", "information"]
        for tf, a, o, _ in got:
            assert a == f"{s}|{tf}|RMI|RMI|LS|ADX20|X0|S2" and o == f"{s}|{tf}|RMI|RMI|LS|O50|X0|S2"
            assert a in ROWS[s] and o in ROWS[s]
    assert R.claim33_pairs(EUR) == [] and R.claim33_pairs("XAGUSDm") == []          # 8.2: G, B


def test_h_claim33_executes_both_rows_and_grades_pf(gold, btc):
    ev = Evidence({GOLD: gold, BTC: btc, EUR: None})                                  # a claim market is not graded
    got = R.claim33(ev)
    assert len(got) == 6 and [(r["symbol"], r["tf"]) for r in got] == [(s, tf) for s in (GOLD, BTC)
                                                                        for tf in ("4H", "1H", "1D")]
    for r in got:
        assert set(R.CLAIM_KEYS) <= set(r) and r["claim"] == 33 and r["class"] == "D" and r["window"] == "cw"
        ctx = ev.context(r["symbol"])
        a, z = ev.span("cw", r["symbol"])
        adx, o50 = r["rows"].split(" against ")
        for key, n_key, vid in (("pf_adx20", "trades_adx20", adx), ("pf_o50", "trades_o50", o50)):
            tr = S.run_exec3(ctx.mk, R.build(V(vid), ctx), a, z, 1.0).trades
            assert same(np.float64(r[key]), np.float64(pf_of(tr))) and r[n_key] == len(tr), (r["symbol"], vid)
        testable = not (math.isnan(r["pf_adx20"]) or math.isnan(r["pf_o50"]))
        assert r["holds"] == ((r["pf_adx20"] > r["pf_o50"]) if testable else None)
        assert r["information"] is (r["tf"] != "4H")
        assert (r["start"], r["end"]) == (str(a), str(z))
    assert any(r["holds"] is not None for r in got)                                    # PFs that exist on these bars
    e1 = R.claim33(Evidence({GOLD: gold}, windows=("cw", "e1")))
    assert [r["window"] for r in e1] == ["cw"] * 3 + ["e1"] * 3
    assert all(r["information"] for r in e1 if r["window"] == "e1")                   # 8.1: e1 is information
    with pytest.raises(ValueError):
        R.claim33(Evidence({GOLD: gold}, windows=("dv",)))                             # the claims read cw (8.1)


@pytest.fixture
def folders(tmp_path, monkeypatch):
    """Both studies' folders as the shim's guard reads them: empty tmp folders, so the seal is closed whatever the
    repository holds (``freeze_both`` opens it; the static scan allows a test exactly this: STUDY_DIR, ROUND2_DIR)."""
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


@pytest.fixture(scope="module")
def inside_e1():
    """Gold and BTC (with synthetic klines) from 2020-06-01 to 2020-12-18 (synthetic): a span inside e1 that the
    markets hold, so that claim 33's rows can execute there once both folders are frozen."""
    t0 = M.s_of("2020-06-01")
    return {GOLD: S.Context3(walk(200, 47, slow=0.08, start=t0)),
            BTC: S.Context3(walk(200, 48, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=49, slow=0.08, start=t0))}


def test_h_claim33_refuses_every_sealed_window_before_both_freezes_and_opens_after(gold, btc, inside_e1, folders):
    """PREREG 3.3 drives each claim extra with e0, e1, e2 and the forward window. Claim 33 reads cw, and e1 only after
    both freezes (8.1): e0, e2 and the forward window are refused always (ValueError); e1 is refused before both
    freezes (SealedError, the shim's guard in ``run_exec3``), on its own span (the evidence gives none) and on a span
    inside it that the evidence gives and the market holds; once both folders are frozen that span gives the three
    rows, information (8.1)."""
    def ev(ctxs, windows, span=None):
        e = SimpleNamespace(symbols=tuple(ctxs), context=lambda s: ctxs[s], windows=windows)
        if span is not None:
            e.span = lambda w, s: span
        return e
    inside = ("2020-09-01", "2020-12-01")                                     # inside e1 (2018-11-13 to 2021-01-01)
    for frozen in (False, True):
        if frozen:
            freeze_both(folders)
        assert S.both_frozen() is frozen
        for s, ctx in ((GOLD, gold), (BTC, btc)):
            for w in ("e0", "e2", "fwd"):
                with pytest.raises(ValueError, match="claim 33 is graded on cw"):
                    R.claim33(ev({s: ctx}, (w,)))
            if not frozen:
                with pytest.raises(S.SealedError):
                    R.claim33(ev({s: ctx}, ("e1",)))
        for s, ctx in inside_e1.items():
            if not frozen:
                with pytest.raises(S.SealedError):
                    R.claim33(ev({s: ctx}, ("e1",), inside))
                continue
            rows = R.claim33(ev({s: ctx}, ("e1",), inside))
            assert [(r["symbol"], r["window"], r["tf"]) for r in rows] == [(s, "e1", tf) for tf in ("4H", "1H", "1D")]
            assert all(r["information"] and (r["start"], r["end"]) == inside for r in rows), s


def test_h_claim33_part_reads_pf_as_8_1_says():
    def part(pa, po, tf="4H", role="D", w="cw"):
        return R.claim33_part(GOLD, w, tf, role, "a", "o", pa, po, 10, 12, "2021-01-01", "2026-11-01")
    assert part(1.43, 1.2)["holds"] is True and part(1.2, 1.43)["holds"] is False
    assert part(1.2, 1.2)["holds"] is False                                              # strict (D)
    assert part(NAN, 1.2)["holds"] is None and part(1.2, NAN)["holds"] is None         # a PF that does not exist
    assert "cannot be tested here" in part(NAN, 1.2)["verdict"]
    assert part(INF, 5.0)["holds"] is True and part(INF, INF)["holds"] is False        # no losing trade: a number
    assert part(1.5, 1.0)["information"] is False and part(1.5, 1.0, "1H", "information")["information"] is True
    assert part(1.5, 1.0, w="e1")["information"] is True and part(1.5, 1.0)["verdict"] == "holds"


def test_h_claim67_and_7_12_pairs():
    for s in C.SYMBOLS:
        c67 = R.claim67_pairs(s)
        assert c67 == [(f"{s}|4H|RMI|RMI|{side}|F0|X0|S2", f"{s}|4H|RMI|RMI|{side}|F0|{x}|S2")
                       for side in ("LS", "LO") for x in ("XT2", "XT3")]
        pr = R.pairs(s)
        assert [(a, b) for a, b, _ in pr] == [(f"{s}|{tf}|RMI|RMI-R|{side}|F0|X0|S2",
                                               f"{s}|{tf}|RMI|RMI|{side}|F0|X0|S2")
                                              for tf in C.TFS for side in ("LS", "LO")]
        assert all("does volume help" in w for _, _, w in pr)
        assert all(a in ROWS[s] and b in ROWS[s] for a, b in c67) and all(a in ROWS[s] and b in ROWS[s]
                                                                          for a, b, _ in pr)
    for s in C.CLAIM_SYMBOLS:
        assert R.claim67_pairs(s) == [] and R.pairs(s) == []


def test_h_code_facts_settle_8_4s_rmi_statement():
    facts = R.code_facts()
    assert [f["statement"] for f in facts] == [
        "the line is the average of RSI and MFI", "a buy on a cross above 66 while a fast EMA rises",
        "a sell below 30", "the sell also needs the EMA to fall", "the fast EMA is EMA(5)"]
    assert all(f["holds"] is True for f in facts)
    assert (RMI.DEFAULTS["length"], RMI.DEFAULTS["pmom"], RMI.DEFAULTS["nmom"], RMI.EMA_LEN) == (14, 66, 30, 5)   # 6.3
