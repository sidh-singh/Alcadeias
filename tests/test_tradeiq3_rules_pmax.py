"""
Profit Maximizer's rule module (``backtesting/research/tradeiq3_rules_pmax.py``): the rows of PREREG 6.5 and 6.11 with
their tokens, statuses and counts (6.12), the series they read (3.5), their Execs under the video's protocol (4.2)
with the exit and stop tokens of 4.5, their causality (7.5 item 2), and the claim extras (8.2-8.4).

(a) The grid: every row of 6.5's table, written here from the plan's text, and nothing else (76 on gold and on BTC);
    the claim markets' V(PMAX) and K7 (6.11); ``C.check_counts`` on all six grid symbols; the ids, statuses, series and
    reads of 3.5 per row; 6.12's split of the eligible rows (6 not examinable: the rows that read EMA(200) of 1D).
(b) Hand-made bars with an injected PMax output (port A's contract, put in the Context's cache by ``use_pmax``, so
    every event, band, line and price is known by hand), one test per row family of 6.5, every trade checked exactly
    through the shim's ``run_exec3``: the base set (an event opens, the opposite event exits and reverses, LO, the S2
    stop and then flat until the next event, a filter that refuses the short while the sell event still exits, the 4H
    and 1D fills); the C1 extras (the last CLOSED higher bar, against the chart's own E200); the exits (XT2, XT3, XBE,
    XTL on longStop for longs and shortStop for shorts, a crossed level); PMAX-SAR (no stop, always in on LS, long or
    flat on LO, R on 2 x ATR(14), an event without ATR(14) opening nothing); SA (the script's ATR(10)); D50B and D50C
    (the last closed 1D bar, against D50's decision close); XPX (hl2 crossing the PMax line); the claim-market rows V
    and K7 on a synthetic USDJPYm.
(c) The wiring with the real port on synthetic markets: port A with the plan's inputs, the exports for the combo
    module and the trails, I1, XPX's masks against the port's own crossings; every row's Exec against an expectation
    built here from port A and 4.2 / 4.5 (not from ``signal_exec``); the series values (3.5's merge check) equal what
    the rows read; 8.4's statement on the port (the events are the crosses of an EMA(10) of hl2).
(d) Causality: ``C.assert_causal`` on every rule kind and token (synthetic gold-like and BTC markets); a planted
    one-bar peek is caught.
(e) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check through the memory lock
    with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PMAX=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_pmax.py -k real
(f) The claims: claim 48's counts against a transcription and the guard on its window, its ST side the ST module's
    ``event_count`` (reading 8); claim 49's episode check by hand and on a synthetic USDJPYm market; the sealed windows
    (3.3): ``claim48_counts``, ``claim48`` and ``claim49`` refuse e0, e1, e2 and fwd while either FINALISTS.md is
    missing or does not match, and open once both match (temporary folders); 7.12's PMAX / ST pairs; the video's rows;
    8.4's statement.
(g) Words, refusals, warm, the cache, I1's assertion, and no loader or scorer of studies 1-2 here (PREREG 3.3).

Synthetic markets start on 2021-03-01 (USDJPYm's on 2021-06-01), inside study 4's open span [2021-01-01, 2026-11-13),
so the shim's guard admits them; the sealed-window tests of (f) build theirs from the symbol's data start, and past
2026-11-13 only after both freezes in temporary folders. No store, no Binance file and no real-market P/L. Section
(e) loads the real bars through the shim's ``load3`` and prints nothing but pass or fail (PREREG 3.4, 11 item 9).
PMax reads neither the ST port's ``pine_supertrend`` nor RMI's oscillator switch, so no test here waits for those
additions.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.data import store
from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_pmax as PM
from backtesting.research import tradeiq3_ind_st as STP
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_pmax as P
from backtesting.research import tradeiq3_rules_st as ST

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, JPY = C.GOLD, C.BTC, "USDJPYm"
MIN = {"1H": 60, "4H": 240, "1D": 1440}      # M1 bars per signal bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_PMAX"               # the opt-in of section (e), run through heavy.sh

ROWS = {s: {v.id: v for v in P.variants(s)} for s in C.GRID_SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 5.4's common filter set and C1 extras, and 6.5's table, restated from the plan's text
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
      "1D": ("F0", "E200", "F1", "ADX20", "D50")}
C1 = {"1H": ("E200-4H", "E200-1D", "F2-1D"), "4H": ("E200-1D",)}


def plan_rows(symbol):
    """{id: status} of every row 6.5 gives ``symbol``."""
    rows = {}

    def add(tf, rule, side, filt, exit, stop, status):
        vid = f"{symbol}|{tf}|PMAX|{rule}|{side}|{filt}|{exit}|{stop}"
        assert vid not in rows
        rows[vid] = status
    for tf in ("1H", "4H", "1D"):                                    # PMAX, the base set: 38
        for side in ("LS", "LO"):
            for f in CF[tf]:
                add(tf, "PMAX", side, f, "X0", "S2", "eligible")
    for tf in ("1H", "4H"):                                          # PMAX, the C1 extras: 8
        for side in ("LS", "LO"):
            for f in C1[tf]:
                add(tf, "PMAX", side, f, "X0", "S2", "eligible")
    for side in ("LS", "LO"):                                        # PMAX, the exits (K = D50): 16
        for f in ("F0", "D50"):
            for x in ("XT2", "XT3", "XBE", "XTL"):
                add("4H", "PMAX", side, f, x, "S2", "eligible")
    for tf in ("1H", "4H", "1D"):                                    # PMAX-SAR, the script's own model: 6
        for side in ("LS", "LO"):
            add(tf, "PMAX-SAR", side, "F0", "X0", "S0", "eligible")
    for side in ("LS", "LO"):
        add("4H", "PMAX", side, "F0", "X0", "SA", "sensitivity")     # its own ATR(10) stop: 2
        for f in ("D50B", "D50C"):
            add("4H", "PMAX", side, f, "X0", "S2", "sensitivity")    # D50 readings (b) and (c): 4
        add("4H", "PMAX", side, "F0", "XPX", "S2", "sensitivity")    # the hl2 / PMax price cross: 2
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_5s_table_and_nothing_else(symbol):
    vs = P.variants(symbol)
    want = plan_rows(symbol)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == len(want) == 76                                           # 6.5's total
    assert sum(1 for s in want.values() if s == "eligible") == 68               # "68 eligible"
    assert P.plan_counts(symbol) == {("PMAX", "eligible"): 68, ("PMAX", "sensitivity"): 8} == P.expected_counts(symbol)
    C.check_counts("pmax", symbol, vs)
    assert C.expected_rows("pmax", symbol) == {"eligible": 68, "sensitivity": 8}
    for v in vs:
        p = v.params
        assert (v.symbol, v.family, v.script, p["module"], p["signal"]) == (symbol, "PMAX", "PMAX", "pmax", "pmax")
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
        assert p["series"] == ("PMAX",) and p["volume"] == "auto"                # PMax reads no volume (no TICK row)
        assert p["rule"] in ("PMAX", "PMAX-SAR") and (p["stop"] == "S0") is (p["rule"] == "PMAX-SAR")
    assert C.video_ids(symbol, "pmax")["K"] == f"{symbol}|4H|PMAX|PMAX|LO|D50|X0|S2"      # K7: LO with D50 (6.5)


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS)
def test_a_the_claim_markets_have_v_and_k7(symbol):
    vs = P.variants(symbol)
    assert [v.id for v in vs] == [f"{symbol}|4H|PMAX|PMAX|LS|F0|X0|S2", f"{symbol}|4H|PMAX|PMAX|LO|D50|X0|S2"]   # 6.11
    assert all(v.params["status"] == "claim-market information" and not v.eligible for v in vs)
    C.check_counts("pmax", symbol, vs)
    assert P.plan_counts(symbol) == {("PMAX", "claim-market information"): 2} == P.expected_counts(symbol)
    assert P.video_rows(symbol) == {"V": vs[0].id, "K": vs[1].id, "K7": vs[1].id, "K10": vs[1].id}


@pytest.mark.parametrize("symbol", C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_the_transfer_markets(symbol):
    assert P.variants(symbol) == [] and P.plan_counts(symbol) == {} and P.expected_counts(symbol) == {}   # 7.10
    C.check_counts("pmax", symbol, [])
    with pytest.raises(ValueError):
        P.variants("ETHUSDm")
    with pytest.raises(ValueError):
        P.expected_counts("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("pmax", s, P.variants(s))
    assert sum(len(P.variants(s)) for s in C.GRID_SYMBOLS) == 76 + 76 + 4 * 2


def test_a_the_reads_of_every_row():
    R = C.Read
    for symbol in C.GRID_SYMBOLS:
        for v in P.variants(symbol):
            reads = C.reads_of(v)
            tf, filt = v.tf, v.params["filter"]
            assert reads[0] == R("ATR(14)", tf, "") and reads[1] == R("PMAX", tf, "")   # S2 / R14, the signal
            own = () if filt == "F0" else tuple(R(k, t, "") for k, t in F3.series_of(filt, tf))
            assert reads[2:] == own, v.id                                          # XTL, XPX, SA read PMAX's own
            assert C.warmup(reads[1]) == 53                                        # 3.5: ATR(10) from bar 9, plus 44
    spec = C.get("PMAX")                                                         # 3.5's row, this module's compute
    assert spec.tfs == C.TFS and spec.w == {t: 53 for t in C.TFS} and spec.merge is True
    assert spec.exact == () and spec.volume is False and spec.zero_run == 0     # Wilder / EMA levels: not compared
    assert spec.compute is not None and spec.compute.__module__ == P.__name__


# 3.5's expected bar counts at the required windows' starts (gold e1 and e2, BTC e1); DATA.md's counts decide
BARS_AT_START = {GOLD: {"1H": 5700, "4H": 1450, "1D": 246}, BTC: {"1H": 7580, "4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_of_the_eligible_rows(symbol):
    """6.12: PMAX has 68 eligible rows per symbol, 62 selectable and 6 not examinable: the rows that read EMA(200) of 1D
    (461 bars, 3.5), the two 1D E200 rows and the four E200-1D rows of 1H and 4H. Every other eligible row's reads fit
    the bars expected before the required windows (the 1D EMA(50) of D50 needs 116)."""
    late = []
    for v in P.variants(symbol):
        if v.params["status"] != "eligible":
            continue
        if any(C.warmup(r) > BARS_AT_START[symbol][r.tf] for r in C.reads_of(v)):
            late.append(v.id)
    want = [f"{symbol}|1D|PMAX|PMAX|{s}|E200|X0|S2" for s in ("LS", "LO")]
    want += [f"{symbol}|{tf}|PMAX|PMAX|{s}|E200-1D|X0|S2" for tf in ("1H", "4H") for s in ("LS", "LO")]
    assert sorted(late) == sorted(want)
    assert sum(1 for v in P.variants(symbol) if v.params["status"] != "eligible") == 8          # not eligible: 8


# ───────────────────────────── hand-made bars and an injected PMax output ─────────────────────────────

def market(o, h, l, c, sp=0.02, symbol=GOLD, n=None, start=T0):
    """A shim market (``TMarket3``) of continuous M1 bars from ``start``: signal bar b of tf holds minutes MIN[tf] b ..
    MIN[tf] (b + 1) - 1, so a decision at its close fills at minute MIN[tf] (b + 1)."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    k = len(o)
    return S.TMarket3(symbol, {"t": int(start) + 60 * np.arange(k, dtype=np.int64), "o": o, "h": h, "l": l, "c": c,
                               "spread_mean": np.full(k, float(sp)), "n": np.ones(k) if n is None else np.asarray(n)})


def flat(nbars, tf, p=100.0, w=0.02):
    """M1 arrays of ``nbars`` bars of ``tf`` at one price: open = close = p, high p + w, low p - w (ATR(14) = 2w)."""
    k = nbars * MIN[tf]
    o = np.full(k, p)
    return [o, o + w, o - w, o.copy()]


def rising(nbars, tf, p0=100.0, step=0.0001, w=0.02):
    """M1 arrays of a market rising by ``step`` a minute (``step`` < 0: falling), each M1 bar p +- w."""
    p = p0 + step * np.arange(nbars * MIN[tf])
    return [p, p + w, p - w, p.copy()]


def steps(levels, w=0.02):
    """M1 arrays of one price level per UTC day (``levels[d]`` on day d, high level + w, low level - w): within a day
    every 4H close is that day's level, and each day opens with a gap to its level."""
    p = np.repeat(np.asarray(levels, np.float64), 1440)
    return [p, p + w, p - w, p.copy()]


def fake_pmax(n, buy=(), sell=(), long_stop=None, short_stop=None, line=None, atr=0.04):
    """An output of port A's contract (``tradeiq3_ind_pmax.KEYS``) whose labels are the given events: the direction
    flips at each event (before the first it is the other side), ``flip`` and ``cross`` follow, so I1's label part
    holds; the average is NaN, so its side part does not apply; the bands, the line and the script's ATR as given
    (NaN otherwise); the port's own price crossings False."""
    ev = sorted([(int(b), 1) for b in buy] + [(int(s), -1) for s in sell])
    assert all(a[1] != b[1] for a, b in zip(ev, ev[1:])), "PMax's events alternate"
    d = np.full(n, -ev[0][1] if ev else 1, np.int8)
    for b, s in ev:
        d[b:] = s
    flip = np.zeros(n, np.int8)
    flip[1:] = np.where(d[1:] != d[:-1], d[1:], 0)
    out = {k: np.full(n, NAN) for k in PM.FLOAT_KEYS}
    out.update(dir=d, flip=flip, buy=flip == 1, sell=flip == -1, cross=flip != 0, buy_price=np.zeros(n, bool),
               sell_price=np.zeros(n, bool), cross_price=np.zeros(n, bool))
    for k, x in (("long_stop", long_stop), ("short_stop", short_stop), ("pmax", line)):
        if x is not None:
            out[k] = np.asarray(x, np.float64)
    out["atr"] = np.broadcast_to(np.asarray(atr, np.float64), (n,)).copy()
    return {k: out[k] for k in PM.KEYS}


def hand(arrays, tf, sp=0.02, symbol=GOLD, start=T0, **fake):
    """The Context3 of the market of ``arrays`` with a fake PMax output on ``tf`` (``use_pmax``)."""
    ctx = S.Context3(market(*arrays, sp=sp, symbol=symbol, start=start))
    P.use_pmax(ctx, tf, fake_pmax(len(ctx.bars(tf)), **fake))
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


def nanline(n, **at):
    """A level per bar, NaN but at the bars given as ``b<index>=value``."""
    x = np.full(n, NAN)
    for k, val in at.items():
        x[int(k[1:])] = val
    return x


# ───────────────────────────── (b) one test per row family of 6.5, every trade by hand ─────────────────────────────

def test_b_the_base_set_an_event_opens_the_opposite_event_exits_and_reverses():
    """PMAX, the base set (4.2): XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2 on flat bars at 100 (spread 0.02): the buy event of
    bar 20 opens a long at the ask (100.02) at minute 60 x 21; the sell event of bar 30 closes it at the bid at minute
    1860 and opens a short there; the buy of bar 40 closes the short at the ask and reverses; the last long closes at
    the window's end. The events alternate (I1), so no event is ever busy. LO: the sell only exits."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    v = V("XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2")
    ex = P.build(v, ctx)
    atr = np.asarray(ctx.atr("1H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events"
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
    lo = P.build(V("XAUUSDm|1H|PMAX|PMAX|LO|F0|X0|S2"), ctx)
    assert lo.exit_short is None and (lo.entries.side == 1).all()
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_after_the_s2_stop_the_row_is_flat_until_the_next_event():
    """A low far below the S2 stop (100.02 - 2 x ATR(14) = 99.94) at minute 1390 stops the long there (its level less
    one spread, 4.1). LS: flat until the sell of bar 30, which it enters (4.2 step 6: after a stop the next event of
    either side; PMax's is always the other side's). LO: flat until the buy of bar 40."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    stop = 100.02 - 2.0 * atr[20]
    end = end_of(ctx)
    ls = rows(run(ctx, P.build(V("XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2"), ctx)))
    assert ls == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                  (1, 2460, end, 100.02, 100.0, "end")]
    lo = rows(run(ctx, P.build(V("XAUUSDm|1H|PMAX|PMAX|LO|F0|X0|S2"), ctx)))
    assert lo == [ls[0], (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_a_filter_refuses_the_short_and_the_sell_still_exits():
    """XAUUSDm|1H|PMAX|PMAX|LS|E200|X0|S2 on a rising market (the close above its EMA(200) from bar 1): the filter
    allows longs only (5.3), so the sell event exits the long and opens nothing (reading 3), as the LO row does."""
    ctx = hand(rising(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = P.build(V("XAUUSDm|1H|PMAX|PMAX|LS|E200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40] and np.flatnonzero(ex.exit_long).tolist() == [30]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"),
            (1, 2460, end, r9(o[2460] + 0.02), r9(c[end]), "end")]
    assert rows(run(ctx, ex)) == want
    assert rows(run(ctx, P.build(V("XAUUSDm|1H|PMAX|PMAX|LO|F0|X0|S2"), ctx))) == want


@pytest.mark.parametrize("tf", ["4H", "1D"])
def test_b_the_base_set_on_4h_and_1d_fills_at_the_open_after_the_bars_close(tf):
    m = MIN[tf]
    ctx = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
    r = run(ctx, P.build(V(f"XAUUSDm|{tf}|PMAX|PMAX|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(ctx), 100.0, 100.02, "end")]


def test_b_the_c1_extras_read_the_last_closed_higher_bar():
    """PMAX, the C1 extras (5.3, 5.4). (1) 1H rows on a market rising 0.0001 a minute: E200-4H reads the last closed 4H
    bar (long from 1H bar 7: 4H bar 0 closes with its seed, close = EMA, which allows neither side), E200-1D the last
    closed 1D bar (long from bar 47), and F2-1D's SMA(200) of 1D never exists here. The buy of bar 20, the sell of 30
    and the buy of 50: E200-4H takes both longs and the sell only exits; E200-1D only the second; F2-1D nothing. (2) A 4H
    row with E200-1D on daily steps 100, 101, ..., 104 then 99: on day 5 the 4H close (99) is below every EMA(200), yet
    the last closed 1D bar (day 4, 104) is above its own, so the buy of bar 31 is a long; the chart's own E200 (the
    base set's) refuses it. From bar 35 (day 5 closed) E200-1D allows shorts, so the sell of bar 40 reverses."""
    ctx = hand(rising(80, "1H"), "1H", buy=(20, 50), sell=(30,))
    masks = {f: F3.allow(ctx, "1H", f) for f in C1["1H"]}
    assert np.flatnonzero(masks["E200-4H"][0])[0] == 7 and masks["E200-4H"][0][7:].all()
    assert np.flatnonzero(masks["E200-1D"][0])[0] == 47 and masks["E200-1D"][0][47:].all()
    assert not masks["F2-1D"][0].any() and not any(m[1].any() for m in masks.values())
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    first = (1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal")
    last = (1, 3060, end, r9(o[3060] + 0.02), r9(c[end]), "end")
    for side in ("LS", "LO"):
        got = {f: rows(run(ctx, P.build(V(f"XAUUSDm|1H|PMAX|PMAX|{side}|{f}|X0|S2"), ctx))) for f in C1["1H"]}
        assert got == {"E200-4H": [first, last], "E200-1D": [last], "F2-1D": []}, side
    ctx = hand(steps([100, 101, 102, 103, 104, 99, 99, 99, 99, 99]), "4H", buy=(14, 31), sell=(20, 40))
    al, ash = F3.allow(ctx, "4H", "E200-1D")
    assert np.flatnonzero(al).tolist() == list(range(11, 35)) and np.flatnonzero(ash).tolist() == list(range(35, 60))
    end = end_of(ctx)
    ls = rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|E200-1D|X0|S2"), ctx)))
    assert ls == [(1, 3600, 5040, 102.02, 103.0, "signal"), (1, 7680, 9840, 99.02, 99.0, "signal"),
                  (-1, 9840, end, 99.0, 99.02, "end")]
    assert rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|E200-1D|X0|S2"), ctx))) == ls[:2]
    e200 = rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|E200|X0|S2"), ctx)))     # the chart's own EMA(200)
    assert e200 == [ls[0], ls[2]]


def test_b_the_exits_xt2_and_xt3_targets_from_the_fill():
    """PMAX, the exits (4.5): XT2's target at 2 x the initial risk from the fill is touched by a high of 100.22 at
    minute 5140; XT3's (3 x) is not, and the long runs to the sell event."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.22
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + 2 * risk < 100.22 < 100.02 + 3 * risk
    end = end_of(ctx)
    for filt in ("F0", "D50"):                               # 6.5: F0 and K's D50 (flat bars: D50 allows nothing)
        xt2 = P.build(V(f"XAUUSDm|4H|PMAX|PMAX|LS|{filt}|XT2|S2"), ctx)
        assert (xt2.entries.target_r == 2.0).all()
        got = rows(run(ctx, xt2))
        if filt == "F0":
            assert got == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target"),
                           (-1, 9840, end, 100.0, 100.02, "end")]
        else:
            assert got == [] and len(xt2.entries) == 0                       # the close is on its EMA(50): neither
    xt3 = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XT3|S2"), ctx)
    assert (xt3.entries.target_r == 3.0).all()
    assert rows(run(ctx, xt3)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (-1, 9840, end, 100.0, 100.02, "end")]
    lo = P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|F0|XT2|S2"), ctx)
    assert rows(run(ctx, lo)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target")]


def test_b_the_exits_xbe_moves_the_stop_to_the_fill_from_the_next_m1_bar():
    """XBE (4.5): a high of 100.12 at minute 5140 is 1R above the fill (100.02 + 2 x ATR(14)): the stop moves to the
    fill from the next M1 bar, whose open (100.0) is already below it: a gap stop there, less one spread."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.12
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + risk <= 100.12
    xbe = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XBE|S2"), ctx)
    assert (xbe.entries.be_r == 1.0).all()
    assert rows(run(ctx, xbe))[0] == (1, 5040, 5141, 100.02, 99.98, "gap stop")
    assert rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2"), ctx)))[0] == (1, 5040, 9840, 100.02, 100.0,
                                                                                      "signal")


def test_b_the_exits_xtl_trails_longstop_for_longs_and_shortstop_for_shorts():
    """XTL (4.5): a long trails the long band longStop, a short the short band shortStop. The decision bar's own band
    (bar 20: 100.5, which would exit at once) is not used; bar 21's longStop 99.95 applies from the open of bar 22
    (minute 5280) and a low of 99.9 at minute 5530 stops the long there (99.95 less a spread). Bar 21's shortStop of
    100.5 lies above the bid: a long reading it would leave at minute 5280. The short from the sell of bar 40 trails
    bar 41's shortStop 100.05 from minute 10080; a high of 100.1 (ask 100.12) stops it at minute 10110. Bar 41's
    longStop of 99.0 lies below the ask: a short reading it would leave at minute 10080."""
    bars = flat(60, "4H")
    bars[2][240 * 23 + 10] = 99.9
    bars[1][240 * 42 + 30] = 100.1
    n = 60
    lst = nanline(n, b20=100.5, b21=99.95, b41=99.0)
    sst = nanline(n, b21=100.5, b41=100.05)
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), long_stop=lst, short_stop=sst)
    assert P.lines(ctx, "4H")[0] is P.pmax_of(ctx, "4H")["long_stop"]
    ex = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XTL|S2"), ctx)
    assert np.array_equal(ex.tighten_long, lst, equal_nan=True) and np.array_equal(ex.tighten_short, sst,
                                                                                   equal_nan=True)
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 5040, 5530, 100.02, 99.93, "stop"), (-1, 9840, 10110, 100.0, 100.07, "stop"),
                                  (1, 12240, end, 100.02, 100.0, "end")]
    lo = P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|F0|XTL|S2"), ctx)
    assert lo.tighten_short is None
    assert rows(run(ctx, lo)) == [(1, 5040, 5530, 100.02, 99.93, "stop"), (1, 12240, end, 100.02, 100.0, "end")]


def test_b_the_exits_xtl_a_level_already_crossed_at_the_open_is_a_market_exit():
    n = 60
    ctx = hand(flat(n, "4H"), "4H", buy=(20,), sell=(40,), long_stop=nanline(n, b23=100.5))
    r = run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XTL|S2"), ctx))
    # at or above the bid (100.0) at the open of bar 24 (minute 5760): a signal exit there, no extra spread (4.1)
    assert rows(r)[0] == (1, 5040, 5760, 100.02, 100.0, "signal") and r.counts["tighten_exits"] == 1


def test_b_pmax_sar_has_no_stop_is_always_in_on_ls_and_long_or_flat_on_lo():
    """PMAX-SAR (6.5; S0, 4.4): the buy of bar 5 has no ATR(14) yet (bars 0-12) and opens nothing (4.2 step 3); the
    sell of 20, the buy of 30 and the sell of 40 each reverse the LS position, whatever the price does in between (a
    high of 101 at minute 1447, a low of 99 at minute 1985: no stop). R is measured on 2 x ATR(14) at the decision bar.
    LO: long from the buy of 30 to the sell of 40, flat otherwise. The S2 row of the same events is stopped twice."""
    bars = flat(80, "1H")
    bars[1][1447] = 101.0
    bars[2][1985] = 99.0
    ctx = hand(bars, "1H", buy=(5, 30), sell=(20, 40))
    atr = np.asarray(ctx.atr("1H", 14))
    assert np.isnan(atr[5]) and np.isfinite(atr[13])
    ex = P.build(V("XAUUSDm|1H|PMAX|PMAX-SAR|LS|F0|X0|S0"), ctx)
    E = ex.entries
    assert E.bar.tolist() == [20, 30, 40] and ex.dropped["no_atr"].tolist() == [5]
    assert np.isnan(E.stop_dist).all() and np.isnan(E.stop_level).all()
    assert np.array_equal(E.risk, 2.0 * atr[E.bar])                            # S0: R on 2 x ATR(14)
    end = end_of(ctx)
    r = run(ctx, ex)
    assert rows(r) == [(-1, 1260, 1860, 100.0, 100.02, "signal"), (1, 1860, 2460, 100.02, 100.0, "signal"),
                       (-1, 2460, end, 100.0, 100.02, "end")]
    assert np.allclose(r.trades.r.to_numpy(), r.trades.pnl.to_numpy() / (ctx.mk.k * 2.0 * atr[E.bar]))
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # 4.4: for S0 rows R14 is R
    lo = P.build(V("XAUUSDm|1H|PMAX|PMAX-SAR|LO|F0|X0|S0"), ctx)
    assert rows(run(ctx, lo)) == [(1, 1860, 2460, 100.02, 100.0, "signal")]
    s2 = rows(run(ctx, P.build(V("XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2"), ctx)))
    assert s2 == [(-1, 1260, 1447, 100.0, r9(100.0 + 2 * atr[20] + 0.02), "stop"),
                  (1, 1860, 1985, 100.02, r9(100.02 - 2 * atr[30] - 0.02), "stop"), (-1, 2460, end, 100.0, 100.02,
                                                                                    "end")]


def test_b_sa_stops_at_2_x_the_scripts_own_atr10():
    """SA (4.5): the stop is 2 x PMax's own ATR(10) (the port's ``atr``, here 0.06) from the fill. A low of 99.92 at
    minute 5090 stops the S2 row (100.02 - 2 x ATR(14)) but not the SA row (100.02 - 0.12). The sell of bar 40 has no
    script ATR: SA drops that candidate before the harness (4.2 step 3), so the long still exits there and the row is
    flat until the buy of bar 50."""
    bars = flat(70, "4H")
    bars[2][5090] = 99.92
    atr_pm = np.full(70, 0.06)
    atr_pm[40] = NAN
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), atr=atr_pm)
    atr = np.asarray(ctx.atr("4H", 14))
    assert 100.02 - 2 * atr[20] > 99.92 > 100.02 - 0.12
    end = end_of(ctx)
    sa = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|SA"), ctx)
    assert sa.entries.bar.tolist() == [20, 50] and np.allclose(sa.entries.stop_dist, 0.12)
    assert sa.dropped["no_stop"].tolist() == [40] and P.sa_atr(ctx, "4H") is P.pmax_of(ctx, "4H")["atr"]
    assert rows(run(ctx, sa)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    s2 = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2"), ctx)
    assert rows(run(ctx, s2)) == [(1, 5040, 5090, 100.02, r9(100.02 - 2 * atr[20] - 0.02), "stop"),
                                  (-1, 9840, 12240, 100.0, 100.02, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    lo = P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|F0|X0|SA"), ctx)
    assert rows(run(ctx, lo)) == rows(run(ctx, sa))


def test_b_d50b_and_d50c_read_the_last_closed_1d_bar_not_the_decision_close():
    """PMAX with D50 readings (b) and (c) (6.5; 5.3 D50B, D50C; reading 6) on daily steps 100, 101, ..., 104, then 99:
    on day 5 (4H bars 30-35) the decision close 99 lies below the EMA(50) of the last closed 1D bar (day 4: about
    100.38), so D50 allows only shorts, while day 4's close (104) is above its own EMA(50) (D50B) and that EMA rose
    (D50C), so they allow only longs. The buy of bar 31 is a long under D50B and D50C and nothing under D50; the sell
    of bar 40 (day 5 closed: every reading short) reverses or opens a short. D50B and D50C coincide (reading 6)."""
    ctx = hand(steps([100, 101, 102, 103, 104, 99, 99, 99, 99, 99]), "4H", buy=(14, 31), sell=(20, 40))
    m = {f: F3.allow(ctx, "4H", f) for f in ("D50", "D50B", "D50C")}
    for b, want in ((14, {"D50": (True, False), "D50B": (True, False)}), (20, {"D50": (True, False), "D50B": (True,
                                                                                                      False)}),
                    (31, {"D50": (False, True), "D50B": (True, False)}), (40, {"D50": (False, True), "D50B": (False,
                                                                                                      True)})):
        for f, (al, ash) in want.items():
            assert (bool(m[f][0][b]), bool(m[f][1][b])) == (al, ash), (b, f)
    assert np.array_equal(m["D50B"][0], m["D50C"][0]) and np.array_equal(m["D50B"][1], m["D50C"][1])
    end = end_of(ctx)
    first, second, short = ((1, 3600, 5040, 102.02, 103.0, "signal"), (1, 7680, 9840, 99.02, 99.0, "signal"),
                            (-1, 9840, end, 99.0, 99.02, "end"))
    for f in ("D50B", "D50C"):
        assert rows(run(ctx, P.build(V(f"XAUUSDm|4H|PMAX|PMAX|LS|{f}|X0|S2"), ctx))) == [first, second, short], f
        assert rows(run(ctx, P.build(V(f"XAUUSDm|4H|PMAX|PMAX|LO|{f}|X0|S2"), ctx))) == [first, second], f
    assert rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|D50|X0|S2"), ctx))) == [first, short]
    assert rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|D50|X0|S2"), ctx))) == [first]


def test_b_xpx_exits_where_hl2_crosses_the_pmax_line_against_the_trade():
    """XPX (4.5; reading 4) on flat bars (hl2 = 100): the PMax line crosses above hl2 at bar 25 (crossunder(hl2, PMax)),
    which exits the long of bar 20 at minute 6240; the crossunder on its own decision bar 20 is ignored (exits act from
    bar e + 1). The line crosses below hl2 at bar 45 (crossover), which exits the short of bar 40 at minute 11040; the
    crossover on bar 40 is ignored. X0 holds each trade to the opposite event."""
    n = 60
    line = nanline(n, b19=99.9, b20=100.1, b24=99.9, b25=100.1, b39=100.1, b40=99.9, b44=100.1, b45=99.9)
    ctx = hand(flat(n, "4H"), "4H", buy=(20, 50), sell=(40,), line=line)
    dn, up = P.xpx(ctx, "4H")
    assert np.flatnonzero(dn).tolist() == [20, 25] and np.flatnonzero(up).tolist() == [40, 45]
    assert P.xpx(ctx, "4H")[0] is dn                                           # cached
    ex = P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XPX|S2"), ctx)
    assert np.array_equal(ex.exit_long, ex.sell | dn) and np.array_equal(ex.exit_short, ex.buy | up)
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 5040, 6240, 100.02, 100.0, "signal"), (-1, 9840, 11040, 100.0, 100.02, "signal"),
                                  (1, 12240, end, 100.02, 100.0, "end")]
    lo = P.build(V("XAUUSDm|4H|PMAX|PMAX|LO|F0|XPX|S2"), ctx)
    assert lo.exit_short is None and np.array_equal(lo.exit_long, ex.exit_long)
    assert rows(run(ctx, lo)) == [(1, 5040, 6240, 100.02, 100.0, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    x0 = rows(run(ctx, P.build(V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2"), ctx)))
    assert x0 == [(1, 5040, 9840, 100.02, 100.0, "signal"), (-1, 9840, 12240, 100.0, 100.02, "signal"),
                  (1, 12240, end, 100.02, 100.0, "end")]


def test_b_the_claim_market_rows_v_and_k7_on_usdjpy():
    """6.11: V(PMAX) (4H, LS, F0) and K7 (4H, LO, D50) on a synthetic USDJPYm (110, spread 0.01). Rising 0.00001 a
    minute, D50 allows longs from 4H bar 6: K7 takes the buy of bar 14 and, after the sell of 20 only exits, the buy of
    30; V reverses at each event. Falling, D50 allows no long: K7 trades nothing while V is unchanged in its events."""
    start = M.s_of("2021-06-01")
    for step, k7_trades in ((0.00001, 2), (-0.00001, 0)):
        ctx = hand(rising(40, "4H", p0=110.0, step=step), "4H", sp=0.01, symbol=JPY, start=start, buy=(14, 30),
                   sell=(20,))
        v, k7 = (V(i) for i in (f"{JPY}|4H|PMAX|PMAX|LS|F0|X0|S2", f"{JPY}|4H|PMAX|PMAX|LO|D50|X0|S2"))
        o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
        assert rows(run(ctx, P.build(v, ctx))) == [(1, 3600, 5040, r9(o[3600] + 0.01), r9(o[5040]), "signal"),
                                                   (-1, 5040, 7440, r9(o[5040]), r9(o[7440] + 0.01), "signal"),
                                                   (1, 7440, end, r9(o[7440] + 0.01), r9(c[end]), "end")]
        got = rows(run(ctx, P.build(k7, ctx)))
        want = [(1, 3600, 5040, r9(o[3600] + 0.01), r9(o[5040]), "signal"),
                (1, 7440, end, r9(o[7440] + 0.01), r9(c[end]), "end")]
        assert got == want[:k7_trades]
        assert P.build(k7, ctx).exit_short is None


# ───────────────────────────── (c) the wiring with the real port ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, start=T0, swing=60.0, amp=0.04, noise=0.00025,
         drift=0.0005):
    """A shim market of a random walk with a drift (``drift`` x p0 a day) on swings of ``swing``, 4.3 and 0.9 days, so
    that PMax flips on every timeframe and the higher-timeframe filters agree with some flips and not others (on a pure
    sinusoid the 4H flips always meet a lagging daily filter on the other side); tick counts 1-59 per M1 bar;
    ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC as gold is."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    k = len(t)
    x = (t - t[0]) / DAY
    c = (p0 + amp * p0 * np.sin(2 * np.pi * x / swing) + 0.0125 * p0 * np.sin(2 * np.pi * x / 4.3)
         + 0.004 * p0 * np.sin(2 * np.pi * x / 0.9) + drift * p0 * x + np.cumsum(rng.normal(0.0, noise * p0, k)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.00015 * p0, k))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.00015 * p0, k))
    n = rng.integers(1, 60, k).astype(np.float64)
    return S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(k, float(sp)), "n": n})


@pytest.fixture(scope="module")
def gold():
    return S.Context3(walk(400, 45, weekends=True))          # gold's sessions: Sunday stubs merge into Monday's 1D bar


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(400, 46, symbol=BTC, sp=5.0, p0=30000.0))


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and np.array_equal(a, b, equal_nan=a.dtype.kind == "f")


def crosses(x, y):
    """Pine's crossunder(x, y) and crossover(x, y), transcribed: this bar strictly beyond, the bar before at or on the
    other side; False where a value is NaN and on bar 0."""
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    dn, up = np.zeros(len(x), bool), np.zeros(len(x), bool)
    with np.errstate(invalid="ignore"):
        dn[1:] = (x[1:] < y[1:]) & (x[:-1] >= y[:-1])
        up[1:] = (x[1:] > y[1:]) & (x[:-1] <= y[:-1])
    return dn, up


@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_port_with_the_plans_inputs_and_the_exports(gold, btc, tf):
    assert P.PMAX_INPUTS == F3.PMAX_INPUTS                                      # AG-PMAX reads the same computation
    assert all(PM.DEFAULTS[k] == P.PMAX_INPUTS[k] for k in PM.DEFAULTS if k in P.PMAX_INPUTS)    # the defaults (6.5)
    assert PM.READINGS["ema_seed"] == P.PMAX_INPUTS["ema_seed"] == "first"     # reading 15
    for ctx in (gold, btc):
        b = ctx.bars(tf)
        got = P.pmax_of(ctx, tf)
        want = PM.pmax(b.o, b.h, b.l, b.c)                                       # the port's defaults, directly
        assert tuple(got) == PM.KEYS and all(same(got[k], want[k]) for k in PM.KEYS), ctx.symbol
        assert all(not x.flags.writeable for x in got.values()) and P.pmax_of(ctx, tf) is got     # read-only, cached
        assert not np.asarray(PM.i1_violations(got)).any()                       # reading 21
        assert same(got["buy"], got["flip"] == 1) and same(got["sell"], got["flip"] == -1)
        ev = np.flatnonzero(got["buy"] | got["sell"])
        assert len(ev) >= 2 and (np.diff(got["buy"][ev].astype(int)) != 0).all()   # the events alternate
        buy, sell = P.main_signal(ctx, tf)
        assert buy is got["buy"] and sell is got["sell"]
        ls, ss = P.lines(ctx, tf)
        assert ls is got["long_stop"] and ss is got["short_stop"] and P.sa_atr(ctx, tf) is got["atr"]
        assert same(P.hl2_of(ctx, tf), (b.h + b.l) / 2.0)                      # reading 21: hl2
        dn, up = P.xpx(ctx, tf)
        hdn, hup = crosses((b.h + b.l) / 2.0, got["pmax"])
        assert same(dn, hdn) and same(up, hup) and dn.any() and up.any()
        assert same(dn, got["sell_price"]) and same(up, got["buy_price"])      # the port's own price crossings
        d = np.asarray(F3.direction(ctx, tf, "PMAX"))                           # AG-PMAX's direction (5.3)
        assert np.array_equal(np.isnan(d), np.isnan(got["pmax"])) and same(np.nan_to_num(d).astype(np.int8),
                                                                           np.where(np.isnan(got["pmax"]), 0,
                                                                                    got["dir"]).astype(np.int8))


def expected_exec(ctx, v):
    """A row's Exec as 4.2 and 4.5 define it, built here from port A (not from ``signal_exec``): its events, the
    entries (LS both sides, LO longs; the filter's side at the decision close; ATR(14) and, for SA, the script's ATR
    positive), the stop, risk, target and break-even, the exit masks (the opposite events, unfiltered; XPX's crossings
    of hl2 and PMax) and the trailing levels (XTL: longStop for longs, shortStop for shorts)."""
    p = v.params
    tf = v.tf
    b = ctx.bars(tf)
    o = PM.pmax(b.o, b.h, b.l, b.c)
    buy, sell = o["buy"], o["sell"]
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
    stop = {"S2": 2.0 * atr[bars], "SA": 2.0 * o["atr"][bars]}.get(p["stop"], np.full(len(bars), NAN))
    risk = 2.0 * atr[bars] if p["stop"] == "S0" else np.full(len(bars), NAN)
    xl, xs = sell.copy(), buy.copy() if p["side"] == "LS" else None
    if p["exit"] == "XPX":
        dn, up = crosses((b.h + b.l) / 2.0, o["pmax"])
        xl |= dn
        if xs is not None:
            xs |= up
    tl = ts = None
    if p["exit"] == "XTL":
        tl, ts = o["long_stop"], (o["short_stop"] if p["side"] == "LS" else None)
    return {"buy": buy, "sell": sell, "bar": bars, "side": side, "stop_dist": stop, "risk": risk, "exit_long": xl,
            "exit_short": xs, "tighten_long": tl, "tighten_short": ts,
            "target_r": {"XT2": 2.0, "XT3": 3.0}.get(p["exit"], NAN), "be_r": 1.0 if p["exit"] == "XBE" else NAN}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_rows_exec_is_4_2_and_4_5_on_the_port(gold, btc, symbol):
    ctx = gold if symbol == GOLD else btc
    trading = 0
    for v in P.variants(symbol):
        ex = P.build(v, ctx)
        want = expected_exec(ctx, v)
        E = ex.entries
        assert ex.label == v.id and ex.tf == v.tf and ex.tokens == {k: v.params[k] for k in ("side", "filter", "exit",
                                                                                             "stop")}, v.id
        assert same(ex.buy, want["buy"]) and same(ex.sell, want["sell"]), v.id
        assert np.array_equal(E.bar, want["bar"]) and np.array_equal(E.side, want["side"]), v.id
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
                assert np.array_equal(getattr(ex, k), want[k], equal_nan=True), (v.id, k)
        assert ex.tighten_be is None and ex.legs == M.ONE_LEG, v.id
        trading += len(E) > 0
    assert trading >= 70                                                        # nearly every row trades here


def test_c_the_series_values_are_what_the_rows_read(gold, btc):
    """3.5's merge check compares ``C.series_values`` of a row's reads: for PMAX the events, the direction (AG-PMAX's
    allow flags) and XPX's crossings, which are what the rows read. Run B (from a later bar) is the port on the bars
    from that bar on."""
    for ctx in (gold, btc):
        for tf in C.TFS:
            read = C.Read("PMAX", tf, "")
            got = C.series_values(ctx, read)
            assert set(got) == {"buy", "sell", "direction", "xpx_long", "xpx_short"}
            o = P.pmax_of(ctx, tf)
            assert same(got["buy"], o["buy"]) and same(got["sell"], o["sell"])
            dn, up = P.xpx(ctx, tf)
            assert same(got["xpx_long"], dn) and same(got["xpx_short"], up)
            assert same(got["direction"], np.where(np.isfinite(o["pmax"]), o["dir"], 0).astype(np.int8))
            al, ash = F3.allow(ctx, tf, "AG-PMAX")
            assert same(got["direction"] == 1, al) and same(got["direction"] == -1, ash)
            b = ctx.bars(tf)
            k = len(b) // 3
            late = C.series_values(ctx, read, start=k)
            q = PM.pmax(b.o[k:], b.h[k:], b.l[k:], b.c[k:])
            hdn, hup = crosses(((b.h + b.l) / 2.0)[k:], q["pmax"])
            assert same(late["buy"], q["buy"]) and same(late["sell"], q["sell"])
            assert same(late["xpx_long"], hdn) and same(late["xpx_short"], hup) and len(late["buy"]) == len(b) - k
    for vid in ("XAUUSDm|4H|PMAX|PMAX|LS|F0|XPX|S2", "XAUUSDm|4H|PMAX|PMAX|LS|D50|XTL|S2",
                "XAUUSDm|1D|PMAX|PMAX-SAR|LO|F0|X0|S0", "XAUUSDm|4H|PMAX|PMAX|LO|F0|X0|SA"):
        v = V(vid)
        ex = P.build(v, gold)
        got = C.series_values(gold, C.reads_of(v)[1])
        assert same(got["buy"], ex.buy) and same(got["sell"], ex.sell), vid
        if v.params["exit"] == "XPX":
            assert same(got["xpx_long"] | ex.sell, ex.exit_long) and same(got["xpx_short"] | ex.buy, ex.exit_short)


def test_c_the_events_are_the_crosses_of_an_ema10_of_hl2(gold):
    """8.4 (PMAX, settled by the code): "It flips when an EMA crosses the line: true. The EMA is of hl2, not of the
    close." On the port: the average is EMA(10) of hl2 seeded with its first value (``tradeiq_ind.ema``, an independent
    computation), the events are its crosses of the PMax line, and an EMA of the close is another series."""
    for tf in C.TFS:
        b = gold.bars(tf)
        o = P.pmax_of(gold, tf)
        e = I.ema((b.h + b.l) / 2.0, 10, seed="first")
        assert same(o["mavg"], e) and not np.array_equal(e, I.ema(b.c, 10, seed="first"))
        dn, up = crosses(e, o["pmax"])
        assert same(up, o["buy"]) and same(dn, o["sell"])
    facts = P.code_facts()
    assert [f["statement"] for f in facts] == ["it flips when an EMA crosses the line",
                                               "the EMA is of hl2, not of the close"]
    assert all(f["holds"] is True for f in facts)


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD = ("XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2", "XAUUSDm|1H|PMAX|PMAX|LS|STH|X0|S2",
               "XAUUSDm|1H|PMAX|PMAX|LO|F2-4H|X0|S2", "XAUUSDm|1H|PMAX|PMAX|LS|E200-1D|X0|S2",
               "XAUUSDm|1H|PMAX|PMAX|LO|E200-4H|X0|S2", "XAUUSDm|4H|PMAX|PMAX|LS|E200-1D|X0|S2",
               "XAUUSDm|4H|PMAX|PMAX|LS|D50|X0|S2", "XAUUSDm|4H|PMAX|PMAX|LS|ADX20|X0|S2",
               "XAUUSDm|1D|PMAX|PMAX|LS|E200|X0|S2", "XAUUSDm|1D|PMAX|PMAX|LO|D50|X0|S2",
               "XAUUSDm|4H|PMAX|PMAX|LS|D50|XTL|S2", "XAUUSDm|4H|PMAX|PMAX|LO|F0|XTL|S2",
               "XAUUSDm|4H|PMAX|PMAX|LO|F0|XT2|S2", "XAUUSDm|4H|PMAX|PMAX|LS|D50|XBE|S2",
               "XAUUSDm|4H|PMAX|PMAX|LS|F0|XT3|S2", "XAUUSDm|1H|PMAX|PMAX-SAR|LS|F0|X0|S0",
               "XAUUSDm|1D|PMAX|PMAX-SAR|LO|F0|X0|S0", "XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|SA",
               "XAUUSDm|4H|PMAX|PMAX|LS|D50B|X0|S2", "XAUUSDm|4H|PMAX|PMAX|LO|D50C|X0|S2",
               "XAUUSDm|4H|PMAX|PMAX|LS|F0|XPX|S2", "XAUUSDm|4H|PMAX|PMAX|LO|F0|XPX|S2")
CAUSAL_BTC = ("BTCUSDm|1H|PMAX|PMAX|LS|F0|X0|S2", "BTCUSDm|4H|PMAX|PMAX|LS|D50|XTL|S2",
              "BTCUSDm|4H|PMAX|PMAX|LS|STH|X0|S2", "BTCUSDm|1D|PMAX|PMAX|LO|D50|X0|S2",
              "BTCUSDm|1H|PMAX|PMAX|LS|F2-1D|X0|S2", "BTCUSDm|4H|PMAX|PMAX|LS|F0|XPX|S2",
              "BTCUSDm|4H|PMAX|PMAX-SAR|LS|F0|X0|S0",
              "BTCUSDm|4H|PMAX|PMAX|LO|F0|X0|SA", "BTCUSDm|4H|PMAX|PMAX|LS|D50B|X0|S2")
CAUSAL_CLAIM = ("USDJPYm|4H|PMAX|PMAX|LS|F0|X0|S2", "USDJPYm|4H|PMAX|PMAX|LO|D50|X0|S2")


def _causal(mk, vid):
    v = V(vid)
    full = P.build(v, S.Context3(mk))
    assert len(full.entries) >= 2, vid                                           # decisions to test
    C.assert_causal(mk, lambda c: P.build(v, c), samples=5)
    bars = full.entries.bar[full.entries.bar < len(full.buy) - 1]
    C.assert_causal(mk, lambda c: P.build(v, c), at=bars[::2])


@pytest.mark.parametrize("vid", CAUSAL_GOLD)
def test_d_every_gold_rule_kind_is_causal(gold, vid):
    _causal(gold.mk, vid)


@pytest.mark.parametrize("vid", CAUSAL_BTC)
def test_d_every_btc_rule_kind_is_causal(btc, vid):
    _causal(btc.mk, vid)


@pytest.fixture(scope="module")
def usdjpy():
    return S.Context3(walk(214, 48, symbol=JPY, sp=0.01, p0=110.0, weekends=True, start=M.s_of("2021-06-01"),
                           swing=40.0, amp=0.03, noise=0.0002))


@pytest.mark.parametrize("vid", CAUSAL_CLAIM)
def test_d_the_claim_market_rows_are_causal(usdjpy, vid):
    _causal(usdjpy.mk, vid)


def test_d_a_planted_one_bar_peek_is_caught(gold):
    """A row that trades the NEXT bar's events is caught by the same check (the cut at t removes the bar it read), and
    so is a trail that reads the next bar's band; the module's own build passes at the same bars."""
    v = V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2")

    def peek(c):
        buy, sell = P.main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-1], ns[:-1] = buy[1:], sell[1:]
        return C.exec_of(c, v, nb, ns)
    with pytest.raises(AssertionError):
        C.assert_causal(gold.mk, peek, samples=5)
    w = V("XAUUSDm|4H|PMAX|PMAX|LS|F0|XTL|S2")

    def peek_line(c):
        buy, sell = P.main_signal(c, "4H")
        ls, ss = (np.concatenate((x[1:], [NAN])) for x in P.lines(c, "4H"))
        return C.exec_of(c, w, buy, sell, lines=(ls, ss))
    bad = C.truncation_check(gold.mk, peek_line, samples=5)
    assert bad and any(m.what.startswith("tighten_") for m in bad)
    assert C.truncation_check(gold.mk, lambda c: P.build(v, c), samples=5, values=False) == []
    assert C.truncation_check(gold.mk, lambda c: P.build(w, c), samples=5, values=False) == []


# ───────────────────────────── (e) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = {
    s: tuple(r.format(s=s) for r in (
        "{s}|1H|PMAX|PMAX|LS|F0|X0|S2", "{s}|4H|PMAX|PMAX|LS|STH|X0|S2", "{s}|1D|PMAX|PMAX|LO|D50|X0|S2",
        "{s}|1H|PMAX|PMAX|LS|E200-1D|X0|S2", "{s}|4H|PMAX|PMAX|LS|D50|XTL|S2", "{s}|4H|PMAX|PMAX|LO|F0|XBE|S2",
        "{s}|1D|PMAX|PMAX-SAR|LS|F0|X0|S0", "{s}|4H|PMAX|PMAX|LS|F0|X0|SA", "{s}|4H|PMAX|PMAX|LS|D50C|X0|S2",
        "{s}|4H|PMAX|PMAX|LS|F0|XPX|S2"))
    for s in C.SYMBOLS}
REAL_ROWS[JPY] = (f"{JPY}|4H|PMAX|PMAX|LS|F0|X0|S2", f"{JPY}|4H|PMAX|PMAX|LO|D50|X0|S2")


@pytest.mark.parametrize("symbol", C.SYMBOLS + (JPY,))
def test_e_real_markets_truncation_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of gold, BTC and one claim market (USDJPYm's V and K7), from the data start to
    2026-11-13 (the shim's ``load3``; nothing at or after the cut), one row of every rule kind and token, at sampled
    bars, with ``values=False``. It loads real bars, so it runs only when asked for, through the agents' lock for
    memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PMAX=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_pmax.py -k real

    Without TRADEIQ3_REAL_PMAX=1 it skips before the store is touched. It reports pass or fail only: no bar, value,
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
            C.assert_causal(mk, lambda c, v=v: P.build(v, c), samples=2, seed=20261129, values=False)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{vid} ({type(e).__name__})")
    if failed:
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (f) the claims (8.1-8.4) ─────────────────────────────

def evidence(ctxs, span=None, windows=("cw",)):
    ev = SimpleNamespace(symbols=list(ctxs), context=lambda s: ctxs[s], windows=windows)
    if span is not None:
        ev.span = lambda w, s: span
    return ev


def window_of(ctx, tf="4H", first=60):
    """A window from the open of bar ``first`` of ``tf`` to the market's end (its last M1 bar's close), which the
    market holds."""
    b = ctx.bars(tf)
    return str(M.utc(int(b.t[first]))), str(M.utc(int(ctx.mk.end_s)))


def test_f_claim48_counts_equal_a_transcription(gold, btc):
    """Claim 48 (8.2; reading 8): the PMAX port's events and the ST port's flips at the window's 4H decision bars
    (closing after its start, filling before its end), per year over the window's calendar days / 365.25; D holds when
    PMAX's figure is below ST's."""
    span = window_of(gold)
    assert window_of(btc) != span
    ctxs = {GOLD: gold, BTC: btc}
    out = P.claim48(evidence(ctxs, span))
    assert [(r["claim"], r["symbol"], r["window"], r["class"]) for r in out] == [(48, GOLD, "cw", "D"),
                                                                                 (48, BTC, "cw", "D")]
    a_s, z_s = M.s_of(span[0]), M.s_of(span[1])
    years = (z_s - a_s) / DAY / 365.25
    for r in out:
        ctx = ctxs[r["symbol"]]
        b = ctx.bars("4H")
        m1 = np.asarray(b.m1_t, np.int64)
        fill = np.where(b.ex < len(m1), m1[np.minimum(b.ex, len(m1) - 1)], np.iinfo(np.int64).max)
        mask = (b.tc > a_s) & (fill < z_s)
        pm = PM.pmax(b.o, b.h, b.l, b.c)
        st = STP.st(b.o, b.h, b.l, b.c, periods=10, src="hl2", multiplier=3.0, change_atr=True)     # 6.1's inputs
        n_pm = int(((pm["buy"] | pm["sell"]) & mask).sum())
        n_st = int(((st["buy"] | st["sell"]) & mask).sum())
        assert (r["pmax_events"], r["st_events"], r["bars"]) == (n_pm, n_st, int(mask.sum())) and n_st > 0
        assert r["st_events"] == ST.event_count(ctx, "4H", *span)["events"]         # the ST module's count (reading 8)
        assert r["years"] == pytest.approx(years) and r["pmax_per_year"] == pytest.approx(n_pm / years)
        assert r["holds"] is (n_pm / years < n_st / years) and r["verdict"] == ("holds" if r["holds"] else
                                                                                "does not hold")
        assert set(P.CLAIM_KEYS) <= set(r) and r["information"] is False
        assert span[0][:16] <= r["start"][:16] and r["end"][:16] <= span[1][:16]        # nothing outside the window
    info = P.claim48(evidence({GOLD: gold}, span, windows=("e1",)))
    assert len(info) == 1 and info[0]["information"] is True and info[0]["window"] == "e1"    # 8.1: e1, information
    assert P.claim48(evidence({JPY: None}, span)) == []                          # 8.2: G, B only


def test_f_claim48_refuses_a_sealed_window_and_other_windows(gold, monkeypatch, tmp_path):
    monkeypatch.setattr(S, "STUDY_DIR", tmp_path / "study4")                     # no FINALISTS.md: not frozen
    monkeypatch.setattr(S, "ROUND2_DIR", tmp_path / "round2")
    with pytest.raises(S.SealedError):
        P.claim48_counts(gold, "e1")                                              # 2018-11-13 .. 2021-01-01: sealed
    with pytest.raises(ValueError):
        P.claim48_counts(gold, "cw")                                              # the market does not hold cw
    with pytest.raises(ValueError):
        P.claim48(evidence({GOLD: gold}, window_of(gold), windows=("d",)))      # claims are on cw (and e1)
    with pytest.raises(ValueError):
        P.claim49(evidence({GOLD: gold}, window_of(gold), windows=("cw-a",)))


def hand_trades(spec_rows, tc):
    """Trades of the harness's shape from (side, decision close, entry, exit, days held, R, reason)."""
    tcs = list(np.asarray(tc, np.int64))
    rows_ = [{"side": s, "bar": tcs.index(M.s_of(d)), "entry": e, "exit": x, "hold_h": 24.0 * h, "r": r, "reason": why}
             for s, d, e, x, h, r, why in spec_rows]
    return pd.DataFrame(rows_)


def test_f_the_episode_check_of_claim_49():
    """8.3's episode 49 (reading 9): a long decided from 2021-09-01 to 2021-10-08 near 110.4 (+-0.5%), held about 35
    days (+-25%), out near 113.6, R about 8.2 (+-2.05), and the next trade a short that ends at its stop."""
    spec = P.EPISODE49
    days = ("2021-08-20", "2021-09-01", "2021-09-10", "2021-10-09", "2021-10-15", "2021-11-01")
    tc = np.asarray([M.s_of(d) for d in days], np.int64)
    good = [(-1, "2021-08-20", 110.0, 109.5, 3.0, 1.0, "signal"),
            (1, "2021-09-10", 110.5, 113.5, 34.0, 8.0, "signal"),
            (-1, "2021-10-15", 113.4, 114.0, 1.0, -1.0, "stop")]
    x = P.episode_check(hand_trades(good, tc), tc, spec, JPY)
    assert x["holds"] and x["candidates"] == 1 and all(x["best"]["parts"].values())
    for k, val in (("entry", 111.2), ("hold", 45.0), ("exit", 114.3), ("r", 10.3)):
        t = [list(r) for r in good]
        t[1][{"entry": 2, "hold": 4, "exit": 3, "r": 5}[k]] = val
        x = P.episode_check(hand_trades([tuple(r) for r in t], tc), tc, spec, JPY)
        part = {"entry": "fill", "hold": "hold", "exit": "exit", "r": "r"}[k]
        assert not x["holds"] and not x["best"]["parts"][part] and sum(x["best"]["parts"].values()) == 4, k
    for i, val in ((6, "signal"), (0, 1)):                                       # the next trade: no stop; a long
        t = [list(r) for r in good]
        t[2][i] = val
        assert not P.episode_check(hand_trades([tuple(r) for r in t], tc), tc, spec, JPY)["holds"]
    for d, n in (("2021-09-01", 1), ("2021-10-09", 0)):                          # [2021-09-01, 2021-10-09) UTC
        t = [list(r) for r in good]
        t[1][1] = d
        x = P.episode_check(hand_trades([tuple(r) for r in t], tc), tc, spec, JPY)
        assert x["candidates"] == n and x["holds"] is bool(n)
    assert P.episode_check(hand_trades(good, tc).iloc[:0], tc, spec, JPY)["holds"] is False
    assert P.R_TOL * 8.2 > P.R_TOL_ABS and P.PRICE_TOL[JPY] == 0.005 and P.HOLD_TOL == 0.25      # 8.3's tolerances


def test_f_claim49_runs_v_pmax_on_usdjpy(usdjpy, gold):
    """Claim 49 (8.2, 8.3; information): V(PMAX) on a synthetic USDJPYm at x1.0 on a window that holds September 2021
    (the episode is not expected here; the row is made from the harness's own run), a window that does not (cannot be
    tested), and an evidence without USDJPYm (no row)."""
    span = ("2021-06-01", "2021-12-31")
    out = P.claim49(evidence({JPY: usdjpy}, span))
    assert len(out) == 1
    r = out[0]
    assert (r["claim"], r["symbol"], r["class"], r["information"], r["rows"]) == (49, JPY, "E", True,
                                                                                 f"{JPY}|4H|PMAX|PMAX|LS|F0|X0|S2")
    run49 = S.run_exec3(usdjpy.mk, P.build(V(r["rows"]), usdjpy), span[0], span[1], 1.0)
    x = P.episode_check(run49.trades, usdjpy.bars("4H").tc, P.EPISODE49, JPY)
    assert r["holds"] is bool(x["holds"]) and r["candidates"] == x["candidates"] and len(run49.trades) > 0
    assert r["verdict"] in ("holds", "does not hold") and set(P.CLAIM_KEYS) <= set(r)
    assert span[0] <= r["start"][:10] and r["end"][:10] <= span[1]
    late = P.claim49(evidence({JPY: usdjpy}, ("2021-06-01", "2021-09-15")))
    assert late[0]["holds"] is None and late[0]["verdict"] == "cannot be tested here (the episode lies outside the " \
                                                              "window)"
    assert P.claim49(evidence({GOLD: gold}, window_of(gold))) == []              # USDJPYm not handed over
    assert P.claim48(evidence({JPY: usdjpy}, span)) == []                       # claim 48 is G, B


def test_f_claim48s_st_side_is_the_st_modules_event_count(gold, monkeypatch):
    """Reading 8: claim 48's ST events are the ST module's own count (``tradeiq3_rules_st.event_count``, the events
    every ST row counts), not a copy of the ST rule here, so a change to the ST module reaches claim 48."""
    span = window_of(gold)
    calls, real = [], ST.event_count

    def spy(ctx, tf, a, z):
        calls.append((ctx, tf, a, z))
        return real(ctx, tf, a, z)
    monkeypatch.setattr(ST, "event_count", spy)
    x = P.claim48_counts(gold, "cw", span)
    assert calls == [(gold, "4H", *span)] and x["st_events"] == real(gold, "4H", *span)["events"] > 0
    monkeypatch.setattr(ST, "event_count", lambda ctx, tf, a, z: {**real(ctx, tf, a, z), "events": 7})
    assert P.claim48_counts(gold, "cw", span)["st_events"] == 7


# ───────────────────────────── (f) the sealed windows (3.3) ─────────────────────────────
# PREREG 3.3: "Tests show that each sealed window ... is refused while either FINALISTS.md is missing or does not
# match, and that both open once both match. They drive ... each claim extra ... with e0, e1, e2 and the forward
# window." The extras here: ``claim48_counts``, ``claim48`` and ``claim49`` (8.1: claims 48 and 49 read cw, and e1 as
# information; any other window is refused, frozen or not). Synthetic markets from the symbol's data start; past
# 2026-11-13 only once both (temporary) freezes match.

SEALED = {GOLD: ("e0", "e1", "e2", "fwd"), BTC: ("e0", "e1", "fwd")}              # 3.1: e2 is gold's only
STATES = ("nothing frozen", "study 4 frozen alone", "round 2 frozen alone", "round 2 edited after its hash")
EPISODE_SPAN = ("2020-12-01", "2021-12-31")      # holds claim 49's September 2021 and reaches before 2021-01-01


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
    swings of 23, 4.3 and 0.9 days (PMax and Supertrend flip on 4H)."""
    p0, sp = {GOLD: (1500.0, 0.2), BTC: (20000.0, 5.0), JPY: (110.0, 0.008)}[symbol]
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


@pytest.mark.parametrize("state", STATES)
def test_f_the_extras_refuse_every_sealed_window_before_both_freezes(folders, state):
    """While either FINALISTS.md is missing or does not match: ``claim48_counts`` on e0, e1, e2 and fwd, ``claim48`` on
    e1, and ``claim49`` on a span (labelled e1) that holds its episode but reaches before 2021-01-01, raise SealedError
    (the market holds every window's start; its end stops at 2026-11-13)."""
    set_state(folders, state)
    for symbol, windows in SEALED.items():
        ctx = long_context(symbol, S.PREFREEZE_END)
        for w in windows:
            with pytest.raises(S.SealedError):
                P.claim48_counts(ctx, w)
        with pytest.raises(S.SealedError):
            P.claim48(evidence({symbol: ctx}, windows=("e1",)))
    jpy = long_context(JPY, S.PREFREEZE_END)
    with pytest.raises(S.SealedError):
        P.claim49(evidence({JPY: jpy}, EPISODE_SPAN, windows=("e1",)))


def test_f_the_extras_open_every_sealed_window_once_both_freezes_match(folders):
    freeze(folders.s4)
    freeze(folders.r2)
    assert S.both_frozen()
    for symbol, windows in SEALED.items():
        ctx = long_context(symbol, S.DATA_END[symbol])                  # data past the cut: only after both freezes
        for w in windows:
            a, z = S.window_span3(w, symbol)
            x = P.claim48_counts(ctx, w)
            assert x["bars"] > 0 and x["window"] == w and x["st_events"] == ST.event_count(ctx, "4H", a, z)["events"]
        got = P.claim48(evidence({symbol: ctx}, windows=("e1",)))
        assert [(r["symbol"], r["window"], r["information"]) for r in got] == [(symbol, "e1", True)]   # 8.1
        assert got[0]["holds"] is (got[0]["pmax_per_year"] < got[0]["st_per_year"])


@pytest.mark.parametrize("frozen", (False, True))
def test_f_claims_48_and_49_on_the_sealed_windows(folders, monkeypatch, frozen):
    """Frozen or not: claims 48 and 49 refuse e0, e2 and fwd (8.1: cw, and e1 as information); claim 49's e1 (USDJPYm's
    only exam window, 6.11) holds no episode, so its row cannot be tested, is information and makes no run (``build``
    patched to fail)."""
    if frozen:
        freeze(folders.s4)
        freeze(folders.r2)
    end = S.DATA_END if frozen else {s: S.PREFREEZE_END for s in (GOLD, BTC, JPY)}
    gold_, jpy = long_context(GOLD, end[GOLD]), long_context(JPY, end[JPY])
    for w in ("e0", "e2", "fwd"):
        with pytest.raises(ValueError):
            P.claim48(evidence({GOLD: gold_}, windows=(w,)))
        with pytest.raises(ValueError):
            P.claim49(evidence({JPY: jpy}, windows=(w,)))

    def boom(*a, **k):
        raise AssertionError("claim 49 ran V(PMAX) on a window that holds no episode")
    monkeypatch.setattr(P, "build", boom)
    got = P.claim49(evidence({JPY: jpy}, windows=("e1",)))
    assert len(got) == 1 and got[0]["window"] == "e1" and got[0]["holds"] is None and got[0]["information"] is True
    assert got[0]["verdict"] == "cannot be tested here (the episode lies outside the window)"


def test_f_claim49_grades_a_span_that_holds_its_episode_once_both_freezes_match(folders):
    """The run path of claim 49 is guarded: a span (labelled e1) that holds September 2021 and reaches before
    2021-01-01 is refused before both freezes and graded once both match."""
    jpy = long_context(JPY, S.PREFREEZE_END)
    ev = evidence({JPY: jpy}, EPISODE_SPAN, windows=("e1",))
    with pytest.raises(S.SealedError):
        P.claim49(ev)
    freeze(folders.s4)
    freeze(folders.r2)
    got = P.claim49(ev)
    assert len(got) == 1 and isinstance(got[0]["holds"], bool) and got[0]["information"] is True
    assert got[0]["verdict"] in ("holds", "does not hold") and got[0]["candidates"] >= 1
    assert EPISODE_SPAN[0] <= got[0]["start"][:10] and got[0]["end"][:10] <= EPISODE_SPAN[1]


def plan_st_rows(symbol):
    """6.1's ST rows, restated from the plan's text (for 7.12's PMAX / ST pairs)."""
    ids = set()
    for tf in ("1H", "4H", "1D"):
        for side in ("LS", "LO"):
            ids |= {f"{symbol}|{tf}|ST|ST|{side}|{f}|X0|S2" for f in CF[tf]}
            ids |= {f"{symbol}|{tf}|ST|ST|{side}|{f}|X0|S2" for f in C1.get(tf, ())}
            ids.add(f"{symbol}|{tf}|ST|ST-SAR|{side}|F0|X0|S0")
            ids.add(f"{symbol}|{tf}|ST|ST-PINE|{side}|F0|X0|S2")
    for side in ("LS", "LO"):
        ids |= {f"{symbol}|4H|ST|ST|{side}|{f}|{x}|S2" for f in ("F0", "E200") for x in ("XT2", "XT3", "XBE", "XTL")}
        ids.add(f"{symbol}|4H|ST|ST|{side}|F0|X0|SA")
    assert len(ids) == 76                                                         # 6.1's total
    return ids


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_f_the_pmax_st_pairs_and_the_videos_rows(symbol):
    st = plan_st_rows(symbol)
    assert P.st_ids(symbol) == {i for i in st if "|ST-PINE|" not in i}
    prs = P.pairs(symbol)
    assert len(prs) == 62 and len({a for a, _, _ in prs}) == 62
    for a, b, what in prs:
        ra, rb = C.parse_id(a), C.parse_id(b)
        assert rb.family == "ST" and rb.rule == {"PMAX": "ST", "PMAX-SAR": "ST-SAR"}[ra.rule] and b in st
        assert (ra.symbol, ra.tf, ra.side, ra.filter, ra.exit, ra.stop) == (rb.symbol, rb.tf, rb.side, rb.filter,
                                                                            rb.exit, rb.stop)
        assert "EMA" in what
    unpaired = set(ROWS[symbol]) - {a for a, _, _ in prs}
    want = {f"{symbol}|4H|PMAX|PMAX|{s}|D50|{x}|S2" for s in ("LS", "LO") for x in ("XT2", "XT3", "XBE", "XTL")}
    want |= {f"{symbol}|4H|PMAX|PMAX|{s}|{f}|X0|S2" for s in ("LS", "LO") for f in ("D50B", "D50C")}
    want |= {f"{symbol}|4H|PMAX|PMAX|{s}|F0|XPX|S2" for s in ("LS", "LO")}
    assert unpaired == want
    assert P.video_rows(symbol) == {
        "V": f"{symbol}|4H|PMAX|PMAX|LS|F0|X0|S2", "K": f"{symbol}|4H|PMAX|PMAX|LO|D50|X0|S2",
        "K7": f"{symbol}|4H|PMAX|PMAX|LO|D50|X0|S2", "K10": f"{symbol}|4H|PMAX|PMAX|LO|D50|X0|S2",
        "K6": f"{symbol}|4H|PMAX|PMAX|LO|F0|X0|S2", "VLO": f"{symbol}|4H|PMAX|PMAX|LO|F0|X0|S2",
        "V1H": f"{symbol}|1H|PMAX|PMAX|LS|F0|X0|S2"}
    assert P.pairs("EURUSDm") == [] and P.st_ids("EURUSDm") == set()


# ───────────────────────────── (g) words, refusals, warm, the cache, hygiene ─────────────────────────────

@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS)
def test_g_describe_every_row(symbol):
    seen = set()
    for v in P.variants(symbol):
        s = P.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.exit_words(p["exit"], p["stop"]), C.STOP_WORDS[p["stop"]],
                     C.FILTER_WORDS[p["filter"]], f"on {v.tf} bars", "Profit Maximizer", "EMA(10) of hl2",
                     "invariant I1"):
            assert part in s, (v.id, part)
        if p["stop"] == "S0":                                              # 4.5: no stop, so no word of one
            assert "out at the stop" not in s and "after a stop or a target" not in s, v.id
        assert ("always in the market" in s) is (p["rule"] == "PMAX-SAR"), v.id
        assert ("longStop" in s) is (p["exit"] == "XTL") and ("Wilder's ATR(10)" in s) is (p["stop"] == "SA"), v.id
        assert ("Status:" in s) is (p["status"] != "eligible"), v.id
        assert s not in seen, v.id
        seen.add(s)
        assert s.startswith(C.describe_row(v, P.signal_words(v)))


def test_g_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    with pytest.raises(ValueError):
        P.build(V("BTCUSDm|4H|PMAX|PMAX|LS|F0|X0|S2"), gold)                   # a BTC row on gold's context
    for bad in (M.Variant("XAUUSDm|1H|PMAX|PMAX|LS|F0|XPX|S2", GOLD, "1H", "PMAX", "PMAX"),     # XPX: 4H only
                M.Variant("XAUUSDm|4H|PMAX|PMAX-SAR|LS|F0|X0|S2", GOLD, "4H", "PMAX", "PMAX"),  # SAR has no stop
                M.Variant("XAUUSDm|4H|PMAX|PMAX|LS|D50B|XTL|S2", GOLD, "4H", "PMAX", "PMAX"),   # not a 6.5 row
                M.Variant("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2", GOLD, "1H", "PMAX", "PMAX"),      # id and tf disagree
                M.Variant("XAUUSDm|4H|AT|AT|LS|F0|X0|S2", GOLD, "4H", "AT", "AT"),               # another module's
                M.Variant("EURUSDm|4H|PMAX|PMAX|LO|F0|X0|S2", "EURUSDm", "4H", "PMAX", "PMAX")): # 6.11: V and K7
        with pytest.raises(ValueError):
            P.build(bad, gold)
    with pytest.raises(TypeError):
        P.row_of("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2")
    v = V("XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2")
    forged = M.Variant(v.id, GOLD, "4H", "PMAX", "PMAX", True, "", {**v.params, "exit": "XTL"})
    assert P.row_of(forged).params["exit"] == "X0"                               # the canonical row's settings
    tv = C.transfer_variant(V("BTCUSDm|4H|PMAX|PMAX|LS|D50|XTL|S2"), "XAGUSDm")   # 7.10, after both freezes
    got = P.row_of(tv)
    assert got.id == tv.id and got.params["from_id"] == "BTCUSDm|4H|PMAX|PMAX|LS|D50|XTL|S2"
    assert "transfer information" in P.describe(tv)
    with pytest.raises(ValueError):
        P.build(tv, gold)                                                        # not gold's row
    bad = M.Variant(tv.id, "XAGUSDm", "4H", "PMAX", "PMAX", False, "",
                    {**tv.params, "from_id": "XAUUSDm|4H|PMAX|PMAX|LS|F0|X9|S2"})
    with pytest.raises(ValueError):
        P.row_of(bad)


def test_g_warm_computes_what_build_reads(btc):
    ctx = S.Context3(btc.mk)
    vs = P.variants(BTC)
    P.warm(ctx, vs)
    before = set(ctx.cache)
    for v in vs:
        P.build(v, ctx)
    assert set(ctx.cache) == before                                              # nothing new to compute
    with pytest.raises(ValueError):
        P.warm(ctx, P.variants(GOLD)[:1])


def test_g_use_pmax_and_the_i1_assertion():
    """``use_pmax`` (reading 12) takes only port A's contract and keeps I1 (reading 21; reading 1): a label that is no
    flip, or a line on the wrong side of the average where the ATR is above 0, is refused, and the message names no
    bar, value or count. A second output on one context is refused."""
    arrays = flat(40, "4H")
    ctx = S.Context3(market(*arrays))
    out = fake_pmax(40, buy=(20,), sell=(30,))
    P.use_pmax(ctx, "4H", out)
    with pytest.raises(ValueError):
        P.use_pmax(ctx, "4H", out)                                               # one output per context and tf
    for broken in ({k: x for k, x in out.items() if k != "flip"}, {**out, "buy": out["buy"][:-1]}):
        with pytest.raises(ValueError):
            P.use_pmax(S.Context3(market(*arrays)), "4H", broken)
    bad = {k: np.array(x) for k, x in out.items()}
    bad["buy"][25] = True                                                        # a label that is not a flip
    with pytest.raises(AssertionError) as e:
        P.use_pmax(S.Context3(market(*arrays)), "4H", bad)
    assert str(e.value) == ("PMAX: invariant I1 fails (PREREG 6.5, reading 21: the labels are the direction's flips and "
                            "the line lies on the trade's side of the average); nothing more is printed (PREREG 3.4)")
    side = {k: np.array(x) for k, x in out.items()}
    side["mavg"][:], side["pmax"][:], side["atr"][:] = 100.0, 100.5, 0.04          # up (before bar 30) but above
    with pytest.raises(AssertionError):
        P.assert_i1(side)
    real = S.Context3(market(*arrays))
    P.pmax_of(real, "4H")
    with pytest.raises(ValueError):
        P.use_pmax(real, "4H", out)                                              # the port's output is there
    for fn in (P.pmax_of, P.main_signal, P.lines, P.xpx, P.hl2_of):
        with pytest.raises(ValueError):
            fn(real, "15m")


FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_pmax.py", "tests/test_tradeiq3_rules_pmax.py"])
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
