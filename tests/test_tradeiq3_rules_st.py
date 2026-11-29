"""
Supertrend's rule module (``backtesting/research/tradeiq3_rules_st.py``): the rows of PREREG 6.1 with their tokens,
statuses and counts (6.11, 6.12), the series they read (3.5), their Execs under the video's protocol (4.2) with the
exit and stop tokens of 4.5, their causality (7.5 item 2), the third opinion on the flip bars (6.1) and the claim
extras (8.2-8.4).

(a) The grid: every row of 6.1's table, written here from the plan's text, and nothing else (76 on gold and BTC; V
    and K on each claim market; none on a transfer market); ``C.check_counts`` on all six grid symbols; the ids,
    statuses, series and inputs; the reads of 3.5 per row and 6.12's split of the eligible rows (6 not examinable: the
    rows that read EMA(200) of 1D).
(b) Hand-made bars with an injected Supertrend output (port A's contract, set through the Context's cache, so every
    event, band and price is known by hand), one test per row family of 6.1, every trade checked exactly through the
    shim's ``run_exec3``: the base set (an event opens, the opposite event exits and reverses, LO, the S2 stop and
    then flat until the next event, a filter that refuses the short while the sell still exits, the 4H and 1D fills);
    the C1 extras (E200-1D and E200-4H read the last closed higher bar); the exits (XT2, XT3, XBE; XTL on U for longs
    and D for shorts, the decision bar's own band unused, a crossed level a market exit); ST-SAR (no stop, R on 2 x
    ATR(14), always in on LS); ST-PINE (the built-in's events, not the script's, and on a hand-built market where the
    two algorithms flip on different bars, spec trap 4a); SA (the script's ATR(10)); the claim-market rows V and K.
(c) The wiring with the real port on synthetic markets: port A with 6.1's inputs, the exports for the combo module
    and the other rule modules, every row's Exec against an expectation built here from the ports and 4.2 / 4.5 (not
    from ``signal_exec``), the series values (3.5's merge check) equal to what the rows read, and ``event_count``
    equal to the shim's ``events_per_year``.
(d) Causality: ``C.assert_causal`` on every rule kind and token (synthetic gold-like and BTC markets); a planted
    one-bar peek and a several-bar peek are caught.
(e) The third opinion (6.1): ``external._supertrend`` flips on the same bars as port A on synthetic bars, and its
    known differences (spec section 9) are shown on hand-built bars.
(f) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check and the signal check
    through the memory lock with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_ST=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_st.py -k real
(g) The claim extras: claim 12's episode checks on hand-made trade tables and on a synthetic evidence, claim 67's and
    7.12's pairs, 8.4's code facts checked on the port, and the event counts of claim 48; the sealed windows (3.3):
    ``event_count``, ``video_run`` and ``claim12`` refuse e0, e1, e2 and fwd while either FINALISTS.md is missing or
    does not match, and open once both match (temporary folders).
(h) Words, refusals, the warm-up, the cache; (i) no loader or scorer of studies 1-2 here (PREREG 3.3).

Synthetic markets start on 2021-03-01 or later, inside study 4's open span [2021-01-01, 2026-11-13), so the shim's
guard admits them; the sealed-window tests of (g) build theirs from the symbol's data start, and past 2026-11-13 only
after both freezes in temporary folders. No store, no Binance file and no real-market P/L. Section (f) loads the real
bars through the shim's ``load3`` and prints nothing but pass or fail (PREREG 3.4, 11 item 9).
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
from backtesting.research import external as X
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_st as STP
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_st as ST

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC = C.GOLD, C.BTC
MIN = {"1H": 60, "4H": 240, "1D": 1440}      # M1 bars per signal bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_ST"                 # the opt-in of section (f), run through heavy.sh
REAL_ENV_ALL = "TRADEIQ3_REAL_RULES"          # the rule modules' shared opt-in, also taken
HAS_PINE = ST.has_pine()
needs_pine = pytest.mark.skipif(not HAS_PINE, reason="tradeiq3_ind_st.pine_supertrend (ST-PINE's port) is not there")

ROWS = {s: {v.id: v for v in ST.variants(s)} for s in C.GRID_SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 5.4's common filter set and C1 extras, and 6.1's table, restated from the plan's text
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
      "1D": ("F0", "E200", "F1", "ADX20", "D50")}
C1 = {"1H": ("E200-4H", "E200-1D", "F2-1D"), "4H": ("E200-1D",)}


def plan_rows(symbol):
    """{id: status} of every row 6.1 (gold, BTC) or 6.11 (a claim market) gives ``symbol``."""
    rows = {}

    def add(tf, rule, side, filt, exit, stop, status):
        vid = f"{symbol}|{tf}|ST|{rule}|{side}|{filt}|{exit}|{stop}"
        assert vid not in rows
        rows[vid] = status
    if symbol in C.CLAIM_SYMBOLS:                                        # 6.11: V(ST) and K(ST) = E200
        add("4H", "ST", "LS", "F0", "X0", "S2", "claim-market information")
        add("4H", "ST", "LS", "E200", "X0", "S2", "claim-market information")
        return rows
    for tf in ("1H", "4H", "1D"):                                        # ST, the base set: 38
        for side in ("LS", "LO"):
            for f in CF[tf]:
                add(tf, "ST", side, f, "X0", "S2", "eligible")
    for tf in ("1H", "4H"):                                              # ST, the C1 extras: 8
        for side in ("LS", "LO"):
            for f in C1[tf]:
                add(tf, "ST", side, f, "X0", "S2", "eligible")
    for side in ("LS", "LO"):                                            # ST, the exits: 16
        for f in ("F0", "E200"):
            for x in ("XT2", "XT3", "XBE", "XTL"):
                add("4H", "ST", side, f, x, "S2", "eligible")
    for tf in ("1H", "4H", "1D"):
        for side in ("LS", "LO"):
            add(tf, "ST-SAR", side, "F0", "X0", "S0", "eligible")       # ST-SAR: 6
            add(tf, "ST-PINE", side, "F0", "X0", "S2", "eligible")      # ST-PINE: 6
    for side in ("LS", "LO"):
        add("4H", "ST", side, "F0", "X0", "SA", "sensitivity")          # ST with its own ATR(10) stop: 2
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_1s_table_and_nothing_else(symbol):
    vs = ST.variants(symbol)
    want = plan_rows(symbol)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == len(want) == 76                                             # 6.1's total
    assert sum(1 for s in want.values() if s == "eligible") == 74                # "74 eligible"
    assert ST.plan_counts(symbol) == ST.expected_counts(symbol) == {("ST", "eligible"): 74, ("ST", "sensitivity"): 2}
    C.check_counts("st", symbol, vs)
    assert C.expected_rows("st", symbol) == {"eligible": 74, "sensitivity": 2}
    for v in vs:
        p = v.params
        assert (v.symbol, v.family, v.script, p["module"], p["signal"]) == (symbol, "ST", "ST", "st", "st")
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
        assert p["series"] == (("ST-PINE",) if p["rule"] == "ST-PINE" else ("ST (10, 3)",))
        assert p["volume"] == "auto"
        assert C.matched_id(v) in want                                            # 7.6: every matched row is here
    ids = ST.video_ids(symbol)
    assert ids["K"] == ids["K1"] == f"{symbol}|4H|ST|ST|LS|E200|X0|S2"            # 6.1: "K = E200 (K1)"
    assert ids["V1H"] == ids["K2"] == f"{symbol}|1H|ST|ST|LS|F0|X0|S2"            # "V1H(ST) is K2"
    assert ids["V"] == f"{symbol}|4H|ST|ST|LS|F0|X0|S2" and ids["VLO"] == f"{symbol}|4H|ST|ST|LO|F0|X0|S2"
    assert set(ids.values()) <= set(want) and ST.video_variant(symbol).id == ids["V"]


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS)
def test_a_the_claim_markets_have_v_and_k(symbol):
    vs = ST.variants(symbol)
    assert {v.id: v.params["status"] for v in vs} == plan_rows(symbol)            # 6.11
    assert [v.eligible for v in vs] == [False, False]
    C.check_counts("st", symbol, vs)
    assert ST.plan_counts(symbol) == {("ST", "claim-market information"): 2}
    assert ST.video_variant(symbol).id == f"{symbol}|4H|ST|ST|LS|F0|X0|S2"
    ids = ST.video_ids(symbol)                                         # 6.11: V and K only (K1 = K)
    assert list(ids) == ["V", "K", "K1"] and set(ids.values()) == set(plan_rows(symbol))


@pytest.mark.parametrize("symbol", C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_the_transfer_markets(symbol):
    assert ST.variants(symbol) == [] and ST.plan_counts(symbol) == {} and ST.expected_counts(symbol) == {}
    with pytest.raises(ValueError):
        ST.variants("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("st", s, ST.variants(s))
        assert {(ST.FAMILY, k): n for k, n in C.expected_rows("st", s).items()} == ST.expected_counts(s)
    assert sum(len(ST.variants(s)) for s in C.GRID_SYMBOLS) == 76 + 76 + 4 * 2  # 6.12 and 6.11's 2 per market
    assert [t[7] for t in ST.TABLE] == [38, 8, 16, 2, 6, 6] and sum(t[7] for t in ST.TABLE) == 76


def test_a_the_inputs_are_6_1s_and_the_filters_supertrend():
    """6.1: ATR period 10 (Wilder: changeATR true), source hl2, multiplier 3; the same Supertrend the filters STH and
    AG-ST read (reading 5); ST-PINE: ta.supertrend(3, 10), the port's own defaults."""
    assert ST.ST_INPUTS == {"periods": 10, "src": "hl2", "multiplier": 3.0, "change_atr": True} == F3.ST_INPUTS
    assert ST.ST_INPUTS == {k: STP.DEFAULTS[k] for k in ST.ST_INPUTS}
    assert all(STP.READINGS[k] == x for k, x in (("prev_band", "final"), ("ratchet_strict", True),
                                                 ("flip_band", "previous"), ("flip_strict", True), ("trend0", 1),
                                                 ("nz_fallback", "raw")))
    assert ST.PINE_INPUTS == {"factor": 3.0, "atr_period": 10}
    if HAS_PINE:
        assert ST.PINE_INPUTS == STP.PINE_DEFAULTS and tuple(ST.PINE_KEYS) == tuple(STP.PINE_KEYS)
    assert ST.RULES == ("ST", "ST-SAR", "ST-PINE") and ST.MAIN == "ST" and ST.VIDEO_FILTER == "E200"


def test_a_the_reads_of_every_row():
    R = C.Read
    for symbol in C.GRID_SYMBOLS:
        for v in ST.variants(symbol):
            reads = C.reads_of(v)
            tf, filt = v.tf, v.params["filter"]
            assert reads[0] == R("ATR(14)", tf, "")                               # the S2 stop, S0's risk, R14
            sig = R("ST-PINE" if v.params["rule"] == "ST-PINE" else "ST (10, 3)", tf, "")
            assert reads[1] == sig
            own = () if filt == "F0" else tuple(R(k, t, "") for k, t in F3.series_of(filt, tf))
            assert reads[2:] == own                                               # XTL and SA read ST's own
            assert C.warmup(reads[0]) == 76 and C.warmup(sig) == 53               # 3.5's W
    pine, st = C.get("ST-PINE"), C.get("ST (10, 3)")
    assert pine.compute is not None and st.compute is not None                    # attached (3.5)
    assert (pine.merge, pine.exact, pine.volume, pine.w, pine.row) == (st.merge, (), False, st.w, st.row)
    assert st.merge and st.exact == () and st.w == {"1H": 53, "4H": 53, "1D": 53}


# 3.5's expected bar counts at the required windows' starts (gold e1 and e2, BTC e1); DATA.md's counts decide
BARS_AT_START = {GOLD: {"1H": 5700, "4H": 1450, "1D": 246}, BTC: {"1H": 7580, "4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_of_the_eligible_rows(symbol):
    """6.12: ST has 74 eligible rows per symbol, 68 selectable and 6 not examinable: the rows that read EMA(200) of 1D
    (461 bars, 3.5): E200 on 1D and E200-1D on 1H and 4H, both sides. Every other eligible row's reads fit the bars
    expected before the required windows."""
    late = []
    for v in ST.variants(symbol):
        if v.params["status"] != "eligible":
            continue
        if any(C.warmup(r) > BARS_AT_START[symbol][r.tf] for r in C.reads_of(v)):
            late.append(v.id)
    want = [f"{symbol}|1D|ST|ST|{s}|E200|X0|S2" for s in ("LS", "LO")]
    want += [f"{symbol}|{tf}|ST|ST|{s}|E200-1D|X0|S2" for tf in ("1H", "4H") for s in ("LS", "LO")]
    assert sorted(late) == sorted(want) and len(late) == 6


# ───────────────────────────── hand-made bars and an injected Supertrend output ─────────────────────────────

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


def rising(nbars, tf, p=100.0, step=0.0001, w=0.02):
    """M1 arrays of a market rising by ``step`` a minute (every close above every average of it)."""
    k = nbars * MIN[tf]
    c = p + step * np.arange(k)
    return [c, c + w, c - w, c.copy()]


def trend_of(n, buy, sell):
    """A Supertrend trend consistent with the events (port A's contract: the events are the trend's flips): -1 before
    a first buy, +1 before a first sell, flipping at each event."""
    ev = sorted([(b, 1) for b in buy] + [(s, -1) for s in sell])
    tr = np.full(n, -ev[0][1] if ev else 1, np.int8)
    for b, d in ev:
        tr[b:] = d
    return tr


def fake_st(n, buy=(), sell=(), up=None, dn=None, atr=0.04):
    """An output of port A's contract (``tradeiq3_ind_st.KEYS``): the given events and bands (NaN elsewhere), the
    trend they imply, the line of 6.1 (U in an up trend, D in a down one) and the script's ATR(10)."""
    tr = trend_of(n, buy, sell)
    upa = np.full(n, NAN) if up is None else np.asarray(up, np.float64)
    dna = np.full(n, NAN) if dn is None else np.asarray(dn, np.float64)
    b, s = np.zeros(n, bool), np.zeros(n, bool)
    b[list(buy)], s[list(sell)] = True, True
    return {"atr2": np.full(n, NAN), "atr": np.broadcast_to(np.asarray(atr, np.float64), (n,)).copy(), "up": upa,
            "dn": dna, "up1": np.full(n, NAN), "dn1": np.full(n, NAN), "trend": tr, "line": np.where(tr == 1, upa, dna),
            "buy": b, "sell": s, "change": b | s}


def fake_pine(n, buy=(), sell=()):
    """An output of ``pine_supertrend``'s contract (``PINE_KEYS``) with the given events."""
    tr = trend_of(n, buy, sell)
    b, s = np.zeros(n, bool), np.zeros(n, bool)
    b[list(buy)], s[list(sell)] = True, True
    return {"trend": tr, "line": np.full(n, 100.0), "buy": b, "sell": s}


def hand(arrays, tf, sp=0.02, symbol=GOLD, pine=None, **events):
    """The Context3 of the market of ``arrays`` with a fake Supertrend output injected on ``tf`` (and, given ``pine``
    (buy, sell), a fake ``ta.supertrend`` output)."""
    ctx = S.Context3(market(*arrays, sp=sp, symbol=symbol))
    n = len(ctx.bars(tf))
    ST.use_series(ctx, tf, fake_st(n, **events))
    if pine is not None:
        ST.use_series(ctx, tf, fake_pine(n, *pine), series=ST.PINE_SERIES)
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


# ───────────────────────────── (b) one test per row family of 6.1, every trade by hand ─────────────────────────────

def test_b_the_base_set_an_event_opens_the_opposite_event_exits_and_reverses():
    """ST, the base set (4.2): XAUUSDm|1H|ST|ST|LS|F0|X0|S2 on flat bars at 100 (spread 0.02): the buy of bar 20 opens
    a long at the ask (100.02) at minute 60 x 21; the sell of bar 30 closes it at the bid at minute 1860 and opens a
    short there; the buy of bar 40 closes the short at the ask and reverses; the last long closes at the window's end.
    The events alternate, so nothing is ever busy. LO: the sell only exits."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    v = V("XAUUSDm|1H|ST|ST|LS|F0|X0|S2")
    ex = ST.build(v, ctx)
    atr = np.asarray(ctx.atr("1H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events"
    assert E.bar.tolist() == [20, 30, 40] and E.side.tolist() == [1, -1, 1]
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar])                       # S2: 2 x ATR(14) from the fill
    assert np.isnan(E.target_r).all() and np.isnan(E.be_r).all() and np.isnan(E.stop_level).all()
    assert np.isnan(E.risk).all()
    assert np.flatnonzero(ex.exit_long).tolist() == [30] and np.flatnonzero(ex.exit_short).tolist() == [20, 40]
    assert ex.tighten_long is None and ex.tighten_short is None
    r = run(ctx, ex)
    end = end_of(ctx)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    assert r.counts["busy"] == 0 and r.counts["taken"] == 3
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # S2: R14 is R (4.4)
    assert r.trades.r.iloc[0] == pytest.approx(-0.02 / (2.0 * atr[20]))
    lo = ST.build(V("XAUUSDm|1H|ST|ST|LO|F0|X0|S2"), ctx)
    assert lo.exit_short is None and (lo.entries.side == 1).all()
    assert rows(run(ctx, lo)) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_after_the_s2_stop_the_next_event_is_of_the_other_side():
    """4.2 steps 3 and 6: a low far below the S2 stop (100.02 - 2 x ATR(14)) stops the long inside its M1 bar, at the
    level less one spread; the row is flat until the next event, the sell of bar 30, which opens a short (LS) and
    only exits nothing (LO: flat until the buy of bar 40)."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    stop = 100.02 - 2.0 * atr[20]
    end = end_of(ctx)
    r = run(ctx, ST.build(V("XAUUSDm|1H|ST|ST|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    lo = run(ctx, ST.build(V("XAUUSDm|1H|ST|ST|LO|F0|X0|S2"), ctx))
    assert rows(lo) == [(1, 1260, 1390, 100.02, r9(stop - 0.02), "stop"), (1, 2460, end, 100.02, 100.0, "end")]


def test_b_the_base_set_a_filter_refuses_the_short_and_the_sell_still_exits():
    """XAUUSDm|1H|ST|ST|LS|E200|X0|S2 on a rising market (the close above its EMA(200) from bar 1): the filter allows
    longs only (5.3), so the sell exits the long and opens nothing (reading 3), as the LO row does."""
    ctx = hand(rising(80, "1H"), "1H", buy=(20, 40), sell=(30,))
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = ST.build(V("XAUUSDm|1H|ST|ST|LS|E200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40] and np.flatnonzero(ex.exit_long).tolist() == [30]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    want = [(1, 1260, 1860, r9(o[1260] + 0.02), r9(o[1860]), "signal"),
            (1, 2460, end, r9(o[2460] + 0.02), r9(c[end]), "end")]
    assert rows(run(ctx, ex)) == want
    assert rows(run(ctx, ST.build(V("XAUUSDm|1H|ST|ST|LO|F0|X0|S2"), ctx))) == want


@pytest.mark.parametrize("tf", ["4H", "1D"])
def test_b_the_base_set_on_4h_and_1d_fills_at_the_open_after_the_bars_close(tf):
    m = MIN[tf]
    ctx = hand(flat(40, tf), tf, buy=(20,), sell=(30,))
    r = run(ctx, ST.build(V(f"XAUUSDm|{tf}|ST|ST|LS|F0|X0|S2"), ctx))
    assert rows(r) == [(1, 21 * m, 31 * m, 100.02, 100.0, "signal"), (-1, 31 * m, end_of(ctx), 100.0, 100.02, "end")]


def test_b_the_c1_extras_read_the_last_closed_higher_bar():
    """ST, the C1 extras (5.4, 5.3): E200-1D on a 4H row and E200-4H on a 1H row allow a long while the LAST CLOSED
    higher bar closed above its own EMA(200) (seeded with the first close, so the first higher bar sits on it and
    allows nothing). On a rising market: the 4H buy of bar 2 (closing at 12:00 on day 1, no closed 1D bar) and of bar
    9 (closing at 16:00 on day 2, it reads day 1's bar, which sits on its EMA) open nothing; the buy of bar 20 opens a
    long; the sells are refused, and the sell of bar 30 still exits the long; the buy of bar 40 opens again. A 4H bar
    reads day 2's bar from bar 11 on (it closes with it). On 1H, E200-4H refuses the buy of bar 2 (no closed 4H bar)
    and of bar 5 (4H bar 0 on its EMA) and takes the buy of bar 14. The filter is read before ATR(14) (which first
    exists on bar 13): the refused buys are not among the candidates dropped for want of an ATR."""
    ctx = hand(rising(60, "4H"), "4H", buy=(2, 9, 20, 40), sell=(5, 15, 30))
    v = V("XAUUSDm|4H|ST|ST|LS|E200-1D|X0|S2")
    ex = ST.build(v, ctx)
    assert ex.entries.bar.tolist() == [20, 40] and ex.entries.side.tolist() == [1, 1]
    assert np.flatnonzero(ex.exit_long).tolist() == [5, 15, 30] and ex.dropped["no_atr"].tolist() == []
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 21 * 240, 31 * 240, r9(o[21 * 240] + 0.02), r9(o[31 * 240]), "signal"),
                                  (1, 41 * 240, end, r9(o[41 * 240] + 0.02), r9(c[end]), "end")]
    al, ash = F3.allow(ctx, "4H", "E200-1D")
    assert not al[:11].any() and al[11:].all() and not ash.any()               # from the close of day 2's bar
    ctx1 = hand(rising(60, "1H"), "1H", buy=(2, 5, 14), sell=(3, 9, 30))
    ex1 = ST.build(V("XAUUSDm|1H|ST|ST|LS|E200-4H|X0|S2"), ctx1)
    assert ex1.entries.bar.tolist() == [14] and np.flatnonzero(ex1.exit_long).tolist() == [3, 9, 30]
    assert ex1.dropped["no_atr"].tolist() == []
    al1, _ = F3.allow(ctx1, "1H", "E200-4H")
    assert not al1[:7].any() and al1[7:].all()                                   # 4H bar 1 closes with 1H bar 7
    assert rows(run(ctx1, ex1)) == [(1, 15 * 60, 31 * 60, r9(ctx1.mk.o[15 * 60] + 0.02), r9(ctx1.mk.o[31 * 60]),
                                     "signal")]
    lo = ST.build(V("XAUUSDm|1H|ST|ST|LO|E200-1D|X0|S2"), ctx1)
    assert lo.entries.bar.tolist() == []                                          # no closed 1D bar above its EMA yet


def test_b_the_exits_xt2_and_xt3_targets_from_the_fill():
    """ST, the exits (4.5): XT2's target at 2 x the initial risk from the fill is touched by a high of 100.22 at minute
    5140; XT3's (3 x) is not, and the long runs to the sell."""
    bars = flat(60, "4H")
    bars[1][5140] = 100.22
    ctx = hand(bars, "4H", buy=(20,), sell=(40,))
    risk = 2.0 * np.asarray(ctx.atr("4H", 14))[20]
    assert 100.02 + 2 * risk < 100.22 < 100.02 + 3 * risk
    end = end_of(ctx)
    xt2 = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|XT2|S2"), ctx)
    assert (xt2.entries.target_r == 2.0).all()
    assert rows(run(ctx, xt2)) == [(1, 5040, 5140, 100.02, r9(100.02 + 2 * risk), "target"),
                                   (-1, 9840, end, 100.0, 100.02, "end")]
    xt3 = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|XT3|S2"), ctx)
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
    xbe = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|XBE|S2"), ctx)
    assert (xbe.entries.be_r == 1.0).all() and len(xbe.entries) == 2
    assert rows(run(ctx, xbe))[0] == (1, 5040, 5141, 100.02, 99.98, "gap stop")
    assert rows(run(ctx, ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2"), ctx)))[0] == (1, 5040, 9840, 100.02, 100.0,
                                                                                   "signal")


def test_b_the_exits_xtl_trails_u_for_longs_and_d_for_shorts():
    """XTL (4.5: "ST U(b) for longs and D(b) for shorts"): the decision bar's own U (bar 20: 100.5, which would exit at
    once) is not used; bar 21's U of 99.95 applies from the open of bar 22 (minute 5280) and a low of 99.9 at minute
    5530 stops the long there (99.95 less a spread). The short from the sell of bar 40 trails bar 41's D of 100.05
    from minute 10080; a high of 100.1 (ask 100.12) stops it at minute 10110. U is never a short's level, nor D a
    long's: bar 41's U of 100.04 and bar 21's D of 99.96 change nothing."""
    bars = flat(60, "4H")
    bars[2][240 * 23 + 10] = 99.9
    bars[1][240 * 42 + 30] = 100.1
    n = 60
    up, dn = np.full(n, NAN), np.full(n, NAN)
    up[20], up[21], up[41] = 100.5, 99.95, 100.04
    dn[21], dn[41] = 99.96, 100.05
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), up=up, dn=dn)
    ex = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|XTL|S2"), ctx)
    assert np.array_equal(ex.tighten_long, up, equal_nan=True) and np.array_equal(ex.tighten_short, dn,
                                                                                  equal_nan=True)
    assert ST.lines(ctx, "4H")[0] is ST.st_of(ctx, "4H")["up"] and ST.lines(ctx, "4H")[1] is ST.st_of(ctx, "4H")["dn"]
    end = end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 5040, 5530, 100.02, 99.93, "stop"), (-1, 9840, 10110, 100.0, 100.07, "stop"),
                                  (1, 12240, end, 100.02, 100.0, "end")]
    lo = ST.build(V("XAUUSDm|4H|ST|ST|LO|F0|XTL|S2"), ctx)
    assert lo.tighten_short is None and rows(run(ctx, lo))[0] == (1, 5040, 5530, 100.02, 99.93, "stop")
    e200 = ST.build(V("XAUUSDm|4H|ST|ST|LS|E200|XTL|S2"), ctx)
    assert np.array_equal(e200.tighten_long, up, equal_nan=True)


def test_b_the_exits_xtl_a_level_already_crossed_at_the_open_is_a_market_exit():
    n = 60
    up = np.full(n, NAN)
    up[23] = 100.5                                   # at or above the bid (100.0) at the open of bar 24 (minute 5760)
    ctx = hand(flat(n, "4H"), "4H", buy=(20,), sell=(40,), up=up)
    r = run(ctx, ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|XTL|S2"), ctx))
    assert rows(r)[0] == (1, 5040, 5760, 100.02, 100.0, "signal") and r.counts["tighten_exits"] == 1


def test_b_st_sar_has_no_stop_and_is_always_in_on_ls():
    """ST-SAR (6.1: "the script's own model (always in on LS; long or flat on LO)"; S0): the low of 99.5 that stops
    the S2 row does not stop it; each event reverses (LS) or exits (LO); R is measured on 2 x ATR(14) at the decision
    bar (4.4), so R14 is R."""
    bars = flat(80, "1H")
    bars[2][60 * 23 + 10] = 99.5
    ctx = hand(bars, "1H", buy=(20, 40), sell=(30,))
    atr = np.asarray(ctx.atr("1H", 14))
    sar = ST.build(V("XAUUSDm|1H|ST|ST-SAR|LS|F0|X0|S0"), ctx)
    E = sar.entries
    assert np.isnan(E.stop_dist).all() and np.isnan(E.stop_level).all()
    assert np.array_equal(E.risk, 2.0 * atr[E.bar])                            # S0's risk
    end = end_of(ctx)
    r = run(ctx, sar)
    assert rows(r) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (-1, 1860, 2460, 100.0, 100.02, "signal"),
                       (1, 2460, end, 100.02, 100.0, "end")]
    k = ctx.mk.k
    assert np.allclose(r.trades.r.to_numpy(), r.trades.pnl.to_numpy() / (k * 2.0 * atr[r.trades.bar.to_numpy()]))
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())
    assert (r.trades.reason != "stop").all()
    lo = run(ctx, ST.build(V("XAUUSDm|1H|ST|ST-SAR|LO|F0|X0|S0"), ctx))
    assert rows(lo) == [(1, 1260, 1860, 100.02, 100.0, "signal"), (1, 2460, end, 100.02, 100.0, "end")]
    s2 = run(ctx, ST.build(V("XAUUSDm|1H|ST|ST|LS|F0|X0|S2"), ctx))
    assert rows(s2)[0][5] == "stop"                                               # the S2 row is stopped


def test_b_st_pine_trades_the_builtins_events_not_the_scripts():
    """ST-PINE (6.1): its rows read ``pine_supertrend``'s events (injected here: buy 24, sell 35), the ST rows the
    script's (buy 20, sell 30)."""
    ctx = hand(flat(80, "1H"), "1H", buy=(20,), sell=(30,), pine=((24,), (35,)))
    end = end_of(ctx)
    pine = ST.build(V("XAUUSDm|1H|ST|ST-PINE|LS|F0|X0|S2"), ctx)
    assert np.flatnonzero(pine.buy).tolist() == [24] and np.flatnonzero(pine.sell).tolist() == [35]
    assert rows(run(ctx, pine)) == [(1, 1500, 2160, 100.02, 100.0, "signal"), (-1, 2160, end, 100.0, 100.02, "end")]
    assert rows(run(ctx, ST.build(V("XAUUSDm|1H|ST|ST-PINE|LO|F0|X0|S2"), ctx))) == [(1, 1500, 2160, 100.02, 100.0,
                                                                                      "signal")]
    st = rows(run(ctx, ST.build(V("XAUUSDm|1H|ST|ST|LS|F0|X0|S2"), ctx)))
    assert [t[:3] for t in st] == [(1, 1260, 1860), (-1, 1860, end)]


def trap4a_bars():
    """4H bars (o, h, l, c) on which TradingView's ta.supertrend and the script flip on different bars (spec trap 4a):
    30 flat bars at 100 (range 0.2), a rise of 1 a bar for 10 bars, 20 flat bars at 110, then a bar 30 wide that
    closes at its low (bar 60), then flat. Its close lies below that bar's own ratcheted lower band, which the
    built-in tests (a sell on bar 60), and above the previous bar's band, which the script tests (a sell on bar 61).
    The built-in starts down, so the rise is a buy for it; the script starts up and has no buy."""
    o, h, l, c = [], [], [], []
    p = 100.0

    def bar(op, hi, lo, cl):
        o.append(op)
        h.append(hi)
        l.append(lo)
        c.append(cl)
    for _ in range(30):
        bar(p, p + 0.1, p - 0.1, p)
    for _ in range(10):
        bar(p, p + 1.1, p - 0.1, p + 1.0)
        p += 1.0
    for _ in range(20):
        bar(p, p + 0.1, p - 0.1, p)
    bar(p, p + 30.0, p - 0.1, p)
    for _ in range(10):
        bar(p, p + 0.1, p - 0.1, p)
    return [np.asarray(x) for x in (o, h, l, c)]


def bars_market(o, h, l, c, tf, sp=0.02, symbol=GOLD, t0=T0):
    """A shim market whose ``tf`` bars are exactly (o, h, l, c): in bar b the M1 closes walk linearly from o[b] to
    c[b], its second minute carries the high and its third the low."""
    m = MIN[tf]
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    step = np.arange(1, m + 1) / m
    cl = o[:, None] + (c - o)[:, None] * step[None, :]
    cl[:, -1] = c
    op = np.concatenate([o[:, None], cl[:, :-1]], axis=1)
    hi, lo = np.maximum(op, cl), np.minimum(op, cl)
    hi[:, 1], lo[:, 2] = h, l
    return market(op.ravel(), hi.ravel(), lo.ravel(), cl.ravel(), sp=sp, symbol=symbol, t0=t0)


@needs_pine
def test_b_st_pine_on_a_market_where_the_two_algorithms_differ():
    """The real ports on ``trap4a_bars``: ST-PINE's rows trade the built-in's buy of bar 30 and sell of bar 60, the ST
    rows the script's single sell of bar 61 (it has no buy: it starts up). A different algorithm (6.1)."""
    o, h, l, c = trap4a_bars()
    ctx = S.Context3(bars_market(o, h, l, c, "4H"))
    b = ctx.bars("4H")
    assert np.array_equal(b.o, o) and np.array_equal(b.h, h) and np.array_equal(b.l, l) and np.array_equal(b.c, c)
    st, pine = ST.st_of(ctx, "4H"), ST.pine_of(ctx, "4H")
    assert np.flatnonzero(st["sell"]).tolist() == [61] and not st["buy"].any()
    assert np.flatnonzero(pine["buy"]).tolist() == [30] and np.flatnonzero(pine["sell"]).tolist() == [60]
    assert c[60] < st["up"][60] and c[60] >= st["up1"][60]                        # between the two levels
    rp = run(ctx, ST.build(V("XAUUSDm|4H|ST|ST-PINE|LS|F0|X0|S2"), ctx))
    rs = run(ctx, ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2"), ctx))
    assert [(t[0], t[1], t[2]) for t in rows(rp)] == [(1, 31 * 240, 61 * 240), (-1, 61 * 240, end_of(ctx))]
    assert [(t[0], t[1]) for t in rows(rs)] == [(-1, 62 * 240)]


def test_b_sa_stops_at_2_x_the_scripts_own_atr10():
    """SA (4.5: "ST ... use Wilder ATR(10)"): the stop is 2 x the script's ATR (here 0.06) from the fill. A low of
    99.92 at minute 5090 stops the S2 row (100.02 - 2 x ATR(14)) but not the SA row (100.02 - 0.12). The sell of bar
    40 has no script ATR: SA drops that candidate before the harness (4.2 step 3), so the long still exits there and
    the row is flat until the buy of bar 50."""
    bars = flat(70, "4H")
    bars[2][5090] = 99.92
    atr10 = np.full(70, 0.06)
    atr10[40] = NAN
    ctx = hand(bars, "4H", buy=(20, 50), sell=(40,), atr=atr10)
    atr = np.asarray(ctx.atr("4H", 14))
    assert 100.02 - 2 * atr[20] > 99.92 > 100.02 - 0.12
    assert ST.atr10(ctx, "4H") is ST.st_of(ctx, "4H")["atr"]
    end = end_of(ctx)
    sa = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|X0|SA"), ctx)
    assert sa.entries.bar.tolist() == [20, 50] and np.allclose(sa.entries.stop_dist, 0.12)
    assert sa.dropped["no_stop"].tolist() == [40]
    assert rows(run(ctx, sa)) == [(1, 5040, 9840, 100.02, 100.0, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    s2 = ST.build(V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2"), ctx)
    assert rows(run(ctx, s2)) == [(1, 5040, 5090, 100.02, r9(100.02 - 2 * atr[20] - 0.02), "stop"),
                                  (-1, 9840, 12240, 100.0, 100.02, "signal"), (1, 12240, end, 100.02, 100.0, "end")]
    lo = ST.build(V("XAUUSDm|4H|ST|ST|LO|F0|X0|SA"), ctx)
    assert lo.entries.bar.tolist() == [20, 50] and lo.dropped["no_stop"].tolist() == []


@pytest.mark.parametrize("symbol", ["EURUSDm", "USDJPYm"])
def test_b_the_claim_market_rows_v_and_k(symbol):
    """6.11: V(ST) trades both sides; K(ST) = E200 refuses the short on a rising market, and its sell still exits.
    FX prices: EURUSD about 1.1 (spread 0.00002), USDJPY about 110 (spread 0.008)."""
    p, sp, w, step = (1.1, 0.00002, 0.0001, 0.0000001) if symbol == "EURUSDm" else (110.0, 0.008, 0.01, 0.00001)
    ctx = hand(rising(60, "4H", p=p, step=step, w=w), "4H", sp=sp, symbol=symbol, buy=(20, 40), sell=(30,))
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    vr = run(ctx, ST.build(V(f"{symbol}|4H|ST|ST|LS|F0|X0|S2"), ctx))
    assert rows(vr) == [(1, 5040, 7440, r9(o[5040] + sp), r9(o[7440]), "signal"),
                        (-1, 7440, 9840, r9(o[7440]), r9(o[9840] + sp), "signal"),
                        (1, 9840, end, r9(o[9840] + sp), r9(c[end]), "end")]
    kr = run(ctx, ST.build(V(f"{symbol}|4H|ST|ST|LS|E200|X0|S2"), ctx))
    assert rows(kr) == [(1, 5040, 7440, r9(o[5040] + sp), r9(o[7440]), "signal"),
                        (1, 9840, end, r9(o[9840] + sp), r9(c[end]), "end")]


# ───────────────────────────── (c) the wiring with the real port ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, t0=T0):
    """A shim market of a random walk on swings of about 23, 4.3 and 0.9 days (Supertrend flips on every timeframe),
    tick counts 1-59 per M1 bar; ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC as gold is."""
    rng = np.random.default_rng(seed)
    t = int(t0) + 60 * np.arange(days * 1440, dtype=np.int64)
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
    return S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(k, float(sp)), "n": n})


@pytest.fixture(scope="module")
def gold():
    return S.Context3(walk(240, 41))


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(240, 42, symbol=BTC, sp=5.0, p0=30000.0))


def same(a, b):
    return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=np.asarray(a).dtype.kind == "f")


def port(ctx, tf, rule="ST"):
    """The port called directly with 6.1's inputs: ``st`` (its defaults are the script's) or, for ST-PINE,
    ``pine_supertrend`` with factor 3 and ATR period 10."""
    b = ctx.bars(tf)
    if rule == "ST-PINE":
        return STP.pine_supertrend(b.o, b.h, b.l, b.c, factor=3.0, atr_period=10)
    return STP.st(b.o, b.h, b.l, b.c)


@pytest.mark.parametrize("tf", C.TFS)
def test_c_the_port_with_6_1s_inputs_and_the_exports(gold, btc, tf):
    for ctx in (gold, btc):
        got = ST.st_of(ctx, tf)
        want = port(ctx, tf)
        assert tuple(got) == STP.KEYS and all(same(got[k], want[k]) for k in STP.KEYS), ctx.symbol
        assert all(not x.flags.writeable for x in got.values())
        assert ST.st_of(ctx, tf) is got                                          # cached
        buy, sell = ST.main_signal(ctx, tf)
        assert buy is got["buy"] and sell is got["sell"] and buy.sum() > 3 and sell.sum() > 3
        up, dn = ST.lines(ctx, tf)
        assert up is got["up"] and dn is got["dn"] and ST.atr10(ctx, tf) is got["atr"]
        if HAS_PINE:
            pg, pw = ST.pine_of(ctx, tf), port(ctx, tf, "ST-PINE")
            assert set(pg) == set(STP.PINE_KEYS) and all(same(pg[k], pw[k]) for k in STP.PINE_KEYS)
            assert all(not x.flags.writeable for x in pg.values()) and ST.pine_of(ctx, tf) is pg


def expected_exec(ctx, v):
    """A row's Exec as 4.2 and 4.5 define it, built here from the ports (not from ``signal_exec``): its events, the
    entries (LS both sides, LO longs; the filter's side at the decision close; ATR(14) and, for SA, the script's ATR
    positive), the stop (S2: 2 x ATR(14); SA: 2 x the script's ATR(10); S0: none, risk 2 x ATR(14)), the target and
    break-even, the exit masks (the opposite events, unfiltered) and the trailing levels (XTL: U for longs, D for
    shorts)."""
    p = v.params
    rule, tf = p["rule"], v.tf
    o = port(ctx, tf, rule)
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
    stop = {"S2": 2.0 * atr[bars], "SA": 2.0 * np.asarray(o.get("atr", np.full(n, NAN)))[bars],
            "S0": np.full(len(bars), NAN)}[p["stop"]]
    risk = 2.0 * atr[bars] if p["stop"] == "S0" else np.full(len(bars), NAN)
    tl = ts = None
    if p["exit"] == "XTL":
        tl, ts = o["up"], (o["dn"] if p["side"] == "LS" else None)
    return {"buy": buy, "sell": sell, "bar": bars, "side": side, "stop_dist": stop, "risk": risk, "exit_long": sell,
            "exit_short": buy if p["side"] == "LS" else None, "tighten_long": tl, "tighten_short": ts,
            "target_r": {"XT2": 2.0, "XT3": 3.0}.get(p["exit"], NAN), "be_r": 1.0 if p["exit"] == "XBE" else NAN}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_rows_exec_is_4_2_and_4_5_on_the_port(gold, btc, symbol):
    ctx = gold if symbol == GOLD else btc
    for v in ST.variants(symbol):
        if v.params["rule"] == "ST-PINE" and not HAS_PINE:
            continue
        ex = ST.build(v, ctx)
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
        if not (v.tf == "1D" or "E200-1D" in v.id or "F2-1D" in v.id):
            assert len(E) > 0, v.id                                               # the rows trade on these bars


def test_c_the_series_values_are_what_the_rows_read(gold, btc):
    """3.5's merge check compares ``C.series_values`` of a row's reads: for "ST (10, 3)" and "ST-PINE" they are the
    events the rows' Execs read and the direction where the line exists. Run B (from a later bar) is the port on the
    bars from there."""
    for ctx, vid in ((gold, "XAUUSDm|1H|ST|ST|LS|F0|X0|S2"), (gold, "XAUUSDm|4H|ST|ST|LS|E200|XTL|S2"),
                     (gold, "XAUUSDm|1D|ST|ST-SAR|LO|F0|X0|S0"), (btc, "BTCUSDm|4H|ST|ST|LS|F0|X0|SA"),
                     (gold, "XAUUSDm|4H|ST|ST-PINE|LS|F0|X0|S2"), (btc, "BTCUSDm|1H|ST|ST-PINE|LO|F0|X0|S2")):
        v = V(vid)
        if v.params["rule"] == "ST-PINE" and not HAS_PINE:
            continue
        ex = ST.build(v, ctx)
        got = C.series_values(ctx, C.reads_of(v)[1])
        assert set(got) == {"buy", "sell", "direction"}, vid
        assert same(got["buy"], ex.buy) and same(got["sell"], ex.sell), vid
        o = port(ctx, v.tf, v.params["rule"])
        first = 9                                                                 # ATR(10) from bar 9 (3.5)
        assert (got["direction"][:first] == 0).all() and same(got["direction"][first:], o["trend"][first:]), vid
        assert got["direction"].dtype == np.int8
    for key, rule in (("ST (10, 3)", "ST"), ("ST-PINE", "ST-PINE")):
        if rule == "ST-PINE" and not HAS_PINE:
            continue
        b = gold.bars("4H")
        k = len(b) // 3
        late = C.series_values(gold, C.Read(key, "4H", ""), start=k)
        o = (STP.pine_supertrend(b.o[k:], b.h[k:], b.l[k:], b.c[k:], factor=3.0, atr_period=10) if rule == "ST-PINE"
             else STP.st(b.o[k:], b.h[k:], b.l[k:], b.c[k:]))
        assert same(late["buy"], o["buy"]) and same(late["sell"], o["sell"]) and len(late["buy"]) == len(b) - k


def test_c_event_count_is_the_shims_events_per_year(gold, btc, monkeypatch, tmp_path):
    """``event_count`` (claim 48's ST side; reading 7) equals ``scores3``'s ``events`` and ``events_per_year`` of the
    ST rows on the same window: every ST row shares the events, before filter and side."""
    for ctx, tf in ((gold, "4H"), (btc, "1H"), (gold, "1D")):
        b = ctx.bars(tf)
        a, z = str(M.utc(int(b.t[40]))), str(M.utc(int(b.tc[-5])))
        got = ST.event_count(ctx, tf, a, z)
        for vid in (f"{ctx.symbol}|{tf}|ST|ST|LS|F0|X0|S2", f"{ctx.symbol}|{tf}|ST|ST|LO|E200|X0|S2"):
            v = V(vid)
            ex = ST.build(v, ctx)
            sc = S.scores3(S.run_exec3(ctx.mk, ex, a, z, 1.0), inputs=C.score_inputs(ex))
            assert got["events"] == sc["events"] and got["per_year"] == pytest.approx(sc["events_per_year"]), vid
            assert got["years"] == pytest.approx(sc["years"])
        assert got["events"] == got["buys"] + got["sells"] > 0 and got["first"] >= a and got["last"] <= z
    monkeypatch.setattr(S, "STUDY_DIR", tmp_path / "study4")                      # no FINALISTS.md: not frozen
    monkeypatch.setattr(S, "ROUND2_DIR", tmp_path / "round2")
    with pytest.raises(S.SealedError):
        ST.event_count(gold, "4H", "2020-01-01", "2021-03-10")                    # the guard: before 2021-01-01


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD = ("XAUUSDm|1H|ST|ST|LS|F0|X0|S2", "XAUUSDm|1H|ST|ST|LO|STH|X0|S2", "XAUUSDm|1H|ST|ST|LS|F2-4H|X0|S2",
               "XAUUSDm|1H|ST|ST|LS|E200-4H|X0|S2", "XAUUSDm|1H|ST|ST|LS|E200-1D|X0|S2",
               "XAUUSDm|1H|ST|ST|LO|F1|X0|S2", "XAUUSDm|4H|ST|ST|LS|D50|X0|S2", "XAUUSDm|4H|ST|ST|LS|ADX20|X0|S2",
               "XAUUSDm|4H|ST|ST|LS|STH|X0|S2", "XAUUSDm|4H|ST|ST|LO|E200-1D|X0|S2", "XAUUSDm|1D|ST|ST|LS|E200|X0|S2",
               "XAUUSDm|1D|ST|ST|LO|D50|X0|S2", "XAUUSDm|4H|ST|ST|LS|E200|XTL|S2", "XAUUSDm|4H|ST|ST|LO|F0|XTL|S2",
               "XAUUSDm|4H|ST|ST|LS|F0|XT2|S2", "XAUUSDm|4H|ST|ST|LO|E200|XT3|S2", "XAUUSDm|4H|ST|ST|LS|F0|XBE|S2",
               "XAUUSDm|4H|ST|ST|LS|F0|X0|SA", "XAUUSDm|1H|ST|ST-SAR|LS|F0|X0|S0", "XAUUSDm|1D|ST|ST-SAR|LO|F0|X0|S0",
               "XAUUSDm|4H|ST|ST-PINE|LS|F0|X0|S2", "XAUUSDm|1H|ST|ST-PINE|LO|F0|X0|S2")
CAUSAL_BTC = ("BTCUSDm|1H|ST|ST|LS|F0|X0|S2", "BTCUSDm|4H|ST|ST|LS|E200|XTL|S2", "BTCUSDm|4H|ST|ST|LS|STH|X0|S2",
              "BTCUSDm|1H|ST|ST|LS|E200-1D|X0|S2", "BTCUSDm|4H|ST|ST|LO|F0|X0|SA", "BTCUSDm|4H|ST|ST-SAR|LS|F0|X0|S0",
              "BTCUSDm|1D|ST|ST-PINE|LS|F0|X0|S2")


@pytest.fixture(scope="module")
def gold_like():
    return walk(120, 44, weekends=True)          # gold's sessions: Sunday stubs merge into Monday's 1D bar


def _skip_pine(vid):
    if "ST-PINE" in vid and not HAS_PINE:
        pytest.skip("ST-PINE's port (tradeiq3_ind_st.pine_supertrend) is not there")


@pytest.mark.parametrize("vid", CAUSAL_GOLD)
def test_d_every_gold_rule_kind_is_causal(gold_like, vid):
    _skip_pine(vid)
    v = V(vid)
    full = ST.build(v, S.Context3(gold_like))
    assert len(full.entries) >= (1 if v.tf == "1D" else 3), vid                  # decisions to test
    C.assert_causal(gold_like, lambda c: ST.build(v, c), samples=5)
    bars = full.entries.bar[full.entries.bar < len(full.buy) - 1]
    if len(bars):
        C.assert_causal(gold_like, lambda c: ST.build(v, c), at=bars[::3])


@pytest.mark.parametrize("vid", CAUSAL_BTC)
def test_d_every_btc_rule_kind_is_causal(btc, vid):
    _skip_pine(vid)
    mk = btc.mk
    v = V(vid)
    assert len(ST.build(v, S.Context3(mk)).entries) >= 3, vid
    C.assert_causal(mk, lambda c: ST.build(v, c), samples=5)


@pytest.mark.parametrize("k", [1, 3])
def test_d_a_planted_peek_is_caught(gold_like, k):
    """A row that trades the events of ``k`` bars later (a one-bar and a several-bar peek, 7.5) is caught by the same
    check (the cut at t removes the bars it read); the real row passes it, without values too."""
    v = V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2")

    def peek(c):
        buy, sell = ST.main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-k], ns[:-k] = buy[k:], sell[k:]
        return C.exec_of(c, v, nb, ns)
    with pytest.raises(AssertionError):
        C.assert_causal(gold_like, peek, samples=5)
    assert C.truncation_check(gold_like, peek, samples=5, values=False)
    assert C.truncation_check(gold_like, lambda c: ST.build(v, c), samples=5, values=False) == []


# ───────────────────────────── (e) the third opinion (6.1; spec section 9) ─────────────────────────────

def random_walk(n, seed, p0=1500.0, vol=2.0):
    rng = np.random.default_rng(seed)
    c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    o = np.r_[p0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    return o, h, l, c


def flips_of(trend, first):
    d = np.flatnonzero(np.diff(np.asarray(trend, np.int64)) != 0) + 1
    return d[d >= first]


def test_e_external_supertrend_flips_on_the_same_bars_as_port_a():
    """6.1: ``external._supertrend`` (the classic Supertrend FINAL10, the ladder and the silver studies used, with its
    own ``external.wilder_atr``) is the third opinion on the flip bars. On 40 random walks of 3,000 bars, and on the
    1H, 4H and 1D bars of a synthetic market, it flips on exactly the bars port A flips on, from bar 10 on. Its known
    differences (spec section 9), none of which moves a flip after the warm-up here: (1) its ATR is seeded with
    numpy's mean and updated as (v (n - 1) + x) / n, so its last bits can differ (fed port A's ATR, its trend equals
    port A's on every bar from bar 9 on); (2) it gives 0 before its ATR exists, where the script holds +1; (3) on the
    first bar with an ATR it applies neither the ratchet nor the flip test (next test); (4) it has no SMA-ATR option
    (6.1's rows use Wilder's). Any other difference would be a finding."""
    for seed in range(40):
        o, h, l, c = random_walk(3000, seed)
        a = STP.st(o, h, l, c)
        ext = X._supertrend(h, l, c, X.wilder_atr(h, l, c, 10), 3.0)
        port_flips = np.flatnonzero(a["buy"] | a["sell"])
        assert np.array_equal(port_flips[port_flips >= 10], flips_of(ext, 10)), seed
        assert (ext[:9] == 0).all() and (a["trend"][:9] == 1).all(), seed           # difference 2
        own = X._supertrend(h, l, c, a["atr"], 3.0)
        assert np.array_equal(own[9:], a["trend"][9:]), seed                      # difference 1 is the ATR's bits
    ctx = S.Context3(walk(120, 45))
    for tf in C.TFS:
        b = ctx.bars(tf)
        buy, sell = ST.main_signal(ctx, tf)
        ext = X._supertrend(b.h, b.l, b.c, X.wilder_atr(b.h, b.l, b.c, 10), 3.0)
        mine = np.flatnonzero(buy | sell)
        assert np.array_equal(mine[mine >= 10], flips_of(ext, 10)) and len(mine) > 2, tf


def test_e_the_known_difference_on_the_first_atr_bar():
    """Spec section 9, difference 3: nine calm bars, then a first ATR bar 20 wide closing at its low (a range above 6
    ATR). The script flips down on that bar (bar 9: its close is below the bar's own raw lower band, the fallback of
    l.13); ``external._supertrend`` applies no flip test there and flips one bar later. Before it, external gives 0
    where the script holds +1 (difference 2)."""
    p = 100.0
    o = np.full(15, p)
    h = np.r_[np.full(9, p + 0.5), p + 20.0, np.full(5, p + 0.5)]
    l = np.r_[np.full(9, p - 0.5), p, np.full(5, p - 0.5)]
    c = np.full(15, p)
    a = STP.st(o, h, l, c)
    ext = X._supertrend(h, l, c, X.wilder_atr(h, l, c, 10), 3.0)
    assert a["trend"].tolist() == [1] * 9 + [-1] * 6 and np.flatnonzero(a["sell"]).tolist() == [9]
    assert ext.tolist() == [0] * 9 + [1] + [-1] * 5


# ───────────────────────────── (f) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = {
    GOLD: ("XAUUSDm|1H|ST|ST|LS|F0|X0|S2", "XAUUSDm|4H|ST|ST|LS|E200|XTL|S2", "XAUUSDm|1D|ST|ST|LO|D50|X0|S2",
           "XAUUSDm|4H|ST|ST|LS|STH|X0|S2", "XAUUSDm|1H|ST|ST|LS|E200-1D|X0|S2", "XAUUSDm|4H|ST|ST|LS|F0|X0|SA",
           "XAUUSDm|4H|ST|ST|LO|F0|XBE|S2", "XAUUSDm|4H|ST|ST-SAR|LS|F0|X0|S0", "XAUUSDm|1H|ST|ST-PINE|LS|F0|X0|S2"),
    BTC: ("BTCUSDm|1H|ST|ST|LS|F0|X0|S2", "BTCUSDm|4H|ST|ST|LS|E200|XTL|S2", "BTCUSDm|1D|ST|ST|LO|D50|X0|S2",
          "BTCUSDm|4H|ST|ST|LS|STH|X0|S2", "BTCUSDm|1H|ST|ST|LS|F2-4H|X0|S2", "BTCUSDm|4H|ST|ST|LS|F0|X0|SA",
          "BTCUSDm|4H|ST|ST|LS|F0|XT2|S2", "BTCUSDm|1D|ST|ST-SAR|LO|F0|X0|S0", "BTCUSDm|4H|ST|ST-PINE|LS|F0|X0|S2"),
}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_f_real_markets_truncation_and_signal_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of each symbol, from the data start to 2026-11-13 (the shim's ``load3``; nothing at
    or after the cut): one row of every rule kind and token, at sampled bars, with ``values=False``; and the signal
    check: on 1H, 4H and 1D, the events every rule reads are the ports' own on the market's bars. It loads real bars,
    so it runs only when asked for, through the agents' lock for memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_ST=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_st.py -k real

    Without TRADEIQ3_REAL_ST=1 (or TRADEIQ3_REAL_RULES=1) it skips before the store is touched. It reports pass or
    fail only: no bar, value, count or date (PREREG 3.4, 11 item 9), and no profit or loss is computed."""
    if os.environ.get(REAL_ENV) != "1" and os.environ.get(REAL_ENV_ALL) != "1":
        pytest.skip(f"the real-market checks: run them through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        if not set(store.available_months(symbol)):
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        try:
            mk = S.load3(symbol)
        except FileNotFoundError:
            pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    failed = []
    ctx = S.Context3(mk)
    for tf in C.TFS:
        try:
            b = ctx.bars(tf)
            st = STP.st(b.o, b.h, b.l, b.c)
            ok = all(np.array_equal(ST.st_of(ctx, tf)[k], st[k], equal_nan=st[k].dtype.kind == "f") for k in STP.KEYS)
            buy, sell = ST.main_signal(ctx, tf)
            ok = ok and np.array_equal(buy, st["buy"]) and np.array_equal(sell, st["sell"])
            if HAS_PINE:
                pn = STP.pine_supertrend(b.o, b.h, b.l, b.c, factor=3.0, atr_period=10)
                pv = ST.build(V(f"{symbol}|{tf}|ST|ST-PINE|LS|F0|X0|S2"), ctx)
                ok = ok and np.array_equal(pv.buy, pn["buy"]) and np.array_equal(pv.sell, pn["sell"])
            sv = ST.build(V(f"{symbol}|{tf}|ST|ST-SAR|LS|F0|X0|S0"), ctx)
            ok = ok and np.array_equal(sv.buy, st["buy"]) and np.array_equal(sv.sell, st["sell"])
            if not ok:
                failed.append(f"the signal check on {tf}")
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"the signal check on {tf} ({type(e).__name__})")
    for vid in REAL_ROWS[symbol]:
        if "ST-PINE" in vid and not HAS_PINE:
            continue
        v = V(vid)
        try:
            if len(ST.build(v, ctx).entries) == 0:
                failed.append(f"{vid} (no decision to test)")
                continue
            C.assert_causal(mk, lambda c, v=v: ST.build(v, c), samples=2, seed=20261129, values=False)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{vid} ({type(e).__name__})")
    if failed:
        pytest.fail(f"{symbol}: failed: {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (g) the claim extras (8.2-8.4) ─────────────────────────────

def hand_trades(trades):
    """Trade rows (side, decided ISO, entry, exit, hold days, R) as the harness's trades with their decision bars, and
    those bars' close times (one bar per trade, in time order)."""
    tc = np.asarray([M.s_of(t[1]) for t in trades], np.int64)
    df = pd.DataFrame({"side": [int(t[0]) for t in trades], "bar": np.arange(len(trades)),
                       "entry": [float(t[2]) for t in trades], "exit": [float(t[3]) for t in trades],
                       "hold_h": [24.0 * float(t[4]) for t in trades], "r": [float(t[5]) for t in trades]})
    return df, tc


def test_g_episode_12a_one_long_part_by_part():
    """8.3's 12(a): a long decided on 2023-01-01 to 2023-01-15 (reading 6: [2023-01-01, 2023-01-16)), its fill within
    2% of $16,860, held within 25% of 26 days, its exit fill within 2% of $22,800, R within 7.5 of 30 (25%, wider
    than 1R)."""
    spec = ST.EPISODES["12(a)"]
    good = [(-1, "2022-12-20 08:00", 17000.0, 16800.0, 10.0, -1.0), (1, "2023-01-08 12:00", 16900.0, 22600.0, 25.0,
                                                                       28.0)]
    df, tc = hand_trades(good)
    x = ST.episode_trade(df, tc, spec, BTC)
    assert x["holds"] and x["candidates"] == 1 and all(x["best"]["parts"].values()) and x["best"]["trade"] == 1
    assert ST.episode12(df, tc, "12(a)") == x
    for i, val, part in ((2, 17300.0, "fill"), (4, 33.0, "hold"), (3, 23300.0, "exit"), (5, 22.4, "r")):
        rows_ = [list(t) for t in good]
        rows_[1][i] = val
        y = ST.episode_trade(*hand_trades([tuple(t) for t in rows_]), spec, BTC)
        assert not y["holds"] and not y["best"]["parts"][part] and sum(y["best"]["parts"].values()) == 3, part
    for decided, n in (("2023-01-16 00:00", 0), ("2023-01-15 20:00", 1), ("2023-01-01 00:00", 1),
                       ("2022-12-31 20:00", 0)):
        rows_ = [list(t) for t in good]
        rows_[1][1] = decided
        assert ST.episode_trade(*hand_trades([tuple(t) for t in rows_]), spec, BTC)["candidates"] == n, decided
    rows_ = [list(t) for t in good]
    rows_[1][0] = -1
    assert ST.episode_trade(*hand_trades([tuple(t) for t in rows_]), spec, BTC)["candidates"] == 0
    assert ST.episode_trade(df.iloc[:0], tc, spec, BTC) == {"kind": "trade", "candidates": 0, "holds": False,
                                                            "best": None}


def test_g_episode_12b_the_long_and_the_35_days_after_it():
    """8.3's 12(b): a long decided in March 2023 with R about 6.8 (+-1.7); the trades decided within the 35 days after
    it (reading 6: (d, d + 35 days]) number 6 +- 1, none with R > 0; the long and those trades sum to about 1.6R
    (+-1R)."""
    spec = ST.EPISODES["12(b)"]
    d0 = "2023-03-10 08:00"
    after = ["2023-03-12 08:00", "2023-03-15 08:00", "2023-03-20 08:00", "2023-03-28 08:00", "2023-04-05 08:00",
             "2023-04-14 08:00"]                                                  # d0 + 35 days = 2023-04-14 08:00
    rs = [-1.0, -0.8, -0.9, -1.0, -0.5, 0.0]
    good = ([(1, "2023-03-01 04:00", 1800.0, 1810.0, 1.0, 0.4), (1, d0, 1850.0, 1990.0, 30.0, 6.5)]
            + [((-1) ** k, t, 1900.0, 1900.0, 1.0, r) for k, (t, r) in enumerate(zip(after, rs))]
            + [(1, "2023-04-14 08:00:01", 1900.0, 1950.0, 1.0, 2.0)])           # one second past the 35 days
    df, tc = hand_trades(good)
    x = ST.episode_cluster(df, tc, spec, GOLD)
    assert x["holds"] and x["candidates"] == 4 and x["best"]["trade"] == 1      # the longs of 1, 10, 12 and 20 March
    assert x["best"]["after"] == 6 and x["best"]["sum_r"] == pytest.approx(6.5 - 4.2)
    assert ST.episode12(df, tc, "12(b)")["holds"]

    def with_(k, val):
        rows_ = [list(t) for t in good]
        rows_[k][5] = val
        return ST.episode_cluster(*hand_trades([tuple(t) for t in rows_]), spec, GOLD)
    assert not with_(1, 4.9)["holds"] and not with_(1, 4.9)["best"]["parts"]["r"]           # R 6.8 - 1.9
    y = with_(4, 0.3)                                                                        # one winner after it
    assert not y["holds"] and not y["best"]["parts"]["none_positive"] and y["best"]["after_positive"] == 1
    z = with_(3, -3.0)                                                                       # the sum: 6.5 - 6.4
    assert not z["holds"] and not z["best"]["parts"]["sum"] and z["best"]["parts"]["count"]
    four = [t for k, t in enumerate(good) if k not in (6, 7)]                                # 4 trades after it
    w = ST.episode_cluster(*hand_trades(four), spec, GOLD)
    assert not w["holds"] and not w["best"]["parts"]["count"] and w["best"]["after"] == 4


def test_g_episodes_12c_and_12d_count_the_month():
    """8.3's 12(c): the trades decided in June 2022 number 5 +- 1, all with R < 0, summing to about -3.7R (+-1R);
    12(d): those decided from 2021-09-01 to 2021-10-13 number 6 +- 1, at least 4 with R < 0, summing to about -2R."""
    c = ST.EPISODES["12(c)"]
    june = [(1, "2022-05-31 20:00", 0, 0, 1, 5.0), (1, "2022-06-01 00:00", 0, 0, 1, -0.5),
            (-1, "2022-06-05 00:00", 0, 0, 1, -1.0), (1, "2022-06-11 00:00", 0, 0, 1, -0.7),
            (-1, "2022-06-20 00:00", 0, 0, 1, -0.6), (1, "2022-06-30 20:00", 0, 0, 1, -0.4),
            (-1, "2022-07-01 00:00", 0, 0, 1, 9.0)]
    x = ST.episode_count(*hand_trades(june), c, BTC)
    assert x["holds"] and x["candidates"] == 5 and x["best"]["sum_r"] == pytest.approx(-3.2)
    for k, val, part in ((3, 0.2, "negative"), (2, -3.0, "sum")):
        rows_ = [list(t) for t in june]
        rows_[k][5] = val
        y = ST.episode_count(*hand_trades([tuple(t) for t in rows_]), c, BTC)
        assert not y["holds"] and not y["best"]["parts"][part], part
    y = ST.episode_count(*hand_trades(june[:3] + june[-1:]), c, BTC)
    assert not y["best"]["parts"]["count"] and y["candidates"] == 2
    d = ST.EPISODES["12(d)"]
    sept = [(1, "2021-09-02 04:00", 0, 0, 1, -1.0), (-1, "2021-09-08 04:00", 0, 0, 1, -0.6),
            (1, "2021-09-15 04:00", 0, 0, 1, 1.2), (-1, "2021-09-21 04:00", 0, 0, 1, -0.9),
            (1, "2021-09-30 04:00", 0, 0, 1, -0.8), (-1, "2021-10-13 20:00", 0, 0, 1, 0.1),
            (1, "2021-10-14 00:00", 0, 0, 1, 7.0)]
    x = ST.episode12(*hand_trades(sept), "12(d)")
    assert x["holds"] and x["candidates"] == 6 and x["best"]["negative"] == 4 and d["information"]
    rows_ = [list(t) for t in sept]
    rows_[4][5] = 0.5                                                             # 3 losers
    assert not ST.episode_count(*hand_trades([tuple(t) for t in rows_]), d, "USDJPYm")["holds"]
    with pytest.raises(ValueError):
        ST.episode12(*hand_trades(sept), "12(e)")


def test_g_the_tolerances_of_8_3():
    assert ST.r_near(36.0, 30.0) and not ST.r_near(37.6, 30.0)                   # 25% of 30 is wider than 1R
    assert ST.r_near(-2.9, -2.0) and not ST.r_near(-3.1, -2.0)                   # 1R is wider than 25% of 2
    assert not ST.r_near(NAN, 1.0)
    assert ST.price_near(17197.0, 16860.0, BTC) and not ST.price_near(17200.0, 16860.0, BTC)
    assert ST.price_near(110.95, 110.4, "USDJPYm") and not ST.price_near(111.0, 110.4, "USDJPYm")
    assert ST.hold_near(24.0 * 32.4, 26.0) and not ST.hold_near(24.0 * 32.6, 26.0)
    with pytest.raises(ValueError):
        ST.price_near(1.0, 1.0, "USTECm")


class Evidence:
    """A synthetic claims evidence, as the rule modules' extras read it: ``symbols``, ``context(symbol)``, ``windows``
    and ``span(window, symbol)`` (here the synthetic markets' own spans)."""

    def __init__(self, contexts, spans, symbols=None, windows=("cw",)):
        self._ctx, self._spans = contexts, spans
        self.symbols = list(contexts) if symbols is None else list(symbols)
        self.windows = windows

    def context(self, symbol):
        return self._ctx[symbol]

    def span(self, window, symbol):
        if (window, symbol) not in self._spans:
            raise ValueError(f"window {window} is not defined for {symbol}")
        return self._spans[(window, symbol)]


@pytest.fixture(scope="module")
def episodes():
    """Synthetic markets that hold claim 12's episode days: BTC from 2022-05-01 to 2023-02-20 (June 2022, January
    2023), gold from 2023-02-01 to 2023-05-31 (March 2023 and the 35 days after), USDJPYm from 2021-08-01 to
    2021-11-01 (September and early October 2021)."""
    ctxs = {BTC: S.Context3(walk(295, 51, symbol=BTC, sp=5.0, p0=20000.0, t0=M.s_of("2022-05-01"))),
            GOLD: S.Context3(walk(119, 52, t0=M.s_of("2023-02-01"), p0=1900.0)),
            "USDJPYm": S.Context3(walk(92, 53, symbol="USDJPYm", sp=0.008, p0=110.0, t0=M.s_of("2021-08-01")))}
    spans = {("cw", BTC): ("2022-05-15", "2023-02-20"), ("cw", GOLD): ("2023-02-15", "2023-05-31"),
             ("cw", "USDJPYm"): ("2021-08-15", "2021-11-01"),
             **{("e1", s): ("2018-11-13", "2021-01-01") for s in (BTC, GOLD, "USDJPYm")}}
    return ctxs, spans


def test_g_claim_12_runs_v_st_on_the_window_and_cannot_be_tested_outside_it(episodes):
    ctxs, spans = episodes
    ev = Evidence(ctxs, spans, windows=("cw", "e1", "e2"))
    rows_ = ST.claim12(ev)
    assert [(r["part"][:3], r["symbol"], r["window"]) for r in rows_] == [
        ("(a)", BTC, "cw"), ("(a)", BTC, "e1"), ("(a)", BTC, "e2"), ("(b)", GOLD, "cw"), ("(b)", GOLD, "e1"),
        ("(b)", GOLD, "e2"), ("(c)", BTC, "cw"), ("(c)", BTC, "e1"), ("(c)", BTC, "e2"), ("(d)", "USDJPYm", "cw"),
        ("(d)", "USDJPYm", "e1"), ("(d)", "USDJPYm", "e2")]
    for r in rows_:
        assert set(ST.CLAIM_KEYS) <= set(r) and r["claim"] == 12 and r["class"] == "E"
        assert r["rows"] == f"{r['symbol']}|4H|ST|ST|LS|F0|X0|S2"
        assert r["information"] is (r["symbol"] == "USDJPYm" or r["window"] != "cw")    # 12(d); e1 (8.1; reading 12)
        if r["window"] == "e1":
            assert r["holds"] is None and r["verdict"] == "cannot be tested here (the episode lies outside the window)"
        elif r["window"] == "e2":
            assert r["holds"] is None and r["verdict"].startswith("cannot be tested here (the window e2 is not")
        else:
            key = "12" + r["part"][:3]
            a, z = spans[("cw", r["symbol"])]
            run_ = ST.video_run(ctxs[r["symbol"]], a, z)                         # the same run as the extra's
            want = ST.episode12(run_.trades, ctxs[r["symbol"]].bars("4H").tc, key)
            assert isinstance(r["holds"], bool) and r["holds"] is want["holds"] and len(run_.trades) > 10
            assert r["candidates"] == want["candidates"] and r["verdict"] in ("holds", "does not hold")
            assert r["start"] >= a and r["end"][:10] <= z and r["note"]
            assert r["parts"] == (want["best"]["parts"] if want["best"] else {})
    assert [r["part"][:3] for r in ST.claim12(Evidence(ctxs, spans, symbols=(GOLD,)))] == ["(b)"]
    assert ST.claim12(Evidence(ctxs, spans, symbols=("EURUSDm",))) == []


def test_g_video_run_and_decision_times(episodes):
    ctxs, spans = episodes
    ctx = ctxs[GOLD]
    a, z = spans[("cw", GOLD)]
    r = ST.video_run(ctx, a, z)
    v = V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2")
    ref = S.run_exec3(ctx.mk, ST.build(v, ctx), a, z, 1.0)
    assert rows(r) == rows(ref) and r.ex.label == v.id
    dec = ST.decision_times(r.trades, ctx.bars("4H"))
    assert np.array_equal(dec, ctx.bars("4H").tc[r.trades.bar.to_numpy()])
    assert (dec > M.s_of(a)).all() and (dec < M.s_of(z)).all()
    with pytest.raises(ValueError):
        ST.decision_times(r.trades, ctx.bars("4H").tc[:3])


def test_g_the_pairs_and_the_code_facts():
    for s in C.SYMBOLS:
        p67 = ST.claim67_pairs(s)
        assert p67 == [(f"{s}|4H|ST|ST|{side}|F0|X0|S2", f"{s}|4H|ST|ST|{side}|F0|{x}|S2") for side in ("LS", "LO")
                       for x in ("XT2", "XT3")]
        pr = ST.pairs(s)
        want = [(f"{s}|{tf}|ST|ST-PINE|{side}|F0|X0|S2", f"{s}|{tf}|ST|ST|{side}|F0|X0|S2") for tf in C.TFS
                for side in ("LS", "LO")]
        assert [(a, b) for a, b, _ in pr] == want
    assert ST.claim67_pairs("EURUSDm") == [] and ST.pairs("USDJPYm") == []
    facts = ST.code_facts()
    assert len(facts) == 3 and all(f["holds"] for f in facts) and "hl2 -/+ 3 x ATR(10), Wilder" in facts[0]["code"]


def test_g_the_code_facts_hold_on_the_port():
    """8.4 (reading 11), on the port's values of synthetic walks: the bands are hl2 -/+ 3 x Wilder's ATR(10) before
    their ratchet; in an up trend the line never falls while the previous close stays strictly above it; and the
    trend turns down exactly on the closes strictly below the previous bar's final lower band (up: above the upper
    band)."""
    for seed in range(10):
        o, h, l, c = random_walk(2000, 100 + seed)
        a = STP.st(o, h, l, c)
        hl2 = (h + l) / 2.0
        raw_up, raw_dn = hl2 - 3.0 * a["atr"], hl2 + 3.0 * a["atr"]
        ok = np.isfinite(raw_up)
        assert np.all(a["up"][ok] >= raw_up[ok]) and np.all(a["dn"][ok] <= raw_dn[ok])
        tr, up = a["trend"], a["up"]
        t = np.arange(10, len(c))
        held = (tr[t] == 1) & (tr[t - 1] == 1) & (c[t - 1] > up[t - 1])
        assert np.all(up[t[held]] >= up[t[held] - 1]), seed                      # only rises in an uptrend
        down = (tr[t - 1] == 1) & (c[t] < a["up1"][t])
        upflip = (tr[t - 1] == -1) & (c[t] > a["dn1"][t])
        assert np.array_equal(a["sell"][t], down) and np.array_equal(a["buy"][t], upflip), seed
        assert np.array_equal(a["up1"][t], a["up"][t - 1])                       # the previous bar's final band


# ───────────────────────────── (g) the sealed windows (3.3) ─────────────────────────────
# PREREG 3.3: "Tests show that each sealed window ... is refused while either FINALISTS.md is missing or does not
# match, and that both open once both match. They drive ... each claim extra ... with e0, e1, e2 and the forward
# window." The extras here: ``event_count`` (claim 48's ST side), ``video_run`` (V(ST)'s run, 27(a)'s) and ``claim12``.
# Synthetic markets from the symbol's data start; past 2026-11-13 only once both (temporary) freezes match.

SEALED = {GOLD: ("e0", "e1", "e2", "fwd"), BTC: ("e0", "e1", "fwd")}              # 3.1: e2 is gold's only
STATES = ("nothing frozen", "study 4 frozen alone", "round 2 frozen alone", "round 2 edited after its hash")
# spans that hold claim 12's episodes ((a), (c) on BTC; (b) and its 35 days on gold) and reach before 2021-01-01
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
    swings of 23, 4.3 and 0.9 days (Supertrend flips on 4H)."""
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


@pytest.mark.parametrize("state", STATES)
def test_g_the_extras_refuse_every_sealed_window_before_both_freezes(folders, state):
    """While either FINALISTS.md is missing or does not match: ``event_count`` and ``video_run`` on e0, e1, e2 and fwd,
    and ``claim12`` on a span that holds its episodes but reaches before 2021-01-01, raise SealedError (the market
    holds every window's start; its end stops at 2026-11-13)."""
    set_state(folders, state)
    for symbol, windows in SEALED.items():
        ctx = long_context(symbol, S.PREFREEZE_END)
        for w in windows:
            a, z = S.window_span3(w, symbol)
            with pytest.raises(S.SealedError):
                ST.event_count(ctx, "4H", a, z)
            with pytest.raises(S.SealedError):
                ST.video_run(ctx, a, z, 1.0)
        ev = SimpleNamespace(symbols=[symbol], context=lambda s, c=ctx: c, windows=("e1",),
                             span=lambda w, s: EPISODE_SPANS[s])
        with pytest.raises(S.SealedError):
            ST.claim12(ev)


def test_g_the_extras_open_every_sealed_window_once_both_freezes_match(folders):
    freeze(folders.s4)
    freeze(folders.r2)
    assert S.both_frozen()
    for symbol, windows in SEALED.items():
        ctx = long_context(symbol, S.DATA_END[symbol])                  # data past the cut: only after both freezes
        for w in windows:
            a, z = S.window_span3(w, symbol)
            n = ST.event_count(ctx, "4H", a, z)
            assert n["bars"] > 0 and n["events"] == n["buys"] + n["sells"] and n["first"] >= a, (symbol, w)
            r = ST.video_run(ctx, a, z, 1.0)
            assert isinstance(r, S.Run3) and (r.a_s, r.z_s) == (M.s_of(a), M.s_of(z)), (symbol, w)
            assert r.ex.label == f"{symbol}|4H|ST|ST|LS|F0|X0|S2"


@pytest.mark.parametrize("frozen", (False, True))
def test_g_claim12_on_the_sealed_windows_makes_no_run(folders, monkeypatch, frozen):
    """Claim 12's episodes lie in 2022-2023, so e0, e1, e2 and fwd hold none: frozen or not, every row cannot be
    tested, is information (8.1) and makes no run (``build`` patched to fail); e2 is not BTC's window (3.1). 12(d)'s
    USDJPYm rows are ``test_g_claim_12_runs_v_st_on_the_window_and_cannot_be_tested_outside_it``'s."""
    if frozen:
        freeze(folders.s4)
        freeze(folders.r2)
    ctxs = {s: long_context(s, S.DATA_END[s] if frozen else S.PREFREEZE_END) for s in SEALED}

    def boom(*a, **k):
        raise AssertionError("claim 12 ran V(ST) on a window that holds no episode")
    monkeypatch.setattr(ST, "build", boom)
    wins = ("e0", "e1", "e2", "fwd")
    rows_ = ST.claim12(SimpleNamespace(symbols=list(SEALED), context=lambda s: ctxs[s], windows=wins))
    assert [(r["part"][:3], r["symbol"], r["window"]) for r in rows_] == [
        (p, s, w) for p, s in (("(a)", BTC), ("(b)", GOLD), ("(c)", BTC)) for w in wins]
    for r in rows_:
        why = ("the window e2 is not BTCUSDm's" if (r["symbol"], r["window"]) == (BTC, "e2")
               else "the episode lies outside the window")
        assert r["holds"] is None and r["verdict"] == f"cannot be tested here ({why})", (r["symbol"], r["window"])
        assert r["information"] is True


def test_g_claim12_grades_a_span_that_holds_its_episodes_once_both_freezes_match(folders):
    """The run path of claim 12 is guarded: a span (labelled e1) that holds the episodes and reaches before 2021-01-01
    is refused before both freezes and graded once both match."""
    ctxs = {s: long_context(s, S.PREFREEZE_END) for s in SEALED}
    ev = SimpleNamespace(symbols=list(SEALED), context=lambda s: ctxs[s], windows=("e1",),
                         span=lambda w, s: EPISODE_SPANS[s])
    with pytest.raises(S.SealedError):
        ST.claim12(ev)
    freeze(folders.s4)
    freeze(folders.r2)
    rows_ = ST.claim12(ev)
    assert [(r["part"][:3], r["symbol"]) for r in rows_] == [("(a)", BTC), ("(b)", GOLD), ("(c)", BTC)]
    for r in rows_:
        assert isinstance(r["holds"], bool) and r["verdict"] in ("holds", "does not hold") and r["information"] is True
        a, z = EPISODE_SPANS[r["symbol"]]
        assert a <= r["start"][:10] and r["end"][:10] <= z and r["candidates"] >= 1


# ───────────────────────────── (h) words, refusals, the warm-up, the cache ─────────────────────────────

@pytest.mark.parametrize("symbol", C.GRID_SYMBOLS)
def test_h_describe_every_row(symbol):
    seen = set()
    for v in ST.variants(symbol):
        s = ST.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.exit_words(p["exit"], p["stop"]), C.STOP_WORDS[p["stop"]],
                     C.FILTER_WORDS[p["filter"]], f"on {v.tf} bars", ST.SIGNAL_WORDS[p["rule"]]):
            assert part in s, (v.id, part)
        if p["stop"] == "S0":                                              # 4.5: no stop, so no word of one
            assert "out at the stop" not in s and "after a stop or a target" not in s, v.id
        rule = p["rule"]
        assert ("on LO a sell only closes the long" in s) is (rule == "ST-SAR"), v.id
        assert ("ta.supertrend" in s) is (rule == "ST-PINE") and ("KivancOzbilgic" in s) is (rule != "ST-PINE")
        assert ("the script's own model: no stop" in s) is (rule == "ST-SAR"), v.id
        assert ("U of each bar for a long and D of each bar for a short" in s) is (p["exit"] == "XTL"), v.id
        assert ("own Wilder ATR(10)" in s) is (p["stop"] == "SA"), v.id
        assert ("Status:" in s) is (p["status"] != "eligible"), v.id
        if p["status"] != "eligible":
            assert C.STATUS_WORDS[p["status"]] in s, v.id
        assert s not in seen, v.id
        seen.add(s)
        assert ST.describe(v) == ST.describe(ST.row_of(v))


def test_h_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    v = V("XAUUSDm|4H|ST|ST|LS|F0|X0|S2")
    with pytest.raises(ValueError):
        ST.build(V("BTCUSDm|4H|ST|ST|LS|F0|X0|S2"), gold)                        # a BTC row on gold's context
    for bad in (M.Variant("XAUUSDm|4H|ST|ST-PINE|LS|F0|XTL|S2", GOLD, "4H", "ST", "ST"),      # not a row of 6.1
                M.Variant("XAUUSDm|4H|ST|ST-SAR|LS|F0|X0|S2", GOLD, "4H", "ST", "ST"),        # ST-SAR is S0's
                M.Variant("XAUUSDm|1D|ST|ST|LS|F0|X0|SA", GOLD, "1D", "ST", "ST"),            # SA: 4H only
                M.Variant("XAUUSDm|4H|ST|ST|LS|F0|X0|S2", GOLD, "1H", "ST", "ST"),            # id and tf disagree
                M.Variant("EURUSDm|1H|ST|ST|LS|F0|X0|S2", "EURUSDm", "1H", "ST", "ST"),       # 6.11: V and K only
                M.Variant("XAUUSDm|4H|COMBO|ST|LS|AG-PMAX|X0|S2", GOLD, "4H", "ST", "COMBO")):  # the combo module's
        with pytest.raises(ValueError):
            ST.build(bad, gold)
    with pytest.raises(TypeError):
        ST.row_of("XAUUSDm|4H|ST|ST|LS|F0|X0|S2")
    forged = M.Variant(v.id, GOLD, "4H", "ST", "ST", True, "", {**v.params, "exit": "XTL"})
    assert ST.row_of(forged).params["exit"] == "X0"                              # the canonical row's settings
    assert ST.row_of(C.matched_variant(V("XAUUSDm|4H|ST|ST|LO|E200|XT2|S2"))).id == "XAUUSDm|4H|ST|ST|LO|F0|X0|S2"
    tv = C.transfer_variant(V("BTCUSDm|4H|ST|ST|LS|E200|XTL|S2"), "XAGUSDm")     # 7.10, after both freezes
    got = ST.row_of(tv)
    assert got.id == tv.id and got.params["from_id"] == "BTCUSDm|4H|ST|ST|LS|E200|XTL|S2"
    assert "transfer information" in ST.describe(tv)
    with pytest.raises(ValueError):
        ST.build(tv, gold)                                                       # not gold's row
    bad = M.Variant(tv.id, "XAGUSDm", "4H", "ST", "ST", False, "", {**tv.params, "from_id": "XAUUSDm|4H|ST|ST|LS|"
                                                                                           "F0|X9|S2"})
    with pytest.raises(ValueError):
        ST.row_of(bad)


def test_h_warm_computes_what_build_reads(btc):
    ctx = S.Context3(btc.mk)
    vs = [v for v in ST.variants(BTC) if HAS_PINE or v.params["rule"] != "ST-PINE"]
    ST.warm(ctx, vs)
    before = set(ctx.cache)
    for v in vs:
        ST.build(v, ctx)
    assert set(ctx.cache) == before                                              # nothing new to compute
    with pytest.raises(ValueError):
        ST.warm(ctx, ST.variants(GOLD)[:1])


def test_h_the_cache_keys_and_the_contract_checks():
    assert ST.port_params() == {"series": "ST (10, 3)", "periods": 10, "src": "hl2", "multiplier": 3.0,
                                "change_atr": True}
    assert ST.port_params(ST.PINE_SERIES) == {"series": "ST-PINE", "factor": 3.0, "atr_period": 10}
    with pytest.raises(ValueError):
        ST.port_params("PPST")
    with pytest.raises(ValueError):
        ST.st_of(None, "15m")
    ctx = S.Context3(market(*flat(40, "4H")))
    n = len(ctx.bars("4H"))
    good = fake_st(n, buy=(20,), sell=(30,))
    for bad in ({k: x for k, x in good.items() if k != "atr2"},                  # a key missing
                {**good, "up": good["up"][:-1]},                                  # not one value per bar
                {**good, "buy": np.zeros(n, bool)},                               # not the trend's flips
                {**good, "trend": np.zeros(n, np.int8)}):                         # a trend of 0
        with pytest.raises(ValueError):
            ST.use_series(S.Context3(ctx.mk), "4H", bad)
    pine = fake_pine(n, (20,), (30,))
    for bad in ({k: x for k, x in pine.items() if k != "line"}, {**pine, "sell": pine["buy"]},
                {**pine, "buy": pine["buy"].astype(int)}):
        with pytest.raises(ValueError):
            ST.use_series(S.Context3(ctx.mk), "4H", bad, series=ST.PINE_SERIES)
    ST.use_series(ctx, "4H", good)
    with pytest.raises(ValueError):
        ST.use_series(ctx, "4H", good)                                            # already computed
    assert ST.st_of(ctx, "4H")["buy"][20] and not ST.st_of(ctx, "4H")["buy"].flags.writeable


# ───────────────────────────── (i) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account", "r_stats"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_st.py", "tests/test_tradeiq3_rules_st.py"])
def test_i_no_loader_or_scorer_of_studies_1_2_is_called(path):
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
