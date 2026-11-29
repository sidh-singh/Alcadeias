"""
Volume SuperTrend AI's rule rows (``backtesting/research/tradeiq3_rules_vst.py``; study 4, PREREG 6.7, with 4.1-4.5,
5.3-5.5, 3.5 Part 3, 6.11 and claim 58 of 8.2): the grid, what each row executes, the series of the warm-up rule, the
truncation test, the zero-volume check and claim 58.

(a) THE GRID, from the plan's text (restated here): 90 rows on XAUUSDm and 92 on BTCUSDm (80 VST information, 4 / 6
    sensitivity, 6 not eligible: 6.7 and 6.12), every table row with its exact tokens, status and count; V and K on
    each claim market (6.11); none on a transfer market; ``C.check_counts`` on the six grid symbols; the reads of the
    warm-up rule (``C.reads_of``: 6.12's 4 E200-on-1D rows and BTC's 22 1H rows on VST's line).
(b) HAND-BUILT MARKETS through the shim (``run_exec3``), one test per row family of 6.7's table: synthetic M1 bars at
    one price (no stop or target is reached unless a bar is edited to reach it) with the port's output put in the
    Context (``use_vst``), so each family's events are known bar by bar and its trades are checked exactly as 4.2
    and 4.5 say: the fill at the next M1 open (a buy at the ask, a sell at the bid), the opposite event exiting and
    reversing at the same open, same-side events busy, LO, the filter gating entries only, XT2 / XT3 / XBE, SA,
    XCOL, the TICK volume, the claim-market rows, a transfer row.
(c) THE PORT on synthetic walks: each rule's events equal the port's arrays (triangles, circles, flips, VS-G's gated
    flips, VS-H's hl2 pipeline, VS-P's seeded draw); the registry's "VST" and "VS-H" series (run A and run B) equal
    the port's discrete values; the volume sources (gold tick, BTC Binance through the shim, VS-T-TICK tick, VS-H
    none).
(d) CAUSALITY (7.5 item 2): ``C.assert_causal`` on every rule kind, on synthetic markets (gold-like sessions, BTC
    with synthetic klines, a claim market); a planted one-bar peek is caught.
(e) THE ZERO-VOLUME CHECK of 6.7 (3.5 Part 3) on synthetic markets: the runs, the spans, the decisions, the
    assertion's single line, and the assertion on DATA.md part 2's table. That assertion sees both kinds of
    decision: a run inside a window's span, and a warm-up event that part 2 misses or invents.
(f) CLAIM 58: its counts, the F class of 8.1 (the exact intervals, checked against scipy), the rows, no row without
    BTC in the evidence, the guard (3.3: e0, e2 and the forward window refused, e1 sealed until both tmp folders are
    frozen, then information).
(g) describe, warm, plan_counts, main_signal; the refusals.
(h) REAL MARKETS, only when asked for (``TRADEIQ3_REAL_VST=1``, or the rule modules' ``TRADEIQ3_REAL_RULES=1``),
    through the lock for memory-heavy jobs (PREREG 3.6):
        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_VST=1 python3 -m pytest -q \
            tests/test_tradeiq3_rules_vst.py -k real
    gold and BTC from ``load3`` (to 2026-11-13): the truncation test at sampled bars with ``values=False`` and 6.7's
    zero-volume assertion against the plan's expected decisions (2.3, 3.5 Part 3). Both print only whether they
    passed: no value, count or date of a real bar (3.4; 11 item 9). No profit, loss or trade list of a real market is
    computed anywhere in this file.
(i) HYGIENE: no loader or scorer of studies 1-2 is called (PREREG 3.3; the study's static scan is
    ``tests/test_tradeiq3_static.py``).

Synthetic markets start on 2021-03-01 (or 2020-12-01 for claim 58's span), inside study 4's open span, and one on
2020-06-01, inside e1, on which claim 58's guard test counts only once both tmp folders are frozen; the study folders
the guard reads are empty temporary folders (the seal closed) unless a test freezes them.
"""

from __future__ import annotations

import ast
import hashlib
import math
import os
import zlib
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_st as STP
from backtesting.research import tradeiq3_ind_vst as VST
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_rules_vst as RV

DAY = 86400
T0 = S.s_of("2021-03-01")                     # a Monday, 00:00 UTC, inside [2021-01-01, 2026-11-13)
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]
REAL_ENV = "TRADEIQ3_REAL_VST"                # the opt-in of the real-market tests (run through heavy.sh)
REAL_ENV_ALL = "TRADEIQ3_REAL_RULES"          # the rule modules' shared opt-in, also taken
GOLD, BTC = "XAUUSDm", "BTCUSDm"
VAR = {v.id: v for s in C.GRID_SYMBOLS for v in RV.variants(s)}


@pytest.fixture(autouse=True)
def folders(tmp_path, monkeypatch):
    """Both studies' folders as study 4's guard sees them: empty tmp folders (no FINALISTS.md: the seal is closed)."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    return NS(s4=s4, r2=r2)


def freeze_both(f) -> None:
    for d in (f.s4, f.r2):
        text = "# Finalists\n\nFinalists: 0\n"
        (d / "FINALISTS.md").write_text(text, encoding="utf-8")
        (d / "FINALISTS.md.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "  FINALISTS.md\n")


def vid(symbol, tf, rule, side="LS", filt="F0", exit="X0", stop="S2", family="VST"):
    return "|".join((symbol, tf, family, rule, side, filt, exit, stop))


# ───────────────────────────── synthetic markets ─────────────────────────────

def tape(bars, step=60, p=100.0, sp=0.02, hl=0.02, symbol=GOLD, edits=(), start=T0):
    """Continuous M1 bars at one price ``p`` (high p + hl, low p - hl), ``bars`` chart bars of ``step`` minutes: chart
    bar b holds the M1 bars step * b .. step * b + step - 1, so a decision at its close fills at M1 bar step * (b + 1).
    ATR(14) is 2 * hl from bar 13 on, so S2 = 4 * hl, and with hl >= spread no stop is reached (a long fills at the
    ask p + sp, its stop below p - hl; a short at the bid p, its stop above the ask high p + hl + sp). ``edits``:
    (M1 index, high, low) to reach a target or a stop."""
    k = bars * step
    o = np.full(k, float(p))
    h, l = o + hl, o - hl
    for i, hh, ll in edits:
        h[i], l[i] = hh, ll
    return S.TMarket3(symbol, {"t": int(start) + 60 * np.arange(k, dtype=np.int64), "o": o, "h": h, "l": l,
                               "c": o.copy(), "spread_mean": np.full(k, sp), "n": np.ones(k)})


def rising(bars, step=60, p=100.0, slope=0.0005, sp=0.02, symbol=GOLD):
    """M1 bars rising ``slope`` a minute (each bar's open the previous close, high close + 0.02, low open - 0.02): the
    close is above its EMA(200) on every chart bar from bar 1, so E200 allows longs and never shorts, and a long is
    never stopped."""
    k = bars * step
    c = p + slope * np.arange(k)
    o = np.concatenate(([c[0]], c[:-1]))
    return S.TMarket3(symbol, {"t": T0 + 60 * np.arange(k, dtype=np.int64), "o": o, "h": c + 0.02, "l": o - 0.02,
                               "c": c, "spread_mean": np.full(k, sp), "n": np.ones(k)})


def walk(days, seed, start=T0, weekends=False, symbol=GOLD, sp=0.2, every=1):
    """M1 bars (one every ``every`` minutes) of a random walk on swings of about 23, 4.3 and 0.9 days, so the line
    flips and the vote prints triangles on every timeframe; ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC
    as gold is; tick counts 1-59."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * every * np.arange(days * 1440 // every, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    n = len(t)
    x = (t - t[0]) / DAY
    c = (2000.0 + 60.0 * np.sin(2 * np.pi * x / 23.0) + 25.0 * np.sin(2 * np.pi * x / 4.3)
         + 8.0 * np.sin(2 * np.pi * x / 0.9) + np.cumsum(rng.normal(0.0, 0.12 * math.sqrt(every), n)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.3, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.3, n))
    return S.TMarket3(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, sp),
                               "n": rng.integers(1, 60, n).astype(np.float64)})


def with_klines(mk, seed=0, zero=()):
    """Synthetic Binance 1h klines on a BTC TMarket3, as ``set_klines3`` sets them: every hour of the market's span a
    kline of volume 1-100, those of the hour indices in ``zero`` (from the first hour) with volume 0."""
    rng = np.random.default_rng(seed)
    first, last = (int(mk.t[0]) // 3600) * 3600, (int(mk.t[-1]) // 3600) * 3600
    hours = np.arange(first, last + 3600, 3600, dtype=np.int64)
    vol = rng.uniform(1.0, 100.0, len(hours))
    vol[list(zero)] = 0.0
    mk._binance = {"t": hours, "volume": vol, "off_hour": np.zeros(len(hours), bool)}
    mk.klines = {"root": "synthetic", "last_day": str(S.utc(last).date())}
    return mk


def hand(n, ups=(), downs=(), tri_up=(), tri_dn=(), start_up=(), start_dn=(), lab1=(), state=None, atr=0.05):
    """A port output (``VST.KEYS``, the port's dtypes) made by hand: the line flips up at ``ups`` and down at ``downs``
    (alternating, the first one up: ``dir`` starts at +1, the script's "down"), the triangles, circles, labels (1 on
    ``lab1``), the AI state and the script's ATR(10) as given; every other value NaN or 0."""
    ev = sorted([(b, -1) for b in ups] + [(b, 1) for b in downs])
    assert [s for _, s in ev] == [-1 if i % 2 == 0 else 1 for i in range(len(ev))], "flips alternate, up first"
    out = {k: (np.full(n, NAN) if VST.DTYPES[k] == np.float64 else np.zeros(n, VST.DTYPES[k])) for k in VST.KEYS}
    out["dir"][:] = 1
    for b, s in ev:
        out["dir"][b:] = s
    for key, bars in (("tri_up", tri_up), ("tri_dn", tri_dn), ("start_up", start_up), ("start_dn", start_dn)):
        out[key][list(bars)] = True
    out["lab"][list(lab1)] = 1
    if state is not None:
        out["state"] = np.asarray(state, np.int8)
    out["atr"] = np.full(n, float(atr))
    return out


def run(mk, ex, cost=1.0):
    return S.run_exec3(mk, ex, int(mk.t[0]), int(mk.t[-1]) + 60, cost)


def trades(r):
    tr = r.trades
    return [(int(s), int(e), int(x), str(w)) for s, e, x, w in zip(tr.side, tr.entry_ix, tr.exit_ix, tr.reason)]


def protocol(buy, sell, side, step, last, allow=None):
    """4.2's protocol written out on its own, for a market where no stop or target is reached: one position at a
    time, an entry at an event (its side allowed by the filter at the decision close), the opposite event exiting at
    the next M1 open whatever the filter says and reversing there when its own entry is allowed, same-side events
    ignored, LO without shorts, the last position closed at the data's last M1 bar. A decision at bar b fills at M1
    bar step * (b + 1). Returns (side, entry M1, exit M1, reason) per trade."""
    n = len(buy)
    al, ash = (np.ones(n, bool), np.ones(n, bool)) if allow is None else allow
    out, pos, entry = [], 0, None
    for b in range(n):
        fill = step * (b + 1)
        if (pos == 1 and sell[b]) or (pos == -1 and buy[b]):
            out.append((pos, entry, fill, "signal"))
            pos = 0
        if pos == 0:
            if buy[b] and al[b]:
                pos, entry = 1, fill
            elif sell[b] and side == "LS" and ash[b]:
                pos, entry = -1, fill
    if pos:
        out.append((pos, entry, last, "end"))
    return out


def context(mk, rates=None):
    """The shim's Context3 on ``mk``; ``rates`` (p_up, p_down), VS-P's, given to every timeframe (a synthetic market
    holds no dv)."""
    ctx = S.Context3(mk)
    if rates is not None:
        for tf in C.TFS:
            RV.use_placebo_rates(ctx, tf, rates)
    return ctx


# ───────────────────────────── (a) the grid ─────────────────────────────

# PREREG 6.7's table, row by row: (rule, filters, exits, stops, timeframes, status, count, BTC only)
TABLE = [
    ("VS-T", "CF", ("X0",), ("S2",), C.TFS, "VST information", 38, False),
    ("VS-T", ("F0", "E200"), ("XT2", "XT3", "XBE"), ("S2",), ("4H",), "VST information", 12, False),
    ("VS-C", ("F0",), ("X0",), ("S2",), C.TFS, "VST information", 6, False),
    ("VS-F", ("F0",), ("X0",), ("S2",), C.TFS, "VST information", 6, False),
    ("VS-F", ("E200",), ("X0",), ("S2",), C.TFS, "VST information", 6, False),          # VS-E: VS-F's id with E200
    ("VS-G", ("F0",), ("X0",), ("S2",), C.TFS, "VST information", 6, False),
    ("VS-H", ("F0",), ("X0",), ("S2",), C.TFS, "VST information", 6, False),
    ("VS-P", ("F0",), ("X0",), ("S2",), C.TFS, "not eligible", 6, False),
    ("VS-T", ("F0",), ("X0",), ("SA",), ("4H",), "sensitivity", 2, False),
    ("VS-T", ("F0",), ("XCOL",), ("S2",), ("4H",), "sensitivity", 2, False),
    ("VS-T-TICK", ("F0",), ("X0",), ("S2",), ("4H",), "sensitivity", 2, True),
]
CF = {"1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"), "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50",
                                                                         "STH"), "1D": ("F0", "E200", "F1", "ADX20",
                                                                                        "D50")}      # 5.4
PLAN = {GOLD: (90, {"VST information": 80, "sensitivity": 4, "not eligible": 6}),
        BTC: (92, {"VST information": 80, "sensitivity": 6, "not eligible": 6})}                    # 6.7, 6.12


def _table_ids(symbol):
    out = []
    for rule, filts, exits, stops, tfs, status, n, btc in TABLE:
        if btc and symbol != BTC:
            continue
        ids = [(vid(symbol, tf, rule, side, f, x, s), status) for tf in tfs for side in C.SIDES
               for f in (CF[tf] if filts == "CF" else filts) for x in exits for s in stops]
        assert len(ids) == n, (rule, filts, exits, stops)
        out += ids
    return out


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_a_every_row_of_6_7_with_its_tokens_status_and_count(symbol):
    vs = RV.variants(symbol)
    got = {v.id: v.params["status"] for v in vs}
    want = dict(_table_ids(symbol))
    assert len(vs) == len(got) == PLAN[symbol][0] == len(want)
    assert got == want
    counts = {}
    for v in vs:
        counts[v.params["status"]] = counts.get(v.params["status"], 0) + 1
    assert counts == PLAN[symbol][1] == C.expected_rows("vst", symbol)
    C.check_counts("vst", symbol, vs)
    assert RV.plan_counts(symbol) == {("VST", st): n for st, n in PLAN[symbol][1].items()}
    for v in vs:
        assert v.family == "VST" and v.script == "VST" and not v.eligible and C.tokens(v) == C.parse_id(v.id)
        assert v.params["module"] == "vst" and v.params["signal"] == "vst"
    # the shared part is C.shared_rows', in its order; the extras follow in the table's order
    shared = [v.id for v in C.shared_rows(symbol, "vst")]
    assert [v.id for v in vs[:len(shared)]] == shared and len(shared) == 38 + 12 + 2
    # K = E200 (K9), and the video's rows are rows of the grid
    assert C.video_ids(symbol, "vst")["K"] == vid(symbol, "4H", "VS-T", "LS", "E200")
    assert set(C.video_ids(symbol, "vst").values()) <= set(got)


def test_a_6_12s_totals_the_claim_markets_and_no_transfer_rows():
    # 6.12: VST 90 / 92 rows, 0 selectable, 80 VST information, not eligible + sensitivity 10 / 12
    for symbol, (n, _) in PLAN.items():
        vs = RV.variants(symbol)
        assert len(vs) == n and sum(v.params["status"] in ("not eligible", "sensitivity") for v in vs) == n - 80
        assert not any(v.eligible for v in vs)
    # 6.11: V(VST) and K(VST) on each claim market, claim-market information, tick volume ("auto" there)
    for s in C.CLAIM_SYMBOLS:
        vs = RV.variants(s)
        assert [v.id for v in vs] == [vid(s, "4H", "VS-T"), vid(s, "4H", "VS-T", "LS", "E200")]
        assert all(v.params["status"] == "claim-market information" and v.params["volume"] == "auto" for v in vs)
        C.check_counts("vst", s, vs)
    for s in C.TRANSFER_SYMBOLS:
        assert RV.variants(s) == []
    with pytest.raises(ValueError):
        RV.variants("ETHUSDm")


def test_a_the_rows_params_series_and_volume():
    for symbol in (GOLD, BTC):
        for v in RV.variants(symbol):
            p = v.params
            assert p["series"] == (("VS-H",) if p["rule"] == "VS-H" else ("VST",))      # 3.5's keys
            assert p["volume"] == ("tick" if p["rule"] == "VS-T-TICK" else "auto")      # 2.3, reading 8
    e = VAR[vid(GOLD, "1D", "VS-F", "LO", "E200")]
    assert e.info == "VST information; " + RV.NOTES["VS-E"]                             # VS-E's id is VS-F's with E200
    assert VAR[vid(BTC, "4H", "VS-P")].info.startswith("not eligible")
    assert VAR[vid(BTC, "4H", "VS-T-TICK", "LO")].info.startswith("sensitivity")
    assert C.get("VST").compute is not None and C.get("VS-H").compute is not None           # attached at import
    assert C.get("VST").w == {tf: 117 for tf in C.TFS} and C.get("VST").merge and C.get("VST").zero_run == 10
    assert C.get("VS-H").w == {tf: 117 for tf in C.TFS} and not C.get("VS-H").volume


def test_a_the_reads_give_6_12s_examinability_counts():
    """6.12: of the 80 VST information rows, 4 read E200 on 1D (EMA(200)'s 461 1D bars: not examinable on a required
    window), and on BTC 22 1H rows read VST's line on Binance volume (VS-T's 14, VS-C's, VS-F's, VS-E's and VS-G's 2
    each; not VS-H, which reads hl2): 76 / 54 examinable."""
    for symbol, examinable in ((GOLD, 76), (BTC, 54)):
        info = [v for v in RV.variants(symbol) if v.params["status"] == "VST information"]
        e1d = [v for v in info if C.Read("EMA(200)", "1D", "") in C.reads_of(v)]
        vol1h = [v for v in info if C.Read("VST", "1H", "auto") in C.reads_of(v)]
        assert len(info) == 80 and len(e1d) == 4 and {v.tf for v in e1d} == {"1D"}
        assert len(vol1h) == 22 and not any(v.params["rule"] == "VS-H" for v in vol1h)
        assert sorted({v.params["rule"] for v in vol1h}) == ["VS-C", "VS-F", "VS-G", "VS-T"]
        out = {v.id for v in e1d} | ({v.id for v in vol1h} if symbol == BTC else set())   # BTC's run lies in e1
        assert 80 - len(out) == examinable
    assert RV.zero_volume_series(GOLD) == (("1H", "auto"), ("4H", "auto"), ("1D", "auto"))
    assert RV.zero_volume_series(BTC) == (("1H", "auto"), ("4H", "auto"), ("4H", "tick"), ("1D", "auto"))
    assert all(RV.zero_volume_series(s) == (("4H", "auto"),) for s in C.CLAIM_SYMBOLS)


# ───────────────────────────── (b) hand-built markets, one test per row family ─────────────────────────────

FLIPS = dict(ups=(20, 27, 40), downs=(25, 30))           # five alternating flips of the line


def test_b_vs_t_trades_the_triangles_and_holds_to_the_opposite_one():
    """VS-T (the base set): a long at a buy triangle, held through a flip down without a triangle (bar 25), the buy
    triangle of bar 27 busy, the sell triangle of bar 30 closing it and reversing at the same open (LS), the buy
    triangle of bar 40 reversing again; LO: the sell triangle only closes. The S2 stop is 2 x ATR(14) from the fill."""
    mk = tape(60)
    last = len(mk.t) - 1
    out = hand(60, tri_up=(20, 27, 40), tri_dn=(30,), **FLIPS)
    for side, want in (("LS", [(1, 1260, 1860, "signal"), (-1, 1860, 2460, "signal"), (1, 2460, last, "end")]),
                       ("LO", [(1, 1260, 1860, "signal"), (1, 2460, last, "end")])):
        ctx = context(mk)
        RV.use_vst(ctx, "1H", out)
        ex = RV.build(VAR[vid(GOLD, "1H", "VS-T", side)], ctx)
        assert np.array_equal(ex.buy, out["tri_up"]) and np.array_equal(ex.sell, out["tri_dn"])
        assert ex.label == vid(GOLD, "1H", "VS-T", side) and ex.tokens["side"] == side
        r = run(mk, ex)
        assert trades(r) == want == protocol(out["tri_up"], out["tri_dn"], side, 60, last)
        assert r.counts["busy"] == 1                                       # bar 27 (reading 2)
        assert np.allclose(ex.entries.stop_dist, 2 * 0.04)                 # S2: ATR(14) = 0.04 here
        assert r.trades.entry.iloc[0] == pytest.approx(100.02)             # a buy at the ask
        assert r.trades.exit.iloc[0] == pytest.approx(100.0)               # a sell at the bid


@pytest.mark.parametrize("filt", ["E200", "F1", "D50", "STH"])
def test_b_vs_t_a_filter_gates_the_entries_only(filt):
    """5.5: the base set's filter must allow the entry's side at its decision close; the opposite triangle exits
    whatever it says (reading 3). On a rising market E200, F1, D50 and STH allow longs only: the sell triangle closes
    the long, its short is refused, and the row waits flat for the next buy triangle."""
    mk = rising(260)
    last = len(mk.t) - 1
    out = hand(260, tri_up=(220, 227, 240), tri_dn=(230,), ups=(220, 227, 240), downs=(225, 230))
    ctx = context(mk)
    RV.use_vst(ctx, "1H", out)
    al, ash = F3.allow(ctx, "1H", filt)
    assert al[220:241].all() and not ash[220:241].any()
    ex = RV.build(VAR[vid(GOLD, "1H", "VS-T", "LS", filt)], ctx)
    got = trades(run(mk, ex))
    assert got == protocol(out["tri_up"], out["tri_dn"], "LS", 60, last, allow=(al, ash))
    assert got == [(1, 60 * 221, 60 * 231, "signal"), (1, 60 * 241, last, "end")]


def test_b_vs_t_adx20_at_one_price_allows_neither_side():
    """ADX20 (5.3): at one price the ADX is not above 20, so no triangle opens anything, and the row is flat."""
    mk = tape(60)
    ctx = context(mk)
    RV.use_vst(ctx, "1H", hand(60, tri_up=(20, 27, 40), tri_dn=(30,), **FLIPS))
    al, ash = F3.allow(ctx, "1H", "ADX20")
    assert not al.any() and not ash.any()
    ex = RV.build(VAR[vid(GOLD, "1H", "VS-T", "LS", "ADX20")], ctx)
    assert len(ex.entries) == 0 and trades(run(mk, ex)) == []


def test_b_vs_t_exits_xt2_xt3_xbe():
    """The exit variants on 4H (4.5): a long fills at 100.02 with 1R = 2 x ATR(14) = 0.08; one M1 bar later reaches a
    bid high of 100.20. XT2's target (2R: 100.18) is touched there; XT3's (3R: 100.26) is not, so it is held to the
    sell triangle as X0 is; XBE moves its stop to the fill (1R reached) from the next M1 bar, which opens below it (a
    gap stop at that open, one spread of slippage). After a target or a stop the row waits for the next event of
    either side."""
    hit = 240 * 21 + 100
    mk = tape(40, 240, edits=((hit, 100.20, 99.98),))
    last = len(mk.t) - 1
    out = hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,))
    want = {"X0": (1, 5040, 7440, "signal"), "XT2": (1, 5040, hit, "target"), "XT3": (1, 5040, 7440, "signal"),
            "XBE": (1, 5040, hit + 1, "gap stop")}
    for x, first in want.items():
        for side in C.SIDES:
            ctx = context(mk)
            RV.use_vst(ctx, "4H", out)
            ex = RV.build(VAR[vid(GOLD, "4H", "VS-T", side, "F0", x)], ctx)
            r = run(mk, ex)
            got = trades(r)
            assert got[0] == first, (x, side)
            assert got[1:] == ([(-1, 7440, last, "end")] if side == "LS" else []), (x, side)
            if x == "XT2":
                assert r.trades.exit.iloc[0] == pytest.approx(100.02 + 2 * 0.08)
            if x == "XBE":
                assert r.trades.exit.iloc[0] == pytest.approx(100.0 - 0.02)
    # a short's XT2 target, measured from its own fill (the bid) and touched by the ask low
    ctx = context(mk)
    a30 = float(ctx.atr("4H", 14)[30])
    tgt = 100.0 - 2 * (2 * a30)
    low = 240 * 31 + 50
    mk2 = tape(40, 240, edits=((hit, 100.20, 99.98), (low, 100.02, tgt - 0.02 - 0.001)))
    ctx2 = context(mk2)
    RV.use_vst(ctx2, "4H", out)
    r = run(mk2, RV.build(VAR[vid(GOLD, "4H", "VS-T", "LS", "F0", "XT2")], ctx2))
    assert trades(r) == [(1, 5040, hit, "target"), (-1, 7440, low, "target")]
    assert r.trades.exit.iloc[1] == pytest.approx(tgt)


def test_b_vs_c_trades_the_circles():
    """VS-C: a buy at a bullish circle (bar 22), a sell at a bearish one (bar 33), the flips do nothing."""
    mk = tape(60)
    last = len(mk.t) - 1
    out = hand(60, start_up=(22, 45), start_dn=(33,), tri_up=(20,), **FLIPS)
    for side, want in (("LS", [(1, 1380, 2040, "signal"), (-1, 2040, 2760, "signal"), (1, 2760, last, "end")]),
                       ("LO", [(1, 1380, 2040, "signal"), (1, 2760, last, "end")])):
        ctx = context(mk)
        RV.use_vst(ctx, "1H", out)
        ex = RV.build(VAR[vid(GOLD, "1H", "VS-C", side)], ctx)
        assert trades(run(mk, ex)) == want == protocol(out["start_up"], out["start_dn"], side, 60, last)


def test_b_vs_f_trades_every_flip():
    """VS-F: every flip (the port's dir from +1 to -1 is a flip up), no gate: each one reverses an LS row."""
    mk = tape(60)
    last = len(mk.t) - 1
    out = hand(60, tri_up=(20,), **FLIPS)
    up, dn = RV.flips(out["dir"])
    assert np.flatnonzero(up).tolist() == [20, 27, 40] and np.flatnonzero(dn).tolist() == [25, 30]
    for side, want in (("LS", [(1, 1260, 1560, "signal"), (-1, 1560, 1680, "signal"), (1, 1680, 1860, "signal"),
                               (-1, 1860, 2460, "signal"), (1, 2460, last, "end")]),
                       ("LO", [(1, 1260, 1560, "signal"), (1, 1680, 1860, "signal"), (1, 2460, last, "end")])):
        ctx = context(mk)
        RV.use_vst(ctx, "1H", out)
        r = run(mk, RV.build(VAR[vid(GOLD, "1H", "VS-F", side)], ctx))
        assert trades(r) == want == protocol(up, dn, side, 60, last) and r.counts["busy"] == 0


def test_b_vs_e_is_every_flip_with_the_ema200_gate_alone():
    """VS-E (VS-F with E200): on a rising market E200 allows longs only, so each flip down closes the long and its
    short is refused: the row waits flat for the next flip up (5.5, reading 3)."""
    mk = rising(260)
    last = len(mk.t) - 1
    out = hand(260, ups=(220, 227, 240), downs=(225, 230))
    ctx = context(mk)
    RV.use_vst(ctx, "1H", out)
    al, ash = F3.allow(ctx, "1H", "E200")
    assert al[1:].all() and not ash.any()
    ex = RV.build(VAR[vid(GOLD, "1H", "VS-F", "LS", "E200")], ctx)
    assert ex.tokens["filter"] == "E200"
    assert trades(run(mk, ex)) == [(1, 60 * 221, 60 * 226, "signal"), (1, 60 * 228, 60 * 231, "signal"),
                                   (1, 60 * 241, last, "end")]


def test_b_vs_g_trades_the_flips_its_own_label_agrees_with():
    """VS-G: a flip up whose bar's label is 1 buys (bars 20, 27), a flip down whose label is 0 sells (bar 30); the
    flip down of bar 25 (label 1) and the flip up of bar 40 (label 0) are no events, so they neither enter nor
    exit."""
    mk = tape(60)
    last = len(mk.t) - 1
    out = hand(60, lab1=range(20, 30), **FLIPS)
    for side, want in (("LS", [(1, 1260, 1860, "signal"), (-1, 1860, last, "end")]),
                       ("LO", [(1, 1260, 1860, "signal")])):
        ctx = context(mk)
        RV.use_vst(ctx, "1H", out)
        ex = RV.build(VAR[vid(GOLD, "1H", "VS-G", side)], ctx)
        assert np.flatnonzero(ex.buy).tolist() == [20, 27] and np.flatnonzero(ex.sell).tolist() == [30]
        r = run(mk, ex)
        assert trades(r) == want and r.counts["busy"] == 1


def test_b_vs_h_reads_the_hl2_pipeline_and_no_volume():
    """VS-H trades the triangles of the hl2 pipeline (the port with ``centre="hl2"``), not VS-T's."""
    mk = tape(60)
    last = len(mk.t) - 1
    ctx = context(mk)
    RV.use_vst(ctx, "1H", hand(60, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,)))
    RV.use_vst(ctx, "1H", hand(60, ups=(24,), downs=(35,), tri_up=(24,), tri_dn=(35,)), centre="hl2")
    assert trades(run(mk, RV.build(VAR[vid(GOLD, "1H", "VS-H")], ctx))) == [(1, 1500, 2160, "signal"),
                                                                            (-1, 2160, last, "end")]
    assert trades(run(mk, RV.build(VAR[vid(GOLD, "1H", "VS-T")], ctx))) == [(1, 1260, 1860, "signal"),
                                                                            (-1, 1860, last, "end")]
    assert C.reads_of(VAR[vid(BTC, "1H", "VS-H")]) == (C.Read("ATR(14)", "1H", ""), C.Read("VS-H", "1H", ""))


def test_b_vs_p_keeps_each_flip_with_its_sides_rate_from_the_seeded_draw():
    """VS-P (6.7): one uniform per flip, in bar order, from numpy.random.default_rng([20261128, crc32(row id)]); a flip
    is kept when its uniform is below its side's p; the kept flips are the events and trade as triangles do. The LS
    and LO rows have their own seeds; p = 1 keeps every flip (VS-F), p = 0 none."""
    n = 140
    fb = list(range(20, 128, 3))                                    # 36 alternating flips
    out = hand(n, ups=fb[0::2], downs=fb[1::2])
    up, dn = RV.flips(out["dir"])
    mk = tape(n)
    last = len(mk.t) - 1
    keeps = {}
    for side in C.SIDES:
        v = VAR[vid(GOLD, "1H", "VS-P", side)]
        ctx = context(mk, rates=(0.5, 0.4))
        RV.use_vst(ctx, "1H", out)
        seed = [20261128, zlib.crc32(v.id.encode("utf-8"))]
        assert RV.placebo_seed(v.id) == seed
        u = np.random.default_rng(seed).random(len(fb))
        keep = np.zeros(n, bool)
        keep[np.array(fb)[u < np.where(up[fb], 0.5, 0.4)]] = True
        ex = RV.build(v, ctx)
        assert np.array_equal(ex.buy, up & keep) and np.array_equal(ex.sell, dn & keep)
        assert trades(run(mk, ex)) == protocol(up & keep, dn & keep, side, 60, last)
        keeps[side] = keep
        assert 0 < keep.sum() < len(fb)
    assert not np.array_equal(keeps["LS"], keeps["LO"])             # their own draws (the ids differ)
    for rates, kept in (((1.0, 1.0), up | dn), ((0.0, 0.0), np.zeros(n, bool))):
        ctx = context(mk, rates=rates)
        RV.use_vst(ctx, "1H", out)
        ex = RV.build(VAR[vid(GOLD, "1H", "VS-P")], ctx)
        assert np.array_equal(ex.buy | ex.sell, kept)
    # the rates are a pair in [0, 1]; another pair on the same Context is refused
    ctx = context(mk, rates=(0.5, 0.4))
    with pytest.raises(ValueError):
        RV.use_placebo_rates(ctx, "1H", (0.3, 0.4))
    for bad in ((1.5, 0.2), (NAN, 0.2), (0.2,)):
        with pytest.raises(ValueError):
            RV.use_placebo_rates(context(mk), "4H", bad)


def test_b_vs_p_reads_its_rate_on_dv_only():
    """6.7: p = triangles / flips of the symbol, timeframe and side on dv. A market that does not hold all of dv (any
    synthetic one, a cut market) has no rate of its own: VS-P refuses to build until it is given one."""
    mk = tape(60)
    ctx = context(mk)
    RV.use_vst(ctx, "1H", hand(60, **FLIPS))
    with pytest.raises(ValueError, match="dv"):
        RV.build(VAR[vid(GOLD, "1H", "VS-P")], ctx)
    # rates_on counts the triangles and flips of each side at a window's decision bars (closing after its start,
    # filling before its end)
    out = hand(60, tri_up=(20, 40), tri_dn=(30,), **FLIPS)
    ctx = context(mk)
    RV.use_vst(ctx, "1H", out)
    b = ctx.bars("1H")
    assert RV.rates_on(ctx, "1H", int(b.t[0]), int(b.tc[-1])) == (2 / 3, 1 / 2)
    p_up, p_dn = RV.rates_on(ctx, "1H", int(b.tc[22]), int(b.tc[-1]))        # bars closing after bar 22's close
    assert (p_up, p_dn) == (1 / 2, 1 / 2)
    p_up, p_dn = RV.rates_on(ctx, "1H", int(b.tc[45]), int(b.tc[-1]))
    assert math.isnan(p_up) and math.isnan(p_dn)


def test_b_vs_t_with_its_own_atr10_stop():
    """SA (4.5): the stop is 2 x the script's ATR(10) at the decision bar (0.05 here: 0.10), wider than S2 (2 x
    ATR(14) = 0.08): a bid low of 99.93 stops the S2 row (at its level, one spread of slippage) and not the SA row. A
    candidate without a positive script ATR opens nothing (``dropped['no_stop']``)."""
    hit = 240 * 21 + 60
    mk = tape(40, 240, edits=((hit, 100.02, 99.93),))
    last = len(mk.t) - 1
    out = hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,), atr=0.05)
    got = {}
    for stop in ("S2", "SA"):
        ctx = context(mk)
        RV.use_vst(ctx, "4H", out)
        ex = RV.build(VAR[vid(GOLD, "4H", "VS-T", "LS", "F0", "X0", stop)], ctx)
        r = run(mk, ex)
        got[stop] = (np.asarray(ex.entries.stop_dist), trades(r), r)
    assert np.allclose(got["SA"][0], 0.10) and np.allclose(got["S2"][0][0], 0.08)
    assert got["S2"][1][0] == (1, 5040, hit, "stop") and got["S2"][2].trades.exit.iloc[0] == pytest.approx(99.92)
    assert got["SA"][1] == [(1, 5040, 7440, "signal"), (-1, 7440, last, "end")]
    none = hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,), atr=0.05)
    none["atr"][20] = NAN
    ctx = context(mk)
    RV.use_vst(ctx, "4H", none)
    ex = RV.build(VAR[vid(GOLD, "4H", "VS-T", "LS", "F0", "X0", "SA")], ctx)
    assert ex.dropped["no_stop"].tolist() == [20] and trades(run(mk, ex)) == [(-1, 7440, last, "end")]


def test_b_vs_t_with_the_colour_exit():
    """XCOL (4.5): X0 plus an exit at the close of the first bar after the decision bar whose AI state is not the
    trade's side: the long of bar 20 leaves at bar 25's close (neutral), the short of bar 30 at bar 34's (bullish);
    the opposite triangle still exits too (X0)."""
    mk = tape(40, 240)
    last = len(mk.t) - 1
    state = np.zeros(40, np.int8)
    state[20:25], state[30:34], state[34:] = 1, -1, 1
    out = hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,), state=state)
    for side, want in (("LS", [(1, 5040, 240 * 26, "signal"), (-1, 7440, 240 * 35, "signal")]),
                       ("LO", [(1, 5040, 240 * 26, "signal")])):
        ctx = context(mk)
        RV.use_vst(ctx, "4H", out)
        ex = RV.build(VAR[vid(GOLD, "4H", "VS-T", side, "F0", "XCOL")], ctx)
        assert np.array_equal(ex.exit_long, out["tri_dn"] | (state != 1))
        assert trades(run(mk, ex)) == want
    ctx = context(mk)
    RV.use_vst(ctx, "4H", out)
    assert trades(run(mk, RV.build(VAR[vid(GOLD, "4H", "VS-T")], ctx))) == [(1, 5040, 7440, "signal"),
                                                                            (-1, 7440, last, "end")]


def test_b_vs_t_tick_reads_btcs_exness_tick_volume():
    """VS-T-TICK (BTC, 4H): VS-T on Exness tick volume. Its events are the triangles of the "tick" series; VS-T's
    (auto) are those of the Binance series."""
    mk = with_klines(tape(40, 240, p=50000.0, sp=5.0, hl=10.0, symbol=BTC))
    last = len(mk.t) - 1
    ctx = context(mk)
    RV.use_vst(ctx, "4H", hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,)), volume="auto")
    RV.use_vst(ctx, "4H", hand(40, ups=(22,), downs=(33,), tri_up=(22,), tri_dn=(33,)), volume="tick")
    for side in C.SIDES:
        tick = trades(run(mk, RV.build(VAR[vid(BTC, "4H", "VS-T-TICK", side)], ctx)))
        auto = trades(run(mk, RV.build(VAR[vid(BTC, "4H", "VS-T", side)], ctx)))
        assert tick == [(1, 240 * 23, 240 * 34, "signal")] + ([(-1, 240 * 34, last, "end")] if side == "LS" else [])
        assert auto == [(1, 5040, 7440, "signal")] + ([(-1, 7440, last, "end")] if side == "LS" else [])
    with pytest.raises(ValueError):
        RV.rule_events(ctx, "4H", "VS-T-TICK", "auto")


def test_b_the_claim_market_rows():
    """6.11: V(VST) and K(VST) on a claim market (EURUSDm, its tick volume): V trades the triangles; K's E200 on a
    market at one price allows neither side (a close on its line), so K takes nothing."""
    mk = tape(40, 240, p=1.1, sp=0.00002, hl=0.0002, symbol="EURUSDm")
    last = len(mk.t) - 1
    ctx = context(mk)
    RV.use_vst(ctx, "4H", hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,)))
    v, k = RV.variants("EURUSDm")
    r = run(mk, RV.build(v, ctx))
    assert trades(r) == [(1, 5040, 7440, "signal"), (-1, 7440, last, "end")]
    assert r.trades.entry.iloc[0] == pytest.approx(1.10002)
    ex = RV.build(k, ctx)
    assert ex.tokens["filter"] == "E200" and len(ex.entries) == 0 and trades(run(mk, ex)) == []


def test_b_a_transfer_row_is_built_unchanged(folders):
    """7.10, after both freezes: a frozen VST row (the VST information champion) runs unchanged on a transfer market,
    where "auto" volume is the market's tick volume (2.3). A sensitivity row never transfers, and a row whose
    from_id names no row of this module is refused."""
    freeze_both(folders)
    mk = tape(40, 240, p=25.0, sp=0.002, hl=0.02, symbol="XAGUSDm")
    last = len(mk.t) - 1
    ctx = context(mk)
    RV.use_vst(ctx, "4H", hand(40, ups=(20,), downs=(30,), tri_up=(20,), tri_dn=(30,)))
    tv = C.transfer_variant(VAR[vid(GOLD, "4H", "VS-T", "LS", "F0", "XT2")], "XAGUSDm")
    assert tv.id == vid("XAGUSDm", "4H", "VS-T", "LS", "F0", "XT2") and tv.params["from_id"].startswith(GOLD)
    assert trades(run(mk, RV.build(tv, ctx)))[-1] == (-1, 7440, last, "end")
    with pytest.raises(ValueError):
        C.transfer_variant(VAR[vid(BTC, "4H", "VS-T-TICK")], "XAGUSDm")
    st = C.transfer_variant(C.variant(GOLD, "4H", "st", "ST"), "XAGUSDm")
    forged = S.Variant(tv.id, tv.symbol, tv.tf, tv.script, tv.family, False, tv.info,
                       {**tv.params, "from_id": st.params["from_id"]})
    with pytest.raises(ValueError):
        RV.build(forged, ctx)


def test_b_build_refuses_rows_that_are_not_6_7s():
    mk = tape(60)
    ctx = context(mk)
    RV.use_vst(ctx, "1H", hand(60, **FLIPS))
    with pytest.raises(ValueError):                                       # VS-C has F0 rows only (6.7)
        RV.build(C.variant(GOLD, "1H", "vst", "VS-C", "LS", "E200"), ctx)
    with pytest.raises(ValueError):                                       # XCOL is a 4H row only
        RV.build(C.variant(GOLD, "1H", "vst", "VS-T", "LS", "F0", "XCOL", "S2", status="sensitivity"), ctx)
    with pytest.raises(ValueError):                                       # another symbol's row
        RV.build(VAR[vid(BTC, "1H", "VS-T")], ctx)
    v = VAR[vid(GOLD, "1H", "VS-T")]
    with pytest.raises(ValueError):                                       # params changed
        RV.build(S.Variant(v.id, v.symbol, v.tf, v.script, v.family, v.eligible, v.info,
                           {**v.params, "volume": "tick"}), ctx)
    with pytest.raises(ValueError):
        RV.use_vst(ctx, "1H", hand(60))                                   # already computed
    bad = hand(60)
    with pytest.raises(ValueError):
        RV.use_vst(context(mk), "1H", {k: bad[k] for k in VST.KEYS[:-1]})   # not the port's keys
    with pytest.raises(ValueError):
        RV.use_vst(context(mk), "1H", {k: x[:-1] for k, x in bad.items()})  # not one value per bar
    for bad_call in (lambda: RV.rule_events(ctx, "1H", "VS-X"), lambda: RV.rule_events(ctx, "1H", "VS-P"),
                     lambda: RV.rule_events(ctx, "15m", "VS-T"), lambda: RV.vst_out(ctx, "1H", "binance")):
        with pytest.raises(ValueError):
            bad_call()


# ───────────────────────────── (c) the port on synthetic walks ─────────────────────────────

@pytest.fixture(scope="module")
def gold_walk():
    """300 days of gold-like sessions (weekends shut): enough bars for the line's WMA(100) and triangles on 1H, 4H and
    1D."""
    return walk(300, 5, weekends=True)


@pytest.fixture(scope="module")
def btc_walk():
    """150 days of BTC-like bars (24/7) with synthetic Binance klines, 12 hours of them without volume."""
    return with_klines(walk(150, 7, symbol=BTC, sp=0.5), seed=7, zero=range(500, 512))


def test_c_each_rule_reads_the_ports_arrays(gold_walk):
    ctx = context(gold_walk, rates=(0.3, 0.25))
    for tf in C.TFS:
        b = ctx.bars(tf)
        o = VST.vst(b.o, b.h, b.l, b.c, b.vol)                       # gold: its tick volume (2.3)
        hl2 = VST.vst(b.o, b.h, b.l, b.c, None, centre="hl2")
        up, dn = RV.flips(o["dir"])
        assert np.array_equal(up, np.r_[False, (o["dir"][1:] == -1) & (o["dir"][:-1] == 1)])
        assert o["tri_up"].sum() >= 2 and o["tri_dn"].sum() >= 2 and up.sum() >= 5, tf    # the walk prints them
        assert not (o["tri_up"] & ~up).any() and not (o["tri_dn"] & ~dn).any()          # a triangle is a flip
        want = {"VS-T": (o["tri_up"], o["tri_dn"]), "VS-C": (o["start_up"], o["start_dn"]), "VS-F": (up, dn),
                "VS-G": (up & (o["lab"] == 1), dn & (o["lab"] == 0)), "VS-H": (hl2["tri_up"], hl2["tri_dn"])}
        for rule, (wb, ws) in want.items():
            gb, gs = RV.rule_events(ctx, tf, rule)
            assert np.array_equal(gb, wb) and np.array_equal(gs, ws), (tf, rule)
            assert not gb.flags.writeable and not (gb & gs).any()
        assert np.array_equal(RV.main_signal(ctx, tf)[0], o["tri_up"])
        assert np.array_equal(RV.main_signal(ctx, tf)[1], o["tri_dn"])
        pb, ps = RV.rule_events(ctx, tf, "VS-P", vid=vid(GOLD, tf, "VS-P"))
        assert not (pb & ~up).any() and not (ps & ~dn).any() and (pb | ps).any()
        for v in RV.variants(GOLD):
            if v.tf == tf:
                ex = RV.build(v, ctx)
                gb, gs = RV.rule_events(ctx, tf, v.params["rule"], v.params["volume"], v.id)
                assert np.array_equal(ex.buy, gb) and np.array_equal(ex.sell, gs), v.id


def test_c_the_registry_series_are_the_ports_discrete_values(gold_walk, btc_walk):
    """3.5: "VST" and "VS-H" (W 117, merge check) compare every discrete value a VS row reads; ``series_values`` is
    run A, ``start=k`` run B (the same bars from bar k on)."""
    for mk in (gold_walk, btc_walk):
        ctx = context(mk)
        for tf in C.TFS:
            b = ctx.bars(tf)
            for src in ("auto", "tick"):
                vol = np.asarray(F3.volume(ctx, tf) if src == "auto" else b.vol, np.float64)
                got = C.series_values(ctx, C.Read("VST", tf, src))
                want = RV.discrete(VST.vst(b.o, b.h, b.l, b.c, vol))
                assert tuple(got) == RV.DISCRETE_KEYS
                assert all(np.array_equal(got[k], want[k]) for k in want), (mk.symbol, tf, src)
                k = len(b) // 3
                late = C.series_values(ctx, C.Read("VST", tf, src), start=k)
                again = RV.discrete(VST.vst(b.o[k:], b.h[k:], b.l[k:], b.c[k:], vol[k:]))
                assert all(np.array_equal(late[x], again[x]) for x in again)
            got = C.series_values(ctx, C.Read("VS-H", tf, ""))
            want = RV.discrete(VST.vst(b.o, b.h, b.l, b.c, None, centre="hl2"))
            assert all(np.array_equal(got[k], want[k]) for k in want)
            d = got["direction"]
            assert set(np.unique(d)) <= {-1, 1} and np.array_equal(got["flip_up"][1:], (d[1:] == 1) & (d[:-1] == -1))


@pytest.mark.skipif(not hasattr(STP, "pine_supertrend"),
                    reason="tradeiq3_ind_st.pine_supertrend (ST-PINE's ta.supertrend) is being added in parallel")
def test_c_vs_hs_line_is_ta_supertrend_a_third_opinion(gold_walk):
    """VS-H is the VST port's own ta.supertrend(3, 10) on hl2 (PREREG 5.6; porting/vst.md section 8, item 4). The ST
    port's ``pine_supertrend`` (ST-PINE's ta.supertrend) is an independent writing of the same algorithm: from bar 10
    (the ATR exists from bar 9) the line is the same, bit for bit, the direction the same up to the sign convention,
    and its buy / sell events are VS-H's flips."""
    ctx = context(gold_walk)
    for tf in C.TFS:
        b = ctx.bars(tf)
        ps = STP.pine_supertrend(b.o, b.h, b.l, b.c, factor=3.0, atr_period=10)
        h = VST.vst(b.o, b.h, b.l, b.c, None, centre="hl2")
        k = 10
        side = -np.asarray(h["dir"], np.int64)[k:]                        # +1 up, the study's sign
        trend = np.asarray(ps["trend"], np.int64)[k:]
        assert np.array_equal(trend, side) or np.array_equal(trend, -side), tf
        assert np.array_equal(np.asarray(ps["line"], np.float64)[k:], h["st"][k:], equal_nan=True), tf
        up, dn = RV.flips(h["dir"])
        assert np.array_equal(np.asarray(ps["buy"], bool)[k + 1:], up[k + 1:]), tf
        assert np.array_equal(np.asarray(ps["sell"], bool)[k + 1:], dn[k + 1:]), tf


def test_c_the_volume_sources(btc_walk):
    """2.3: BTC's rows read Binance BTCUSDT volume (the klines the shim's Context3 serves), VS-T-TICK the Exness tick
    volume, VS-H none; study 2's Context cannot reach BTC's klines (3.3)."""
    ctx = context(btc_walk)
    b = ctx.bars("4H")
    binance = np.asarray(ctx.volume("4H"), np.float64)
    assert not np.array_equal(binance, b.vol)
    for src, vol in (("auto", binance), ("tick", np.asarray(b.vol, np.float64))):
        o = VST.vst(b.o, b.h, b.l, b.c, vol)
        assert np.array_equal(RV.vst_out(ctx, "4H", src)["vw"], o["vw"], equal_nan=True)
    tick = RV.rule_events(ctx, "4H", "VS-T-TICK", "tick")
    assert np.array_equal(tick[0], RV.vst_out(ctx, "4H", "tick")["tri_up"])
    assert np.array_equal(RV.rule_events(ctx, "4H", "VS-T")[0], RV.vst_out(ctx, "4H", "auto")["tri_up"])
    # VS-H reads no volume: other tick counts and other klines change nothing of it
    m1 = {"t": btc_walk.t, "o": btc_walk.o, "h": btc_walk.h, "l": btc_walk.l, "c": btc_walk.c,
          "spread_mean": btc_walk.sp, "n": btc_walk.n[::-1].copy()}
    other = context(with_klines(S.TMarket3(BTC, m1), seed=99))
    for tf in C.TFS:
        assert all(np.array_equal(x, y) for x, y in zip(RV.rule_events(ctx, tf, "VS-H"),
                                                        RV.rule_events(other, tf, "VS-H")))
    with pytest.raises(TypeError):                         # study 2's Context: not a path to BTC's klines
        RV.vst_out(M.Context(btc_walk), "4H")


# ───────────────────────────── (d) causality (7.5 item 2) ─────────────────────────────

CAUSAL = [vid(GOLD, "1H", "VS-T"), vid(GOLD, "1H", "VS-T", "LO", "STH"), vid(GOLD, "4H", "VS-T", "LS", "E200"),
          vid(GOLD, "1D", "VS-T", "LS", "D50"), vid(GOLD, "4H", "VS-T", "LS", "F0", "XT2"),
          vid(GOLD, "4H", "VS-T", "LO", "E200", "XT3"), vid(GOLD, "4H", "VS-T", "LS", "E200", "XBE"),
          vid(GOLD, "4H", "VS-C"), vid(GOLD, "1H", "VS-F"), vid(GOLD, "1D", "VS-F", "LO"),
          vid(GOLD, "1H", "VS-F", "LS", "E200"), vid(GOLD, "4H", "VS-G"), vid(GOLD, "1H", "VS-H", "LO"),
          vid(GOLD, "4H", "VS-P"), vid(GOLD, "1H", "VS-P", "LO"), vid(GOLD, "4H", "VS-T", "LS", "F0", "X0", "SA"),
          vid(GOLD, "4H", "VS-T", "LS", "F0", "XCOL"), vid(GOLD, "4H", "VS-T", "LO", "F0", "XCOL")]
CAUSAL_BTC = [vid(BTC, "1H", "VS-T"), vid(BTC, "4H", "VS-T", "LS", "F1"), vid(BTC, "4H", "VS-T-TICK"),
              vid(BTC, "1H", "VS-G", "LO"), vid(BTC, "1H", "VS-P"), vid(BTC, "4H", "VS-C", "LO")]


def _rated(rates, made):
    """A context factory for the truncation test: the shim's Context3 with VS-P's rates (a cut market holds no dv);
    each market it is given is counted in ``made`` (the full one, then one per cut)."""
    def make(mk):
        made.append(len(mk.t))
        return context(mk, rates=rates)
    return make


@pytest.mark.parametrize("row", CAUSAL)
def test_d_every_rule_kind_is_causal_on_gold_like_sessions(row, gold_walk):
    v = VAR[row]
    full = RV.build(v, context(gold_walk, rates=(0.3, 0.25)))
    assert len(full.event_bars) > 0
    made = []
    C.assert_causal(gold_walk, lambda c: RV.build(v, c), samples=4, context=_rated((0.3, 0.25), made))
    assert len(made) >= 5 and min(made) < len(gold_walk.t)             # it cut the market at several bars
    if len(full.entries):
        at = full.entries.bar[full.entries.bar < len(gold_walk.tbars(v.tf)) - 1][:6]
        C.assert_causal(gold_walk, lambda c: RV.build(v, c), at=at.tolist(), context=_rated((0.3, 0.25), made))


@pytest.mark.parametrize("row", CAUSAL_BTC)
def test_d_btcs_rows_are_causal_with_their_klines(row, btc_walk):
    v = VAR[row]
    assert len(RV.build(v, context(btc_walk, rates=(0.3, 0.25))).event_bars) > 0
    made = []
    C.assert_causal(btc_walk, lambda c: RV.build(v, c), samples=4, context=_rated((0.3, 0.25), made))
    assert len(made) >= 5 and min(made) < len(btc_walk.t)


def test_d_the_claim_market_rows_are_causal():
    mk = walk(160, 11, symbol="USDJPYm", weekends=True)
    for v in RV.variants("USDJPYm"):
        made = []
        C.assert_causal(mk, lambda c: RV.build(v, c), samples=4, context=_rated(None, made))
        assert len(made) >= 5


def test_d_a_planted_one_bar_peek_is_caught(gold_walk):
    """A rule that trades the NEXT bar's triangles: the cut at bar t removes what it read (7.5 item 2)."""
    def peek(c):
        b, s = RV.rule_events(c, "4H", "VS-T")
        return C.signal_exec(c, "4H", np.r_[b[1:], False], np.r_[s[1:], False])
    bad = C.truncation_check(gold_walk, peek, samples=4)
    assert bad and {"buy", "entries.bar"} & {m.what for m in bad}
    with pytest.raises(AssertionError):
        C.assert_causal(gold_walk, peek, samples=4, values=False)


def test_d_vs_ps_draw_reads_only_the_flips_before():
    """The k-th flip's uniform is the k-th of the row's stream (a stream's prefix does not depend on its length), so a
    cut market draws the same for every flip it holds."""
    seed = RV.placebo_seed(vid(GOLD, "4H", "VS-P"))
    assert np.array_equal(np.random.default_rng(seed).random(1000)[:37], np.random.default_rng(seed).random(37))


# ───────────────────────────── (e) the zero-volume check (6.7; 3.5 Part 3) ─────────────────────────────

def test_e_the_zero_volume_runs():
    v = np.r_[1.0, np.zeros(12), 2.0, np.zeros(9), 3.0, np.zeros(10)]
    runs = RV.zero_volume_runs(v)
    assert runs.tolist() == [[1, 12], [24, 33]]                       # 12 and 10 bars; the 9-bar run is too short
    ends = VST.zero_volume_bars(v, 10)                                 # the 10-bar windows of zero total volume
    assert set(np.concatenate([np.arange(e - 9, e + 1) for e in ends])) == set(
        np.concatenate([np.arange(a, z + 1) for a, z in runs]))
    assert RV.zero_volume_runs(np.ones(50)).shape == (0, 2) and RV.zero_volume_runs(np.zeros(9)).shape == (0, 2)
    assert RV.zero_volume_runs(np.zeros(10)).tolist() == [[0, 9]]


def test_e_the_decisions_on_a_btc_market_with_an_outage():
    """BTC's 1H Binance volume with 16 hours without a kline (hours 200-215): a window whose span (117 1H bars before
    its start, to its end) holds a bar of that run is "not examinable (data)"; a window whose span starts after it has
    a warm-up event, whose merge check starts at the first bar after the run (hour 216). The boundary: a span that
    starts on the run's last bar holds it. 4H holds four zero-volume bars, fewer than 10; tick volume has none."""
    mk = with_klines(walk(30, 3, symbol=BTC, sp=0.5), zero=range(200, 216))
    ctx = context(mk)
    h = lambda k: int(T0) + 3600 * k                                   # noqa: E731
    windows = {"inside": [(h(96), h(264))], "after": [(h(456), h(600))], "edge": [(h(332), h(400))],
               "next": [(h(333), h(400))], "two runs": [(h(30), h(150)), (h(500), h(560))]}
    got = RV.zero_volume_decisions(ctx, windows=windows)
    zv = RV.ZeroVolume
    want = {("1H", "auto", "inside"): zv(False, None), ("1H", "auto", "after"): zv(True, h(216)),
            ("1H", "auto", "edge"): zv(False, None), ("1H", "auto", "next"): zv(True, h(216)),
            ("1H", "auto", "two runs"): zv(False, None)}
    for key, x in want.items():
        assert got[key] == x, key
    for tf, src in (("4H", "auto"), ("4H", "tick"), ("1D", "auto")):
        for w in windows:
            assert got[(tf, src, w)] == zv(True, None), (tf, src, w)
    assert set(got) == {(tf, src, w) for tf, src in RV.zero_volume_series(BTC) for w in windows}
    b = ctx.bars("1H")
    assert RV.span_of(b, windows["after"]) == (456 - 117, 599) and RV.span_of(b, windows["inside"])[0] == 0


def test_e_the_assertion_prints_only_whether_it_passed(capsys):
    mk = with_klines(walk(30, 3, symbol=BTC, sp=0.5), zero=range(200, 216))
    ctx = context(mk)
    h = lambda k: int(T0) + 3600 * k                                   # noqa: E731
    windows = {"inside": [(h(96), h(264))], "after": [(h(456), h(600))]}
    series = (("1H", "auto"), ("4H", "auto"))
    exp = {("1H", "auto", "inside"): False, ("1H", "auto", "after"): RV.ZeroVolume(True, h(216)),
           ("4H", "auto", "inside"): True, ("4H", "auto", "after"): (True, None)}
    assert RV.check_zero_volume(ctx, exp, series=series, windows=windows)
    assert capsys.readouterr().out == "VST zero-volume assertion (PREREG 6.7), BTCUSDm: passed\n"
    for wrong in ({**exp, ("1H", "auto", "inside"): True}, {**exp, ("1H", "auto", "after"): (True, h(217))},
                  {k: x for k, x in exp.items() if k[2] == "inside"}):
        assert not RV.check_zero_volume(ctx, wrong, series=series, windows=windows)
        assert capsys.readouterr().out == "VST zero-volume assertion (PREREG 6.7), BTCUSDm: failed\n"
    with pytest.raises(AssertionError) as caught:
        RV.assert_zero_volume(ctx, {**exp, ("1H", "auto", "inside"): True}, series=series, windows=windows,
                              echo=None)
    assert str(caught.value) == ("the VST zero-volume decisions differ from DATA.md's (PREREG 6.7); nothing more is "
                                 "printed (PREREG 3.4, 11 item 9)")
    assert capsys.readouterr().out == ""
    RV.assert_zero_volume(ctx, exp, series=series, windows=windows, echo=None)
    # part 2's form (data_expected): examinable and, where the series is examinable, whether it has a warm-up event
    word = lambda ex, wu: {"examinable": ex, "warm_up": wu}             # noqa: E731
    part2 = {("1H", "auto", "inside"): word(False, False), ("1H", "auto", "after"): word(True, True),
             ("4H", "auto", "inside"): word(True, False), ("4H", "auto", "after"): word(True, False)}
    assert RV.check_zero_volume(ctx, part2, series=series, windows=windows, echo=None)
    assert RV.check_zero_volume(ctx, {**part2, ("1H", "auto", "inside"): word(False, True)}, series=series,
                                windows=windows, echo=None)            # not examinable: warm_up is not compared
    for k, x in ((("1H", "auto", "after"), word(True, False)),           # a warm-up event missed
                 (("4H", "auto", "after"), word(True, True)),            # a warm-up event invented
                 (("1H", "auto", "inside"), word(True, False))):         # a run inside the span missed
        assert not RV.check_zero_volume(ctx, {**part2, k: x}, series=series, windows=windows, echo=None)
    assert capsys.readouterr().out == ""


def test_e_the_assertion_on_data_md_part_2s_table(capsys):
    """6.7's assertion as DATA.md part 2 runs it (``check_data_decisions``): part 2's table (window, series, tf, volume,
    zero_volume) gives ``expected`` (other series, other symbols and windows without a decision left out), compared
    on part 2's windows only. Both kinds of decision of 3.5 Part 3 are compared: a key that differs fails, and so does
    a run inside the span that part 2 misses, or a warm-up event that it misses ('none' where a run ends before the
    span) or invents ('before the span' where none does). Then the two modules on one market: the decisions
    ``tradeiq3_data.series_checks`` makes are this module's, and the same changes to that table fail."""
    import pandas as pd

    from backtesting.research import tradeiq3_data as DA
    mk = with_klines(walk(30, 3, symbol=BTC, sp=0.5), zero=range(200, 216))
    ctx = context(mk)
    h = lambda k: int(T0) + 3600 * k                                   # noqa: E731
    windows = {"inside": [(h(96), h(264))], "after": [(h(456), h(600))]}
    series = RV.zero_volume_series(BTC)
    rows = [{"symbol": BTC, "window": w, "series": "VST", "tf": tf, "volume": src,
             "zero_volume": (("inside the span" if w == "inside" else "before the span") if (tf, src) == ("1H", "auto")
                             else "none")} for tf, src in series for w in windows]
    rows += [{"symbol": BTC, "window": "inside", "series": "RMI", "tf": "1H", "volume": "auto",
              "zero_volume": "inside the span"},                        # another series
             {"symbol": BTC, "window": "empty", "series": "VST", "tf": "1H", "volume": "auto", "zero_volume": ""},
             {"symbol": GOLD, "window": "inside", "series": "VST", "tf": "1H", "volume": "auto", "zero_volume": "none"},
             {"symbol": BTC, "window": "inside", "series": "VS-H", "tf": "1H", "volume": "", "zero_volume": ""}]
    table = pd.DataFrame(rows)
    one_h = lambda tf, src: (tf, src) == ("1H", "auto")                 # noqa: E731 - the series with the run
    want = {(tf, src, w): {"examinable": not (one_h(tf, src) and w == "inside"),
                           "warm_up": one_h(tf, src) and w == "after"} for tf, src in series for w in windows}
    assert RV.data_expected(table, BTC) == want
    assert RV.check_data_decisions(ctx, table, {**windows, "later": [(h(610), h(700))]})    # "later": not decided
    assert capsys.readouterr().out == "VST zero-volume assertion (PREREG 6.7), BTCUSDm: passed\n"

    def turned(t, tf, src, w, word):
        """``t`` with part 2's word of BTC's VST series (tf, src) on window w replaced by ``word``."""
        t = t.copy()
        t.loc[(t.series == "VST") & (t.tf == tf) & (t.volume == src) & (t.window == w) & (t.symbol == BTC),
              "zero_volume"] = word
        return t
    flipped = turned(table, "1H", "auto", "inside", "none")              # a run inside the span missed
    missed = turned(table, "1H", "auto", "after", "none")                # a warm-up event missed
    invented = turned(table, "4H", "auto", "after", RV.BEFORE)           # a warm-up event invented
    lacking = table[~((table.tf == "4H") & (table.volume == "tick") & (table.window == "after"))]
    for bad in (flipped, missed, invented, lacking):
        assert not RV.check_data_decisions(ctx, bad, windows)
        assert capsys.readouterr().out == "VST zero-volume assertion (PREREG 6.7), BTCUSDm: failed\n"
    plan = {w: {"runs": rr, "data": True} for w, rr in windows.items()}
    ex = DA.series_checks(ctx, [C.Read("VST", tf, src) for tf, src in series], plan)["examinable"]
    one = (ex.tf == "1H") & (ex.volume == "auto")
    assert dict(zip(ex.window[one], ex.zero_volume[one])) == {"inside": RV.INSIDE, "after": RV.BEFORE}
    runs = {w: p["runs"] for w, p in plan.items()}
    assert RV.check_data_decisions(ctx, ex, runs, echo=None)
    for bad in (turned(ex, "1H", "auto", "inside", "none"), turned(ex, "1H", "auto", "after", "none"),
                turned(ex, "4H", "tick", "after", RV.BEFORE)):
        assert not RV.check_data_decisions(ctx, bad, runs, echo=None)
    assert capsys.readouterr().out == ""


def test_e_a_run_inside_the_span_and_another_before_it():
    """Two runs (hours 40-55 and 300-315). On window "w", the second lies inside the span and the first ends before
    it: this module gives "not examinable (data)" with a merge start after the first, and part 2 gives 'inside the
    span'. The two agree, because that word says nothing of the runs before the span. On "late", whose span starts
    after both runs, both modules give a warm-up event, and a part 2 that misses it fails."""
    from backtesting.research import tradeiq3_data as DA
    mk = with_klines(walk(30, 3, symbol=BTC, sp=0.5), zero=list(range(40, 56)) + list(range(300, 316)))
    ctx = context(mk)
    h = lambda k: int(T0) + 3600 * k                                   # noqa: E731
    windows = {"w": [(h(420), h(600))], "late": [(h(450), h(600))]}
    got = RV.zero_volume_decisions(ctx, windows=windows)
    assert got[("1H", "auto", "w")] == RV.ZeroVolume(False, h(56))
    assert got[("1H", "auto", "late")] == RV.ZeroVolume(True, h(316))
    plan = {w: {"runs": rr, "data": True} for w, rr in windows.items()}
    ex = DA.series_checks(ctx, [C.Read("VST", tf, src) for tf, src in RV.zero_volume_series(BTC)], plan)["examinable"]
    one = (ex.tf == "1H") & (ex.volume == "auto")
    assert dict(zip(ex.window[one], ex.zero_volume[one])) == {"w": RV.INSIDE, "late": RV.BEFORE}
    assert RV.check_data_decisions(ctx, ex, windows, echo=None)
    missed = ex.copy()
    missed.loc[one & (ex.window == "late"), "zero_volume"] = "none"
    assert not RV.check_data_decisions(ctx, missed, windows, echo=None)


def test_e_the_windows_and_their_runs():
    """Every window of 3.1 the symbol has (tr excepted), as 3.7's runs; clipped to the last loaded instant."""
    end = S.s_of("2026-11-13")
    gold, btc = RV.window_runs(GOLD, end_s=end), RV.window_runs(BTC, end_s=end)
    assert set(gold) == {"d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e2", "e0", "full", "8y", "5y", "new", "1y"}
    assert set(btc) == set(gold) - {"e2"}
    assert gold["full"] == [(S.s_of("2017-01-01"), end)] and btc["e0"] == [(S.s_of("2018-04-01"),
                                                                           S.s_of("2018-11-13"))]
    assert "fwd" in RV.window_runs(GOLD)                              # the data end, once loaded
    split = RV.window_runs(BTC, deficient=("2019-Q2",), end_s=end)["e1"]
    assert split == [(S.s_of("2018-11-13"), S.s_of("2019-04-01")), (S.s_of("2019-07-01"), S.s_of("2021-01-01"))]
    assert set(RV.window_runs("EURUSDm", end_s=end)) == {"cw", "cw-a", "cw-b", "e1"}
    assert set(RV.window_runs("USTECm", end_s=end)) == {"cw", "cw-a", "cw-b"}


# ───────────────────────────── (f) claim 58 (8.1, 8.2) ─────────────────────────────

@pytest.fixture(scope="module")
def btc_cw():
    """BTC-like bars across claim 58's window cw (2021-01-01 to 2026-11-01): one M1 bar an hour from 2020-12-01 to
    2026-11-02 (enough for 4H bars), with synthetic klines."""
    t = S.s_of("2020-12-01") + 3600 * np.arange((S.s_of("2026-11-02") - S.s_of("2020-12-01")) // 3600, dtype=np.int64)
    rng = np.random.default_rng(58)
    c = 30000.0 + np.cumsum(rng.normal(0.0, 60.0, len(t)))
    o = np.concatenate(([c[0]], c[:-1]))
    mk = S.TMarket3(BTC, {"t": t, "o": o, "h": np.maximum(o, c) + 20.0, "l": np.minimum(o, c) - 20.0, "c": c,
                          "spread_mean": np.full(len(t), 5.0), "n": rng.integers(1, 60, len(t)).astype(np.float64)})
    return with_klines(mk, seed=58)


def test_f_claim58_counts_the_flips_and_triangles_at_the_decision_bars(btc_cw):
    ctx = context(btc_cw)
    b = ctx.bars("4H")
    for src in ("auto", "tick"):
        cnt = RV.claim58_counts(ctx, "cw", src)
        o = VST.vst(b.o, b.h, b.l, b.c, np.asarray(F3.volume(ctx, "4H") if src == "auto" else b.vol, np.float64))
        up, dn = RV.flips(o["dir"])
        m = (b.tc > S.s_of("2021-01-01")) & (b.ex < np.searchsorted(btc_cw.t, S.s_of("2026-11-01")))
        assert (cnt["flips_up"], cnt["flips_down"]) == (int((up & m).sum()), int((dn & m).sum()))
        assert (cnt["triangles_up"], cnt["triangles_down"]) == (int((o["tri_up"] & m).sum()),
                                                                int((o["tri_dn"] & m).sum()))
        assert cnt["bars"] == int(m.sum()) and cnt["start"].startswith("2021-01-01")
        assert cnt["flips_up"] > 50 and cnt["triangles_up"] > 5
        assert np.array_equal(m, RV.decided(b, "2021-01-01", "2026-11-01"))
    with pytest.raises(S.SealedError):                                 # e1 is sealed before both freezes (3.3)
        RV.claim58_counts(ctx, "e1")
    with pytest.raises(S.SealedError):
        RV.claim58_counts(ctx, "fwd")
    with pytest.raises(ValueError):                                    # gold's window
        RV.claim58_counts(ctx, "e2")
    short = context(with_klines(walk(20, 1, symbol=BTC, sp=0.5)))
    with pytest.raises(ValueError, match="does not hold"):
        RV.claim58_counts(short, "cw")


def test_f_the_f_class_and_its_intervals():
    """8.1: a part holds within 25% of the video's figure; else "consistent (within noise)" when its 95% interval holds
    it: the exact Poisson interval of a count and (reading V9) the exact binomial interval of the share."""
    st = pytest.importorskip("scipy.stats")
    for k in (0, 1, 5, 49, 246, 900):
        lo, hi = RV.poisson_interval(k)
        assert lo == pytest.approx(0.0 if k == 0 else st.chi2.ppf(0.025, 2 * k) / 2, rel=1e-9, abs=1e-12)
        assert hi == pytest.approx(st.chi2.ppf(0.975, 2 * k + 2) / 2, rel=1e-9)
    for x, n in ((0, 10), (1, 10), (49, 246), (55, 291), (10, 10)):
        lo, hi = RV.share_interval(x, n)
        assert lo == pytest.approx(0.0 if x == 0 else st.beta.ppf(0.025, x, n - x + 1), rel=1e-9, abs=1e-12)
        assert hi == pytest.approx(1.0 if x == n else st.beta.ppf(0.975, x + 1, n - x), rel=1e-9)
    assert RV.f_holds(246 * 1.24, 246) and not RV.f_holds(246 * 1.26, 246) and RV.f_holds(0.16, 0.20)
    assert RV.part_word(True, 0, 1, 5) == "holds"
    assert RV.part_word(False, 30.0, 70.0, 49.0) == "consistent (within noise)"
    assert RV.part_word(False, 50.0, 70.0, 49.0) == "does not hold"
    assert RV.claim_word(["holds", "holds"]) == "holds"
    assert RV.claim_word(["holds", "consistent (within noise)"]) == "holds or is consistent (within noise)"
    assert RV.claim_word(["does not hold", "does not hold"]) == "does not hold"
    assert RV.claim_word(["holds", "does not hold"]) == "holds in part"
    assert RV.claim_word(["cannot be tested here (denominator not above 0)"]) == "cannot be tested here"
    assert RV.claim_word(["holds", "cannot be tested here (denominator not above 0)"]) == "holds"


def test_f_claim58_rows(btc_cw):
    ctx = context(btc_cw)
    rows = RV.claim58(NS(context=lambda s: ctx))
    assert len(rows) == 6                                              # 2 volumes x 3 parts, on cw
    keys = {"claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start", "end",
            "volume", "ours", "video", "count", "of", "lo", "hi", "consistent", "information"}
    assert all(set(r) == keys and r["claim"] == 58 and r["class"] == "F" and r["symbol"] == BTC for r in rows)
    graded = [r for r in rows if not r["information"]]
    assert [r["part"] for r in graded] == ["flips", "triangles", "triangles per flip"]
    assert all(r["volume"] == "Binance BTCUSDT volume" and r["window"] == "cw" for r in graded)
    assert all(r["volume"] == "Exness tick volume" for r in rows if r["information"])
    cnt = RV.claim58_counts(ctx, "cw")
    fl, tr = cnt["flips_up"] + cnt["flips_down"], cnt["triangles_up"] + cnt["triangles_down"]
    f, t, s = graded
    assert (f["ours"], f["video"], t["ours"], t["video"]) == (fl, 246.0, tr, 49.0)
    assert s["ours"] == pytest.approx(tr / fl) and s["video"] == 0.20 and (s["count"], s["of"]) == (tr, fl)
    for r in graded:
        assert r["holds"] == (abs(r["ours"] / r["video"] - 1) <= 0.25)
        assert r["verdict"] == RV.part_word(r["holds"], r["lo"], r["hi"], r["video"])
        assert r["lo"] <= r["ours"] <= r["hi"] and r["consistent"] == (r["verdict"] == "consistent (within noise)")
        assert (r["start"], r["end"]) == (cnt["start"], cnt["end"])
    assert RV.claim_word([r["verdict"] for r in graded]) in ("holds", "holds or is consistent (within noise)",
                                                            "holds in part", "does not hold")
    # the evidence's windows (ev.windows, ev.window) and span; the claims' windows only; e1 only after both freezes
    same = RV.claim58(NS(context=lambda s: ctx, window="cw", span=lambda w, s: S.window_span3(w, s)))
    assert [r["ours"] for r in same] == [r["ours"] for r in rows]
    with pytest.raises(ValueError):
        RV.claim58(NS(context=lambda s: ctx, windows=("cw-a",)))
    with pytest.raises(S.SealedError):
        RV.claim58(NS(context=lambda s: ctx, windows=("cw", "e1")))
    # a share with no flip cannot be tested (8.1: no positive denominator)
    none = RV._claim58_parts({"flips_up": 0, "flips_down": 0, "triangles_up": 0, "triangles_down": 0})
    assert none[2]["holds"] is None and none[2]["verdict"] == "cannot be tested here (denominator not above 0)"
    assert none[0]["verdict"] == "does not hold" and none[1]["verdict"] == "does not hold"
    assert RV.claim58(NS(context=lambda s: ctx, symbols=[GOLD, BTC])) == rows      # BTC in the pass: the same rows


def test_f_claim58_gives_no_row_and_reads_no_market_without_btc():
    """Claim 58 is BTC's (8.2: "BTC 4H"): an evidence whose markets leave BTC out (a gold pass) gets no row, and its
    ``context`` is never called (so nothing loads BTC there); its windows are still checked first."""
    def no_market(symbol):
        raise AssertionError(f"claim 58 asked for the market {symbol}")
    for windows in (("cw",), ("cw", "e1"), ("e1",)):
        assert RV.claim58(NS(symbols=[GOLD], context=no_market, windows=windows)) == [], windows
    assert RV.claim58(NS(symbols=[], context=no_market)) == []
    with pytest.raises(ValueError):                                    # not a window of claim 58 (8.1)
        RV.claim58(NS(symbols=[GOLD], context=no_market, windows=("e0",)))


@pytest.fixture(scope="module")
def btc_2020():
    """BTC-like bars inside e1 (2018-11-13 to 2021-01-01): one M1 bar an hour from 2020-06-01 to 2021-01-02, with
    synthetic klines; claim 58 counts there only once both tmp folders are frozen."""
    t = S.s_of("2020-06-01") + 3600 * np.arange((S.s_of("2021-01-02") - S.s_of("2020-06-01")) // 3600, dtype=np.int64)
    rng = np.random.default_rng(59)
    c = 30000.0 + np.cumsum(rng.normal(0.0, 60.0, len(t)))
    o = np.concatenate(([c[0]], c[:-1]))
    mk = S.TMarket3(BTC, {"t": t, "o": o, "h": np.maximum(o, c) + 20.0, "l": np.minimum(o, c) - 20.0, "c": c,
                          "spread_mean": np.full(len(t), 5.0), "n": rng.integers(1, 60, len(t)).astype(np.float64)})
    return with_klines(mk, seed=59)


def test_f_claim58_refuses_e1_before_both_freezes_and_opens_after(btc_2020, folders):
    """3.3 and 8.1 on claim 58's extra: e0, e2 and the forward window are not its windows (ValueError, frozen or not);
    before both freezes e1 raises SealedError, on its own span and on a span inside e1 that the evidence gives and the
    market holds. Once both tmp folders are frozen (stub FINALISTS.md files with a matching sha256) that span gives the
    six rows on e1, every one information (8.1), the Binance rows' notes starting with 8.1's words, the counts those of
    ``claim58_counts`` on the span; e1's own span is then refused only because this market does not hold it."""
    ctx = context(btc_2020)
    inside = ("2020-07-01", "2021-01-01")                              # inside e1; the market holds it
    with_span = lambda windows: NS(symbols=[BTC], context=lambda s: ctx, windows=windows,     # noqa: E731
                                   span=lambda w, s: inside)
    for frozen in (False, True):
        if frozen:
            freeze_both(folders)
        assert S.both_frozen() is frozen
        for w in ("e0", "e2", "fwd"):
            with pytest.raises(ValueError):
                RV.claim58(NS(symbols=[BTC], context=lambda s: ctx, windows=(w,)))
            with pytest.raises(ValueError):
                RV.claim58(with_span((w,)))
        if not frozen:
            with pytest.raises(S.SealedError):
                RV.claim58(NS(symbols=[BTC], context=lambda s: ctx, windows=("e1",)))       # e1's own span
            with pytest.raises(S.SealedError):
                RV.claim58(with_span(("e1",)))
            with pytest.raises(S.SealedError):
                RV.claim58_counts(ctx, "e1", "auto", inside)
    with pytest.raises(ValueError, match="does not hold"):
        RV.claim58(NS(symbols=[BTC], context=lambda s: ctx, windows=("e1",)))             # from 2018-11-13
    rows = RV.claim58(with_span(("e1",)))
    assert len(rows) == 6 and all(r["window"] == "e1" and r["information"] is True for r in rows)
    assert all(r["claim"] == 58 and r["class"] == "F" and r["symbol"] == BTC for r in rows)
    for volume, label, note in (("auto", "Binance BTCUSDT volume", "information (8.1: the claims on e1); "),
                                ("tick", "Exness tick volume", "information (8.2: Exness tick volume); ")):
        got = [r for r in rows if r["volume"] == label]
        cnt = RV.claim58_counts(ctx, "e1", volume, inside)
        fl, tr = cnt["flips_up"] + cnt["flips_down"], cnt["triangles_up"] + cnt["triangles_down"]
        assert [r["part"] for r in got] == ["flips", "triangles", "triangles per flip"], volume
        assert all(r["note"].startswith(note) for r in got), volume
        assert (got[0]["ours"], got[1]["ours"]) == (fl, tr) and fl > 10 and tr > 0, volume    # half a year's flips
        assert all((r["start"], r["end"]) == (cnt["start"], cnt["end"]) for r in got), volume
        assert inside[0] <= cnt["start"][:10] and cnt["end"][:10] <= inside[1], volume


# ───────────────────────────── (g) describe, warm, the counts ─────────────────────────────

def test_g_every_row_reads_in_words():
    for s in C.GRID_SYMBOLS:
        for v in RV.variants(s):
            text = RV.describe(v)
            p = v.params
            assert text.startswith(RV.signal_words(v)) and "Status: " + C.words("status", p["status"]) in text
            if p["filter"] != "F0":
                assert C.FILTER_WORDS[p["filter"]] in text
            assert C.EXIT_WORDS[p["exit"]] in text and C.STOP_WORDS[p["stop"]] in text and f"on {v.tf} bars" in text
            if p["rule"] == "VS-H":
                assert "reads no volume" in text and "Binance" not in text
            elif p["volume"] == "tick":
                assert "Exness tick volume" in text
            elif s == BTC:
                assert "Binance BTCUSDT spot volume" in text
            else:
                assert "its tick volume" in text
            if p["status"] == "VST information":
                assert "CC BY-NC-SA 4.0" in text
    assert "default_rng([20261128, crc32(row id)])" in RV.describe(VAR[vid(GOLD, "4H", "VS-P")])
    assert "triangles of Volume SuperTrend AI" in RV.describe(VAR[vid(BTC, "4H", "VS-T-TICK")])
    assert "ATR(10)" in RV.describe(VAR[vid(GOLD, "4H", "VS-T", "LS", "F0", "X0", "SA")])


def test_g_warm_computes_what_build_reads(gold_walk):
    ctx = context(gold_walk, rates=(0.3, 0.25))
    vs = RV.variants(GOLD)
    RV.warm(ctx, vs + RV.variants(BTC))                               # another symbol's rows are skipped
    before = len(ctx.cache)
    for v in vs:
        RV.build(v, ctx)
    assert len(ctx.cache) == before                                    # nothing left to compute


# ───────────────────────────── (h) real markets (opt-in, through the lock) ─────────────────────────────

REAL_ROWS = {
    GOLD: [vid(GOLD, "1H", "VS-T"), vid(GOLD, "4H", "VS-T", "LS", "E200"), vid(GOLD, "1D", "VS-T", "LO"),
           vid(GOLD, "4H", "VS-T", "LS", "F0", "XT2"), vid(GOLD, "4H", "VS-C"), vid(GOLD, "1H", "VS-F", "LS", "E200"),
           vid(GOLD, "4H", "VS-G"), vid(GOLD, "1H", "VS-H"), vid(GOLD, "4H", "VS-P"),
           vid(GOLD, "4H", "VS-T", "LS", "F0", "X0", "SA"), vid(GOLD, "4H", "VS-T", "LS", "F0", "XCOL")],
    BTC: [vid(BTC, "1H", "VS-T"), vid(BTC, "4H", "VS-T", "LS", "E200"), vid(BTC, "1D", "VS-T", "LO"),
          vid(BTC, "1H", "VS-T", "LS", "STH"), vid(BTC, "4H", "VS-C"), vid(BTC, "1H", "VS-F", "LS", "E200"),
          vid(BTC, "4H", "VS-G"), vid(BTC, "1H", "VS-H"), vid(BTC, "4H", "VS-P"),
          vid(BTC, "4H", "VS-T", "LS", "F0", "X0", "SA"), vid(BTC, "4H", "VS-T", "LS", "F0", "XCOL"),
          vid(BTC, "4H", "VS-T-TICK")],
}
# 2.3 and 3.5 Part 3: BTC's 1H Binance volume holds the three outage runs (2018-02-08, 2018-06-26, 2019-05-15), so 1H
# is not examinable (data) on e0 and e1 and on the windows that hold e1's run (full, 8y, new); every other window of
# that series has warm-up events only; no other series of VST's line has a run
NOT_EXAMINABLE = {(BTC, "1H", "auto", w) for w in ("e0", "e1", "full", "8y", "new")}


def _real_skip():
    if os.environ.get(REAL_ENV) != "1" and os.environ.get(REAL_ENV_ALL) != "1":
        pytest.skip(f"real markets: run through heavy.sh with {REAL_ENV}=1 (PREREG 3.6)")


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_h_real_markets_truncation_and_zero_volume(symbol):
    """On gold's and BTC's real bars from the data start to 2026-11-13 (``load3``): the truncation test of 7.5 item 2
    at sampled bars of each row kind (``values=False``), with VS-P's dv rates of the full market given to every cut,
    and 6.7's zero-volume assertion against the plan's expected decisions. Only whether each passed is printed."""
    _real_skip()
    failed = []
    try:
        mk = S.load3(symbol)
        ctx = S.Context3(mk)
        rates = RV.placebo_rates(ctx, "4H")
        made = []

        def make(m):
            made.append(len(m.t))
            c = S.Context3(m)
            RV.use_placebo_rates(c, "4H", rates)
            return c
        for row in REAL_ROWS[symbol]:
            v = VAR[row]
            made.clear()
            if not C.truncation_check(mk, lambda c: RV.build(v, c), samples=2, context=make, values=False) == []:
                failed.append(f"truncation {row}")
            if len(made) < 4 or min(made) >= len(mk.t):                   # the full market and three cuts at least
                failed.append(f"truncation {row} (too few cuts)")
        expected = {}
        decisions = RV.zero_volume_decisions(ctx)
        for (tf, src, w) in decisions:
            expected[(tf, src, w)] = (symbol, tf, src, w) not in NOT_EXAMINABLE
        if not RV.check_zero_volume(ctx, expected):
            failed.append("the zero-volume decisions")
        warm_up = {k: x.merge_from is not None for k, x in decisions.items()}
        if any(warm_up[k] != (symbol == BTC and k[:2] == ("1H", "auto")) for k in warm_up):
            failed.append("the zero-volume warm-up events")
    except Exception as e:                                             # noqa: BLE001 - nothing of the bars is shown
        failed.append(f"an error ({type(e).__name__})")
    print(f"{symbol}: real-market checks {'passed' if not failed else 'failed'}")
    if failed:
        pytest.fail(f"{symbol}: failed: {', '.join(failed)} (details withheld, PREREG 3.4)", pytrace=False)


# ───────────────────────────── (i) hygiene ─────────────────────────────

FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_vst.py", "tests/test_tradeiq3_rules_vst.py"])
def test_i_no_loader_or_scorer_of_studies_1_2_is_called(path):
    """PREREG 3.3: study 4's code calls no loader or scorer of tradeiq_market, tradeiq2_market, external or store, and
    assigns to no module attribute of theirs (the study's static scan is tests/test_tradeiq3_static.py)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    mods = {"M", "TM", "X", "store", "M2", "external", "tradeiq_market", "tradeiq2_market"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in mods:
                assert node.func.attr not in FORBIDDEN, f"{path}:{node.lineno}: {node.func.value.id}.{node.func.attr}"
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id in mods:
                    raise AssertionError(f"{path}:{node.lineno}: assigns {tgt.value.id}.{tgt.attr}")
