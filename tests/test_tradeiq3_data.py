"""
Study 4's data (``backtesting/research/tradeiq3_data.py``): DATA.md's two parts (PREREG 2.4), the data rule (3.7),
the warm-up rule (3.5) and the rows' examinability (3.5, 6.12, 7.2, 7.6).

(a) The calendar of the holes (reading 1: round 2's on gold, one rule for both studies, its PREREG 4.2) equals, minute
    by minute, an independent New York-time construction widened by 5 minutes (gold, and the indices with the US
    exchange holidays); none on BTC, gold's on silver and the FX pairs. A hole is a silence of more than a minute
    outside the calendar, its length the time outside the closures, counted by its part inside a span.
(b) The data rule: the expected M1 bars (2019 and 2020, pro-rated), the deficient quarters (fewer than half; a hole
    longer than 24 hours, strictly), each window's own part quarters, the runs kept and "not examinable (data)";
    reading 3's exception for US30m (its reference from its data start, per second) and the guard on any other
    reference quarter before a data start.
(c) The bars and the formula: W of 3.5's table from its EMA and Wilder terms, the closed bars at a window's start,
    the compared bars, an EMA's W and a late first valid bar deciding the formula.
(d) The merge checks: a series that merges late (the merge bar, both offsets where the longer fits, a window that
    starts before run B), where the longer fits both must pass (either failing alone fails), floats by their bits,
    exact levels, F's flag ``valid`` left out of the comparison (reading 8), a series of several timeframes on a
    late-start market, and study 2's dashboard (FS) with its first ready bar.
(e) Zero volume: runs inside a span ("data"), before it (a merge check from the bar after the run, passing or
    failing), after it (ignored), a run in the W bars before a window (inside its span, to the bar), a run holding a
    day's first bar for PS's VWAP; part 1's list of runs of ten and BTC's kline gaps.
(f) The rows: the words of 3.5 and 7.6 (data, warm-up, matched row's warm-up), the status of 7.2, a required window
    the data rule leaves not examinable (data) waived for every row of its symbol (reading 15) while a series-level
    "data" still fails a row, rows unranked by a "data" series on d, v or dv, and 6.12's counts.
(g) The commands on synthetic markets (parts 1 and 2, examinable, the command line): every file and block written,
    the selection's readers, and nothing printed that is a value (a price, a level, a spread), only counts, dates,
    pass or fail and merge bars; the spread diagnostic only in its block and only on d, v and dv; part 2 refused on a
    load that ends before a window of part 1 (reading 13) and on a transfer market (reading 12), and an error inside
    a read's checks reported by its type only (reading 16).
(h) The rule modules' series through part 2's checks with their production computes: the two port additions
    (``tradeiq3_rules_st``'s ST-PINE on ``pine_supertrend``, ``tradeiq3_rules_rmi``'s RMI-R on ``rmi(osc="rsi")``),
    PPST's tie series and AT-ALT, and their F on the bars (reading 7); SNP-2020's F, its first bar of 2020 (the PS
    module's ``label_valid``: ready and date_allowed), which makes its 4H series "not examinable (data)" on BTC's e0
    and e1 (its zero-volume span then starts at the data start) and "(warm-up)" on gold's e0, e2 and e1.

Synthetic markets only (PREREG 3.3): M1 times and bars made here, no store, no Binance file, no real bar. Prices lie
near 7.8e8 (gold) and 5.6e8 (BTC), so that a printed price or level would show as a number with nine digits before
its decimal point. No profit, loss or trade of any rule is computed.
"""

from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from dateutil.easter import easter

from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq3_data as D
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C

DAY, HOUR = 86400, 3600
GOLD, BTC = "XAUUSDm", "BTCUSDm"
LEVEL = {GOLD: 777_777_777.0, BTC: 555_555_555.0}      # nine digits before the decimal point: unmistakable if printed
AMP = {GOLD: 40.0, BTC: 300.0}
SPREAD = {GOLD: 0.4321, BTC: 12.3456}
PRICE = re.compile(r"(?<![\d.])\d{9}\.\d")              # a price or a level as DATA.md or a CSV would show it


# ───────────────────────────── synthetic markets ─────────────────────────────

def minutes(a, z, drop=()):
    """Every minute of [a, z) but the ``drop`` spans (BTC's clock)."""
    a_s, z_s = S.s_of(a), S.s_of(z)
    t = a_s + 60 * np.arange((z_s - a_s) // 60, dtype=np.int64)
    for x, y in drop:
        t = t[(t < S.s_of(x)) | (t >= S.s_of(y))]
    return t


def covered(cv, s):
    i = int(np.searchsorted(cv[:, 0], S.s_of(s), side="right")) - 1
    return i >= 0 and S.s_of(s) < int(cv[i, 1])


def ny_closed(t, index=False):
    """Per M1 minute (UTC open times ``t``), whether gold's schedule has it closed, classified minute by minute in New
    York local time: an independent construction of reading 1's calendar (no widening): Friday from 17:00 to Sunday
    18:00, Monday to Thursday 17:00-18:00, and the session of each holiday (New Year's Day, Good Friday by dateutil's
    Easter, Christmas Day; a Saturday one on the Friday before, a Sunday one on the Monday after; ``index``: also the
    US exchange holidays) from the day before 17:00 to the day 18:00."""
    loc = pd.to_datetime(np.asarray(t, np.int64), unit="s", utc=True).tz_convert("America/New_York")
    wd = np.asarray(loc.dayofweek)
    mins = np.asarray(loc.hour) * 60 + np.asarray(loc.minute)
    closed = ((wd == 4) & (mins >= 17 * 60)) | (wd == 5) | ((wd == 6) & (mins < 18 * 60))
    closed |= (wd <= 3) & (mins >= 17 * 60) & (mins < 18 * 60)
    day = pd.DatetimeIndex(loc.tz_localize(None)).normalize()
    hol = set()
    for y in range(int(day.min().year) - 1, int(day.max().year) + 2):
        base = [pd.Timestamp(y, 1, 1), pd.Timestamp(easter(y)) - pd.Timedelta(days=2), pd.Timestamp(y, 12, 25)]
        if index:
            base += [pd.Timestamp(y, 7, 4)] + ([pd.Timestamp(y, 6, 19)] if y >= 2022 else [])
            for month, wday, nth in ((1, 0, 3), (2, 0, 3), (9, 0, 1), (11, 3, 4)):
                first = pd.Timestamp(y, month, 1)
                base.append(first + pd.Timedelta(days=(wday - first.dayofweek) % 7 + 7 * (nth - 1)))
            last = pd.Timestamp(y, 5, 31)
            base.append(last - pd.Timedelta(days=(last.dayofweek - 0) % 7))
        for h in base:                                       # observed: Saturday -> Friday, Sunday -> Monday
            hol.add(h - pd.Timedelta(days=1) if h.dayofweek == 5 else h + pd.Timedelta(days=1) if h.dayofweek == 6
                    else h)
    hd = np.isin(day.values, np.array(sorted(hol), dtype="datetime64[ns]"))
    nd = np.isin((day + pd.Timedelta(days=1)).values, np.array(sorted(hol), dtype="datetime64[ns]"))
    closed |= (hd & (mins < 18 * 60)) | (nd & (mins >= 17 * 60))
    return closed


def gold_minutes(a, z, drop=()):
    """Every minute of [a, z) that gold's schedule has open (``ny_closed``), but the ``drop`` spans."""
    t = minutes(a, z, drop)
    return t[~ny_closed(t)]


def market(symbol, t, seed=1, spike=None):
    """A TMarket3 on the M1 times ``t``: swings of about 23, 4.3 and 0.9 days around ``LEVEL`` (so the trend rules
    flip), tick counts 1-59, the spread ``SPREAD``; ``spike``: an M1 time whose bid high is 7% above its open (a
    flagged bar)."""
    rng = np.random.default_rng(seed)
    t = np.asarray(t, np.int64)
    n = len(t)
    x = (t - t[0]) / DAY
    a = AMP[symbol]
    c = (LEVEL[symbol] + a * np.sin(2 * np.pi * x / 23.0) + 0.4 * a * np.sin(2 * np.pi * x / 4.3)
         + 0.15 * a * np.sin(2 * np.pi * x / 0.9) + np.cumsum(rng.normal(0.0, 0.002 * a, n)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.004 * a, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.004 * a, n))
    if spike is not None:
        k = int(np.searchsorted(t, S.s_of(spike)))
        h[k] = o[k] * 1.07
    m1 = {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, SPREAD[symbol]),
          "n": rng.integers(1, 60, n).astype(np.float64)}
    return S.TMarket3(symbol, m1)


def with_klines(mk, missing=()):
    """BTC's klines set on the market as ``set_klines3`` sets them (synthetic: one per Exness hour, the hour's close,
    volume 1-7), without the hours of ``missing`` ((first hour, hours) pairs: Binance outages, volume 0)."""
    h1 = mk.tbars("1H")
    hours = np.asarray(h1.t, np.int64)
    out = np.zeros(len(hours), bool)
    for first, k in missing:
        a = S.s_of(first)
        out |= (hours >= a) & (hours < a + k * HOUR)
    keep = ~out
    mk._binance = {"t": hours[keep], "volume": (1.0 + (np.arange(len(hours)) % 7))[keep].astype(np.float64),
                   "close": np.asarray(h1.c, np.float64)[keep], "off_hour": np.zeros(int(keep.sum()), bool)}
    mk.klines = {"root": "synthetic", "last_day": S.utc(int(mk.t[-1])).date().isoformat()}
    return mk


def plan_of(*spans):
    """A window plan of named windows, each a list of runs (ISO pairs), all kept by the data rule."""
    return {name: {"runs": [(S.s_of(a), S.s_of(z)) for a, z in runs], "data": True} for name, runs in spans}


def series(spec):
    """Register a test series for the length of a test."""
    C.register(spec)
    return spec.key


@pytest.fixture
def scratch_series():
    keys = []
    yield keys
    for k in keys:
        C.unregister(k)


# ───────────────────────────── (a) the calendar and the holes ─────────────────────────────

def test_a_the_gold_calendar_is_round_2s_and_the_others_follow_reading_1():
    a, z = S.s_of("2016-01-01"), S.s_of("2026-11-13")
    gold = D.closures(GOLD, a, z)
    # minute by minute, the closures are New York's schedule (ny_closed) widened by 5 minutes on each side
    for x, y, index in (("2016-01-01", "2018-01-01", False), ("2020-12-01", "2023-02-01", False),
                        ("2020-12-01", "2023-02-01", True)):
        t = minutes(x, y)
        cv = D.closures("USTECm" if index else GOLD, S.s_of(x) - DAY, S.s_of(y) + DAY)
        i = np.searchsorted(cv[:, 0], t, side="right") - 1
        got = (i >= 0) & (t < cv[np.maximum(i, 0), 1])
        want = ny_closed(t, index)
        k = np.concatenate([[0], np.cumsum(want.astype(np.int64))])
        lo, hi = np.clip(np.arange(len(t)) - 5, 0, len(t)), np.clip(np.arange(len(t)) + 6, 0, len(t))
        assert np.array_equal(got, (k[hi] - k[lo]) > 0), (x, y, index)          # dilated by 5 minutes
    assert D.closures(BTC, a, z).shape == (0, 2)
    assert np.array_equal(D.closures("XAGUSDm", a, z), gold)
    assert np.array_equal(D.closures("EURUSDm", a, z), gold) and np.array_equal(D.closures("USDJPYm", a, z), gold)
    idx = D.closures("USTECm", a, z)
    assert (idx[:, 1] - idx[:, 0]).sum() > (gold[:, 1] - gold[:, 0]).sum()       # the US exchange holidays on top
    assert np.all(np.diff(gold[:, 0]) > 0) and np.all(gold[1:, 0] > gold[:-1, 1])  # sorted and disjoint
    # the holidays (observed): Good Friday 2016, Christmas 2016 on a Sunday kept on Monday, New Year 2017 likewise
    for s in ("2016-03-25 12:00", "2016-12-26 12:00", "2017-01-02 12:00", "2022-12-26 12:00"):
        assert covered(gold, s), s
    for s in ("2016-03-24 12:00", "2016-12-27 12:00", "2017-01-03 12:00", "2016-03-23 23:30"):
        assert not covered(gold, s), s
    # the daily break 17:00-18:00 New York (22:00-23:00 UTC in winter, 21:00-22:00 in summer), widened by 5 minutes
    assert covered(gold, "2021-03-09 22:30") and covered(gold, "2021-03-09 21:56")
    assert not covered(gold, "2021-03-09 21:54")
    assert covered(gold, "2021-07-13 21:30") and not covered(gold, "2021-07-13 22:06")
    # the weekend: Friday 17:00 to Sunday 18:00 New York
    assert covered(gold, "2021-07-16 21:10") and covered(gold, "2021-07-18 21:59")
    assert not covered(gold, "2021-07-18 22:06")
    # the indices: Juneteenth from 2022, Thanksgiving, Labor Day; the metals do not close then
    for s in ("2023-06-19 15:00", "2023-11-23 15:00", "2023-09-04 15:00", "2021-01-18 15:00"):
        assert covered(idx, s) and not covered(gold, s), s
    assert not covered(idx, "2021-06-18 15:00")                                   # no Juneteenth before 2022
    assert [d.strftime("%m-%d") for d in D.holidays(GOLD, 2021)] == ["01-01", "04-02", "12-24"]
    assert D.holidays(BTC, 2021) == [] and D.holidays("EURUSDm", 2021) == D.holidays(GOLD, 2021)
    assert set(D.CALENDAR) == {"metal", "fx", "index", "btc"}
    assert [D.market_kind(s) for s in (GOLD, BTC, "XAGUSDm", "EURUSDm", "USTECm", "US30m")] == \
        ["metal", "btc", "metal", "fx", "index", "index"]


def test_a_a_hole_is_a_silence_of_more_than_a_minute_outside_the_closures():
    d0 = S.s_of("2021-03-01")
    at = lambda d, hh, mm=0: S.utc(d0 + d * DAY + hh * HOUR + mm * 60).strftime("%Y-%m-%d %H:%M")
    drops = [(at(1, 10), at(1, 10, 1)), (at(2, 10), at(2, 10, 2)), (at(3, 10), at(3, 10, 30)),
             (at(4, 10), at(4, 12)), (at(5, 6), at(6, 12))]
    t = minutes("2021-03-01", "2021-03-08", drops)
    h = D.holes(BTC, t, "2021-03-01", "2021-03-08")
    assert h["seconds"].tolist() == [120, 1800, 2 * HOUR, 30 * HOUR]             # one missing minute is no hole
    assert h["start_s"].tolist()[0] == S.s_of(at(2, 10)) and h["end_s"].tolist()[0] == S.s_of(at(2, 10, 2))
    # counted by its part inside the span; the span's edges count (a span that starts inside a silence)
    part = D.holes(BTC, t, at(5, 18), "2021-03-08")
    assert part["seconds"].tolist() == [18 * HOUR] and part["start_s"].iloc[0] == S.s_of(at(5, 18))
    sil = D.silences(t, at(5, 18), at(6, 0))
    assert sil.tolist() == [[S.s_of(at(5, 18)), S.s_of(at(6, 0))]]
    assert D.silences(t, at(6, 13), at(6, 14)).shape == (0, 2)
    # gold: the schedule is no hole; a hole across the daily break is one hole, the break left out of its length
    g = gold_minutes("2021-03-01", "2021-03-29")
    assert len(D.holes(GOLD, g, "2021-03-01", "2021-03-29")) == 0
    g2 = gold_minutes("2021-03-01", "2021-03-29", drop=[("2021-03-03 14:00", "2021-03-03 17:00"),
                                                         ("2021-03-09 20:00", "2021-03-09 23:30"),
                                                         ("2021-03-19 18:00", "2021-03-21 22:00")])
    hg = D.holes(GOLD, g2, "2021-03-01", "2021-03-29")
    # 3 h on a Wednesday; 20:00-23:30 UTC around the break [21:55, 23:05): 3.5 h - 70 min; Friday 18:00 UTC to the
    # weekend close (17:00 New York = 21:00 UTC in summer time, less 5 minutes): 2 h 55 min
    assert hg["seconds"].tolist() == [3 * HOUR, int(3.5 * HOUR) - 70 * 60, 2 * HOUR + 55 * 60]
    # BTC has no schedule: the same silences there are holes in full
    hb = D.holes(BTC, g2, "2021-03-01", "2021-03-29")
    assert hb["seconds"].max() > 40 * HOUR


# ───────────────────────────── (b) the data rule ─────────────────────────────

def _btc_times():
    """BTC's clock from 2018-04-01 to 2021-01-01: 2018-Q3 with 3 minutes of every 5 missing (fewer than half, no long
    hole); a 30-hour hole in e1's stub of 2018-Q4 (not in e0's); 25 hours in 2019-Q2 (more than 24); 23 hours in
    2020-Q3 (listed, not deficient); exactly 24 hours in 2020-Q1 (not more than 24)."""
    t = minutes("2018-04-01", "2021-01-01", drop=[("2018-11-20 00:00", "2018-11-21 06:00"),
                                                  ("2019-05-10 00:00", "2019-05-11 01:00"),
                                                  ("2020-08-05 00:00", "2020-08-05 23:00"),
                                                  ("2020-02-03 00:00", "2020-02-04 00:00")])
    q3 = (t >= S.s_of("2018-07-01")) & (t < S.s_of("2018-10-01"))
    thin = q3 & np.isin((t // 60) % 5, (1, 2, 3))
    return t[~thin]


def test_b_the_expected_bars_and_the_deficient_quarters_of_each_window():
    t = _btc_times()
    spans = D.window_spans(BTC, ("e1", "e0"))                     # the plan's spans of BTC (3.1)
    assert spans == {"e1": (S.s_of("2018-11-13"), S.s_of("2021-01-01")), "e0": (S.s_of("2018-04-01"),
                                                                                  S.s_of("2018-11-13"))}
    rule = D.data_rule(BTC, t, spans)
    q = {(r.window, r.quarter): r for r in rule.itertuples(index=False)}
    assert [k[1] for k in q if k[0] == "e0"] == ["2018-Q2", "2018-Q3", "2018-Q4"]          # 3.7: the stub counts
    assert [k[1] for k in q if k[0] == "e1"] == ["2018-Q4"] + [f"{y}-Q{i}" for y in (2019, 2020) for i in (1, 2, 3, 4)]
    ref = D.reference_counts(t)
    assert ref[(2019, 4)] == 92 * 1440 and ref[(2020, 1)] == 91 * 1440 - 1440
    stub = q[("e0", "2018-Q4")]
    assert stub.expected_m1 == round((ref[(2019, 4)] + ref[(2020, 4)]) / 2 * 43 / 92, 1)    # pro-rated by days
    assert stub.m1_bars == 43 * 1440 and not stub.deficient
    assert q[("e0", "2018-Q3")].deficient and q[("e0", "2018-Q3")].reason == "fewer than half of the expected M1 bars"
    assert q[("e0", "2018-Q3")].longest_hole_s == 180                                       # short holes only
    assert q[("e1", "2018-Q4")].deficient and q[("e1", "2018-Q4")].reason == "a hole longer than 24 hours"
    assert q[("e1", "2018-Q4")].holes == "2018-11-20 00:00 to 2018-11-21 06:00 (30.0 h)"
    assert q[("e1", "2019-Q2")].deficient                                                    # 25 hours
    assert not q[("e1", "2020-Q1")].deficient and q[("e1", "2020-Q1")].longest_hole_s == 24 * HOUR   # strict
    assert not q[("e1", "2020-Q3")].deficient and q[("e1", "2020-Q3")].holes_over_1h == 1
    assert D.deficient(rule, BTC, "e0") == ["2018-Q3"] and D.deficient(rule, BTC, "e1") == ["2018-Q4", "2019-Q2"]
    runs = D.runs_table(BTC, rule, spans, t)
    r0 = runs[runs.window == "e0"]
    assert list(zip(r0.start, r0.end)) == [("2018-04-01", "2018-07-01"), ("2018-10-01", "2018-11-13")]
    assert r0.examinable_data.all() and r0.quarters_kept.iloc[0] == 2 and r0.quarters.iloc[0] == 3   # 2 of 3 kept
    r1 = runs[runs.window == "e1"]
    assert list(zip(r1.start, r1.end)) == [("2019-01-01", "2019-04-01"), ("2019-07-01", "2021-01-01")]
    assert r1.examinable_data.all() and r1.first_m1.iloc[0] == "2019-01-01 00:00"
    # fewer than half kept: not examinable (data); a window outside the rule is one run (3.1)
    t2 = t[~((t >= S.s_of("2018-04-01")) & (t < S.s_of("2018-06-15")))]
    rule2 = D.data_rule(BTC, t2, {"e0": spans["e0"]})
    runs2 = D.runs_table(BTC, rule2, {"e0": spans["e0"], "d": (S.s_of("2021-01-01"), S.s_of("2024-01-01"))}, t2)
    e0 = runs2[runs2.window == "e0"]
    assert list(e0.start) == ["2018-10-01"] and not e0.examinable_data.any()
    d = runs2[runs2.window == "d"]
    assert list(zip(d.start, d.end)) == [("2021-01-01", "2024-01-01")] and d.examinable_data.all()


def test_b_the_runs_are_read_back_by_the_selection(tmp_path):
    t = _btc_times()
    spans = D.window_spans(BTC, ("e1", "e0"))
    rule = D.data_rule(BTC, t, spans)
    D._upsert("runs", D.runs_table(BTC, rule, spans, t), [BTC], tmp_path)
    D._upsert("quarters", rule, [BTC], tmp_path)
    assert D.kept_runs(BTC, "e0", tmp_path) == [("2018-04-01", "2018-07-01"), ("2018-10-01", "2018-11-13")]
    assert D.window_examinable(BTC, "e1", tmp_path) is True
    assert S.kept_runs3(*spans["e1"], D.deficient(D.read_table("quarters", tmp_path), BTC, "e1")) == \
        D.kept_runs(BTC, "e1", tmp_path)
    with pytest.raises(KeyError):
        D.kept_runs(GOLD, "e0", tmp_path)
    # a second symbol's rows are added, the first's kept
    D._upsert("runs", D.runs_table(GOLD, None, {"d": (S.s_of("2021-01-01"), S.s_of("2024-01-01"))}), [GOLD], tmp_path)
    assert set(D.read_table("runs", tmp_path)["symbol"]) == {GOLD, BTC}
    assert list(D.read_table("runs", tmp_path)["symbol"])[0] == GOLD                # in the plan's symbol order


def open_minutes(symbol, a, z):
    """Every minute of [a, z) outside the module's own scheduled closures of ``symbol`` (reading 1): a clock with no
    hole, the calendar making none."""
    t = minutes(a, z)
    cv = D.closures(symbol, S.s_of(a) - DAY, S.s_of(z) + DAY)
    i = np.searchsorted(cv[:, 0], t, side="right") - 1
    return t[~((i >= 0) & (t < cv[np.maximum(i, 0), 1]))]


def thinned(t, spans):
    """``t`` without 3 of every 5 minutes inside each [a, z) of ``spans``: 40% of their bars, no hole of an hour."""
    m = np.zeros(len(t), bool)
    for a, z in spans:
        m |= (t >= S.s_of(a)) & (t < S.s_of(z))
    return t[~(m & np.isin((t // 60) % 5, (1, 2, 3)))]


def test_b_us30m_reads_its_reference_from_its_data_start_and_any_other_late_start_raises(monkeypatch):
    """Reading 3: US30m's data start (2020-06-01) leaves 2019's quarters and 2020-Q1 without a bar and 2020-Q2 with
    June only, so 3.7's mean would expect 0 bars in a Q1 and a sixth of a Q2. Its expectation is the bars of the
    whole reference quarters from its data start (2020-Q3, 2020-Q4) per calendar second, times the quarter's
    seconds: three quarters thinned to 40% are deficient, the others kept. Any other symbol with a reference quarter
    before its data start raises, naming the quarter; one with no ruled window (USTECm in part 1) passes."""
    thin = (("2021-01-01", "2021-04-01"), ("2021-07-01", "2021-10-01"), ("2022-04-01", "2022-07-01"))
    t = thinned(open_minutes("US30m", "2020-06-01", "2023-01-01"), thin)
    tr = {"tr": (S.s_of("2021-01-01"), S.s_of("2023-01-01"))}
    rate, used = D.late_reference(t, S.DATA_START["US30m"])
    a, z = S.s_of("2020-07-01"), S.s_of("2021-01-01")
    assert used == ["2020-Q3", "2020-Q4"]
    assert rate == int(np.searchsorted(t, z) - np.searchsorted(t, a)) / float(z - a)
    rule = D.data_rule("US30m", t, tr)
    assert list(rule.quarter) == [f"{y}-Q{q}" for y in (2021, 2022) for q in (1, 2, 3, 4)]
    for r in rule.itertuples(index=False):
        assert r.expected_m1 == round(rate * (r.end_s - r.start_s), 1), r.quarter
        assert r.reference == "2020-Q3, 2020-Q4 (per calendar second; reading 3)", r.quarter
        if r.quarter in ("2021-Q1", "2021-Q3", "2022-Q2"):
            assert r.deficient and r.reason == "fewer than half of the expected M1 bars" and 0.38 < r.share < 0.42
        else:
            assert not r.deficient and 0.95 < r.share < 1.05, (r.quarter, r.share)
    # 3.7's mean as written would keep them all: 2019's quarters hold no bar of a market that starts in 2020-06
    ref = D.reference_counts(t)
    assert ref[(2019, 1)] == ref[(2020, 1)] == 0 and D.expected_m1(ref, "2021-01-01", "2021-04-01") == 0.0
    # the guard: any other symbol (here USTECm, which has no ruled window in the plan) raises per quarter judged
    with pytest.raises(ValueError, match=r"USTECm tr 2021-Q1: its reference quarter 2019-Q1 starts before the "
                                         r"symbol's data start 2020-06-01"):
        D.data_rule("USTECm", t, tr)
    assert len(D.data_rule("USTECm", t, {})) == 0                       # part 1's call: no ruled window, no raise
    monkeypatch.setattr(D, "LATE_REFERENCE", ())
    with pytest.raises(ValueError, match="US30m tr 2021-Q1"):
        D.data_rule("US30m", t, tr)
    # markets whose data start precedes 2019 are untouched (the synthetic e1 of part 1's flow starts after it)
    assert all(S.s_of(S.DATA_START[s]) <= S.s_of("2019-01-01") for s in S.ALL_SYMBOLS if s not in ("USTECm", "US30m"))


# ───────────────────────────── (c) the bars and the formula ─────────────────────────────

def test_c_w_is_3_5s_formula():
    assert [D.ema_bars(n) for n in (200, 50, 10, 5, 55, 89, 21, 34)] == [461, 116, 23, 12, 127, 205, 49, 79]
    assert [D.wilder_bars(n) for n in (14, 10, 20, 21)] == [63, 44, 90, 95]
    w = lambda key, tf: C.get(key).w[tf]
    assert w("ATR(14)", "1H") == 13 + D.wilder_bars(14) == 76
    assert w("ST (10, 3)", "4H") == w("PPST", "4H") == w("PMAX", "4H") == 9 + D.wilder_bars(10) == 53
    assert w("RSI(14)", "1D") == w("RMI", "1D") == w("AT-R", "4H") == 14 + D.wilder_bars(14) == 77
    assert w("ADX(14, 14)", "4H") == 27 + D.wilder_bars(14) == 90
    assert w("EMA(200)", "1D") == D.ema_bars(200) == 461 and w("EMA(50) of 1D", "1D") == D.ema_bars(50) == 116
    assert w("the slope of that EMA(50)", "1D") == D.ema_bars(50) + 1
    assert w("SNP-X", "1H") == D.ema_bars(21) and w("SNP-X", "4H") == w("SNP-X", "1D") == D.ema_bars(34)
    assert w("PS labels", "4H") == 89 * 3 >= max(D.ema_bars(89), 19 + D.wilder_bars(20), 21 + D.wilder_bars(21))
    assert w("PS labels", "1H") == 55 * 3 >= max(D.ema_bars(55), 27 + D.wilder_bars(14))
    assert w("study 2's dashboard", "4H") is None and D.warm_bars(None, 300) == 300 and D.warm_bars(76, 13) == 76
    assert D.warm_bars(10, 50) == 50 and D.warm_bars(None, None) is None


def test_c_the_closed_bars_and_the_compared_bars():
    mk = market(GOLD, gold_minutes("2021-03-01", "2021-04-12"))
    b = mk.tbars("1D")
    at = S.s_of("2021-03-15")                                        # a Monday: Friday's bar closed on Saturday 00:00
    n = D.closed_bars(b, at)
    assert int(b.tc[n - 1]) <= at < int(b.tc[n]) and n == int(np.sum(b.tc <= at))
    h4 = mk.tbars("4H")
    segs = D.segments(h4, [(S.s_of("2021-03-15 02:00"), S.s_of("2021-03-17"))])
    k0, k1 = segs[0]
    assert int(h4.tc[k0]) <= S.s_of("2021-03-15 02:00") < int(h4.tc[k0 + 1])     # the bar in force at the start
    assert int(h4.tc[k1]) < S.s_of("2021-03-17") <= int(h4.tc[k1 + 1])           # the last one closing before the end
    assert D.first_bar_at(h4, int(mk.t[0]) + 7 * DAY) == int(np.searchsorted(h4.t, int(mk.t[0]) + 7 * DAY))


def test_c_an_ema_w_and_a_late_first_valid_bar_decide_the_formula(scratch_series):
    mk = market(BTC, minutes("2021-03-01", "2021-05-30"))
    ctx = S.Context3(mk)
    W = D.ema_bars(20)
    assert W == 47

    def ema20(o, h, l, c, v, t, **_):
        e = I.ema(c, 20, seed="first")
        return {"above": c > e, "below": c < e, "valid": np.isfinite(e)}

    def late(o, h, l, c, v, t, **_):
        return {"up": c > np.roll(c, 1), "valid": np.arange(len(c)) >= 50}

    scratch_series.append(series(C.SeriesSpec("TEST EMA(20)", ("1D",), {"1D": W}, False, compute=ema20)))
    scratch_series.append(series(C.SeriesSpec("TEST LATE", ("1D",), {"1D": 10}, False, compute=late)))
    reads = [C.Read("TEST EMA(20)", "1D", ""), C.Read("TEST LATE", "1D", "")]
    plan = plan_of(("early", [("2021-03-31", "2021-04-10")]), ("late", [("2021-04-30", "2021-05-20")]))
    out = D.series_checks(ctx, reads, plan)
    s = out["series"].set_index("series")
    assert s.loc["TEST EMA(20)", "F"] == 0 and s.loc["TEST EMA(20)", "W_used"] == 47
    assert s.loc["TEST LATE", "F"] == 50 and s.loc["TEST LATE", "W"] == 10 and s.loc["TEST LATE", "W_used"] == 50
    ex = {(r.series, r.window): r for r in out["examinable"].itertuples(index=False)}
    assert ex[("TEST EMA(20)", "early")].bars_at_start == 30 and not ex[("TEST EMA(20)", "early")].examinable
    assert ex[("TEST EMA(20)", "early")].reason == "warm-up" and ex[("TEST EMA(20)", "early")].detail == \
        "30 closed bars, W 47"
    assert ex[("TEST EMA(20)", "late")].bars_at_start == 60 and ex[("TEST EMA(20)", "late")].examinable
    assert not ex[("TEST LATE", "early")].examinable and ex[("TEST LATE", "late")].examinable
    assert ex[("TEST LATE", "late")].merge == "" and ex[("TEST LATE", "late")].zero_volume == ""   # neither applies


# ───────────────────────────── (d) the merge checks ─────────────────────────────

def _sticky(t0):
    """A state that one bar toggles (day 3), one bar resets (day 40) and one bar toggles again (day 50): from a start
    after day 3, the state differs from the data start's until day 40."""
    toggles = {t0 + 3 * DAY, t0 + 50 * DAY}
    reset = t0 + 40 * DAY

    def compute(o, h, l, c, v, t, **_):
        s, out = 0, np.zeros(len(t), np.int8)
        for i, x in enumerate(np.asarray(t, np.int64)):
            if int(x) in toggles:
                s ^= 1
            if int(x) == reset:
                s = 0
            out[i] = s
        return {"state": out}
    return compute


def test_d_a_series_that_merges_late(scratch_series):
    mk = market(BTC, minutes("2021-03-01", "2021-05-10"))
    ctx = S.Context3(mk)
    t0 = int(mk.t[0])
    scratch_series.append(series(C.SeriesSpec("TEST STICKY", ("1H",), {"1H": 5}, True, compute=_sticky(t0))))
    read = C.Read("TEST STICKY", "1H", "")
    d = lambda k, hh=0: S.utc(t0 + k * DAY + hh * HOUR).strftime("%Y-%m-%d %H:%M")
    plan = plan_of(("w1", [(d(20), d(35))]), ("w2", [(d(45), d(60))]), ("w3", [(d(25), d(35)), (d(41), d(50))]),
                   ("w4", [(d(5), d(10))]))
    out = D.series_checks(ctx, [read], plan, offsets=(30, 7))       # 30 days stands in for 182 on a short market
    m = out["merge"]
    for chk in ("30 days", "7 days"):
        g = m[m.check == chk]
        assert set(g.merge_bar) == {d(40)}                                       # the reset bar: merged for good
    b30 = m[m.check == "30 days"].set_index("window")
    assert not b30.loc["w1", "applies"] and b30.loc["w2", "applies"] and b30.loc["w2", "passed"]   # 30 days fits w2
    b7 = m[m.check == "7 days"].set_index("window")
    assert b7.loc["w1", "applies"] and not b7.loc["w1", "passed"] and b7.loc["w2", "passed"]
    assert b7.loc["w2", "b_start"] == d(7) and not b7.loc["w4", "passed"]       # w4 starts before run B's first bar
    ex = out["examinable"].set_index("window")
    assert not ex.loc["w1", "examinable"] and ex.loc["w1", "reason"] == "warm-up"
    assert ex.loc["w1", "detail"] == "the merge check from the data start plus 7 days fails"
    assert ex.loc["w1", "merge"] == "fail"
    assert ex.loc["w2", "examinable"] and ex.loc["w2", "merge"] == "pass"
    assert not ex.loc["w3", "examinable"]                                        # its first run is not merged
    assert not ex.loc["w4", "examinable"]
    # the shim's default offsets: 182 days does not fit this market, 7 days does
    out2 = D.series_checks(ctx, [read], plan)
    assert set(out2["merge"].check) == {"182 days", "7 days"}
    assert not out2["merge"][out2["merge"].check == "182 days"].applies.any()


def _toggles(t0, days):
    """A state that toggles on each of ``days`` (days from the data start) and keeps its value between them."""
    at = {t0 + k * DAY for k in days}

    def compute(o, h, l, c, v, t, **_):
        s, out = 0, np.zeros(len(t), np.int8)
        for i, x in enumerate(np.asarray(t, np.int64)):
            if int(x) in at:
                s ^= 1
            out[i] = s
        return {"state": out}
    return compute


@pytest.mark.parametrize("days, fails", [((20, 60), "30 days"), ((3, 20), "7 days")])
def test_d_where_the_longer_offset_fits_both_must_pass(scratch_series, days, fails):
    """3.5 Part 2: "Where 182 days fits, both offsets are run and both must pass". On [day 40, day 50] the 30-day check
    (standing in for 182) fits. Toggles on days 20 and 60 fail it alone (run B from day 30 misses day 20; run B from
    day 7 sees both); toggles on days 3 and 20 fail the 7-day check alone (run B from day 7 misses day 3; run B from
    day 30 misses both and agrees). Either way the series is not examinable."""
    mk = market(BTC, minutes("2021-03-01", "2021-05-20"), seed=13)
    ctx = S.Context3(mk)
    t0 = int(mk.t[0])
    scratch_series.append(series(C.SeriesSpec("TEST TOGGLES", ("1H",), {"1H": 5}, True, compute=_toggles(t0, days))))
    d = lambda k: S.utc(t0 + k * DAY).strftime("%Y-%m-%d %H:%M")      # noqa: E731
    out = D.series_checks(ctx, [C.Read("TEST TOGGLES", "1H", "")], plan_of(("w", [(d(40), d(50))])), offsets=(30, 7))
    m = out["merge"].set_index("check")
    assert m.applies.all()
    assert {c: bool(p) for c, p in m.passed.items()} == {"30 days": fails != "30 days", "7 days": fails != "7 days"}
    ex = out["examinable"].iloc[0]
    assert not ex.examinable and ex.reason == "warm-up" and ex.merge == "fail"
    assert ex.detail == f"the merge check from the data start plus {fails} fails"


def test_d_the_flag_valid_gives_f_and_the_merge_check_leaves_it_out(scratch_series):
    """Reading 7 and 8: ``valid`` gives F, and the merge check leaves it out (3.5 Part 2 compares the values a rule
    reads): a run B whose ``valid`` is still False on a window's bars, where every other output agrees, passes there.
    The two runs must still give the same outputs."""
    a = np.arange(6, dtype=np.int8)
    assert D._agreement({"x": a, "valid": np.ones(6, bool)}, {"x": a[2:], "valid": np.zeros(4, bool)}, 2).all()
    assert not D._agreement({"x": a, "valid": np.ones(6, bool)}, {"x": a[2:] + 1, "valid": np.ones(4, bool)}, 2).any()
    with pytest.raises(AssertionError):
        D._agreement({"x": a, "valid": np.ones(6, bool)}, {"x": a[2:]}, 2)
    mk = market(BTC, minutes("2021-03-01", "2021-04-20"), seed=5)
    ctx = S.Context3(mk)

    def late_flag(o, h, l, c, v, t, **_):                    # a bar's own event; the flag 30 bars after the run's start
        return {"up": np.asarray(c) > np.asarray(o), "valid": np.arange(len(c)) >= 30}

    scratch_series.append(series(C.SeriesSpec("TEST FLAG", ("4H",), {"4H": 5}, True, compute=late_flag)))
    b = mk.tbars("4H")
    j = D.first_bar_at(b, int(mk.t[0]) + 7 * DAY)
    iso = lambda k: S.utc(int(b.tc[k])).strftime("%Y-%m-%d %H:%M")    # noqa: E731
    out = D.series_checks(ctx, [C.Read("TEST FLAG", "4H", "")], plan_of(("w", [(iso(j + 2), iso(j + 20))])),
                          offsets=(7,))
    assert out["series"].iloc[0].F == 30 and out["series"].iloc[0].W_used == 30
    m = out["merge"].iloc[0]
    assert m.applies and m.passed and m.merge_bar == S.utc(int(b.t[j])).strftime("%Y-%m-%d %H:%M")
    assert out["examinable"].iloc[0].merge == "pass" and out["examinable"].iloc[0].examinable
    Bv = C.series_values(ctx, C.Read("TEST FLAG", "4H", ""), start=j)          # the flag itself differs there
    assert not np.array_equal(C.series_values(ctx, C.Read("TEST FLAG", "4H", ""))["valid"][j:], Bv["valid"])


def test_d_floats_by_their_bits_and_the_exact_levels(scratch_series):
    a = np.array([1.0, np.nan, 2.0, 0.0])
    b = np.array([1.0, np.nan, np.nextafter(2.0, 3.0), -0.0])
    assert D._same(a, b).tolist() == [True, True, False, False]                   # -0.0 is not 0.0 by its bits
    assert D._same(np.array([1, 2], np.int8), np.array([1, 3], np.int8)).tolist() == [True, False]
    with pytest.raises(AssertionError):
        D._agreement({"x": np.zeros(5)}, {"y": np.zeros(3)}, 2)
    assert D._merge_bar(np.array([True, False, True, True]), 10) == 12
    assert D._merge_bar(np.array([True, False]), 3) is None
    assert D._merge_bar(np.ones(3, bool), 4) == 4
    mk = market(BTC, minutes("2021-03-01", "2021-04-20"))
    ctx = S.Context3(mk)

    def highest5(o, h, l, c, v, t, **_):                     # an exact level of a finite window: NaN on bars 0-3
        x = np.asarray(h, np.float64)
        return {"lvl": np.max(np.stack([I.hist(x, k) for k in range(5)]), axis=0)}

    scratch_series.append(series(C.SeriesSpec("TEST H5", ("4H",), {"4H": 5}, True, exact=("lvl",),
                                              compute=highest5)))
    plan = plan_of(("w", [("2021-03-20", "2021-04-10")]))
    out = D.series_checks(ctx, [C.Read("TEST H5", "4H", "")], plan, offsets=(7,))
    b = mk.tbars("4H")
    j = D.first_bar_at(b, int(mk.t[0]) + 7 * DAY)
    assert out["merge"].merge_bar.iloc[0] == S.utc(int(b.t[j + 4])).strftime("%Y-%m-%d %H:%M")  # 4 bars of NaN in B
    assert out["examinable"].examinable.iloc[0]


def test_d_a_series_of_several_timeframes_runs_b_on_a_late_start_market(scratch_series):
    mk = market(GOLD, gold_minutes("2021-03-01", "2021-05-24"))
    ctx = S.Context3(mk)

    def ctx_series(c, tf):                                   # the 4H close against the last 3 closed 1D closes' max
        dd = c.bars("1D")
        m3 = np.max(np.stack([I.hist(np.asarray(dd.c, np.float64), k) for k in range(3)]), axis=0)
        val = S.htf_at(dd, m3, c.bars(tf))
        with np.errstate(invalid="ignore"):
            return {"above": np.asarray(c.bars(tf).c) > val, "ready": np.isfinite(val)}

    scratch_series.append(series(C.SeriesSpec("TEST CTX", ("4H",), {"4H": None}, True, compute_ctx=ctx_series)))
    read = C.Read("TEST CTX", "4H", "")
    plan = plan_of(("w", [("2021-04-05", "2021-05-03")]), ("early", [("2021-03-08", "2021-03-12")]))
    out = D.series_checks(ctx, [read], plan, offsets=(7,))
    b = mk.tbars("4H")
    s = out["series"].iloc[0]
    assert s.W == "" and s.F == int(np.argmax(ctx_series(ctx, "4H")["ready"])) and s.W_used == s.F   # W = F
    m = out["merge"].set_index("window")
    j = D.first_bar_at(b, int(mk.t[0]) + 7 * DAY)
    assert m.loc["w", "b_start"] == S.utc(int(b.t[j])).strftime("%Y-%m-%d %H:%M") and m.loc["w", "passed"]
    assert S.s_of(m.loc["w", "merge_bar"]) > int(b.t[j]) and S.s_of(m.loc["w", "merge_bar"]) < int(b.t[j]) + 9 * DAY
    assert not m.loc["early", "passed"]
    with pytest.raises(ValueError):                          # a series of several timeframes is never sliced
        C.series_values(ctx, read, start=j)


def test_d_studys_2_dashboard_fs_gives_its_first_ready_bar_as_w():
    mk = market(GOLD, gold_minutes("2021-03-01", "2022-04-04"), seed=52)
    ctx = S.Context3(mk)
    read = C.Read("study 2's dashboard", "4H", "")
    ready = np.asarray(C.series_values(ctx, read)["ready"])
    b = mk.tbars("4H")
    assert ready.any() and not ready[0] and (np.diff(ready.astype(np.int8)) >= 0).all()
    F = int(np.argmax(ready))
    assert 30 < F < len(b) - 200
    iso = lambda k: S.utc(int(b.tc[k])).strftime("%Y-%m-%d %H:%M")
    plan = plan_of(("before F", [(iso(F - 30), iso(F + 10))]), ("after F", [(iso(F + 50), iso(len(b) - 2))]))
    out = D.series_checks(ctx, [read], plan, offsets=(7,))
    s = out["series"].iloc[0]
    assert s.F == F and s.W_used == F and s.W == ""                                # 3.5: FS's W is F
    ex = out["examinable"].set_index("window")
    assert not ex.loc["before F", "formula"] and ex.loc["after F", "formula"]
    assert set(out["merge"].check) == {"7 days"} and len(out["merge"]) == 2


# ───────────────────────────── (e) zero volume ─────────────────────────────

R1, R3, R2 = ("2021-03-07 02:00", 12), ("2021-03-21 22:00", 3), ("2021-04-20 03:00", 10)


@pytest.fixture(scope="module")
def btc_outages():
    """BTC with three Binance outages: 12 hours on 7 March, 3 hours across midnight on 21-22 March, 10 hours on 20
    April (2.3's kinds of runs)."""
    return with_klines(market(BTC, minutes("2021-03-01", "2021-05-20"), seed=7), (R1, R3, R2))


def _zero_series():
    def vst_like(o, h, l, c, v, t, **_):                     # blanked for 20 bars after a 10-bar window of no volume
        x = np.asarray(v, np.float64)
        dead = np.zeros(len(x), bool)
        cs = np.concatenate([[0.0], np.cumsum(x)])
        dead[9:] = (cs[10:] - cs[:-10]) == 0.0
        blank = np.zeros(len(x), bool)
        for i in np.flatnonzero(dead):
            blank[i:i + 21] = True
        return {"blank": blank, "side": np.asarray(c) > I.hist(np.asarray(c, np.float64), 1)}

    def sticky_vol(o, h, l, c, v, t, **_):                   # remembers every dead window for good
        x = np.asarray(v, np.float64)
        cs = np.concatenate([[0.0], np.cumsum(x)])
        dead = np.zeros(len(x), np.int64)
        dead[9:] = ((cs[10:] - cs[:-10]) == 0.0).astype(np.int64)
        return {"parity": (np.cumsum(dead) % 2).astype(np.int8)}

    def vwap_like(o, h, l, c, v, t, **_):                    # the day's volume so far: restarts on each day's first bar
        x = np.asarray(v, np.float64)
        day = np.asarray(t, np.int64) // DAY
        out = np.zeros(len(x), bool)
        acc, prev = 0.0, None
        for i in range(len(x)):
            acc = x[i] if day[i] != prev else acc + x[i]
            prev = day[i]
            out[i] = acc > 0
        return {"defined": out}

    return [C.SeriesSpec("TEST VST-LIKE", ("1H", "4H"), {"1H": 20, "4H": 20}, False, compute=vst_like, volume=True,
                         zero_run=10),
            C.SeriesSpec("TEST STICKY-VOL", ("1H",), {"1H": 20}, False, compute=sticky_vol, volume=True, zero_run=10),
            C.SeriesSpec("TEST VWAP-LIKE", ("1H",), {"1H": 20}, False, compute=vwap_like, volume=True, zero_run=20,
                         day_first=("1H",))]


def test_e_zero_volume_inside_before_and_after_a_span(btc_outages, scratch_series):
    ctx = S.Context3(btc_outages)
    for spec in _zero_series():
        scratch_series.append(series(spec))
    reads = [C.Read("TEST VST-LIKE", "1H", "auto"), C.Read("TEST VST-LIKE", "1H", "tick"),
             C.Read("TEST STICKY-VOL", "1H", "auto"), C.Read("TEST VWAP-LIKE", "1H", "auto"),
             C.Read("TEST VST-LIKE", "4H", "auto")]
    plan = plan_of(("wa", [("2021-03-06", "2021-03-12")]), ("wb", [("2021-03-28", "2021-04-10")]),
                   ("wc", [("2021-04-18", "2021-05-10")]))
    out = D.series_checks(ctx, reads, plan)
    ex = {(r.series, r.volume, r.tf, r.window): r for r in out["examinable"].itertuples(index=False)}
    v = lambda w, key="TEST VST-LIKE", vol="auto", tf="1H": ex[(key, vol, tf, w)]
    # VST-like (10 bars): the run of 7 March inside wa's span, before wb's (settled by the check after it), and the
    # run of 20 April inside wc's; the 3-hour run counts for no 10-bar window
    assert (v("wa").zero_volume, v("wa").examinable, v("wa").reason) == ("inside the span", False, "data")
    assert "2021-03-07 02:00 to 2021-03-07 14:00" in v("wa").detail
    assert (v("wb").zero_volume, v("wb").zero_merge, v("wb").examinable) == ("before the span", "pass", True)
    assert (v("wc").zero_volume, v("wc").reason) == ("inside the span", "data")
    # Exness tick volume has no bar of volume 0
    assert all(v(w, vol="tick").zero_volume == "none" and v(w, vol="tick").examinable for w in ("wa", "wb", "wc"))
    # a memory of the run for good: the merge check after it fails, a warm-up event that is not settled
    st = lambda w: v(w, key="TEST STICKY-VOL")
    assert (st("wb").zero_volume, st("wb").zero_merge, st("wb").reason) == ("before the span", "fail", "warm-up")
    # PS's VWAP: the 3-hour run counts because it holds a day's first bar; the 12- and 10-hour ones do not
    vw = lambda w: v(w, key="TEST VWAP-LIKE")
    assert vw("wa").zero_volume == "none" and vw("wa").examinable
    assert (vw("wb").zero_volume, vw("wb").zero_merge, vw("wb").examinable) == ("before the span", "pass", True)
    assert vw("wc").zero_volume == "before the span" and vw("wc").examinable
    # 4H: the outages zero 2 consecutive 4H bars at most, shorter than 10
    assert all(v(w, tf="4H").zero_volume == "none" for w in ("wa", "wb", "wc"))
    z = out["zero_series"]
    got = {(r.series, r.run_start, r.bars) for r in z.itertuples(index=False)}
    assert got == {("TEST VST-LIKE", "2021-03-07 02:00", 12), ("TEST VST-LIKE", "2021-04-20 03:00", 10),
                   ("TEST STICKY-VOL", "2021-03-07 02:00", 12), ("TEST STICKY-VOL", "2021-04-20 03:00", 10),
                   ("TEST VWAP-LIKE", "2021-03-21 22:00", 3)}
    sticky = z[(z.series == "TEST STICKY-VOL") & (z.run_start == "2021-03-07 02:00")]
    assert sticky.merge_bar.iloc[0] == "none"                                      # they never agree again
    dec = out["examinable"]
    assert set(dec[dec.zero_volume != ""].series) == {"TEST VST-LIKE", "TEST STICKY-VOL", "TEST VWAP-LIKE"}


def test_e_a_run_in_the_w_bars_before_a_window_is_inside_its_span(scratch_series):
    """3.5 Part 3: the span runs "from W bars before the start of the window's first run". A 12-hour Binance outage
    (1H bars 624-635) and TEST VST-LIKE (W 20): a window starting on bar 644 (the run 8 bars before it) or on bar 655
    (its span starts on the run's last bar) holds the run, "data", though the run lies outside the window; one
    starting on bar 656 does not (the run is a warm-up event, and the 20-bar blanking after it still covers bar 655,
    the bar in force at the window's start, so its zero-volume merge check fails). The same edge as the VST rule
    module's own "edge" / "next" case, whose decisions 6.7's assertion compares with these."""
    mk = with_klines(market(BTC, minutes("2021-03-01", "2021-04-20"), seed=9), (("2021-03-27 00:00", 12),))
    scratch_series.append(series(_zero_series()[0]))
    plan = plan_of(("lead-in", [("2021-03-27 20:00", "2021-04-05")]), ("edge", [("2021-03-28 07:00", "2021-04-05")]),
                   ("next", [("2021-03-28 08:00", "2021-04-05")]))
    ex = D.series_checks(S.Context3(mk), [C.Read("TEST VST-LIKE", "1H", "auto")], plan)["examinable"]
    ex = ex.set_index("window")
    assert list(ex.bars_at_start) == [644, 655, 656] and set(ex.W_used) == {20}
    for w in ("lead-in", "edge"):
        assert (ex.loc[w, "zero_volume"], ex.loc[w, "examinable"], ex.loc[w, "reason"]) == ("inside the span", False,
                                                                                             "data"), w
        assert "2021-03-27 00:00 to 2021-03-27 12:00" in ex.loc[w, "detail"], w
    assert ex.loc["next", "zero_volume"] == "before the span" and ex.loc["next", "reason"] == "warm-up"
    assert ex.loc["next", "zero_merge"] == "fail" and not ex.loc["next", "examinable"]


def test_e_part_1_lists_runs_of_ten_and_the_kline_gaps(btc_outages):
    ctx = S.Context3(btc_outages)
    z = D.zero_volume_table(ctx)
    assert list(zip(z.tf, z.source, z.start, z.bars)) == [("1H", "Binance BTCUSDT", "2021-03-07 02:00", 12),
                                                          ("1H", "Binance BTCUSDT", "2021-04-20 03:00", 10)]
    assert list(z.end) == ["2021-03-07 14:00", "2021-04-20 13:00"] and not z.day_first.any()
    g = D.kline_gaps(ctx)
    assert list(zip(g.start, g.hours, g.midnight)) == [("2021-03-07 02:00", 12, False), ("2021-03-21 22:00", 3, True),
                                                       ("2021-04-20 03:00", 10, False)]
    gold = S.Context3(market(GOLD, gold_minutes("2021-03-01", "2021-03-29")))
    assert len(D.zero_volume_table(gold)) == 0 and len(D.kline_gaps(gold)) == 0
    first = D.day_first(ctx.bars("4H"))
    assert first.sum() == len(np.unique(np.asarray(ctx.bars("4H").t) // DAY))
    # PS's VWAP (6.4): a run shorter than 20 bars counts when it holds a day's first bar, and only then
    across = SimpleNamespace(t=np.array([23, 24, 25, 26]) * HOUR)         # 23:00, then the next day's 00:00 ..
    within = SimpleNamespace(t=np.array([0, 1, 2, 3]) * HOUR)
    v = np.array([1.0, 0.0, 0.0, 1.0])
    assert D.counted_runs(C.get("PS labels"), "1H", v, across) == [(1, 2)]
    assert D.counted_runs(C.get("PS labels"), "1H", v, within) == []
    assert D.counted_runs(C.get("PS labels"), "1D", v, across) == []                  # no VWAP on 1D


# ───────────────────────────── (f) the rows ─────────────────────────────

def _row_tables():
    rows = [C.variant(GOLD, "4H", "st", "ST", "LS", "F0"), C.variant(GOLD, "4H", "ppst", "PP", "LS", "E200"),
            C.variant(GOLD, "1D", "st", "ST", "LS", "E200"), C.variant(BTC, "1H", "vst", "VS-T", "LS", "F0"),
            C.variant(BTC, "4H", "vst", "VS-T-TICK", "LS", "F0", status="sensitivity", volume="tick"),
            C.variant(BTC, "4H", "ppst", "PP", "LO", "F0"), C.claim_rows("EURUSDm", "st")[0]]
    wins = {GOLD: ("d", "e1", "e2", "e0"), BTC: ("d", "e1", "e0"), "EURUSDm": ("cw", "e1")}
    runs = pd.DataFrame([{"symbol": s, "window": w, "examinable_data": not (s == BTC and w == "e0")}
                         for s, ws in wins.items() for w in ws])
    bad = {(GOLD, "e2", "EMA(200)", "1D", ""): "warm-up", (GOLD, "e0", "ST (10, 3)", "4H", ""): "warm-up",
           (BTC, "e1", "VST", "1H", "auto"): "data", (BTC, "d", "VST", "1H", "auto"): "data"}
    ex = []
    for v in rows:
        for r in D.reads_needed([v]):
            for w in wins[v.symbol]:
                k = (v.symbol, w, r.key, r.tf, r.volume)
                ex.append({"symbol": v.symbol, "window": w, "series": r.key, "tf": r.tf, "volume": r.volume,
                           "examinable": k not in bad, "reason": bad.get(k, "")})
    return rows, pd.DataFrame(ex).drop_duplicates(["symbol", "window", "series", "tf", "volume"]), runs


def test_f_the_rows_words_follow_3_5_and_7_6():
    rows, ex, runs = _row_tables()
    st, pp, st1d, vs, tick, pplo, claim = (v.id for v in rows)
    r = D.row_examinability(rows, ex, runs).set_index(["vid", "window"])
    word = lambda vid, w: r.loc[(vid, w), "word"]
    assert word(st, "e0") == "not examinable (warm-up)"                 # ST is its own matched row
    assert word(pp, "e0") == "not examinable (matched row's warm-up)"   # PPST's own series pass, its matched ST's fail
    assert "the matched row's ST (10, 3) on 4H" in r.loc[(pp, "e0"), "detail"]
    assert word(pp, "e1") == "" and r.loc[(pp, "e1"), "examinable"]
    assert word(st1d, "e2") == "not examinable (warm-up)" and word(st1d, "e1") == ""
    assert word(vs, "e1") == "not examinable (data)" and word(vs, "d") == "not examinable (data)"
    assert word(tick, "e1") == "" and word(pplo, "e0") == "not examinable (data)"     # BTC's e0: the data rule
    assert r.loc[(pplo, "e0"), "window_data_fail"] and not r.loc[(vs, "e1"), "window_data_fail"]   # series-level
    assert r.window_data_fail.sum() == sum(v.symbol == BTC for v in rows)          # BTC's e0 only, every BTC row
    assert word(claim, "e1") == "" and set(r.loc[claim].index) == {"cw", "e1"}
    assert r.loc[(pplo, "e1"), "matched_id"] == "BTCUSDm|4H|ST|ST|LO|F0|X0|S2"
    s = D.row_status(D.row_examinability(rows, ex, runs)).set_index("vid")
    assert s.loc[st, "status_7_2"] == "selectable" and s.loc[pp, "status_7_2"] == "selectable"   # e0 is not required
    assert s.loc[st1d, "status_7_2"] == "not examinable" and s.loc[st1d, "not_examinable_on"] == "e2 (warm-up)"
    assert s.loc[vs, "status_7_2"] == "VST information" and not s.loc[vs, "examinable_required"]
    assert s.loc[vs, "not_ranked"] and s.loc[vs, "not_ranked_on"] == "d"           # 3.5 Part 3: not ranked
    assert s.loc[tick, "status_7_2"] == "not eligible" and s.loc[claim, "status_7_2"] == "claim-market information"
    with pytest.raises(KeyError):                                                    # a series without its check
        D.row_examinability(rows, ex[ex.series != "PPST"], runs)
    with pytest.raises(KeyError):                                                    # a required window missing
        D.row_status(D.row_examinability(rows, ex, runs[runs.window != "e2"]))
    assert (s.required_waived == "").all()                                           # e0 is no required window


def _grid_of(rows):
    """grid.csv's columns ``tradeiq3_select.statuses`` reads, for the rows of ``_row_tables``."""
    return pd.DataFrame([{"symbol": v.symbol, "vid": v.id, "status": v.params.get("status", ""),
                          "module": v.params.get("module", ""), "family": v.family} for v in rows])


@pytest.mark.parametrize("sym, w", [(GOLD, "e2"), (GOLD, "e1"), (BTC, "e1")])
def test_f_a_required_window_the_data_rule_leaves_out_is_waived(sym, w, tmp_path):
    """Reading 15 (3.7: "the champions of that symbol can at most 'pass the windows that remain'"; round 2's item 11):
    a required window that the data rule leaves not examinable (data) is waived for every row of the symbol. Every row
    keeps "not examinable (data)" there; the selectable test and examinable_required read the remaining required
    windows (on BTC none: examinable_required stays a bool, True); required_waived names the window; the other symbol
    is untouched; and the selection's reader (``tradeiq3_select.statuses``) accepts the files. Without the column
    (an older file), the strict reading: nothing is waived."""
    from backtesting.research import tradeiq3_select as SEL
    rows, ex, runs = _row_tables()
    st, pp, st1d, vs, tick, pplo, claim = (v.id for v in rows)
    runs = runs.copy()
    runs.loc[(runs.symbol == sym) & (runs.window == w), "examinable_data"] = False
    r = D.row_examinability(rows, ex, runs)
    here = (r.symbol == sym) & (r.window == w)
    assert r[here].window_data_fail.all() and set(r[here].word) == {"not examinable (data)"}
    assert set(r[here].detail) == {"the data rule keeps fewer than half of the window's quarters"}
    s = D.row_status(r).set_index("vid")
    mine = [v.id for v in rows if v.symbol == sym]
    assert (s.loc[mine, "required_waived"] == w).all() and (s.drop(index=mine).required_waived == "").all()
    want = {(GOLD, "e2"): {st: "selectable", pp: "selectable", st1d: "selectable"},          # st1d failed e2 only
            (GOLD, "e1"): {st: "selectable", pp: "selectable", st1d: "not examinable"},      # its e2 still fails
            (BTC, "e1"): {pplo: "selectable", vs: "VST information", tick: "not eligible"}}[(sym, w)]
    assert {v: s.loc[v, "status_7_2"] for v in want} == want
    if (sym, w) == (GOLD, "e1"):
        assert s.loc[st1d, "not_examinable_on"] == "e2 (warm-up)" and not s.loc[st1d, "examinable_required"]
    if sym == BTC:                       # its only required window waived: a bool, True (the zero-volume run is moot)
        assert s.loc[pplo, "examinable_required"] is True and s.loc[vs, "examinable_required"] is True
    other = {GOLD: (pplo,), BTC: (st, pp)}[sym]
    assert all(s.loc[v, "status_7_2"] == "selectable" for v in other) and s.loc[claim, "examinable_required"] == ""
    # the selection reads the files: data_status.csv recomputed from data_rows.csv, and its own checks
    out = tmp_path / "study"
    symbols = list(dict.fromkeys(v.symbol for v in rows))
    D._upsert("rows", r, symbols, out)
    D._upsert("status", D.row_status(r), symbols, out)
    got = SEL.statuses(out, _grid_of(rows))
    assert {v: got.loc[v, "status_7_2"] for v in want} == want
    assert all(bool(got.loc[v, "examinable_required"]) for v in want if want[v] == "selectable")
    # an older file without the column: the strict reading, nothing waived
    strict = D.row_status(r.drop(columns="window_data_fail")).set_index("vid")
    assert (strict.required_waived == "").all()
    assert all(strict.loc[v, "status_7_2"] != "selectable" for v in mine if want.get(v) == "selectable")


def test_f_a_zero_volume_data_series_on_a_required_window_still_fails_its_rows():
    """Reading 15 waives the window-level data rule only: a series-level "data" (3.5 Part 3, a zero-volume run in the
    span) on a required window leaves the window examinable (data) and the rows that read the series not
    examinable there, with nothing waived."""
    rows, ex, runs = _row_tables()
    st, pp = rows[0].id, rows[1].id
    ex = ex.copy()
    k = (ex.symbol == GOLD) & (ex.window == "e1") & (ex.series == "ATR(14)") & (ex.tf == "4H")
    ex.loc[k, "examinable"], ex.loc[k, "reason"] = False, "data"
    r = D.row_examinability(rows, ex, runs).set_index(["vid", "window"])
    assert r.loc[(st, "e1"), "word"] == "not examinable (data)" and not r.loc[(st, "e1"), "window_data_fail"]
    s = D.row_status(r.reset_index()).set_index("vid")
    for v in (st, pp):
        assert (s.loc[v, "status_7_2"], s.loc[v, "not_examinable_on"], s.loc[v, "required_waived"]) == \
            ("not examinable", "e1 (data)", "")


def test_f_6_12s_counts_add_up_and_are_compared():
    for i, total in enumerate(D.PLAN_TOTALS):
        assert sum(p[i] or 0 for p in D.PLAN_6_12.values()) == total
    for fam, p in D.PLAN_6_12.items():                       # rows = selectable + not examinable + VST + not eligible
        assert p[0] == p[1] + (p[2] or 0) + p[6] + p[9], fam
        assert p[3] == p[4] + (p[5] or 0) + p[6] + p[10], fam
    for fam in C.FAMILIES:
        if fam != "VST":
            want = C.expected_rows(fam.lower() if fam != "COMBO" else "combo", GOLD)
            assert sum(want.values()) == D.PLAN_6_12[fam][0], fam
    rows, ex, runs = _row_tables()
    c = D.counts_6_12(D.row_status(D.row_examinability(rows, ex, runs))).set_index("family")
    assert c.loc["ST", "gold_rows"] == 2 and c.loc["ST", "gold_selectable"] == 1
    assert c.loc["ST", "gold_not_examinable"] == 1
    assert c.loc["PPST", "btc_selectable"] == 1 and c.loc["VST", "btc_rows"] == 2
    assert c.loc["VST", "vst_info_examinable_btc"] == 0 and c.loc["VST", "not_eligible_btc"] == 1
    assert c.loc["ST", "gold_rows_differs"] and c.loc["Total", "gold_rows_plan"] == 672


# ───────────────────────────── (g) the commands and what is printed ─────────────────────────────

SYN_WINDOWS = {
    "d": {GOLD: ("2021-01-04", "2021-02-15"), BTC: ("2021-01-04", "2021-02-15")},
    "v": {GOLD: ("2021-02-15", "2021-03-29"), BTC: ("2021-02-15", "2021-03-29")},
    "dv": {GOLD: ("2021-01-04", "2021-03-29"), BTC: ("2021-01-04", "2021-03-29")},
    "cw": {GOLD: ("2021-01-04", "2021-03-22"), BTC: ("2021-01-04", "2021-03-22")},
    "cw-a": {GOLD: ("2021-01-04", "2021-02-15"), BTC: ("2021-01-04", "2021-02-15")},
    "cw-b": {GOLD: ("2021-02-15", "2021-03-22"), BTC: ("2021-02-15", "2021-03-22")},
    "e1": {GOLD: ("2020-11-02", "2021-01-04"), BTC: ("2020-11-02", "2021-01-04")},
    "e2": {GOLD: ("2020-10-19", "2020-11-02")},
    "e0": {GOLD: ("2020-10-12", "2020-10-19"), BTC: ("2020-10-12", "2020-10-19")},
}


@pytest.fixture(scope="module")
def syn_markets():
    gold = market(GOLD, gold_minutes("2020-10-05", "2021-04-05", drop=[("2020-11-11 13:00", "2020-11-11 16:00")]),
                  seed=11, spike="2020-12-02 14:00")
    btc = with_klines(market(BTC, minutes("2020-10-05", "2021-04-05", drop=[("2020-12-08 09:00", "2020-12-08 11:30")]),
                             seed=12), (("2020-10-20 01:00", 11), ("2021-02-03 23:00", 2)))
    return {GOLD: gold, BTC: btc}


def _spans():
    rows = []
    for s in S.ALL_SYMBOLS:
        rows.append({"symbol": s, "role": S.ROLE[s], "months": 6 if s in (GOLD, BTC, "USDJPYm") else 0,
                     "first_month": "2020-10" if s in (GOLD, BTC, "USDJPYm") else "",
                     "last_month": "2021-04" if s in (GOLD, BTC, "USDJPYm") else "",
                     "first_tick": "2020-10-05 00:00:00+00:00" if s in (GOLD, BTC, "USDJPYm") else "",
                     "last_tick": "2021-04-04 23:59:59.500000+00:00" if s in (GOLD, BTC, "USDJPYm") else "",
                     "data_start": S.DATA_START[s], "data_end": S.DATA_END[s]})
    return pd.DataFrame(rows)


def _variants(sym):
    return {GOLD: C.shared_rows(GOLD, "st"), BTC: C.shared_rows(BTC, "at")}[sym]


def _no_value(text, where):
    assert not PRICE.search(text), (where, PRICE.search(text).group(0) if PRICE.search(text) else "")
    for spread in SPREAD.values():
        assert f"{spread}" not in text, where


def test_g_parts_1_and_2_write_every_block_and_print_no_value(syn_markets, tmp_path, capsys):
    out = tmp_path / "study"
    loader = lambda s: syn_markets[s]
    p1 = D.part1([GOLD, BTC], out, loader=loader, spans_fn=_spans, windows=SYN_WINDOWS)
    p2 = D.part2([GOLD, BTC], out, loader=loader, variants_fn=_variants)
    D.examinable(out, variants_fn=_variants)
    printed = capsys.readouterr().out.strip().splitlines()
    ok = re.compile(r"^((XAUUSDm|BTCUSDm): part [12] computed( \(\d+ series, \d+ rows\))?|wrote .*)$")
    assert printed and all(ok.match(x) for x in printed), printed
    assert p1 == p2 == out / "DATA.md"
    text = p1.read_text(encoding="utf-8")
    assert "(not run yet)" not in text and text.startswith("# The data of study 4")
    for name in ("part1", "spans", "usdjpy", "calendar", "quarters", "runs", "holes", "bars", "zero", "flagged",
                 "binance", "spread", "part2", "series", "merge", "zero-series", "examinable", "rows"):
        assert f"<!-- tradeiq3_data:{name} -->" in text and f"<!-- /tradeiq3_data:{name} -->" in text, name
    # nothing printed is a value: no price or level (nine digits before the decimal point), no spread; in the
    # tables every decimal is a share (%), a length in hours, or the Binance check's threshold
    _no_value(text, "DATA.md")
    assert sorted(f.name for f in out.glob("*.csv")) == sorted(D.FILES.values())         # every file written
    for f in sorted(out.glob("*.csv")):
        body = f.read_text(encoding="utf-8")
        if f.name != D.FILES["spread"]:
            _no_value(body, f.name)
    for line in text.splitlines():
        if line.startswith("| ") and not set(line.replace("|", "").strip()) <= set("-"):
            line = re.sub(r"\(\d{1,2}\.\d{1,2}[^)]*\)", "", line)          # the plan's sections, e.g. "(3.7)"
            for m in re.finditer(r"(?<![\d:.])\d+\.\d+", line):          # not a tick time's seconds
                tail = line[m.end():m.end() + 2]
                assert tail.startswith("%") or tail.startswith(" h") or m.group(0) == "0.999", (line, m.group(0))
    # the spread diagnostic: the one value, d, v and dv only, in its own block (3.4)
    sp = D.read_table("spread", out)
    assert set(sp.window) == {"d", "v", "dv"} and set(sp.symbol) == {GOLD, BTC}
    block = text.split("<!-- tradeiq3_data:spread -->")[1].split("<!-- /tradeiq3_data:spread -->")[0]
    outside = text.replace(block, "")
    assert "%" in block and not re.search(r"\d\.\d\d%", outside)
    # the flagged bar is listed by its time, the planted holes by their dates
    fl = D.read_table("flagged", out)
    assert list(fl.time) == ["2020-12-02 14:00"] and fl.windows.iloc[0] == "e1"
    assert [S.s_of("2020-12-08 09:00"), S.s_of("2020-12-08 11:30")] in D.holes_s(BTC, out).tolist()
    hg = D.read_table("holes", out)
    assert ("XAUUSDm", "2020-11-11 13:00", "2020-11-11 16:00") in set(zip(hg.symbol, hg.start, hg.end))
    assert "2020-11-11 13:00" in text and "2020-12-02 14:00" in text
    # part 1's zero volume and the Binance check
    z = D.read_table("zero", out)
    assert list(zip(z.symbol, z.tf, z.start, z.bars)) == [(BTC, "1H", "2020-10-20 01:00", "11")]
    bn = D.read_table("binance", out).set_index("item")
    assert bn.loc["the check (2.3)", "result"] == "pass" and bn.loc["Exness 1H bars without a kline (volume 0)",
                                                                    "result"] == "13"
    # part 2: every series of the rows and of their matched rows, on every window
    ex = D.read_table("examinable", out)
    assert set(ex.window[ex.symbol == GOLD]) == set(SYN_WINDOWS) and set(ex.window[ex.symbol == BTC]) == \
        set(SYN_WINDOWS) - {"e2"}
    assert {"ATR(14)", "ST (10, 3)", "EMA(200)", "SMA(200)", "ADX(14, 14)", "EMA(50) of 1D"} <= set(ex.series)
    assert ("AT", "auto") in set(zip(ex.series, ex.volume))
    zd = D.zero_volume_decisions(BTC, out)
    assert set(zd.series) == {"AT"} and set(zd.zero_volume) <= {"none", "before the span", "inside the span"}
    rows = D.read_table("rows", out)
    assert len(rows) == len(_variants(GOLD)) * len(SYN_WINDOWS) + len(_variants(BTC)) * (len(SYN_WINDOWS) - 1)
    vid = _variants(GOLD)[0].id
    ok_, word = D.row_examinable(vid, "e1", out)
    assert isinstance(ok_, bool) and (word == "" if ok_ else word.startswith("not examinable ("))
    assert set(D.selectable_ids(GOLD, out)) <= {v.id for v in _variants(GOLD)}
    counts = D.read_table("counts", out)
    assert list(counts.family) == list(C.FAMILIES) + ["Total"]
    assert "**The counts differ from 6.12**" in text                           # a subset of the grid differs


def test_g_the_command_line_prints_only_what_it_wrote(syn_markets, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(D, "_LOADER", lambda s: syn_markets[s])
    monkeypatch.setattr(D, "_SPANS", _spans)
    monkeypatch.setattr(D, "_VARIANTS", _variants)
    out = str(tmp_path / "cli")
    D.main(["part1", "--out", out, "--symbols", GOLD])
    D.main(["part2", "--out", out, "--symbols", GOLD])
    D.main(["examinable", "--out", out])
    printed = capsys.readouterr().out.strip().splitlines()
    assert printed and all(re.match(r"^(XAUUSDm: part [12] computed.*|wrote .*)$", x) for x in printed), printed
    assert not any(PRICE.search(x) for x in printed)
    text = (Path(out) / "DATA.md").read_text(encoding="utf-8")
    _no_value(text, "DATA.md (command line)")
    # the plan's own windows on a market of 2020-10 to 2021-04: the exam windows before it hold no bar, so the data
    # rule leaves them not examinable (data); the windows after the market's end are left out (not loaded)
    runs = D.read_table("runs", out)
    assert set(runs.window) == {"e1", "e2", "e0"} and not runs.examinable_data.map(D._truthy).any()
    with pytest.raises(SystemExit):
        D.main(["part3"])


def test_g_part_2_runs_6_7s_assertion_where_the_rows_read_vsts_line(syn_markets, tmp_path, capsys, monkeypatch):
    """6.7: where a symbol's rows read VST's line with a volume, part 2 has the VST rule module check part 2's own
    decisions on part 2's windows (``tradeiq3_rules_vst.check_data_decisions``): one line, passed or failed, nothing
    else; a failure stops part 2 before anything of the symbol is written. Rows that read no VST line run none (the
    printed lines of the tests above)."""
    from backtesting.research import tradeiq3_rules_vst as RV
    loader = lambda s: syn_markets[s]                                        # noqa: E731
    rows = {v.id: v for v in RV.variants(BTC)}
    vst = lambda s: [rows[f"{BTC}|{tf}|VST|{r}|LS|F0|X0|S2"] for tf, r in (("1H", "VS-T"), ("4H", "VS-T"),   # noqa
                                                                           ("4H", "VS-T-TICK"))]
    out = tmp_path / "ok"
    D.part1([BTC], out, loader=loader, spans_fn=_spans, windows=SYN_WINDOWS)
    capsys.readouterr()
    D.part2([BTC], out, loader=loader, variants_fn=vst)
    printed = capsys.readouterr().out.strip().splitlines()
    assert printed.count("VST zero-volume assertion (PREREG 6.7), BTCUSDm: passed") == 1
    assert all(x.startswith(("VST zero-volume assertion", "BTCUSDm: part 2 computed", "wrote ")) for x in printed)
    zd = D.zero_volume_decisions(BTC, out)
    assert {(tf, vol) for tf, vol in zip(zd.tf[zd.series == "VST"], zd.volume[zd.series == "VST"])} == {
        ("1H", "auto"), ("4H", "auto"), ("4H", "tick")}
    bad = tmp_path / "bad"
    D.part1([BTC], bad, loader=loader, spans_fn=_spans, windows=SYN_WINDOWS)
    monkeypatch.setattr(RV, "check_data_decisions", lambda ctx, ex, windows, echo=print: (
        echo(f"VST zero-volume assertion (PREREG 6.7), {ctx.symbol}: failed"), False)[1])
    capsys.readouterr()
    with pytest.raises(AssertionError, match="6.7") as caught:
        D.part2([BTC], bad, loader=loader, variants_fn=vst)
    assert not PRICE.search(str(caught.value))
    assert capsys.readouterr().out.strip() == "VST zero-volume assertion (PREREG 6.7), BTCUSDm: failed"
    assert not (bad / D.FILES["examinable"]).exists() and not (bad / D.FILES["status"]).exists()


def test_g_write_block_keeps_the_rest_of_the_file(tmp_path):
    p = D.write_block("spans", "TEXT-ONE", tmp_path)
    body = p.read_text(encoding="utf-8")
    assert "<!-- tradeiq3_data:spans -->\nTEXT-ONE\n<!-- /tradeiq3_data:spans -->" in body
    p.write_text(body.replace("## Part 2", "A note by hand.\n\n## Part 2"), encoding="utf-8")
    D.write_block("spans", "TEXT-TWO", tmp_path)
    D.write_block("new-block", "appended", tmp_path)
    body = p.read_text(encoding="utf-8")
    assert "A note by hand." in body and "\nTEXT-TWO\n" in body and "TEXT-ONE" not in body
    assert body.rstrip().endswith("<!-- /tradeiq3_data:new-block -->")


def test_g_a_missing_computation_or_rule_module_is_refused(scratch_series):
    scratch_series.append(series(C.SeriesSpec("TEST NO COMPUTE", ("4H",), {"4H": 5}, True)))
    v = C.variant(GOLD, "4H", "st", "ST", "LS", "F0", series=("TEST NO COMPUTE",))
    mk = market(BTC, minutes("2021-03-01", "2021-03-20"))
    with pytest.raises(ValueError, match="TEST NO COMPUTE"):
        D.series_checks(S.Context3(mk), D.reads_needed([v]), plan_of(("w", [("2021-03-10", "2021-03-15")])))
    with pytest.raises(ModuleNotFoundError, match="does not exist yet"):
        D.grid_variants(GOLD, modules=("nosuchkey",))
    with pytest.raises(FileNotFoundError, match="part1"):
        D.part2([GOLD], Path("/nonexistent/folder/for/tradeiq3/data"), variants_fn=_variants)


def _one_st_row(sym):
    return [C.variant(sym, "4H", "st", "ST", "LS", "F0")]


def test_g_part_2_refuses_a_load_that_ends_before_a_window_of_part_1(syn_markets, tmp_path, capsys):
    """Reading 13: part 1 ran with a later end (a forward re-score's ``--end``) and part 2 without it. A window of
    part 1's runs that ends after part 2's load end would hold no bar of its market and be judged on the last bar
    loaded; part 2 raises, naming the window and both ends, before it writes anything of the symbol. On the same load
    it passes."""
    long = syn_markets[BTC]                                   # to 2021-04-05
    short = C.cut_market(long, "2021-03-29")
    wins = {**SYN_WINDOWS, "fwd-1": {BTC: ("2021-03-29", "2021-04-05")}}
    out = tmp_path / "study"
    D.part1([BTC], out, loader=lambda s: long, spans_fn=_spans, windows=wins)
    assert "fwd-1" in set(D.read_table("runs", out).window)
    capsys.readouterr()
    with pytest.raises(ValueError, match=r"BTCUSDm: part 1's data_runs\.csv holds fwd-1 \(to 2021-04-05\), past part "
                                         r"2's load end 2021-03-29 00:00: run part 2 with the --end part 1 ran with"):
        D.part2([BTC], out, loader=lambda s: short, variants_fn=_one_st_row)
    assert not any((out / D.FILES[k]).exists() for k in ("series", "merge", "examinable", "rows", "status", "counts"))
    assert capsys.readouterr().out == ""
    assert D._late_windows(D.read_table("runs", out), BTC, int(long.end_s)) == []
    D.part2([BTC], out, loader=lambda s: long, variants_fn=_one_st_row)
    assert "fwd-1" in set(D.read_table("examinable", out).window)


def test_g_a_transfer_market_has_no_grid_rows_and_examinable_keeps_rows_it_has_no_variants_for(tmp_path):
    """Reading 12: ``tr``'s rows are the frozen champions moved by ``C.transfer_variant`` (7.10), checked at the
    transfer stage. ``grid_variants`` refuses a transfer market (so part 2 without its own variants writes nothing for
    it), and ``examinable`` recomputes only the grid's markets: a transfer market's rows in the files are kept."""
    with pytest.raises(ValueError, match="XAGUSDm: a transfer market has no row of the grid"):
        D.grid_variants("XAGUSDm")
    with pytest.raises(ValueError, match="not a market of the grid"):
        D.grid_variants("NOSUCHm")
    rows, ex, runs = _row_tables()
    tv = C.transfer_variant(rows[0], "XAGUSDm")              # gold's ST row on silver (its own matched row)
    tx = pd.DataFrame([{"symbol": "XAGUSDm", "window": "tr", "series": r.key, "tf": r.tf, "volume": r.volume,
                        "examinable": True, "reason": ""} for r in C.reads_of(tv)])
    truns = pd.DataFrame([{"symbol": "XAGUSDm", "window": "tr", "examinable_data": True}])
    out = tmp_path / "study"
    everyone = [GOLD, BTC, "EURUSDm", "XAGUSDm"]
    D._upsert("runs", pd.concat([runs, truns], ignore_index=True), everyone, out)
    D._upsert("examinable", pd.concat([ex, tx], ignore_index=True), everyone, out)
    D._upsert("rows", D.row_examinability([tv], tx, truns), ["XAGUSDm"], out)
    with pytest.raises(ValueError, match="transfer market"):
        D.part2(["XAGUSDm"], out)
    assert not (out / D.FILES["series"]).exists()
    by_sym = lambda s: [v for v in rows if v.symbol == s]          # noqa: E731
    D.examinable(out, variants_fn=by_sym, log=lambda *_: None)
    got = D.read_table("rows", out)
    assert set(got.symbol) == {GOLD, BTC, "EURUSDm", "XAGUSDm"} and tv.id in set(got.vid)
    with pytest.raises(ValueError, match="transfer market"):
        D.examinable(out, symbols=["XAGUSDm"], log=lambda *_: None)
    assert tv.id in set(D.read_table("rows", out).vid)


def test_g_an_error_in_a_reads_checks_is_reported_by_its_type_only(tmp_path):
    """Reading 16 (3.4; 11, item 9): a port's message can name a bar and a value (AT's: "got nan at bar ..."). An
    error inside a read's checks raises RuntimeError naming the read and the error's type, with no chained error,
    from ``series_checks`` and from part 2, which then writes nothing of the symbol."""
    mk = with_klines(market(BTC, minutes("2020-10-05", "2021-04-05"), seed=12))
    v = np.array(mk._binance["volume"], np.float64)
    v[1234] = np.nan                                         # one bad kline volume (synthetic)
    mk._binance["volume"] = v
    plan = plan_of(("w", [("2021-01-04", "2021-02-15")]))
    with pytest.raises(RuntimeError) as caught:
        D.series_checks(S.Context3(mk), [C.Read("AT", "1H", "auto")], plan)
    msg = str(caught.value)
    assert msg == "BTCUSDm AT 1H auto: ValueError (message withheld, PREREG 3.4; 11, item 9)"
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert "at bar" not in msg and "nan" not in msg.lower() and not PRICE.search(msg)
    out = tmp_path / "study"
    D.part1([BTC], out, loader=lambda s: mk, spans_fn=_spans, windows=SYN_WINDOWS, log=lambda *_: None)
    at_row = [C.variant(BTC, "4H", "at", "AT", "LS", "F0")]
    with pytest.raises(RuntimeError, match=r"^BTCUSDm AT 4H auto: ValueError \(message withheld"):
        D.part2([BTC], out, loader=lambda s: mk, variants_fn=lambda s: at_row, log=lambda *_: None)
    assert not (out / D.FILES["examinable"]).exists() and not (out / D.FILES["rows"]).exists()


@pytest.mark.skipif(S.both_frozen(), reason="after both freezes the shim would load real data")
def test_g_the_default_loader_is_the_shims_and_its_guard_refuses_first(tmp_path):
    """Before both freezes the shim's guard refuses a load past 2026-11-13 and every transfer market before it reads
    anything (PREREG 3.3), so this reads no data: part 1 and part 2 load through ``load3``, with the end given."""
    with pytest.raises(S.SealedError):
        D._load(GOLD, end="2026-11-20")
    with pytest.raises(S.SealedError):
        D._load("XAGUSDm")
    with pytest.raises(S.SealedError):
        D.part1(["AUDUSDm"], tmp_path, spans_fn=_spans)
    assert not any(tmp_path.iterdir())                                       # nothing was written


def test_g_pinned_ends_and_the_spans_table():
    assert D.pinned_end("2026-11-15 23:59:58.123000+00:00") == "2026-11-16 00:00"
    assert D.pinned_end("2026-11-13 21:54:59.935") == "2026-11-13 21:55"
    assert D.pinned_end("") == ""
    sp = D.spans_table(_spans(), pd.DataFrame([{"symbol": GOLD, "m1_bars": 12, "first_m1": "a", "last_m1": "b",
                                                 "load_end": "c"}]))
    g = sp.set_index("symbol")
    assert g.loc[GOLD, "m1_bars"] == "12" and g.loc[BTC, "m1_bars"] == "" and g.loc["XAGUSDm", "first_tick"] == ""
    assert g.loc["USDJPYm", "pinned_end"] == "2021-04-05 00:00"


# ───────────────────────────── (h) the rule modules' series ─────────────────────────────

def test_h_st_pine_from_pine_supertrend_runs_through_part_2():
    """ST-PINE's production compute (``tradeiq3_rules_st._c_pine`` on ``pine_supertrend``) through part 2's checks.
    Its ``direction`` is 0 before bar atr_period - 1 (the port's first bar with an ATR; its line's 0.0 on bar 0 and
    NaN on bars 1-8 are the reference's warm-up artefacts), so F is 9 (reading 7: ``DIRECTION_KEYS``), and the
    table's W 53 applies."""
    from backtesting.research import tradeiq3_rules_st as RST
    mk = market(BTC, minutes("2021-03-01", "2021-05-01"), seed=3)
    ctx = S.Context3(mk)
    read = C.Read("ST-PINE", "4H", "")
    assert C.get("ST-PINE").compute is RST._c_pine
    out = D.series_checks(ctx, [read], plan_of(("w", [("2021-04-01", "2021-04-25")])))
    s = out["series"].iloc[0]
    assert s.F == RST.PINE_INPUTS["atr_period"] - 1 == 9 and s.W == 53 and s.W_used == 53
    assert not np.asarray(C.series_values(ctx, read)["direction"])[:9].any()
    m = out["merge"]
    assert out["examinable"].examinable.iloc[0] and m[m.applies].passed.all() and m.applies.any()


def test_h_the_tie_series_and_at_alt_give_f_from_their_production_computes():
    """Reading 7 on the production computes: PPST's three tie series give F by their ``direction``
    (``tradeiq3_rules_ppst.direction_of``: 0 where the port's trailing line does not exist), AT-ALT by AlphaTrend's
    line ``at`` (``tradeiq3_rules_at._c_at_alt``); each F is the port's own first bar with that line, and the
    table's W applies above it."""
    from backtesting.research import tradeiq3_rules_at as RA
    from backtesting.research import tradeiq3_rules_ppst as RP
    mk = market(GOLD, gold_minutes("2021-03-01", "2021-05-03"), seed=6)
    ctx = S.Context3(mk)
    b = ctx.bars("4H")
    ties = {"PPST (PP-TIE-B)": "both", "PPST (PP-TIE-L)": "left", "PPST (PP-TIE-R)": "right"}
    reads = [C.Read(k, "4H", "") for k in ties] + [C.Read("AT-ALT", "4H", "auto")]
    out = D.series_checks(ctx, reads, plan_of(("w", [("2021-04-05", "2021-04-26")])))
    s = out["series"].set_index("series")
    for key, tie in ties.items():
        tsl = np.asarray(RP.PP.ppst(b.o, b.h, b.l, b.c, **RP.port_inputs(tie))["tsl"], np.float64)
        assert s.loc[key, "F"] == int(np.argmax(np.isfinite(tsl))) and s.loc[key, "W_used"] == 53, key
    line = np.asarray(RA.AT.at(b.o, b.h, b.l, b.c, D.volume_of(ctx, "4H", "auto"))["at"], np.float64)
    assert s.loc["AT-ALT", "F"] == int(np.argmax(np.isfinite(line))) and s.loc["AT-ALT", "W_used"] == 17
    assert (out["series"].F != "").all() and out["examinable"].examinable.all()


def test_h_rmi_r_from_rmi_osc_rsi_runs_through_part_2():
    """RMI-R's production compute (``tradeiq3_rules_rmi._c_rmi_r`` on ``rmi(osc="rsi")``) through part 2's checks:
    W 77, both offsets, no volume read (DEVIATIONS 6: RMI-R reads no volume)."""
    from backtesting.research import tradeiq3_rules_rmi as RR
    mk = market(BTC, minutes("2021-03-01", "2021-05-01"), seed=4)
    ctx = S.Context3(mk)
    read = C.Read("RMI-R", "4H", "")
    assert C.get("RMI-R").compute is RR._c_rmi_r and not C.get("RMI-R").volume
    out = D.series_checks(ctx, [read], plan_of(("w", [("2021-04-01", "2021-04-25")])))
    s = out["series"].iloc[0]
    assert s.W == 77 and s.W_used == 77 and s.volume == ""
    assert set(out["merge"].check) == {"182 days", "7 days"} and out["examinable"].zero_volume.iloc[0] == ""


def test_h_rmi_rs_f_is_its_first_finite_rsi_bar():
    """Reading 7: RMI-R's F on the bars is the first bar with its RSI (``rsi_mfi`` of ``rsi_only``), from the
    compute's ``valid`` output, which the rule module gives (the data module's fix list; until then F is not given
    and the table's W applies, so this test skips)."""
    from backtesting.research import tradeiq3_rules_rmi as RR
    mk = market(BTC, minutes("2021-03-01", "2021-05-01"), seed=4)
    ctx = S.Context3(mk)
    read = C.Read("RMI-R", "4H", "")
    if D.F_FLAG not in C.series_values(ctx, read):
        pytest.skip("tradeiq3_rules_rmi._c_rmi_r gives no `valid` output yet (reading 7: the rule modules' part)")
    b = ctx.bars("4H")
    rsi = np.asarray(RR.rsi_only(b.o, b.h, b.l, b.c)["rsi_mfi"], np.float64)
    out = D.series_checks(ctx, [read], plan_of(("w", [("2021-04-01", "2021-04-25")])))
    s = out["series"].iloc[0]
    assert s.F == int(np.argmax(np.isfinite(rsi))) and 0 < s.F <= 77 and s.W_used == 77


def test_h_snp_2020s_f_is_its_first_bar_of_2020_so_btcs_e0_and_e1_spans_hold_the_outage(monkeypatch):
    """The PS label series' F flag (``tradeiq3_rules_ps.label_valid``, its reading 11): the port's ``ready`` (L222)
    and ``date_allowed`` (L306). SNP-2020's start date makes its F its first 4H bar opening at or after 2020-01-01,
    and the W applied is F. Synthetic BTC from 2018-01-01 (one M1 bar an hour) with a 32-hour Binance outage that
    zeroes seven 4H bars and holds a day's first one, as 3.5 Part 3 expects of 2018-02-08's: on e0 and e1 F is more
    than the closed bars at the start, so the zero-volume span starts at the data start and holds the run, and the
    reason is "data" (ranked before "warm-up"); on a window from 2021 the span starts F bars before it, the bar count
    of 2020, after the run, and the series is examinable. "PS labels" (from the data start) keeps F = W = 267, the
    run before its spans. On gold (tick volume: no bar of volume 0) the same F gives "warm-up" on e0, e2 and e1. With
    the old flag (``ready`` alone) SNP-2020's F was the table's W, and e0 and e1 were examinable."""
    from backtesting.research import tradeiq3_rules_ps as RP
    t = np.arange(S.s_of("2018-01-01"), S.s_of("2021-06-10"), HOUR, dtype=np.int64)
    ctx = S.Context3(with_klines(market(BTC, t, seed=13), (("2018-02-08 01:00", 32),)))
    snp, lab = C.Read(RP.SERIES["SNP-2020"], "4H", "auto"), C.Read(RP.LABELS, "4H", "auto")
    plan = plan_of(("e0", [("2018-04-01", "2018-11-13")]), ("e1", [("2018-11-13", "2021-01-01")]),
                   ("d21", [("2021-01-01", "2021-06-01")]))
    b = ctx.bars("4H")
    F = int(np.searchsorted(b.t, RP.SCRIPT_START))                 # the first 4H bar opening at or after 2020-01-01
    runs = D.counted_runs(C.get(snp.key), "4H", D.volume_of(ctx, "4H", "auto"), b)
    assert len(runs) == 1
    r0, r1 = runs[0]                                                # shorter than 20 bars, counted for the VWAP
    assert r1 - r0 + 1 == 7 < C.get(snp.key).zero_run and D.day_first(b)[r0:r1 + 1].any()
    out = D.series_checks(ctx, [snp, lab], plan)
    s = out["series"].set_index("series")
    assert (s.loc[snp.key, "F"], s.loc[snp.key, "F_time"], s.loc[snp.key, "W"], s.loc[snp.key, "W_used"]) == \
        (F, "2020-01-01 00:00", 267, F)
    assert s.loc[lab.key, "F"] == s.loc[lab.key, "W"] == s.loc[lab.key, "W_used"] == 267
    ex = {(r.series, r.window): r for r in out["examinable"].itertuples(index=False)}
    for w in ("e0", "e1"):
        r = ex[(snp.key, w)]
        assert r.bars_at_start < F and not r.formula and not r.examinable, w
        assert (r.zero_volume, r.reason) == ("inside the span", "data"), w
        assert "a zero-volume run inside the span (2018-02-08 04:00 to 2018-02-09 08:00)" in r.detail, w
        assert ex[(lab.key, w)].formula and ex[(lab.key, w)].zero_volume == "before the span", w
    r = ex[(snp.key, "d21")]
    in_2020 = int(((b.t >= S.s_of("2020-01-01")) & (b.t < S.s_of("2021-01-01"))).sum())
    assert r.formula and r.bars_at_start - F == in_2020 > r1                 # the span starts after the run
    assert (r.zero_volume, r.zero_merge, r.examinable, r.reason) == ("before the span", "pass", True, "")
    # gold: no bar of volume 0, so the same F gives "warm-up" on every window before 2020
    tg = np.arange(S.s_of("2016-01-04"), S.s_of("2021-01-10"), HOUR, dtype=np.int64)
    g = D.series_checks(S.Context3(market(GOLD, tg, seed=14)), [snp],
                        plan_of(("e0", [("2016-04-01", "2017-01-01")]), ("e2", [("2017-01-01", "2018-11-13")]),
                                ("e1", [("2018-11-13", "2021-01-01")])))
    assert g["series"].iloc[0].F_time == "2020-01-01 00:00"
    ge = g["examinable"]
    assert list(ge.window) == ["e0", "e2", "e1"] and not ge.formula.any() and not ge.examinable.any()
    assert set(ge.zero_volume) == {"none"} and set(ge.reason) == {"warm-up"}
    # the old flag (the port's ready alone): F was the table's W, and the run lay before both spans
    monkeypatch.setattr(RP, "label_valid", lambda o: np.asarray(o["ready"], bool))
    old = D.series_checks(ctx, [snp], plan)
    assert old["series"].iloc[0].F == old["series"].iloc[0].W_used == 267
    oe = old["examinable"].set_index("window")
    for w in ("e0", "e1"):
        assert oe.loc[w, "formula"] and oe.loc[w, "zero_volume"] == "before the span" and oe.loc[w, "examinable"], w
