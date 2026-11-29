"""
Pivot Point SuperTrend's rule module (``backtesting/research/tradeiq3_rules_ppst.py``): the rows of PREREG 6.2 with their
tokens, statuses and counts (6.11, 6.12), the series they read (3.5), their Execs under the video's protocol (4.2) with
the exit and stop tokens of 4.5, their causality (7.5 item 2), and the extras of claims 26 and 27 (8.2, 8.3).

(a) The grid: every row of 6.2's table, written here from the plan's text, and nothing else (73 on gold and on BTC, V
    and K on each claim market, none on a transfer market); ``C.check_counts`` on all six grid symbols; the ids,
    statuses and series; the reads of 3.5 per row and 6.12's split of the eligible rows (6 not examinable: the 1D E200
    rows and the C1 rows with E200-1D).
(b) Hand-made bars with an injected PPST output (port A's contract, set through the Context's cache, so every event,
    level and price is known by hand), one test per row family of 6.2, every trade checked exactly through the shim's
    ``run_exec3``: the base set (a flip opens, the opposite flip exits and reverses, LO, the S2 stop and then flat
    until the next flip, a filter that refuses the short while the sell still exits, the 4H and 1D fills); the C1
    extras (the last closed 4H or 1D bar's EMA(200) side); the exits (XT2, XT3, XBE, and XTL on TUp for longs and
    TDown for shorts, a crossed level); PP-SAR (no stop, always in); PP-TIE-L / R / B (each its own tie reading); SA
    (the script's Wilder ATR(10)); the claim-market rows V and K.
(c) The wiring with the real port on synthetic markets: port A with 6.2's inputs and the exports for the combo module;
    every row's Exec against an expectation built here from port A and 4.2 / 4.5 (not from ``signal_exec``); the tie
    rows on a coarse price grid where equal neighbours occur; the series values (3.5's merge check) equal what the rows
    read and AG-PPST's side.
(d) Causality: ``C.assert_causal`` on every rule kind and token (synthetic gold-like, BTC and claim markets); a planted
    one-bar peek and port A's own look-ahead reading (a pivot stored on its own bar) are caught.
(e) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check through the memory lock
    with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PPST=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_ppst.py -k real
(f) Words, refusals, the warm-up, the cache keys, 7.12's pairs with ST's rows.
(g) The claims: claim 26's counts against a plain transcription and on injected lines, claim 27's episode tests on
    hand-made trade lists and both extras' rows on synthetic evidence (gold in March 2023, BTC in October 2026), with
    their information flag (8.1, reading 11); V(ST) is the ST module's own row and run (reading 7); the sealed windows
    (3.3): ``claim26_stats``, ``claim26`` and ``claim27`` refuse e0, e1, e2 and fwd while either FINALISTS.md is
    missing or does not match, and open once both match (temporary folders).
(h) No loader or scorer of studies 1-2 here (PREREG 3.3).

Synthetic markets lie inside study 4's open span [2021-01-01, 2026-11-13), so the shim's guard admits them; the
sealed-window tests of (g) build theirs from the symbol's data start, and past 2026-11-13 only after both freezes in
temporary folders. No store, no Binance file and no real-market P/L. Section (e) loads the real bars through the shim's
``load3`` and prints nothing but pass or fail (PREREG 3.4, 11 item 9).
"""

from __future__ import annotations

import ast
import functools
import hashlib
import math
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.data import store
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_ppst as PP
from backtesting.research import tradeiq3_ind_st as STP
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_ppst as P
from backtesting.research import tradeiq3_rules_st as ST

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC = C.GOLD, C.BTC
MIN = {"1H": 60, "4H": 240, "1D": 1440}      # M1 bars per signal bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_PPST"               # the opt-in of section (e), run through heavy.sh
TIES = {"PP": "strict", "PP-SAR": "strict", "PP-TIE-L": "left", "PP-TIE-R": "right", "PP-TIE-B": "both"}   # 6.2

ROWS = {s: {v.id: v for v in P.variants(s)} for s in C.GRID_SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 5.4's common filter set, its C1 extras and 6.2's table, restated from the plan's text
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
      "1D": ("F0", "E200", "F1", "ADX20", "D50")}
C1 = {"1H": ("E200-4H", "E200-1D", "F2-1D"), "4H": ("E200-1D",)}


def plan_rows(symbol):
    """{id: status} of every row 6.2 gives ``symbol``."""
    rows = {}

    def add(tf, rule, side, filt, exit, stop, status):
        vid = f"{symbol}|{tf}|PPST|{rule}|{side}|{filt}|{exit}|{stop}"
        assert vid not in rows
        rows[vid] = status
    for tf in ("1H", "4H", "1D"):                                    # PP, the base set: 38
        for side in ("LS", "LO"):
            for f in CF[tf]:
                add(tf, "PP", side, f, "X0", "S2", "eligible")
    for tf in ("1H", "4H"):                                          # PP, the C1 extras ("as ST"): 8
        for side in ("LS", "LO"):
            for f in C1[tf]:
                add(tf, "PP", side, f, "X0", "S2", "eligible")
    for side in ("LS", "LO"):                                        # PP, the exits: 16 (K = E200)
        for f in ("F0", "E200"):
            for x in ("XT2", "XT3", "XBE", "XTL"):
                add("4H", "PP", side, f, x, "S2", "eligible")
    for tf in ("1H", "4H", "1D"):                                    # PP-SAR, the script's own model: 6
        for side in ("LS", "LO"):
            add(tf, "PP-SAR", side, "F0", "X0", "S0", "eligible")
    for rule in ("PP-TIE-L", "PP-TIE-R", "PP-TIE-B"):                # the other pivot-tie readings: 3
        add("4H", rule, "LS", "F0", "X0", "S2", "sensitivity")
    for side in ("LS", "LO"):                                        # PP with its own ATR(10) stop: 2
        add("4H", "PP", side, "F0", "X0", "SA", "sensitivity")
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_2s_table_and_nothing_else(symbol):
    vs = P.variants(symbol)
    want = plan_rows(symbol)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == len(want) == 73                                            # 6.2's total
    assert sum(1 for s in want.values() if s == "eligible") == 68                # "68 eligible"
    assert P.plan_counts(symbol) == {("PPST", "eligible"): 68, ("PPST", "sensitivity"): 5} == P.expected_counts(symbol)
    C.check_counts("ppst", symbol, vs)
    assert C.expected_rows("ppst", symbol) == {"eligible": 68, "sensitivity": 5}
    for v in vs:
        p = v.params
        assert (v.symbol, v.family, v.script, p["module"], p["signal"]) == (symbol, "PPST", "PPST", "ppst", "ppst")
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
        rule = p["rule"]
        assert p["series"] == (("PPST",) if rule in ("PP", "PP-SAR") else (f"PPST ({rule})",))
        assert p["volume"] == "auto"                                             # the script reads no volume
    ids = C.video_ids(symbol, "ppst")
    assert ids["K"] == f"{symbol}|4H|PPST|PP|LS|E200|X0|S2" and set(ids.values()) <= set(want)    # K3 (6.2)
    assert sum(e[7] for e in P.TABLE) == 73 and [e[7] for e in P.TABLE] == [38, 8, 16, 6, 3, 2]


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS)
def test_a_the_claim_markets_have_v_and_k(symbol):
    vs = P.variants(symbol)
    assert [v.id for v in vs] == [f"{symbol}|4H|PPST|PP|LS|F0|X0|S2", f"{symbol}|4H|PPST|PP|LS|E200|X0|S2"]   # 6.11
    assert all(v.params["status"] == "claim-market information" and not v.eligible for v in vs)
    assert P.plan_counts(symbol) == {("PPST", "claim-market information"): 2} == P.expected_counts(symbol)
    C.check_counts("ppst", symbol, vs)


@pytest.mark.parametrize("symbol", C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_a_transfer_market(symbol):
    assert P.variants(symbol) == [] and P.plan_counts(symbol) == {} and P.expected_counts(symbol) == {}
    with pytest.raises(ValueError):
        P.variants("ETHUSDm")
    with pytest.raises(ValueError):
        P.expected_counts("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("ppst", s, P.variants(s))
    assert sum(len(P.variants(s)) for s in C.GRID_SYMBOLS) == 73 + 73 + 4 * 2


def test_a_the_reads_of_every_row():
    R = C.Read
    for symbol in C.GRID_SYMBOLS:
        for v in P.variants(symbol):
            reads = C.reads_of(v)
            rule, tf, filt = v.params["rule"], v.tf, v.params["filter"]
            assert reads[0] == R("ATR(14)", tf, "")                               # the S2 stop, S0's risk and R14
            sig = R("PPST" if rule in ("PP", "PP-SAR") else f"PPST ({rule})", tf, "")
            assert reads[1] == sig                                                # no volume (spec section 6)
            own = () if filt == "F0" else tuple(R(k, t, "") for k, t in F3.series_of(filt, tf))
            assert reads[2:] == tuple(r for r in own if r != sig), v.id          # XTL and SA read PPST's own
            assert C.warmup(sig) == 53                                            # 3.5's W
    base = C.get("PPST")
    assert (base.w, base.merge, base.exact, base.volume) == ({"1H": 53, "4H": 53, "1D": 53}, True, (), False)
    for rule in ("PP-TIE-L", "PP-TIE-R", "PP-TIE-B"):                             # derived from "PPST", 4H only
        d = C.get(f"PPST ({rule})")
        assert d.tfs == ("4H",) and d.w == {"4H": 53} and d.compute is not None
        assert (d.merge, d.exact, d.volume, d.zero_run, d.row) == (True, (), False, 0, base.row)
        with pytest.raises(ValueError):
            C.warmup(C.Read(d.key, "1H", ""))


# 3.5's expected bar counts at the required windows' starts (gold e1 and e2, BTC e1); DATA.md's counts decide
BARS_AT_START = {GOLD: {"1H": 5700, "4H": 1450, "1D": 246}, BTC: {"1H": 7580, "4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_of_the_eligible_rows(symbol):
    """6.12: PPST has 68 eligible rows per symbol, 62 selectable and 6 not examinable: the 1D rows with E200 and the C1
    rows with E200-1D (EMA(200) of 1D needs 461 bars, 3.5). Every other eligible row's reads fit the bars expected
    before the required windows."""
    late = []
    for v in P.variants(symbol):
        if v.params["status"] != "eligible":
            continue
        if any(C.warmup(r) > BARS_AT_START[symbol][r.tf] for r in C.reads_of(v)):
            late.append(v.id)
    want = [f"{symbol}|1D|PPST|PP|{s}|E200|X0|S2" for s in ("LS", "LO")]
    want += [f"{symbol}|{tf}|PPST|PP|{s}|E200-1D|X0|S2" for tf in ("1H", "4H") for s in ("LS", "LO")]
    assert sorted(late) == sorted(want) and 68 - len(late) == 62


# ───────────────────────────── hand-made bars and an injected PPST output ─────────────────────────────

def market(o, h, l, c, sp=0.02, symbol=GOLD, n=None, t0=T0):
    """A shim market (``TMarket3``) of continuous M1 bars from ``t0``: signal bar b of tf holds minutes MIN[tf] b ..
    MIN[tf] (b + 1) - 1, so a decision at its close fills at minute MIN[tf] (b + 1)."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    k = len(o)
    return S.TMarket3(symbol, {"t": int(t0) + 60 * np.arange(k, dtype=np.int64), "o": o, "h": h, "l": l, "c": c,
                               "spread_mean": np.full(k, float(sp)), "n": np.ones(k) if n is None else np.asarray(n)})


def flat(nbars, tf, p=100.0, w=0.02):
    """M1 arrays of ``nbars`` bars of ``tf`` at one price: open = close = p, high p + w, low p - w (ATR(14) = 2w)."""
    k = nbars * MIN[tf]
    o = np.full(k, p)
    return [o, o + w, o - w, o.copy()]


def fake_ppst(n, buy=(), sell=(), tup=None, tdown=None, atr=0.04, ph=None, pl=None, tsl=None):
    """An output of port A's contract (``tradeiq3_ind_ppst.KEYS``): the given flips (the trend turns at each), lines
    TUp and TDown, the script's ATR(10) and pivots; the trailing line is TUp in an up trend and TDown in a down one
    unless ``tsl`` is given; every other key na."""
    out = {k: np.full(n, NAN) for k in PP.FLOAT_KEYS}
    b, s = np.zeros(n, bool), np.zeros(n, bool)
    b[list(buy)], s[list(sell)] = True, True
    assert not (b & s).any()
    ev = np.flatnonzero(b | s)
    cur = -1 if len(ev) and b[ev[0]] else 1
    trend = np.empty(n, np.int8)
    for t in range(n):
        cur = 1 if b[t] else (-1 if s[t] else cur)
        trend[t] = cur
    out.update(trend=trend, buy=b, sell=s, change=b | s)
    for k, x in (("tup", tup), ("tdown", tdown), ("ph", ph), ("pl", pl)):
        if x is not None:
            out[k] = np.asarray(x, np.float64)
    out["tsl"] = np.asarray(tsl, np.float64) if tsl is not None else np.where(trend == 1, out["tup"], out["tdown"])
    out["atr"] = np.broadcast_to(np.asarray(atr, np.float64), (n,)).copy()
    assert tuple(sorted(out)) == tuple(sorted(PP.KEYS))
    return {k: out[k] for k in PP.KEYS}


def inject(ctx, tf, out, ties="strict"):
    got = ctx.get(P.MODULE, tf, P.port_params(ties), lambda: out)
    assert got is out
    return out


def hand(arrays, tf, sp=0.02, symbol=GOLD, ties="strict", **events):
    """The Context3 of the market of ``arrays`` with a fake PPST output injected on ``tf`` under ``ties``."""
    ctx = S.Context3(market(*arrays, sp=sp, symbol=symbol))
    inject(ctx, tf, fake_ppst(len(ctx.bars(tf)), **events), ties)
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


# ───────────────────────────── (b) one test per row family of 6.2, every trade by hand ─────────────────────────────

def test_b_the_base_set_a_flip_opens_the_opposite_flip_exits_and_reverses():
    """PP, the base set (4.2): XAUUSDm|1H|PPST|PP|LS|F0|X0|S2 on flat bars at 100 (spread 0.02): the buy flip of bar 20
    opens a long at the ask (100.02) at minute 60 x 21; the sell flip of bar 30 closes it at the bid at minute 1860 and
    opens a short there; the buy flip of bar 40 closes the short at the ask and reverses; the last long closes at the
    window's end. The flips alternate, so no event is ever busy. LO: the sell only exits."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    v = V("XAUUSDm|1H|PPST|PP|LS|F0|X0|S2")
    ex = P.build(v, ctx)
    atr = np.asarray(ctx.atr("1H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events" and ex.tf == "1H"
    assert E.bar.tolist() == [20, 30, 40] and E.side.tolist() == [1, -1, 1]
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar])                       # S2: 2 x ATR(14) from the fill
    assert np.isnan(E.target_r).all() and np.isnan(E.be_r).all() and np.isnan(E.stop_level).all()
    assert np.isnan(E.risk).all() and ex.tighten_long is None and ex.tighten_short is None
    assert np.flatnonzero(ex.exit_long).tolist() == [30] and np.flatnonzero(ex.exit_short).tolist() == [20, 40]
    r = run(ctx, ex)
    end = end_of(ctx)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    assert r.counts["busy"] == 0 and r.counts["taken"] == 3
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # S2: R14 is R (4.4)
    assert r.trades.r.iloc[0] == pytest.approx(-0.02 / (2.0 * atr[20]))
    lo = P.build(V("XAUUSDm|1H|PPST|PP|LO|F0|X0|S2"), ctx)
    assert lo.exit_short is None and (lo.entries.side == 1).all() and lo.entries.bar.tolist() == [20, 40]
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_after_the_s2_stop_the_row_is_flat_until_the_next_flip():
    """After a stop the row is flat until the next event of either side (4.2 step 6), which for PPST's alternating
    flips is always of the other side: the long of bar 20 is stopped by a low of 99.5 at minute 1390, and the next
    trade is the short of the sell flip of bar 30."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5                         # a low far below the S2 stop (100.02 - 2 x ATR(14))
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    r = run(ctx, P.build(V("XAUUSDm|1H|PPST|PP|LS|F0|X0|S2"), ctx))
    stop = 100.02 - 2.0 * atr[20]
    # the stop fills at its level inside the M1 bar, less one spread (4.1)
    assert rows(r) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end_of(ctx), 100.02, 100.0, "end")]


def test_b_the_base_set_a_filter_refuses_the_short_and_the_sell_still_exits():
    """XAUUSDm|1H|PPST|PP|LS|E200|X0|S2 on a rising market (the close above its EMA(200) from bar 1): the filter allows
    longs only (5.3), so the sell flip exits the long and opens nothing (reading 3 of the plan), as the LO row does."""
    k = 80 * 60
    p = 100.0 + 0.0001 * np.arange(k)
    ctx = hand([p, p + 0.02, p - 0.02, p.copy()], "1H", buy=(20, 40), sell=(30,))
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = P.build(V("XAUUSDm|1H|PPST|PP|LS|E200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40] and np.flatnonzero(ex.exit_long).tolist() == [30]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"),
            (1, 2460, end, r9(o[2460] + 0.02), r9(c[end]), "end")]
    assert rows(run(ctx, ex)) == want
    assert rows(run(ctx, P.build(V("XAUUSDm|1H|PPST|PP|LO|F0|X0|S2"), ctx))) == want


@pytest.mark.parametrize("tf", ["4H", "1D"])
def test_b_the_base_set_on_4h_and_1d_fills_at_the_open_after_the_bars_close(tf):
    m = MIN[tf]
    ctx = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
    r = run(ctx, P.build(V(f"XAUUSDm|{tf}|PPST|PP|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(ctx), 100.0, 100.02, "end")]


def updown(hours_up=60, hours_down=100, p0=100.0, top=108.0, bottom=92.0, w=0.02):
    """M1 arrays of 1H bars rising linearly from p0 to ``top`` over ``hours_up`` hours, then falling to ``bottom``."""
    up = np.linspace(p0, top, hours_up * 60, endpoint=False)
    dn = np.linspace(top, bottom, hours_down * 60)
    p = np.concatenate([up, dn])
    return [p, p + w, p - w, p.copy()]


def test_b_the_c1_extras_read_the_last_closed_higher_bar():
    """PP, the C1 extras (5.4; 5.3: E200-4H on 1H rows): the side of the last CLOSED 4H bar's close against its own
    EMA(200) gates the 1H flips. On a market that rises for 60 hours and then falls, longs are allowed first and
    shorts after the 4H closes cross below their EMA(200): the long of bar 20 exits at the refused sell of bar 50,
    the long of bar 70 exits at the allowed sell of bar 130, which opens a short. The M1 bars are 4 wide, so the S2
    stops (2 x ATR(14), about 16) lie beyond the moves. Every other C1 row's candidates are exactly its filter's
    allowed flips, and its exits the unfiltered opposite flips."""
    ctx = hand(updown(w=4.0), "1H", buy=(20, 70), sell=(50, 130))
    al, ash = F3.allow(ctx, "1H", "E200-4H")
    assert al[20] and al[50] and not ash[50] and al[70] and ash[130] and not al[130]
    ex = P.build(V("XAUUSDm|1H|PPST|PP|LS|E200-4H|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 70, 130] and ex.entries.side.tolist() == [1, 1, -1]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    m = lambda b: 60 * (b + 1)                                                    # noqa: E731 - the fill minute
    assert rows(run(ctx, ex)) == [(1, m(20), m(50), r9(o[m(20)] + 0.02), r9(o[m(50)]), "signal"),
                                  (1, m(70), m(130), r9(o[m(70)] + 0.02), r9(o[m(130)]), "signal"),
                                  (-1, m(130), end, r9(o[m(130)]), r9(c[end] + 0.02), "end")]
    for vid in ("XAUUSDm|1H|PPST|PP|LS|E200-1D|X0|S2", "XAUUSDm|1H|PPST|PP|LO|F2-1D|X0|S2",
                "XAUUSDm|4H|PPST|PP|LS|E200-1D|X0|S2"):
        v = V(vid)
        ctx2 = hand(updown(), v.tf, buy=(20, 30) if v.tf == "4H" else (20, 70),
                    sell=(25, 35) if v.tf == "4H" else (50, 130))
        a2, s2 = F3.allow(ctx2, v.tf, v.params["filter"])
        e2 = P.build(v, ctx2)
        b, s = np.asarray(e2.buy), np.asarray(e2.sell)
        cand = b & a2 | (s & s2 if v.params["side"] == "LS" else np.zeros(len(b), bool))
        assert e2.entries.bar.tolist() == np.flatnonzero(cand).tolist(), vid
        assert np.array_equal(e2.exit_long, s), vid


def test_b_the_exits_xt2_and_xt3_targets_from_the_fill():
    """PP, the exits (4.5): XT2's target at 2 x the initial risk from the fill is touched by a high of 100.22 at minute
    5140; XT3's (3 x) is not, and the long runs to the sell flip."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.22
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + 2 * risk < 100.22 < 100.02 + 3 * risk
    end = end_of(ctx)
    xt2 = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|XT2|S2"), ctx)
    assert (xt2.entries.target_r == 2.0).all()
    assert rows(run(ctx, xt2)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target"),
                                   (-1, 9840, end, 100.0, 100.02, "end")]
    xt3 = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|XT3|S2"), ctx)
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
    xbe = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|XBE|S2"), ctx)
    assert (xbe.entries.be_r == 1.0).all()
    assert rows(run(ctx, xbe))[0] == (1, 5040, 5141, 100.02, 99.98, "gap stop")
    assert rows(run(ctx, P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2"), ctx)))[0] == (1, 5040, 9840, 100.02, 100.0,
                                                                                    "signal")


def test_b_the_exits_xtl_trails_tup_for_longs_and_tdown_for_shorts():
    """XTL (4.5: "PPST TUp(b) and TDown(b)"): a long trails TUp, a short TDown. The decision bar's own level (bar 20:
    TUp 100.5, which would exit at once) is not used; bar 21's TUp of 99.95 applies from the open of bar 22 (minute
    5280) and a low of 99.9 at minute 5530 stops the long there (99.95 less a spread). Bar 21's TDown of 101.0 would
    exit a long at once and is not the long's level. The short from the sell flip of bar 40 trails bar 41's TDown of
    100.05 from minute 10080; a high of 100.1 (ask 100.12) stops it at minute 10110. Bar 41's TUp of 99.0 would exit a
    short at once and is not the short's level."""
    bars = flat(60, "4H")
    bars[2][240 * 23 + 10] = 99.9
    bars[1][240 * 42 + 30] = 100.1
    n = 60
    tup, tdown = np.full(n, NAN), np.full(n, NAN)
    tup[20], tup[21], tup[41] = 100.5, 99.95, 99.0
    tdown[21], tdown[40], tdown[41] = 101.0, 99.5, 100.05
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), tup=tup, tdown=tdown)
    ex = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|XTL|S2"), ctx)
    assert np.array_equal(ex.tighten_long, tup, equal_nan=True) and np.array_equal(ex.tighten_short, tdown,
                                                                                   equal_nan=True)
    assert all(a is b for a, b in zip(P.lines(ctx, "4H"), (P.ppst_of(ctx, "4H")["tup"], P.ppst_of(ctx, "4H")["tdown"])))
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 5040, 5530, 100.02, 99.93, "stop"), (-1, 9840, 10110, 100.0, 100.07, "stop"),
                                  (1, 12240, end, 100.02, 100.0, "end")]
    lo = P.build(V("XAUUSDm|4H|PPST|PP|LO|F0|XTL|S2"), ctx)
    assert lo.tighten_short is None and rows(run(ctx, lo))[0] == (1, 5040, 5530, 100.02, 99.93, "stop")
    k3 = P.build(V("XAUUSDm|4H|PPST|PP|LS|E200|XTL|S2"), ctx)              # the K row: the same lines, E200's entries
    al, ash = F3.allow(ctx, "4H", "E200")
    want = [b for b, ok in ((20, al[20]), (40, ash[40]), (50, al[50])) if ok]
    assert k3.entries.bar.tolist() == want and np.array_equal(k3.tighten_long, tup, equal_nan=True)
    assert np.array_equal(k3.tighten_short, tdown, equal_nan=True)


def test_b_the_exits_xtl_a_level_already_crossed_at_the_open_is_a_market_exit():
    n = 60
    tup = np.full(n, NAN)
    tup[23] = 100.5                                  # at or above the bid (100.0) at the open of bar 24 (minute 5760)
    ctx = hand(flat(n, "4H"), "4H", buy=(20,), sell=(40,), tup=tup)
    r = run(ctx, P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|XTL|S2"), ctx))
    assert rows(r)[0] == (1, 5040, 5760, 100.02, 100.0, "signal") and r.counts["tighten_exits"] == 1


def test_b_pp_sar_has_no_stop_and_is_always_in():
    """PP-SAR, the script's own model (6.2; S0, 4.5): no stop, so the low of 99.5 that stops the S2 row does not end
    the long; each flip reverses the LS position (always in from the first flip), the LO row is long or flat. R is
    measured on 2 x ATR(14) at the decision bar (4.4), and R14 is R."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    end = end_of(ctx)
    sar = P.build(V("XAUUSDm|1H|PPST|PP-SAR|LS|F0|X0|S0"), ctx)
    E = sar.entries
    assert np.isnan(E.stop_dist).all() and np.isnan(E.stop_level).all() and np.array_equal(E.risk, 2.0 * atr[E.bar])
    r = run(ctx, sar)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    tr = r.trades
    assert np.allclose(tr.r.to_numpy(), tr.pnl.to_numpy() / (ctx.mk.k * 2.0 * atr[tr.bar.to_numpy()]))
    assert np.array_equal(tr.r14.to_numpy(), tr.r.to_numpy())
    s2 = rows(run(ctx, P.build(V("XAUUSDm|1H|PPST|PP|LS|F0|X0|S2"), ctx)))
    assert s2[0][5] == "stop" and s2[0][2] == 1390                               # the S2 row is stopped there
    lo = run(ctx, P.build(V("XAUUSDm|1H|PPST|PP-SAR|LO|F0|X0|S0"), ctx))
    assert rows(lo) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]
    for tf in ("4H", "1D"):
        c2 = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
        m = MIN[tf]
        assert rows(run(c2, P.build(V(f"XAUUSDm|{tf}|PPST|PP-SAR|LS|F0|X0|S0"), c2))) == [
            (1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(c2), 100.0, 100.02, "end")]


def test_b_pp_sar_an_event_without_atr14_opens_nothing():
    """4.2 step 3 extended to S0's risk: a flip whose ATR(14) does not exist (bar 5 of the 4H bars) opens nothing, so
    PP-SAR waits for the next flip there."""
    ctx = hand(flat(40, "4H"), "4H", buy=(5, 25), sell=(15,))
    sar = P.build(V("XAUUSDm|4H|PPST|PP-SAR|LS|F0|X0|S0"), ctx)
    assert sar.entries.bar.tolist() == [15, 25] and sar.dropped["no_atr"].tolist() == [5]
    assert rows(run(ctx, sar))[0][:3] == (-1, 240 * 16, 240 * 26)


def test_b_pp_tie_rows_trade_their_own_tie_reading():
    """PP-TIE-L, PP-TIE-R and PP-TIE-B (6.2; reading 1): each trades the flips of port A under its own pivot-tie
    reading ("left", "right", "both"), PP those of the strict reading. Four different outputs are injected."""
    ctx = hand(flat(60, "4H"), "4H", buy=(20,), sell=(30,))
    events = {"strict": (20, 30), "left": (22, 32), "right": (24, 34), "both": (26, 36)}
    for ties in ("left", "right", "both"):
        b, s = events[ties]
        inject(ctx, "4H", fake_ppst(60, buy=(b,), sell=(s,)), ties)
    end = end_of(ctx)
    for rule in ("PP", "PP-TIE-L", "PP-TIE-R", "PP-TIE-B"):
        b, s = events[TIES[rule]]
        ex = P.build(V(f"XAUUSDm|4H|PPST|{rule}|LS|F0|X0|S2"), ctx)
        assert np.flatnonzero(ex.buy).tolist() == [b] and np.flatnonzero(ex.sell).tolist() == [s], rule
        assert rows(run(ctx, ex)) == [(1, 240 * (b + 1), 240 * (s + 1), 100.02, 100.0, "signal"),
                                      (-1, 240 * (s + 1), end, 100.0, 100.02, "end")], rule


def test_b_sa_stops_at_2_x_the_scripts_own_atr10():
    """SA (4.5: "ST, PPST, PMAX and VST use Wilder ATR(10)"): the stop is 2 x PPST's own ATR (port A's ``atr``, here
    0.06) from the fill. A low of 99.92 at minute 5090 stops the S2 row (100.02 - 2 x ATR(14)) but not the SA row
    (100.02 - 0.12). The sell of bar 40 has no script ATR: SA drops that candidate before the harness (4.2 step 3), so
    the long still exits there and the row is flat until the buy of bar 50."""
    bars = flat(70, "4H")
    bars[2][5090] = 99.92
    atr10 = np.full(70, 0.06)
    atr10[40] = NAN
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), atr=atr10)
    atr = np.asarray(ctx.atr("4H", 14))
    assert 100.02 - 2 * atr[20] > 99.92 > 100.02 - 0.12
    end = end_of(ctx)
    sa = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|X0|SA"), ctx)
    assert sa.entries.bar.tolist() == [20, 50] and np.allclose(sa.entries.stop_dist, 0.12)
    assert sa.dropped["no_stop"].tolist() == [40]
    assert rows(run(ctx, sa)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    s2 = P.build(V("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2"), ctx)
    assert rows(run(ctx, s2)) == [(1, 5040, 5090, 100.02, r9(100.02 - 2 * atr[20] - 0.02), "stop"),
                                  (-1, 9840, 12240, 100.0, 100.02, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    lo = P.build(V("XAUUSDm|4H|PPST|PP|LO|F0|X0|SA"), ctx)
    assert lo.entries.bar.tolist() == [20, 50] and lo.dropped["no_stop"].tolist() == []


def test_b_the_claim_market_rows_v_and_k():
    """6.11: V(PPST) and K(PPST) on EURUSDm (k = 1,000 per 1.00 of price on 0.01 lot): V trades both sides; K (E200)
    on a rising market only the long, the sell flip exiting it."""
    ctx = hand(flat(60, "4H", p=1.1, w=0.0002), "4H", sp=0.00002, symbol="EURUSDm", buy=(20,), sell=(30,))
    end = end_of(ctx)
    v = V("EURUSDm|4H|PPST|PP|LS|F0|X0|S2")
    assert rows(run(ctx, P.build(v, ctx))) == [(1, 5040, 7440, 1.10002, 1.1, "signal"),
                                               (-1, 7440, end, 1.1, 1.10002, "end")]
    k = 60 * 240
    p = 1.1 + 1e-7 * np.arange(k)
    ctx2 = hand([p, p + 0.0002, p - 0.0002, p.copy()], "4H", sp=0.00002, symbol="EURUSDm", buy=(20,), sell=(30,))
    kr = run(ctx2, P.build(V("EURUSDm|4H|PPST|PP|LS|E200|X0|S2"), ctx2))
    o = ctx2.mk.o
    assert rows(kr) == [(1, 5040, 7440, r9(o[5040] + 0.00002), r9(o[7440]), "signal")]
    assert ctx2.mk.k == 1000.0 and kr.trades.pnl.iloc[0] == pytest.approx(1000.0 * (o[7440] - o[5040] - 0.00002))
    with pytest.raises(ValueError):
        P.build(v, hand(flat(60, "4H"), "4H"))                                   # a EURUSDm row on gold's context


# ───────────────────────────── (c) the wiring with the real port ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, t0=T0, grid=None, slow=0.03):
    """A shim market of a random walk on swings of about 23, 4.3 and 0.9 days (PPST flips on every timeframe; ``slow``
    the 23-day swing's amplitude, a share of ``p0``), tick counts 1-59 per M1 bar; ``weekends``: shut from Friday
    21:00 to Sunday 23:00 UTC as gold is; ``grid``: every price rounded to multiples of it (equal neighbouring highs
    and lows then occur)."""
    rng = np.random.default_rng(seed)
    t = int(t0) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    k = len(t)
    x = (t - t[0]) / DAY
    c = (p0 + slow * p0 * np.sin(2 * np.pi * x / 23.0) + 0.0125 * p0 * np.sin(2 * np.pi * x / 4.3)
         + 0.004 * p0 * np.sin(2 * np.pi * x / 0.9) + np.cumsum(rng.normal(0.0, 0.00006 * p0, k)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.00015 * p0, k))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.00015 * p0, k))
    if grid is not None:
        o, h, l, c = (np.round(a / grid) * grid for a in (o, h, l, c))
        h, l = np.maximum(h, np.maximum(o, c)), np.minimum(l, np.minimum(o, c))
    n = rng.integers(1, 60, k).astype(np.float64)
    mk = S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(k, float(sp)), "n": n})
    return mk


@pytest.fixture(scope="module")
def gold():
    return S.Context3(walk(240, 51))


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(240, 52, symbol=BTC, sp=5.0, p0=30000.0))


@pytest.fixture(scope="module")
def ties_mk():
    return walk(200, 53, grid=2.0)               # a coarse grid: equal highs and lows within five 4H bars occur


def same(a, b):
    return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=np.asarray(a).dtype.kind == "f")


def port(ctx, tf, ties="strict"):
    """Port A called directly with 6.2's inputs (pivot period 2, ATR factor 3, ATR period 10) and a tie reading."""
    b = ctx.bars(tf)
    return PP.ppst(b.o, b.h, b.l, b.c, prd=2, factor=3.0, pd=10, ties=ties)


@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_port_with_6_2s_inputs_and_the_exports(gold, btc, tf):
    assert P.PP_INPUTS == PP.DEFAULTS == {"prd": 2, "factor": 3.0, "pd": 10}       # 6.2: the script's defaults
    assert {**P.PP_INPUTS, "ties": "strict"} == F3.PPST_INPUTS                   # AG-PPST reads the same computation
    for ctx in (gold, btc):
        for ties in ("strict", "left", "right", "both"):
            got = P.ppst_of(ctx, tf, ties)
            want = port(ctx, tf, ties)
            assert tuple(got) == PP.KEYS and all(same(got[k], want[k]) for k in PP.KEYS), (ctx.symbol, ties)
            assert all(not x.flags.writeable for x in got.values())
            assert P.ppst_of(ctx, tf, ties) is got                                # cached
        o = P.ppst_of(ctx, tf)
        buy, sell = P.main_signal(ctx, tf)
        assert buy is o["buy"] and sell is o["sell"] and buy.any() and sell.any() and not (buy & sell).any()
        tup, tdown = P.lines(ctx, tf)
        assert tup is o["tup"] and tdown is o["tdown"]
        assert same(P.direction_of(o), np.where(np.isfinite(o["tsl"]), o["trend"], 0))
        ev = np.flatnonzero(buy | sell)                                           # the flips alternate (6.2)
        assert np.all(buy[ev][1:] != buy[ev][:-1])


def expected_exec(ctx, v):
    """A row's Exec as 4.2 and 4.5 define it, built here from port A (not from ``signal_exec``): its events (the tie
    reading of its rule), the entries (LS both sides, LO longs; the filter's side at the decision close; ATR(14) and,
    for SA, the script's ATR positive), the stop (S2: 2 x ATR(14); SA: 2 x ATR(10); S0: none, risk 2 x ATR(14)),
    target and break-even, the exit masks (the opposite flips, unfiltered) and the trailing levels (XTL: TUp for longs,
    TDown for shorts)."""
    p = v.params
    rule, tf = p["rule"], v.tf
    o = port(ctx, tf, TIES[rule])
    buy, sell = o["buy"], o["sell"]
    n = len(ctx.bars(tf))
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
    stop = {"S2": 2.0 * atr[bars], "SA": 2.0 * o["atr"][bars], "S0": np.full(len(bars), NAN)}[p["stop"]]
    risk = 2.0 * atr[bars] if p["stop"] == "S0" else np.full(len(bars), NAN)
    xl, xs = sell.copy(), buy.copy() if p["side"] == "LS" else None
    tl = ts = None
    if p["exit"] == "XTL":
        tl, ts = o["tup"], (o["tdown"] if p["side"] == "LS" else None)
    return {"buy": buy, "sell": sell, "bar": bars, "side": side, "stop_dist": stop, "risk": risk, "exit_long": xl,
            "exit_short": xs, "tighten_long": tl, "tighten_short": ts,
            "target_r": {"XT2": 2.0, "XT3": 3.0}.get(p["exit"], NAN), "be_r": 1.0 if p["exit"] == "XBE" else NAN}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_rows_exec_is_4_2_and_4_5_on_the_port(gold, btc, symbol):
    ctx = gold if symbol == GOLD else btc
    traded = 0
    for v in P.variants(symbol):
        ex = P.build(v, ctx)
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
        for k in ("tighten_long", "tighten_short"):
            assert (getattr(ex, k) is None) == (want[k] is None), (v.id, k)
            if want[k] is not None:
                assert same(getattr(ex, k), want[k]), (v.id, k)
        assert ex.tighten_be is None and ex.legs == M.ONE_LEG, v.id
        traded += len(E) > 0
    assert traded >= 60                                                           # nearly every row trades here


def test_c_the_tie_rows_on_a_grid_where_equal_neighbours_occur(ties_mk):
    """6.2's tie readings (reading 14 of the plan; reading 1): on a coarse price grid equal highs and lows within five
    4H bars occur, so the readings find other pivots, and each tie row trades port A's flips under its reading."""
    ctx = S.Context3(ties_mk)
    strict = port(ctx, "4H")
    differs = 0
    for rule in ("PP-TIE-L", "PP-TIE-R", "PP-TIE-B"):
        o = port(ctx, "4H", TIES[rule])
        ex = P.build(V(f"XAUUSDm|4H|PPST|{rule}|LS|F0|X0|S2"), ctx)
        assert same(ex.buy, o["buy"]) and same(ex.sell, o["sell"]), rule
        assert np.isfinite(o["ph"]).sum() > np.isfinite(strict["ph"]).sum(), rule      # more pivots with ties
        differs += not (same(o["buy"], strict["buy"]) and same(o["sell"], strict["sell"]))
    assert differs >= 1
    both = port(ctx, "4H", "both")
    for k in ("ph", "pl"):                                                        # "both" holds "left" and "right"
        for one in ("left", "right"):
            assert not (np.isfinite(port(ctx, "4H", one)[k]) & ~np.isfinite(both[k])).any()


def test_c_the_series_values_are_what_the_rows_read(gold, btc, ties_mk):
    """3.5's merge check compares ``C.series_values`` of a row's reads: the events the row's Exec reads and the trend
    where the line exists, which is AG-PPST's side (``tradeiq3_filters.direction``). Run B (from a later bar) is port
    A on the bars from that bar on."""
    tctx = S.Context3(ties_mk)
    cases = [(gold, "XAUUSDm|1H|PPST|PP|LS|F0|X0|S2"), (gold, "XAUUSDm|4H|PPST|PP|LS|E200|XTL|S2"),
             (gold, "XAUUSDm|1D|PPST|PP-SAR|LO|F0|X0|S0"), (btc, "BTCUSDm|4H|PPST|PP|LO|F0|X0|SA"),
             (btc, "BTCUSDm|1H|PPST|PP|LS|STH|X0|S2")] + [(tctx, f"XAUUSDm|4H|PPST|{r}|LS|F0|X0|S2")
                                                         for r in ("PP", "PP-TIE-L", "PP-TIE-R", "PP-TIE-B")]
    for ctx, vid in cases:
        v = V(vid)
        ex = P.build(v, ctx)
        read = C.reads_of(v)[1]
        got = C.series_values(ctx, read)
        assert set(got) == {"buy", "sell", "direction"}, vid
        assert same(got["buy"], ex.buy) and same(got["sell"], ex.sell) and got["direction"].dtype == np.int8, vid
        if read.key == "PPST":
            d = np.asarray(F3.direction(ctx, v.tf, "PPST"))
            assert same(got["direction"], np.where(np.isfinite(d), d, 0.0).astype(np.int8)), vid
        b = ctx.bars(v.tf)
        k = len(b) // 3
        late = C.series_values(ctx, read, start=k)
        o = PP.ppst(b.o[k:], b.h[k:], b.l[k:], b.c[k:], **P.port_inputs(TIES[v.params["rule"]]))
        assert same(late["buy"], o["buy"]) and same(late["sell"], o["sell"]), vid
        assert same(late["direction"], P.direction_of(o)) and len(late["buy"]) == len(b) - k, vid


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD = ("XAUUSDm|1H|PPST|PP|LS|F0|X0|S2", "XAUUSDm|1H|PPST|PP|LS|STH|X0|S2", "XAUUSDm|1H|PPST|PP|LO|E200-4H|X0|S2",
               "XAUUSDm|1H|PPST|PP|LS|E200-1D|X0|S2", "XAUUSDm|4H|PPST|PP|LS|E200-1D|X0|S2",
               "XAUUSDm|4H|PPST|PP|LS|D50|X0|S2", "XAUUSDm|4H|PPST|PP|LS|ADX20|X0|S2",
               "XAUUSDm|4H|PPST|PP|LS|E200|XTL|S2", "XAUUSDm|4H|PPST|PP|LO|F0|XTL|S2",
               "XAUUSDm|4H|PPST|PP|LO|F0|XT2|S2", "XAUUSDm|4H|PPST|PP|LS|E200|XBE|S2",
               "XAUUSDm|4H|PPST|PP|LS|F0|XT3|S2", "XAUUSDm|4H|PPST|PP|LS|F0|X0|SA",
               "XAUUSDm|1H|PPST|PP-SAR|LS|F0|X0|S0", "XAUUSDm|4H|PPST|PP-TIE-L|LS|F0|X0|S2",
               "XAUUSDm|4H|PPST|PP-TIE-R|LS|F0|X0|S2", "XAUUSDm|4H|PPST|PP-TIE-B|LS|F0|X0|S2")
CAUSAL_GOLD_1D = ("XAUUSDm|1D|PPST|PP|LS|F0|X0|S2", "XAUUSDm|1D|PPST|PP|LO|E200|X0|S2",
                  "XAUUSDm|1D|PPST|PP|LS|D50|X0|S2", "XAUUSDm|1D|PPST|PP-SAR|LO|F0|X0|S0",
                  "XAUUSDm|1D|PPST|PP-SAR|LS|F0|X0|S0")
CAUSAL_BTC = ("BTCUSDm|1H|PPST|PP|LS|F0|X0|S2", "BTCUSDm|4H|PPST|PP|LS|E200|XTL|S2", "BTCUSDm|4H|PPST|PP|LS|F1|X0|S2",
              "BTCUSDm|1H|PPST|PP|LO|F2-1D|X0|S2", "BTCUSDm|4H|PPST|PP-SAR|LS|F0|X0|S0",
              "BTCUSDm|4H|PPST|PP|LO|F0|X0|SA", "BTCUSDm|4H|PPST|PP-TIE-B|LS|F0|X0|S2")


@pytest.fixture(scope="module")
def gold_like():
    return walk(120, 44, weekends=True)          # gold's sessions: Sunday stubs merge into Monday's 1D bar


@pytest.mark.parametrize("vid", CAUSAL_GOLD)
def test_d_every_gold_rule_kind_is_causal(gold_like, vid):
    v = V(vid)
    full = P.build(v, S.Context3(gold_like))
    assert len(full.entries) >= 3, vid                                            # decisions to test
    C.assert_causal(gold_like, lambda c: P.build(v, c), samples=5)
    bars = full.entries.bar[full.entries.bar < len(full.buy) - 1]
    C.assert_causal(gold_like, lambda c: P.build(v, c), at=bars[::3])


@pytest.fixture(scope="module")
def gold_d1():
    return walk(300, 47, weekends=True, slow=0.12)     # swings large enough for the 1D bands (3 x ATR(10) of days)


@pytest.mark.parametrize("vid", CAUSAL_GOLD_1D)
def test_d_the_1d_rows_are_causal_at_every_entry(gold_d1, vid):
    v = V(vid)
    full = P.build(v, S.Context3(gold_d1))
    assert len(full.entries) >= 3, vid
    C.assert_causal(gold_d1, lambda c: P.build(v, c), samples=4)
    C.assert_causal(gold_d1, lambda c: P.build(v, c), at=full.entries.bar[full.entries.bar < len(full.buy) - 1])


@pytest.mark.parametrize("vid", CAUSAL_BTC)
def test_d_every_btc_rule_kind_is_causal(btc, vid):
    mk = btc.mk
    v = V(vid)
    assert len(P.build(v, S.Context3(mk)).entries) >= 3, vid
    C.assert_causal(mk, lambda c: P.build(v, c), samples=4)


@pytest.mark.parametrize("vid", ["EURUSDm|4H|PPST|PP|LS|F0|X0|S2", "USTECm|4H|PPST|PP|LS|E200|X0|S2"])
def test_d_the_claim_market_rows_are_causal(vid):
    symbol = vid.split("|")[0]
    mk = walk(90, 45, symbol=symbol, sp=0.00002 if symbol == "EURUSDm" else 1.0,
              p0=1.1 if symbol == "EURUSDm" else 15000.0, weekends=True)
    v = V(vid)
    assert len(P.build(v, S.Context3(mk)).entries) >= 3, vid
    C.assert_causal(mk, lambda c: P.build(v, c), samples=4)


def test_d_a_planted_one_bar_peek_is_caught(gold_like):
    """A row that trades the NEXT bar's flips is caught by the same check (the cut at t removes the bar it read)."""
    v = V("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2")

    def peek(c):
        buy, sell = P.main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-1], ns[:-1] = buy[1:], sell[1:]
        return C.exec_of(c, v, nb, ns)
    with pytest.raises(AssertionError):
        C.assert_causal(gold_like, peek, samples=5)
    assert C.truncation_check(gold_like, lambda c: P.build(v, c), samples=5, values=False) == []


def test_d_port_as_own_look_ahead_reading_is_caught(gold_like):
    """Port A's look-ahead reading ``pivot_bar="candidate"`` (a pivot stored on its own bar, 2 bars before it can be
    known; spec trap 2) gives an XTL row whose levels move when later bars are removed: the check catches it, and the
    row as built passes."""
    v = V("XAUUSDm|4H|PPST|PP|LS|F0|XTL|S2")

    def candidate(c):
        b = c.bars("4H")
        o = PP.ppst(b.o, b.h, b.l, b.c, pivot_bar="candidate")
        return C.exec_of(c, v, o["buy"], o["sell"], lines=(o["tup"], o["tdown"]))
    with pytest.raises(AssertionError):
        C.assert_causal(gold_like, candidate, samples=5)
    C.assert_causal(gold_like, lambda c: P.build(v, c), samples=5)


# ───────────────────────────── (e) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = ("{s}|1H|PPST|PP|LS|F0|X0|S2", "{s}|4H|PPST|PP|LS|E200|XTL|S2", "{s}|1D|PPST|PP|LO|D50|X0|S2",
             "{s}|4H|PPST|PP|LS|STH|X0|S2", "{s}|1H|PPST|PP|LS|E200-1D|X0|S2", "{s}|4H|PPST|PP|LS|F0|X0|SA",
             "{s}|4H|PPST|PP|LO|F0|XBE|S2", "{s}|1D|PPST|PP-SAR|LS|F0|X0|S0", "{s}|4H|PPST|PP-TIE-L|LS|F0|X0|S2",
             "{s}|4H|PPST|PP-TIE-R|LS|F0|X0|S2", "{s}|4H|PPST|PP-TIE-B|LS|F0|X0|S2")


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_e_real_markets_truncation_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of each symbol, from the data start to 2026-11-13 (the shim's ``load3``; nothing at
    or after the cut), one row of every rule kind and token, at sampled bars, with ``values=False``. It loads real bars,
    so it runs only when asked for, through the agents' lock for memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PPST=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_ppst.py -k real

    Without TRADEIQ3_REAL_PPST=1 it skips before the store is touched. It reports pass or fail only: no bar, value,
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
    for pat in REAL_ROWS:
        v = V(pat.format(s=symbol))
        try:
            C.assert_causal(mk, lambda c, v=v: P.build(v, c), samples=2, seed=20261129, values=False)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{v.id} ({type(e).__name__})")
    if failed:
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (f) words, refusals, the warm-up, the pairs ─────────────────────────────

@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS)
def test_f_describe_every_row(symbol):
    seen = set()
    for v in P.variants(symbol):
        s = P.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.exit_words(p["exit"], p["stop"]), C.STOP_WORDS[p["stop"]],
                     C.FILTER_WORDS[p["filter"]], f"on {v.tf} bars", "Pivot Point SuperTrend", "pivot period 2",
                     "ATR factor 3", "ATR period 10"):
            assert part in s, (v.id, part)
        if p["stop"] == "S0":                                              # 4.5: no stop, so no word of one
            assert "out at the stop" not in s and "after a stop or a target" not in s, v.id
        rule = p["rule"]
        assert ("always in the market" in s) is (rule == "PP-SAR"), v.id
        assert ("strict ties" in s) is (rule in ("PP", "PP-SAR")), v.id
        for tie, where in (("PP-TIE-L", "on the older side"), ("PP-TIE-R", "on the newer side"),
                           ("PP-TIE-B", "on either side")):
            assert (f"an equal value allowed {where}" in s) is (rule == tie), (v.id, tie)
        assert ("TUp for a long and TDown for a short" in s) is (p["exit"] == "XTL"), v.id
        assert ("Wilder ATR(10)" in s) is (p["stop"] == "SA"), v.id
        assert ("Status:" in s) is (p["status"] != "eligible"), v.id
        assert s not in seen, v.id
        seen.add(s)
        assert P.describe(v).startswith(C.describe_row(v, P.signal_words(v)))


def test_f_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    v = V("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2")
    with pytest.raises(ValueError):
        P.build(V("BTCUSDm|4H|PPST|PP|LS|F0|X0|S2"), gold)                       # a BTC row on gold's context
    for bad in (M.Variant("XAUUSDm|1H|PPST|PP-TIE-L|LS|F0|X0|S2", GOLD, "1H", "PPST", "PPST"),   # PP-TIE: 4H only
                M.Variant("XAUUSDm|4H|PPST|PP-TIE-L|LO|F0|X0|S2", GOLD, "4H", "PPST", "PPST"),   # PP-TIE: LS only
                M.Variant("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2", GOLD, "1H", "PPST", "PPST"),         # id and tf disagree
                M.Variant("XAUUSDm|4H|PPST|PP|LS|F0|XPX|S2", GOLD, "4H", "PPST", "PPST"),        # XPX is PMAX's
                M.Variant("EURUSDm|1H|PPST|PP|LS|F0|X0|S2", "EURUSDm", "1H", "PPST", "PPST"),    # 6.11: 4H V and K
                M.Variant("XAUUSDm|4H|COMBO|PP|LS|AG-PMAX|X0|S2", GOLD, "4H", "PPST", "COMBO")):  # the combo module's
        with pytest.raises(ValueError):
            P.build(bad, gold)
    with pytest.raises(TypeError):
        P.row_of("XAUUSDm|4H|PPST|PP|LS|F0|X0|S2")
    forged = M.Variant(v.id, GOLD, "4H", "PPST", "PPST", True, "", {**v.params, "exit": "XTL"})
    assert P.row_of(forged).params["exit"] == "X0"                               # the canonical row's settings
    tv = C.transfer_variant(V("BTCUSDm|4H|PPST|PP|LS|E200|XTL|S2"), "XAGUSDm")    # 7.10, after both freezes
    got = P.row_of(tv)
    assert got.id == tv.id and got.params["from_id"] == "BTCUSDm|4H|PPST|PP|LS|E200|XTL|S2"
    assert "transfer information" in P.describe(tv)
    with pytest.raises(ValueError):
        P.build(tv, gold)                                                        # not gold's row
    bad = M.Variant(tv.id, "XAGUSDm", "4H", "PPST", "PPST", False, "", {**tv.params, "from_id": "XAUUSDm|4H|PPST|PP|"
                                                                                               "LS|F0|X9|S2"})
    with pytest.raises(ValueError):
        P.row_of(bad)


def test_f_warm_computes_what_build_reads(btc):
    ctx = S.Context3(btc.mk)
    vs = P.variants(BTC)
    P.warm(ctx, vs)
    before = set(ctx.cache)
    for v in vs:
        P.build(v, ctx)
    assert set(ctx.cache) == before                                              # nothing new to compute
    with pytest.raises(ValueError):
        P.warm(ctx, P.variants(GOLD)[:1])


def test_f_the_cache_keys_and_their_checks(gold):
    assert P.port_params() == {"series": "PPST", "prd": 2, "factor": 3.0, "pd": 10, "ties": "strict"}
    assert P.port_inputs("both") == {"prd": 2, "factor": 3.0, "pd": 10, "ties": "both"}
    for bad in ("Strict", "none", None, 1):
        with pytest.raises(ValueError):
            P.port_inputs(bad)
    with pytest.raises(ValueError):
        P.ppst_of(gold, "15m")
    with pytest.raises(ValueError):
        P.ppst_of(gold, "4H", "older")
    assert P.SERIES_OF == {"PP": "PPST", "PP-SAR": "PPST", "PP-TIE-L": "PPST (PP-TIE-L)",
                           "PP-TIE-R": "PPST (PP-TIE-R)", "PP-TIE-B": "PPST (PP-TIE-B)"}
    assert P.TIES_OF == TIES and set(P.RULES) == set(TIES)


def st_grid(symbol):
    """ST's rows as 6.1 gives them (its shared part, ST-SAR and ST-PINE), ids only."""
    ids = {v.id for v in C.shared_rows(symbol, "st")}
    if symbol in C.SYMBOLS:
        for tf in C.TFS:
            for side in C.SIDES:
                ids.add(C.make_id(symbol, tf, "ST", "ST-SAR", side, "F0", "X0", "S0"))
                ids.add(C.make_id(symbol, tf, "ST", "ST-PINE", side, "F0", "X0", "S2"))
    return ids


@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS)
def test_f_every_ppst_row_has_its_st_row(symbol):
    """7.12 / 6.2 (reading 8): every PPST row against the ST row of the same symbol, timeframe, side, filter, exit and
    stop; each ST row is a row of 6.1's grid (76 on gold and BTC; V and K on a claim market)."""
    pairs = P.st_pairs(symbol)
    assert [a for a, _, _ in pairs] == [v.id for v in P.variants(symbol)]
    st = st_grid(symbol)
    assert len(st) == (76 if symbol in C.SYMBOLS else 2)
    for a, b, what in pairs:
        ra, rb = C.parse_id(a), C.parse_id(b)
        assert b in st, (a, b)
        assert (ra.symbol, ra.tf, ra.side, ra.filter, ra.exit, ra.stop) == (rb.symbol, rb.tf, rb.side, rb.filter,
                                                                            rb.exit, rb.stop)
        assert rb.rule == {"PP-SAR": "ST-SAR"}.get(ra.rule, "ST") and "pivots" in what
    assert P.st_pairs("XAGUSDm") == []


# ───────────────────────────── (g) the claims (8.1-8.3) ─────────────────────────────

def loop_claim26(o, b, start, end):
    """Claim 26 by a plain loop over the 4H bars (reading 6), from port A's output ``o``."""
    a_s, z_s = M.s_of(start), M.s_of(end)
    m1 = np.asarray(b.m1_t, np.int64)
    out = dict(bars=0, moved=0, quiet=0, moved_quiet=0, pivot_bars=0, flip_bars=0)
    for t in range(1, len(b)):
        fill = int(m1[b.ex[t]]) if b.ex[t] < len(m1) else 2 ** 62
        if not (b.tc[t] > a_s and fill < z_s):
            continue
        x, y = float(o["tsl"][t]), float(o["tsl"][t - 1])
        if not (math.isfinite(x) and math.isfinite(y)):
            continue
        out["bars"] += 1
        pivot = math.isfinite(float(o["ph"][t])) or math.isfinite(float(o["pl"][t]))
        flip = bool(o["buy"][t]) or bool(o["sell"][t])
        out["moved"] += x != y
        out["pivot_bars"] += pivot
        out["flip_bars"] += flip
        if not pivot and not flip:
            out["quiet"] += 1
            out["moved_quiet"] += x != y
    return out


def test_g_claim26_counts_equal_a_plain_transcription(gold, btc):
    for ctx in (gold, btc):
        b = ctx.bars("4H")
        a, z = "2021-05-01", "2021-10-01"
        x = P.claim26_stats(ctx, a, z)
        want = loop_claim26(port(ctx, "4H"), b, a, z)
        assert {k: x[k] for k in want} == want
        assert x["share"] == want["moved_quiet"] / want["bars"] and x["share_quiet"] == want["moved_quiet"] / want[
            "quiet"]
        idx = np.flatnonzero(P.decided(b, a, z))
        assert (x["first"], x["last"]) == (idx[0], idx[-1]) and want["bars"] == len(idx)
        assert x["moved_quiet"] > 0                                               # the ATR term moves the line (8.2)


def test_g_claim26_holds_only_when_the_line_moves_on_pivot_or_flip_bars():
    """C (8.2 claim 26): the literal claim holds only at 0. An injected line that changes only on bars that confirm a
    pivot or flip holds; one change on a quiet bar breaks it."""
    n = 60
    ph, tsl = np.full(n, NAN), np.full(n, 100.0)
    ph[[25, 33]] = 101.0                                                       # pivots confirmed on bars 25 and 33
    tsl[25:], tsl[33:], tsl[40:] = 99.0, 99.5, 101.0                          # moves on bars 25, 33 and 40 (a flip)
    out = fake_ppst(n, buy=(10,), sell=(40,), ph=ph, tsl=tsl)
    mask = np.zeros(n, bool)
    mask[20:50] = True
    x = P.line_moves(out, mask)
    assert (x["bars"], x["moved"], x["pivot_bars"], x["flip_bars"], x["quiet"], x["moved_quiet"]) == (30, 3, 2, 1, 27,
                                                                                                     0)
    tsl2 = tsl.copy()
    tsl2[45:] = 101.5                                                         # a quiet bar moves it
    y = P.line_moves({**out, "tsl": tsl2}, mask)
    assert y["moved_quiet"] == 1 and y["share"] == 1 / 30 and y["share_quiet"] == 1 / 27
    ctx = hand(flat(n, "4H"), "4H", buy=(10,), sell=(40,), ph=ph, tsl=tsl)
    b = ctx.bars("4H")
    span = (int(b.tc[19]), int(b.tc[49]) + 60)                                # bars 20 .. 49 are decided inside
    rows_ = P.claim26(SimpleNamespace(symbols=[GOLD, "EURUSDm"], context=lambda s: ctx, span=lambda w, s: span,
                                      windows=("cw",)))
    assert len(rows_) == 1 and rows_[0]["holds"] is True and rows_[0]["verdict"] == "holds"
    assert rows_[0]["bars"] == 30 and rows_[0]["moved_quiet"] == 0 and rows_[0]["class"] == "C"
    assert P.line_moves(out, np.zeros(n, bool))["first"] == -1
    with pytest.raises(ValueError):
        P.line_moves(out, np.zeros(n - 1, bool))


def evidence(ctxs, spans, windows=("cw",)):
    """A synthetic claims evidence as the extras read it: ``symbols``, ``context(symbol)``, ``windows`` and
    ``span(window, symbol)``."""
    return SimpleNamespace(symbols=list(ctxs), context=lambda s: ctxs[s], span=lambda w, s: spans[(w, s)],
                           windows=windows)


def test_g_claim26_rows_on_a_synthetic_evidence(gold, btc, tmp_path, monkeypatch):
    spans = {("cw", GOLD): ("2021-04-01", "2021-10-27"), ("cw", BTC): ("2021-04-01", "2021-10-27"),
             ("cw-a", GOLD): ("2021-04-01", "2021-07-01"), ("cw-a", BTC): ("2021-04-01", "2021-07-01")}
    rows_ = P.claim26(evidence({GOLD: gold, BTC: btc}, spans, windows=("cw", "cw-a")))
    assert [(r["symbol"], r["window"]) for r in rows_] == [(GOLD, "cw"), (GOLD, "cw-a"), (BTC, "cw"), (BTC, "cw-a")]
    for r in rows_:
        assert set(P.CLAIM_KEYS) <= set(r) and r["claim"] == 26 and r["class"] == "C"
        ctx = gold if r["symbol"] == GOLD else btc
        x = P.claim26_stats(ctx, *spans[(r["window"], r["symbol"])])
        assert r["holds"] is (x["moved_quiet"] == 0) and r["verdict"] == ("holds" if r["holds"] else "does not hold")
        assert r["moved_quiet"] == x["moved_quiet"] and r["bars"] == x["bars"] > 0
        a, z = spans[(r["window"], r["symbol"])]
        assert a <= r["start"][:10] and r["end"][:10] <= z and "the PPST port, 4H" in r["rows"]
        assert r["information"] is (r["window"] != "cw") and not r["note"].startswith("information")   # reading 11
    # 8.1: after both freezes the same table on e1 is information (a window named e1 over a synthetic span inside dv)
    e1 = P.claim26(evidence({GOLD: gold}, {("e1", GOLD): spans[("cw", GOLD)]}, windows=("e1",)))
    assert len(e1) == 1 and e1[0]["information"] is True and e1[0]["window"] == "e1"
    assert e1[0]["note"].startswith("information (8.1: the claims on e1); ") and e1[0]["bars"] == rows_[0]["bars"]
    monkeypatch.setattr(S, "STUDY_DIR", tmp_path / "study4")                  # no FINALISTS.md: nothing is frozen
    monkeypatch.setattr(S, "ROUND2_DIR", tmp_path / "round2")
    with pytest.raises(S.SealedError):
        P.claim26_stats(gold, "2018-11-13", "2021-01-01")                    # e1 is sealed before both freezes (3.3)


def frame(**cols):
    """A trades table as the harness gives one (the columns the episode tests read)."""
    df = pd.DataFrame(cols)
    df["entry_time"] = pd.to_datetime(df.pop("entry_s"), unit="s", utc=True)
    df["exit_time"] = pd.to_datetime(df.pop("exit_s"), unit="s", utc=True)
    df["hold_h"] = (df.exit_time - df.entry_time).dt.total_seconds() / 3600.0
    return df


def test_g_the_episode_test_of_27a():
    """8.3's 27(a) (reading 7): a long decided in March 2023, its fill within 2% of $1,863, held 35 days +- 25%, its
    exit fill within 2% of $1,995, R within max(25% x 6.3, 1R) = 1.575 of 6.3, and 7 +- 1 V(ST) trades decided inside
    its holding interval [entry fill, exit fill]."""
    h4 = 4 * 3600
    tc = M.s_of("2023-02-20") + h4 * (np.arange(500) + 1)
    i = int(np.searchsorted(tc, M.s_of("2023-03-06 08:00")))
    e = int(tc[i])

    def longs(**kw):
        x = dict(side=1, bar=i, entry=1863.0, exit=1995.0, r=6.3, reason="signal", entry_s=e, exit_s=e + 35 * DAY)
        x.update(kw)
        return frame(**{k: [v] for k, v in x.items()})

    def st(k, first=i):
        bars = list(range(first, first + 6 * k, 6))                               # k decisions, a day apart
        return pd.DataFrame({"bar": bars + [i - 30, i + 6 * 40]})                # and two outside the interval
    x = P.episode27a(longs(), st(7), tc)
    assert x["holds"] and x["candidates"] == 1 and x["best"]["st_trades"] == 7 and all(x["best"]["parts"].values())
    for k in (6, 8):
        assert P.episode27a(longs(), st(k), tc)["holds"]
    for k in (5, 9):
        y = P.episode27a(longs(), st(k), tc)
        assert not y["holds"] and not y["best"]["parts"]["st_trades"]
    edge = pd.DataFrame({"bar": [i] + [i + 6 * 35] + list(range(i + 6, i + 6 * 6, 6))})   # both ends count
    assert P.episode27a(longs(), edge, tc)["best"]["st_trades"] == 7
    fails = {"fill": dict(entry=1863.0 * 1.021), "exit": dict(exit=1995.0 * 0.979), "r": dict(r=6.3 - 1.58),
             "hold": dict(exit_s=e + int(44 * DAY))}
    for part, kw in fails.items():
        y = P.episode27a(longs(**kw), st(7), tc)
        assert not y["holds"] and not y["best"]["parts"][part] and sum(y["best"]["parts"].values()) == 4, part
    for kw in (dict(entry=1863.0 * 1.019), dict(r=6.3 + 1.57), dict(r=4.73), dict(exit_s=e + int(43 * DAY))):
        assert P.episode27a(longs(**kw), st(7), tc)["holds"], kw
    assert P.episode27a(longs(side=-1), st(7), tc) == {"candidates": 0, "holds": False, "best": None}
    j = int(np.searchsorted(tc, M.s_of("2023-04-01")))                          # closes at 2023-04-01 00:00: April
    assert P.episode27a(longs(bar=j), st(7, j), tc)["candidates"] == 0
    j0 = int(np.searchsorted(tc, M.s_of("2023-03-01")))                         # closes at 2023-03-01 00:00: March
    assert P.episode27a(longs(bar=j0), st(7, j0), tc)["candidates"] == 1
    two = pd.concat([longs(r=2.0), longs(entry_s=e + DAY, exit_s=e + 36 * DAY)], ignore_index=True)
    z = P.episode27a(two, st(7, i + 6), tc)
    assert z["holds"] and z["candidates"] == 2 and z["best"]["trade"] == 1
    assert P.episode27a(longs().iloc[:0], st(7), tc)["candidates"] == 0


def test_g_the_episode_test_of_27b():
    """8.3's 27(b) (reading 7): a long decided in October 2026 that ends at its stop ('stop' or 'gap stop') less than
    24 hours after its fill."""
    h4 = 4 * 3600
    tc = M.s_of("2026-09-25") + h4 * (np.arange(300) + 1)
    i = int(np.searchsorted(tc, M.s_of("2026-10-10 12:00")))
    e = int(tc[i])

    def longs(**kw):
        x = dict(side=1, bar=i, entry=62000.0, exit=60000.0, r=-1.0, reason="stop", entry_s=e, exit_s=e + 10 * 3600)
        x.update(kw)
        return frame(**{k: [v] for k, v in x.items()})
    assert P.episode27b(longs(), tc)["holds"] and P.episode27b(longs(reason="gap stop"), tc)["holds"]
    for kw in (dict(reason="signal"), dict(reason="end"), dict(exit_s=e + 24 * 3600)):
        y = P.episode27b(longs(**kw), tc)
        assert not y["holds"] and y["candidates"] == 1, kw
    assert P.episode27b(longs(exit_s=e + 24 * 3600 - 60), tc)["holds"]
    assert P.episode27b(longs(side=-1), tc)["candidates"] == 0
    j = int(np.searchsorted(tc, M.s_of("2026-11-01")))
    assert P.episode27b(longs(bar=j), tc)["candidates"] == 0
    two = pd.concat([longs(reason="signal", exit_s=e + 3600), longs(exit_s=e + 5 * 3600)], ignore_index=True)
    z = P.episode27b(two, tc)
    assert z["holds"] and z["best"]["trade"] == 1 and z["best"]["parts"] == {"stop": True, "within": True}


@pytest.fixture(scope="module")
def spring_2023():
    """Gold-like bars from 2023-01-02 to 2023-05-31 (synthetic) at about the episode's prices."""
    return S.Context3(walk(150, 61, weekends=True, t0=M.s_of("2023-01-02"), p0=1900.0))


@pytest.fixture(scope="module")
def autumn_2026():
    """BTC-like bars from 2026-07-01 to 2026-11-01 (synthetic; before 2026-11-13)."""
    return S.Context3(walk(123, 62, symbol=BTC, sp=5.0, p0=60000.0, t0=M.s_of("2026-07-01")))


def test_g_st_video_exec_is_v_st_on_the_st_port(spring_2023):
    ctx = spring_2023
    ex = P.st_video_exec(ctx)
    b = ctx.bars("4H")
    o = STP.st(b.o, b.h, b.l, b.c, periods=10, src="hl2", multiplier=3.0, change_atr=True)    # 6.1's inputs
    assert ex.label == "XAUUSDm|4H|ST|ST|LS|F0|X0|S2" == C.matched_id(P.video_row(GOLD))
    assert same(ex.buy, o["buy"]) and same(ex.sell, o["sell"]) and len(ex.entries) > 3
    want = C.exec_of(ctx, C.variant(GOLD, "4H", "st", "ST", "LS"), o["buy"], o["sell"])
    assert same(ex.entries.bar, want.entries.bar) and same(ex.entries.stop_dist, want.entries.stop_dist)
    assert same(ex.exit_long, want.exit_long) and same(ex.exit_short, want.exit_short)


def test_g_claim27_runs_the_video_rows_on_the_window(spring_2023, autumn_2026):
    spans = {("cw", GOLD): ("2023-01-20", "2023-05-31"), ("cw", BTC): ("2026-07-20", "2026-11-01"),
             ("cw-b", GOLD): ("2023-04-01", "2023-05-31"), ("cw-b", BTC): ("2026-07-20", "2026-10-15")}
    ev = evidence({GOLD: spring_2023, BTC: autumn_2026}, spans, windows=("cw", "cw-b"))
    rows_ = P.claim27(ev)
    assert [(r["symbol"], r["window"]) for r in rows_] == [(GOLD, "cw"), (GOLD, "cw-b"), (BTC, "cw"), (BTC, "cw-b")]
    for r in rows_:
        assert set(P.CLAIM_KEYS) <= set(r) and r["claim"] == 27 and r["class"] == "E"
        assert r["information"] is (r["window"] != "cw")                          # reading 11 (8.1)
    g, g_out, b_, b_out = rows_
    for r in (g_out, b_out):                                                   # the month is not in the window
        assert r["holds"] is None and r["verdict"] == "cannot be tested here (the episode lies outside the window)"
    assert g["rows"] == "V(PPST) XAUUSDm|4H|PPST|PP|LS|F0|X0|S2; V(ST) XAUUSDm|4H|ST|ST|LS|F0|X0|S2"
    assert b_["rows"] == "V(PPST) BTCUSDm|4H|PPST|PP|LS|F0|X0|S2"
    ctx = spring_2023
    a, z = spans[("cw", GOLD)]
    r = S.run_exec3(ctx.mk, P.build(P.video_row(GOLD), ctx), a, z, 1.0)          # the same runs as the extra's
    rs = ST.video_run(ctx, a, z, 1.0)
    assert rows(rs) == rows(S.run_exec3(ctx.mk, P.st_video_exec(ctx), a, z, 1.0))
    want = P.episode27a(r.trades, rs.trades, ctx.bars("4H").tc)
    assert g["candidates"] == want["candidates"] >= 1 and g["holds"] is want["holds"] and len(rs.trades) >= 1
    assert g["verdict"] == ("holds" if want["holds"] else "does not hold") and "closest" in g["note"]
    assert a <= g["start"][:10] and g["end"][:10] <= z
    ctx = autumn_2026
    a, z = spans[("cw", BTC)]
    r = S.run_exec3(ctx.mk, P.build(P.video_row(BTC), ctx), a, z, 1.0)
    want = P.episode27b(r.trades, ctx.bars("4H").tc)
    assert b_["candidates"] == want["candidates"] and b_["holds"] is want["holds"]
    assert P.claim27(evidence({GOLD: spring_2023}, spans)) == [g]                  # gold's episode only
    assert P.claim27(SimpleNamespace(symbols=["EURUSDm"], context=None, windows=("cw",))) == []


def test_g_v_st_is_the_st_modules_own_row(spring_2023, monkeypatch):
    """Reading 7: claim 27(a)'s V(ST) is the ST module's row, not a copy of the ST rule here: ``st_video_exec`` is
    ``tradeiq3_rules_st.build`` of ``video_variant`` (V(PPST)'s matched row), and ``claim27`` runs V(ST) with the ST
    module's ``video_run``, so a change to the ST module reaches claim 27."""
    ctx = spring_2023
    v = ST.video_variant(GOLD)
    ex, ref = P.st_video_exec(ctx), ST.build(v, S.Context3(ctx.mk))                 # a fresh context
    assert ex.label == ref.label == v.id == C.matched_id(P.video_row(GOLD))
    assert all(same(getattr(ex, k), getattr(ref, k)) for k in ("buy", "sell", "exit_long", "exit_short"))
    assert all(same(getattr(ex.entries, k), getattr(ref.entries, k)) for k in ("bar", "side", "stop_dist"))
    calls, real = [], ST.video_run

    def spy(c, a, z, cost=1.0):
        calls.append((c, a, z, cost))
        return real(c, a, z, cost)
    monkeypatch.setattr(ST, "video_run", spy)
    a, z = "2023-01-20", "2023-05-31"
    got = P.claim27(evidence({GOLD: ctx}, {("cw", GOLD): (a, z)}))
    assert len(got) == 1 and calls == [(ctx, a, z, 1.0)]
    built = []
    monkeypatch.setattr(ST, "build", lambda vv, cc: built.append(vv.id) or ref)
    assert P.st_video_exec(ctx) is ref and built == [v.id]


# ───────────────────────────── (g) the sealed windows (3.3) ─────────────────────────────
# PREREG 3.3: "Tests show that each sealed window ... is refused while either FINALISTS.md is missing or does not
# match, and that both open once both match. They drive ... each claim extra ... with e0, e1, e2 and the forward
# window." The extras here: ``claim26_stats``, ``claim26`` and ``claim27``. Synthetic markets from the symbol's data
# start; past 2026-11-13 only once both (temporary) freezes match.

SEALED = {GOLD: ("e0", "e1", "e2", "fwd"), BTC: ("e0", "e1", "fwd")}              # 3.1: e2 is gold's only
STATES = ("nothing frozen", "study 4 frozen alone", "round 2 frozen alone", "round 2 edited after its hash")
# spans that hold claim 27's episodes (27(a) gold, March 2023; 27(b) BTC, October 2026) and reach before 2021-01-01
EPISODE_SPANS = {GOLD: ("2020-12-01", "2023-06-30"), BTC: ("2020-12-01", "2026-11-01")}


def freeze(d, text="# Finalists\n\nFinalists: 0\n"):
    """A FINALISTS.md and its matching hash (``tests/test_tradeiq3_market.py``'s ``freeze``)."""
    (d / "FINALISTS.md").write_text(text, encoding="utf-8")
    (d / "FINALISTS.md.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "  FINALISTS.md\n")


@pytest.fixture
def folders(tmp_path, monkeypatch):
    """Both studies' folders as the guard reads them: empty temporary folders (nothing frozen, 3.3)."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    return SimpleNamespace(s4=s4, r2=r2)


def set_state(f, state):
    """One of the guard's closed states (``STATES``): a freeze missing, or one edited after its hash."""
    if state in ("study 4 frozen alone", "round 2 edited after its hash"):
        freeze(f.s4)
    if state in ("round 2 frozen alone", "round 2 edited after its hash"):
        freeze(f.r2)
    if state == "round 2 edited after its hash":
        (f.r2 / "FINALISTS.md").write_text("# edited after the freeze\n", encoding="utf-8")
    assert not S.both_frozen(), state


@functools.lru_cache(maxsize=None)
def _long_m1(symbol, end, seed=7):
    """M1 arrays of a synthetic walk from the symbol's data start to ``end`` (exclusive), one bar every 20 minutes, on
    swings of 23, 4.3 and 0.9 days (PPST flips on 4H)."""
    p0, sp = {GOLD: (1500.0, 0.2), BTC: (20000.0, 5.0)}[symbol]
    t = np.arange(M.s_of(S.DATA_START[symbol]), M.s_of(end), 20 * 60, dtype=np.int64)
    k = len(t)
    rng = np.random.default_rng(seed)
    x = (t - t[0]) / DAY
    c = (p0 * (1.0 + 0.03 * np.sin(2 * np.pi * x / 23.0) + 0.0125 * np.sin(2 * np.pi * x / 4.3)
               + 0.004 * np.sin(2 * np.pi * x / 0.9)) + np.cumsum(rng.normal(0.0, 0.00006 * p0, k)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.00015 * p0, k))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.00015 * p0, k))
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(k, sp),
            "n": rng.integers(1, 60, k).astype(np.float64)}


def long_context(symbol, end):
    """A Context3 of ``_long_m1`` to ``end``: before both freezes at most 2026-11-13 (the guard refuses more, 3.3);
    after them the symbol's data end."""
    return S.Context3(S.TMarket3(symbol, {k: v.copy() for k, v in _long_m1(symbol, end).items()}, M.s_of(end)))


def episode_evidence(ctxs):
    return SimpleNamespace(symbols=list(ctxs), context=lambda s: ctxs[s], windows=("e1",),
                           span=lambda w, s: EPISODE_SPANS[s])


@pytest.mark.parametrize("state", STATES)
def test_g_the_extras_refuse_every_sealed_window_before_both_freezes(folders, state):
    """While either FINALISTS.md is missing or does not match: ``claim26_stats`` and ``claim26`` on e0, e1, e2 and fwd,
    and ``claim27`` on a span that holds its episode but reaches before 2021-01-01, raise SealedError (the market
    holds every window's start; its end stops at 2026-11-13)."""
    set_state(folders, state)
    ctxs = {s: long_context(s, S.PREFREEZE_END) for s in SEALED}
    for symbol, windows in SEALED.items():
        ctx = ctxs[symbol]
        for w in windows:
            a, z = S.window_span3(w, symbol)
            with pytest.raises(S.SealedError):
                P.claim26_stats(ctx, a, z)
            with pytest.raises(S.SealedError):
                P.claim26(SimpleNamespace(symbols=[symbol], context=lambda s, c=ctx: c, windows=(w,)))
        with pytest.raises(S.SealedError):
            P.claim27(episode_evidence({symbol: ctx}))


def test_g_the_extras_open_every_sealed_window_once_both_freezes_match(folders):
    freeze(folders.s4)
    freeze(folders.r2)
    assert S.both_frozen()
    for symbol, windows in SEALED.items():
        ctx = long_context(symbol, S.DATA_END[symbol])                  # data past the cut: only after both freezes
        for w in windows:
            a, z = S.window_span3(w, symbol)
            x = P.claim26_stats(ctx, a, z)
            assert x["bars"] > 0 and x["moved"] >= x["moved_quiet"] >= 0, (symbol, w)
            got = P.claim26(SimpleNamespace(symbols=[symbol], context=lambda s, c=ctx: c, windows=(w,)))
            assert [(r["symbol"], r["window"], r["bars"]) for r in got] == [(symbol, w, x["bars"])]
            assert got[0]["information"] is True and got[0]["holds"] is (x["moved_quiet"] == 0)
            assert got[0]["note"].startswith("information (8.1: the claims on e1); ") is (w == "e1")


@pytest.mark.parametrize("frozen", (False, True))
def test_g_claim27_on_the_sealed_windows_makes_no_run(folders, monkeypatch, frozen):
    """Claim 27's episodes lie in March 2023 and October 2026, so e0, e1, e2 and fwd hold neither: frozen or not, every
    row cannot be tested, is information (reading 11) and makes no run (V(PPST)'s and V(ST)'s builds patched to fail).
    e2 is gold's only: asked of BTC, the window lookup raises (3.1)."""
    if frozen:
        freeze(folders.s4)
        freeze(folders.r2)
    ctxs = {s: long_context(s, S.DATA_END[s] if frozen else S.PREFREEZE_END) for s in SEALED}

    def boom(*a, **k):
        raise AssertionError("claim 27 ran a row on a window that holds no episode")
    for mod, name in ((P, "build"), (P, "st_video_exec"), (ST, "build"), (ST, "video_run")):
        monkeypatch.setattr(mod, name, boom)
    for symbol, windows in SEALED.items():
        got = P.claim27(SimpleNamespace(symbols=[symbol], context=lambda s: ctxs[s], windows=windows))
        assert [(r["symbol"], r["window"]) for r in got] == [(symbol, w) for w in windows]
        for r in got:
            assert r["holds"] is None and r["information"] is True
            assert r["verdict"] == "cannot be tested here (the episode lies outside the window)", (symbol, r["window"])
    with pytest.raises(ValueError):
        P.claim27(SimpleNamespace(symbols=[BTC], context=lambda s: ctxs[s], windows=("e2",)))


def test_g_claim27_grades_a_span_that_holds_its_episodes_once_both_freezes_match(folders):
    """The run path of claim 27 is guarded: a span (labelled e1) that holds the episodes and reaches before 2021-01-01
    is refused before both freezes and graded once both match."""
    ctxs = {s: long_context(s, S.PREFREEZE_END) for s in SEALED}
    ev = episode_evidence(ctxs)
    with pytest.raises(S.SealedError):
        P.claim27(ev)
    freeze(folders.s4)
    freeze(folders.r2)
    got = P.claim27(ev)
    assert [(r["part"][:5], r["symbol"]) for r in got] == [("27(a)", GOLD), ("27(b)", BTC)]
    for r in got:
        assert isinstance(r["holds"], bool) and r["verdict"] in ("holds", "does not hold") and r["information"] is True
        a, z = EPISODE_SPANS[r["symbol"]]
        assert a <= r["start"][:10] and r["end"][:10] <= z and r["candidates"] >= 1
        assert r["note"].startswith("information (8.1: the claims on e1); ")


# ───────────────────────────── (h) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_ppst.py", "tests/test_tradeiq3_rules_ppst.py"])
def test_h_no_loader_or_scorer_of_studies_1_2_is_called(path):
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
