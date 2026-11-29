"""
Precision Sniper [WillyAlgoTrader] v2.3.0 (study 4, TradeIQ video 3; key ``ps``; ``PREREG.md`` 6.4, the spec
``backtest_results/tradeiq_supertrend/survey/spec_sniper.md``): the reconciliation of its two independent ports. The
notes for readers are ``backtest_results/tradeiq_supertrend/porting/ps.md``.

* Port A, ``backtesting/research/tradeiq3_ind_ps.py``: the production port (numpy, numba engine); its own tests are
  ``test_tradeiq3_ind_ps_a.py``.
* Port B, ``tests/tradeiq3_oracle_ps.py``: the oracle, one plain-Python loop over the bars; its own tests are
  ``test_tradeiq3_ind_ps_b.py``.

"Identical" (``identical``) means the same keys in the same order (``KEYS``), the same dtypes (port B's ``DTYPES``)
and shapes, floats bit for bit (the same 64-bit patterns, so the sign of a zero counts; NaN on the same bars), ints
and bools exactly. No tolerance anywhere.

1. Real bars: the reconciliation of record (PREREG 3.3 and 5.6). They load real bars, so they run only when asked
   for, through the agents' lock for memory-heavy jobs (PREREG 3.6); without TRADEIQ3_REAL_PORTS=1 they skip before
   the store is touched, and they skip when the tick store is absent:

       zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 python3 -m pytest -q \\
           tests/test_tradeiq3_ind_ps.py

   The bars are the shim's: ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and
   ``Context3(mk).bars(tf)`` (complete bars; nothing at or after 2026-11-13 00:00 UTC is loaded), from each market's
   data start (``DATA_START``, its store's first month: PREREG 2.1 and 5.6), each market with its own tick (10^-digits,
   PREREG 6.4).
   - XAUUSDm and BTCUSDm, 1H / 4H / 1D. Volume: gold's tick volume, BTC's Binance BTCUSDT volume from the klines
     ``load3`` set on the market (``Context3.volume``, PREREG 2.3), and BTC's Exness tick volume as the second reading
     (row SNP-TICK). Asserted:
     - every key identical with the PREREG's start date (the data start, 6.4's declared deviation), with the script's
       (2020-01-01, row SNP-2020), on both BTC volumes, and with no volume at all (trap 6);
     - every key identical under every alternative reading both ports expose (``ema_seed``, ``tick_math``,
       ``dmi_tr0``, ``dmi_tie``, ``vwap_anchor`` at 17:00 New York, ``htf_align`` with a higher timeframe on) and under
       the input rows of PREREG 6.4 (evidence v1, the two grade filters, the 4H "Conservative" misreading of trap 2);
     - on the ``dv`` decision bars (PREREG 3.1 and 4.1: bars that close after 2021-01-01 00:00 UTC and fill before
       2026-11-13 00:00), the counts recorded at the reconciliation (``_RECORDED``) and the labels each alternative
       changes (``_ALT_LABELS``, ``_ALT_SERIES``). Counts only: no rule is run, no trade list is made, and no profit,
       loss or statistic of the script's internal model (its exits, its targets) is counted or printed (PREREG 3.4,
       disclosure 11.9);
     - the start date changes no label on ``dv``; on 4H the 17:00 New York day starts on exactly the UTC day's bars
       (both symbols), so row SNP-NY 4H gives every key as SNP; "A+ and A" gives every key as "All" on 4H and 1D (row
       SNP-AA);
     - port B's own four reading keywords (``rsi_band``, ``score_eps``, ``engine``, ``first_bar_index``) counted, and
       its ``engine=False`` stream equal to port A's ``cross_accept`` key on every bar.
   - The claim markets EURUSDm, GBPUSDm, USDJPYm and USTECm, 4H (PREREG 5.6 and 6.11), each with its own tick volume
     (2.3) and the PREREG's inputs, the only ones their rows V(PS) and K(PS) read: every key identical, and the ``dv``
     counts recorded (``_RECORDED``, volume "auto": the market's tick volume). ``dv`` is gold's and BTC's span,
     2021-01-01 to 2026-11-13, with the same decision bars.
   - What a failure prints. Until both freezes nothing about a bar before 2021-01-01 is printed, and a check that
     reads the whole span reports pass or fail only (PREREG 3.4, 11 item 9). So assertion rewriting is off in this
     module (PYTEST_DONT_REWRITE), the real-bar checks' messages name ``dv`` bars only (``why_dv``), and every
     failure on the real bars, ``load3``'s included, leaves ``real_check`` as one failure with no traceback and not
     chained to the error behind it: no frame, no argument or local of a frame (the bars of the whole span) and no
     other message is printed. A failed assert of this module is reported by its own message, any other error (a
     port's, the shim's, numpy's, an assertion raised outside this module) by its type only. Never run these tests
     with ``--full-trace`` before both freezes: it prints the frames of ``contextlib`` with their arguments, the error
     behind the failure among them.
2. The three mismatches the reconciliation found, by hand (L186-187, L284; L302-311; trap 13).
3. Hand-made series (zero ranges, flat runs, ties on a whole-number tick, steps, zigzags, outside bars, runs of
   zero-range bars, weekend gaps, no / zero / late volume) under several input sets, and series cut short.
4. Random inputs inside the script's input ranges (L34-L82), every reading and both tick models, higher-timeframe
   bars, VWAP anchors, sessions, date windows, gaps, irregular close times, zero volume and ten tick sizes.
5. The two ports refuse the same bad inputs; the documented differences outside the shared contract.

Line numbers L... are those of the plain-text copy of the owner's script (``textutil -convert txt``, 1,023 lines;
third-party code, cited, never copied).
"""

from __future__ import annotations

import contextlib
import hashlib
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_ps as A

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_ps as B  # noqa: E402

SYMS = ("XAUUSDm", "BTCUSDm")
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")      # PREREG 6.11: the claim markets, reconciled on 4H (5.6)
TFS = {"1H": 3600, "4H": 14400, "1D": 86400}
TFS_OF = {**{s: TFS for s in SYMS}, **{s: {"4H": TFS["4H"]} for s in CLAIMS}}
# PREREG 2.1 and 5.6: each market's data start (its store's first month); 6.4: its digits (the tick is 10^-digits)
START_OF = {"XAUUSDm": "2016-01-01", "BTCUSDm": "2018-01-01", "EURUSDm": "2017-11-01", "GBPUSDm": "2017-11-01",
            "USDJPYm": "2017-11-01", "USTECm": "2020-06-01"}
DIGITS_OF = {"XAUUSDm": 3, "BTCUSDm": 2, "EURUSDm": 5, "GBPUSDm": 5, "USDJPYm": 3, "USTECm": 2}
REAL_END = "2026-11-13"
REAL_ENV = "TRADEIQ3_REAL_PORTS"               # the opt-in of the real-bar tests (run through heavy.sh)
DV = ("2021-01-01", "2026-11-13")                 # PREREG 3.1: the window whose event counts may be printed
YEARS = tuple(range(2021, 2027))
HOUR, DAY = 3600, 86400
MON_2024 = 1704067200                              # 2024-01-01 00:00 UTC, a Monday
NEVER = np.int64(2) ** 62                          # the fill time of a bar whose fill is not in the data


def s_of(day: str) -> int:
    return int(np.datetime64(day + "T00:00:00", "s").astype(np.int64))


# ───────────────────────────── comparison ─────────────────────────────

def identical(x, y) -> list:
    """The keys on which two outputs differ (empty: identical): the keys and their order, dtypes, shapes, floats by
    their 64-bit patterns with NaN on the same bars, the others exactly."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS or A.KEYS != B.KEYS:
        return ["keys"]
    bad = []
    for k in A.KEYS:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != B.DTYPES[k] or b.dtype != B.DTYPES[k] or a.shape != b.shape:
            bad.append(k)
        elif a.dtype.kind == "f":
            na, nb = np.isnan(a), np.isnan(b)
            if not (np.array_equal(na, nb) and np.array_equal(a[~na].view(np.uint64), b[~nb].view(np.uint64))):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.dtype != b.dtype or a.shape != b.shape:
        return (str(a.dtype), a.shape, str(b.dtype), b.shape)
    if a.dtype.kind == "f":
        na, nb = np.isnan(a), np.isnan(b)
        i = np.flatnonzero((na != nb) | (~na & ~nb & (a.view(np.uint64) != b.view(np.uint64))))
    else:
        i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def why(x, y):
    return {k: first_differences(x, y, k) for k in identical(x, y) if k != "keys"}


def why_dv(x, y, b, n=3) -> dict:
    """What a failed comparison on the real bars ``b`` may print (PREREG 3.4, 11 item 9): the keys whose dtype or shape
    differ, and for every other key its first ``n`` differences on dv bars (open time, the two values). Of the bars
    outside dv only whether any of them differs is said."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS:
        return {"keys": "differ"}
    on_dv, outside = {}, False
    for k in A.KEYS:
        a, c = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != B.DTYPES[k] or c.dtype != B.DTYPES[k] or a.shape != c.shape or a.shape != b.dv.shape:
            on_dv[k] = "dtype or shape"
            continue
        if a.dtype.kind == "f":
            na, nc = np.isnan(a), np.isnan(c)
            d = (na != nc) | (~na & ~nc & (a.view(np.uint64) != c.view(np.uint64)))
        else:
            d = a != c
        i = np.flatnonzero(d & b.dv)[:n]
        if len(i):
            on_dv[k] = [(str(np.datetime64(int(b.t[j]), "s")), a[j].item(), c[j].item()) for j in i]
        outside = outside or bool((d & ~b.dv).any())
    return {"dv": on_dv, "outside dv": "differs" if outside else "identical"}


@contextlib.contextmanager
def real_check(*what):
    """A check on the real bars, reported as pass or fail only (PREREG 3.4, 11 item 9). Every failure leaves as one
    failure without a traceback (``pytrace=False``) and not chained to the error behind it (``from None``: in a
    ``contextlib`` helper the ``with`` statement is still handling that error when this frame raises, so only
    ``from None`` stops pytest from printing it under "During handling of the above exception"). So pytest prints no
    frame, no argument or local of a frame (the bars of the whole span, as in ``_alternatives_on``'s ``b`` and ``d``)
    and no message but this one. An assertion raised in this module's own code keeps its message: it is not rewritten
    (PYTEST_DONT_REWRITE) and names dv bars only (``why_dv``). Any other error (by a port, the shim, numpy, or an
    assertion raised outside this module) is reported by its type only, since its message could name a bar or a value
    before 2021-01-01. Skips and pytest's own failures pass through (they are not ``Exception``)."""
    where = " / ".join(map(str, what))
    try:
        yield
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
        tb = e.__traceback__
        while tb.tb_next is not None:            # the frame that raised it
            tb = tb.tb_next
        own = isinstance(e, AssertionError) and tb.tb_frame.f_globals is globals()
        del tb
        said = f"AssertionError: {e}" if own else f"{type(e).__name__} on the real bars"
        raise pytest.fail.Exception(f"{where}: {said}", pytrace=False) from None


def both(o, h, l, c, v, **kw):
    return A.ps(o, h, l, c, v, **kw), B.ps(o, h, l, c, v, **kw)


def changed(x, y, mask, keys=("signal",)) -> int:
    """Bars of ``mask`` on which any of ``keys`` differs between two outputs (floats by value, NaN equal to NaN)."""
    d = np.zeros(len(mask), bool)
    for k in keys:
        a, b = x[k], y[k]
        d |= ~((a == b) | (np.isnan(a) & np.isnan(b))) if a.dtype.kind == "f" else (a != b)
    return int((d & mask).sum())


# ───────────────────────────── 1. the real bars (to 2026-11-13) ─────────────────────────────

# Recorded at the reconciliation (29 Nov 2026) on the dv decision bars, both ports identical, with the PREREG's start
# date (the data start) and the PREREG's volume ("auto": gold tick, BTC Binance, the claim markets tick) or BTC's tick
# volume ("tick"). Gold's and BTC's were recorded on study 2's loader's bars and hold unchanged on load3's (the
# reconciliation of record, 29 Nov 2026); the claim markets' 4H rows were recorded at the reconciliation of record. Per
# series: the dv bars; the labels long / short / of which "RE"; the candidates (pendingDir at L583) / of which
# re-entry candidates / dropped because a trade of their side was open (L591); the candidates' codes 0-11 after the
# momentum rule (L585-588; code 0 passed the gate, and is a label unless already open); trap 1's stream (cross_accept)
# long / short; the fast / slow crosses up / down; the labels per year 2021 .. 2026 (the UTC year in which the label's
# bar closes; a close at exactly 00:00 on 1 January counts for the year before) long / short / RE; the first 16 hex
# digits of the sha256 of the dv label table (open time, side, RE as int64 rows).
_RECORDED = {
    ("XAUUSDm", "1H", "auto"): (34626, (532, 510, 195), (1799, 256, 114),
                                (1140, 0, 0, 0, 120, 0, 2, 0, 537, 0, 0, 0), (479, 466), (771, 772),
                                ((96, 90, 39), (79, 91, 29), (103, 90, 34), (86, 90, 37), (95, 74, 31), (73, 75, 25)),
                                "695b771a75a9a078"),
    ("XAUUSDm", "4H", "auto"): (9368, (44, 34, 11), (287, 20, 33),
                                (97, 0, 0, 0, 11, 0, 0, 0, 179, 0, 0, 0), (44, 42), (133, 134),
                                ((8, 12, 3), (8, 6, 2), (10, 3, 2), (7, 4, 1), (5, 2, 1), (6, 7, 2)),
                                "bd090fb2a110667b"),
    ("XAUUSDm", "1D", "auto"): (1512, (7, 5, 1), (44, 5, 7),
                                (15, 0, 0, 0, 0, 0, 0, 0, 29, 0, 0, 0), (7, 7), (19, 20),
                                ((0, 2, 0), (1, 1, 0), (3, 0, 1), (1, 1, 0), (1, 0, 0), (1, 1, 0)),
                                "8705224331103597"),
    ("BTCUSDm", "1H", "auto"): (51235, (726, 724, 261), (2787, 456, 234),
                                (1649, 0, 0, 0, 307, 0, 2, 0, 829, 0, 0, 0), (702, 686), (1165, 1166),
                                ((123, 142, 46), (111, 132, 35), (154, 116, 63), (121, 102, 41), (123, 128, 46),
                                 (94, 104, 30)),
                                "56c8b3e8bdd36adb"),
    ("BTCUSDm", "1H", "tick"): (51235, (680, 662, 240), (2752, 421, 248),
                                (1553, 0, 0, 0, 298, 0, 2, 0, 899, 0, 0, 0), (671, 642), (1165, 1166),
                                ((121, 132, 46), (97, 128, 33), (133, 94, 51), (117, 98, 37), (121, 114, 43),
                                 (91, 96, 30)),
                                "c9462cb1eb445493"),
    ("BTCUSDm", "4H", "auto"): (12815, (88, 72, 25), (435, 48, 32),
                                (178, 0, 0, 0, 19, 0, 1, 0, 237, 0, 0, 0), (86, 67), (193, 194),
                                ((14, 14, 3), (17, 13, 4), (15, 9, 6), (13, 8, 3), (16, 15, 6), (13, 13, 3)),
                                "6bde9f4a172d246f"),
    ("BTCUSDm", "4H", "tick"): (12815, (65, 56, 18), (422, 35, 35),
                                (134, 0, 0, 0, 16, 0, 1, 0, 271, 0, 0, 0), (65, 51), (193, 194),
                                ((8, 9, 2), (16, 13, 4), (13, 5, 4), (10, 8, 2), (8, 12, 4), (10, 9, 2)),
                                "f3044b6cbada68bf"),
    ("BTCUSDm", "1D", "auto"): (2136, (11, 10, 3), (60, 5, 4),
                                (23, 0, 0, 0, 3, 0, 0, 0, 34, 0, 0, 0), (9, 11), (27, 28),
                                ((2, 2, 0), (1, 3, 0), (1, 0, 0), (3, 1, 1), (2, 1, 0), (2, 3, 2)),
                                "c5981cca571f523b"),
    ("BTCUSDm", "1D", "tick"): (2136, (7, 6, 2), (58, 3, 4),
                                (16, 0, 0, 0, 2, 0, 0, 0, 40, 0, 0, 0), (6, 8), (27, 28),
                                ((2, 1, 0), (0, 2, 0), (1, 0, 0), (1, 1, 0), (1, 0, 0), (2, 2, 2)),
                                "ee943d72866622bd"),
    # the claim markets, 4H, each with its own tick and tick volume (PREREG 6.11)
    ("EURUSDm", "4H", "auto"): (9419, (44, 48, 10), (297, 22, 28),
                                (106, 0, 0, 0, 11, 0, 0, 0, 180, 0, 0, 0), (44, 52), (137, 138),
                                ((4, 9, 1), (9, 10, 2), (9, 5, 1), (8, 8, 1), (7, 8, 3), (7, 8, 2)),
                                "a408d5e2a0be8398"),
    ("GBPUSDm", "4H", "auto"): (9434, (51, 61, 15), (308, 29, 28),
                                (127, 0, 0, 0, 5, 0, 0, 0, 176, 0, 0, 0), (55, 57), (139, 140),
                                ((7, 12, 5), (6, 10, 2), (14, 10, 4), (5, 9, 0), (11, 7, 1), (8, 13, 3)),
                                "26a83f0a3537282f"),
    ("USDJPYm", "4H", "auto"): (9431, (56, 43, 14), (322, 31, 30),
                                (116, 0, 0, 0, 18, 0, 0, 0, 188, 0, 0, 0), (58, 44), (146, 145),
                                ((16, 13, 5), (7, 5, 1), (10, 9, 4), (8, 5, 3), (7, 6, 1), (8, 5, 0)),
                                "e9f619c12301d1ba"),
    ("USTECm", "4H", "auto"): (9191, (62, 58, 20), (301, 35, 27),
                               (134, 0, 0, 0, 12, 0, 1, 0, 154, 0, 0, 0), (63, 51), (133, 133),
                               ((9, 8, 3), (8, 11, 2), (13, 8, 3), (17, 12, 5), (10, 8, 4), (5, 11, 3)),
                               "562ead938f55baff"),
}

# The dv label bars (bars whose ``signal`` differs) that each alternative changes against the base above (data start,
# PREREG volume); the htf_*_close rows against the htf_*_open row of the same mode (trap 4's alignment), the htf_*_open
# rows against the HTF off (the default). Both ports identical on every one of these runs.
_ALT_LABELS = {
    ("XAUUSDm", "1H"): dict(start_2020=0, no_volume=177, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0, dmi_tie_plus=0,
                            evidence_v1=673, grade_a_plus=884, grade_a_plus_a=576, vwap_ny17=35, htf_soft_open=394,
                            htf_soft_close=9, htf_hard_open=580, htf_hard_close=15),
    ("XAUUSDm", "4H"): dict(start_2020=0, no_volume=87, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0, dmi_tie_plus=0,
                            evidence_v1=124, grade_a_plus=54, grade_a_plus_a=0, vwap_ny17=0, preset_conservative=120,
                            htf_soft_open=67, htf_soft_close=0, htf_hard_open=44, htf_hard_close=0),
    ("XAUUSDm", "1D"): dict(start_2020=0, no_volume=10, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0, dmi_tie_plus=0,
                            evidence_v1=20, grade_a_plus=8, grade_a_plus_a=0),
    ("BTCUSDm", "1H"): dict(start_2020=0, no_volume=274, tick_volume=156, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0,
                            dmi_tie_plus=0, evidence_v1=975, grade_a_plus=1143, grade_a_plus_a=734, htf_soft_open=545,
                            htf_soft_close=8, htf_hard_open=843, htf_hard_close=17),
    ("BTCUSDm", "4H"): dict(start_2020=0, no_volume=96, tick_volume=45, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0,
                            dmi_tie_plus=0, evidence_v1=152, grade_a_plus=102, grade_a_plus_a=0,
                            preset_conservative=181, htf_soft_open=111, htf_soft_close=0, htf_hard_open=82,
                            htf_hard_close=2),
    ("BTCUSDm", "1D"): dict(start_2020=0, no_volume=15, tick_volume=8, ema_seed_sma=0, tick_float=0, dmi_tr_hl=0,
                            dmi_tie_plus=0, evidence_v1=26, grade_a_plus=18, grade_a_plus_a=0),
}

# What the readings with no label change still move on dv (bars): the EMA seed, ema_trend's value (bits); the float
# tick model, any price of the plan or the trade (bits) and any decision of the engine (signal, exit, hits, step,
# validity, candidate code); the DMI tie, the ADX value and the ``trending`` flag; the 17:00 New York VWAP day, the
# VWAP value and factor 6 of either side; the HTF alignment, htf_bias (Soft score runs).
_ALT_SERIES = {
    ("XAUUSDm", "1H"): dict(ema_seed_sma=0, tick_float=(31044, 0), dmi_tie_plus=(478, 0), vwap_ny17=(33925, 1968),
                            htf_align_bias=345),
    ("XAUUSDm", "4H"): dict(ema_seed_sma=0, tick_float=(8368, 0), dmi_tie_plus=(0, 0), vwap_ny17=(0, 0),
                            htf_align_bias=39),
    ("XAUUSDm", "1D"): dict(ema_seed_sma=140, tick_float=(1436, 0), dmi_tie_plus=(0, 0)),
    ("BTCUSDm", "1H"): dict(ema_seed_sma=0, tick_float=(44982, 0), dmi_tie_plus=(0, 0), htf_align_bias=564),
    ("BTCUSDm", "4H"): dict(ema_seed_sma=0, tick_float=(10928, 0), dmi_tie_plus=(0, 0), htf_align_bias=54),
    ("BTCUSDm", "1D"): dict(ema_seed_sma=478, tick_float=(1684, 0), dmi_tie_plus=(0, 0)),
}

# Port B's own reading keywords (port A has no such inputs), dv label bars changed against the base; engine_off as
# (label bars changed, labels added, labels lost): the stream of every gate-accepted cross (trap 1's alternative).
_B_ONLY = {
    ("XAUUSDm", "1H"): dict(rsi_band_20=33, score_eps_0=0, first_bar_index_5000=0, engine_off=(293, 98, 195)),
    ("XAUUSDm", "4H"): dict(rsi_band_20=0, score_eps_0=0, first_bar_index_5000=0, engine_off=(30, 19, 11)),
    ("XAUUSDm", "1D"): dict(rsi_band_20=0, score_eps_0=0, first_bar_index_5000=0, engine_off=(4, 3, 1)),
    ("BTCUSDm", "1H"): dict(rsi_band_20=45, score_eps_0=0, first_bar_index_5000=0, engine_off=(460, 199, 261)),
    ("BTCUSDm", "4H"): dict(rsi_band_20=0, score_eps_0=0, first_bar_index_5000=0, engine_off=(43, 18, 25)),
    ("BTCUSDm", "1D"): dict(rsi_band_20=0, score_eps_0=0, first_bar_index_5000=0, engine_off=(5, 2, 3)),
}


def dv_counts(r, b) -> tuple:
    """The tuple of ``_RECORDED`` for one output on the bars ``b`` (event counts only)."""
    dv, s = b.dv, r["signal"]
    cand = (r["cand_dir"] != 0) & dv
    codes = np.bincount(r["cand_code"][cand].astype(np.int64), minlength=12)
    year = b.year
    per_year = tuple((int(((s == 1) & dv & (year == y)).sum()), int(((s == -1) & dv & (year == y)).sum()),
                      int((r["signal_reentry"] & dv & (year == y)).sum())) for y in YEARS)
    m = (s != 0) & dv
    table = np.ascontiguousarray(np.c_[b.t[m], s[m], r["signal_reentry"][m]].astype(np.int64))
    return (int(dv.sum()),
            (int(((s == 1) & dv).sum()), int(((s == -1) & dv).sum()), int((r["signal_reentry"] & dv).sum())),
            (int(cand.sum()), int((cand & r["cand_reentry"]).sum()), int((r["already_open"] & dv).sum())),
            tuple(int(x) for x in codes),
            (int(((r["cross_accept"] == 1) & dv).sum()), int(((r["cross_accept"] == -1) & dv).sum())),
            (int((r["bull_cross"] & dv).sum()), int((r["bear_cross"] & dv).sum())),
            per_year,
            hashlib.sha256(table.tobytes()).hexdigest()[:16])


def ny17_anchor(t) -> np.ndarray:
    """A VWAP period on each bar whose trading day differs from the previous bar's, the day starting at 17:00 New York
    wall-clock time (daylight saving included): PREREG 6.4's SNP-NY row, computed here independently of both ports."""
    import pandas as pd
    wall = pd.to_datetime(np.asarray(t), unit="s", utc=True).tz_convert("America/New_York").tz_localize(None)
    day = np.asarray((wall - pd.Timedelta(hours=17)).normalize().asi8)
    out = np.ones(len(day), np.bool_)
    out[1:] = day[1:] != day[:-1]
    return out


def real_bars(symbol: str) -> NS:
    """One market's complete bars of ``TFS_OF[symbol]`` to 2026-11-13 00:00 UTC (exclusive) from the shim (PREREG 3.3):
    ``tradeiq3_market.load3(symbol)``, from the market's data start, and ``Context3``. Per timeframe: the bars, the
    PREREG's volume (``Context3.volume``: gold and the claim markets tick volume, BTC the Binance volume of the klines
    load3 set) and the tick volume, the fill time of each bar (the first M1 open at or after its close: PREREG 4.1),
    the dv mask and each bar's year, and both ports' outputs with the PREREG's inputs. The M1 bars are released once
    the bars are built. Skips when the store or BTC's kline files are not on this machine; any other error, ``load3``'s
    included, is reported by its type only (``real_check``). The end is written out (load3's default end becomes the
    data end once both freezes exist)."""
    from backtesting.data import store
    from backtesting.research import tradeiq3_market as T3
    start = T3.DATA_START[symbol]
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)          # the repository's own store, as the shim's tests do
        months = store.available_months(symbol)
        if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        with real_check(symbol, "load3"):
            try:
                mk = T3.load3(symbol, end=REAL_END)
            except FileNotFoundError:
                pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    with real_check(symbol, "the bars and the ports' outputs"):
        ctx = T3.Context3(mk)
        d = NS(start=start, m1_first=int(mk.t[0]), m1_last=int(mk.t[-1]), end_s=int(mk.end_s), tick=float(mk.tick),
               klines=None if mk.klines is None else dict(mk.klines),
               kline_day=T3.kline_last_day(mk) if symbol == "BTCUSDm" else None, bars={})
        n_m1 = len(mk.t)
        for tf, sec in TFS_OF[symbol].items():
            b = ctx.bars(tf)
            keep = np.asarray(b.complete, bool)
            ex = np.asarray(b.ex)[keep]
            x = NS(sec=sec, t=b.t[keep].copy(), tc=b.tc[keep].copy(), o=b.o[keep].copy(), h=b.h[keep].copy(),
                   l=b.l[keep].copy(), c=b.c[keep].copy(), v=np.asarray(ctx.volume(tf), np.float64)[keep].copy(),
                   tick_v=np.asarray(ctx.volume(tf, source="tick"), np.float64)[keep].copy(), n_all=len(b.t),
                   fill=np.where(ex < n_m1, mk.t[np.minimum(ex, n_m1 - 1)], NEVER).astype(np.int64))
            x.dv = (x.tc > s_of(DV[0])) & (x.fill < s_of(DV[1]))
            x.year = (x.tc - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970
            d.bars[tf] = x
        del ctx, mk
        for tf, x in d.bars.items():
            x.kw = dict(t=x.t, tc=x.tc, tf_seconds=x.sec, mintick=d.tick, start=int(x.t[0]))
            x.a, x.b = both(x.o, x.h, x.l, x.c, x.v, **x.kw)
    return d


@pytest.fixture(scope="module")
def real():
    """``real_bars`` per market, computed once (one market's M1 bars in memory at a time). Opt-in: without
    TRADEIQ3_REAL_PORTS=1 every real-bar test skips here, before the store is touched (run them through heavy.sh,
    PREREG 3.6)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache[symbol] = real_bars(symbol)
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", SYMS + CLAIMS)
def test_real_bars_nothing_after_the_cut_and_prices_on_the_tick(symbol, real):
    """load3's bars: the market's data start (PREREG 2.1, 5.6), nothing at or after 2026-11-13 00:00 UTC in memory
    (3.3), its own tick (6.4), every bar complete, every price exactly k / 10^digits as the store keeps it, the volumes
    finite and >= 0, BTC's Binance volume from the klines load3 set (2.3), every other market's the tick volume.
    Pass or fail only."""
    d = real(symbol)
    cut = s_of(REAL_END)
    digits = DIGITS_OF[symbol]
    with real_check(symbol):
        assert d.start == START_OF[symbol] and d.end_s == cut, symbol
        assert d.m1_first >= s_of(d.start) and d.m1_last + 60 <= cut, symbol     # nothing after the cut in memory
        assert d.tick == 1 / 10 ** digits, symbol
        if symbol == "BTCUSDm":
            assert d.klines is not None and d.klines["last_day"] == d.kline_day, symbol
        else:
            assert d.klines is None, symbol
        for tf, b in d.bars.items():
            assert len(b.t) == b.n_all and int(b.tc[-1]) <= cut and int(b.t[0]) >= d.m1_first - DAY, (symbol, tf)
            for x in (b.o, b.h, b.l, b.c):                        # the store's prices are k / 10^digits exactly
                assert np.array_equal(np.floor(x * 10 ** digits + 0.5) / 10 ** digits, x), (symbol, tf)
            assert np.isfinite(b.v).all() and (b.v >= 0).all() and np.isfinite(b.tick_v).all(), (symbol, tf)
            assert symbol == "BTCUSDm" or np.array_equal(b.v, b.tick_v), (symbol, tf)
            assert b.dv.sum() > 1000 and not b.dv[b.tc >= cut].any(), (symbol, tf)


@pytest.mark.parametrize("symbol", SYMS + CLAIMS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    """The PREREG's inputs on every market; on gold and BTC also the script's own start date, BTC's tick volume and
    no volume: every key identical."""
    d = real(symbol)
    with real_check(symbol):
        for tf, b in d.bars.items():
            assert not identical(b.a, b.b), (symbol, tf, why_dv(b.a, b.b, b))
            assert (b.a["signal"][b.dv] != 0).sum() > 10, (symbol, tf)
            if symbol not in SYMS:                               # the claim rows read the PREREG's inputs only
                continue
            runs = [("start 2020", b.v, dict(b.kw, start=A.DEFAULT_START)), ("no volume", None, b.kw)]
            if symbol == "BTCUSDm":
                runs.append(("tick volume", b.tick_v, b.kw))
            for name, v, kw in runs:
                ra, rb = both(b.o, b.h, b.l, b.c, v, **kw)
                assert not identical(ra, rb), (symbol, tf, name, why_dv(ra, rb, b))
                key = "start_2020" if name == "start 2020" else "no_volume" if v is None else "tick_volume"
                n = changed(ra, b.a, b.dv)
                assert n == _ALT_LABELS[(symbol, tf)][key], (symbol, tf, name, n)
                if name == "tick volume":
                    got_a, got_b = dv_counts(ra, b), dv_counts(rb, b)
                    assert got_a == _RECORDED[(symbol, tf, "tick")], (symbol, tf, got_a)
                    assert got_b == _RECORDED[(symbol, tf, "tick")], (symbol, tf, got_b)


@pytest.mark.parametrize("symbol", SYMS + CLAIMS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded at the reconciliation, from both ports: a guard against both ports changing alike."""
    d = real(symbol)
    with real_check(symbol):
        for tf, b in d.bars.items():
            want = _RECORDED[(symbol, tf, "auto")]
            got_a, got_b = dv_counts(b.a, b), dv_counts(b.b, b)
            assert got_a == want, (symbol, tf, got_a)
            assert got_b == want, (symbol, tf, got_b)
            assert sum(sum(y[:2]) for y in want[6]) == sum(want[1][:2]), (symbol, tf)   # the years tile dv
            assert not (~b.a["ready"] & b.dv).any() and (b.a["pending_dir"] == 0).all(), (symbol, tf)
            assert (b.a["score_max"][b.dv] == (6.0 if tf == "1D" else 7.0)).all(), (symbol, tf)   # volume; VWAP 1H, 4H


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_the_start_date_changes_no_label_on_dv(symbol, real):
    """PREREG 6.4: the porting notes count the dv labels that differ between the data start (the PREREG's) and the
    script's 2020-01-01: none on any series. Every key is identical on dv from the first dv label on; before it, only
    on gold 1D, the fields of the last closed trade differ (it is a different trade; neither run has a trade open)."""
    d = real(symbol)
    with real_check(symbol):
        for tf, b in d.bars.items():
            r20 = A.ps(b.o, b.h, b.l, b.c, b.v, **dict(b.kw, start=A.DEFAULT_START))
            assert changed(r20, b.a, b.dv) == 0 and dv_counts(r20, b) == _RECORDED[(symbol, tf, "auto")], (symbol, tf)
            first = int(np.flatnonzero((b.a["signal"] != 0) & b.dv)[0])
            later = b.dv & (np.arange(len(b.t)) >= first)
            assert changed(r20, b.a, later, A.KEYS) == 0, (symbol, tf)
            early = b.dv & ~later
            differ = [k for k in A.KEYS if changed(r20, b.a, early, (k,))]
            trade_fields = ["trade_dir", "trade_entry_bar", "trade_entry", "trade_initial_stop", "trade_stop",
                            "trade_risk", "trade_tp1", "trade_tp2", "trade_tp3", "trade_grade", "trade_origin"]
            assert differ == (trade_fields if (symbol, tf) == ("XAUUSDm", "1D") else []), (symbol, tf, differ)
            assert not (b.a["trade_active"] | r20["trade_active"])[early].any() or not differ, (symbol, tf)
            if symbol == "BTCUSDm":                                 # the same with BTC's tick volume (SNP-TICK)
                rt, rt20 = (A.ps(b.o, b.h, b.l, b.c, b.tick_v, **dict(b.kw, start=s))
                            for s in (int(b.t[0]), A.DEFAULT_START))
                assert changed(rt20, rt, b.dv) == 0 and dv_counts(rt20, b) == _RECORDED[(symbol, tf, "tick")], tf


ALTERNATIVES = {
    "ema_seed_sma": dict(ema_seed="sma"),                  # trap 22
    "tick_float": dict(tick_math="float"),                 # traps 13-14
    "dmi_tr_hl": dict(dmi_tr0="hl"),                       # trap 20
    "dmi_tie_plus": dict(dmi_tie="plus"),                  # trap 20
    "evidence_v1": dict(evidence_model="v1 legacy"),       # trap 29, row SNP-V1
    "grade_a_plus": dict(grade_filter="A+ Only"),          # row SNP-A
    "grade_a_plus_a": dict(grade_filter="A+ and A"),       # row SNP-AA
}


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_alternative_readings_bit_for_bit_and_counted(symbol, real):
    """Each alternative reading both ports expose, and the input rows of PREREG 6.4: every key identical, and the dv
    labels (and series) each one changes as recorded."""
    d = real(symbol)
    with real_check(symbol):
        for tf, b in d.bars.items():
            _alternatives_on(symbol, tf, b, d)


def _alternatives_on(symbol, tf, b, d):
    want, series = _ALT_LABELS[(symbol, tf)], _ALT_SERIES[(symbol, tf)]
    runs = dict(ALTERNATIVES)
    if symbol == "XAUUSDm" and tf != "1D":
        anchor = ny17_anchor(b.t)
        assert np.array_equal(anchor, A.day_anchor(b.t, "America/New_York", 17)), (symbol, tf, "17:00 New York")
        runs["vwap_ny17"] = dict(vwap_anchor=anchor)    # trap 5, row SNP-NY
    if tf == "4H":
        runs["preset_conservative"] = dict(preset="Conservative")      # trap 2's misreading of "<4h"
        utc_day = np.r_[True, (b.t[1:] // DAY) != (b.t[:-1] // DAY)]
        assert np.array_equal(ny17_anchor(b.t), utc_day), symbol         # 17:00 New York falls inside 20-24 UTC
    if tf != "1D":
        hb = d.bars["4H" if tf == "1H" else "1D"]
        htf = dict(o=hb.o, h=hb.h, l=hb.l, c=hb.c, t=hb.t, tc=hb.tc)
        for mode in ("Soft score", "Hard filter"):
            for align in ("open", "close"):
                runs[f"htf_{mode.split()[0].lower()}_{align}"] = dict(htf="4H" if tf == "1H" else "1D",
                                                                      htf_mode=mode, htf_align=align, htf_bars=htf)
    outs = {}
    for name, kw in runs.items():
        ra, rb = both(b.o, b.h, b.l, b.c, b.v, **dict(b.kw, **kw))
        assert not identical(ra, rb), (symbol, tf, name, why_dv(ra, rb, b))
        ref = outs[name.replace("_close", "_open")] if name.endswith("_close") else b.a
        n = changed(ra, ref, b.dv)
        assert n == want[name], (symbol, tf, name, n)
        if (name, tf) == ("vwap_ny17", "4H") or (name == "grade_a_plus_a" and tf != "1H"):
            assert not identical(ra, b.a), (symbol, tf, name)    # every key on every bar: rows SNP-NY 4H, SNP-AA
        if name == "ema_seed_sma":
            assert changed(ra, b.a, b.dv, ("ema_trend",)) == series[name], (symbol, tf, name)
            assert changed(ra, b.a, b.dv, ("ema_fast", "ema_slow", "hist", "bull_factors", "bear_factors")) == 0, tf
        if name == "tick_float":
            prices = [k for k in A.KEYS if (k.startswith(("plan_", "trade_")) or k == "exit_price")
                      and ra[k].dtype.kind == "f"]
            engine = ("signal", "exit_reason", "trade_hit1", "trade_hit2", "trade_hit3", "stop_event",
                      "plan_valid_long", "plan_valid_short", "cand_code")
            assert (changed(ra, b.a, b.dv, prices), changed(ra, b.a, b.dv, engine)) == series[name], (symbol, tf)
        if name == "dmi_tie_plus":
            assert (changed(ra, b.a, b.dv, ("adx",)), changed(ra, b.a, b.dv, ("trending",))) == series[name], tf
        if name == "dmi_tr_hl":
            assert changed(ra, b.a, b.dv, ("adx", "di_plus", "di_minus")) == 0, (symbol, tf)
        if name == "vwap_ny17":
            six = lambda r: ((r["bull_factors"] >> 6) & 1) | (((r["bear_factors"] >> 6) & 1) << 1)  # noqa: E731
            n6 = int(((six(ra) != six(b.a)) & b.dv).sum())
            assert (changed(ra, b.a, b.dv, ("vwap",)), n6) == series[name], (symbol, tf)
        if name == "htf_soft_close":
            assert changed(ra, outs["htf_soft_open"], b.dv, ("htf_bias",)) == series["htf_align_bias"], tf
        if name.endswith("_open"):
            outs[name] = ra


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_port_b_reading_keywords(symbol, real):
    """Port B's four reading keywords that port A does not have, counted on dv; ``engine=False`` (every gate-accepted
    cross candidate is a label: trap 1's alternative as a stream) is port A's ``cross_accept`` key on every bar."""
    d = real(symbol)
    with real_check(symbol):
        for tf, b in d.bars.items():
            want = _B_ONLY[(symbol, tf)]
            got = {}
            for name, kw in (("rsi_band_20", dict(rsi_band=20.0)), ("score_eps_0", dict(score_eps=0.0)),
                             ("first_bar_index_5000", dict(first_bar_index=5000)), ("engine_off", dict(engine=False))):
                rb = B.ps(b.o, b.h, b.l, b.c, b.v, **dict(b.kw, **kw))
                got[name] = changed(rb, b.a, b.dv)
                if name == "engine_off":
                    assert np.array_equal(rb["signal"], b.a["cross_accept"]), (symbol, tf, name)
                    ca, s = b.a["cross_accept"], b.a["signal"]
                    got[name] = (got[name], int(((ca != 0) & (s == 0) & b.dv).sum()),
                                 int(((ca == 0) & (s != 0) & b.dv).sum()))
                if name == "first_bar_index_5000":                # on dv the bar indexes move, nothing else
                    moved = ("cycle_bar", "trade_entry_bar")
                    assert changed(rb, b.a, b.dv, [k for k in A.KEYS if k not in moved]) == 0, (symbol, tf)
                    assert all(np.array_equal(rb[k][b.dv], b.a[k][b.dv] + 5000) for k in moved), (symbol, tf)
            assert got == want, (symbol, tf, got)


def test_real_check_reports_pass_or_fail_only():
    """``real_check`` on planted failures (synthetic values, no market data): each leaves as one failure with no
    traceback and not chained to the error behind it, so pytest's report holds the helper's line only, with ``-l``
    too: a port's or numpy's error by its type, an assertion raised outside this module by its type, an assertion of
    this module by its own message, never the arguments of the frame that raised it; skips pass through."""
    secret = "SENTINEL 1234.567 at 2017-03-04"
    span = NS(t=np.array([987654321, 987657921]), c=np.array([1234.567, 1234.568]))   # "the whole span's bars"

    def failure_of(fn, *what):
        with pytest.raises(pytest.fail.Exception) as ei:
            with real_check(*what):
                fn()
        f = ei.value
        shown = str(ei.getrepr(style="value", funcargs=True, showlocals=True, chain=True))
        assert f.pytrace is False and f.__cause__ is None and f.__suppress_context__, str(f)
        for leak in (secret, "1234.567", "987654321", "During handling"):
            assert leak not in str(f) and leak not in shown, (leak, shown)
        return str(f)

    def port_error():
        raise ValueError(secret)

    def numpy_assert():
        np.testing.assert_array_equal(span.c[:1], span.c[1:], err_msg=secret)

    def own_assert(b=span):
        assert b.c[0] > b.c[1], ("XAUUSDm", "1D", "ema_seed_sma", 1)

    assert failure_of(port_error, "XAUUSDm", "1D") == "XAUUSDm / 1D: ValueError on the real bars"
    assert failure_of(numpy_assert, "XAUUSDm") == "XAUUSDm: AssertionError on the real bars"
    assert failure_of(own_assert, "XAUUSDm") == "XAUUSDm: AssertionError: ('XAUUSDm', '1D', 'ema_seed_sma', 1)"
    with pytest.raises(pytest.skip.Exception):
        with real_check("XAUUSDm", "load3"):
            pytest.skip("the tick store is not on this machine")


# ───────────────────────────── 2. the three mismatches, by hand ─────────────────────────────

def test_mismatch_1_a_24_hour_session_from_17_00_is_the_fx_week():
    """L302-304 ask Pine's ``time`` of the chart's timeframe for the spec "1700-1700:23456" in the time zone
    "America/New_York". Both ports give an overnight session's evening part to the next day's session. For a 24-hour
    session from a time other than midnight, port B took the calendar day, so the start time had no effect at all
    ("1700-1700" equal to "0000-0000"). The script's own session-start test (L307-311) starts a gapless session when
    the clock passes its start time, and "1700-1700" on days 2-6 is the FX week: Sunday 17:00 to Friday 17:00 New
    York. Port A was right; port B is fixed. Only the ``in_session`` key, and with "Filter entries" the gate (code 3),
    can differ; the default session is every bar."""
    n = 14 * 24                                                        # two weeks of 1H bars from Sunday 2023-12-31
    t = MON_2024 - DAY + HOUR * np.arange(n, dtype=np.int64)
    rng = np.random.default_rng(7)
    c = np.round(2000 + np.cumsum(rng.normal(0, 2, n)), 3)
    o = np.r_[2000.0, c[:-1]]
    h, l = np.round(np.maximum(o, c) + 0.5, 3), np.round(np.minimum(o, c) - 0.5, 3)
    v = rng.integers(50, 500, n).astype(float)
    kw = dict(t=t, tf_seconds=3600, mintick=0.001, start=0, session_hours="1700-1700", session_days="23456",
              session_tz="America/New_York")
    utc = t.astype("datetime64[s]").astype(object)
    # in January New York is UTC - 5: 17:00 there is 22:00 UTC; out from Friday 22:00 to Sunday 22:00 UTC
    out_of_week = np.array([(x.weekday() == 4 and x.hour >= 22) or x.weekday() == 5
                            or (x.weekday() == 6 and x.hour < 22) for x in utc])
    for mode in ("Info only", "Filter entries"):
        ra, rb = both(o, h, l, c, v, session_mode=mode, **kw)
        assert not identical(ra, rb), (mode, why(ra, rb))
        assert np.array_equal(ra["in_session"], ~out_of_week), mode
    # what port B gave before the fix (the New York calendar day): it differs on Sunday and Friday 17:00-24:00 NY
    ny = (t - 5 * HOUR).astype("datetime64[s]").astype(object)
    old = np.array([x.isoweekday() in (1, 2, 3, 4, 5) for x in ny])
    assert int((old != ~out_of_week).sum()) == 2 * 2 * 7                  # 7 bars on each of 2 Sundays and 2 Fridays


def test_mismatch_2_a_tick_price_is_the_float_nearest_its_decimal():
    """Trap 13: with ``tick_math="ticks"`` every price the model rounds (L284 e, L186-187 the stop, L295-297 the
    targets) is a whole number of ticks, and its float is the double nearest to its decimal, the error trap 13 exists
    to remove. Port B used k * tick when 1 / tick is not a whole number (tick 0.3: 6,704 ticks were 2011.1999999999998
    instead of 2011.2). Port A was right; port B now divides k * m by 10^d for a tick m / 10^d. The study's ticks
    (0.001, 0.01) were never affected."""
    from fractions import Fraction
    rng = np.random.default_rng(11)
    for tick, m, digits in ((0.3, 3, 1), (0.03, 3, 2), (0.003, 3, 3), (0.15, 15, 2)):
        n = 400
        k = np.floor(2000 / tick + np.cumsum(rng.normal(0, 40, n)))     # whole ticks
        c = (k * m) / 10 ** digits                                       # their decimals' nearest doubles
        o = np.r_[c[0], c[:-1]]
        h, l = on_ticks(np.maximum(o, c) + 20 * tick, m, digits), on_ticks(np.minimum(o, c) - 20 * tick, m, digits)
        t = MON_2024 + HOUR * np.arange(n, dtype=np.int64)
        ra, rb = both(o, h, l, c, None, t=t, tf_seconds=3600, mintick=tick, start=0, preset="Custom", ema_fast=3,
                      ema_slow=10, ema_trend=20, atr_len=5, rsi_len=5, warmup_mult=2, min_score=1, hide_c=False)
        assert not identical(ra, rb), (tick, why(ra, rb))
        for key in ("plan_e", "plan_stop_long", "plan_tp3_short"):
            x = ra[key][np.isfinite(ra[key])]
            want = np.array([float(Fraction(int(round(q / tick))) * Fraction(m, 10 ** digits)) for q in x])
            assert x.size > 300 and np.array_equal(x.view(np.uint64), want.view(np.uint64)), (tick, key)
        kk = np.floor(ra["plan_e"] / tick + 0.5)
        assert (kk * tick != ra["plan_e"]).sum() > 50, tick                # where k * tick would have been off


def test_mismatch_3_a_zero_price_has_no_sign():
    """L187: roundUp(x) takes k = ceil(x / tick - 1e-8) and rounds k ticks to the tick. Pine's ``math.ceil``
    returns int, and an int has no sign, so a short's stop that rounds up to the zero price is +0.0.
    Port A's numpy ceil of a value in (-1, 0) is -0.0, which its integer-tick price kept (found on a random walk with
    tick 0.75 through zero). Port B was right; port A's ``_Ticks.canon`` now returns +0.0. It needs prices at zero, so
    it changes nothing on the study's bars. Bars at -2 (high -1, low -3, ATR 2, tick 1, stop 0.5 ATR): the ATR stop -1,
    the structure stop -1 + 0.2 * 2 = -0.6, the wider -0.6, rounded up to 0, from bar 10 (the 11-bar swing high)."""
    n = 60
    o, h, l, c = (np.full(n, x) for x in (-2.0, -1.0, -3.0, -2.0))
    t = MON_2024 + HOUR * np.arange(n, dtype=np.int64)
    for tm in ("ticks", "float"):
        ra, rb = both(o, h, l, c, None, t=t, tf_seconds=3600, mintick=1.0, preset="Custom", ema_fast=3, ema_slow=10,
                      ema_trend=20, atr_len=5, sl_mult=0.5, start=0, positive_only=False, tick_math=tm)
        assert not identical(ra, rb), (tm, why(ra, rb))
        s = ra["plan_stop_short"]
        assert np.isnan(s[:10]).all() and (s[10:] == 0.0).all() and not np.signbit(s[10:]).any(), tm
    assert np.signbit(np.ceil(-0.6 - 1e-8)) and not np.signbit(A.round_up(-0.6, 1.0))


# ───────────────────────────── 3. hand-made series ─────────────────────────────

def week_times(n, tf=HOUR, t0=MON_2024):
    """Open times of n bars of tf seconds from t0, skipping Saturdays and Sundays (UTC): weekend gaps, a new VWAP day
    after each."""
    out, x = [], t0
    while len(out) < n:
        if (x // DAY + 3) % 7 < 5:                        # epoch day 0 is a Thursday: Monday .. Friday
            out.append(x)
        x += tf
    return np.array(out, dtype=np.int64)


def hand_series(kind, n=700):
    """(o, h, l, c, tick) of a hand-made path; every price is a whole number of ticks."""
    i = np.arange(n)
    rng = np.random.default_rng(sum(map(ord, kind)))                 # a fixed seed per kind
    if kind == "flat":                                   # every bar 100: zero ranges, ATR 0, never ready
        c = np.full(n, 100.0)
        return c.copy(), c.copy(), c.copy(), c, 1.0
    if kind == "step":                                   # flat, a jump, flat: fast == slow on the flats (ties)
        c = np.where(i < n // 2, 100.0, 110.0) + np.where(i > 3 * n // 4, -15.0, 0.0)
        o = np.r_[c[0], c[:-1]]
        return o, np.maximum(o, c) + 1.0, np.minimum(o, c) - 1.0, c, 1.0
    if kind == "stairs":                                 # whole-number moves, tick 1: exact ties everywhere
        moves = [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0]
        c = 1000.0 + np.cumsum(rng.choice(moves, n, p=[.1, .15, .15, .1, .15, .2, .15]))
        o = np.r_[c[0], c[:-1]] + rng.choice([-1.0, 0.0, 0.0, 1.0], n)
        wick = [0.0, 1.0, 2.0]
        return o, np.maximum(o, c) + rng.choice(wick, n), np.minimum(o, c) - rng.choice(wick, n), c, 1.0
    if kind == "zigzag":                                 # legs of 12-40 bars: crosses, reversals, re-entries
        steps, s = [], 1.0
        while len(steps) < n:
            steps += [s] * int(rng.integers(12, 41))
            s = -s
        c = 1000.0 + np.cumsum(np.array(steps[:n]) * rng.choice([1.0, 2.0, 3.0], n) + rng.choice([-2.0, 0.0, 2.0], n))
        o = np.r_[c[0], c[:-1]]
        return o, np.maximum(o, c) + 1.0, np.minimum(o, c) - 1.0, c, 1.0
    if kind == "outside":                                # outside bars with equal up and down moves: DMI ties
        c = 1000.0 + np.cumsum(rng.choice([-2.0, 2.0], n))
        wing = np.where(i % 3 == 0, 4.0, 2.0)
        o = np.r_[c[0], c[:-1]]
        mid = np.round((o + c) / 2)
        return o, np.maximum(mid + wing, np.maximum(o, c)), np.minimum(mid - wing, np.minimum(o, c)), c, 1.0
    if kind == "fine":                                   # one-tick moves, legs of 60 bars: an ATR of about 1.3
        legs = np.where((i // 60) % 2, -1.0, 1.0)        # ticks, so 1-tick risks and 1-tick step stops
        c = 1000.0 + np.cumsum(rng.choice([-1.0, 0.0, 1.0], n, p=[0.3, 0.3, 0.4]) * legs)
        o = np.r_[c[0], c[:-1]]
        return (o, np.maximum(o, c) + rng.choice([0.0, 1.0], n, p=[.7, .3]),
                np.minimum(o, c) - rng.choice([0.0, 1.0], n, p=[.7, .3]), c, 1.0)
    if kind == "gaps":                                   # whole ticks, opens gapping 0-8 ticks: opens at the stop
        c = 1000.0 + np.cumsum(rng.choice([-3.0, -2.0, -1.0, 1.0, 2.0, 3.0], n))
        o = np.r_[c[0], c[:-1]] + rng.choice(np.arange(-8.0, 9.0), n) * (rng.random(n) < 0.5)
        return o, np.maximum(o, c) + rng.choice([0.0, 1.0], n), np.minimum(o, c) - rng.choice([0.0, 1.0], n), c, 1.0
    if kind == "zero_runs":                              # a walk with runs of zero-range bars (o = h = l = c)
        c = np.round(2000.0 + np.cumsum(rng.normal(0, 2, n)), 3)
        o = np.r_[2000.0, c[:-1]]
        h = np.round(np.maximum(o, c) + rng.uniform(0, 1.5, n), 3)
        l = np.round(np.minimum(o, c) - rng.uniform(0, 1.5, n), 3)
        dead = (i // 25) % 4 == 3
        for j in np.flatnonzero(dead):
            c[j] = o[j] = h[j] = l[j] = c[j - 1] if j else c[j]
            if j + 1 < n:
                o[j + 1] = c[j]
                h[j + 1], l[j + 1] = max(h[j + 1], c[j]), min(l[j + 1], c[j])
        return o, h, l, c, 0.001
    raise ValueError(kind)


HAND_KINDS = ("flat", "step", "stairs", "zigzag", "outside", "fine", "gaps", "zero_runs")
SMALL = dict(preset="Custom", ema_fast=3, ema_slow=10, ema_trend=20, rsi_len=5, atr_len=5, warmup_mult=2, min_score=1,
             hide_c=False, vol_mode="Off", start=0)
HAND_INPUTS = {
    "defaults": dict(start=0),
    "small": SMALL,
    "small_lifecycle": dict(SMALL, structure_policy="Skip entry", max_extension=1.0, confirm_window=3, max_reentries=3,
                            trail=False, cap_floor_atr=0.0),
    "small_readings": dict(SMALL, tick_math="float", ema_seed="sma", dmi_tr0="hl", dmi_tie="plus", full_tp3=False),
    "small_tight": dict(SMALL, structure=False, sl_mult=0.5, min_risk_ticks=1),      # 1-tick risks and steps
    "small_filters": dict(SMALL, vol_mode="Widen SL", vol_threshold=1.05, evidence_model="v1 legacy",
                          grade_filter="A+ and A", session_mode="Filter entries", session_hours="0900-1700",
                          session_days="23456", tp1_mult=0.5, tp2_mult=1.3, tp3_mult=1.5),
}


def hand_volumes(n, rng):
    return {"volume": rng.integers(20, 400, n).astype(float), "none": None, "zeros": np.zeros(n),
            "late": np.r_[np.zeros(n // 2), rng.integers(20, 400, n - n // 2).astype(float)],
            "holes": np.where(rng.random(n) < 0.3, 0.0, rng.integers(20, 400, n).astype(float))}


@pytest.mark.parametrize("kind", HAND_KINDS)
def test_hand_made_series_bit_for_bit(kind):
    o, h, l, c, tick = hand_series(kind)
    n = len(c)
    t = week_times(n)
    labels = 0
    for vname, v in hand_volumes(n, np.random.default_rng(3)).items():
        for name, kw in HAND_INPUTS.items():
            ra, rb = both(o, h, l, c, v, t=t, tf_seconds=3600, mintick=tick, **kw)
            assert not identical(ra, rb), (kind, vname, name, why(ra, rb))
            labels += int((ra["signal"] != 0).sum())
    if kind in ("flat", "step"):     # flat: the ATR is 0, never ready; step: the RSI is 100 / 0 after a flat (code 6)
        assert labels == 0, (kind, labels)
    else:
        assert labels > 20, (kind, labels)


def test_hand_made_series_reach_the_ties_they_are_made_for():
    """The hand-made paths do exercise what they are for: exact ties of a bar's low or high with the stop in force and
    with a target, a bar opening exactly at the stop, fast == slow on flats, DMI ties (up == down > 0), zero ranges,
    step stops of exactly one tick (L625's 0.1-tick threshold), every exit reason, the pending candidates of
    confirm_window, and gate code 2."""
    seen = {k: 0 for k in ("low_at_stop", "high_at_tp", "open_at_stop", "ema_tie", "dmi_tie", "zero_range",
                           "one_tick_step")}
    reasons = set()
    pending = 0
    for kind in HAND_KINDS:
        o, h, l, c, tick = hand_series(kind)
        t = week_times(len(c))
        for kw in (HAND_INPUTS["small"], HAND_INPUTS["small_lifecycle"]):
            r = A.ps(o, h, l, c, None, t=t, tf_seconds=3600, mintick=tick, **dict(kw, end=int(t[-40])))
            act = np.r_[False, r["trade_active"][:-1]]
            stop1 = np.r_[np.nan, r["trade_stop"][:-1]]
            dir1 = np.r_[0, r["trade_dir"][:-1]]
            seen["low_at_stop"] += int((act & (dir1 == 1) & (l == stop1)).sum()
                                       + (act & (dir1 == -1) & (h == stop1)).sum())
            seen["open_at_stop"] += int((act & (o == stop1)).sum())
            tp = np.r_[np.nan, r["trade_tp1"][:-1]]
            seen["high_at_tp"] += int((act & (dir1 == 1) & (h == tp)).sum() + (act & (dir1 == -1) & (l == tp)).sum())
            seen["ema_tie"] += int((r["ema_fast"] == r["ema_slow"]).sum())
            up, dn = np.r_[np.nan, np.diff(h)], np.r_[np.nan, -np.diff(l)]
            seen["dmi_tie"] += int(((up == dn) & (up > 0)).sum())
            seen["zero_range"] += int((h == l).sum())
            reasons |= set(np.unique(r["exit_reason"]).tolist())
            pending += int((r["pending_dir"] != 0).sum())
        r = A.ps(o, h, l, c, None, t=t, tf_seconds=3600, mintick=tick, **HAND_INPUTS["small_tight"])
        step_ = np.abs(r["trade_stop"] - np.r_[np.nan, r["trade_stop"][:-1]])[r["stop_event"]]
        seen["one_tick_step"] += int((step_ == tick).sum())             # L625: a step of one tick (> 0.1 tick)
    assert all(x > 0 for x in seen.values()), seen
    assert reasons == {0, 1, 2, 3, 4, 5} and pending > 0, (reasons, pending)
    # gate code 2 needs a candidate still waiting (confirm_window) when the end date arrives: a zigzag whose crosses
    # fail on evidence (minimum score 10), ended one bar after such a candidate; both ports identical there
    o, h, l, c, tick = hand_series("zigzag")
    t = week_times(len(c))
    kw = dict(SMALL, min_score=10, confirm_window=10, t=t, tf_seconds=3600, mintick=tick)
    x = int(np.flatnonzero(A.ps(o, h, l, c, None, **kw)["cand_code"] == 8)[0])
    ra, rb = both(o, h, l, c, None, **dict(kw, end=int(t[x] + HOUR + 1)))
    assert not identical(ra, rb), why(ra, rb)
    assert ra["cand_code"][x] == 8 and ra["cand_code"][x + 1] == 2 and ra["cancel_event"][x + 1]


def test_hand_case_an_rsi_exactly_at_its_band():
    """Trap 9's strictness: the gate rejects a long at rsi >= upper (L489, non-strict). With an RSI length of 14 the
    band is exactly 25 (L233: 25 * sqrt(14 / 14)), so the upper line is 75.0, and the RSI is 75.0 exactly when the
    average gain is three times the average loss. A flat start (both averages 0), a fall of 14 on bar 40 and a rise of
    39 on bar 41 give gain / loss = (39 / 14) / ((13 / 14) * (14 / 14)) = 3; the flat bars after it shrink both by
    13 / 14 alike, and the float RSI stays exactly 75.0 to bar 78 (later it drifts by an ulp on some bars). After the
    47-bar warm-up the long gate stops at code 6 there; a strict reading would let those bars through. Both ports
    identical."""
    n = 120
    c = np.full(n, 1000.0)
    c[40:] -= 14.0
    c[41:] += 39.0
    o = np.r_[c[0], c[:-1]]
    h, l = np.maximum(o, c) + 1.0, np.minimum(o, c) - 1.0
    t = MON_2024 + HOUR * np.arange(n, dtype=np.int64)
    for v in (None, np.full(n, 100.0)):
        ra, rb = both(o, h, l, c, v, **dict(SMALL, rsi_len=14), t=t, tf_seconds=3600, mintick=0.5)
        assert not identical(ra, rb), why(ra, rb)
        at = ra["rsi"] == 75.0
        assert at[41:79].all() and ra["rsi"][14:40].tolist() == [100.0] * 26
        six = np.flatnonzero((ra["gate_long"] == 6) & at)          # where only the non-strict reading rejects
        assert len(six) > 20 and six[0] == 47


@pytest.mark.parametrize("inputs", ["defaults", "small"])
def test_series_cut_short_bit_for_bit(inputs):
    """Every length through the warm-ups of both input sets: the first values of each series, the windows, the RMA
    and SMA seeds, readiness at the warm-up bar (small: 47 = 5 + 42; defaults on 1H: 165 = 55 x 3)."""
    o, h, l, c, tick = hand_series("zigzag", 400)
    v = np.random.default_rng(5).integers(20, 400, 400).astype(float)
    t = week_times(400)
    lengths = (0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 25, 26, 27, 28, 33, 34, 41, 42, 46, 47, 48,
               55, 164, 165, 166, 200)
    for n in lengths:
        for vv in (v[:n], None):
            ra, rb = both(o[:n], h[:n], l[:n], c[:n], vv, t=t[:n], tf_seconds=3600, mintick=tick,
                          **HAND_INPUTS[inputs])
            assert not identical(ra, rb), (inputs, n, why(ra, rb))
            assert all(ra[k].shape == (n,) for k in A.KEYS)


# ───────────────────────────── 4. random inputs inside the script's ranges ─────────────────────────────

# (tick, m, d, a price level, a bar's volatility): the store's two ticks and eight others, among them ticks whose
# inverse is not a whole number (mismatch 2)
TICKS = ((0.001, 1, 3, 2000.0, 2.0), (0.01, 1, 2, 30000.0, 150.0), (1.0, 1, 0, 5000.0, 20.0),
         (0.25, 25, 2, 4000.0, 5.0), (0.5, 5, 1, 4000.0, 5.0), (0.05, 5, 2, 300.0, 1.0), (0.0001, 1, 4, 1.2, 0.002),
         (0.3, 3, 1, 2000.0, 1.5), (0.75, 75, 2, 60.0, 4.0), (0.03, 3, 2, 2000.0, 0.5))


def on_ticks(x, m, d):
    tick = m / 10 ** d
    return (np.floor(x / tick + 0.5) * m) / 10 ** d


def random_bars(rng, n, tick_row, kind):
    tick, m, d, p0, vol = tick_row
    if kind == "walk":
        c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    elif kind == "trendy":
        c = p0 + np.cumsum(rng.normal(0, vol, n) + 0.8 * vol * np.sign(np.sin(np.arange(n) / rng.uniform(5, 60))))
    else:                                                # flat: no wicks, the close unchanged on most bars
        c = p0 + np.cumsum(rng.normal(0, vol, n) * (rng.random(n) < 0.3))
    o = np.r_[p0, c[:-1]] + rng.normal(0.0, vol / 4, n) * (rng.random(n) < 0.05)
    wick = 0.0 if kind == "flat" else 1.0
    h = np.maximum(o, c) + wick * rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - wick * rng.uniform(0.0, vol, n)
    o, c = on_ticks(o, m, d), on_ticks(c, m, d)
    h, l = np.maximum(on_ticks(h, m, d), np.maximum(o, c)), np.minimum(on_ticks(l, m, d), np.minimum(o, c))
    return o, h, l, c


def step(rng, lo, hi, s):
    """A value of an input with minval lo, maxval hi and step s, as the settings dialog gives it."""
    return float(np.round(lo + s * int(rng.integers(0, int(np.floor((hi - lo) / s + 1e-9)) + 1)), 10))


def higher_bars(o, h, l, c, t, tc, k):
    """Every k chart bars as one higher bar (a last partial group is dropped)."""
    m = len(c) // k
    sl = slice(0, m * k)
    return dict(o=o[sl].reshape(m, k)[:, 0].copy(), h=h[sl].reshape(m, k).max(axis=1),
                l=l[sl].reshape(m, k).min(axis=1), c=c[sl].reshape(m, k)[:, -1].copy(),
                t=t[sl].reshape(m, k)[:, 0].copy(), tc=tc[sl].reshape(m, k)[:, -1].copy())


def random_inputs(rng, n, t, tc, tf, bars):
    """The script's inputs drawn inside their ranges (L34-L82: options, minval / maxval, step), every reading both
    ports expose, a date window, a session, a higher timeframe and a VWAP anchor array now and then."""
    p = dict(source=str(rng.choice(["Close", "HL2", "HLC3", "OHLC4"])),
             preset=str(rng.choice(["Auto", "Conservative", "Default", "Aggressive", "Scalping", "Swing",
                                    "Crypto 24/7", "Custom", "Custom", "Custom"])))
    if rng.random() < 0.6:
        fast, slow, trend = int(rng.integers(3, 8)), int(rng.integers(10, 15)), int(rng.integers(20, 30))
    else:
        fast = int(rng.integers(3, 51))
        slow = int(rng.integers(max(10, fast + 1), 101))
        trend = int(rng.integers(max(20, slow + 1), 201))
    p.update(ema_fast=fast, ema_slow=slow, ema_trend=trend, rsi_len=int(rng.integers(5, 31)),
             min_score=int(rng.integers(1, 11)), atr_len=int(rng.integers(5, 51)), sl_mult=step(rng, 0.5, 5, 0.1),
             warmup_mult=int(rng.integers(2, 11)) if rng.random() < 0.3 else 2,
             grade_filter=str(rng.choice(["All", "A+ and A", "A+ Only"])), hide_c=bool(rng.random() < 0.5),
             vol_mode=str(rng.choice(["Off", "Skip Signals", "Widen SL"])), vol_threshold=step(rng, 1.05, 3, 0.05),
             vol_widen=step(rng, 1, 3, 0.1), evidence_model=str(rng.choice(["v2 decorrelated", "v1 legacy"])),
             max_reentries=int(rng.integers(0, 4)),
             confirm_window=int(rng.integers(0, 11)) if rng.random() < 0.5 else 0,
             max_extension=step(rng, 0, 10, 0.1) if rng.random() < 0.3 else 0.0)
    tp1 = step(rng, 0.5, 5, 0.1)
    tp2 = step(rng, max(1.0, tp1 + 0.1), 8, 0.1)
    tp3 = step(rng, max(1.5, math.ceil((tp2 + 0.1) * 2) / 2), 12, 0.5)
    if rng.random() < 0.4:
        tp1, tp2, tp3 = 1.0, 2.0, 3.0
    p.update(tp1_mult=tp1, tp2_mult=tp2, tp3_mult=tp3)
    p["tp1_pct"], p["tp2_pct"] = (0.0, 0.0) if rng.random() < 0.7 else (30.0, 40.0)
    for k in ("trail", "full_tp3", "structure", "positive_only"):
        p[k] = bool(rng.random() < 0.75)
    p.update(swing_lookback=int(rng.integers(3, 31)), cap_floor_atr=step(rng, 0, 5, 0.1),
             structure_policy=str(rng.choice(["Cap and flag", "Skip entry"])),
             min_risk_ticks=int(rng.choice([1, 2, 2, 5, 50, 1000])),
             session_mode=str(rng.choice(["Off", "Info only", "Filter entries"])),
             session_hours=str(rng.choice(["0000-0000", "0930-1600", "2200-0600", "1700-1700", "0800-0800",
                                           "0000-1200"])),
             session_days=str(rng.choice(["1234567", "23456", "2", "17", "765"])),
             session_tz=str(rng.choice(["Etc/UTC", "America/New_York", "Asia/Tokyo", "Europe/London"])),
             ema_seed=str(rng.choice(["first", "sma"])), tick_math=str(rng.choice(["ticks", "float"])),
             htf_align=str(rng.choice(["open", "close"])), dmi_tr0=str(rng.choice(["na", "hl"])),
             dmi_tie=str(rng.choice(["zero", "plus"])), vwap_mode=str(rng.choice(["Auto", "On", "Off"])),
             htf_mode=str(rng.choice(["Off", "Soft score", "Hard filter"])))
    if rng.random() < 0.3:
        p["vwap_anchor"] = rng.random(n) < 0.05
    r = rng.random()
    if r < 0.5:
        p["start"] = 0
    elif r < 0.75 and n:
        p["start"] = int(t[int(rng.integers(0, n))])
    if rng.random() < 0.25 and n > 2:
        p["end"] = int(tc[int(rng.integers(n // 2, n))])
        if p.get("start", A.DEFAULT_START) >= p["end"]:
            p["start"] = 0
    if rng.random() < 0.3 and n >= 8:
        k = int(rng.choice([2, 3, 4, 6]))
        p["htf"] = int(tf * k)
        p["htf_bars"] = higher_bars(*bars, t, tc, k)
    return p


def random_cases(seed, n_cases=30):
    """The random sets of one seed: (bars, volume, keywords) for ``ps``. Timeframes M5 .. 1D, the ten ticks, series of
    0-2,500 bars (walks, trends, flats without wicks), volume or none, zero-volume bars and a late start of volume,
    time gaps and merged bars (longer close times), and the inputs of ``random_inputs``."""
    rng = np.random.default_rng(20_000 + seed)
    for _ in range(n_cases):
        tf = int(rng.choice([300, 900, 3600, 7200, 14400, 86400]))
        tick_row = TICKS[int(rng.integers(0, len(TICKS)))]
        n = int(rng.choice([0, 1, 2, 5, 30, 300, 900, 1500, 2500]))
        kind = str(rng.choice(["walk", "trendy", "flat"]))
        o, h, l, c = random_bars(rng, n, tick_row, kind)
        v = rng.integers(20, 400, n).astype(np.float64) if rng.random() < 0.8 else None
        if v is not None and rng.random() < 0.3:
            v[rng.random(n) < 0.3] = 0.0                                  # zero-volume bars
            if rng.random() < 0.5 and n:
                v[: int(rng.integers(0, n))] = 0.0                        # no volume at the start
        t = MON_2024 - 3000 * tf + tf * np.arange(n, dtype=np.int64)
        if n > 10 and rng.random() < 0.4:                                  # gaps
            t = t + tf * np.cumsum(rng.random(n) < 0.05) * int(rng.integers(1, 60))
        tc = t + tf
        if n > 3 and rng.random() < 0.3:                                   # merged bars: longer close times
            tc = np.maximum(np.minimum(np.where(rng.random(n) < 0.1, t + 2 * tf, tc), np.r_[t[1:], t[-1] + 10 * tf]),
                            t + 1)
        p = random_inputs(rng, n, t, tc, tf, (o, h, l, c))
        yield (o, h, l, c), v, dict(t=t, tc=tc, tf_seconds=tf, mintick=tick_row[0], **p)


@pytest.mark.parametrize("seed", range(8))
def test_random_inputs_inside_the_script_ranges_bit_for_bit(seed):
    labels = 0
    for case, (bars, v, kw) in enumerate(random_cases(seed)):
        ra, rb = both(*bars, v, **kw)
        assert not identical(ra, rb), (seed, case, {k: x for k, x in kw.items()
                                                    if k not in ("htf_bars", "vwap_anchor", "t", "tc")}, why(ra, rb))
        labels += int((ra["signal"] != 0).sum())
    assert labels > 5, labels


def test_random_inputs_reach_every_branch():
    """The coverage of the random sets above (port A only, the two are identical on them): every exit reason, every
    gate code but 2 as a candidate's code (2 needs a candidate waiting into the end date: reached by hand above),
    pending candidates (confirm_window), cancellations, re-entries, a higher timeframe's bias, the session filter
    (code 3) and the zero price of mismatch 3 are all reached."""
    reasons, codes = set(), set()
    seen = dict(labels=0, re=0, cancel=0, pending=0, htf_bias=0, filtered=0, zero_stop=0)
    for seed in range(8):
        for bars, v, kw in random_cases(seed):
            r = A.ps(*bars, v, **kw)
            reasons |= set(np.unique(r["exit_reason"]).tolist())
            codes |= set(np.unique(r["cand_code"]).tolist())
            seen["labels"] += int((r["signal"] != 0).sum())
            seen["re"] += int(r["signal_reentry"].sum())
            seen["cancel"] += int(r["cancel_event"].sum())
            seen["pending"] += int((r["pending_dir"] != 0).sum())
            seen["htf_bias"] += int((r["htf_bias"] != 0).sum())
            seen["filtered"] += int((r["gate_long"] == 3).sum())
            seen["zero_stop"] += int((r["plan_stop_short"] == 0).sum())
    assert reasons == {0, 1, 2, 3, 4, 5}, reasons
    assert codes == set(range(-1, 12)) - {2}, codes      # code 2: by hand (test_hand_made_series_reach_the_ties...)
    assert seen["labels"] > 400 and all(x > 0 for x in seen.values()), seen


# ───────────────────────────── 5. refusals ─────────────────────────────

def test_the_two_ports_refuse_bad_inputs_alike():
    """Inside the shared contract (bars finite and on the tick grid, volume finite and >= 0, inputs inside the
    script's ranges) both ports refuse the same inputs with ValueError: unequal lengths, a 2-D array, an na or infinite
    price or volume, missing or misshapen times, times that do not increase, a missing or non-positive timeframe,
    a missing tick or one below 1e-8 (L143-144), the configuration checks of the first bar (L149-162: EMA order, TP
    order, partial fractions, start before end, an HTF not strictly higher or without its bars, session days and
    hours), an unknown option or reading, a VWAP anchor of the wrong kind; an unknown keyword is a TypeError."""
    rng = np.random.default_rng(5)
    o, h, l, c = random_bars(rng, 300, TICKS[0], "walk")
    v = rng.integers(20, 400, 300).astype(float)
    t = MON_2024 + HOUR * np.arange(300, dtype=np.int64)
    base = dict(t=t, tf_seconds=3600, mintick=0.001, start=0)
    hb = dict(o=o, h=h, l=l, c=c, t=t, tc=t + HOUR)

    def bad_at(x, i, val):
        y = x.copy()
        y[i] = val
        return y

    bars = (o, h, l, c, v)
    cases = [
        ((o, h, l, c[:-1], v), base),                                   # unequal lengths
        ((o, h, np.vstack([l, l]), c, v), base),                        # 2-D
        ((o, h, l, bad_at(c, 50, np.nan), v), base),                    # an na price
        ((o, bad_at(h, 3, np.inf), l, c, v), base),                     # an infinite price
        ((o, h, l, c, bad_at(v, 10, np.nan)), base),                    # an na volume
        ((o, h, l, c, bad_at(v, 10, np.inf)), base),                    # an infinite volume
        ((o, h, l, c, v[:-1]), base),                                   # a volume of another length
        (bars, {k: x for k, x in base.items() if k != "t"}),            # no open times
        (bars, dict(base, t=t[:-1])),
        (bars, dict(base, t=np.r_[t[:10], t[9:-1]])),                   # times that do not increase
        (bars, {k: x for k, x in base.items() if k != "tf_seconds"}),
        (bars, dict(base, tf_seconds=0)),                               # L147-148
        (bars, dict(base, tf_seconds=-60)),
        (bars, {k: x for k, x in base.items() if k != "mintick"}),
        (bars, dict(base, mintick=1e-9)),                               # L143-144
        (bars, dict(base, mintick=0.0)),
        (bars, dict(base, preset="Custom", ema_fast=21, ema_slow=21)),  # L149-150
        (bars, dict(base, preset="Custom", ema_slow=60, ema_trend=55)),
        (bars, dict(base, tp1_mult=2.0, tp2_mult=2.0)),                 # L151-152
        (bars, dict(base, tp3_mult=2.0)),
        (bars, dict(base, tp1_pct=50.0, tp2_pct=50.0)),                 # L153-154
        (bars, dict(base, start=2 * 10 ** 9, end=2 * 10 ** 9)),         # L155-156
        (bars, dict(base, htf=3600, htf_bars=hb)),                      # L157-158
        (bars, dict(base, htf="M15", htf_bars=hb)),
        (bars, dict(base, htf="4H")),                                   # no higher bars
        (bars, dict(base, session_days="128")),                         # L159-160
        (bars, dict(base, session_days="")),
        (bars, dict(base, session_hours="9:30-16:00")),                 # L161-162
        (bars, dict(base, session_hours="0930")),
        (bars, dict(base, preset="Turbo")),                             # unknown options and readings
        (bars, dict(base, source="close")),
        (bars, dict(base, ema_seed="wma")),
        (bars, dict(base, tick_math="decimal")),
        (bars, dict(base, vwap_anchor=np.ones(10, bool))),              # VWAP anchors of the wrong kind
        (bars, dict(base, vwap_anchor=np.ones(300))),
    ]
    for args, kw in cases:
        with pytest.raises(ValueError):
            A.ps(*args, **kw)
        with pytest.raises(ValueError):
            B.ps(*args, **kw)
    for f in (A.ps, B.ps):
        with pytest.raises(TypeError):
            f(o, h, l, c, v, foo=1, **base)


def test_the_documented_differences_outside_the_shared_contract():
    """Outside the shared contract the ports differ on purpose (both module docstrings say so): port A refuses inputs
    outside the settings dialog's minval / maxval (L39-L69) and a negative volume, where port B, which keeps its ranges
    open for hand tests, computes; port B refuses bar prices off the tick grid with ``tick_math="ticks"``, which port
    A reads as their nearest tick; an unknown session time zone is a ValueError in A and zoneinfo's KeyError in B. On
    the study's bars none of these arises (prices k / 10^digits, volume >= 0, the script's defaults)."""
    rng = np.random.default_rng(6)
    o, h, l, c = random_bars(rng, 300, TICKS[0], "walk")
    v = rng.integers(20, 400, 300).astype(float)
    t = MON_2024 + HOUR * np.arange(300, dtype=np.int64)
    base = dict(t=t, tf_seconds=3600, mintick=0.001, start=0)
    for kw in (dict(preset="Custom", ema_fast=2), dict(warmup_mult=1), dict(max_reentries=4), dict(vol_threshold=1.0)):
        with pytest.raises(ValueError):
            A.ps(o, h, l, c, v, **base, **kw)
        B.ps(o, h, l, c, v, **base, **kw)
    neg = v.copy()
    neg[10] = -1.0
    with pytest.raises(ValueError):
        A.ps(o, h, l, c, neg, **base)
    B.ps(o, h, l, c, neg, **base)
    off = c.copy()
    off[100] += 0.0004
    with pytest.raises(ValueError):
        B.ps(o, h, l, off, v, **base)
    A.ps(o, h, l, off, v, **base)
    assert not identical(*both(o, h, l, off, v, **dict(base, tick_math="float")))     # raw prices: both compute
    with pytest.raises(ValueError):
        A.ps(o, h, l, c, v, **base, session_tz="Mars/Base", session_hours="0930-1600")
    with pytest.raises(KeyError):
        B.ps(o, h, l, c, v, **base, session_tz="Mars/Base", session_hours="0930-1600")
