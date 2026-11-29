"""
Smart Money Breakout Signals (AlgoAlpha, Pine v6; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section
6.6 and reading 22): the reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/smb.md``.

* Port A, ``backtesting/research/tradeiq3_ind_smb.py``: the production port (numpy for the pivots and the levels,
  three numba loops); its own tests are ``test_tradeiq3_ind_smb_a.py``.
* Port B, ``tests/tradeiq3_oracle_smb.py``: the oracle, a bar-by-bar transcription in plain Python with one object
  per Pine call site; its own tests are ``test_tradeiq3_ind_smb_b.py``.

"Identical" means: the keys of the contract in the same order, the same dtypes and shapes; floats compared by their 64
bits (so +0.0 and -0.0 differ, and a NaN must sit on the same bar with the same bits); bool, int8 and int64 exactly.
No tolerance anywhere. The two ports name the readings differently: ``READING_NAMES`` maps port A's keywords and
values onto port B's. Port B also has ``stats="trade"`` (trap 9 read as trade win rates), which port A does not model:
it is outside the shared contract, and its default is the script.

0. The contract: the keys, the dtypes, the script's inputs and their defaults (L6-8), the readings with their values
   and defaults, the signatures, the refusals and the inputs left alone, alike in both ports.
1. The two mismatches the reconciliation found, by hand. Both were in alternative readings, never in the script's
   defaults, and neither moves an event:
   - ``order="test_first"`` (trap 3). Port A took the break's span, range and levels from the level that broke. The
     script with L46-55 moved above L26 reads what ``MS`` returns (L56, L58): the new swing. Port A was fixed.
   - ``replace="extreme"`` (trap 4) on an equal swing. Port B kept the older level. Only a swing that would make the
     armed level less extreme is refused, so the equal one replaces it as in the script (L33-35, L43-45). Port B was
     fixed.
2. Synthetic bars: the spec's hand cases H1-H6 and the traps' paths, with their mirrors, under every reading; random
   walks (fine and coarse grids, trends, flat runs with zero ranges, gaps, outside bars) with random inputs and
   readings; every combination of the readings; every series of 0 to 4L + 5 bars; bars that are not valid (a close
   outside the bar, a high below the low: the "cannot happen" branches); prices through zero with signed zeros, and
   magnitudes beyond any chart; open and volume (NaN included) never read.
3. Real bars: the reconciliation of record (PREREG 3.3 and 5.6; opt-in, TRADEIQ3_REAL_PORTS=1 through heavy.sh,
   below; skipped otherwise and when the tick store is absent). The bars are the shim's:
   ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, from each market's data
   start (``DATA_START``, its store's first month: PREREG 2.1 and 5.6) to 2026-11-13 00:00 UTC, and nothing after
   it. The series are XAUUSDm and BTCUSDm 1H / 4H / 1D and the claim markets EURUSDm, GBPUSDm, USDJPYm and
   USTECm 4H (PREREG 5.6, 6.11): ten in all. Asserted:
   - every key identical on all ten series with the defaults, with each reading alone, with 'Wicks', ``choch=False``,
     four combinations and two other swing sizes; ``v`` never read (the tick volume, none, and the volume
     ``Context3.volume`` serves: BTC's Binance volume from the klines ``load3`` set on the market, PREREG 2.3);
   - the event table identical (bar, times, side, close, level, swing bar, span, label, range and the four levels);
   - the event counts on ``dv`` (PREREG 3.1: 2021-01-01 -> 2026-11-13; the harness's decision bars, which close after
     the start and fill before the end; the claim markets on the same span) equal to the values recorded, for both
     ports, and on gold and BTC the counts of what each reading changes there. Counts only, from ``dv`` only (PREREG
     3.4): no rule is run, no profit or loss is computed, and the script's statistics table is never computed (its
     counters are compared for equality only, never counted or printed);
   - the facts that make three readings moot on gold's and BTC's ``dv`` bars (no close on an armed level, no equal
     swing, no signal bar right after a signal bar, no bar breaking both sides); on the claim markets, whose rows read
     the defaults only, what those readings change on ``dv``, since there they are not all moot;
   - the third opinion ``tradeiq2_ind_wyckoff.pivots`` (the house helper) gives the same swings;
   - on gold and BTC, starting the bars at 2020-01-01 instead of the data start gives the same values on every dv bar
     (trap 15; the four counters, which count from the first bar, aside);
   - cutting the bars at 2021-01-01 changes nothing before the cut.
   What a failure prints. Until both freezes nothing about a bar before 2021-01-01 is printed or recorded, and a check
   that reads the whole span reports pass or fail only (PREREG 3.4; 11, item 9). So every real-bar check reports
   through ``check``: its own message, with no traceback (a traceback's frames would show the arrays of the whole
   span), which names dv bars only (``why_dv``). An error raised on the real bars, an assertion of a helper included,
   is reported by its type only (``on_real``). The constants recorded below come from dv bars only.

Line numbers L.. are those of the plain-text copy of the owner's script (``textutil -convert txt -stdout "AlgoAlpha
Smart Money Breakout Indicator.rtf"``; third-party code, cited, never copied).

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_smb.py
"""

from __future__ import annotations

import contextlib
import inspect
import itertools
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.research import tradeiq2_ind_wyckoff as W
from backtesting.research import tradeiq3_ind_smb as A
from backtesting.research import tradeiq3_market as T3

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_smb as B  # noqa: E402

NAN = math.nan
INPUTS = {"swing_size": 25, "bos_conf_type": "Candle Close", "choch": True}                       # L6-8
READING_NAMES = {          # port A's keyword -> (port B's keyword, {port A's value: port B's value}); spec traps
    "ties": ("ties", {"strict": "strict", "left": "left", "right": "right", "both": "both"}),          # 1
    "pivot_bar": ("pivot_at", {"confirmation": "confirmation", "candidate": "pivot"}),               # 2
    "order": ("order", {"update_first": "update", "test_first": "test"}),                             # 3
    "replace": ("replace", {"always": "always", "extreme": "extreme", "when_broken": "first"}),       # 4
    "rearm": ("rearm", {"next_swing": False, "pullback": True}),                                      # 5
    "break_cmp": ("break_strict", {"strict": True, "inclusive": False}),                              # 6
    "range_window": ("window", {"after_swing": "after_swing", "with_swing": "with_swing"}),           # 7
    "range_src": ("range_src", {"high_low": "high_low", "close": "close"}),                           # 7
    "level_arith": ("level_ops", {"script": "script", "fractions": "factor"}),                        # 8
    "position_end": ("end_test", {"script": "script", "skip_signal_bar": "always_skip"}),             # 10
    "swing_eq": ("equal_label", {"higher": "higher", "lower": "lower"}),                              # 14
}
B_ONLY = ("stats",)            # trap 9 read as trade win rates: port B only, outside the shared contract
ALTERNATIVES = [(k, v) for k, vals in A.READINGS.items() for v in vals[1:]]
COUNTER_KEYS = ("tp1s", "tp2s", "tp3s")       # the statistics table's counters: compared, never counted here


def b_kw(kw: dict) -> dict:
    """Port A's keywords as port B's (the script's inputs have the same names in both)."""
    out = {}
    for k, v in kw.items():
        if k in READING_NAMES:
            name, values = READING_NAMES[k]
            out[name] = values[v]
        else:
            out[k] = v
    return out


def both(o, h, l, c, v=None, **kw):
    return A.smb(o, h, l, c, v, **kw), B.smb(o, h, l, c, v, **b_kw(kw))


def differences(x, y, upto=None, mask=None) -> list:
    """The keys on which two outputs of the contract differ (empty: identical, see the module docstring), on bars
    [0, upto) or on the bars of ``mask``."""
    if tuple(x) != A.KEYS or tuple(y) != A.KEYS:
        return ["keys"]
    bad = []
    for k in A.KEYS:
        a, b = x[k], y[k]
        if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray)) or a.dtype != A.DTYPES[k] or \
                b.dtype != A.DTYPES[k] or a.shape != b.shape:
            bad.append(k)
            continue
        if mask is not None:
            a, b = a[mask], b[mask]
        elif upto is not None:
            a, b = a[:upto], b[:upto]
        if a.dtype.kind == "f":
            if not (np.array_equal(np.isnan(a), np.isnan(b)) and np.array_equal(a.view(np.uint64), b.view(np.uint64))):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.shape != b.shape or a.dtype != b.dtype:
        return [("dtype / shape", a.dtype, a.shape, b.dtype, b.shape)]
    if a.dtype.kind == "f":
        i = np.flatnonzero(a.view(np.uint64) != b.view(np.uint64))
        return [(int(j), float(a[j]).hex(), float(b[j]).hex()) for j in i[:n]]
    i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def assert_identical(x, y, *where):
    bad = differences(x, y)
    assert not bad, (*where, bad, {k: first_differences(x, y, k) for k in bad if k != "keys"})


def events(r, mask=None) -> set:
    """The signals as (bar, side): +1 for ``high_broken`` (the Bullish Signal, L170), -1 for ``low_broken``."""
    hb, lb = r["high_broken"], r["low_broken"]
    if mask is not None:
        hb, lb = hb & mask, lb & mask
    return {(int(t), 1) for t in np.flatnonzero(hb)} | {(int(t), -1) for t in np.flatnonzero(lb)}


def bars_of(rows):
    """[o, h, l, c] from rows of (high, low, close); the open is the previous close (bar 0: its own close)."""
    a = np.asarray(rows, np.float64)
    h, lo, c = a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy()
    return [np.r_[c[:1], c[:-1]], h, lo, c]


def mirror(b):
    """The bars upside down (high -> -low, low -> -high): exact, and bullish <-> bearish."""
    o, h, lo, c = b
    return [-o, -lo, -h, -c]


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_keys_dtypes_inputs_and_readings():
    assert A.KEYS == B.KEYS and len(A.KEYS) == 32 and len(set(A.KEYS)) == 32
    for name in ("FLOAT_KEYS", "BOOL_KEYS", "INT8_KEYS", "INT64_KEYS"):
        assert getattr(A, name) == getattr(B, name), name
    assert A.DTYPES == B.DTYPES and set(A.DTYPES) == set(A.KEYS)
    assert A.DEFAULTS == B.DEFAULTS == INPUTS
    assert A.BOS_CONF_TYPES == B.BOS_TYPES == ("Candle Close", "Wicks")                 # L7's options
    # every reading of port A has port B's twin, value for value, default first in both
    assert set(READING_NAMES) == set(A.READINGS)
    assert {b for b, _ in READING_NAMES.values()} | set(B_ONLY) == set(B.READINGS)
    for k, (kb, values) in READING_NAMES.items():
        assert tuple(values) == A.READINGS[k] and tuple(values.values()) == B.READINGS[kb], k
    assert B.READINGS["stats"][0] == "script"
    assert A.LOOKAHEAD_READINGS == {"pivot_bar": "candidate"}


def test_signatures_alike():
    sa, sb = inspect.signature(A.smb), inspect.signature(B.smb)
    for s in (sa, sb):
        assert list(s.parameters)[:5] == ["o", "h", "l", "c", "v"] and s.parameters["v"].default is None
        assert all(p.kind is p.KEYWORD_ONLY for p in list(s.parameters.values())[5:])
        for k, v in INPUTS.items():
            assert s.parameters[k].default == v, k
    for k, (kb, values) in READING_NAMES.items():
        assert sa.parameters[k].default == A.READINGS[k][0]
        assert sb.parameters[kb].default == B.READINGS[kb][0] == values[A.READINGS[k][0]]
    assert sb.parameters["stats"].default == "script"


def test_refusals_alike():
    """Both raise ValueError on the same bad inputs (and TypeError on an unknown keyword)."""
    rng = np.random.default_rng(1)
    o, h, l, c = walk(rng, 60, "walk")
    bad_c = c.copy()
    bad_c[7] = NAN
    cases = [((o, h, l, c[:-1]), {}), ((o, h, l, bad_c), {}), ((o, h, np.vstack([l, l]), c), {}),
             ((o, h, l, np.where(c > 0, np.inf, c)), {}), ((o, h, l, c, c[:-3]), {}), ((o, h, l, c, np.vstack([c, c])), {})]
    cases += [((o, h, l, c), dict(swing_size=s)) for s in (0, -1, 2.5, True, "25", None, NAN)]
    cases += [((o, h, l, c), dict(bos_conf_type=s)) for s in ("wicks", "Close", None, 1)]
    cases += [((o, h, l, c), dict(choch=s)) for s in (1, "true", None)]
    for args, kw in cases:
        with pytest.raises(ValueError):
            A.smb(*args, **kw)
        with pytest.raises(ValueError):
            B.smb(*args, **b_kw(kw))
    for k, (kb, values) in READING_NAMES.items():               # a value outside the reading's list
        for bad in ("nope", 1, None):
            with pytest.raises(ValueError):
                A.smb(o, h, l, c, **{k: bad})
            with pytest.raises(ValueError):
                B.smb(o, h, l, c, **{kb: bad})
        for va, vb in values.items():                           # and the other port's spelling of a value
            if va != vb:
                with pytest.raises(ValueError):
                    A.smb(o, h, l, c, **{k: vb})
                with pytest.raises(ValueError):
                    B.smb(o, h, l, c, **{kb: va})
    for f in (A.smb, B.smb):
        with pytest.raises(TypeError):
            f(o, h, l, c, colour="red")
    # accepted alike: an integral float or a numpy integer for the swing size, a numpy bool for choch
    for kw in (dict(swing_size=3.0), dict(swing_size=np.int64(3)), dict(swing_size=np.float64(3.0)),
               dict(swing_size=3, choch=np.bool_(False))):
        ra, rb = both(o, h, l, c, **kw)
        assert_identical(ra, rb, kw)
        assert_identical(ra, A.smb(o, h, l, c, swing_size=3, choch=bool(kw.get("choch", True))), kw)


def test_inputs_left_alone_and_lists_accepted():
    rng = np.random.default_rng(2)
    b = walk(rng, 300, "outside", 0.5)
    keep = [x.copy() for x in b]
    ra, rb = both(*b, swing_size=3, bos_conf_type="Wicks")
    assert all(np.array_equal(x, y) for x, y in zip(b, keep))
    assert_identical(ra, rb)
    la, lb = both(*(x.tolist() for x in b), swing_size=3, bos_conf_type="Wicks")
    assert_identical(la, ra)
    assert_identical(lb, rb)
    for r in (ra, rb):                                          # fresh arrays, not views of the inputs
        assert not any(np.shares_memory(r[k], x) for k in A.KEYS for x in b)


# ───────────────────────────── 1. the two mismatches, by hand ─────────────────────────────

# spec H2 (L = 2): level 10 (bar 2); bar 6 wicks to 12, closes 9.9; bar 7 closes on the level; bar 8 confirms the
# swing 12 (bar 6) and closes 11.0
H2 = [(8, 7, 7.5), (9, 8, 8.5), (10, 8.5, 9), (9.5, 8, 8.2), (9.2, 7.8, 8.0), (9.8, 8.1, 9.5), (12, 9, 9.9),
      (11.5, 9.5, 10.0), (11.8, 10.2, 11.0)]
# an equal swing high: 13 (bar 2) armed, 13 again (bar 6) confirmed on bar 8, bar 9 closes 14
TIE = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12, 10.2, 11.5), (13, 11, 12.5),
       (12.5, 11.2, 12), (12.2, 11.1, 11.8), (14.2, 12, 14)]


def test_mismatch_1_test_first_reads_the_swing_ms_returns():
    """Trap 3's alternative, "testing first" (spec section 8). On H2's bar 8 the script installs the swing 12 (bar 6)
    first (L26-35), so the close 11.0 is tested against 12 and nothing breaks (L50). Testing first, 11.0 > 10 breaks
    the old level; then L33-35 install 12 and re-arm the side. L56 returns prevHigh / prevHighIndex after both blocks,
    L58 binds them, and the main body reads them: length = 8 - 6 = 2 (L68), x = 2 (L76), the window is bars 7-8
    (L77: 11.8 - 9.5), and TP = 12 + dist, ... (L103-106). That is port B's draft and the reconciled reading.

    Port A's draft took the span and levels from the level that broke (10, bar 2): length 6, window bars 3-8 (12 -
    7.8), TP = 10 + dist. No reordering of the script gives that: it needs MS to return a value L56 does not return.
    The event is the same under both readings (only its span and levels differ), so no event count depended on it."""
    b = bars_of(H2)
    for r in both(*b, swing_size=2):
        assert events(r) == set() and r["prev_high"][8] == 12.0 and r["high_active"][8]
    ra, rb = both(*b, swing_size=2, order="test_first")
    assert_identical(ra, rb)
    v = 11.8 - 9.5
    d = v / 3
    for r in (ra, rb):
        assert events(r) == {(8, 1)} and r["high_active"][8] and r["prev_high"][8] == 12.0
        assert r["prev_high_index"][8] == 6.0 and r["length"][8] == 2
        assert r["range"][8] == v and r["dist"][8] == d
        assert (r["tp"][8], r["tp1"][8], r["tp2"][8], r["sl"][8]) == (12 + d, 12 + d * 2 / 3, 12 + d * 1 / 3, 12 - d / 1)
    # port A's draft (from the broken level 10): other numbers on the same event
    v0 = 12.0 - 7.8
    d0 = v0 / 3
    draft = (6, v0, 10 + d0, 10 + d0 * 2 / 3, 10 + d0 * 1 / 3, 10 - d0 / 1)
    now = (int(ra["length"][8]), ra["range"][8], ra["tp"][8], ra["tp1"][8], ra["tp2"][8], ra["sl"][8])
    assert all(x != y for x, y in zip(draft, now))
    # a consequence of the literal reorder: the stop sits above the breaking close (11.0 < SL = 11.233...)
    assert ra["sl"][8] > b[3][8]
    # the mirror for lows
    qa, qb = both(*mirror(b), swing_size=2, order="test_first")
    assert_identical(qa, qb)
    assert events(qa) == {(8, -1)} and qa["length"][8] == 2 and qa["tp"][8] == -12 - d


def test_mismatch_2_extreme_replaces_on_an_equal_swing():
    """Trap 4's alternative, "keeping the highest". The spec's reading of L33 / L43 is that a newer swing replaces an
    unbroken older one "even if it is lower (for highs)". The alternative removes exactly that. A swing that would
    lower an armed high level (raise an armed low one) is refused; any other swing replaces the level, as in the
    script (L33-35, L43-45). So an EQUAL swing replaces it, with its newer bar. (The script labels an equal swing high
    HH: L27's >=.) Port A's draft read it so ("at or beyond", >= / <=). Port B's draft kept the older level on a tie
    (> / <), which is a second change to the script. Port B was fixed.

    Level 13 (bar 2) is armed. The equal swing 13 (bar 6), labelled HH, is confirmed on bar 8. Bar 9 closes 14 and
    breaks it. Under the reconciled "extreme" every key equals the script's: index 6, length 3, window bars 7-9.
    Port B's draft would have kept bar 2: length 7, window bars 3-9 (14.2 - 10), which is what keeping the unbroken
    level ("when_broken") gives here. The mirror holds for lows. On the study's bars no swing ever equals its armed
    level under "extreme" (section 3), so the choice changes nothing there."""
    b = bars_of(TIE)
    script = A.smb(*b, swing_size=2)
    ra, rb = both(*b, swing_size=2, replace="extreme")
    assert_identical(ra, rb)
    assert_identical(ra, script)
    assert ra["piv_hi"][8] == ra["prev_high"][7] == 13.0 and ra["high_active"][7] and ra["hh"][8]
    assert ra["prev_high_index"][8] == 6.0 and events(ra) == {(9, 1)} and ra["length"][9] == 3
    assert ra["range"][9] == 14.2 - 11.1
    ka, kb = both(*b, swing_size=2, replace="when_broken")             # = port B's draft of "extreme" on this path
    assert_identical(ka, kb)
    assert ka["prev_high_index"][9] == 2.0 and events(ka) == {(9, 1)} and ka["length"][9] == 7
    assert ka["range"][9] == 14.2 - 10.0 and ka["tp"][9] != ra["tp"][9]
    m = mirror(b)
    ma, mb = both(*m, swing_size=2, replace="extreme")
    assert_identical(ma, mb)
    assert_identical(ma, A.smb(*m, swing_size=2))
    assert ma["hl"][8] and ma["prev_low_index"][8] == 6.0 and events(ma) == {(9, -1)} and ma["length"][9] == 3


# ───────────────────────────── 2. synthetic bars ─────────────────────────────

# the spec's hand cases (section 9, L = 2) and the traps' paths (section 8), rows of (high, low, close)
H1 = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (12.5, 10.1, 12.4),
      (13.5, 12, 13.2)]
H3 = [(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (12, 11, 11.5), (11, 10, 10.5), (10, 9, 9.5), (9, 8, 8.5),
      (12.6, 9, 12.5)]                                            # equal highs at bars 2 and 3; bar 7 closes above
H4 = [(14, 13, 13.5), (16, 15, 15.5), (20, 17, 18), (18, 15, 15.5), (16, 13, 13.5), (14, 11, 11.5), (13.5, 11.5, 13),
      (15, 13, 14), (14.5, 12, 12.5), (14, 12.2, 13.5), (17.2, 13.5, 17), (21.5, 17, 21)]   # a lower swing replaces
H4B = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.5), (12.5, 10.6, 12), (15, 11, 12.8),
       (14, 11.5, 12.5), (13.8, 11.6, 12.9), (14.5, 12, 14)]     # a higher swing replaces
H5 = [(11, 9.5, 10), (12, 10, 11), (13, 11.5, 12), (12, 10.5, 11), (11.5, 9, 9.5), (11, 10, 10.5), (12, 10.2, 11.8),
      (13.6, 11.5, 13.5), (13.8, 8, 8.5)]                         # a bullish break (bar 7), a bearish one (bar 8)
H6 = H5[:7] + [(14, 8.5, 10)]                                     # an outside bar through both levels ('Wicks')
ADJACENT = [(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (11.5, 10.5, 11), (11.2, 10.4, 10.8), (11.8, 10.6, 11.6),
            (13, 11, 11.8), (12.6, 11.4, 11.9), (12.8, 11.9, 12.5), (16, 12.6, 13.3)]   # two bullish under test_first
REARM = [(10, 9, 9.5), (11, 10, 10.5), (13, 11, 12), (12, 10.5, 11), (11.5, 10, 10.2), (13.6, 11, 13.5),
         (13.2, 12, 12.5), (13.9, 12.4, 13.8)]                   # back below the broken level, then above again
WINDOW = [(10, 9, 9.5), (11, 10, 10.5), (13, 8, 12), (12, 10.5, 11), (11.5, 10, 10.2), (12.5, 10.1, 12.4),
          (13.5, 12, 13.2)]                                       # H1 with a long lower wick on the swing bar
LASTBIT = H1[:6] + [(14.65, 12, 13.2)]                           # dist 1.55: tp2 differs in the last bit (trap 8)
TWICE = H1[:6] + [(16, 12, 13.2), (15.5, 14, 15)]                # the far target passed on two bars (trap 9)
HAND = {"H1": H1, "H2": H2, "H3": H3, "H4": H4, "H4B": H4B, "H5": H5, "H6": H6, "TIE": TIE, "ADJACENT": ADJACENT,
        "REARM": REARM, "WINDOW": WINDOW, "LASTBIT": LASTBIT, "TWICE": TWICE}
HAND_CASES = [(name, flip) for name in HAND for flip in (False, True)]


def hand_bars(name, flip):
    b = bars_of(HAND[name])
    return mirror(b) if flip else b


@pytest.mark.parametrize("name, flip", HAND_CASES, ids=[f"{n}{' mirrored' if f else ''}" for n, f in HAND_CASES])
def test_hand_paths_under_every_reading_bit_for_bit(name, flip):
    b = hand_bars(name, flip)
    cases = [{}] + [{k: v} for k, v in ALTERNATIVES] + [dict(bos_conf_type="Wicks"), dict(choch=False),
                                                        dict(swing_size=1), dict(swing_size=3)]
    for kw in cases:
        kw = dict(dict(swing_size=2), **kw)
        assert_identical(*both(*b, **kw), name, flip, kw)
        assert_identical(*both(*b, **dict(kw, bos_conf_type="Wicks")), name, flip, kw, "Wicks")


def test_every_reading_is_exercised_by_a_hand_path():
    """The reconciliation can catch a port that misreads a reading only where the reading changes something. Each
    alternative changes some key of port A on a hand path, and every one but the label and arithmetic readings moves
    an event or a level there."""
    moved, events_moved = {kv: set() for kv in ALTERNATIVES}, {kv: set() for kv in ALTERNATIVES}
    for name, flip in HAND_CASES:
        b = hand_bars(name, flip)
        for bos in A.BOS_CONF_TYPES:
            r = A.smb(*b, swing_size=2, bos_conf_type=bos)
            for k, v in ALTERNATIVES:
                q = A.smb(*b, swing_size=2, bos_conf_type=bos, **{k: v})
                bad = differences(r, q)
                if bad:
                    moved[(k, v)].add(name)
                if {"high_broken", "low_broken", "range", "tp", "tp1", "tp2", "sl", "length"} & set(bad):
                    events_moved[(k, v)].add(name)
    assert all(moved.values()), {kv: s for kv, s in moved.items() if not s}
    assert {"H3"} <= moved[("ties", "left")] and {"H3"} <= moved[("ties", "right")]
    assert {"H2", "ADJACENT"} <= events_moved[("order", "test_first")]
    assert {"H4", "H4B"} <= events_moved[("replace", "when_broken")] and "H4" in events_moved[("replace", "extreme")]
    assert "REARM" in events_moved[("rearm", "pullback")] and "H2" in events_moved[("break_cmp", "inclusive")]
    assert "WINDOW" in events_moved[("range_window", "with_swing")] and "H1" in events_moved[("range_src", "close")]
    assert "LASTBIT" in moved[("level_arith", "fractions")] and "H5" in moved[("position_end", "skip_signal_bar")]
    assert "TIE" in moved[("swing_eq", "lower")] and "H1" in moved[("pivot_bar", "candidate")]
    assert {"H2", "H4B", "ADJACENT"} <= events_moved[("pivot_bar", "candidate")]       # under 'Wicks'


def walk(rng, n, kind, grid=None, p0=100.0, vol=1.0):
    """Random bars: a plain walk, alternating trends, flat runs (most bars unchanged and no wicks: zero ranges and
    equal highs, lows and closes), gaps (the open away from the previous close and jumps of the close), or outside
    bars (every few bars a high and a low beyond the neighbours: double breaks under 'Wicks'). Optionally rounded to a
    price grid, keeping the bars valid."""
    step = rng.normal(0.0, vol, n)
    if kind == "trend":
        step = step + 0.8 * vol * np.sign(np.sin(np.arange(n) / rng.uniform(5.0, 60.0)))
    elif kind == "flat":
        step = step * (rng.random(n) < 0.2)
    elif kind == "gaps":
        g = rng.random(n) < 0.03
        step[g] += rng.normal(0.0, 15.0 * vol, int(g.sum()))
    c = p0 + np.cumsum(step)
    o = np.r_[c[:1], c[:-1]]
    if kind == "gaps":
        o = o + np.where(rng.random(n) < 0.05, rng.normal(0.0, 5.0 * vol, n), 0.0)
    wick = 0.0 if kind == "flat" else 1.0
    h = np.maximum(o, c) + wick * np.abs(rng.normal(0.0, vol / 2, n))
    lo = np.minimum(o, c) - wick * np.abs(rng.normal(0.0, vol / 2, n))
    if kind == "outside":
        k = rng.random(n) < 0.12
        h = np.where(k, h + 4.0 * vol, h)
        lo = np.where(k, lo - 4.0 * vol, lo)
    if grid:
        o, h, lo, c = (np.round(x / grid) * grid for x in (o, h, lo, c))
        h, lo = np.maximum(h, np.maximum(o, c)), np.minimum(lo, np.minimum(o, c))
    return [o, h, lo, c]


def random_readings(rng, p=0.3) -> dict:
    """Each reading at a random alternative with probability p, else at its default (left out)."""
    kw = {}
    for k, vals in A.READINGS.items():
        if rng.random() < p:
            kw[k] = vals[1 + int(rng.integers(len(vals) - 1))]
    return kw


def random_case(rng):
    n = int(rng.choice([0, 1, 2, 3, 5, 8, 13, 30, 60, 200, 600, 1500]))
    kind = str(rng.choice(["walk", "trend", "flat", "gaps", "outside"]))
    grid = float(rng.choice([0.0, 0.01, 0.05, 0.25, 0.5, 1.0]))
    p0, vol = (float(x) for x in [(100.0, 1.0), (1500.0, 2.0), (30000.0, 100.0), (1.0, 0.001)][int(rng.integers(4))])
    b = walk(rng, n, kind, grid * vol or None, p0, vol)
    kw = dict(swing_size=int(rng.choice([1, 2, 3, 4, 5, 7, 10, 25])),
              bos_conf_type=str(rng.choice(A.BOS_CONF_TYPES)), choch=bool(rng.random() < 0.8))
    kw.update(random_readings(rng, float(rng.choice([0.0, 0.2, 0.5, 1.0]))))
    return b, kw


@pytest.mark.parametrize("seed", range(8))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    rng = np.random.default_rng(20261129 + seed)
    signals = 0
    for case in range(150):
        b, kw = random_case(rng)
        ra, rb = both(*b, **kw)
        assert_identical(ra, rb, seed, case, len(b[3]), kw)
        signals += int(ra["high_broken"].sum() + ra["low_broken"].sum())
    assert signals > 400


def test_every_combination_of_the_readings_bit_for_bit():
    """The 6,144 combinations of every reading's values, on a walk with outside bars on a 0.5 grid (ties, double
    breaks under 'Wicks'), with L = 2 and 'Wicks', and on flat runs with zero ranges, with L = 1."""
    series = [(walk(np.random.default_rng(3), 120, "outside", 0.5), dict(swing_size=2, bos_conf_type="Wicks")),
              (walk(np.random.default_rng(4), 90, "flat", 0.25), dict(swing_size=1))]
    names = list(A.READINGS)
    n = 0
    for values in itertools.product(*(A.READINGS[k] for k in names)):
        kw = dict(zip(names, values))
        for i, (b, base) in enumerate(series):
            assert_identical(*both(*b, **base, **kw), i, kw)
            n += 1
    assert n == 2 * 4 * 3 * 2 ** 9


@pytest.mark.parametrize("S", [1, 2, 3, 5])
def test_short_series_bit_for_bit(S):
    """Every series of 0 to 4L + 5 bars (the warm-up: the first pivot on bar 2L, the first break on bar 2L + 1)."""
    rng = np.random.default_rng(30 + S)
    kws = [{}, dict(bos_conf_type="Wicks", order="test_first", rearm="pullback"),
           dict(pivot_bar="candidate", range_window="with_swing", replace="extreme"),
           dict(ties="both", break_cmp="inclusive", position_end="skip_signal_bar", swing_eq="lower")]
    for b in (walk(rng, 4 * S + 6, "walk", 0.5), walk(rng, 4 * S + 6, "flat"), walk(rng, 4 * S + 6, "outside", 0.25),
              bars_of(H5)):
        for n in range(len(b[3]) + 1):
            for kw in kws:
                assert_identical(*both(*(x[:n] for x in b), swing_size=S, **kw), S, n, kw)


def test_bars_that_are_not_valid_bit_for_bit():
    """Neither port checks low <= open, close <= high (the contract: each computes whatever it is given). Random OHLC
    with closes outside the bar and highs below lows reach the branches valid bars never reach: a level broken on its
    own confirmation bar, both sides broken under 'Candle Close', a span of 0 under the look-ahead reading. The two
    still agree on every bit."""
    rng = np.random.default_rng(40)
    double = own = 0
    for case in range(300):
        n = int(rng.choice([5, 20, 60, 200]))
        x = rng.normal(0.0, 1.0, (4, n))
        if rng.random() < 0.5:
            x = np.round(x / 0.5) * 0.5
        b = [x[i] + 100.0 for i in range(4)]
        kw = dict(swing_size=int(rng.choice([1, 2, 3])), bos_conf_type=str(rng.choice(A.BOS_CONF_TYPES)))
        kw.update(random_readings(rng, 0.4))
        ra, rb = both(*b, **kw)
        assert_identical(ra, rb, case, kw)
        if kw["bos_conf_type"] == "Candle Close":
            double += int((ra["high_broken"] & ra["low_broken"]).sum())
        own += int((ra["high_broken"] & ~np.isnan(ra["piv_hi"])).sum())
    assert double > 0 and own > 0


def test_prices_through_zero_and_magnitudes_beyond_any_chart_bit_for_bit():
    """Walks through 0 on a 0.5 grid with zeros of both signs (and their negations), and prices near 1e-310 (denormal)
    and 1e308 (a range that overflows to inf, levels of inf and -inf): the arithmetic of both is IEEE double in the
    script's order, and they agree on every bit."""
    rng = np.random.default_rng(41)
    for case in range(60):
        c = np.round(np.cumsum(rng.normal(0.0, 0.6, 200)) / 0.5) * 0.5
        o = np.r_[c[:1], c[:-1]]
        h = np.maximum(o, c) + 0.5 * (rng.random(200) < 0.5)
        lo = np.minimum(o, c) - 0.5 * (rng.random(200) < 0.5)
        b = [np.where(x == 0.0, rng.choice([0.0, -0.0], 200), x) for x in (o, h, lo, c)]
        for bb in (b, mirror(b)):
            kw = dict(swing_size=int(rng.choice([1, 2, 3])), bos_conf_type=str(rng.choice(A.BOS_CONF_TYPES)))
            kw.update(random_readings(rng, 0.3))
            assert_identical(*both(*bb, **kw), case, kw)
    with np.errstate(over="ignore", invalid="ignore"):
        for scale in (1e-310, 1e-300, 1e300, 1e308):
            for case in range(20):
                c = np.clip(1.0 + 0.2 * np.cumsum(rng.normal(0.0, 0.05, 150)), 0.5, 1.5)
                o = np.r_[c[:1], c[:-1]]
                h = np.maximum(o, c) * (1.0 + 0.05 * rng.random(150))     # at most 1.575e308: finite
                lo = np.minimum(o, c) * (1.0 - 0.05 * rng.random(150))
                if scale > 1e307:
                    lo = -lo                                         # the range overflows to inf
                kw = dict(swing_size=int(rng.choice([1, 2, 3])), bos_conf_type=str(rng.choice(A.BOS_CONF_TYPES)))
                kw.update(random_readings(rng, 0.3))
                assert_identical(*both(*(x * scale for x in (o, h, lo, c)), **kw), scale, case, kw)


def test_open_and_volume_are_never_read_by_either_port():
    """The script reads no open and no volume (``v`` is the study's common signature): NaN, zero or huge volume, a
    list, or None give the same bits, and so does any open."""
    rng = np.random.default_rng(42)
    o, h, lo, c = walk(rng, 800, "outside", 0.5)
    ra, rb = both(o, h, lo, c, swing_size=3, bos_conf_type="Wicks")
    assert_identical(ra, rb)
    for v in (np.full(800, NAN), np.zeros(800), np.arange(800.0) * 1e12, [1.0] * 800):
        qa, qb = both(o, h, lo, c, v, swing_size=3, bos_conf_type="Wicks")
        assert not differences(qa, ra) and not differences(qb, rb)
    other_open = rng.normal(0.0, 1e6, 800)
    qa, qb = both(other_open, h, lo, c, swing_size=3, bos_conf_type="Wicks")
    assert not differences(qa, ra) and not differences(qb, rb)


def test_port_b_stats_reading_is_outside_the_shared_contract():
    """Port B's ``stats`` (trap 9's "trade win rates") has the script as its default, and its alternative changes only
    the trackers and the counters, keys no rule reads. Port A has no such reading. Synthetic bars only."""
    rng = np.random.default_rng(43)
    b = walk(rng, 3000, "walk", 0.05, 1500.0, 2.0)
    ra = A.smb(*b, swing_size=3)
    assert not differences(ra, B.smb(*b, swing_size=3, stats="script"))
    q = B.smb(*b, swing_size=3, stats="trade")
    assert set(differences(ra, q)) <= {"active1", "active2"} | set(COUNTER_KEYS) and differences(ra, q)


# ───────────────────────────── 3. the real bars (to 2026-11-13) ─────────────────────────────

SYMS = ("XAUUSDm", "BTCUSDm")
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")       # PREREG 6.11: the claim markets, reconciled on 4H (5.6)
MARKETS = SYMS + CLAIMS
TFS = ("1H", "4H", "1D")
TFS_OF = {**{s: TFS for s in SYMS}, **{s: ("4H",) for s in CLAIMS}}
END = "2026-11-13"                                          # PREREG 3.3: nothing at or after it is loaded
DV = ("2021-01-01", END)                                    # PREREG 3.1: the window event counts may come from
# PREREG 2.1 and 5.6: each market's data start, its store's first month (the shim's DATA_START)
STARTS = {"XAUUSDm": "2016-01-01", "BTCUSDm": "2018-01-01", "EURUSDm": "2017-11-01", "GBPUSDm": "2017-11-01",
          "USDJPYm": "2017-11-01", "USTECm": "2020-06-01"}

# Recorded on the dv decision bars, both ports equal: gold's and BTC's at the reconciliation (29 Nov 2026, on study 2's
# loader's bars), unchanged on load3's at the reconciliation of record; the claim markets' at the reconciliation of
# record (29 Nov 2026). Per series: the dv decision bars; the bullish and bearish signals among them (L170-171); those
# labelled CHoCH (L65, L71); (bullish, bearish) per year of the decision (the UTC year of the bar's close, a close at
# exactly 00:00 on 1 January counting for the year before) 2021 .. 2026 (2026 to 13 November); the span (L68 / L74:
# bars from the broken swing's bar to the signal bar) min / median / max. Counts on dv only (PREREG 3.4).
RECORDED = {
    ("XAUUSDm", "1H"): (34626, 206, 178, 191, ((37, 32), (30, 36), (35, 30), (35, 24), (43, 26), (26, 30)),
                        (26, 47.0, 242)),
    ("XAUUSDm", "4H"): (9368, 60, 43, 38, ((12, 7), (11, 8), (10, 6), (9, 7), (12, 4), (6, 11)), (26, 46.0, 176)),
    ("XAUUSDm", "1D"): (1512, 10, 8, 6, ((1, 2), (2, 2), (2, 2), (2, 0), (3, 0), (0, 2)), (26, 43.0, 89)),
    ("BTCUSDm", "1H"): (51235, 293, 277, 275, ((56, 50), (41, 59), (54, 38), (56, 40), (47, 47), (39, 43)),
                        (26, 47.0, 254)),
    ("BTCUSDm", "4H"): (12815, 85, 71, 81, ((11, 13), (12, 14), (15, 11), (18, 9), (16, 13), (13, 11)),
                        (26, 49.5, 190)),
    ("BTCUSDm", "1D"): (2136, 15, 10, 12, ((3, 0), (1, 4), (3, 0), (2, 1), (4, 3), (2, 2)), (27, 43.0, 121)),
    # the claim markets, 4H (PREREG 6.11), on dv's span with the same decision bars
    ("EURUSDm", "4H"): (9419, 54, 54, 53, ((7, 10), (8, 10), (12, 8), (10, 9), (13, 7), (4, 10)), (26, 46.0, 194)),
    ("GBPUSDm", "4H"): (9434, 53, 52, 49, ((8, 9), (6, 8), (11, 8), (9, 9), (11, 7), (8, 11)), (26, 49.0, 188)),
    ("USDJPYm", "4H"): (9431, 68, 40, 45, ((16, 8), (10, 6), (14, 7), (8, 5), (12, 8), (8, 6)), (26, 48.5, 167)),
    ("USTECm", "4H"): (9191, 57, 41, 53, ((11, 5), (4, 12), (10, 5), (13, 5), (12, 5), (7, 9)), (27, 49.5, 194)),
}
# What each reading that moves something changes on dv (both ports equal), per series in the order of SERIES: (signals,
# signals added, signals removed, shared signals whose range or one of the four levels changes). The readings left
# out here change nothing on dv (READINGS_MOOT_ON_DV).
SERIES = [(s, tf) for s in SYMS for tf in TFS]
READING_DV = {
    ("pivot_bar", "candidate"): ((342, 0, 42, 0), (88, 0, 15, 0), (17, 0, 1, 0), (499, 0, 71, 0), (139, 0, 17, 0),
                                 (21, 0, 4, 0)),
    ("order", "test_first"): ((384, 0, 0, 0), (103, 0, 0, 0), (18, 0, 0, 0), (571, 1, 0, 0), (156, 0, 0, 0),
                              (25, 0, 0, 0)),
    ("replace", "extreme"): ((39, 15, 360, 4), (18, 7, 92, 2), (5, 2, 15, 0), (24, 10, 556, 3), (14, 9, 151, 1),
                             (9, 3, 19, 0)),
    ("replace", "when_broken"): ((39, 15, 360, 6), (18, 7, 92, 2), (6, 3, 15, 1), (25, 11, 556, 3), (14, 9, 151, 1),
                                 (9, 4, 20, 0)),
    ("rearm", "pullback"): ((769, 385, 0, 0), (184, 81, 0, 0), (41, 23, 0, 0), (1164, 594, 0, 0), (319, 163, 0, 0),
                            (41, 16, 0, 0)),
    ("range_window", "with_swing"): ((384, 0, 0, 6), (103, 0, 0, 0), (18, 0, 0, 0), (570, 0, 0, 12), (156, 0, 0, 5),
                                     (25, 0, 0, 1)),
    ("range_src", "close"): ((384, 0, 0, 384), (103, 0, 0, 103), (18, 0, 0, 18), (570, 0, 0, 570), (156, 0, 0, 156),
                             (25, 0, 0, 25)),
    ("level_arith", "fractions"): ((384, 0, 0, 0), (103, 0, 0, 0), (18, 0, 0, 0), (570, 0, 0, 0), (156, 0, 0, 2),
                                   (25, 0, 0, 0)),
    ("bos_conf_type", "Wicks"): ((435, 197, 146, 0), (112, 49, 40, 0), (19, 7, 6, 0), (672, 338, 236, 0),
                                 (178, 84, 62, 0), (28, 13, 10, 0)),
}
READINGS_MOOT_ON_DV = [("ties", "left"), ("ties", "right"), ("ties", "both"), ("break_cmp", "inclusive"),
                       ("position_end", "skip_signal_bar"), ("swing_eq", "lower")]
# The claim markets on dv (both ports equal; recorded at the reconciliation of record). Their rows read the script's
# defaults only (PREREG 6.11), and there the readings above are not all moot. Per market and reading: (dv signals
# added, dv signals removed, whether any key changes on a dv bar); a reading left out changes nothing on dv. Per
# market: the dv closes exactly on an armed level, the dv swings equal to their side's level, and the 'Wicks' signals
# (bullish, bearish) on dv.
CLAIM_READINGS_DV = {
    "EURUSDm": {("ties", "left"): (2, 1, True), ("ties", "right"): (2, 1, True), ("ties", "both"): (2, 1, True)},
    "GBPUSDm": {("ties", "left"): (0, 0, True), ("ties", "right"): (0, 0, True), ("ties", "both"): (0, 0, True),
                ("break_cmp", "inclusive"): (1, 1, True)},
    "USDJPYm": {},
    "USTECm": {},
}
CLAIM_FACTS_DV = {"EURUSDm": (0, 0, (66, 61)), "GBPUSDm": (1, 0, (58, 57)), "USDJPYm": (0, 0, (71, 48)),
                  "USTECm": (0, 0, (65, 49))}
WICKS_DV = {("XAUUSDm", "1H"): (231, 204), ("XAUUSDm", "4H"): (63, 49), ("XAUUSDm", "1D"): (11, 8),
            ("BTCUSDm", "1H"): (344, 328), ("BTCUSDm", "4H"): (94, 84), ("BTCUSDm", "1D"): (16, 12)}
TEST_FIRST_DV = {("BTCUSDm", "1H"): "2024-03-28 14:00"}     # the one dv break the script swallows (trap 3)
COMBOS = [dict(order="test_first", replace="extreme", rearm="pullback"),
          dict(bos_conf_type="Wicks", order="test_first", break_cmp="inclusive", range_window="with_swing"),
          dict(replace="when_broken", rearm="pullback", position_end="skip_signal_bar", swing_eq="lower", ties="both"),
          dict(level_arith="fractions", range_src="close", ties="left", bos_conf_type="Wicks"),
          dict(swing_size=10), dict(swing_size=50, bos_conf_type="Wicks")]


def decision_years(tc) -> np.ndarray:
    """The UTC year of each close (UTC s), a close at exactly 00:00 on 1 January counting for the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(r, b) -> tuple:
    """The recorded tuple of one output (``RECORDED``): dv bars and signals only."""
    hb, lb, dv = r["high_broken"], r["low_broken"], b.dv
    yr = decision_years(b.tc)
    span = r["length"][(hb | lb) & dv]
    choch = (r["high_choch"] & hb) | (r["low_choch"] & lb)
    return (int(dv.sum()), int((hb & dv).sum()), int((lb & dv).sum()), int((choch & dv).sum()),
            tuple((int((hb & dv & (yr == y)).sum()), int((lb & dv & (yr == y)).sum())) for y in range(2021, 2027)),
            (int(span.min()), float(np.median(span)), int(span.max())))


def reading_dv(q, r, dv) -> tuple:
    """(signals, added, removed, shared signals whose range or levels change) of reading q against the script r."""
    E, Q = events(r, dv), events(q, dv)
    shared = np.array(sorted({t for t, _ in E & Q}), np.int64)
    moved = np.zeros(shared.size, bool)
    for k in ("range", "tp", "tp1", "tp2", "sl"):
        moved |= q[k][shared].view(np.uint64) != r[k][shared].view(np.uint64)
    return len(Q), len(Q - E), len(E - Q), int(moved.sum())


def event_table(r, b):
    """One row per signal: bar, open and close time, side, close, the broken level and its swing bar, the span, the
    label (1 CHoCH, 0 BOS), the range and the four levels the script keeps (L97-125). No counters."""
    rows = sorted(events(r))
    ix = np.array([t for t, _ in rows], np.int64)
    side = np.array([s for _, s in rows], np.int64)
    up = side == 1
    return {"bar": ix, "t": b.t[ix], "tc": b.tc[ix], "side": side, "close": b.c[ix],
            "level": np.where(up, r["prev_high"][ix], r["prev_low"][ix]),
            "swing": np.where(up, r["prev_high_index"][ix], r["prev_low_index"][ix]),
            "span": r["length"][ix], "choch": np.where(up, r["high_choch"][ix], r["low_choch"][ix]).astype(np.int64),
            "range": r["range"][ix], "tp": r["tp"][ix], "tp1": r["tp1"][ix], "tp2": r["tp2"][ix], "sl": r["sl"][ix]}


def check(ok, *what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9). ``what`` names the market,
    the series and the check, with dv values at most. The failure carries no traceback (``pytrace=False``): its frames
    would show the arrays of the whole span."""
    if not bool(ok):
        raise pytest.fail.Exception("real bars, failed: " + " / ".join(map(str, what)), pytrace=False) from None


@contextlib.contextmanager
def on_real(*what):
    """An error raised on the real bars (by a port, the shim, numpy, or an assertion of a helper, whose introspection
    would show values) is reported by its type only, since its message could name a bar or a value before 2021-01-01
    (PREREG 3.4; 11, item 9). The error is not chained to the report. ``check``'s failures and skips pass through."""
    failed = None
    try:
        yield
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 3.4; 11, item 9)
        failed = type(e).__name__
    if failed is not None:
        raise pytest.fail.Exception(f"real bars, {' / '.join(map(str, what))}: {failed} raised",
                                    pytrace=False) from None


def why_dv(x, y, b, n=3) -> dict:
    """What a failed comparison of two outputs on real bars may print (PREREG 3.4; 11, item 9): the keys that differ,
    and for each its first ``n`` differences on dv bars (the bar's open time and both values, floats in hex); of the
    bars outside dv only whether any of them differs. ``b`` holds the bars' open times ``t`` and the dv mask ``dv``."""
    bad = differences(x, y)
    if bad == ["keys"]:
        return {"keys": "differ"}
    on_dv, outside = {}, False
    for k in bad:
        a, c = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != c.dtype or a.shape != c.shape or a.shape != b.dv.shape:
            on_dv[k] = "dtype or shape"
            continue
        d = (a.view(np.uint64) != c.view(np.uint64)) if a.dtype.kind == "f" else (a != c)
        shown = [(str(np.datetime64(int(b.t[j]), "s")),) +
                 tuple(float(v[j]).hex() if v.dtype.kind == "f" else v[j].item() for v in (a, c))
                 for j in np.flatnonzero(d & b.dv)[:n]]
        on_dv[k] = shown or "no dv bar differs"
        outside = outside or bool((d & ~b.dv).any())
    return {"dv": on_dv, "outside dv": "differs" if outside else "identical"}


def check_same(x, y, b, *what) -> None:
    """``check`` that two outputs on real bars are identical (the module docstring), ``why_dv`` the message."""
    if differences(x, y):
        check(False, *what, why_dv(x, y, b))


def real_bars(symbol: str) -> NS:
    """One market's bars of ``TFS_OF[symbol]`` from the shim (PREREG 3.3): ``tradeiq3_market.load3(symbol)``, from the
    market's data start to 2026-11-13 00:00 UTC (exclusive), and ``Context3(mk).bars(tf)``. Per timeframe: the bars,
    their tick volume (``vol``, which the ports are given), the PREREG's volume (``volume``: ``Context3.volume``, the
    tick volume of gold and the claim markets, BTC's Binance volume of the klines load3 set, PREREG 2.3) and the dv
    decision mask (PREREG 3.1, 4.1: the bar closes after 2021-01-01 00:00 UTC and fills before 2026-11-13 00:00). The
    M1 bars are released once the bars are built. Skips when the store (or BTC's kline files) is not on this machine;
    any other error is reported by its type only (``on_real``)."""
    mk = None
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)          # the repository's own store, as the shim's tests do
        with on_real(symbol, "load3"):
            try:
                mk = T3.load3(symbol, end=END)                    # written out (3.3)
            except FileNotFoundError:                           # no store (or no kline files) on this machine
                mk = None
    if mk is None:
        pytest.skip(f"the tick store (or the Binance kline files) of {symbol} is not on this machine")
    with on_real(symbol, "the bars"):
        ctx = T3.Context3(mk)
        n_m1 = len(mk.t)
        iz = int(np.searchsorted(mk.t, T3.s_of(DV[1]), side="left"))
        if symbol == "BTCUSDm":
            klines_ok = mk.klines is not None and mk.klines["last_day"] == T3.kline_last_day(mk)
        else:
            klines_ok = mk.klines is None
        rows = {}
        for tf in TFS_OF[symbol]:
            bb = ctx.bars(tf)
            rows[tf] = NS(t=bb.t.copy(), tc=bb.tc.copy(), o=bb.o.copy(), h=bb.h.copy(), l=bb.l.copy(), c=bb.c.copy(),
                          vol=np.asarray(bb.vol, np.float64).copy(),
                          volume=np.asarray(ctx.volume(tf), np.float64).copy(), complete=bb.complete.copy(),
                          dv=(bb.tc > T3.s_of(DV[0])) & (bb.ex < iz))
        data = NS(start=T3.DATA_START[symbol], end_s=int(mk.end_s), n_m1=n_m1, m1_first=int(mk.t[0]),
                  m1_last=int(mk.t[-1]), iz=iz, klines_ok=bool(klines_ok), bars=rows)
        del ctx, mk
    return data


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """``real_bars`` per market, computed once. ``run(symbol, tf, port, **kw)`` gives a port's outputs on the tick
    volume (the script reads no volume). Port A's are cached (several tests read them); port B's with the defaults
    only, since each of its other runs is read once."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache, outs = {}, {}

    def get(symbol):
        if symbol not in cache:
            cache[symbol] = real_bars(symbol)
        return cache[symbol]

    def run(symbol, tf, port, **kw):
        key = (symbol, tf, port, tuple(sorted(kw.items())))
        if key in outs:
            return outs[key]
        b = get(symbol).bars[tf]
        with on_real(symbol, tf, f"port {port}", kw):
            r = A.smb(b.o, b.h, b.l, b.c, b.vol, **kw) if port == "A" else \
                B.smb(b.o, b.h, b.l, b.c, b.vol, **b_kw(kw))
        if port == "A" or not kw:
            outs[key] = r
        return r

    return NS(get=get, run=run)


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_from_the_data_start_and_nothing_after_the_end(symbol, real):
    """load3's bars (PREREG 3.3): the market's data start (2.1, 5.6) and load end; nothing at or after 2026-11-13
    00:00 UTC in memory; every bar complete and its close finite; the first bar within three days of the data start;
    dv inside the bars; BTC's klines set by load3 with the shim's last_day (2.3), none on the other markets. Pass or
    fail only."""
    data = real.get(symbol)
    z, a = T3.s_of(END), T3.s_of(STARTS[symbol])
    with on_real(symbol, "the span"):
        check(data.start == STARTS[symbol] and data.end_s == z, symbol, "the data start and the load end")
        check(data.m1_first >= a and data.m1_last + 60 <= z and data.iz == data.n_m1, symbol,
              "nothing at or after 2026-11-13 in memory")
        check(data.klines_ok, symbol, "BTC's klines set by load3 with the shim's last_day; none on the others")
        for tf, b in data.bars.items():
            check(bool(b.complete.all()) and int(b.tc[-1]) <= z and bool(np.isfinite(b.c).all()), symbol, tf,
                  "complete bars to the cut")
            check(a <= int(b.t[0]) < a + 3 * 86400, symbol, tf, "the first bar within three days of the data start")
            check(bool(b.dv.any()) and int(b.tc[b.dv][0]) > T3.s_of(DV[0]) and int(b.tc[b.dv][-1]) < z, symbol, tf,
                  "dv inside the bars")


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the defaults"):
            ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
            check_same(ra, rb, b, symbol, tf, "every key with the defaults")
            check(int(((ra["high_broken"] | ra["low_broken"]) & b.dv).sum()) > 10, symbol, tf, "signals on dv")


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each reading alone, 'Wicks', ``choch=False``, four combinations and two other swing sizes, on every series."""
    cases = [{k: v} for k, v in ALTERNATIVES] + [dict(bos_conf_type="Wicks"), dict(choch=False)] + COMBOS
    for tf, b in real.get(symbol).bars.items():
        for kw in cases:
            with on_real(symbol, tf, kw):
                check_same(real.run(symbol, tf, "A", **kw), real.run(symbol, tf, "B", **kw), b, symbol, tf, kw)


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_volume_is_not_read(symbol, real):
    """The tick volume (what ``run`` passes) and no volume give the same bits. The PREREG's volume (``Context3.volume``)
    is finite and at least 0; on BTC it is the Binance volume of the klines load3 set (PREREG 2.3), which differs from
    the tick volume and gives the same bits again; on the other markets it is the tick volume."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the volume"):
            ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
            check_same(A.smb(b.o, b.h, b.l, b.c), ra, b, symbol, tf, "port A without volume")
            check_same(B.smb(b.o, b.h, b.l, b.c), rb, b, symbol, tf, "port B without volume")
            check(len(b.volume) == len(b.c) and bool(np.isfinite(b.volume).all()) and bool((b.volume >= 0).all()),
                  symbol, tf, "the PREREG's volume, finite and at least 0")
            if symbol != "BTCUSDm":
                check(np.array_equal(b.volume, b.vol), symbol, tf, "the PREREG's volume is the tick volume")
                continue
            check(not np.array_equal(b.volume, b.vol), symbol, tf, "BTC's Binance volume is not its tick volume")
            check_same(A.smb(b.o, b.h, b.l, b.c, b.volume), ra, b, symbol, tf, "port A on the Binance volume")
            check_same(B.smb(b.o, b.h, b.l, b.c, b.volume), rb, b, symbol, tf, "port B on the Binance volume")


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """The event tables of the two ports are equal, byte for byte, and every signal is what spec steps 4-7 say: the
    close strictly beyond the armed level, which is the high (low) of its swing bar, 26 bars or more back; the levels
    in their order around it; CHoCH exactly when the previous signal was of the other side. Pass or fail only."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the event tables"):
            ra, rb = real.run(symbol, tf, "A"), real.run(symbol, tf, "B")
            ta, tb = event_table(ra, b), event_table(rb, b)
            check(list(ta) == list(tb), symbol, tf, "the columns")
            for col in ta:
                check(ta[col].dtype == tb[col].dtype and np.array_equal(ta[col].view(np.uint8), tb[col].view(np.uint8)),
                      symbol, tf, col)
            up = ta["side"] == 1
            sw = ta["swing"].astype(np.int64)
            check(np.all(ta["span"] == ta["bar"] - sw) and ta["span"].min() >= 26, symbol, tf, "the span")
            check(np.all(ta["close"][up] > ta["level"][up]) and np.all(ta["close"][~up] < ta["level"][~up]), symbol, tf,
                  "the close beyond the level")
            check(np.array_equal(ta["level"], np.where(up, b.h[sw], b.l[sw])), symbol, tf, "the level is the swing's")
            lv, tp, tp1, tp2, sl = (ta[k] for k in ("level", "tp", "tp1", "tp2", "sl"))
            check(np.all(np.where(up, (tp > tp1) & (tp1 > tp2) & (tp2 > lv) & (lv > sl),
                                  (tp < tp1) & (tp1 < tp2) & (tp2 < lv) & (lv < sl))), symbol, tf, "the levels' order")
            check(np.array_equal(ta["choch"][1:], (ta["side"][1:] != ta["side"][:-1]).astype(np.int64)), symbol, tf,
                  "CHoCH")
            check(ta["choch"][0] == 0, symbol, tf, "the first break is a BOS (L60: 0)")


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The dv counts recorded (``RECORDED``), for both ports: a guard against either port changing (counts, no profit
    or loss)."""
    for tf, b in real.get(symbol).bars.items():
        want = RECORDED[(symbol, tf)]
        with on_real(symbol, tf, "the dv counts"):
            for port in ("A", "B"):
                got = dv_counts(real.run(symbol, tf, port), b)
                check(got == want, symbol, tf, f"port {port}'s dv counts", got)
            check(sum(y[0] for y in want[4]) == want[1] and sum(y[1] for y in want[4]) == want[2], symbol, tf,
                  "the years tile dv")


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_what_each_reading_changes_on_dv(symbol, real):
    """The counts ``porting/smb.md`` gives for each reading, on dv: signals added and removed, and shared signals
    whose range or levels change (both ports, being identical, give the same)."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "what the readings change on dv"):
            i = SERIES.index((symbol, tf))
            r = real.run(symbol, tf, "A")
            for (k, v), want in READING_DV.items():
                got = reading_dv(real.run(symbol, tf, "A", **{k: v}), r, b.dv)
                check(got == want[i], symbol, tf, k, v, got)
            w = real.run(symbol, tf, "A", bos_conf_type="Wicks")
            got = (int((w["high_broken"] & b.dv).sum()), int((w["low_broken"] & b.dv).sum()))
            check(got == WICKS_DV[(symbol, tf)], symbol, tf, "'Wicks' on dv", got)
            check(not np.any(w["high_broken"] & w["low_broken"] & b.dv), symbol, tf,
                  "no outside bar breaks both on dv")
            # level_arith changes tp1 / tp2 only, in the last bit
            f = real.run(symbol, tf, "A", level_arith="fractions")
            bad = differences(f, r, mask=b.dv)
            check(set(bad) <= {"tp1", "tp2"}, symbol, tf, "level_arith on dv", bad)
            # the choch input changes the label flags only: every CHoCH of dv becomes a BOS
            q = real.run(symbol, tf, "A", choch=False)
            bad = differences(q, r, mask=b.dv)
            check(bad == (["high_choch", "low_choch"] if RECORDED[(symbol, tf)][3] else []), symbol, tf,
                  "choch=False on dv", bad)
            check(not (q["high_choch"] | q["low_choch"]).any(), symbol, tf, "choch=False labels no CHoCH")
            # trap 3: the swallowed break of dv, its span and levels those of the swing MS returns (the reconciled
            # reading)
            t = real.run(symbol, tf, "A", order="test_first")
            added = sorted(events(t, b.dv) - events(r, b.dv))
            if (symbol, tf) in TEST_FIRST_DV:
                check(len(added) == 1, symbol, tf, "test_first adds one dv signal", len(added))
                (u, side), = added
                check(side == 1 and int(b.t[u]) == T3.s_of(TEST_FIRST_DV[(symbol, tf)]), symbol, tf,
                      "the swallowed break's bar and side")
                check(t["piv_hi"][u] == t["prev_high"][u] and t["length"][u] == 25 and
                      r["prev_high"][u] == t["prev_high"][u], symbol, tf, "its swing, span and level")
                check(b.c[u] > r["prev_high"][u - 1] and b.c[u] < t["prev_high"][u], symbol, tf,
                      "beyond the old level only")
            else:
                check(added == [], symbol, tf, "test_first adds no dv signal", len(added))
            # trap 4: under "extreme" no swing of dv equals its armed level, so the tie rule changes nothing here
            e = real.run(symbol, tf, "A", replace="extreme")
            for piv, prev, act in (("piv_hi", "prev_high", "high_active"), ("piv_lo", "prev_low", "low_active")):
                tt = np.flatnonzero(~np.isnan(e[piv]) & b.dv)
                check(not np.any((e[piv][tt] == e[prev][tt - 1]) & e[act][tt - 1]), symbol, tf, piv,
                      "no dv swing equals its armed level under 'extreme'")


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_the_readings_moot_on_dv(symbol, real):
    """On gold's and BTC's dv no close is exactly on an armed level, no swing equals the level of its side, no signal
    bar follows a signal bar, no two signals of one side are adjacent, and no bar breaks both sides; the closest close
    to an armed level is 2.8e-6 of the price (gold 4H). So the inclusive break (trap 6), the position's end on every
    signal bar (trap 10) and the labels' tie rule (trap 14) change no key on a dv bar; nor do the tie readings of the
    pivots (trap 1). (On the claim markets they are not all moot: the next test.)"""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the readings moot on dv"):
            r = real.run(symbol, tf, "A")
            hb, lb, c, dv = r["high_broken"], r["low_broken"], b.c, b.dv
            sig = hb | lb
            check(not np.any(hb & lb & dv) and not np.any(sig[1:] & sig[:-1] & dv[1:]), symbol, tf,
                  "no double break and no signal bar after a signal bar on dv")
            check(not np.any(((hb[1:] & hb[:-1]) | (lb[1:] & lb[:-1])) & dv[1:]), symbol, tf,
                  "no same-side signals on adjacent dv bars")
            armed_h, armed_l = r["high_active"] | hb, r["low_active"] | lb
            with np.errstate(invalid="ignore"):
                check(not np.any(((armed_h & (c == r["prev_high"])) | (armed_l & (c == r["prev_low"]))) & dv), symbol,
                      tf, "no dv close on an armed level")
                margin = min(np.min((np.abs(c - r["prev_high"]) / c)[armed_h & dv]),
                             np.min((np.abs(c - r["prev_low"]) / c)[armed_l & dv]))
            check(margin > 2.8e-6, symbol, tf, "the closest dv close to an armed level", margin)
            for piv, prev in (("piv_hi", "prev_high"), ("piv_lo", "prev_low")):
                tt = np.flatnonzero(~np.isnan(r[piv]) & dv)
                check(not np.any(r[piv][tt] == r[prev][tt - 1]), symbol, tf, piv, "no dv swing equals its level")
            for k, v in READINGS_MOOT_ON_DV:
                bad = differences(real.run(symbol, tf, "A", **{k: v}), r, mask=dv)
                check(not bad, symbol, tf, k, v, "changes nothing on dv", bad)


@pytest.mark.parametrize("symbol", CLAIMS)
def test_real_bars_the_claim_markets_on_dv(symbol, real):
    """The claim markets' 4H bars on dv (their rows read the script's defaults only, PREREG 6.11). As on gold and BTC,
    no dv bar breaks both sides, under 'Candle Close' or 'Wicks', and no signal bar follows a signal bar. Unlike gold
    and BTC, the readings of ``READINGS_MOOT_ON_DV`` are not all moot there: EURUSDm's pivot-tie readings move dv
    signals, GBPUSDm's change its dv swings, and GBPUSDm has a dv close exactly on an armed level, so the inclusive
    break (trap 6) moves a signal. The dv counts are recorded (``CLAIM_READINGS_DV``, ``CLAIM_FACTS_DV``)."""
    b = real.get(symbol).bars["4H"]
    with on_real(symbol, "4H", "the claim market on dv"):
        r = real.run(symbol, "4H", "A")
        hb, lb, c, dv = r["high_broken"], r["low_broken"], b.c, b.dv
        sig = hb | lb
        check(not np.any(hb & lb & dv) and not np.any(sig[1:] & sig[:-1] & dv[1:]), symbol, "4H",
              "no double break and no signal bar after a signal bar on dv")
        armed_h, armed_l = r["high_active"] | hb, r["low_active"] | lb
        with np.errstate(invalid="ignore"):
            on_level = int((((armed_h & (c == r["prev_high"])) | (armed_l & (c == r["prev_low"]))) & dv).sum())
        equal = 0
        for piv, prev in (("piv_hi", "prev_high"), ("piv_lo", "prev_low")):
            tt = np.flatnonzero(~np.isnan(r[piv]) & dv)
            equal += int(np.sum(r[piv][tt] == r[prev][tt - 1]))
        w = real.run(symbol, "4H", "A", bos_conf_type="Wicks")
        got = (on_level, equal, (int((w["high_broken"] & dv).sum()), int((w["low_broken"] & dv).sum())))
        check(got == CLAIM_FACTS_DV[symbol], symbol, "4H", "the dv facts", got)
        check(not np.any(w["high_broken"] & w["low_broken"] & dv), symbol, "4H", "no outside bar breaks both on dv")
        for k, v in READINGS_MOOT_ON_DV:
            q = real.run(symbol, "4H", "A", **{k: v})
            E, Q = events(r, dv), events(q, dv)
            got = (len(Q - E), len(E - Q), bool(differences(q, r, mask=dv)))
            check(got == CLAIM_READINGS_DV[symbol].get((k, v), (0, 0, False)), symbol, "4H", k, v, got)


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_third_opinion_house_pivots(symbol, real):
    """The house helper ``tradeiq2_ind_wyckoff.pivots`` (strict, verified in study 2) gives both ports' swings."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the house pivots"):
            r = real.run(symbol, tf, "A")
            check(np.array_equal(r["piv_hi"], W.pivots(b.h, 25, True, "strict"), equal_nan=True), symbol, tf, "piv_hi")
            check(np.array_equal(r["piv_lo"], W.pivots(b.l, 25, False, "strict"), equal_nan=True), symbol, tf, "piv_lo")


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_a_start_in_2020_gives_the_same_dv_values(symbol, real):
    """Trap 15 (the data start). Both ports on the bars from 2020-01-01 on give the full run's value of every key on
    every dv bar. The two swing indexes count bars from the first bar given, so they are compared shifted. The four
    counters count signals and target passes from the first bar, so they are left out (they depend on the start by
    construction). The state carries the last swing of each side until a newer one replaces it, which can be months
    on 1D, so a start only 50 bars before the window would not do (PREREG 3.5's merge check; ``porting/smb.md``)."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the 2020 start"):
            k = int(np.searchsorted(b.t, T3.s_of("2020-01-01")))
            full = real.run(symbol, tf, "A")
            pa, pb = both(b.o[k:], b.h[k:], b.l[k:], b.c[k:])
            dv = b.dv[k:]
            check_same(pa, pb, NS(t=b.t[k:], dv=dv), symbol, tf, "the two ports from 2020-01-01")
            shifted = {key: (v[k:] - k if key in ("prev_high_index", "prev_low_index") else v[k:])
                       for key, v in full.items()}
            bad = differences(pa, shifted, mask=dv)
            check(set(bad) <= {"total"} | set(COUNTER_KEYS), symbol, tf, "the full run's values on dv", bad)
            check(events(pa, dv) == {(t - k, s) for t, s in events(full, b.dv)}, symbol, tf, "the dv signals")


@pytest.mark.parametrize("symbol", MARKETS)
def test_real_bars_a_cut_at_the_window_start_changes_nothing_before_it(symbol, real):
    """No look-ahead: both ports on the bars up to the last one closing by 2021-01-01 give the full run's values. Every
    bar compared lies before dv, so a failure names the keys only."""
    for tf, b in real.get(symbol).bars.items():
        with on_real(symbol, tf, "the cut at 2021-01-01"):
            k = int(np.searchsorted(b.tc, T3.s_of(DV[0]), side="right"))
            ra, rb = both(b.o[:k], b.h[:k], b.l[:k], b.c[:k])
            full = real.run(symbol, tf, "A")
            bad = differences(ra, rb)
            check(not bad, symbol, tf, "the two ports on the cut bars", bad)
            bad = differences(ra, {key: v[:k] for key, v in full.items()})
            check(not bad, symbol, tf, "the cut against the full run", bad)
