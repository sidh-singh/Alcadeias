"""
Study 4's Precision Sniper rules (``backtesting/research/tradeiq3_rules_ps.py``; PREREG 6.4, 6.11, 6.12, 8.2).

(a) The grid: every row of 6.4's table with its exact tokens, status, series and volume, restated from the plan; the
    counts of 6.12 per symbol and status for gold, BTC and the four claim markets (``C.check_counts``); the video's
    rows V, K (K5) and V1H; 6.12's examinability of PS's rows from their reads (3.5's W against 3.5's expected bar
    counts); a row outside the grid refused; a transfer row (7.10) accepted only as ``C.transfer_variant`` makes it.
(b) The series registry (3.5): "PS labels" and "SNP-X" with their computes, the derived series of SNP-A, SNP-AA,
    SNP-V1, SNP-2020 and SNP-NY; ``C.series_values`` gives what the rows read (the labels, the crosses and SNP-M's TP1
    and TP2 triggers) and F's flag (the port's ready and date_allowed, so SNP-2020's F is its first bar of 2020, as
    the data module reads it); its run B.
(c) Hand-built markets, one test per row family: the Exec trades exactly as 4.1, 4.2, 4.5 and 6.4 say: SNP-M's stop
    and TP3, its break-even step after TP1 and its TP1 step after TP2 from the next bar, one bar touching both, a
    newer same-side label's plan driving the step stops (and counted as busy), the short side, the opposite label's
    exit and reversal, LO, entries dropped at or beyond a level; the base set's protocol (S2, busy, reversal, LO);
    SNP-A, SNP-AA, SNP-V1, SNP-2020, SNP-NY and SNP-TICK trading their labels (1H, 4H and 1D bars, gold and BTC);
    XT2, XT3, XBE; SA's stop; SNP-X's crosses.
(d) The port on synthetic markets: every rule trades the port's labels with its own inputs (each port call written
    out here independently), SNP-X equals the preset's EMA cross computed with study 1's helpers, SNP-2020 has no
    label before 2020, SNP-NY and SNP-AA equal SNP where the porting notes say so, each market's tick, SNP-M's entries
    carry the label's plan, BTC's two volume sources, every family run and scored through the shim at x1.0, x1.5 and
    x2.0, ``main_signal``, ``warm`` and ``label_table``.
(e) Causality (7.5 item 2): ``C.assert_causal`` on every rule kind, at sampled bars and at the entry bars; a planted
    one-bar peek in SNP-M's step stops is caught.
(f) The real markets' truncation check, at sampled bars of gold and BTC (7.5 item 2): opt-in, through the agents'
    memory lock (PREREG 3.6), with ``values=False`` (pass or fail only, PREREG 3.4 and 11 item 9):

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PS=1 \\
            python3 -m pytest -q tests/test_tradeiq3_rules_ps.py -k real_markets

(g) Every row in words. (h) The claim extras (8.2: 42, 67; 7.12; 8.4) on synthetic evidence, with their
    information flag (reading C2). (i) No loader or scorer of studies 1-2 is called here (PREREG 3.3; the study's
    static scan covers both files too).

Synthetic markets only, except (f): no store, no Binance file, nothing scored on real data (PREREG 3.3, 3.4). The
synthetic markets end before 2026-11-13; they are scored only on windows inside [2021-01-01, 2026-11-13).
"""

from __future__ import annotations

import ast
import hashlib
import os
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_data as D
from backtesting.research import tradeiq3_ind_ps as PS
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_ps as RP
from backtesting.research import tradeiq_ind as I

GOLD, BTC = C.GOLD, C.BTC
CLAIMS = C.CLAIM_SYMBOLS
DAY = 86400
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
REAL_ENV = "TRADEIQ3_REAL_PS"           # the opt-in of the real markets' truncation check (run through heavy.sh)
TICK = {GOLD: 0.001, BTC: 0.01, "EURUSDm": 0.00001, "GBPUSDm": 0.00001, "USDJPYm": 0.001, "USTECm": 0.01}   # 6.4
BASE = {GOLD: 2000.0, BTC: 30000.0, "EURUSDm": 1.1, "GBPUSDm": 1.3, "USDJPYm": 140.0, "USTECm": 15000.0}


# ───────────────────────────── synthetic markets ─────────────────────────────

def market(days, seed, start="2019-07-01", symbol=GOLD, weekends=None):
    """M1 bars of a synthetic market on the symbol's tick grid: waves of about 97, 23, 4.3 and 0.9 days plus noise
    (so that the fast / slow EMAs cross on every timeframe and the script's evidence passes now and then); tick counts
    that follow the waves' slope (volume spikes in the moves); ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC
    as gold is (the default for every symbol but BTC). BTC gets synthetic Binance klines, as ``set_klines3`` sets
    them, whose volume follows the slope with other noise than the tick counts."""
    rng = np.random.default_rng(seed)
    weekends = symbol != BTC if weekends is None else weekends
    t = int(M.s_of(start)) + 60 * np.arange(int(days * 1440), dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    n = len(t)
    x = (t - t[0]) / DAY
    sc = BASE[symbol] / 2000.0
    wave = (150.0 * np.sin(2 * np.pi * x / 97.0) + 60.0 * np.sin(2 * np.pi * x / 23.0)
            + 25.0 * np.sin(2 * np.pi * x / 4.3) + 8.0 * np.sin(2 * np.pi * x / 0.9))
    c = BASE[symbol] + sc * (wave + np.cumsum(rng.normal(0.0, 0.12, n)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.3, n)) * sc
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.3, n)) * sc
    tick = TICK[symbol]
    o, h, l, c = (np.round(a / tick) * tick for a in (o, h, l, c))
    h, l = np.maximum(h, np.maximum(o, c)), np.minimum(l, np.minimum(o, c))
    slope = np.abs(150.0 * np.cos(2 * np.pi * x / 97.0) / 97.0 + 60.0 * np.cos(2 * np.pi * x / 23.0) / 23.0)
    ticks = np.maximum(1.0, np.round(5.0 + 40.0 * slope * rng.uniform(0.5, 1.5, n)))
    mk = S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, 0.2 * sc),
                             "n": ticks})
    if symbol == BTC:
        hours = (int(t[0]) // 3600) * 3600 + 3600 * np.arange(int(days * 24), dtype=np.int64)
        hx = (hours - hours[0]) / DAY
        hs = np.abs(150.0 * np.cos(2 * np.pi * hx / 97.0) / 97.0 + 60.0 * np.cos(2 * np.pi * hx / 23.0) / 23.0)
        mk._binance = {"t": hours, "volume": 1.0 + 900.0 * hs * rng.gamma(2.0, 0.5, len(hours)),
                       "off_hour": np.zeros(len(hours), bool)}        # synthetic klines, as set_klines3 sets them
        mk.klines = {"root": "synthetic", "last_day": "synthetic"}
    return mk


@pytest.fixture(scope="module")
def gold():
    """800 gold-like days from 2019-07-01 (to 2021-09-08): 1D bars enough for the Swing preset's 267-bar warm-up and
    a few daily labels, labels before 2020 for SNP-2020; scored from 2021-01-01."""
    return S.Context3(market(800, 4, "2019-07-01", GOLD))


@pytest.fixture(scope="module")
def btc():
    """700 BTC-like days from 2019-07-01, 24/7, with synthetic Binance klines (Context3's volume)."""
    return S.Context3(market(700, 5, "2019-07-01", BTC))


@pytest.fixture(scope="module")
def claim_ctx():
    return {s: S.Context3(market(260, 11 + i, "2020-07-06", s)) for i, s in enumerate(CLAIMS)}


GOLD_WINDOW = ("2021-01-01", "2021-09-01")
BTC_WINDOW = ("2021-01-01", "2021-05-31")
CLAIM_WINDOW = ("2021-01-01", "2021-03-20")


def window_of(symbol):
    return GOLD_WINDOW if symbol == GOLD else BTC_WINDOW if symbol == BTC else CLAIM_WINDOW


def row(symbol, tf, rule, side="LS", filt="F0", exit="X0", stop="S2"):
    """The grid's row of these tokens (``RP.variants``), so every test runs the canonical row."""
    vid = C.make_id(symbol, tf, "PS", rule, side, filt, exit, stop)
    found = [v for v in RP.variants(symbol) if v.id == vid]
    assert len(found) == 1, vid
    return found[0]


# ───────────────────────────── (a) the grid (6.4, 6.11, 6.12) ─────────────────────────────

CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),                       # 5.4
      "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"), "1D": ("F0", "E200", "F1", "ADX20", "D50")}
TFS, SIDES = ("1H", "4H", "1D"), ("LS", "LO")


def plan_table(symbol):
    """PREREG 6.4's table restated: (rule, tf, side, filter, exit, stop, status, series, volume) per row."""
    lab = "PS labels"
    out = [("SNP", tf, s, f, "X0", "S2", "eligible", lab, "auto") for tf in TFS for s in SIDES for f in CF[tf]]
    out += [("SNP", "4H", s, f, x, "S2", "eligible", lab, "auto") for s in SIDES for f in ("F0", "E200")
            for x in ("XT2", "XT3", "XBE")]
    out += [("SNP-M", tf, s, "F0", "XP", "SP", "eligible", lab, "auto") for tf in TFS for s in SIDES]
    out += [(r, tf, s, "F0", "X0", "S2", "eligible", f"PS labels ({r})", "auto") for r in ("SNP-A", "SNP-AA")
            for tf in TFS for s in SIDES]
    out += [("SNP-X", tf, s, "F0", "X0", "S2", "eligible", "SNP-X", "auto") for tf in TFS for s in SIDES]
    out += [("SNP", "4H", s, "F0", "X0", "SA", "sensitivity", lab, "auto") for s in SIDES]
    out += [(r, "4H", s, "F0", "X0", "S2", "sensitivity", f"PS labels ({r})", "auto") for r in ("SNP-V1", "SNP-2020")
            for s in SIDES]
    if symbol == GOLD:
        out += [("SNP-NY", "4H", s, "F0", "X0", "S2", "sensitivity", "PS labels (SNP-NY)", "auto") for s in SIDES]
    else:
        out += [("SNP-TICK", "4H", s, "F0", "X0", "S2", "sensitivity", lab, "tick") for s in SIDES]
    return out


def got_table(symbol):
    return [(v.params["rule"], v.tf, v.params["side"], v.params["filter"], v.params["exit"], v.params["stop"],
             v.params["status"], v.params["series"][0], v.params["volume"]) for v in RP.variants(symbol)]


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_a_the_grid_is_6_4s_table_row_by_row(symbol):
    assert Counter(got_table(symbol)) == Counter(plan_table(symbol))
    vs = RP.variants(symbol)
    assert len(vs) == 82 and len({v.id for v in vs}) == 82                           # 6.4: 82 rows
    assert sum(v.eligible for v in vs) == 74                                         # 74 eligible
    assert {v.family for v in vs} == {"PS"} and {v.script for v in vs} == {"PS"}     # 7.1
    for v in vs:
        assert C.tokens(v) == C.parse_id(v.id) and v.symbol == symbol
        assert v.id.split("|")[2] == "PS" and len(v.params["series"]) == 1
        assert v.info.startswith(v.params["status"])
    assert {v.params["rule"] for v in vs} == set(C.RULES["ps"]) - {"SNP-TICK" if symbol == GOLD else "SNP-NY"}


def test_a_the_counts_are_6_12s_on_all_six_symbols():
    for s in (GOLD, BTC) + CLAIMS:
        vs = RP.variants(s)
        C.check_counts("ps", s, vs)                                                  # the grid's check (6.12)
        assert RP.plan_counts(s) == {("PS", k): n for k, n in C.expected_rows("ps", s).items()}
    assert C.expected_rows("ps", GOLD) == {"eligible": 74, "sensitivity": 8}
    assert all(len(RP.variants(s)) == 2 for s in CLAIMS)                             # 6.11: 4 x 2 = 8 of the 56
    assert RP.variants("XAGUSDm") == []                                              # 7.10: no grid row there
    with pytest.raises(ValueError):
        RP.variants("EURJPYm")


def test_a_the_claim_markets_have_v_and_k_and_the_video_rows_are_in_the_grid():
    for s in CLAIMS:
        ids = [v.id for v in RP.variants(s)]
        assert ids == [f"{s}|4H|PS|SNP|LS|F0|X0|S2", f"{s}|4H|PS|SNP|LS|E200|X0|S2"]       # V(PS), K(PS) (6.11)
        assert all(v.params["status"] == "claim-market information" and not v.eligible for v in RP.variants(s))
    for s in (GOLD, BTC):
        ids = {v.id for v in RP.variants(s)}
        vid = C.video_ids(s, "ps")
        assert vid["K"] == f"{s}|4H|PS|SNP|LS|E200|X0|S2"                             # K5: the video's EMA200
        assert set(vid.values()) <= ids
        assert {a for a, _ in RP.claim67_pairs(s)} <= ids and {b for _, b in RP.claim67_pairs(s)} <= ids


# 3.5's table of the bars available at each required window's start, as expected (DATA.md's counts decide)
EXPECTED_BARS = {(GOLD, "e1"): {"1H": 16600, "4H": 4300, "1D": 720},
                 (GOLD, "e2"): {"1H": 5700, "4H": 1450, "1D": 246},
                 (BTC, "e1"): {"1H": 7580, "4H": 1900, "1D": 316}}
REQUIRED = {GOLD: ("e1", "e2"), BTC: ("e1",)}                                       # 7.2


def fits(v, symbol):
    """3.5 Part 1 with 3.5's expected bar counts: every series the row and its matched Supertrend row read fits
    every required window (the merge checks are DATA.md's, expected to pass)."""
    for w in REQUIRED[symbol]:
        for r in C.reads_of(v) + C.reads_of(C.matched_variant(v)):
            W = C.warmup(r)
            if W is None or W > EXPECTED_BARS[(symbol, w)][r.tf]:
                return False
    return True


@pytest.mark.parametrize("symbol,selectable,not_examinable", [(GOLD, 58, 16), (BTC, 72, 2)])
def test_a_6_12s_examinability_follows_from_the_rows_reads(symbol, selectable, not_examinable):
    """6.12's PS row: gold 82 rows, 58 selectable, 16 not examinable (the 1D rows that read the labels: SNP's ten,
    SNP-M's, SNP-A's, SNP-AA's two each; not SNP-X's, 79 bars); BTC 72 and 2 (E200 on 1D); 8 not eligible each."""
    vs = RP.variants(symbol)
    elig = [v for v in vs if v.params["status"] == "eligible"]
    bad = [v for v in elig if not fits(v, symbol)]
    assert len(elig) - len(bad) == selectable and len(bad) == not_examinable
    assert sum(v.params["status"] == "sensitivity" for v in vs) == 8
    if symbol == GOLD:
        assert {v.params["rule"] for v in bad} == {"SNP", "SNP-M", "SNP-A", "SNP-AA"} and {v.tf for v in bad} == {"1D"}
        assert all(fits(v, symbol) for v in elig if v.params["rule"] == "SNP-X")      # 79 D1 bars fit gold's e2
    else:
        assert {(v.tf, v.params["filter"]) for v in bad} == {("1D", "E200")}


def test_a_rows_outside_the_grid_are_refused_and_a_transfer_row_is_its_frozen_row():
    v = row(GOLD, "4H", "SNP-M", "LS", "F0", "XP", "SP")
    with pytest.raises(ValueError):                                     # a valid id that 6.4 does not list
        RP.build(C.variant(GOLD, "4H", "ps", "SNP-M", "LS", "E200", "XP", "SP"), None)
    with pytest.raises(ValueError):
        RP.describe(C.variant(GOLD, "1H", "ps", "SNP-NY", "LS", status="sensitivity", series=("PS labels (SNP-NY)",)))
    with pytest.raises(ValueError):                                     # SNP-NY is gold's only
        RP.describe(C.variant(BTC, "4H", "ps", "SNP-NY", "LS", status="sensitivity", series=("PS labels (SNP-NY)",)))
    tv = C.transfer_variant(v, "XAGUSDm")                               # 7.10, after both freezes
    assert RP.row_of(tv) is tv and "the market's tick volume" in RP.describe(tv)      # 2.3: auto is tick volume there
    bad = M.Variant(tv.id, tv.symbol, tv.tf, tv.script, tv.family, False, tv.info,
                    {**tv.params, "volume": "tick"})
    with pytest.raises(ValueError):
        RP.row_of(bad)
    with pytest.raises(ValueError):
        RP.row_of(M.Variant(tv.id, tv.symbol, tv.tf, tv.script, tv.family, False, tv.info,
                          {k: x for k, x in tv.params.items() if k != "from_id"}))


# ───────────────────────────── (b) the series registry (3.5) ─────────────────────────────

def test_b_the_ps_series_are_registered_with_3_5s_fields():
    lab, snx = C.get("PS labels"), C.get("SNP-X")
    assert lab.compute is RP.labels_compute and snx.compute is RP.snp_x_compute
    assert lab.w == {"1H": 165, "4H": 267, "1D": 267} and lab.merge and lab.volume and lab.zero_run == 20
    assert snx.w == {"1H": 49, "4H": 79, "1D": 79} and not snx.merge and not snx.volume
    for rule, tfs in (("SNP-A", TFS), ("SNP-AA", TFS), ("SNP-V1", ("4H",)), ("SNP-2020", ("4H",)),
                      ("SNP-NY", ("4H",))):
        s = C.get(f"PS labels ({rule})")
        assert s.tfs == tfs and s.w == {t: lab.w[t] for t in tfs} and s.merge and s.volume and s.zero_run == 20
        assert s.day_first == tuple(t for t in ("1H", "4H") if t in tfs) and s.row == lab.row and s.compute
    R = C.Read
    assert C.reads_of(row(BTC, "4H", "SNP-TICK")) == (R("ATR(14)", "4H", ""), R("PS labels", "4H", "tick"))
    assert C.reads_of(row(BTC, "1D", "SNP-X", "LO")) == (R("ATR(14)", "1D", ""), R("SNP-X", "1D", ""))
    assert C.reads_of(row(GOLD, "4H", "SNP-NY")) == (R("ATR(14)", "4H", ""), R("PS labels (SNP-NY)", "4H", "auto"))
    assert C.reads_of(row(GOLD, "1H", "SNP", "LS", "STH")) == (R("ATR(14)", "1H", ""), R("PS labels", "1H", "auto"),
                                                                R("ST (10, 3)", "4H", ""))
    assert C.reads_of(row(GOLD, "4H", "SNP", "LO", "F0", "X0", "SA"))[1] == R("PS labels", "4H", "auto")


def test_b_series_values_are_what_the_rows_read(gold, btc):
    for ctx, tf, rule, vol in ((gold, "4H", "SNP", "auto"), (gold, "1H", "SNP-A", "auto"),
                               (gold, "4H", "SNP-NY", "auto"), (gold, "1D", "SNP-X", ""),
                               (btc, "4H", "SNP-TICK", "tick"), (btc, "4H", "SNP-2020", "auto")):
        v = row(ctx.symbol, tf, rule)
        ex = RP.build(v, ctx)
        got = C.series_values(ctx, C.Read(v.params["series"][0], tf, vol))
        assert np.array_equal(got["buy"], ex.buy) and np.array_equal(got["sell"], ex.sell), (rule, tf)
        assert ex.buy.any() and ex.sell.any(), (rule, tf)
    for tf in TFS:                                    # "PS labels" carries SNP-M's TP1 / TP2 triggers (3.5 Part 2)
        got = C.series_values(gold, C.Read("PS labels", tf, "auto"))
        ex = RP.build(row(GOLD, tf, "SNP-M", "LS", "F0", "XP", "SP"), gold)
        tl, ts = np.isfinite(ex.tighten_long), np.isfinite(ex.tighten_short)
        assert np.array_equal(tl, got["tp1_long"] | got["tp2_long"]) and np.array_equal(ts, got["tp1_short"] |
                                                                                           got["tp2_short"])
        assert np.array_equal(np.asarray(ex.tighten_be), got["tp1_long"] | got["tp1_short"])
        assert (got["tp1_long"] | got["tp1_short"]).any()
        assert set(got) == {"buy", "sell", "tp1_long", "tp1_short", "tp2_long", "tp2_short", "valid"}
        # F's flag (reading 11; DATA.md part 2): the port's ready and date_allowed (from bar 0 at the data start), first
        # True at the preset's warm-up on these bars
        out = RP.port_outputs(gold, tf)
        assert np.array_equal(got["valid"], out["ready"] & out["date_allowed"]) and out["date_allowed"].all()
        assert int(np.argmax(got["valid"])) == PS.profile(tf)["warmup_bars"] and not got["buy"][~got["valid"]].any()
    for ctx, tf, rule, vol in ((gold, "1D", "SNP-A", "auto"), (btc, "4H", "SNP-2020", "auto"),
                               (gold, "4H", "SNP-X", "")):
        key = RP.SERIES[rule]
        got = C.series_values(ctx, C.Read(key, tf, vol))
        assert set(got) == {"buy", "sell", "valid"}, rule
        if rule == "SNP-X":                                      # a cross needs the previous bar
            assert not got["valid"][0] and got["valid"][1:].all()
            continue
        out = RP.port_outputs(ctx, tf, key, vol)
        assert np.array_equal(got["valid"], out["ready"] & out["date_allowed"]), rule
        assert int(np.argmax(out["ready"])) == PS.profile(tf)["warmup_bars"], rule       # the start moves no warm-up
        first = int(np.argmax(got["valid"]))
        if rule == "SNP-2020":
            # its start date gates its labels (L306): F is its first bar opening at or after 2020-01-01, here long
            # after the warm-up (these bars start on 2019-07-01), and no label comes before it
            b = ctx.bars(tf)
            assert first == int(np.searchsorted(b.t, RP.SCRIPT_START)) > PS.profile(tf)["warmup_bars"], rule
            assert b.t[first] >= RP.SCRIPT_START > b.t[first - 1] and not (got["buy"] | got["sell"])[:first].any()
            read = C.Read(key, tf, vol)
            assert D.first_valid(ctx, read, got) == first == D.warm_bars(C.get(key).w[tf], first) > C.get(key).w[tf]
        else:
            assert first == PS.profile(tf)["warmup_bars"] and out["date_allowed"].all(), rule


def test_b_run_b_is_the_series_from_a_later_bar(gold):
    """3.5 Part 2's run B (``series_values(..., start=k)``): the series on the bars from bar k, which the labels join
    once the EMAs and the model have forgotten the start (the merge check is DATA.md's; this shows the protocol)."""
    b = gold.bars("4H")
    k = int(np.searchsorted(b.t, int(b.t[0]) + 120 * DAY))
    a = C.series_values(gold, C.Read("PS labels", "4H", "auto"))
    z = C.series_values(gold, C.Read("PS labels", "4H", "auto"), start=k)
    assert all(len(x) == len(b) - k for x in z.values())
    tail = len(b) // 2
    for name in ("buy", "sell", "tp1_long", "tp2_short"):
        assert np.array_equal(a[name][tail:], z[name][tail - k:]), name


# ───────────────────────────── (c) hand-built markets: what each row family trades ─────────────────────────────

T0 = int(M.s_of("2021-03-01"))           # a Monday, 00:00 UTC
SP = 0.02                                # every M1 bar's spread: the ask is the bid + 0.02


MINUTES = {"1H": 60, "4H": 240, "1D": 1440}


def boxes(spec, bars=40, p0=100.0, tf="1H", symbol=GOLD):
    """Continuous gold M1 bars from T0, in bars of ``tf``: bar b at price p on every minute (open = close = p) up to
    minute 30 of the bar, at p2 after it, its high ``hi`` at minute 30 and its low ``lo`` at minute 45; ``spec`` {b: (p,
    hi, lo) or (p, hi, lo, p2)}, default (100, 100.5, 99.5). ATR(14) is 1.0 from bar 13 up to the first bar that
    ``spec`` changes."""
    m = MINUTES[tf]
    t = T0 + 60 * np.arange(m * bars, dtype=np.int64)
    o = np.empty(len(t))
    for b in range(bars):
        p, hi, lo, *rest = spec.get(b, (p0, p0 + 0.5, p0 - 0.5))
        p2 = rest[0] if rest else p
        assert hi >= p and lo <= p2
        o[m * b: m * b + 31] = p
        o[m * b + 31: m * b + m] = p2
    h, l = o.copy(), o.copy()
    for b in range(bars):
        p, hi, lo, *rest = spec.get(b, (p0, p0 + 0.5, p0 - 0.5))
        h[m * b + 30], l[m * b + 45] = hi, lo
    return S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": o.copy(), "spread_mean": np.full(len(t), SP),
                               "n": np.ones(len(t))})


def out_of(n, labels=None, crosses=None, atr=1.0):
    """A hand-made port output (``RP.KEEP``): ``labels`` {bar: (side, stop, tp1, tp2, tp3)}, ``crosses`` {bar: +1 / -1}
    (SNP-X), the port's ATR ``atr`` everywhere."""
    o = {k: np.zeros(n, bool) for k in ("signal_reentry", "bull_cross", "bear_cross")}
    o["signal"], o["trade_grade"] = np.zeros(n, np.int8), np.zeros(n, np.int8)
    o["atr"] = np.full(n, float(atr))
    for k in ("trade_initial_stop", "trade_tp1", "trade_tp2", "trade_tp3"):
        o[k] = np.full(n, NAN)
    for b, (d, s, a1, a2, a3) in (labels or {}).items():
        o["signal"][b] = d
        o["trade_initial_stop"][b], o["trade_tp1"][b], o["trade_tp2"][b], o["trade_tp3"][b] = s, a1, a2, a3
    for b, d in (crosses or {}).items():
        o["bull_cross" if d == 1 else "bear_cross"][b] = True
    return o


def hand_run(spec, labels=None, rule="SNP-M", side="LS", exit=None, stop=None, crosses=None, atr=1.0, bars=40,
             tf="1H", symbol=GOLD):
    """The grid's row (tf, rule, side, F0, exit, stop) through ``RP.rule_exec`` on hand-built bars with a hand-made
    port output, run by the shim at x1.0 over the whole market."""
    mk = boxes(spec, bars, tf=tf, symbol=symbol)
    ctx = S.Context3(mk)
    x, s = ("XP", "SP") if rule == "SNP-M" else ("X0", "S2")
    v = row(symbol, tf, rule, side, "F0", exit or x, stop or s)
    ex = RP.rule_exec(ctx, v, out_of(len(ctx.bars(tf)), labels, crosses, atr))
    r = S.run_exec3(mk, ex, "2021-03-01", M.utc(T0 + 60 * MINUTES[tf] * (bars - 1)), 1.0)
    return ex, r


def at(bar, minute=0, tf="1H"):
    return pd.Timestamp(T0 + 60 * (MINUTES[tf] * bar + minute), unit="s", tz="UTC")


LONG20 = {20: (1, 97.0, 101.0, 102.0, 103.0)}      # a "Long" label at bar 20 (its close: 21:00), e = 100


def test_c_snp_m_stop_and_target_are_the_labels_plan_and_break_even_follows_tp1_from_the_next_bar():
    """6.4 SNP-M: entry at the next M1 open (the ask, 100.02), stop_level = the plan's stop and target_level = its TP3
    (absolute, 4.1); TP1 touched on bar 21 (high 101.2 >= 101) moves the stop to break-even, the fill, from the next
    bar's open (the harness's tighten_be with the plan's stop as the level); bar 22 dips to 99.9: out at 100.02, less
    the extra spread of a stop fill."""
    ex, r = hand_run({21: (100.0, 101.2, 99.8), 22: (100.5, 100.6, 99.9)}, LONG20)
    assert ex.entries.bar.tolist() == [20] and ex.entries.stop_level.tolist() == [97.0]
    assert ex.entries.target_level.tolist() == [103.0] and np.isnan(ex.entries.stop_dist).all()
    assert np.flatnonzero(np.isfinite(ex.tighten_long)).tolist() == [21] and ex.tighten_long[21] == 97.0
    assert np.flatnonzero(ex.tighten_be).tolist() == [21] and np.isfinite(ex.tighten_short).sum() == 0
    tr = r.trades
    assert len(tr) == 1 and tr.side[0] == 1 and tr.entry_time[0] == at(21) and tr.entry[0] == pytest.approx(100.02)
    assert tr.reason[0] == "stop" and tr.exit_time[0] == at(22, 45) and tr.exit[0] == pytest.approx(100.02 - SP)
    assert tr.risk[0] == pytest.approx(100.02 - 97.0) and r.counts["tighten_rows"] == 1
    # the BE level acts from the bar AFTER the touch: a dip to 99.0 inside bar 21 is no stop (only 97 protects it
    # there), and above the fill from bar 22 on the trade runs to the window's end
    spec = {21: (100.0, 101.2, 99.0), **{b: (100.5, 100.6, 100.1) for b in range(22, 40)}}
    ex2, r2 = hand_run(spec, LONG20)
    assert len(r2.trades) == 1 and r2.trades.reason[0] == "end" and r2.counts["tighten_rows"] == 1
    # back at 100.0 from bar 23: the open of bar 23 is already through the break-even level: a gap stop there
    ex3, r3 = hand_run({21: (100.0, 101.2, 99.0), 22: (100.5, 100.6, 100.1)}, LONG20)
    assert r3.trades.reason[0] == "gap stop" and r3.trades.exit_time[0] == at(23)
    assert r3.trades.exit[0] == pytest.approx(100.0 - SP)


def test_c_snp_m_tp2_moves_the_stop_to_tp1_and_one_bar_touching_both_moves_it_once():
    # TP1 on bar 21, TP2 on bar 23: break-even from 22:00, TP1 from 24:00; bar 24's low 100.9 stops it at TP1
    ex, r = hand_run({21: (100.0, 101.2, 99.8), 22: (101.0, 101.5, 100.5), 23: (101.5, 102.2, 101.2),
                      24: (101.6, 101.7, 100.9)}, LONG20)
    assert np.flatnonzero(np.isfinite(ex.tighten_long)).tolist() == [21, 23]
    assert ex.tighten_long[23] == 101.0 and np.flatnonzero(ex.tighten_be).tolist() == [21]
    tr = r.trades
    assert len(tr) == 1 and tr.reason[0] == "stop" and tr.exit_time[0] == at(24, 45)
    assert tr.exit[0] == pytest.approx(101.0 - SP) and r.counts["tighten_rows"] == 2
    # one bar touching TP1 and TP2 first: one row, TP1 with tighten_be (the tighter of TP1 and the fill)
    ex, r = hand_run({21: (100.0, 102.3, 99.8), 22: (101.5, 101.6, 100.9)}, LONG20)
    assert np.flatnonzero(np.isfinite(ex.tighten_long)).tolist() == [21] and ex.tighten_long[21] == 101.0
    assert bool(ex.tighten_be[21])
    assert r.trades.reason[0] == "stop" and r.trades.exit[0] == pytest.approx(101.0 - SP)
    # TP3 is the harness's target: touched inside bar 21, the position closes there at 103 (no step acts)
    ex, r = hand_run({21: (100.0, 103.4, 99.8)}, LONG20)
    assert r.trades.reason[0] == "target" and r.trades.exit[0] == pytest.approx(103.0)
    assert r.trades.exit_time[0] == at(21, 30) and r.counts["tighten_rows"] == 0


def test_c_snp_m_a_newer_same_side_label_drives_the_step_stops_and_is_counted_busy():
    """6.4: "When a same-side label was ignored while busy, the newer label's plan drives the step stops". The
    long of bar 20 keeps its stop (97) and TP3 (103); from bar 23 on the plan of bar 22's label drives: bar 23 touches
    the old TP1 (101) but not the new one (102.5), so nothing moves; bar 24 touches the new TP1: break-even (the new
    plan's stop 99 with tighten_be: the tighter of 99 and the fill); bar 25's dip stops it at the fill."""
    labels = {20: (1, 97.0, 101.0, 102.0, 103.0), 22: (1, 99.0, 102.5, 104.0, 105.5)}
    spec = {21: (100.0, 100.4, 99.8), 22: (100.2, 100.6, 99.9), 23: (101.0, 101.5, 100.5),
            24: (101.5, 102.6, 101.0), 25: (101.0, 101.2, 99.95)}
    ex, r = hand_run(spec, labels)
    assert np.flatnonzero(np.isfinite(ex.tighten_long)).tolist() == [24] and ex.tighten_long[24] == 99.0
    assert bool(ex.tighten_be[24])
    tr = r.trades
    assert len(tr) == 1 and r.counts["busy"] == 1                           # reading 6: the n_busy count
    assert tr.risk[0] == pytest.approx(100.02 - 97.0) and tr.reason[0] == "stop"
    assert tr.exit_time[0] == at(25, 45) and tr.exit[0] == pytest.approx(100.02 - SP)
    # had the old plan kept driving, bar 23 would have moved the stop to break-even and bar 24 to TP1 (101)
    assert S.scores3(r)["n_busy"] == 1


def test_c_snp_m_short_side_the_opposite_label_and_long_only():
    # a short label alone: the mirror (the fill at the bid, 100.0; TP1 99 touched on bar 21; break-even from 22:00)
    short = {20: (-1, 103.0, 99.0, 98.0, 97.0)}
    ex, r = hand_run({21: (100.0, 100.3, 98.8), 22: (99.5, 100.1, 99.4)}, short)
    assert ex.entries.side.tolist() == [-1] and ex.tighten_short[21] == 103.0 and bool(ex.tighten_be[21])
    tr = r.trades
    assert tr.entry[0] == pytest.approx(100.0) and tr.reason[0] == "stop" and tr.exit_time[0] == at(22, 30)
    assert tr.exit[0] == pytest.approx(100.0 + SP)               # the ask high crossed 100.0; one extra spread
    # LO: a short label opens nothing
    ex, r = hand_run({21: (100.0, 100.3, 98.8), 22: (99.5, 100.1, 99.4)}, short, side="LO")
    assert len(ex.entries.bar) == 0 and len(r.trades) == 0
    # a long, then a short label at bar 23: out at the next open (24:00, the bid 100.4) and, on LS, short there with
    # the short's own plan; its TP1 (99.5) touched on bar 24 moves its stop to its fill (100.4) from 25:00
    labels = {20: (1, 97.0, 101.0, 102.0, 103.0), 23: (-1, 103.5, 99.5, 98.5, 97.5)}
    spec = {21: (100.0, 100.4, 99.8), 22: (100.2, 100.6, 99.9), 23: (100.5, 100.8, 100.1), 24: (100.4, 100.6, 99.4),
            25: (100.0, 100.5, 99.9)}
    ex, r = hand_run(spec, labels)
    tr = r.trades
    assert tr.side.tolist() == [1, -1] and tr.reason[0] == "signal" and tr.exit_time[0] == at(24)
    assert tr.exit[0] == pytest.approx(100.4) and tr.entry_time[1] == at(24) and tr.entry[1] == pytest.approx(100.4)
    assert tr.risk[1] == pytest.approx(103.5 - 100.4)
    assert ex.tighten_short[24] == 103.5 and tr.reason[1] == "stop" and tr.exit[1] == pytest.approx(100.4 + SP)
    ex, r = hand_run(spec, labels, side="LO")
    assert r.trades.side.tolist() == [1] and r.trades.reason[0] == "signal" and r.trades.exit_time[0] == at(24)


def test_c_snp_m_drops_an_entry_whose_fill_is_at_or_beyond_a_level_and_it_makes_nothing_busy():
    """4.1: an entry whose fill is at or beyond its stop, or at or beyond its target, is dropped; it opens nothing,
    so the next label enters."""
    labels = {20: (1, 97.0, 100.005, 100.008, 100.01), 23: (1, 97.0, 101.0, 102.0, 103.0)}
    ex, r = hand_run({}, labels)
    assert r.counts["dropped_target"] == 1 and r.counts["busy"] == 0
    assert r.trades.bar.tolist() == [23] and r.trades.entry_time[0] == at(24)
    labels = {20: (1, 100.03, 101.0, 102.0, 103.0), 23: (1, 97.0, 101.0, 102.0, 103.0)}
    ex, r = hand_run({}, labels)
    assert r.counts["dropped_stop"] == 1 and r.trades.bar.tolist() == [23]


def test_c_the_base_set_follows_the_videos_protocol():
    """4.2 on SNP|1H|F0|X0|S2: a long at bar 20's label (stop 2 x ATR(14) = 2.0 from the fill), the same-side label
    of bar 22 ignored (busy), the short label of bar 25 closes it at the next open and reverses it (LS), the long label
    of bar 30 closes the short and reverses again; on LO the short label only closes the long."""
    labels = {20: (1, 97.0, 101.0, 102.0, 103.0), 22: (1, 97.0, 101.0, 102.0, 103.0),
              25: (-1, 103.0, 99.0, 98.0, 97.0), 30: (1, 97.0, 101.0, 102.0, 103.0)}
    ex, r = hand_run({}, labels, rule="SNP")
    assert ex.entries.bar.tolist() == [20, 22, 25, 30] and np.allclose(ex.entries.stop_dist, 2.0)
    assert np.flatnonzero(ex.exit_long).tolist() == [25] and np.flatnonzero(ex.exit_short).tolist() == [20, 22, 30]
    tr = r.trades
    assert tr.side.tolist() == [1, -1, 1] and tr.bar.tolist() == [20, 25, 30] and r.counts["busy"] == 1
    assert tr.reason.tolist()[:2] == ["signal", "signal"] and tr.entry_time[1] == tr.exit_time[0] == at(26)
    assert tr.risk.tolist()[:2] == pytest.approx([2.0, 2.0]) and np.allclose(tr.r, tr.r14)     # S2: R is R14
    ex, r = hand_run({}, labels, rule="SNP", side="LO")
    assert ex.entries.bar.tolist() == [20, 22, 30] and ex.exit_short is None
    assert r.trades.side.tolist() == [1, 1] and r.trades.exit_time[0] == at(26) and r.counts["busy"] == 1
    # a stop: 2 x ATR(14) below the fill (98.02); bar 21's low 97.9 takes it
    ex, r = hand_run({21: (100.0, 100.4, 97.9)}, {20: LONG20[20]}, rule="SNP")
    assert r.trades.reason[0] == "stop" and r.trades.exit[0] == pytest.approx(98.02 - SP)


@pytest.mark.parametrize("rule,tf,symbol", [("SNP-A", "1H", GOLD), ("SNP-AA", "1D", GOLD), ("SNP-A", "1D", BTC),
                                             ("SNP-V1", "4H", GOLD), ("SNP-2020", "4H", BTC), ("SNP-NY", "4H", GOLD),
                                             ("SNP-TICK", "4H", BTC)])
def test_c_the_label_variants_trade_their_labels_by_the_videos_protocol(rule, tf, symbol):
    """SNP-A, SNP-AA, SNP-V1, SNP-2020, SNP-NY and SNP-TICK differ from SNP only in the labels the port prints for them
    (section d); given labels, each trades them as 4.2 says: a long at bar 20's label with S2 (2 x ATR(14) = 2.0), the
    short label of bar 25 closes it at the next open and reverses it (LS) or only closes it (LO)."""
    labels = {20: (1, 97.0, 101.0, 102.0, 103.0), 25: (-1, 103.0, 99.0, 98.0, 97.0)}
    ex, r = hand_run({}, labels, rule=rule, tf=tf, symbol=symbol)
    tr = r.trades
    assert tr.side.tolist() == [1, -1] and tr.bar.tolist() == [20, 25] and tr.reason[0] == "signal"
    assert tr.exit_time[0] == tr.entry_time[1] == at(26, 0, tf) and tr.risk.tolist() == pytest.approx([2.0, 2.0])
    assert tr.entry[0] == pytest.approx(100.0 + SP) and tr.entry[1] == pytest.approx(100.0)   # the ask / the bid
    ex, r = hand_run({}, labels, rule=rule, side="LO", tf=tf, symbol=symbol)
    assert r.trades.side.tolist() == [1] and r.trades.exit_time[0] == at(26, 0, tf)


def test_c_the_exit_variants_xt2_xt3_xbe():
    """4.5 on the 4H exit rows (hand-built 4H bars, ATR(14) 1.0, so 1R = 2.0 from the fill 100.02): XT2 / XT3 a
    target 2 / 3 x the initial risk from the fill; XBE the stop to the fill once the bid high has gone 1R in favour,
    inside an M1 bar, from the next M1 bar."""
    for x, reason, level in (("XT2", "target", 104.02), ("XT3", "end", None)):
        ex, r = hand_run({21: (100.0, 104.5, 99.8)}, LONG20, rule="SNP", exit=x, tf="4H")
        assert ex.entries.target_r.tolist() == [C.TARGET_R[x]] and r.trades.reason[0] == reason
        if level is not None:
            assert r.trades.exit[0] == pytest.approx(level) and r.trades.r[0] == pytest.approx(2.0)
            assert r.trades.exit_time[0] == at(21, 30, "4H")
    # the 1R move at minute 30 of bar 21 moves the stop to 100.02 from minute 31, whose open (100.0) is through it
    ex, r = hand_run({21: (100.0, 102.5, 99.8)}, LONG20, rule="SNP", exit="XBE", tf="4H")
    assert ex.entries.be_r.tolist() == [1.0] and r.trades.reason[0] == "gap stop"
    assert r.trades.exit_time[0] == at(21, 31, "4H") and r.trades.exit[0] == pytest.approx(100.0 - SP)
    # with the price at 101 after the move, the dip of minute 45 takes the break-even stop inside its M1 bar
    ex, r = hand_run({21: (100.0, 102.5, 99.8, 101.0)}, LONG20, rule="SNP", exit="XBE", tf="4H")
    assert r.trades.reason[0] == "stop" and r.trades.exit_time[0] == at(21, 45, "4H")
    assert r.trades.exit[0] == pytest.approx(100.02 - SP)
    ex, r = hand_run({21: (100.0, 102.0, 99.8, 101.0)}, LONG20, rule="SNP", exit="XBE", tf="4H")
    assert r.trades.reason[0] == "end"                                    # 102.0 < 102.02: no move, no stop


def test_c_sa_stops_at_twice_the_presets_atr_and_snp_x_trades_every_cross():
    ex, r = hand_run({21: (100.0, 100.4, 96.9)}, LONG20, rule="SNP", stop="SA", atr=1.5, tf="4H")
    assert ex.entries.stop_dist.tolist() == [3.0] and r.trades.reason[0] == "stop"      # 2 x the port's ATR
    assert r.trades.exit[0] == pytest.approx(100.02 - 3.0 - SP) and r.trades.risk[0] == pytest.approx(3.0)
    assert r.trades.r14[0] == pytest.approx(r.trades.pnl[0] / (r.m.k * 2.0))            # R14 on 2 x ATR(14) = 2
    ex, r = hand_run({}, labels=LONG20, rule="SNP-X", crosses={18: 1, 25: -1, 31: 1})
    assert ex.entries.bar.tolist() == [18, 25, 31] and r.trades.side.tolist() == [1, -1, 1]   # the crosses, not
    assert r.trades.exit_time[0] == at(26) and r.trades.entry_time[1] == at(26)               # the label of bar 20


# ───────────────────────────── (d) the port on synthetic markets ─────────────────────────────

def expected_port(ctx, tf, rule):
    """The port called directly with the rule's inputs (6.4), written out here: the data start as no start limit
    (start = 1970), the grade filter, evidence v1, the script's 2020-01-01, the 17:00 New York VWAP day, the volume
    (tick for SNP-TICK, 2.3's otherwise) and the market's tick."""
    b = ctx.bars(tf)
    vol = ctx.volume(tf, "tick") if rule == "SNP-TICK" else ctx.volume(tf)
    kw = {"start": 0}
    if rule == "SNP-A":
        kw["grade_filter"] = "A+ Only"
    if rule == "SNP-AA":
        kw["grade_filter"] = "A+ and A"
    if rule == "SNP-V1":
        kw["evidence_model"] = "v1 legacy"
    if rule == "SNP-2020":
        kw["start"] = "2020-01-01 00:00"
    if rule == "SNP-NY":
        kw["vwap_anchor"] = PS.day_anchor(b.t, "America/New_York", 17)
    return PS.ps(b.o, b.h, b.l, b.c, np.asarray(vol, np.float64), t=b.t, tc=b.tc, tf_seconds=tf,
                 mintick=TICK[ctx.symbol], **kw)


CASES = [(GOLD, tf, "SNP") for tf in TFS] + [(GOLD, tf, r) for tf in TFS for r in ("SNP-A", "SNP-AA")] + \
        [(GOLD, "4H", r) for r in ("SNP-V1", "SNP-2020", "SNP-NY")] + \
        [(BTC, "4H", r) for r in ("SNP", "SNP-TICK", "SNP-V1", "SNP-2020")] + [(BTC, "1H", "SNP-A")]


@pytest.mark.parametrize("symbol,tf,rule", CASES)
def test_d_every_rule_trades_the_ports_labels_with_its_own_inputs(gold, btc, symbol, tf, rule):
    ctx = gold if symbol == GOLD else btc
    want = expected_port(ctx, tf, rule)
    for side in SIDES:
        v = row(symbol, tf, rule, side)
        ex = RP.build(v, ctx)
        assert np.array_equal(ex.buy, want["signal"] == 1) and np.array_equal(ex.sell, want["signal"] == -1)
        cand = (want["signal"] == 1) | ((want["signal"] == -1) if side == "LS" else False)
        a = np.asarray(ctx.atr(tf, 14))
        ok = cand & np.isfinite(a) & (a > 0)
        assert np.array_equal(ex.entries.bar, np.flatnonzero(ok))             # F0: every label with an ATR(14)
        assert np.array_equal(ex.entries.side, want["signal"][ok].astype(np.int64))
        assert np.allclose(ex.entries.stop_dist, 2.0 * a[ok])                  # S2 (4.2 step 3)
        assert np.array_equal(ex.exit_long, want["signal"] == -1)              # exits unfiltered (reading 3)
    assert (want["signal"] != 0).sum() >= (1 if tf == "1D" else 5)


def test_d_snp_x_is_the_presets_ema_cross_alone(gold, btc):
    for ctx, tf, fast, slow in ((gold, "1H", 9, 21), (gold, "4H", 13, 34), (gold, "1D", 13, 34), (btc, "1H", 9, 21)):
        c = ctx.bars(tf).c
        ef, es = I.ema(c, fast, seed="first"), I.ema(c, slow, seed="first")
        ex = RP.build(row(ctx.symbol, tf, "SNP-X"), ctx)
        assert np.array_equal(ex.buy, I.crossover(ef, es)) and np.array_equal(ex.sell, I.crossunder(ef, es)), tf
        ev = np.flatnonzero(ex.buy | ex.sell)
        assert len(ev) >= 8 and np.all(np.diff(np.where(ex.buy[ev], 1, -1)) != 0)      # every cross; they alternate
        labels = np.flatnonzero(RP.build(row(ctx.symbol, tf, "SNP"), ctx).buy)
        assert len(ev) > len(labels)                                                     # no checklist


def test_d_the_start_date_the_vwap_day_and_the_grades_where_the_porting_notes_say_they_change_nothing(gold):
    b4 = gold.bars("4H")
    base = RP.build(row(GOLD, "4H", "SNP"), gold)
    s20 = RP.build(row(GOLD, "4H", "SNP-2020"), gold)
    cut = int(np.searchsorted(b4.t, M.s_of("2020-01-01")))
    assert not (s20.buy[:cut] | s20.sell[:cut]).any() and (base.buy[:cut] | base.sell[:cut]).any()
    ny = RP.build(row(GOLD, "4H", "SNP-NY"), gold)                   # porting/ps.md section 8, finding 2
    assert np.array_equal(PS.day_anchor(b4.t, "America/New_York", 17), PS.day_anchor(b4.t))
    assert np.array_equal(ny.buy, base.buy) and np.array_equal(ny.sell, base.sell)
    for tf in ("4H", "1D"):                                          # finding 3: on Swing "A+ and A" is the preset's
        aa, sn = RP.build(row(GOLD, tf, "SNP-AA"), gold), RP.build(row(GOLD, tf, "SNP"), gold)
        assert np.array_equal(aa.buy, sn.buy) and np.array_equal(aa.sell, sn.sell)
    aa, sn = RP.build(row(GOLD, "1H", "SNP-AA"), gold), RP.build(row(GOLD, "1H", "SNP"), gold)
    assert not np.array_equal(aa.buy | aa.sell, sn.buy | sn.sell)
    a1 = RP.build(row(GOLD, "1H", "SNP-A"), gold)
    assert (a1.buy | a1.sell).sum() < (sn.buy | sn.sell).sum()


def test_d_each_market_trades_on_its_own_tick(gold, btc, claim_ctx):
    """6.4 / 6.11: the tick is 10^-digits of each market's contract (``ctx.mk.tick``); the plan's levels lie on it,
    and the same bars on another tick give other plans."""
    for ctx in [gold, btc] + [claim_ctx[s] for s in CLAIMS]:
        s = ctx.symbol
        assert ctx.mk.tick == TICK[s]
        tf = "4H"
        out = RP.port_outputs(ctx, tf)
        want = expected_port(ctx, tf, "SNP")
        assert np.array_equal(out["signal"], want["signal"])
        lab = np.flatnonzero(out["signal"] != 0)
        assert len(lab) >= 2, s
        for k in ("trade_initial_stop", "trade_tp1", "trade_tp3"):
            x = np.asarray(out[k])[lab]
            assert np.allclose(np.round(x / TICK[s]) * TICK[s], x, rtol=0, atol=TICK[s] * 1e-6), (s, k)
        b = ctx.bars(tf)
        other = PS.ps(b.o, b.h, b.l, b.c, np.asarray(ctx.volume(tf), float), t=b.t, tc=b.tc, tf_seconds=tf,
                      mintick=TICK[s] * 10, start=0)
        assert not np.array_equal(other["plan_stop_long"], want["plan_stop_long"], equal_nan=True), s
        for v in RP.variants(s) if s in CLAIMS else ():
            ex = RP.build(v, ctx)
            assert np.array_equal(ex.buy, want["signal"] == 1) and np.array_equal(ex.sell, want["signal"] == -1)


@pytest.mark.parametrize("tf", TFS)
def test_d_snp_m_entries_carry_the_labels_plan_and_its_step_stops(gold, tf):
    out = RP.port_outputs(gold, tf)
    b = gold.bars(tf)
    for side in SIDES:
        ex = RP.build(row(GOLD, tf, "SNP-M", side, "F0", "XP", "SP"), gold)
        e = ex.entries.bar
        assert len(e) >= 1 and np.all(np.asarray(out["signal"])[e] != 0)
        assert np.array_equal(ex.entries.stop_level, np.asarray(out["trade_initial_stop"])[e])
        assert np.array_equal(ex.entries.target_level, np.asarray(out["trade_tp3"])[e])
        st = RP.step_stops(out["signal"], out["trade_initial_stop"], out["trade_tp1"], out["trade_tp2"], b.h, b.l,
                           TICK[GOLD])
        assert np.array_equal(ex.tighten_long, st["tighten_long"], equal_nan=True)
        if side == "LS":
            assert np.array_equal(ex.tighten_short, st["tighten_short"], equal_nan=True)
        else:
            assert ex.tighten_short is None and ex.exit_short is None
    # every step row lies after its label and before the next one, on the label's side
    sig = np.asarray(out["signal"])
    lab = np.flatnonzero(sig != 0)
    for arr, d in ((st["tighten_long"], 1), (st["tighten_short"], -1)):
        for i in np.flatnonzero(np.isfinite(arr)):
            prev = lab[lab < i]
            assert len(prev) and sig[prev[-1]] == d


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_d_every_family_runs_and_scores_through_the_shim_at_three_costs(gold, btc, symbol):
    """One row of each family of 6.4 on each symbol through ``run_exec3`` and ``scores3`` at x1.0, x1.5 and x2.0: the
    trades are decided at the rows' event bars, R14 is finite, the events count is the shim's (4.6), and SNP-M's step
    stops act."""
    ctx = gold if symbol == GOLD else btc
    a, z = window_of(symbol)
    rows = [row(symbol, "4H", "SNP", "LS", "E200"), row(symbol, "4H", "SNP", "LO", "F0", "XT2"),
            row(symbol, "4H", "SNP-M", "LS", "F0", "XP", "SP"), row(symbol, "1H", "SNP-M", "LO", "F0", "XP", "SP"),
            row(symbol, "1H", "SNP-A"), row(symbol, "4H", "SNP-X", "LO"),
            row(symbol, "4H", "SNP", "LS", "F0", "X0", "SA"),
            row(symbol, "4H", "SNP-V1"), row(symbol, "1H", "SNP", "LS", "STH"), row(symbol, "1D", "SNP-X")]
    rows.append(row(symbol, "4H", "SNP-NY" if symbol == GOLD else "SNP-TICK", "LO"))
    tighten = 0
    for v in rows:
        ex = RP.build(v, ctx)
        x1 = None
        for cost in S.COSTS:
            r = S.run_exec3(ctx.mk, ex, a, z, cost)
            sc = S.scores3(r, x1=x1 if cost == 2.0 else None, inputs=C.score_inputs(ex))
            if cost == 1.0:
                x1 = r
                assert sc["events"] == C.events_in(ex, ctx.bars(v.tf), a, z)
                if v.params["exit"] == "XP":
                    tighten += sc["n_tighten_rows"]
            tr = r.trades
            assert np.isfinite(tr.r14).all() and set(tr.bar) <= set(ex.event_bars.tolist())
            assert all(int(ex.buy[b]) if d == 1 else int(ex.sell[b]) for b, d in zip(tr.bar, tr.side))
        assert sc["trades"] >= (0 if v.tf == "1D" else 1), v.id
    assert tighten >= 1


def test_d_btcs_two_volume_sources(btc):
    """2.3: SNP reads Binance volume, SNP-TICK Exness tick volume; the synthetic klines differ from the tick counts,
    and so do the labels."""
    sn, tk = RP.build(row(BTC, "4H", "SNP"), btc), RP.build(row(BTC, "4H", "SNP-TICK"), btc)
    assert not np.array_equal(sn.buy | sn.sell, tk.buy | tk.sell)
    assert not np.array_equal(np.asarray(btc.volume("4H")), np.asarray(btc.volume("4H", "tick")))
    # SNP-X reads no volume: the same crosses on a context that could not give Binance volume at all
    bare = market(700, 5, "2019-07-01", BTC)
    bare._binance, bare.klines = None, None
    ctx = S.Context3(bare)
    ex = RP.build(row(BTC, "4H", "SNP-X"), ctx)
    assert np.array_equal(ex.buy, RP.build(row(BTC, "4H", "SNP-X"), btc).buy)
    with pytest.raises(ValueError):                    # the labels need the klines load3 sets (2.3)
        RP.build(row(BTC, "4H", "SNP"), ctx)


def test_d_main_signal_warm_and_the_label_table(gold):
    for tf in TFS:
        buy, sell = RP.main_signal(gold, tf)
        ex = RP.build(row(GOLD, tf, "SNP"), gold)
        assert np.array_equal(buy, ex.buy) and np.array_equal(sell, ex.sell) and not buy.flags.writeable
    fresh = S.Context3(gold.mk)
    RP.warm(fresh, RP.variants(GOLD))
    n = len(fresh.cache)
    for v in RP.variants(GOLD):
        RP.build(v, fresh)
    assert len(fresh.cache) == n                       # warm computed everything build reads
    with pytest.raises(ValueError):
        RP.warm(fresh, RP.variants(BTC))
    t = RP.label_table(gold, "4H")
    out = RP.port_outputs(gold, "4H")
    assert len(t) == int((out["signal"] != 0).sum()) and set(t.side) <= {1, -1}
    assert (t.reentry.sum() >= 1) and np.all(np.where(t.side == 1, t.stop < t.tp1, t.stop > t.tp1))


# ───────────────────────────── (e) causality (7.5 item 2) ─────────────────────────────

CAUSAL = [(GOLD, "1H", "SNP", "LS", "STH", "X0", "S2"), (GOLD, "1H", "SNP-A", "LO", "F0", "X0", "S2"),
          (GOLD, "1H", "SNP-M", "LO", "F0", "XP", "SP"), (GOLD, "4H", "SNP", "LS", "E200", "XT2", "S2"),
          (GOLD, "4H", "SNP", "LO", "F0", "XBE", "S2"), (GOLD, "4H", "SNP-M", "LS", "F0", "XP", "SP"),
          (GOLD, "4H", "SNP", "LS", "F0", "X0", "SA"), (GOLD, "4H", "SNP-V1", "LS", "F0", "X0", "S2"),
          (GOLD, "4H", "SNP-2020", "LO", "F0", "X0", "S2"), (GOLD, "4H", "SNP-NY", "LS", "F0", "X0", "S2"),
          (GOLD, "4H", "SNP-AA", "LS", "F0", "X0", "S2"), (GOLD, "1D", "SNP", "LS", "D50", "X0", "S2"),
          (GOLD, "1D", "SNP-M", "LS", "F0", "XP", "SP"), (GOLD, "1D", "SNP-X", "LO", "F0", "X0", "S2"),
          (BTC, "4H", "SNP-TICK", "LS", "F0", "X0", "S2"), (BTC, "4H", "SNP", "LS", "F2-1D", "X0", "S2"),
          (BTC, "1H", "SNP-X", "LS", "F0", "X0", "S2"), (BTC, "4H", "SNP-M", "LS", "F0", "XP", "SP")]


@pytest.mark.parametrize("symbol,tf,rule,side,filt,exit,stop", CAUSAL)
def test_e_every_rule_is_causal(gold, btc, symbol, tf, rule, side, filt, exit, stop):
    ctx = gold if symbol == GOLD else btc
    v = row(symbol, tf, rule, side, filt, exit, stop)
    ex = RP.build(v, ctx)
    entries = ex.entries.bar.tolist()
    assert entries, v.id
    C.assert_causal(ctx.mk, lambda c: RP.build(v, c), samples=3)
    C.assert_causal(ctx.mk, lambda c: RP.build(v, c), at=entries[:3] + entries[-2:])


@pytest.mark.parametrize("symbol", CLAIMS)
def test_e_the_claim_market_rows_are_causal(claim_ctx, symbol):
    ctx = claim_ctx[symbol]
    for v in RP.variants(symbol):
        C.assert_causal(ctx.mk, lambda c: RP.build(v, c), samples=2)


def test_e_a_planted_one_bar_peek_in_the_step_stops_is_caught(gold):
    """The truncation test is sharp on SNP-M's own arrays: the same row with its step stops known one bar early (the
    row of bar b moved to b - 1) changes decisions when the bars after b - 1 are removed."""
    v = row(GOLD, "4H", "SNP-M", "LS", "F0", "XP", "SP")

    def peek(c):
        p = RP.snp_m_plan(c, "4H")
        sh = lambda a, fill: np.concatenate((np.asarray(a)[1:], [fill]))      # noqa: E731
        plan = C.Plan(stop=p.stop, target=p.target, tighten_long=sh(p.tighten_long, NAN),
                      tighten_short=sh(p.tighten_short, NAN), tighten_be=sh(p.tighten_be, False))
        return C.exec_of(c, v, *RP.main_signal(c, "4H"), plan=plan)
    st = RP.snp_m_plan(gold, "4H")
    trig = np.flatnonzero(np.isfinite(st.tighten_long) | np.isfinite(st.tighten_short))
    trig = trig[(trig > 1) & (trig < len(gold.bars("4H")) - 2)][:4]
    assert len(trig)
    bad = C.truncation_check(gold.mk, peek, at=(trig - 1).tolist())
    assert any(m.what.startswith("tighten") for m in bad)
    assert not C.truncation_check(gold.mk, lambda c: RP.build(v, c), at=(trig - 1).tolist())


# ───────────────────────────── (f) the real markets (7.5 item 2): opt-in, through heavy.sh ────────────────────────────

REAL_ROWS = {GOLD: [("1H", "SNP", "LS", "STH", "X0", "S2"), ("4H", "SNP-M", "LS", "F0", "XP", "SP"),
                    ("4H", "SNP-NY", "LO", "F0", "X0", "S2"), ("1D", "SNP-X", "LS", "F0", "X0", "S2")],
             BTC: [("4H", "SNP", "LS", "E200", "X0", "S2"), ("4H", "SNP-TICK", "LS", "F0", "X0", "S2"),
                   ("1H", "SNP-M", "LO", "F0", "XP", "SP"), ("1D", "SNP-A", "LS", "F0", "X0", "S2")]}


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_f_real_markets_truncation_at_sampled_bars(symbol):
    """7.5 item 2 at sampled bars of the real markets (``load3``: the data start to 2026-11-13): each row's decisions at
    a bar are unchanged when the bars after it are removed. Opt-in (``TRADEIQ3_REAL_PS=1``), through the agents'
    memory lock; ``values=False``, so a failure says only that it failed (PREREG 3.4, 11 item 9), and any other error,
    ``load3``'s included, is reported by its type only: once, after the loop and outside every ``except`` block, with
    no traceback (no argument of a frame, which would show the bars of the whole span) and nothing chained. A missing
    store skips."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real markets: run through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")
    failed = []
    try:
        mk = S.load3(symbol)
    except FileNotFoundError:           # its message names store months: a skip prints none of it
        pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    except Exception as e:              # noqa: BLE001 - report the kind only: no detail about the real bars
        failed.append(f"load3 ({type(e).__name__})")
    else:
        for tokens in REAL_ROWS[symbol]:
            v = row(symbol, *tokens)
            try:
                C.assert_causal(mk, lambda c, v=v: RP.build(v, c), values=False, samples=3)
            except AssertionError:
                failed.append(v.id)
            except Exception as e:      # noqa: BLE001 - report the kind only: no detail about the real bars
                failed.append(f"{v.id} ({type(e).__name__})")
        del mk
    if failed:                          # outside the handlers: nothing chained, no traceback, no funcargs
        pytest.fail(f"{symbol}: the truncation check failed for {', '.join(failed)} (values=False: nothing more is "
                    "printed; PREREG 3.4, 11 item 9)", pytrace=False)


# ───────────────────────────── (g) words ─────────────────────────────

def test_g_every_row_is_described():
    """Every row in words (FINALISTS.md): the script and its inputs, the timeframe, and ``C.describe_row``'s side,
    stop, exit and filter; rows that differ only in their rule read differently."""
    seen = {}
    for s in (GOLD, BTC) + CLAIMS:
        for v in RP.variants(s):
            d = RP.describe(v)
            p = v.params
            assert d.startswith(("Precision Sniper", "SNP-X")) and f"on {v.tf} bars" in d
            assert C.EXIT_WORDS[p["exit"]] in d and C.STOP_WORDS[p["stop"]] in d and C.SIDE_WORDS[p["side"]] in d
            if p["filter"] != "F0":
                assert C.FILTER_WORDS[p["filter"]] in d
            seen.setdefault((s, v.tf, p["side"], p["filter"], p["exit"], p["stop"]), []).append(d)
            if p["rule"] == "SNP-X":
                assert "every cross" in d and "data start" not in d
            else:
                assert ("data start" in d) == (p["rule"] != "SNP-2020") and ("2020-01-01" in d)
            words = {"SNP-A": "\"A+ Only\"", "SNP-AA": "\"A+ and A\"", "SNP-V1": "evidence model v1",
                     "SNP-NY": "17:00 New York", "SNP-TICK": "Exness tick volume", "SNP-M": "TP1 is first touched"}
            for rule, word in words.items():
                if rule == "SNP-TICK" and p["rule"] == rule:
                    assert word in d
                elif rule != "SNP-TICK":
                    assert (word in d) == (p["rule"] == rule), (v.id, word)
    assert all(len(set(ds)) == len(ds) for ds in seen.values())
    assert "Swing: EMAs 13 / 34 / 89" in RP.describe(row(GOLD, "4H", "SNP"))
    assert "Default: EMAs 9 / 21 / 55" in RP.describe(row(GOLD, "1H", "SNP"))
    assert "no VWAP" in RP.describe(row(GOLD, "1D", "SNP")) and "Binance" in RP.describe(row(BTC, "1H", "SNP"))
    assert "ATR(20)" in RP.describe(row(GOLD, "4H", "SNP", "LS", "F0", "X0", "SA"))
    assert "EMA(13)" in RP.describe(row(BTC, "1D", "SNP-X")) and "EMA(21)" in RP.describe(row(BTC, "1H", "SNP-X"))


# ───────────────────────────── (h) the claim extras (8.2, 8.3, 8.4, 7.12) ─────────────────────────────

class Evidence:
    """A synthetic claims evidence, as the rule modules' extras read it: ``symbols``, ``context(symbol)``, ``windows``
    and ``span(window, symbol)`` (here the synthetic market's own span for the claims window)."""

    def __init__(self, contexts, spans, symbols=(GOLD, BTC), windows=("cw",)):
        self._ctx, self._spans, self.symbols, self.windows = contexts, spans, list(symbols), windows

    def context(self, symbol):
        return self._ctx[symbol]

    def span(self, window, symbol):
        return self._spans[window]


@pytest.fixture(scope="module")
def autumn():
    """Gold-like bars from mid-July to the end of October 2026 (synthetic; before 2026-11-13): the Swing preset's
    warm-up, then September and October 2026."""
    return S.Context3(market(115, 21, "2026-07-13", GOLD))


def test_h_the_episode_test_reads_a_friday_long_stopped_on_the_following_monday(autumn):
    """8.3 / reading C1: a long whose entry decision, the decision bar's close, lies on a Friday of October 2026 (UTC,
    [Friday 00:00, Saturday 00:00)) and whose stop fills inside the 1D bar of the following Monday (which holds gold's
    Sunday reopen). The boundary bars: the one opening on Thursday 20:00 closes on Friday 00:00, a Friday decision;
    the one opening on Friday 20:00 closes on Saturday 00:00 (it fills at Sunday's reopen), not a Friday decision."""
    b4, d1 = autumn.bars("4H"), autumn.bars("1D")
    days = pd.to_datetime(b4.t, unit="s", utc=True)
    fri = int(np.flatnonzero((days.dayofweek == 4) & (days.month == 10) & (days.hour == 12))[0])
    friday = days[fri].normalize()

    def trades(**kw):
        t = {"side": 1, "bar": fri, "reason": "stop", "exit_time": friday + pd.Timedelta(days=3, hours=3)}
        t.update(kw)
        return pd.DataFrame({k: [x] for k, x in t.items()})
    x = RP.episode42(trades(), b4, d1)
    assert x["holds"] and x["candidates"] == 1 and x["trade"] == 0
    assert RP.episode42(trades(exit_time=friday + pd.Timedelta(days=2, hours=23)), b4, d1)["holds"]   # Sunday's reopen
    assert RP.episode42(trades(reason="gap stop"), b4, d1)["holds"]
    for bad in (dict(side=-1), dict(reason="signal"), dict(reason="target"),
                dict(exit_time=friday + pd.Timedelta(days=4, hours=2)), dict(exit_time=friday + pd.Timedelta(hours=8)),
                dict(bar=fri - 6)):
        y = RP.episode42(trades(**bad), b4, d1)
        assert not y["holds"] and y["trade"] is None, bad
    assert RP.episode42(trades(side=-1), b4, d1)["candidates"] == 0
    assert RP.episode42(trades(reason="signal"), b4, d1)["candidates"] == 1           # a Friday long, not stopped
    assert RP.episode42(trades().iloc[:0], b4, d1) == {"candidates": 0, "holds": False, "trade": None}
    # the boundary bars of Friday 2 October 2026 (8.3: the entry decision is the decision bar's close)
    thu20 = int(np.flatnonzero(days == pd.Timestamp("2026-10-01 20:00", tz="UTC"))[0])
    fri20 = int(np.flatnonzero(days == pd.Timestamp("2026-10-02 20:00", tz="UTC"))[0])
    assert (int(b4.tc[thu20]), int(b4.tc[fri20])) == (M.s_of("2026-10-02"), M.s_of("2026-10-03"))
    monday = pd.Timestamp("2026-10-05 03:00", tz="UTC")
    reopen = pd.Timestamp("2026-10-04 23:00", tz="UTC")                               # gold's Sunday reopen
    x = RP.episode42(trades(bar=thu20, exit_time=monday), b4, d1)
    assert x == {"candidates": 1, "holds": True, "trade": 0}                           # decided on Friday 00:00
    assert RP.episode42(trades(bar=thu20, reason="gap stop", exit_time=reopen), b4, d1)["holds"]
    for xt, why in ((reopen, "gap stop"), (monday, "stop")):
        y = RP.episode42(trades(bar=fri20, reason=why, exit_time=xt), b4, d1)
        assert y == {"candidates": 0, "holds": False, "trade": None}, why           # decided on Saturday 00:00


def test_h_claim_42_runs_v_ps_on_the_window_and_cannot_be_tested_outside_october_2026(autumn):
    spans = {"cw": ("2026-09-01", "2026-11-01"), "e1": ("2018-11-13", "2021-01-01")}
    ev = Evidence({GOLD: autumn}, spans, windows=("cw", "e1"))
    rows = RP.claim42(ev)
    assert [r["window"] for r in rows] == ["cw", "e1"] and all(set(RP.CLAIM_KEYS) <= set(r) for r in rows)
    cw, e1 = rows
    assert e1["holds"] is None and e1["verdict"] == "cannot be tested here (the episode lies outside the window)"
    assert isinstance(cw["holds"], bool) and cw["rows"] == f"{GOLD}|4H|PS|SNP|LS|F0|X0|S2" and cw["class"] == "E"
    v = row(GOLD, "4H", "SNP")
    r = S.run_exec3(autumn.mk, RP.build(v, autumn), *spans["cw"], 1.0)              # the same run as the extra's
    want = RP.episode42(r.trades, autumn.bars("4H"), autumn.bars("1D"))
    assert cw["candidates"] == want["candidates"] and cw["holds"] is want["holds"]
    assert cw["verdict"] == ("holds" if want["holds"] else "does not hold") and len(r.trades) >= 1
    assert RP.claim42(Evidence({GOLD: autumn}, spans, symbols=(BTC,))) == []        # gold's episode only
    # reading C2 (8.1): every window but cw is information, and an e1 row's note says so
    assert cw["information"] is False and not cw["note"].startswith("information")
    assert e1["information"] is True and e1["note"] == "information (8.1: the claims on e1)"
    # after both freezes the same table on e1 is information: a window named e1 over a synthetic span inside dv
    got = RP.claim42(Evidence({GOLD: autumn}, {"e1": spans["cw"]}, windows=("e1",)))
    assert len(got) == 1 and got[0]["window"] == "e1" and got[0]["information"] is True
    assert got[0]["note"] == f"information (8.1: the claims on e1); {cw['note']}" and cw["note"]
    assert {k: x for k, x in got[0].items() if k not in ("window", "note", "information")} == \
        {k: x for k, x in cw.items() if k not in ("window", "note", "information")}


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


def test_h_claim_42_computes_nothing_on_a_sealed_window(autumn, folders):
    """PREREG 3.3 drives each claim extra with e0, e1, e2 and the forward window. No sealed window of gold holds
    October 2026, so claim 42's extra executes nothing there: before both freezes, as after, each gets one row that
    cannot be tested there, from the dates alone (the windows' own spans: the evidence gives none). Nothing ran: any
    ``run_exec3`` on these spans would raise SealedError while the seal is closed (checked here on e1)."""
    want = "cannot be tested here (the episode lies outside the window)"
    v = row(GOLD, "4H", "SNP")
    for frozen in (False, True):
        if frozen:
            freeze_both(folders)
        assert S.both_frozen() is frozen
        for w in ("e0", "e1", "e2", "fwd"):
            ev = SimpleNamespace(symbols=[GOLD], context=lambda s: autumn, windows=(w,))
            rows = RP.claim42(ev)
            assert len(rows) == 1 and rows[0]["window"] == w and rows[0]["holds"] is None, w
            assert rows[0]["verdict"] == want and rows[0]["start"] == rows[0]["end"] == "", w
            assert rows[0]["information"] is True, w                                 # reading C2 (8.1)
            assert (rows[0]["note"] == "information (8.1: the claims on e1)") is (w == "e1"), w
        if not frozen:
            with pytest.raises(S.SealedError):
                S.run_exec3(autumn.mk, RP.build(v, autumn), *S.window_span3("e1", GOLD), 1.0)


def test_h_the_pairs_and_the_code_facts():
    for s in (GOLD, BTC):
        p67 = RP.claim67_pairs(s)
        assert len(p67) == 6 and {a.split("|")[6] for a, _ in p67} == {"X0"}
        assert {b.split("|")[3] + "|" + b.split("|")[6] for _, b in p67} == {"SNP|XT2", "SNP|XT3", "SNP-M|XP"}
        assert all(a.split("|")[1] == b.split("|")[1] == "4H" and a.split("|")[4] == b.split("|")[4]
                   and b.split("|")[5] == "F0" for a, b in p67)
        pr = RP.pairs(s)
        assert len(pr) == 12 and all(b.split("|")[3:] == ["SNP", a.split("|")[4], "F0", "X0", "S2"] for a, b, _ in pr)
        assert {a.split("|")[3] for a, _, _ in pr} == {"SNP-X", "SNP-M"}
    assert RP.pairs("EURUSDm") == []
    assert all(RP.claim67_pairs(s) == [] for s in CLAIMS)                 # 8.2: claim 67 is graded on G and B
    facts = RP.code_facts()
    assert all(f["holds"] for f in facts) and "13 / 34" in facts[0]["code"] and len(facts) == 4


def test_h_the_code_facts_hold_on_the_ports_outputs(gold):
    """8.4 checked on the port: evidence v2's factor bits are the trend side, the trend slope, a structure break, the
    MACD histogram's acceleration, ADX / DI, a volume spike and the VWAP side (``RP.FACTOR_BITS``); the RSI is a gate
    code (6, an extreme) and no factor; on 4H the cross is EMA(13) over EMA(34)."""
    b = gold.bars("4H")
    out = PS.ps(b.o, b.h, b.l, b.c, np.asarray(gold.volume("4H"), float), t=b.t, tc=b.tc, tf_seconds="4H",
                mintick=TICK[GOLD], start=0)
    bits = np.asarray(out["bull_factors"], np.int64)
    bit = lambda i: (bits >> i) & 1 == 1                                                    # noqa: E731
    with np.errstate(invalid="ignore"):
        assert np.array_equal(bit(0), b.c - out["ema_trend"] > 0)
        assert np.array_equal(bit(1), out["trend_slope"] > 0)
        assert np.array_equal(bit(2), b.c > out["prior_high"])
        assert np.array_equal(bit(3), out["hist_delta"] > 0)
        assert np.array_equal(bit(6), out["has_volume"] & (b.c - out["vwap"] > 0))
    assert not np.any(bit(7))                                                               # HTF off (6.4)
    assert np.array_equal(out["bull_cross"], I.crossover(I.ema(b.c, 13, seed="first"), I.ema(b.c, 34, seed="first")))
    rsi6 = (out["cand_code"] == 6)
    assert np.all(np.where(rsi6 & (out["cand_dir"] == 1), out["rsi"] >= PS.profile("4H")["rsi_upper"], True))


# ───────────────────────────── (i) hygiene (PREREG 3.3) ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_ps.py", "tests/test_tradeiq3_rules_ps.py"])
def test_i_no_loader_or_scorer_of_studies_1_2_is_called(path):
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
