"""
The combo rule module (``backtesting/research/tradeiq3_rules_combo.py``): our own combinations of PREREG 6.10 with
their tokens, statuses and counts (6.12), the series they read (3.5), their Execs under the video's protocol (4.2)
with the filters of 5.3 and the exits XAT and XM2 of 4.5, their causality (7.5 item 2), their words, 7.12's pairs and
claim 66 (8.2).

(a) The grid: every COMBO row of 6.10's table, written here from the plan's text, and nothing else (59 on gold and on
    BTC, none on the claim and transfer markets); ``C.check_counts`` on all six grid symbols; the ids, families,
    statuses, the signal script (7.4), the series each row reads (3.5) with their computes registered, 6.12's split
    (every eligible and VST information row examinable on the required windows) and the driver's own grid check.
(b) Hand-made bars with the inputs put in by hand (the signal, AlphaTrend's line and the M2 overlay through the
    module's cache, the filter masks through ``tradeiq3_filters``' cache), one test per row family of 6.10's table,
    every trade checked exactly through the shim's ``run_exec3``: the AG rows (also with the real AG filters on a
    rising market), the HF200 rows (also with the real HMA(200)), the XAT rows (the decision bar's level unused, a
    wrong-side level unused and counted, a used level stopping the trade, a level crossed at the open), the FS and FR
    rows, and the XM2 rows (break-even at the bid, a level below the bid, then the stop).
(c) The wiring on synthetic markets with the real ports: the inputs are the script modules' ``main_signal``,
    AlphaTrend's port A line on 2.3's volume, study 2's M2 overlay and ``tradeiq3_filters.allow``; every row's Exec
    equals an expectation built here from those (not from ``signal_exec``); every row runs and scores through the
    shim at x1.0, x1.5 and x2.0 as the driver runs it.
(d) Causality: ``C.assert_causal`` on every rule kind (gold-like and BTC markets; the FS rows with
    ``C.fs_calendar_bars`` skipped on gold, none to skip on BTC); a planted peek through the module's signal path is
    caught.
(e) The real markets (7.5 item 2: "at sampled bars of the real ones"): the truncation check through the memory lock
    with ``values=False``, pass or fail only. It runs only when asked for:
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_COMBO=1 python3 -m pytest -q \\
            tests/test_tradeiq3_rules_combo.py -k real
(f) Words for every row, refusals, transfer copies, warm; (g) 7.12's pairs and claim 66 (its pairs, its grading by
    hand, its extra run through the shim on a synthetic market, and the guard (3.3): e0, e2 and the forward window
    refused, e1 sealed until both tmp folders are frozen, then information); (h) no loader or scorer of studies 1-2
    here.

Synthetic markets start on 2021-03-01, inside study 4's open span [2021-01-01, 2026-11-13), so the shim's guard admits
them, and one on 2020-06-01, inside e1, on which (g)'s guard test executes only once both tmp folders are frozen; no
store, no Binance file and no real-market P/L. Section (e) loads the real bars through the shim's ``load3``
and prints nothing but pass or fail (PREREG 3.4, 11 item 9). A test that needs a script module that is missing (they
are written in parallel) skips, naming it.
"""

from __future__ import annotations

import ast
import hashlib
import importlib
import math
import os
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq2_rules_ha as H
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_at as AT
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_combo as CB
from backtesting.research import tradeiq3_rules_common as C

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC = C.GOLD, C.BTC
BAR = 240                                     # M1 bars per 4H bar on the continuous markets below
REAL_ENV = "TRADEIQ3_REAL_COMBO"              # the opt-in of section (e), run through heavy.sh

ROWS = {s: {v.id: v for v in CB.variants(s)} for s in C.SYMBOLS}


def V(vid):
    return ROWS[vid.split("|")[0]][vid]


def need(*keys):
    """Skip (naming them) when a script's rule module, written in parallel, is missing or lacks what COMBO reads."""
    missing = []
    for k in keys:
        try:
            mod = importlib.import_module(f"backtesting.research.tradeiq3_rules_{k}")
        except ModuleNotFoundError:
            missing.append(f"tradeiq3_rules_{k} (not written yet)")
            continue
        if not callable(getattr(mod, "main_signal", None)) or not callable(getattr(mod, "build", None)):
            missing.append(f"tradeiq3_rules_{k} (no main_signal / build yet)")
        elif k == "at" and not callable(getattr(mod, "at_line", None)):
            missing.append("tradeiq3_rules_at (no at_line yet)")
    if missing:
        pytest.skip("the COMBO rows read the script modules, written in parallel: " + ", ".join(missing))


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 1.1 and 6's main rule tokens, 6.10's table, restated from the plan's text
SCRIPTS = ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst", "at")
MAIN = {"st": "ST", "ppst": "PP", "rmi": "RMI", "ps": "SNP", "pmax": "PMAX", "smb": "SMB", "vst": "VS-T", "at": "AT"}
FAMILY = {"st": "ST", "ppst": "PPST", "rmi": "RMI", "ps": "PS", "pmax": "PMAX", "smb": "SMB", "vst": "VST",
          "at": "AT"}
SIX = ("ppst", "rmi", "ps", "pmax", "smb", "vst")                 # 1.1: "the six"
K = {"st": "E200", "ppst": "E200", "rmi": "ADX20", "ps": "E200", "pmax": "D50", "smb": "ADX20", "vst": "E200",
     "at": "E200"}                                                # each section's K (6.1-6.8)


def plan_rows(symbol):
    """{id: status} of every COMBO row 6.10's table gives ``symbol``, in the table's order."""
    rows = {}

    def add(sig, side, filt, exit, status):
        vid = f"{symbol}|4H|COMBO|{MAIN[sig]}|{side}|{filt}|{exit}|S2"
        assert vid not in rows
        rows[vid] = status
    for sig, filt in (("pmax", "AG-PPST"), ("ppst", "AG-PMAX"), ("st", "AG-PMAX"), ("pmax", "AG-ST")):
        for side in ("LS", "LO"):
            add(sig, side, filt, "X0", "eligible")                               # 8 eligible
    for sig in SCRIPTS:
        for side in ("LS", "LO"):
            add(sig, side, "HF200", "X0", "VST information" if sig == "vst" else "eligible")   # 16
    for sig in ("smb", "ps"):
        for side in ("LS", "LO"):
            add(sig, side, "F0", "XAT", "eligible")                              # 4 eligible
    for sig in SIX:
        for filt in ("FS", "FR"):
            for side in ("LS", "LO"):
                add(sig, side, filt, "X0", "not eligible")                       # 24, C7
    for sig in ("st",) + SIX:
        add(sig, "LS", "F0", "XM2", "not eligible")                              # 7, C7, LS only
    return rows


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_the_rows_are_6_10s_table_and_nothing_else(symbol):
    vs = CB.variants(symbol)
    want = plan_rows(symbol)
    assert [v.id for v in vs] == list(want)                                     # the table's order (reading 2)
    assert {v.id: v.params["status"] for v in vs} == want
    assert len(vs) == 59                                                        # 6.10's total
    counts = {s: sum(1 for x in want.values() if x == s) for s in set(want.values())}
    assert counts == {"eligible": 26, "VST information": 2, "not eligible": 31}  # "26 eligible, 2 VST info, 31 not"
    assert CB.plan_counts(symbol) == {("COMBO", "eligible"): 26, ("COMBO", "VST information"): 2,
                                      ("COMBO", "not eligible"): 31}
    assert C.expected_rows("combo", symbol) == counts
    C.check_counts("combo", symbol, vs)
    for v in vs:
        p = v.params
        sig = p["signal"]
        assert (v.symbol, v.tf, v.family, p["module"], p["rule"], p["stop"]) == (symbol, "4H", "COMBO", "combo",
                                                                                  MAIN[sig], "S2")
        assert v.script == FAMILY[sig]                                          # 7.4: counts as its signal script
        assert v.eligible is (p["status"] == "eligible") and C.tokens(v) == C.parse_id(v.id)
        assert p["series"] == (C.MAIN_SERIES[sig],) and p["volume"] == "auto"
        c7 = p["filter"] in ("FS", "FR") or p["exit"] == "XM2"
        assert p["combination"] == ("C7" if c7 else "C6" if p["exit"] == "XAT" else "C3"), v.id     # 6.10's C3-C7
        assert v.info.startswith(p["status"]) and p["combination"] in v.info
        assert M.Variant(**{k: getattr(v, k) for k in ("id", "symbol", "tf", "script", "family", "eligible",
                                                       "info", "params")}).ident()["params"]    # JSON-able
    # the examples of the plan's text
    assert f"{symbol}|4H|COMBO|PMAX|LS|AG-PPST|X0|S2" in want                     # PREREG 6's COMBO example
    assert V(f"{symbol}|4H|COMBO|VS-T|LO|HF200|X0|S2").params["status"] == "VST information"
    assert V(f"{symbol}|4H|COMBO|VS-T|LS|F0|XM2|S2").params["status"] == "not eligible"        # C7, VST's too


@pytest.mark.parametrize("symbol", C.CLAIM_SYMBOLS + C.TRANSFER_SYMBOLS)
def test_a_no_rows_on_the_claim_and_transfer_markets(symbol):
    assert CB.variants(symbol) == [] and CB.plan_counts(symbol) == {}           # 6.11: ST and the six only
    if symbol in C.CLAIM_SYMBOLS:
        C.check_counts("combo", symbol, [])
        assert C.expected_rows("combo", symbol) == {}
    with pytest.raises(ValueError):
        CB.variants("ETHUSDm")


def test_a_every_grid_symbol_passes_the_grid_check():
    for s in C.GRID_SYMBOLS:                                                     # 6.12: per module and symbol
        C.check_counts("combo", s, CB.variants(s))
    assert sum(len(CB.variants(s)) for s in C.GRID_SYMBOLS) == 59 + 59
    assert CB.GROUPS and sum(g[3] for g in CB.GROUPS) == 59


# 3.5's table: the series a COMBO row reads, with W and whether it reads volume (2.3: RMI, PS, VST and AT; the AT line)
SIGNAL_SERIES = {"st": "ST (10, 3)", "ppst": "PPST", "rmi": "RMI", "ps": "PS labels", "pmax": "PMAX", "smb": "SMB",
                 "vst": "VST", "at": "AT"}
VOLUME_SIGNALS = ("rmi", "ps", "vst", "at")
FILTER_SERIES = {"AG-PPST": ("PPST", "4H"), "AG-PMAX": ("PMAX", "4H"), "AG-ST": ("ST (10, 3)", "4H"),
                 "HF200": ("HMA(200)", "4H"), "FS": ("study 2's dashboard", "4H"), "FR": ("study 2's ribbon", "1D")}
EXIT_SERIES = {"XAT": ("AT", "4H", "auto"), "XM2": ("study 2's Heikin Ashi", "4H", "")}
W = {"ATR(14)": 76, "ST (10, 3)": 53, "PPST": 53, "RMI": 77, "PS labels": 267, "PMAX": 53, "SMB": 50, "VST": 117,
     "AT": 17, "HMA(200)": 212, "study 2's dashboard": None, "study 2's ribbon": 76, "study 2's Heikin Ashi": 7}


def test_a_the_reads_of_every_row():
    R = C.Read
    for symbol in C.SYMBOLS:
        for v in CB.variants(symbol):
            p = v.params
            sig = p["signal"]
            want = [R("ATR(14)", "4H", ""), R(SIGNAL_SERIES[sig], "4H", "auto" if sig in VOLUME_SIGNALS else "")]
            if p["filter"] != "F0":
                want.append(R(*FILTER_SERIES[p["filter"]], ""))
            if p["exit"] in EXIT_SERIES:
                want.append(R(*EXIT_SERIES[p["exit"]]))
            assert C.reads_of(v) == tuple(want), v.id
            for r in want:
                assert C.warmup(r) == W[r.key], (v.id, r)                        # 3.5's W (FS: F, from DATA.md)


def test_a_every_read_has_its_compute_once_the_script_modules_are_imported():
    """3.5's merge check runs on every series a COMBO row reads: the shared layer registers the filters', AT's,
    Heikin Ashi's and the dashboard's computes, and each script module attaches its own when imported (the driver
    imports all eight; ``script_module`` imports the one a row trades)."""
    need(*SCRIPTS)
    for k in SCRIPTS:
        CB.script_module(k)
    seen = set()
    for symbol in C.SYMBOLS:
        for v in CB.variants(symbol):
            for r in C.reads_of(v):
                spec = C.get(r.key)
                assert spec.compute is not None or spec.compute_ctx is not None, (v.id, r)
                seen.add(r)
    # and they compute on a synthetic market, one value per bar (one of each key)
    ctx = S.Context3(walk(60, 61))
    bctx = S.Context3(walk(60, 62, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=63))
    done = set()
    for r in sorted(seen):
        if (r.key, r.tf) in done or r.key == "study 2's dashboard":
            continue
        done.add((r.key, r.tf))
        for c in (ctx, bctx):
            out = C.series_values(c, r)
            assert out and all(len(x) == len(c.bars(r.tf)) for x in out.values()), r


# 3.5's expected bar counts at the required windows' starts (gold e2 and e1, BTC e1); DATA.md's counts decide
BARS_AT_START = {GOLD: {"4H": 1450, "1D": 246}, BTC: {"4H": 1900, "1D": 316}}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_a_6_12s_split_every_eligible_and_vst_information_row_is_examinable(symbol):
    """6.12's COMBO line: 26 selectable and 0 not examinable, and the 2 VST information rows examinable on every
    required window (3.5): every series they read fits the bars expected there. The C7 FS rows read the dashboard,
    whose W is its first ready bar F (gold: 2017-01-21, after e2's start); they are never selectable anyway."""
    late, fs = [], []
    for v in CB.variants(symbol):
        ws = [C.warmup(r) for r in C.reads_of(v)]
        if v.params["status"] in ("eligible", "VST information"):
            if any(w is None or w > BARS_AT_START[symbol][r.tf] for w, r in zip(ws, C.reads_of(v))):
                late.append(v.id)
        elif None in ws:
            fs.append(v.id)
    assert late == []
    assert sorted(fs) == sorted(i for i in plan_rows(symbol) if "|FS|" in i) and len(fs) == 12


def test_a_the_drivers_grid_check_takes_every_row():
    """The driver's own check of a module's rows (``tradeiq3.collect``: ids, tokens, family, status, signal script,
    the series of 3.5, and the matched Supertrend row of 7.6 in the grid) finds nothing wrong with the COMBO rows."""
    need("st")
    D = importlib.import_module("backtesting.research.tradeiq3")
    if not callable(getattr(D, "collect", None)):
        pytest.skip("the driver (written in parallel) has no collect() yet")
    pairs, problems = D.collect({"combo": CB, "st": CB.script_module("st")})
    assert problems == []
    assert [v.id for k, v in pairs if k == "combo"] == [v.id for s in C.SYMBOLS for v in CB.variants(s)]


def test_a_groups_labels_and_word_windows():
    vs = CB.variants(GOLD)
    groups = [CB.group_of(v) for v in vs]
    assert [groups.count(g) for g in ("AG", "HF200", "XAT", "FS/FR", "XM2")] == [8, 16, 4, 24, 7]
    # 7.6: "not a clean test" on e1: the AG-ST rows and (reading 10) the rows that trade ST's 4H signal
    unclean = sorted(v.id for v in vs if CB.not_clean_e1(v))
    assert unclean == sorted([f"XAUUSDm|4H|COMBO|PMAX|{s}|AG-ST|X0|S2" for s in ("LS", "LO")]
                             + [f"XAUUSDm|4H|COMBO|ST|{s}|AG-PMAX|X0|S2" for s in ("LS", "LO")]
                             + [f"XAUUSDm|4H|COMBO|ST|{s}|HF200|X0|S2" for s in ("LS", "LO")]
                             + ["XAUUSDm|4H|COMBO|ST|LS|F0|XM2|S2"])
    # 6.10 C7: words on e0 and the forward windows only
    exam = ("e1", "e2", "e0", "fwd", "fwd-1", "fwd-2")
    for v in vs:
        got = CB.word_windows(v, exam)
        assert got == (("e0", "fwd", "fwd-1", "fwd-2") if v.params["combination"] == "C7" else exam), v.id


# ───────────────────────────── hand-made bars (b) ─────────────────────────────

def market(o, h, l, c, sp=0.02, symbol=GOLD, n=None, klines=None, t=None):
    """A shim market (``TMarket3``) of M1 bars; by default continuous from T0, so that 4H bar b holds minutes 240 b ..
    240 (b + 1) - 1 and a decision at its close fills at minute 240 (b + 1); ``t``: the bars' own open times (a
    market with weekends). ``klines`` (BTC): synthetic Binance 1h volumes, set as ``set_klines3`` sets them."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    k = len(o)
    tt = T0 + 60 * np.arange(k, dtype=np.int64) if t is None else np.asarray(t, np.int64)
    mk = S.TMarket3(symbol, {"t": tt, "o": o, "h": h, "l": l, "c": c,
                             "spread_mean": np.full(k, float(sp)), "n": np.ones(k) if n is None else np.asarray(n)})
    if klines is not None:
        hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange(len(klines), dtype=np.int64)
        mk._binance = {"t": hours, "volume": np.asarray(klines, np.float64), "off_hour": np.zeros(len(hours), bool)}
        mk.klines = {"root": "synthetic", "last_day": "2022-12-31"}
    return mk


def flat(nbars, p=100.0, w=0.02):
    """M1 arrays of ``nbars`` 4H bars at one price: open = close = p, high p + w, low p - w (ATR(14) = 2w from bar 13,
    so S2 = 4w = 0.08, never reached by these bars)."""
    k = nbars * BAR
    o = np.full(k, p)
    return [o, o + w, o - w, o.copy()]


def rising(nbars, p=100.0, d=0.0001, w=0.02):
    """M1 arrays of ``nbars`` 4H bars rising by ``d`` a minute (open the previous close): every 4H close is 240 d
    above the last, its high and low strictly rising (no pivot), ATR(14) 240 d + 2w."""
    k = nbars * BAR
    o = p + d * np.arange(k)
    c = o + d
    return [o, c + w, o - w, c]


def hand(arrays, **kw):
    return S.Context3(market(*arrays, **kw))


def mask(n, bars=()):
    m = np.zeros(n, bool)
    m[list(bars)] = True
    return m


def inject_filter(ctx, name, al, ash, tf="4H"):
    """Put hand-made masks of filter ``name`` in ``tradeiq3_filters``' cache (its docstring: each pair under
    ("filter3", tf, {"name": name})); ``tradeiq3_filters.allow`` then returns them."""
    pair = (np.array(al, bool), np.array(ash, bool))
    for a in pair:
        a.setflags(write=False)
    assert ctx.get("filter3", tf, {"name": name}, lambda: pair) is pair
    assert F3.allow(ctx, tf, name) is pair
    return pair


def run(ctx, ex, cost=1.0):
    mk = ctx.mk
    return S.run_exec3(mk, ex, int(mk.t[0]), int(mk.t[-1]) + 60, cost)


def rows(r):
    tr = r.trades
    return [(int(a), int(b), int(c), round(float(d), 9), round(float(e), 9), str(f))
            for a, b, c, d, e, f in zip(tr.side, tr.entry_ix, tr.exit_ix, tr.entry, tr.exit, tr.reason)]


def end_of(ctx):
    return len(ctx.mk.t) - 1                       # a position still open at the end closes at the last M1 close


# ───────────────────────────── (b) one test per row family of 6.10, every trade by hand ─────────────────────────────

def test_b_the_ag_rows_trade_their_scripts_signal_under_the_second_trend_line():
    """C3's AG rows (6.10, 5.3): XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2 on flat 4H bars at 100 (spread 0.02): PMax's
    BUY at bar 20 opens a long at the ask (100.02) at minute 240 x 21; its BUY at 25 is busy (reading 2); its SELL at
    30 closes the long at the bid (minute 240 x 31) and, AG-PPST allowing a short there, opens one; the BUY at 40 is
    refused by AG-PPST but still closes the short (reading 3). LO: the sell only exits. Each AG row reads its own
    signal script and its own filter."""
    ctx = hand(flat(60))
    n = len(ctx.bars("4H"))
    assert n == 60
    CB.use_signal(ctx, "pmax", mask(n, (20, 25, 40)), mask(n, (30,)))
    inject_filter(ctx, "AG-PPST", ~mask(n, (40,)), mask(n, (30,)))
    v = V("XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2")
    ex = CB.build(v, ctx)
    atr = np.asarray(ctx.atr("4H", 14))
    E = ex.entries
    assert isinstance(ex, C.SignalExec) and ex.label == v.id and ex.kind == "events" and ex.tf == "4H"
    assert E.bar.tolist() == [20, 25, 30] and E.side.tolist() == [1, 1, -1]
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar]) and np.allclose(E.stop_dist, 0.08)    # S2 (4.2 step 3)
    assert np.isnan(E.target_r).all() and np.isnan(E.be_r).all()               # X0: no target
    assert np.flatnonzero(ex.exit_long).tolist() == [30] and np.flatnonzero(ex.exit_short).tolist() == [20, 25, 40]
    assert ex.tighten_long is None and ex.tighten_short is None
    r = run(ctx, ex)
    assert rows(r) == [(1, 5040, 7440, 100.02, 100.0, "signal"), (-1, 7440, 9840, 100.0, 100.02, "signal")]
    assert r.counts["busy"] == 1 and r.counts["taken"] == 2
    assert np.array_equal(r.trades.r14.to_numpy(), r.trades.r.to_numpy())    # S2: R14 is R (4.4)
    lo = CB.build(V("XAUUSDm|4H|COMBO|PMAX|LO|AG-PPST|X0|S2"), ctx)
    assert lo.entries.bar.tolist() == [20, 25] and lo.exit_short is None
    assert rows(run(ctx, lo)) == [(1, 5040, 7440, 100.02, 100.0, "signal")]
    # every AG row reads its own script and its own filter
    CB.use_signal(ctx, "ppst", mask(n, (21,)), mask(n, (31,)))
    CB.use_signal(ctx, "st", mask(n, (22,)), mask(n, (32,)))
    inject_filter(ctx, "AG-PMAX", np.ones(n, bool), np.ones(n, bool))
    inject_filter(ctx, "AG-ST", np.zeros(n, bool), np.zeros(n, bool))
    got = {vid: CB.build(V(vid), ctx).entries.bar.tolist() for vid in (
        "XAUUSDm|4H|COMBO|PP|LS|AG-PMAX|X0|S2", "XAUUSDm|4H|COMBO|ST|LS|AG-PMAX|X0|S2",
        "XAUUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2", "XAUUSDm|4H|COMBO|PP|LO|AG-PMAX|X0|S2")}
    assert got == {"XAUUSDm|4H|COMBO|PP|LS|AG-PMAX|X0|S2": [21, 31], "XAUUSDm|4H|COMBO|ST|LS|AG-PMAX|X0|S2": [22, 32],
                   "XAUUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2": [], "XAUUSDm|4H|COMBO|PP|LO|AG-PMAX|X0|S2": [21]}
    st = CB.build(V("XAUUSDm|4H|COMBO|ST|LS|AG-PMAX|X0|S2"), ctx)
    assert rows(run(ctx, st)) == [(1, 5520, 7920, 100.02, 100.0, "signal"), (-1, 7920, end_of(ctx), 100.0, 100.02,
                                                                             "end")]
    ag_st = CB.build(V("XAUUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2"), ctx)
    assert np.flatnonzero(ag_st.exit_long).tolist() == [30] and rows(run(ctx, ag_st)) == []


def test_b_the_ag_rows_with_the_real_filters_on_a_rising_market():
    """5.3's AG filters as ``tradeiq3_filters`` computes them, on 4H bars rising every minute: Supertrend's and PMax's
    direction is +1 wherever their line exists (from bar 9), so AG-ST and AG-PMAX allow longs only; the highs and lows
    rise strictly, so no pivot ever confirms, PPST's line never exists and AG-PPST allows no side (5.2: a value that
    does not exist allows neither). PMax's BUY at 20, SELL at 30, BUY at 40: with AG-ST two longs, the sell only
    exits; with AG-PPST nothing."""
    from backtesting.research import tradeiq3_ind_st as STP
    ctx = hand(rising(60))
    b = ctx.bars("4H")
    n = len(b)
    line = STP.st(b.o, b.h, b.l, b.c)["line"]
    for name in ("AG-ST", "AG-PMAX"):
        al, ash = F3.allow(ctx, "4H", name)
        assert np.array_equal(al, np.isfinite(line)) and al[9:].all() and not ash.any(), name
    al, ash = F3.allow(ctx, "4H", "AG-PPST")
    assert not al.any() and not ash.any()
    CB.use_signal(ctx, "pmax", mask(n, (20, 40)), mask(n, (30,)))
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    ex = CB.build(V("XAUUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [20, 40]
    assert rows(run(ctx, ex)) == [(1, 5040, 7440, round(o[5040] + 0.02, 9), round(o[7440], 9), "signal"),
                                  (1, 9840, end, round(o[9840] + 0.02, 9), round(c[end], 9), "end")]
    none = CB.build(V("XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2"), ctx)
    assert none.entries.bar.tolist() == [] and rows(run(ctx, none)) == []


def test_b_the_hf200_rows_every_script_under_the_hull_average():
    """C3's HF200 rows (6.10, 5.3): every script's signal with HF200's masks (put in by hand: longs from bar 25,
    shorts from bar 38). Script i of 1.1's order has a BUY at 20 + i and a SELL at 35 + i: each row's candidates are
    its own script's events that the filter allows, LO without the shorts; VST's two rows are VST information. SMB's
    LS row: the long from 25 fills at minute 240 x 26, the SELL at 40 closes it and reverses (40 >= 38)."""
    ctx = hand(flat(60))
    n = len(ctx.bars("4H"))
    idx = np.arange(n)
    inject_filter(ctx, "HF200", idx >= 25, idx >= 38)
    for i, k in enumerate(SCRIPTS):
        CB.use_signal(ctx, k, mask(n, (20 + i,)), mask(n, (35 + i,)))
    for i, k in enumerate(SCRIPTS):
        ls = CB.build(V(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|HF200|X0|S2"), ctx)
        want = [b for b in (20 + i,) if b >= 25] + [s for s in (35 + i,) if s >= 38]
        assert ls.entries.bar.tolist() == want, k
        assert ls.entries.side.tolist() == [1 if b == 20 + i else -1 for b in want], k
        lo = CB.build(V(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LO|HF200|X0|S2"), ctx)
        assert lo.entries.bar.tolist() == [b for b in (20 + i,) if b >= 25], k
        assert np.flatnonzero(ls.exit_long).tolist() == [35 + i] and np.flatnonzero(ls.exit_short).tolist() == [20 + i]
    end = end_of(ctx)
    assert rows(run(ctx, CB.build(V("XAUUSDm|4H|COMBO|SMB|LS|HF200|X0|S2"), ctx))) == [
        (1, 6240, 9840, 100.02, 100.0, "signal"), (-1, 9840, end, 100.0, 100.02, "end")]
    assert rows(run(ctx, CB.build(V("XAUUSDm|4H|COMBO|SMB|LO|HF200|X0|S2"), ctx))) == [
        (1, 6240, 9840, 100.02, 100.0, "signal")]
    assert rows(run(ctx, CB.build(V("XAUUSDm|4H|COMBO|SNP|LS|HF200|X0|S2"), ctx))) == [
        (-1, 9360, end, 100.0, 100.02, "end")]
    assert rows(run(ctx, CB.build(V("XAUUSDm|4H|COMBO|ST|LS|HF200|X0|S2"), ctx))) == []
    assert V("XAUUSDm|4H|COMBO|VS-T|LS|HF200|X0|S2").params["status"] == "VST information"


def test_b_the_hf200_rows_with_the_real_hull_average_on_a_rising_market():
    """HF200 as ``tradeiq3_filters`` computes it (study 1's ``tradeiq_ind.hma(close, 200)``): on a series rising by b
    a bar the Hull average lags the close by exactly 4b, so it allows longs once it exists (bar 212: WMA(200) from bar
    199, then WMA(14); 3.5) and never a short. Supertrend's BUY at 100 is refused (no average yet), its SELL at 230
    finds no long to close and no short allowed, its BUY at 250 opens the long."""
    from backtesting.research import tradeiq_ind as I
    ctx = hand(rising(300))
    b = ctx.bars("4H")
    n = len(b)
    hma = I.hma(b.c, 200)
    al, ash = F3.allow(ctx, "4H", "HF200")
    assert np.flatnonzero(al)[0] == 212 and al[212:].all() and not ash.any()
    assert np.allclose((b.c - hma)[212:], 4 * 0.024)                           # 4b, b = 240 x 0.0001
    CB.use_signal(ctx, "st", mask(n, (100, 250)), mask(n, (230,)))
    ex = CB.build(V("XAUUSDm|4H|COMBO|ST|LS|HF200|X0|S2"), ctx)
    assert ex.entries.bar.tolist() == [250]
    o, c, end = ctx.mk.o, ctx.mk.c, end_of(ctx)
    assert rows(run(ctx, ex)) == [(1, 60240, end, round(o[60240] + 0.02, 9), round(c[end], 9), "end")]


def test_b_the_xat_rows_trail_alphatrends_line_from_the_bar_after_the_decision():
    """C6's XAT rows (4.5): SMB's entries trailed by a hand-made AlphaTrend line on flat bars (every 4H close 100).
    The long from SMB's BUY at 20: bar 20's own level (99.5) is never used; bar 21's (100.5) lies at or above its
    close, so it is not used and is counted; bar 22's (99.95) tightens the stop from the open of bar 23, and a low of
    99.9 at minute 5770 stops the long there (99.95 less a spread). The short from the SELL at 30: bar 31's level
    (99.0) lies at or below its close, not used; bar 32's (100.05) tightens from minute 7920, and a high of 100.1 (ask
    100.12) at minute 8190 stops it at 100.07. The long from the BUY at 50 meets a wrong-side level at 51 and runs to
    the end. wrong_side_bars: 3 (4.6)."""
    bars = flat(70)
    bars[2][BAR * 24 + 10] = 99.9
    bars[1][BAR * 34 + 30] = 100.1
    ctx = hand(bars)
    n = len(ctx.bars("4H"))
    CB.use_signal(ctx, "smb", mask(n, (20, 50)), mask(n, (30,)))
    line = np.full(n, NAN)
    line[[20, 21, 22, 31, 32, 51]] = [99.5, 100.5, 99.95, 99.0, 100.05, 100.5]
    CB.use_at_line(ctx, line)
    v = V("XAUUSDm|4H|COMBO|SMB|LS|F0|XAT|S2")
    ex = CB.build(v, ctx)
    c = ctx.bars("4H").c
    assert np.allclose(c, 100.0)
    with np.errstate(invalid="ignore"):
        assert np.array_equal(ex.tighten_long, np.where(line < c, line, NAN), equal_nan=True)
        assert np.array_equal(ex.tighten_short, np.where(line > c, line, NAN), equal_nan=True)
        assert np.array_equal(ex.wrong_side_long, np.isfinite(line) & ~(line < c))
        assert np.array_equal(ex.wrong_side_short, np.isfinite(line) & ~(line > c))
    assert ex.tighten_be is None and np.flatnonzero(ex.exit_long).tolist() == [30]
    r = run(ctx, ex)
    end = end_of(ctx)
    assert rows(r) == [(1, 5040, 5770, 100.02, 99.93, "stop"), (-1, 7440, 8190, 100.0, 100.07, "stop"),
                       (1, 12240, end, 100.02, 100.0, "end")]
    assert C.wrong_side_bars(r, ex, ctx.bars("4H")) == 3
    assert S.scores3(r, inputs=C.score_inputs(ex))["wrong_side_bars"] == 3
    x0 = CB.build(V("XAUUSDm|4H|COMBO|SMB|LO|F0|XAT|S2"), ctx)                 # LO: no short level, no short
    assert x0.tighten_short is None and x0.wrong_side_short is None
    assert rows(run(ctx, x0)) == [(1, 5040, 5770, 100.02, 99.93, "stop"), (1, 12240, end, 100.02, 100.0, "end")]


def test_b_the_xat_rows_a_used_level_crossed_at_the_open_is_a_market_exit():
    """XAT (4.5, 4.1): PS's long from bar 20; bar 22 closes at 100 with AlphaTrend's line at 99.95 below it (used),
    but bar 23 opens at 99.945 (above the S2 stop, 99.94): the level is at or above the bid at that open, so the
    long exits there, a market exit with no extra spread, counted in ``tighten_exits``. PS's LO row."""
    bars = flat(60)
    j = BAR * 23
    bars[0][j], bars[1][j], bars[2][j], bars[3][j] = 99.945, 99.95, 99.943, 99.945
    ctx = hand(bars)
    n = len(ctx.bars("4H"))
    CB.use_signal(ctx, "ps", mask(n, (20,)), mask(n, (30,)))
    line = np.full(n, NAN)
    line[22] = 99.95
    CB.use_at_line(ctx, line)
    r = run(ctx, CB.build(V("XAUUSDm|4H|COMBO|SNP|LO|F0|XAT|S2"), ctx))
    assert rows(r) == [(1, 5040, j, 100.02, 99.945, "signal")] and r.counts["tighten_exits"] == 1


def test_b_the_fs_and_fr_rows_gate_the_entries_and_never_the_exits():
    """C7's FS and FR rows (6.10, 5.3, 5.5) with hand-made masks: RMI's BUY at 20 and 40, SELL at 30. FS allows longs
    but at 40 and a short at 30: the long, the reversal at 30, and the short closed by the refused BUY at 40. FR allows
    shorts only: the short from 30 closed at 40. Each FS / FR row reads its own script."""
    ctx = hand(flat(60))
    n = len(ctx.bars("4H"))
    CB.use_signal(ctx, "rmi", mask(n, (20, 40)), mask(n, (30,)))
    inject_filter(ctx, "FS", ~mask(n, (40,)), mask(n, (30,)))
    inject_filter(ctx, "FR", np.zeros(n, bool), np.ones(n, bool))
    got = {f"{s}|{f}": rows(run(ctx, CB.build(V(f"XAUUSDm|4H|COMBO|RMI|{s}|{f}|X0|S2"), ctx)))
           for s in ("LS", "LO") for f in ("FS", "FR")}
    assert got == {"LS|FS": [(1, 5040, 7440, 100.02, 100.0, "signal"), (-1, 7440, 9840, 100.0, 100.02, "signal")],
                   "LO|FS": [(1, 5040, 7440, 100.02, 100.0, "signal")],
                   "LS|FR": [(-1, 7440, 9840, 100.0, 100.02, "signal")], "LO|FR": []}
    for j, k in enumerate(("ppst", "ps", "pmax", "smb", "vst")):
        CB.use_signal(ctx, k, mask(n, (22 + j,)), mask(n, (32 + j,)))
        fs = CB.build(V(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|FS|X0|S2"), ctx)
        fr = CB.build(V(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|FR|X0|S2"), ctx)
        assert fs.entries.bar.tolist() == [22 + j] and fr.entries.bar.tolist() == [32 + j], k
        assert np.flatnonzero(fr.exit_long).tolist() == [32 + j], k
        assert V(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LO|FR|X0|S2").params["status"] == "not eligible"


def test_b_the_xm2_rows_move_the_stop_by_study_2s_overlay():
    """C7's XM2 rows (4.5): a hand-made M2 overlay. Flat bars, Supertrend's BUY at 20 and 40, SELL at 30: the overlay
    at bar 23 (a bullish INDECISION after STRONG candles: the bar's low 99.98, with break-even) raises the long's stop
    to the tighter of 99.98 and the fill (100.02), at or above the bid (100.0) at the next open: a market exit there.
    The short from 30 meets the bearish overlay at 33 (its high 100.02, break-even 100.0), at or below the ask
    (100.02): out at the open of bar 34. The long from 40 runs to the end."""
    ctx = hand(flat(60))
    n = len(ctx.bars("4H"))
    CB.use_signal(ctx, "st", mask(n, (20, 40)), mask(n, (30,)))
    tl, ts = np.full(n, NAN), np.full(n, NAN)
    tl[23], ts[33] = 99.98, 100.02
    CB.use_m2(ctx, tl, ts, mask(n, (23, 33)))
    ex = CB.build(V("XAUUSDm|4H|COMBO|ST|LS|F0|XM2|S2"), ctx)
    assert np.array_equal(ex.tighten_long, tl, equal_nan=True) and np.array_equal(ex.tighten_short, ts,
                                                                                  equal_nan=True)
    assert np.flatnonzero(ex.tighten_be).tolist() == [23, 33]
    r = run(ctx, ex)
    assert rows(r) == [(1, 5040, 5760, 100.02, 100.0, "signal"), (-1, 7440, 8160, 100.0, 100.02, "signal"),
                       (1, 9840, end_of(ctx), 100.02, 100.0, "end")]
    assert r.counts["tighten_exits"] == 2


def test_b_the_xm2_rows_a_level_below_the_bid_becomes_the_stop():
    """XM2 when price has moved on (4.5, 4.1): VST's long fills at 100.02; from bar 22 the bars trade at 100.5; the
    overlay at bar 23 (its level 100.3, with break-even) gives the tighter of 100.3 and the fill, 100.3, below the bid
    at the next open, so the stop moves there, and a low of 100.2 at minute 6245 stops the long at 100.3 less a
    spread. The SELL at 40 opens a short at 100.5 that runs to the end."""
    o, h, l, c = flat(60)
    up = slice(BAR * 22, None)
    o[up], h[up], l[up], c[up] = 100.5, 100.52, 100.48, 100.5
    l[6245] = 100.2
    ctx = hand([o, h, l, c])
    n = len(ctx.bars("4H"))
    CB.use_signal(ctx, "vst", mask(n, (20,)), mask(n, (40,)))
    tl = np.full(n, NAN)
    tl[23] = 100.3
    CB.use_m2(ctx, tl, np.full(n, NAN), mask(n, (23,)))
    r = run(ctx, CB.build(V("XAUUSDm|4H|COMBO|VS-T|LS|F0|XM2|S2"), ctx))
    assert rows(r) == [(1, 5040, 6245, 100.02, 100.28, "stop"), (-1, 9840, end_of(ctx), 100.5, 100.52, "end")]
    assert r.counts["tighten_rows"] >= 1 and r.counts["tighten_exits"] == 0


# ───────────────────────────── (c) the wiring with the real ports ─────────────────────────────

def walk(days, seed, symbol=GOLD, sp=0.2, p0=2000.0, weekends=False, klines_seed=None, start=T0):
    """A shim market of a random walk on swings of about 23, 4.3 and 0.9 days (the trend lines flip, AlphaTrend
    changes mode), tick counts 1-59 per M1 bar, from ``start`` (default T0); ``weekends``: shut from Friday 21:00 to
    Sunday 23:00 UTC as gold is; ``klines_seed`` (BTC): synthetic Binance 1h volumes, lognormal, a few hours without a
    kline."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * np.arange(days * 1440, dtype=np.int64)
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
    return S.Context3(walk(160, 71, weekends=True))


@pytest.fixture(scope="module")
def btc():
    return S.Context3(walk(160, 72, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=73))


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.shape == b.shape and np.array_equal(a, b, equal_nan=a.dtype.kind == "f")


def test_c_the_inputs_are_the_script_modules_the_at_port_study_2s_overlay_and_the_filters(gold, btc):
    need(*SCRIPTS)
    for ctx in (gold, btc):
        b = ctx.bars("4H")
        for k in SCRIPTS:
            buy, sell = CB.signal_of(ctx, k)
            mb, ms = CB.script_module(k).main_signal(ctx, "4H")
            assert same(buy, mb) and same(sell, ms) and not buy.flags.writeable and not sell.flags.writeable, k
            assert buy.dtype == bool and not (buy & sell).any(), k
        # XAT: port A's line on 2.3's volume (gold tick volume; BTC the Binance volume Context3 serves), by hand here
        vol = np.asarray(b.vol, np.float64) if ctx.symbol == GOLD else np.asarray(ctx.volume("4H"), np.float64)
        assert same(CB.at_line_of(ctx), AT.at(b.o, b.h, b.l, b.c, vol)["at"])
        if ctx.symbol == BTC:
            assert not same(vol, b.vol)                                          # BTC: Binance, not tick volume
        ov = H.overlay_arrays(ctx, "4H", "M2")
        m2 = CB.m2_of(ctx)
        assert all(same(m2[x], ov[x]) for x in ("tighten_long", "tighten_short", "tighten_be"))
        assert np.isfinite(m2["tighten_long"]).any() and np.isfinite(m2["tighten_short"]).any()
        with pytest.raises(ValueError):
            CB.use_signal(ctx, "st", np.zeros(len(b), bool), np.zeros(len(b), bool))   # computed already
        with pytest.raises(ValueError):
            CB.signal_of(ctx, "hull")                                            # 6.9: not tested


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_rows_exec_is_its_scripts_events_under_its_filter_and_exit(symbol, gold, btc):
    """Every COMBO row's Exec against an expectation built here (4.2, 4.5, 5.5): the candidates are the script
    module's events, longs where the filter allows them and, on LS rows, shorts; the stop 2 x ATR(14); the exits the
    opposite events, unfiltered; XAT's levels AlphaTrend's port A line where it lies strictly on the trade's side of
    its bar's close; XM2 study 2's overlay."""
    need(*SCRIPTS)
    ctx = gold if symbol == GOLD else btc
    b = ctx.bars("4H")
    n = len(b)
    atr = np.asarray(ctx.atr("4H", 14))
    vol = np.asarray(b.vol, np.float64) if symbol == GOLD else np.asarray(ctx.volume("4H"), np.float64)
    at = AT.at(b.o, b.h, b.l, b.c, vol)["at"]
    ov = H.overlay_arrays(ctx, "4H", "M2")
    entered = 0
    for v in CB.variants(symbol):
        p = v.params
        buy, sell = CB.script_module(p["signal"]).main_signal(ctx, "4H")
        buy, sell = np.asarray(buy, bool), np.asarray(sell, bool)
        al, ash = (np.ones(n, bool), np.ones(n, bool)) if p["filter"] == "F0" else F3.allow(ctx, "4H", p["filter"])
        ls = p["side"] == "LS"
        cand = np.flatnonzero(buy | (sell if ls else np.zeros(n, bool)))
        ok = np.where(buy[cand], al[cand], ash[cand])
        with np.errstate(invalid="ignore"):
            ok &= np.isfinite(atr[cand]) & (atr[cand] > 0)
        bars_ = cand[ok]
        ex = CB.build(v, ctx)
        assert ex.label == v.id and ex.tokens == {"side": p["side"], "filter": p["filter"], "exit": p["exit"],
                                                  "stop": "S2"}, v.id
        assert ex.entries.bar.tolist() == bars_.tolist(), v.id
        assert ex.entries.side.tolist() == np.where(buy[bars_], 1, -1).tolist(), v.id
        assert np.array_equal(ex.entries.stop_dist, 2.0 * atr[bars_]), v.id
        assert same(ex.exit_long, sell) and (same(ex.exit_short, buy) if ls else ex.exit_short is None), v.id
        if p["exit"] == "XAT":
            with np.errstate(invalid="ignore"):
                assert same(ex.tighten_long, np.where(at < b.c, at, NAN)), v.id
                assert (same(ex.tighten_short, np.where(at > b.c, at, NAN)) if ls else ex.tighten_short is None)
        elif p["exit"] == "XM2":
            assert same(ex.tighten_long, ov["tighten_long"]) and same(ex.tighten_short, ov["tighten_short"])
            assert same(ex.tighten_be, ov["tighten_be"]), v.id
        else:
            assert ex.tighten_long is None and ex.tighten_short is None, v.id
        entered += len(bars_)
        if p["filter"] in CB.AG_OF or p["filter"] == "HF200":
            # the same events as the script's own F0 row, gated by the filter
            base = CB.script_module(p["signal"]).build(C.variant(symbol, "4H", p["signal"], p["rule"], p["side"]),
                                                       ctx)
            keep = np.where(base.entries.side == 1, al[base.entries.bar], ash[base.entries.bar])
            assert ex.entries.bar.tolist() == base.entries.bar[keep].tolist(), v.id
            assert same(ex.exit_long, base.exit_long), v.id
    assert entered > 100                                                        # the rows had entries to compare


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_c_every_row_runs_and_scores_through_the_shim_at_the_three_costs(symbol, gold, btc):
    """What the driver does with each row (4.1, 4.3, 4.6): the Exec run by ``run_exec3`` at x1.0, x1.5 and x2.0 and
    scored by ``scores3`` with ``C.score_inputs``: every trade has a finite R14, the events are the script's, and only
    the XAT rows count wrong-side bars, as ``C.wrong_side_bars`` counts them."""
    need(*SCRIPTS)
    ctx = gold if symbol == GOLD else btc
    mk = ctx.mk
    b = ctx.bars("4H")
    a, z = int(mk.t[0]), int(mk.t[-1]) + 60
    traded = 0
    for v in CB.variants(symbol):
        ex = CB.build(v, ctx)
        inputs = C.score_inputs(ex)
        x1 = None
        for cost in S.COSTS:
            r = S.run_exec3(mk, ex, a, z, cost)
            s = S.scores3(r, x1=x1 if cost == 2.0 else None, inputs=inputs)
            x1 = r if cost == 1.0 else x1
            assert s["trades"] == len(r.trades) and np.isfinite(r.trades.r14).all(), (v.id, cost)
            assert np.array_equal(C.r14(r, ex), r.trades.r14.to_numpy()), (v.id, cost)
            assert s["events"] == C.events_in(ex, b, a, z), (v.id, cost)
            if v.params["exit"] == "XAT":
                assert s["wrong_side_bars"] == C.wrong_side_bars(r, ex, b), (v.id, cost)
            else:
                assert np.isnan(s["wrong_side_bars"]), (v.id, cost)
            traded += len(r.trades)
    assert traded > 100


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL_GOLD = ("XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2", "XAUUSDm|4H|COMBO|PP|LS|AG-PMAX|X0|S2",
               "XAUUSDm|4H|COMBO|ST|LO|AG-PMAX|X0|S2", "XAUUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2",
               *(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|HF200|X0|S2" for k in SCRIPTS),
               "XAUUSDm|4H|COMBO|SMB|LS|F0|XAT|S2", "XAUUSDm|4H|COMBO|SNP|LS|F0|XAT|S2",
               *(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|FR|X0|S2" for k in SIX),
               *(f"XAUUSDm|4H|COMBO|{MAIN[k]}|LS|F0|XM2|S2" for k in ("st",) + SIX))
CAUSAL_BTC = ("BTCUSDm|4H|COMBO|PMAX|LS|AG-ST|X0|S2",
              *(f"BTCUSDm|4H|COMBO|{MAIN[k]}|LS|HF200|X0|S2" for k in VOLUME_SIGNALS),
              "BTCUSDm|4H|COMBO|SMB|LS|F0|XAT|S2", "BTCUSDm|4H|COMBO|SNP|LO|F0|XAT|S2",
              "BTCUSDm|4H|COMBO|RMI|LS|FR|X0|S2", "BTCUSDm|4H|COMBO|VS-T|LS|F0|XM2|S2")


def _signal_key(vid):
    return {MAIN[k]: k for k in SCRIPTS}[vid.split("|")[3]]


def _check_causal(mk, vid):
    """``C.assert_causal`` at sampled bars (the event, entry and exit pool, the tightening pool, all bars) and at the
    script's event bars themselves (Precision Sniper's labels are rare on these markets: one may be all there is)."""
    v = V(vid)
    full = CB.build(v, S.Context3(mk))
    ev = full.event_bars[full.event_bars < len(full.buy) - 1]
    assert len(ev) >= 1, vid                                                   # decisions to test
    C.assert_causal(mk, lambda c: CB.build(v, c), samples=3)
    C.assert_causal(mk, lambda c: CB.build(v, c), at=ev[:: max(1, len(ev) // 4)][:4])
    return full


@pytest.mark.parametrize("vid", CAUSAL_GOLD)
def test_d_every_gold_rule_kind_is_causal(gold, vid):
    need(_signal_key(vid), *(("at",) if "XAT" in vid else ()))
    _check_causal(gold.mk, vid)                    # gold's sessions: weekends shut, Sunday stubs merged into Monday


@pytest.mark.parametrize("vid", CAUSAL_BTC)
def test_d_every_btc_rule_kind_is_causal_on_binance_volume(btc, vid):
    need(_signal_key(vid), *(("at",) if "XAT" in vid else ()))
    _check_causal(btc.mk, vid)                     # its synthetic klines: the cut keeps them, Context3 reads them


@pytest.fixture(scope="module")
def gold400():
    """400 days of gold-like sessions: long enough for every row of study 2's dashboard (FS) to be ready."""
    return walk(400, 52, weekends=True)


@pytest.mark.parametrize("key", SIX)
def test_d_the_fs_rows_are_causal_with_golds_calendar_bars_skipped(gold400, key):
    """FS (reading 17 of ``tradeiq3_rules_common``): at gold's week-closing bars, and after a short or missing Friday,
    the dashboard takes the trading schedule as known, which a market cut there cannot. The FS rows' check skips
    exactly those bars (``C.fs_calendar_bars``) and passes elsewhere; their FS masks are ``tradeiq3_filters.allow``'s,
    the only input of the row that differs at the skipped bars."""
    need(key)
    mk = gold400
    ctx = S.Context3(mk)
    cal = C.fs_calendar_bars(ctx, "4H")
    assert cal.any()
    v = V(f"XAUUSDm|4H|COMBO|{MAIN[key]}|LS|FS|X0|S2")
    full = CB.build(v, ctx)
    C.assert_causal(mk, lambda c: CB.build(v, c), samples=2, skip=cal)
    al, ash = F3.allow(ctx, "4H", "FS")
    b = ctx.bars("4H")
    buy, sell = CB.signal_of(ctx, key)
    cand = np.flatnonzero(buy | sell)
    want = cand[np.where(buy[cand], al[cand], ash[cand])]
    assert full.entries.bar.tolist() == [x for x in want if np.isfinite(ctx.atr("4H", 14)[x])]
    # the bars outside the calendar read the same FS on a cut market (the filters' own reading), so nothing else
    # of the row differs there; a cut at a calendar bar may read the week before
    rng = np.random.default_rng(5)
    for t in rng.choice(np.flatnonzero(~cal)[:-1], 3, replace=False):
        cut = S.Context3(C.cut_market(mk, int(b.tc[t])))
        assert F3.allow(cut, "4H", "FS")[0][t] == al[t] and F3.allow(cut, "4H", "FS")[1][t] == ash[t]


def test_d_golds_calendar_bars_are_the_only_bars_where_an_fs_row_reads_the_schedule(gold400):
    """The rules_common recipe for the FS rows: with a causal signal of bar times put in through ``use_signal`` (a BUY
    at every 4H bar closing on Saturday 00:00, gold's week-closing bar; a SELL three bars later), the calendar bars at
    which a cut market reads another FS long side (the week before, reading 17) are exactly the bars where the
    truncation check of PPST's FS row fails; with ``skip=C.fs_calendar_bars`` it passes, sampled and at the entries."""
    mk = gold400
    ctx = S.Context3(mk)
    b = ctx.bars("4H")
    cal = C.fs_calendar_bars(ctx, "4H")
    al, _ = F3.allow(ctx, "4H", "FS")
    changed = [int(t) for t in np.flatnonzero(cal)[:-1]
               if F3.allow(S.Context3(C.cut_market(mk, int(b.tc[t]))), "4H", "FS")[0][t] != al[t]]
    assert changed                                                   # the schedule matters at some of them

    def timed(m):
        c = S.Context3(m)
        bb = c.bars("4H")
        sat = ((bb.tc // DAY + 3) % 7 == 5) & (bb.tc % DAY == 0)
        j = np.flatnonzero(sat) + 3
        sell = np.zeros(len(bb), bool)
        sell[j[j < len(bb)]] = True
        CB.use_signal(c, "ppst", sat, sell & ~sat)
        return c
    v = V("XAUUSDm|4H|COMBO|PP|LS|FS|X0|S2")
    full = CB.build(v, timed(mk))
    bad = C.truncation_check(mk, lambda c: CB.build(v, c), at=changed, context=timed)
    assert bad and {m.bar for m in bad} == set(changed) and "entries.bar" in {m.what for m in bad}
    assert C.truncation_check(mk, lambda c: CB.build(v, c), at=changed, context=timed, skip=cal) == []
    C.assert_causal(mk, lambda c: CB.build(v, c), context=timed, skip=cal, samples=4)
    C.assert_causal(mk, lambda c: CB.build(v, c), context=timed, skip=cal, at=full.entries.bar[:-1][::4])


@pytest.mark.parametrize("key", ("ppst", "vst"))
def test_d_the_fs_rows_need_no_skip_on_btcs_24_7_weeks(key):
    """BTC's weeks close at their ISO end, so ``C.fs_calendar_bars`` is empty and the FS rows pass the plain check
    (VST's on Binance volume from synthetic klines)."""
    need(key)
    mk = walk(400, 54, symbol=BTC, sp=5.0, p0=30000.0, klines_seed=55)
    ctx = S.Context3(mk)
    assert not C.fs_calendar_bars(ctx, "4H").any()
    v = V(f"BTCUSDm|4H|COMBO|{MAIN[key]}|LS|FS|X0|S2")
    assert len(CB.build(v, ctx).event_bars) >= 2
    C.assert_causal(mk, lambda c: CB.build(v, c), samples=2)


def test_d_a_planted_peek_through_the_signal_path_is_caught(gold):
    """A context that puts the NEXT bar's Supertrend events in as the signal (``use_signal``) is caught by the same
    check: the cut at t removes the bar it read; the row built from the real signal passes."""
    need("st")
    mk = gold.mk
    v = V("XAUUSDm|4H|COMBO|ST|LS|HF200|X0|S2")

    def peeking(m):
        c = S.Context3(m)
        buy, sell = CB.script_module("st").main_signal(c, "4H")
        nb, ns = np.zeros(len(buy), bool), np.zeros(len(sell), bool)
        nb[:-1], ns[:-1] = buy[1:], sell[1:]
        CB.use_signal(c, "st", nb, ns)
        return c
    with pytest.raises(AssertionError):
        C.assert_causal(mk, lambda c: CB.build(v, c), samples=4, context=peeking)
    assert C.truncation_check(mk, lambda c: CB.build(v, c), samples=4, values=False) == []


# ───────────────────────────── (e) the real markets, through the memory lock ─────────────────────────────

REAL_ROWS = {sym: (f"{sym}|4H|COMBO|PMAX|LS|AG-PPST|X0|S2", f"{sym}|4H|COMBO|ST|LO|AG-PMAX|X0|S2",
                   f"{sym}|4H|COMBO|RMI|LS|HF200|X0|S2", f"{sym}|4H|COMBO|SNP|LS|HF200|X0|S2",
                   f"{sym}|4H|COMBO|SMB|LS|F0|XAT|S2", f"{sym}|4H|COMBO|PP|LS|FS|X0|S2",
                   f"{sym}|4H|COMBO|PMAX|LS|FR|X0|S2", f"{sym}|4H|COMBO|ST|LS|F0|XM2|S2")
             for sym in C.SYMBOLS}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_e_real_markets_truncation_check_through_the_lock(symbol):
    r"""7.5 item 2 on the real bars of each symbol, from the data start to 2026-11-13 (the shim's ``load3``; nothing at
    or after the cut), one row of each kind of 6.10 (AG, HF200 on a volume and a price script, XAT, FS with gold's
    calendar bars skipped, FR, XM2), at sampled bars, with ``values=False``. It loads real bars, so it runs only when
    asked for, through the agents' lock for memory-heavy jobs (PREREG 3.6):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_COMBO=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_combo.py -k real

    Without TRADEIQ3_REAL_COMBO=1 it skips before the store is touched. It reports pass or fail only: no bar, value,
    count or date (PREREG 3.4, 11 item 9), and no profit or loss is computed."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"the real-market truncation check: run it through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    need(*SCRIPTS)
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        if not set(store.available_months(symbol)):
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        try:
            mk = S.load3(symbol)
        except FileNotFoundError:
            pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    cal = C.fs_calendar_bars(S.Context3(mk), "4H")
    failed = []
    for vid in REAL_ROWS[symbol]:
        v = V(vid)
        kw = {"skip": cal} if v.params["filter"] == "FS" else {}
        try:
            C.assert_causal(mk, lambda c, v=v: CB.build(v, c), samples=2, seed=20261129, values=False, **kw)
        except Exception as e:                    # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
            failed.append(f"{vid} ({type(e).__name__})")
    if failed:
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)}", pytrace=False)


# ───────────────────────────── (f) words, refusals, transfer copies, warm ─────────────────────────────

NAMES = {"st": "Supertrend (10, 3)", "ppst": "Pivot Point SuperTrend", "rmi": "RMI Trend Sniper",
         "ps": "Precision Sniper 2.3.0", "pmax": "Profit Maximizer", "smb": "Smart Money Breakout Signals",
         "vst": "Volume SuperTrend AI", "at": "AlphaTrend"}
SECOND_LINE = {"AG-PPST": "Pivot Point SuperTrend", "AG-PMAX": "Profit Maximizer", "AG-ST": "Supertrend"}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_f_describe_every_row(symbol):
    seen = set()
    vol = "Binance BTCUSDT spot volume" if symbol == BTC else "gold's tick volume"
    for v in CB.variants(symbol):
        s = CB.describe(v)
        p = v.params
        for part in (C.SIDE_WORDS[p["side"]], C.EXIT_WORDS[p["exit"]], C.STOP_WORDS["S2"],
                     C.FILTER_WORDS[p["filter"]], "on 4H bars", NAMES[p["signal"]], f"Combination: {p['combination']}",
                     f"Status: {C.STATUS_WORDS[p['status']]}"):
            assert part in s, (v.id, part)
        assert s.startswith(C.describe_row(v, CB.signal_words(v))), v.id
        assert (vol in s) is (p["signal"] in VOLUME_SIGNALS or p["exit"] == "XAT"), v.id
        assert ("never takes COMBO's champion slot" in s) is (p["status"] == "VST information"), v.id
        assert ("not a clean test" in s) is (p["combination"] == "C7"), v.id
        assert ("two trend lines (claim 66)" in s) is (p["filter"] in CB.AG_OF), v.id
        assert ("the Hull average" in s) is (p["filter"] == "HF200"), v.id
        if p["filter"] in CB.AG_OF:
            assert f"{SECOND_LINE[p['filter']]}'s direction on the same 4H bars" in s, v.id
        assert s not in seen, v.id
        seen.add(s)


def test_f_build_refuses_rows_outside_the_plan_and_finds_transfer_copies(gold):
    need("pmax", "ppst", "smb", "at")
    v = V("XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2")
    with pytest.raises(ValueError):
        CB.build(V("BTCUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2"), gold)                # a BTC row on gold's context
    with pytest.raises(ValueError):                                              # a COMBO row 6.10 does not list
        CB.build(C.variant(GOLD, "4H", "combo", "PMAX", "LS", "HF200", "XM2", signal="pmax"), gold)
    with pytest.raises(ValueError):
        CB.build(C.variant(GOLD, "1H", "combo", "PMAX", "LS", "AG-PPST", signal="pmax"), gold)    # 4H only
    with pytest.raises(ValueError):
        CB.build(C.variant(GOLD, "4H", "pmax", "PMAX", "LS", "F0"), gold)          # the script's own row
    with pytest.raises(TypeError):
        CB.build(v.id, gold)
    # 7.10: a frozen COMBO row moved to a transfer market is built as the row itself
    tv = C.transfer_variant(V("XAUUSDm|4H|COMBO|SMB|LS|F0|XAT|S2"), "XAGUSDm")
    assert CB.row_of(tv).id == tv.id == "XAGUSDm|4H|COMBO|SMB|LS|F0|XAT|S2"
    assert CB.row_of(tv).params["from_id"] == "XAUUSDm|4H|COMBO|SMB|LS|F0|XAT|S2"
    assert C.matched_variant(tv).id == "XAGUSDm|4H|ST|ST|LS|F0|X0|S2"
    words = CB.describe(tv)                        # 2.3: a transfer market reads its own tick volume
    assert "the market's own tick volume" in words and C.STATUS_WORDS["transfer information"] in words
    assert CB.group_of(tv) == "XAT" and CB.word_windows(tv, ("tr",)) == ("tr",)
    if not S.both_frozen():                        # PREREG 3.3: no transfer market before both freezes, even synthetic
        with pytest.raises(S.SealedError):
            walk(10, 74, symbol="XAGUSDm", sp=0.02, p0=25.0)
    with pytest.raises(ValueError):                # a from_id that names no COMBO row of 6.10
        CB.row_of(M.Variant(tv.id, tv.symbol, tv.tf, tv.script, tv.family, False, tv.info,
                            {**tv.params, "from_id": "XAUUSDm|4H|COMBO|SMB|LS|F0|X0|S2"}))
    with pytest.raises(ValueError):                # a C7 row is never a champion, so it never transfers (7.4, 7.10)
        C.transfer_variant(V("XAUUSDm|4H|COMBO|PP|LS|FS|X0|S2"), "XAGUSDm")
    # the VST information champion transfers too (7.10)
    assert CB.row_of(C.transfer_variant(V("BTCUSDm|4H|COMBO|VS-T|LS|HF200|X0|S2"), "US30m")).symbol == "US30m"


def test_f_warm_fills_the_caches_and_build_reads_them(gold):
    need(*SCRIPTS)
    ctx = S.Context3(gold.mk)
    vs = CB.variants(GOLD)
    CB.warm(ctx, vs)

    def cached(params):
        def not_warm():
            raise AssertionError(f"{params}: not computed by warm")
        return ctx.get(CB.MODULE, "4H", params, not_warm)
    for k in SCRIPTS:
        assert len(cached(CB.signal_params(k))) == 2, k
    assert cached(CB.AT_LINE_PARAMS).shape == (len(ctx.bars("4H")),)
    assert set(cached(CB.M2_PARAMS)) == {"tighten_long", "tighten_short", "tighten_be"}
    before = len(ctx.cache)
    for v in vs:
        CB.build(v, ctx)
    assert len(ctx.cache) == before                                              # nothing new: warm computed it all
    with pytest.raises(ValueError):
        CB.warm(ctx, CB.variants(BTC))


# ───────────────────────────── (g) 7.12's pairs and claim 66 ─────────────────────────────

@pytest.mark.parametrize("symbol", C.SYMBOLS)
def test_g_the_pairs_are_7_12s_combinations_against_the_scripts_alone(symbol):
    prs = CB.pairs(symbol)
    assert len(prs) == 89 and len(set((a, b) for a, b, _ in prs)) == 89          # reading 7: each pair once
    base = {v.id for k in SCRIPTS for v in C.base_set(symbol, k)}
    by_row = {}
    for a, b, what in prs:
        assert a in ROWS[symbol] and b in base and what, (a, b)
        by_row.setdefault(a, []).append(b)
    assert set(by_row) == set(ROWS[symbol])                                      # every COMBO row is paired
    for vid, others in by_row.items():
        p = V(vid).params
        sig, side = p["signal"], p["side"]
        own = lambda f: f"{symbol}|4H|{FAMILY[sig]}|{MAIN[sig]}|{side}|{f}|X0|S2"   # noqa: E731
        if p["filter"] in CB.AG_OF:
            assert others == [own("F0"), own(K[sig])], vid                       # F0 and K (7.12)
        elif p["filter"] == "HF200":
            want = [own("F0"), own(K[sig])] + ([] if K[sig] == "E200" else [own("E200")])
            assert others == want, vid                                           # and E200, once (reading 7)
        else:
            assert others == [own("F0")], vid                                    # XAT / C7: the X0 / F0 row
    assert CB.pairs("EURUSDm") == [] and CB.pairs("XAGUSDm") == []


def test_g_claim66s_rows_and_pairs():
    for symbol in C.SYMBOLS:
        two = CB.claim66_rows(symbol)
        ag = [i for i in plan_rows(symbol) if "|AG-" in i]
        sth = [f"{symbol}|4H|{FAMILY[k]}|{MAIN[k]}|{s}|STH|X0|S2" for k in SCRIPTS for s in ("LS", "LO")]
        assert two == ag + sth and len(two) == 24                                 # reading 8
        assert not any("|HF200|" in i for i in two)                                # 8.2: HF200 is not a trend line
        prs = CB.claim66_pairs(symbol)
        a = [(x, y) for p, x, y in prs if p == "a"]
        b = [(x, y) for p, x, y in prs if p == "b"]
        assert len(a) == 24 and len(b) == 72
        for x, y in a + b:
            rx, ry = C.parse_id(x), C.parse_id(y)
            assert (rx.side, rx.tf, ry.tf, ry.exit, ry.stop) == (ry.side, "4H", "4H", "X0", "S2")
            assert ry.family != "COMBO" and ry.rule == MAIN[CB._signal_of_id(x)]  # its signal script's own row
        assert {C.parse_id(y).filter for _, y in a} == {"F0"}
        assert sorted({C.parse_id(y).filter for _, y in b}) == ["ADX20", "D50", "E200"]
        base = {v.id for k in SCRIPTS for v in C.base_set(symbol, k)}
        assert all(y in base for _, _, y in prs) and all(x in base or x in ROWS[symbol] for _, x, _ in prs)
    assert CB.claim66_pairs("USTECm") == [] and CB.claim66_rows("EURUSDm") == []


def test_g_claim66_is_graded_by_hand():
    """Reading 9: (a) holds with more than half of the 24 rows at or below their F0 row's PF; (b) with the other
    family strictly higher in more than half of the 72 pairs; a PF that does not exist counts as not holding; an
    infinite PF compares as a number; e1 is information."""
    prs = CB.claim66_pairs(GOLD)
    two = CB.claim66_rows(GOLD)
    ids = sorted({x for _, a, b in prs for x in (a, b)})

    def grade(pf_two, pf_other, window="cw"):
        pf = {i: 1.0 for i in ids}
        for j, x in enumerate(two):
            pf[x] = pf_two(j)
        for _, x, y in prs:
            if y not in two:
                pf[y] = pf_other(y)
        return {r["part"][:3]: r for r in CB.claim66_grade(GOLD, window, pf, "a", "z")}
    # 13 of 24 two-line rows at or below their F0 row (1.0): (a) holds; the others above
    g = grade(lambda j: 0.9 if j < 13 else 1.2, lambda y: 1.0)
    assert g["(a)"]["holds"] and g["(a)"]["held"] == 13 and g["(a)"]["pairs"] == 24 and g["(a)"]["class"] == "M"
    # (b): the other family (PF 1.0) is strictly higher than 0.9 for 13 rows x 3 = 39 of 72 pairs
    assert g["(b)"]["holds"] and g["(b)"]["held"] == 39 and g["(b)"]["pairs"] == 72
    g = grade(lambda j: 0.9 if j < 12 else 1.2, lambda y: 1.0)                   # exactly half is not more than half
    assert not g["(a)"]["holds"] and g["(a)"]["held"] == 12 and g["(a)"]["verdict"] == "does not hold"
    assert not g["(b)"]["holds"] and g["(b)"]["held"] == 36
    g = grade(lambda j: NAN if j < 3 else (0.9 if j < 16 else 1.2), lambda y: 1.0)   # 3 cannot be compared
    assert g["(a)"]["untestable"] == 3 and g["(a)"]["held"] == 13 and g["(a)"]["holds"]
    assert "3 cannot be compared" in g["(a)"]["note"] and g["(b)"]["untestable"] == 9
    g = grade(lambda j: math.inf, lambda y: math.inf)                            # infinite PFs compare as numbers
    assert g["(a)"]["held"] == 24 and g["(b)"]["held"] == 0
    g = grade(lambda j: 0.9, lambda y: 1.0, window="e1")
    assert g["(a)"]["information"] and "information" in g["(a)"]["note"] and not grade(
        lambda j: 0.9, lambda y: 1.0)["(a)"]["information"]
    assert set(CB.CLAIM_KEYS) <= set(g["(a)"])
    with pytest.raises(KeyError):
        CB.claim66_grade(GOLD, "cw", {ids[0]: 1.0})


class _Evidence:
    """The driver's evidence as the rule modules' extras read it (``ev.symbols``, ``ev.context``, ``ev.windows``,
    ``ev.span``), on a synthetic market."""

    def __init__(self, ctx, span):
        self.symbols = (ctx.symbol,)
        self._ctx, self._span = ctx, span
        self.windows = ("cw",)

    def context(self, symbol):
        assert symbol == self._ctx.symbol
        return self._ctx

    def span(self, window, symbol):
        return self._span


def test_g_claim66_runs_every_row_through_the_shim(gold):
    """``claim66(ev)`` on a synthetic gold market: every row of the pairs executed at x1.0 through its own module and
    the shim, its PF (``pf_r``) the one recomputed here, the two parts graded from them."""
    need(*SCRIPTS)
    mk = gold.mk
    a, z = S.utc(int(mk.t[0]) + 20 * DAY), S.utc(int(mk.t[-1]) - DAY)
    ev = _Evidence(gold, (str(a), str(z)))
    got = CB.claim66(ev)
    assert [r["part"] for r in got] == ["(a) adds nothing", "(b) another family is better"]
    assert all(r["symbol"] == GOLD and r["window"] == "cw" and r["claim"] == 66 for r in got)
    pf = {}
    for _, x, y in CB.claim66_pairs(GOLD):
        for vid in (x, y):
            if vid in pf:
                continue
            rid = C.parse_id(vid)
            if rid.family == "COMBO":
                ex = CB.build(V(vid), gold)
            else:
                k = {FAMILY[s]: s for s in SCRIPTS}[rid.family]
                ex = CB.script_module(k).build(C.variant(GOLD, "4H", k, rid.rule, rid.side, rid.filter), gold)
            pf[vid] = float(S.metrics3(S.run_exec3(mk, ex, str(a), str(z), 1.0))["pf_r"])
    want = CB.claim66_grade(GOLD, "cw", pf, str(a), str(z))
    assert got == want
    assert sum(np.isfinite(list(pf.values()))) > 40                              # most rows traded on the window
    with pytest.raises(ValueError):
        ev.windows = ("dv",)                                                     # 8.1: cw, and e1 after the freezes
        CB.claim66(ev)


# PREREG 3.3: the tests "drive every guarded entry point of 4.1, each claim extra and the placebo with e0, e1, e2 and
# the forward window": refused while either FINALISTS.md is missing or does not match, open once both match

@pytest.fixture
def folders(tmp_path, monkeypatch):
    """Both studies' folders as the shim's guard reads them: empty tmp folders, so the seal is closed whatever the
    repository holds (``freeze_both`` opens it). The one monkeypatching the study's static scan allows a test: the
    guard's two folders, ``STUDY_DIR`` and ``ROUND2_DIR``."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    return SimpleNamespace(s4=s4, r2=r2)


def freeze_both(f) -> None:
    """Both tmp folders frozen: a stub FINALISTS.md and a matching FINALISTS.md.sha256 (PREREG 7.5)."""
    for d in (f.s4, f.r2):
        text = "# Finalists\n\nFinalists: 0\n"
        (d / "FINALISTS.md").write_text(text, encoding="utf-8")
        (d / "FINALISTS.md.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "  FINALISTS.md\n")


@pytest.fixture(scope="module")
def gold_2020():
    """Gold-like bars on gold's calendar from 2020-06-01 (synthetic): 160 days inside e1 (2018-11-13 to 2021-01-01),
    on which claim 66 executes only once both tmp folders are frozen."""
    return S.Context3(walk(160, 74, weekends=True, start=M.s_of("2020-06-01")))


def test_g_claim66_refuses_every_sealed_window_before_both_freezes_and_opens_after(gold_2020, folders):
    """3.3 on claim 66's extra, which executes every row of its pairs through the shim's ``run_exec3``: e0, e2 and the
    forward window are not its windows (8.1: cw, and e1 after both freezes), so they raise ValueError, frozen or not;
    before both freezes e1 raises SealedError, on its own span and on a span inside e1 that the evidence gives and the
    market holds. Once both tmp folders are frozen (stub FINALISTS.md files with a matching sha256) that span gives
    the two parts on e1, information (8.1), graded from the same PFs as the same span named cw."""
    need(*SCRIPTS)
    mk = gold_2020.mk
    inside = (str(S.utc(int(mk.t[0]) + 20 * DAY)), str(S.utc(int(mk.t[-1]) - DAY)))
    assert M.s_of("2018-11-13") <= M.s_of(inside[0]) and M.s_of(inside[1]) <= M.s_of("2021-01-01")    # inside e1
    own = SimpleNamespace(symbols=(GOLD,), context=lambda s: gold_2020)           # no span: the windows' own (3.1)
    ev = _Evidence(gold_2020, inside)
    for frozen in (False, True):
        if frozen:
            freeze_both(folders)
        assert S.both_frozen() is frozen
        for w in ("e0", "e2", "fwd"):
            for e in (own, ev):
                e.windows = (w,)
                with pytest.raises(ValueError):
                    CB.claim66(e)
        if not frozen:
            for e in (own, ev):
                e.windows = ("e1",)
                with pytest.raises(S.SealedError):
                    CB.claim66(e)
    ev.windows = ("cw", "e1")
    got = CB.claim66(ev)
    parts = ["(a) adds nothing", "(b) another family is better"]
    assert [(r["window"], r["part"]) for r in got] == [(w, p) for w in ("cw", "e1") for p in parts]
    for c, e in zip(got[:2], got[2:]):
        assert c["information"] is False and e["information"] is True
        assert c["note"].startswith("graded (8.1); ") and e["note"].startswith("information (8.1: the claims on e1); ")
        assert c["note"].split("; ", 1)[1] == e["note"].split("; ", 1)[1]
        rest = lambda r: {k: x for k, x in r.items() if k not in ("window", "note", "information")}   # noqa: E731
        assert rest(c) == rest(e) and (e["start"], e["end"]) == inside
    assert [r["pairs"] for r in got[2:]] == [24, 72] and got[2]["held"] + got[2]["untestable"] <= 24


# ───────────────────────────── (h) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_combo.py", "tests/test_tradeiq3_rules_combo.py"])
def test_h_no_loader_or_scorer_of_studies_1_2_is_called(path):
    """PREREG 3.3: study 4's code calls no loader or scorer of tradeiq_market, tradeiq2_market, external or store, and
    assigns to no module attribute of theirs (the shim's static test is the study's; this is the module's own)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    mods = {"M", "TM", "X", "store", "M2", "F2", "H", "external", "tradeiq_market", "tradeiq2_market"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in mods:
                assert node.func.attr not in FORBIDDEN, f"{path}:{node.lineno}: {node.func.value.id}.{node.func.attr}"
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id in mods:
                    raise AssertionError(f"{path}:{node.lineno}: assigns {tgt.value.id}.{tgt.attr}")
