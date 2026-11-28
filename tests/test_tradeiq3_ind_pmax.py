"""
Profit Maximizer (PMax; KivancOzbilgic, Pine v4; study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` 6.5): the
reconciliation of its two independent ports. The notes for readers are
``backtest_results/tradeiq_supertrend/porting/pmax.md``; the spec is ``survey/spec_pmax.md`` ("trap N" is a row of its
section 8, H1-H5 its hand tests, I1 the invariant of its section 3).

* Port A, ``backtesting/research/tradeiq3_ind_pmax.py``: the production port (numpy, study 1's helpers and one numba
  loop); its own tests are ``test_tradeiq3_ind_pmax_a.py``.
* Port B, ``tests/tradeiq3_oracle_pmax.py``: the oracle, a bar-by-bar transcription in plain Python with one object
  per Pine call site; its own tests are ``test_tradeiq3_ind_pmax_b.py``.

The two ports were given the same KEYS but chose their own names for the reading keywords. ``READING_MAP`` maps port
A's keywords and values to port B's. Port B has four readings more (``B_ONLY``: the close for the price crosses, a
"fixed" normalisation, rounding to 2 decimals, -1 for up), misreadings that no port A reading matches; their calls
are not compared (port B's own tests check them, and port A's tests run the same misreadings in their own
transcription).

"Identical" (``identical``): the same keys in the same order, of the contract's dtypes and the same shapes; floats with
the same 64 bits wherever there is a number (0.0 and -0.0 are told apart) and NaN on the same bars; int8 and bool
exactly. No tolerance anywhere.

1. Real bars (skipped when the tick store is absent). XAUUSDm and BTCUSDm, 1H / 4H / 1D, from each data start (gold
   2016-01-03, BTC 2018-01-01) to 2026-11-13: ``tradeiq2_market.load(symbol, end="2026-11-13")``, whose end is
   exclusive, then ``Context(mk).bars(tf)``; nothing at or after 2026-11-13 00:00 UTC is loaded. The script reads no
   volume (the tick volume as ``v`` changes no bit; BTC's Binance volume is therefore not loaded). Asserted:
   - every key bit for bit under the script's readings, and again under each of port A's 14 alternative readings in
     port B's names;
   - the event tables: every label (bar, side, the PMax level's bits) and every hl2 / PMax cross, identical; the
     labels alternate, the first is a sell, and they are the direction's flips (I1, on every bar);
   - the counts on PREREG 3.1's ``dv`` (2021-01-01 to 2026-11-13: the bars closing after 2021-01-01 00:00 whose fill
     comes before 2026-11-13 00:00, ``tradeiq_market.run``'s decision bars) equal to the values recorded at the
     reconciliation, for both ports: buys, sells, price buys and price sells per year, and the label events each
     alternative reading changes. Counts only: no rule is run and no profit or loss is computed;
   - what cannot act on these bars: no average exactly on a level it is tested against (L77, L80, L83), so the
     strictness readings change nothing; no band of exactly 0, so the signed-zero rule of section 2 never acts; an
     ATR above 0 from its first value (the premise of I1).
2. The mismatches the reconciliation found, by hand. (a) L77's ``max`` and L80's ``min`` meeting +0.0 and -0.0:
   port A returned the second operand, port B the first; both now follow the order-free rule (IEEE 754-2019
   ``maximum`` / ``minimum``, as the ST reconciliation of this study settled). (b) Finite prices whose source, true
   range or ZLEMA input overflows a double: port A refused only the source and carried an na through study 1's
   helpers, port B re-seeded the averages; both now refuse. Neither can occur on a chart's prices.
3. Every input of both ports' own tests run through the other port: each own test runs as written, while each of its
   calls to ``pmax`` is also made in the other port (with the reading keywords mapped) and compared bit for bit, and
   each call it expects to be refused must be refused by the other port too. At the reconciliation: 641 calls
   compared and 36 refused alike in port A's 323 cases; 954 compared, 26 refused alike and 10 without a counterpart
   (``B_ONLY``) in port B's 92.
4. Synthetic bars: random series of eleven kinds (random walks, 0.5 and whole-number grids with ties, flat runs with
   zero ranges, constant markets, gaps, prices through 0 with zeros of both signs, prices near 1e-3 and 1e15, dyadic
   bars with exact ties, BTC-like log walks) with random inputs (every source and average type, lengths 1-30,
   periods 1-50, multipliers from -5 to 12 with 0) and random readings; 20,000 short series of signed zeros; prices
   near the largest double (refused alike, or bands of +-inf and na computed alike); exact ties on dyadic bars under
   the strict and the relaxed readings; the spec's H1 through both ``bands``; ``bands`` with na anywhere in its
   inputs; short series (0-30 bars) and their prefixes; volume none, NaN, zero or tick counts. PREREG 5.6's
   sharpness check: each of the 18 misreadings, taken by one port, fails the comparison.
5. The contract outside the values: keys, dtypes, signatures and defaults, the reading map, the inputs both refuse,
   inputs left alone, and the two documented differences (port A also takes the inputs by position; port B also
   refuses a non-numeric ``v``).

Line numbers L.. are those of the plain-text copy of the owner's script (``textutil -convert txt``; third-party code,
cited, never copied). Run with NUMBA_CACHE_DIR set (port A's loop compiles with ``cache=True``).
"""

from __future__ import annotations

import functools
import inspect
import itertools
import math
import numbers
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_ind_pmax as A

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_pmax as B  # noqa: E402
import test_tradeiq3_ind_pmax_a as TA  # noqa: E402  (port A's own tests: replayed in section 3)
import test_tradeiq3_ind_pmax_b as TB  # noqa: E402  (port B's own tests: likewise)

NAN = math.nan
SYMS = ("XAUUSDm", "BTCUSDm")
TFS = ("1H", "4H", "1D")                                        # PREREG 6.5
REAL_END = "2026-11-13"                                         # exclusive: nothing at or after it is loaded
DV = ("2021-01-01", "2026-11-13")                               # PREREG 3.1's `dv`: the only window counted here
YEARS = tuple(range(2021, 2027))
INPUTS = ("src", "periods", "multiplier", "mav", "length", "change_atr", "normalize")   # L8-L14, the same names
DTYPES = {**{k: np.float64 for k in A.FLOAT_KEYS}, "dir": np.int8, "flip": np.int8,
          **{k: np.bool_ for k in ("buy", "sell", "cross", "buy_price", "sell_price", "cross_price")}}

# port A's reading keyword -> (port B's keyword, {port A's value: port B's value}); the first value is the default
READING_MAP = {
    "prev_band": ("prev_band", {"final": "final", "raw": "raw"}),                                     # trap 1
    "ratchet_test": ("ratchet_ref", {"mavg": "mavg", "mavg_prev": "mavg1", "close_prev": "close1"}),  # trap 2
    "ratchet_strict": ("ratchet_strict", {True: True, False: False}),                                 # step 5
    "flip_band": ("flip_band", {"previous": "prev", "current": "current"}),                          # trap 3
    "flip_strict": ("flip_strict", {True: True, False: False}),                                       # trap 3
    "dir0": ("dir_start", {1: 1, -1: -1, 0: 0}),                                                      # trap 4
    "cross_na": ("cross_na", {"pine": False, "ieee": True}),                                          # traps 4-5
    "ema_seed": ("ema_seed", {"first": "first", "sma": "sma"}),                                       # trap 7
    "atr_tr0": ("atr_tr", {"hl": "true", "na": "var"}),                                               # trap 8
    "sma_tr0": ("sma_tr", {"na": "var", "hl": "true"}),                                               # trap 8
    "int_division": ("int_div", {False: False, True: True}),                                          # trap 10
    "var_wwma_start": ("ma_start", {"zero": "zero", "price": "price"}),                               # trap 11
}
B_ONLY = {"price_src": ("src", "close"), "normalize_fix": (False, True), "precision": (None, 2),       # traps 6, 9,
          "dir_up": (1, -1)}                                                                          # 13 and 14
ALTERNATIVES = [(k, v) for k, (_, vals) in READING_MAP.items() for v in list(vals)[1:]]

# Recorded at the reconciliation (29 Nov 2026) on the study's bars, both ports equal, over `dv` (see the module
# docstring; here exactly the bars closing inside (2021-01-01 00:00, 2026-11-13 00:00)). Per symbol and timeframe:
# bars; buys per year 2021 .. 2026; sells; price buys (hl2 crossing over PMax); price sells (a bar counts in the year
# its period ends in, its close minus one second; 2026 ends on 13 November).
_DV_COUNTS = {
    ("XAUUSDm", "1H"): (34626, (35, 34, 38, 34, 28, 32), (35, 34, 39, 34, 28, 32), (81, 106, 85, 85, 86, 95),
                        (81, 106, 86, 84, 87, 95)),
    ("XAUUSDm", "4H"): (9368, (10, 10, 10, 11, 10, 8), (10, 10, 10, 12, 10, 8), (22, 26, 26, 27, 24, 19),
                        (22, 26, 26, 28, 24, 19)),
    ("XAUUSDm", "1D"): (1512, (2, 1, 2, 0, 1, 1), (1, 1, 2, 1, 0, 2), (7, 3, 2, 0, 1, 1), (6, 3, 2, 1, 0, 2)),
    ("BTCUSDm", "1H"): (51235, (46, 49, 47, 42, 52, 44), (47, 49, 47, 42, 51, 45), (112, 141, 153, 130, 139, 116),
                        (113, 141, 153, 130, 139, 116)),
    ("BTCUSDm", "4H"): (12815, (11, 13, 12, 13, 13, 9), (12, 13, 12, 13, 13, 9), (35, 30, 28, 30, 33, 27),
                        (36, 30, 28, 30, 33, 27)),
    ("BTCUSDm", "1D"): (2136, (2, 2, 3, 2, 1, 2), (3, 2, 2, 2, 2, 2), (5, 10, 7, 10, 4, 4), (6, 10, 6, 10, 5, 4)),
}
# The label events (bar, side) on `dv` that each alternative reading changes against the script's (those it removes
# plus those it adds), per symbol and timeframe, in the order of ALTERNATIVES: prev_band raw; ratchet_test mavg_prev,
# close_prev; ratchet_strict False; flip_band current; flip_strict False; dir0 -1, 0; cross_na ieee; ema_seed sma;
# atr_tr0 na; sma_tr0 hl; int_division True; var_wwma_start price.
_DV_READING_EVENTS = {
    ("XAUUSDm", "1H"): (403, 2, 409, 0, 403, 0, 0, 403, 0, 0, 0, 0, 0, 0),
    ("XAUUSDm", "4H"): (119, 0, 121, 0, 119, 0, 0, 119, 0, 0, 0, 0, 0, 0),
    ("XAUUSDm", "1D"): (14, 0, 14, 0, 14, 0, 0, 14, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "1H"): (561, 4, 566, 0, 561, 0, 0, 561, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "4H"): (143, 0, 142, 0, 143, 0, 0, 143, 0, 0, 0, 0, 0, 0),
    ("BTCUSDm", "1D"): (25, 0, 25, 0, 25, 0, 0, 25, 0, 0, 0, 0, 0, 0),
}


# ───────────────────────────── comparison helpers ─────────────────────────────

def same_floats(a, b) -> bool:
    """Bit for bit: float64, the same shape, NaN in the same places and the same 64 bits wherever there is a number
    (which also tells 0.0 from -0.0)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != np.float64 or b.dtype != np.float64 or a.shape != b.shape:
        return False
    na = np.isnan(a)
    return bool(np.array_equal(na, np.isnan(b)) and np.array_equal(a[~na].view(np.int64), b[~na].view(np.int64)))


def identical(x, y, keys=A.KEYS) -> list:
    """The keys on which two outputs of the contract differ (empty: identical): both have exactly ``keys`` in that
    order, each of the contract's dtype and the same shape; floats bit for bit (``same_floats``), the others exactly."""
    if tuple(x) != tuple(keys) or tuple(y) != tuple(keys):
        if keys is A.KEYS or not (set(keys) <= set(x) and set(keys) <= set(y)):
            return ["keys"]
    bad = []
    for k in keys:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if a.dtype != DTYPES[k] or b.dtype != DTYPES[k] or a.shape != b.shape:
            bad.append(k)
        elif a.dtype.kind == "f":
            if not same_floats(a, b):
                bad.append(k)
        elif not np.array_equal(a, b):
            bad.append(k)
    return bad


def first_differences(x, y, k, n=3):
    a, b = np.asarray(x[k]), np.asarray(y[k])
    if a.shape != b.shape or a.dtype != b.dtype:
        return [("shape / dtype", a.shape, a.dtype.str, b.shape, b.dtype.str)]
    if a.dtype.kind == "f":
        i = np.flatnonzero((a.view(np.int64) != b.view(np.int64)) & ~(np.isnan(a) & np.isnan(b)))
    else:
        i = np.flatnonzero(a != b)
    return [(int(j), a[j].item(), b[j].item()) for j in i[:n]]


def assert_identical(x, y, what, keys=A.KEYS):
    bad = identical(x, y, keys)
    assert not bad, (what, bad, {k: first_differences(x, y, k) for k in bad if k != "keys"})


def _typed(v, like) -> bool:
    """``v`` has the kind of the map's value ``like``: a bool for a bool, an integer (not a bool) for an integer, a
    string for a string (a dict lookup alone would take True for 1)."""
    if isinstance(like, bool):
        return isinstance(v, (bool, np.bool_))
    if isinstance(like, int):
        return isinstance(v, numbers.Integral) and not isinstance(v, (bool, np.bool_))
    return isinstance(v, str)


def to_b(kw):
    """Port A's keywords as port B's (inputs pass unchanged); None when a value has no counterpart."""
    out = {}
    for k, v in kw.items():
        if k in READING_MAP:
            name, values = READING_MAP[k]
            like = next(iter(values))
            if not _typed(v, like) or v not in values:
                return None
            out[name] = values[bool(v) if isinstance(like, bool) else v]
        else:
            out[k] = v
    return out


B_TO_A = {name: (k, {bv: av for av, bv in values.items()}) for k, (name, values) in READING_MAP.items()}


def to_a(kw):
    """Port B's keywords as port A's; None when a value has no counterpart (a ``B_ONLY`` reading off its default). A
    ``B_ONLY`` reading at its default is dropped."""
    out = {}
    for k, v in kw.items():
        if k in B_TO_A:
            name, values = B_TO_A[k]
            like = next(iter(values))
            if not _typed(v, like) or v not in values:
                return None
            out[name] = values[bool(v) if isinstance(like, bool) else v]
        elif k in B_ONLY:
            default = B_ONLY[k][0]
            if not (v is default or (type(v) is type(default) and v == default)):
                return None
        else:
            out[k] = v
    return out


def both_ports(bars, v=None, **kw):
    """Port A with port A's keywords ``kw`` and port B with the same readings in its own names."""
    kb = to_b(kw)
    assert kb is not None, kw
    return A.pmax(*bars, v, **kw), B.pmax(*bars, v=v, **kb)


def label_rows_a(out):
    """Port A's labels as port B's event table: (bar, +1 buy / -1 sell, the PMax level's bits)."""
    return [(int(t), 1 if bool(out["buy"][t]) else -1, int(np.float64(out["pmax"][t]).view(np.int64)))
            for t in np.flatnonzero(out["buy"] | out["sell"])]


def label_rows_b(out):
    return [(int(t), int(s), int(np.float64(x).view(np.int64))) for t, s, x in B.flips(out)]


def price_rows(out):
    return [(int(t), 1 if bool(out["buy_price"][t]) else -1) for t in np.flatnonzero(out["cross_price"])]


def year_of(tc) -> np.ndarray:
    """The UTC year a bar's period ends in (its close minus one second): a bar closing at 00:00 on 1 January counts
    in the year before."""
    return (np.asarray(tc, np.int64) - 1).astype("datetime64[s]").astype("datetime64[Y]").astype(np.int64) + 1970


def dv_counts(out, b) -> tuple:
    """The recorded tuple of ``_DV_COUNTS`` for one output on one series' `dv` bars."""
    dv, yr = b.dv, year_of(b.tc)
    per_year = lambda k: tuple(int((out[k] & dv & (yr == y)).sum()) for y in YEARS)   # noqa: E731
    return (int(dv.sum()), per_year("buy"), per_year("sell"), per_year("buy_price"), per_year("sell_price"))


def label_set(out, mask):
    """The labels on the bars of ``mask``: {(bar, side)}."""
    return {(int(i), 1) for i in np.flatnonzero(out["buy"] & mask)} | \
        {(int(i), -1) for i in np.flatnonzero(out["sell"] & mask)}


# ───────────────────────────── 1. the real bars (to 2026-11-13) ─────────────────────────────

@pytest.fixture(scope="module")
def real():
    """Per symbol: the 1H / 4H / 1D bars from the study's data start to 2026-11-13 00:00 UTC (exclusive), through
    ``tradeiq2_market.load`` and ``Context(mk).bars``, with the `dv` mask and both ports' outputs under the script's
    readings. Only the arrays the tests read are kept; the M1 bars are released as soon as the bars are built."""
    from backtesting.research import tradeiq2_market as M2
    from backtesting.research import tradeiq_market as TM

    cache = {}

    def get(symbol):
        if symbol in cache:
            return cache[symbol]
        with pytest.MonkeyPatch.context() as mp:
            mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
            start = M2.data_start(symbol)
            months = store.available_months(symbol)
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = M2.load(symbol, end=REAL_END)
            except M2.HoldOutError as e:                              # study 2 not frozen on this machine
                pytest.skip(str(e))
            ctx = M2.Context(mk)
            end_s, dv0 = TM.s_of(REAL_END), TM.s_of(DV[0])
            iz = int(np.searchsorted(mk.t, end_s, side="left"))      # the first M1 bar at or after the window end
            bars = {}
            for tf in TFS:
                b = ctx.bars(tf)
                bars[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), ex=b.ex.copy(), o=b.o.copy(), h=b.h.copy(),
                              l=b.l.copy(), c=b.c.copy(), vol=np.asarray(b.vol, np.float64).copy(),
                              complete=b.complete.copy())
                bars[tf].dv = (bars[tf].tc > dv0) & (bars[tf].ex < iz)
            info = dict(start=start, m1_first=int(mk.t[0]), m1_last=int(mk.t[-1]), n_m1=len(mk.t), iz=iz,
                        end_s=end_s, dv0=dv0, s_of=TM.s_of)
            del ctx, mk
        for b in bars.values():
            b.ohlc = (b.o, b.h, b.l, b.c)
            b.a = A.pmax(*b.ohlc)
            b.b = B.pmax(*b.ohlc)
        cache[symbol] = NS(bars=bars, **info)
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_nothing_at_or_after_2026_11_13_is_loaded(symbol, real):
    data = real(symbol)
    assert data.start == ("2016-01-01" if symbol == "XAUUSDm" else "2018-01-01")
    assert data.m1_last + 60 <= data.end_s and data.iz == data.n_m1        # the last M1 bar ends by 2026-11-13
    first_bar = {"XAUUSDm": "2016-01-03 23:00", "BTCUSDm": "2018-01-01 00:00"}[symbol]
    assert data.m1_first == data.s_of(first_bar)
    for tf, b in data.bars.items():
        assert int(b.tc[-1]) <= data.end_s and bool(b.complete.all()), tf
        assert np.isfinite(np.c_[b.o, b.h, b.l, b.c]).all() and len(b.c) > 2700, tf
        # `dv` is exactly the bars closing inside (2021-01-01 00:00, 2026-11-13 00:00) on these bars
        assert np.array_equal(b.dv, (b.tc > data.dv0) & (b.tc < data.end_s)), tf


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_key_bit_for_bit(symbol, real):
    """The script's readings: every key on every bar from the data start (port B asserts I1 on every bar while it
    runs). The volume is not read: the tick volume as ``v`` changes no bit in either port."""
    data = real(symbol)
    for tf, b in data.bars.items():
        assert_identical(b.a, b.b, (symbol, tf))
        assert (b.a["flip"] != 0).sum() > 25 and int(np.isnan(b.a["pmax"]).sum()) == 9, (symbol, tf)
        assert not A.i1_violations(b.a).any(), (symbol, tf)
        assert_identical(A.pmax(*b.ohlc, b.vol), b.a, (symbol, tf, "A with the tick volume"))
        assert_identical(B.pmax(*b.ohlc, v=b.vol), b.b, (symbol, tf, "B with the tick volume"))


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_every_reading_bit_for_bit(symbol, real):
    """Each alternative reading of port A, and the same reading in port B's names: every key on every bar, and the
    label events on `dv` it changes against the script's, recorded at the reconciliation (both ports)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        base = label_set(b.a, b.dv)
        moved = []
        for k, v in ALTERNATIVES:
            ra, rb = both_ports(b.ohlc, **{k: v})
            assert_identical(ra, rb, (symbol, tf, k, v))
            moved.append(len(base ^ label_set(ra, b.dv)))
        assert tuple(moved) == _DV_READING_EVENTS[(symbol, tf)], (symbol, tf, tuple(moved))


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_event_tables_are_identical(symbol, real):
    """Spec section 4's events: every label (bar, side, the PMax level where the script draws it, L94 / L96) and
    every hl2 / PMax cross (L97, L99), each port's own table. The labels alternate, start with a sell (the direction
    starts at +1, trap 4) and are exactly the direction's flips (I1); none falls on the first PMax bar (bar 9)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        la, lb = label_rows_a(b.a), label_rows_b(b.b)
        assert la == lb and len(la) == int((b.a["flip"] != 0).sum()), (symbol, tf)
        sides = [s for _, s, _ in la]
        assert sides[0] == -1 and all(x != y for x, y in zip(sides, sides[1:])), (symbol, tf)
        assert np.array_equal(b.a["buy"], b.a["flip"] == 1) and np.array_equal(b.a["sell"], b.a["flip"] == -1)
        assert la[0][0] > 9 and not (b.a["cross"][:10].any() or b.a["cross_price"][:10].any()), (symbol, tf)
        assert price_rows(b.a) == price_rows(b.b) and len(price_rows(b.a)) > len(la), (symbol, tf)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_recorded_dv_counts(symbol, real):
    """The `dv` counts recorded at the reconciliation, for both ports: a guard against either port changing (counts
    only, no rule, no profit or loss)."""
    data = real(symbol)
    for tf, b in data.bars.items():
        want = _DV_COUNTS[(symbol, tf)]
        assert dv_counts(b.a, b) == want, (symbol, tf, dv_counts(b.a, b))
        assert dv_counts(b.b, b) == want, (symbol, tf, dv_counts(b.b, b))
        assert sum(want[1]) + sum(want[2]) == int((b.a["flip"] != 0)[b.dv].sum()), (symbol, tf)


@pytest.mark.parametrize("symbol", SYMS)
def test_real_bars_what_cannot_act_here(symbol, real):
    """On every bar after the first PMax bar: the average is never exactly on longStopPrev or shortStopPrev (the
    levels L77, L80 and L83 test), so ``ratchet_strict`` and ``flip_strict`` give the same values (asserted in the
    reading test above, and here against the script's); no band is exactly 0, so the order-free ``max`` / ``min`` of
    two zeros (section 2) never acts; the ATR is above 0 from its first value, the premise of I1; and hl2 is never
    exactly on the line, so the price crosses equal study 1's ``cross`` (a > b differs from the bar before)."""
    from backtesting.research import tradeiq_ind as I
    data = real(symbol)
    for tf, b in data.bars.items():
        r = b.a
        assert (r["atr"][9:] > 0).all() and np.isnan(r["atr"][:9]).all(), (symbol, tf)
        m = r["mavg"][10:]
        assert not ((m == r["long_stop_prev"][10:]) | (m == r["short_stop_prev"][10:])).any(), (symbol, tf)
        assert not ((r["long_stop"] == 0) | (r["short_stop"] == 0)).any(), (symbol, tf)
        s = (b.h + b.l) / 2
        assert not (s == r["pmax"]).any() and np.array_equal(r["cross_price"], I.cross(s, r["pmax"])), (symbol, tf)
        assert np.array_equal(r["cross"], I.cross(r["mavg"], r["pmax"])), (symbol, tf)
        for kw in (dict(ratchet_strict=False), dict(flip_strict=False)):
            assert not identical(A.pmax(*b.ohlc, **kw), r), (symbol, tf, kw)


# ───────────────────────────── 2. the mismatches, by hand ─────────────────────────────

def test_mismatch_signed_zeros_in_the_ratchet():
    """L77's ``max`` of this bar's raw longStop and longStopPrev, and L80's ``min`` of its raw shortStop and
    shortStopPrev, with two equal operands of opposite signs, +0.0 and -0.0. Port A's loop returned the second
    operand on a tie (the previous band), port B's ``pine_max`` / ``pine_min`` the first (this bar's raw band). The
    script says "the greatest of" (v4's ``max``), which does not depend on the order of the operands; of two zeros,
    IEEE 754-2019's ``maximum`` gives +0.0 and ``minimum`` -0.0, as JavaScript's and Java's ``Math.max`` /
    ``Math.min`` do (the rule study 4's ST reconciliation adopted). So port A was wrong on the long band and port B on
    the short band; both now follow it.

    Long band: four bars at -0.0, then two at 4 (open = high = low = close), periods 1, length 1 (EMA = the source),
    multiplier 1. On the flat bars the raw long band is -0.0 - 1 * 0.0 = -0.0. On bar 4 MAvg = 4, ATR = the true
    range 4, the raw band 4 - 4 = +0.0, longStopPrev = -0.0 < MAvg: max(+0.0, -0.0) = +0.0 (port A gave -0.0).
    Short band: source ``open`` with ``normalize``; opens -0.0 over highs, lows and closes of -1 (ATR 0), so the
    offset is (1 * 0.0) / -1 = -0.0 and the raw short band -0.0 + -0.0 = -0.0; bar 3 (open -2, high 1, low -1, close
    1): ATR 2, offset 2 / 1 = 2, the raw band -2 + 2 = +0.0, MAvg -2 < shortStopPrev = -0.0: min(+0.0, -0.0) = -0.0
    (port B gave +0.0). Only prices of exactly zero reach it (section 1: no band of 0 on the study's bars); before the
    fix 4 of 20,000 random signed-zero cases differed, after it none (section 4)."""
    z = -0.0
    p = np.array([z, z, z, z, 4.0, 4.0])
    kw = dict(periods=1, length=1, multiplier=1.0)
    ra, rb = both_ports((p, p, p, p), **kw)
    assert_identical(ra, rb, "long band")
    assert ra["long_stop"].tolist() == [0.0, 0.0, 0.0, 0.0, 0.0, 4.0] and ra["atr"][4] == 4.0
    assert np.signbit(ra["long_stop"]).tolist() == [True, True, True, True, False, False]
    assert np.signbit(ra["pmax"]).tolist() == [True, True, True, True, False, False]
    o = np.array([z, z, z, -2.0, -2.0])
    h, lo, c = np.array([-1.0, -1, -1, 1, 1]), np.full(5, -1.0), np.array([-1.0, -1, -1, 1, 1])
    kw = dict(src="open", periods=1, length=1, multiplier=1.0, normalize=True)
    ra, rb = both_ports((o, h, lo, c), **kw)
    assert_identical(ra, rb, "short band")
    assert ra["short_stop"].tolist() == [0.0] * 5 and np.signbit(ra["short_stop"]).all()
    assert ra["flip"].tolist() == [0, 0, 0, -1, 0] and np.signbit(ra["pmax"]).tolist() == [False] * 3 + [True] * 2
    # the rule itself, in both ports' helpers: the same answer whatever the order of the operands
    sign = lambda x: math.copysign(1.0, x)                                       # noqa: E731
    for f, g, want in ((A._max, B.pine_max, 1.0), (A._min, B.pine_min, -1.0)):
        assert {sign(f(0.0, z)), sign(f(z, 0.0)), sign(g(0.0, z)), sign(g(z, 0.0))} == {want}
        assert math.isnan(f(NAN, 0.0)) and math.isnan(g(0.0, NAN)) and f(1.0, 2.0) == g(2.0, 1.0)


def test_mismatch_overflowing_prices_are_refused_alike():
    """Finite prices whose source (L8: high + low overflows), true range (L19-L20: |high - close[1]| overflows) or
    ZLEMA input (L33: src + (src - lagged src) overflows) is infinite. Port A refused only the first (``get_ma`` wants
    complete values). With an infinite true range at periods 1, L20's RMA becomes 1 * inf + 0 * inf = na; port A's
    study-1 helper then carried the na for ever, while port B's ``Rma`` re-seeded from its ``sma`` call site on the
    next bar, as the reference code's ``na(sum[1])`` branch does; ZLEMA's ``ema`` (L34) the same (inf - inf). What
    TradingView's native built-ins do with an infinity is not documented, so neither answer can be checked: both
    ports now refuse such bars (ValueError), the rule study 1's helpers apply to an na inside a series. Before the
    fix, 1,275 of 6,000 random cases with prices up to 1.7e308 in magnitude differed (1,121 refused by port A only,
    154 with other values, each with an ATR period of 1 or a ZLEMA average); after it, none. Overflows that feed no
    Wilder or exponential average (M * atr, the bands) are computed alike."""
    big = 1.5e308
    one = np.ones(6)
    for what, bars, kw in (("src", (one, big * one, big * one, big * one), {}),
                           ("true range", (np.array([1.0, -big, big, -big, 1.0, 2.0]),) * 4,
                            dict(src="close", periods=1)),
                           ("ZLEMA", (np.array([1.0, -0.7e308, 0.7e308, 1.0, 2.0, 3.0]),) * 4,
                            dict(src="close", mav="ZLEMA", length=3, periods=2))):
        with pytest.raises(ValueError, match=what):
            A.pmax(*bars, **kw)
        with pytest.raises(ValueError, match=what):
            B.pmax(*bars, **to_b(kw))
    # what port B computed before the fix, for the true-range case: the RMA re-seeds where port A's stays na
    c = np.array([1.0, -big, big, -big, 1.0, 2.0])
    rma = B.Rma(1)
    with np.errstate(over="ignore", invalid="ignore"):
        tr = [c[0] - c[0]] + [B.pine_max(B.pine_max(0.0, abs(c[t] - c[t - 1])), abs(c[t] - c[t - 1]))
                              for t in range(1, 6)]
        b_atr = [rma(x) for x in tr]
        from backtesting.research import tradeiq_ind as I
        a_atr = I.rma(np.array(tr), 1)
    assert tr[1] == big and math.isinf(tr[2]) and math.isinf(b_atr[2]) and math.isnan(b_atr[3])   # 1 * inf + 0 * inf
    assert b_atr[4] == tr[4] == big and b_atr[5] == tr[5] == 1.0                  # re-seeded: sma(tr) over 1 value
    assert a_atr[2] == math.inf and np.isnan(a_atr[3:]).all()                     # port A's helper: na for ever
    # the bands may still overflow, alike: an ATR of 1e307 times 1e10
    o = np.full(30, 1e307)
    with np.errstate(over="ignore"):
        ra, rb = both_ports((o, 1.5 * o, 0.5 * o, o), multiplier=1e10)
    assert_identical(ra, rb, "infinite bands")
    assert np.isneginf(ra["long_stop"][9:]).all() and np.isposinf(ra["short_stop"][9:]).all()


# ───────────────────────────── 3. every input of both ports' own tests through the other port ─────────────────────

def _cases(fn):
    """The parameter sets of a test function (its stacked ``parametrize`` marks expanded), or None when it needs a
    fixture (port B's real-bar test)."""
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    grids = []
    for m in marks:
        names = m.args[0]
        names = [x.strip() for x in names.split(",")] if isinstance(names, str) else list(names)
        rows = []
        for v in m.args[1]:
            v = v.values if type(v).__name__ == "ParameterSet" else v
            rows.append(dict(zip(names, v if len(names) > 1 else (v,))))
        grids.append(rows)
    combos = [{k: v for d in c for k, v in d.items()} for c in itertools.product(*grids)] if grids else [{}]
    wanted = set(inspect.signature(fn).parameters)
    return combos if all(set(c) == wanted for c in combos) else None


def _own_tests(module):
    """(id, test function name, parameters) for every test of ``module`` that takes no fixture."""
    out = []
    for name, fn in sorted(vars(module).items()):
        if not (name.startswith("test_") and callable(fn)):
            continue
        combos = _cases(fn)
        if combos is None:
            continue
        for i, c in enumerate(combos):
            out.append(pytest.param(name, c, id=f"{name}[{i}]" if len(combos) > 1 else name))
    return out


A_OWN = _own_tests(TA)
B_OWN = _own_tests(TB)
A_SIG = inspect.signature(A.pmax)
B_SIG = inspect.signature(B.pmax)


def _a_as_b(args, kwargs):
    """Port A's call as port B's ((o, h, l, c), keywords), or None when it has no counterpart (a call port A's
    signature refuses, or a reading value without a counterpart)."""
    try:
        named = dict(A_SIG.bind(*args, **kwargs).arguments)
    except TypeError:
        return None
    bars = tuple(named.pop(k) for k in ("o", "h", "l", "c"))
    v = named.pop("v", None)
    kb = to_b(named)
    return None if kb is None else (bars, dict(v=v, **kb))


def _b_as_a(args, kwargs):
    """Port B's call as port A's, or None (a call port B's signature refuses, or a ``B_ONLY`` reading)."""
    try:
        named = dict(B_SIG.bind(*args, **kwargs).arguments)
    except TypeError:
        return None
    bars = tuple(named.pop(k) for k in ("o", "h", "l", "c"))
    v = named.pop("v", None)
    ka = to_a(named)
    return None if ka is None else (bars, dict(v=v, **ka))


class Spy:
    """Wraps one port's ``pmax`` for the duration of one own test: each call that returns is also made in the other
    port, with the reading keywords mapped, and compared bit for bit; each call that raises ValueError or TypeError
    must raise the same in the other port. A call without a counterpart (``B_ONLY`` readings, a value outside the
    map) is passed through and counted."""

    def __init__(self, fn, other, mapping, a_first):
        self.compared = self.refused = self.skipped = 0

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            mapped = mapping(args, kwargs)
            try:
                out = fn(*args, **kwargs)
            except (ValueError, TypeError) as e:
                if mapped is not None:
                    with pytest.raises(type(e)):
                        other(*mapped[0], **mapped[1])
                    self.refused += 1
                raise
            if mapped is None:
                self.skipped += 1
                return out
            ref = other(*mapped[0], **mapped[1])
            assert_identical(*((out, ref) if a_first else (ref, out)), ("own-test call", kwargs))
            self.compared += 1
            return out
        self.wrapper = wrapper


def test_the_own_test_lists_are_complete():
    """Every test of port A's file is replayed, and every test of port B's file but the real-bar one; a new or renamed
    test is picked up by itself."""
    assert len(A_OWN) >= 320 and {p.values[0] for p in A_OWN} == {n for n in vars(TA) if n.startswith("test_")}
    assert len(B_OWN) >= 92 and {n for n in vars(TB) if n.startswith("test_")} - {p.values[0] for p in B_OWN} == \
        {"test_real_bars"}


# The own tests that make no call to compare: they call only the band function, the averages, the call sites or the
# tables, or only calls the signature refuses (port A's trap 15: a timeframe keyword). Measured at the reconciliation,
# when port A's 323 cases made 641 calls compared bit for bit and 36 refused alike, and port B's 92 made 954 compared,
# 26 refused alike and 10 with a ``B_ONLY`` reading (no counterpart).
_A_NO_CALL = {"test_defaults_and_readings_tables", "test_h1_bands_and_direction_table", "test_linreg_and_tsf_by_hand",
              "test_na_handling_in_the_bands", "test_the_cross_rule_and_its_ties",
              "test_ties_of_the_ratchet_and_of_the_flip_on_hand_values", "test_trap15_the_chart_timeframe_only",
              "test_var_by_hand", "test_wwma_by_hand", "test_zlema_lag_and_tma_lengths_for_every_length"}
_B_NO_CALL = {"test_call_sites_on_their_own", "test_every_reading_is_sharp", "test_h1_bands_and_direction_table",
              "test_invariant_assertion_fires", "test_ties_and_strictness"}


@pytest.mark.parametrize("name, params", A_OWN)
def test_port_a_own_tests_give_the_same_values_in_port_b(name, params, monkeypatch):
    """Port A's test ``name`` runs as written (its own assertions included), while each of its ``pmax`` calls is also
    made in port B and compared bit for bit."""
    spy = Spy(A.pmax, B.pmax, _a_as_b, True)
    monkeypatch.setattr(A, "pmax", spy.wrapper)
    getattr(TA, name)(**params)
    assert spy.compared or spy.refused or name in _A_NO_CALL, name


@pytest.mark.parametrize("name, params", B_OWN)
def test_port_b_own_tests_give_the_same_values_in_port_a(name, params, monkeypatch):
    """Port B's test ``name`` runs as written, while each of its ``pmax`` calls is also made in port A and compared
    bit for bit."""
    spy = Spy(B.pmax, A.pmax, _b_as_a, False)
    monkeypatch.setattr(B, "pmax", spy.wrapper)
    getattr(TB, name)(**params)
    assert spy.compared or spy.refused or name in _B_NO_CALL, name


# ───────────────────────────── 4. synthetic bars ─────────────────────────────

KINDS = ("walk", "grid", "int", "flat", "const", "gaps", "zero", "small", "huge", "dyadic", "btc")


def synthetic(rng, n, kind):
    """Random bars of one kind (module docstring, section 4); open = the previous close, wicks on 80% of the bars."""
    if kind == "walk":
        c = 1000 + np.cumsum(rng.normal(0, 1, n))
    elif kind == "grid":                                   # a 0.5 grid: ties of the averages and the bands
        c = np.round((1000 + np.cumsum(rng.normal(0, 1, n))) * 2) / 2
    elif kind == "int":
        c = np.round(100 + np.cumsum(rng.normal(0, 1, n)))
    elif kind == "flat":                                   # flat runs: zero true ranges, an ATR that can be 0
        c = 1000 + np.cumsum(rng.normal(0, 1, n) * (rng.random(n) < 0.2))
    elif kind == "const":
        c = np.full(n, 1234.5)
    elif kind == "gaps":
        c = 1000 + np.cumsum(rng.normal(0, 1, n) + (rng.random(n) < 0.05) * rng.normal(0, 30, n))
    elif kind == "zero":                                   # through 0, with exact zeros of both signs
        c = np.round(np.cumsum(rng.normal(0, 1, n)) * 4) / 4
        c[rng.random(n) < 0.1] = 0.0
        c[rng.random(n) < 0.1] = -0.0
    elif kind == "small":
        c = 1e-3 * (1 + 0.01 * np.cumsum(rng.normal(0, 1, n)))
    elif kind == "huge":
        c = 1e15 * (1 + 0.001 * np.cumsum(rng.normal(0, 1, n)))
    elif kind == "dyadic":                                 # every value exact: ties of the ratchet and the flip
        c = 64.0 + np.cumsum(rng.integers(-2, 3, n)) / 8.0
    else:                                                  # "btc"
        c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    o = np.concatenate((c[:1], c[:-1]))
    if kind == "const":
        return o.copy(), c.copy(), c.copy(), c.copy()
    scale = {"small": 1e-5, "huge": 1e12, "btc": 30.0}.get(kind, 1.0)
    h = np.maximum(o, c) + np.abs(rng.normal(0, 0.5, n)) * (rng.random(n) < 0.8) * scale
    lo = np.minimum(o, c) - np.abs(rng.normal(0, 0.5, n)) * (rng.random(n) < 0.8) * scale
    if kind in ("grid", "dyadic", "zero"):
        q = {"grid": 2.0, "dyadic": 8.0, "zero": 4.0}[kind]
        h, lo = np.ceil(h * q) / q, np.floor(lo * q) / q
    elif kind == "int":
        h, lo = np.ceil(h), np.floor(lo)
    return o, h, lo, c


def random_inputs(rng):
    """The script's inputs (L8-L14) and port A's readings, drawn at random: every source and average type, lengths
    1-30, periods 1-50, multipliers in [-5, 12] with 0, both ATR methods, the normalisation; each alternative reading
    with probability 0.12 (so several at once)."""
    kw = dict(src=str(rng.choice(A.SOURCES)) if rng.random() < 0.4 else "hl2",
              periods=int(rng.choice([1, 2, 3, 5, 10, 14, 20, 50])) if rng.random() < 0.6 else 10,
              multiplier=float(rng.choice([0.0, -1.0, 0.1, 0.5, 1.0, 2.5, 3.0, 10.0, rng.uniform(-5, 12)]))
              if rng.random() < 0.6 else 3.0,
              mav=str(rng.choice(A.MA_TYPES)),
              length=int(rng.choice([1, 2, 3, 4, 5, 9, 10, 11, 20, 30])) if rng.random() < 0.7 else 10,
              change_atr=bool(rng.random() < 0.7), normalize=bool(rng.random() < 0.2))
    if kw["mav"] == "TSF":
        kw["length"] = max(2, kw["length"])                # linreg over one value: refused by both (section 5)
    for k, v in ALTERNATIVES:
        if rng.random() < 0.12:
            kw[k] = v
    if kw.get("int_division") and kw["mav"] == "TMA" and kw["length"] == 1:
        kw["length"] = 2                                   # an inner SMA of length 0: refused by both
    return kw


@pytest.mark.parametrize("seed", range(8))
def test_random_bars_inputs_and_readings_bit_for_bit(seed):
    """150 random cases per seed (1,200 in all): every kind of bars, lengths 0-800, random inputs and readings."""
    rng = np.random.default_rng(4100 + seed)
    flips = ties = 0
    for case in range(150):
        kw = random_inputs(rng)
        kind = str(rng.choice(KINDS))
        n = int(rng.choice([0, 1, 2, 5, 9, 10, 11, 12, 20, 60, 300, 800]))
        o, h, lo, c = synthetic(rng, n, kind)
        if kw["normalize"] and (c == 0).any():
            c = np.where(c == 0, 0.25, c)
            h, lo = np.maximum(h, c), np.minimum(lo, c)
        ra, rb = both_ports((o, h, lo, c), **kw)
        assert_identical(ra, rb, (seed, case, kind, n, kw))
        flips += int((ra["flip"] != 0).sum())
        if n > 1:
            m = ra["mavg"][1:]
            ties += int(((m == ra["long_stop_prev"][1:]) | (m == ra["short_stop_prev"][1:])).sum())
    assert flips > 1000 and ties > 0, (flips, ties)


@pytest.mark.parametrize("seed", range(4))
def test_signed_zeros_bit_for_bit(seed):
    """5,000 short series per seed of prices drawn from {+-0.0, +-0.25, +-0.5, +-1, +-2}, multipliers +-0.0, +-0.5,
    +-1 and 3, every source and average type, both ATR methods, the normalisation and random readings: bands of
    -0.0 next to +0.0 occur, and the ports agree on every bit (section 2's rule)."""
    rng = np.random.default_rng(4200 + seed)
    vals = np.array([-0.0, 0.0, 0.0, -0.0, 0.25, -0.25, 0.5, -0.5, 1.0, -1.0, 2.0, -2.0])
    neg_zero = 0
    for case in range(5000):
        n = int(rng.integers(1, 25))
        pick = lambda: vals[rng.integers(0, len(vals), n)]                      # noqa: E731
        o, c, x, y = pick(), pick(), pick(), pick()
        h, lo = np.maximum(np.maximum(x, y), np.maximum(o, c)), np.minimum(np.minimum(x, y), np.minimum(o, c))
        if rng.random() < 0.3:
            k = int(rng.integers(0, n))
            h[:k] = lo[:k] = o[:k] = c[:k] = vals[int(rng.integers(0, 4))]
        kw = dict(src=str(rng.choice(A.SOURCES)), periods=int(rng.choice([1, 2, 3])),
                  length=int(rng.choice([1, 2, 3])), multiplier=float(rng.choice([0.0, -0.0, 1.0, -1.0, 0.5, -0.5,
                                                                                 3.0])),
                  mav=str(rng.choice(A.MA_TYPES)), change_atr=bool(rng.random() < 0.6),
                  normalize=bool(rng.random() < 0.3))
        if kw["mav"] == "TSF":
            kw["length"] = max(2, kw["length"])
        for k, v in ALTERNATIVES:
            if rng.random() < 0.1:
                kw[k] = v
        if kw.get("int_division") and kw["mav"] == "TMA" and kw["length"] == 1:
            kw["length"] = 2
        if kw["normalize"] and (c == 0).any():
            c = np.where(c == 0, 0.5, c)
            h, lo = np.maximum(h, c), np.minimum(lo, c)
        ra, rb = both_ports((o, h, lo, c), **kw)
        assert_identical(ra, rb, (seed, case, kw, o.tolist(), h.tolist(), lo.tolist(), c.tolist()))
        for k in ("long_stop", "short_stop"):
            neg_zero += int(np.sum((ra[k] == 0.0) & np.signbit(ra[k])))
    assert neg_zero > 100


def test_prices_near_the_largest_double_bit_for_bit():
    """Prices up to 1.7e308 in magnitude, every input kind: each case is refused by both ports (section 2's rule) or
    computed by both bit for bit, the bands of +-inf and na included."""
    rng = np.random.default_rng(4300)
    refused = computed = nonfinite = 0
    for case in range(1500):
        n = int(rng.integers(1, 40))
        mag = float(rng.choice([1e307, 5e307, 1e308, 1.7e308]))
        c = rng.uniform(-1, 1, n) * mag
        if rng.random() < 0.5:
            c = np.abs(c)
        o = np.concatenate((c[:1], c[:-1]))
        with np.errstate(over="ignore"):
            h = np.clip(np.maximum(o, c) + np.abs(rng.normal(0, 0.05, n)) * mag, -1.79e308, 1.79e308)
            lo = np.clip(np.minimum(o, c) - np.abs(rng.normal(0, 0.05, n)) * mag, -1.79e308, 1.79e308)
        kw = random_inputs(rng)
        kw["periods"], kw["length"] = int(rng.choice([1, 2, 3, 10])), max(2, int(rng.choice([1, 2, 3, 10])))
        if kw["normalize"] and (c == 0).any():
            continue
        kb = to_b(kw)
        with np.errstate(all="ignore"):
            try:
                ra = A.pmax(o, h, lo, c, **kw)
            except ValueError:
                with pytest.raises(ValueError):
                    B.pmax(o, h, lo, c, **kb)
                refused += 1
                continue
            rb = B.pmax(o, h, lo, c, **kb)
        assert_identical(ra, rb, (case, kw))
        computed += 1
        nonfinite += int(np.isinf(ra["pmax"]).any() or np.isnan(ra["pmax"][~np.isnan(ra["atr"])]).any())
    assert refused > 300 and computed > 300 and nonfinite > 50, (refused, computed, nonfinite)


@pytest.mark.parametrize("kw", [{}, dict(mav="SMA", length=2, periods=1, multiplier=1.0),
                                dict(mav="SMA", length=2, periods=1, multiplier=1.0, ratchet_strict=False),
                                dict(mav="SMA", length=2, periods=1, multiplier=1.0, flip_strict=False),
                                dict(mav="WMA", length=3, periods=2, multiplier=0.5, flip_band="current"),
                                dict(mav="TMA", length=5, periods=3, multiplier=2.0, prev_band="raw"),
                                dict(mav="EMA", length=1, periods=1, multiplier=0.0, dir0=-1)],
                         ids=lambda d: ",".join(f"{k}={v}" for k, v in d.items()) or "defaults")
def test_exact_ties_on_dyadic_bars(kw):
    """Bars on a 1/8 grid. With the SMA of 2 bars or the EMA of 1 bar, one-bar ATRs and multipliers 1 or 0, every
    value is exact, so the average lands exactly on longStopPrev or shortStopPrev (the ties of L77, L80 and L83) and
    hl2 exactly on the line; both ports agree under the strict and the relaxed readings, and with the other inputs
    (whose divisions by 3, 11 or 18 are inexact) on the same bars."""
    rng = np.random.default_rng(4400)
    exact = kw.get("mav") == "SMA" or kw.get("length") == 1
    ties = 0
    for _ in range(40):
        o, h, lo, c = synthetic(rng, 400, "dyadic")
        ra, rb = both_ports((o, h, lo, c), **kw)
        assert_identical(ra, rb, kw)
        m = ra["mavg"][1:]
        ties += int(((m == ra["long_stop_prev"][1:]) | (m == ra["short_stop_prev"][1:])).sum())
        ties += int(((h + lo) / 2 == ra["pmax"]).sum())
    assert ties > 0 or not exact, kw


def test_the_comparison_catches_every_misreading():
    """PREREG 5.6's sharpness check: a port that took any alternative reading (port A's 14, in either port) or any of
    port B's four misreadings would fail this file's comparison. Each one, in one port, against the other port at the
    script's readings, differs on at least one of: a random walk at the defaults, exact dyadic bars (SMA of 2, ATR of
    1, multiplier 1: the ties the strictness readings need), VAR and WWMA (the division and start readings), the
    normalisation and the SMA ATR."""
    walk = TA.random_bars(600, 7)
    dyadic = synthetic(np.random.default_rng(4400), 400, "dyadic")
    cands = [(walk, {}), (dyadic, dict(mav="SMA", length=2, periods=1, multiplier=1.0)), (walk, dict(mav="VAR")),
             (walk, dict(mav="WWMA")), (walk, dict(normalize=True)), (walk, dict(change_atr=False))]
    for k, v in ALTERNATIVES:
        assert any(identical(A.pmax(*bars, **base, **{k: v}), B.pmax(*bars, **to_b(base))) for bars, base in cands), \
            ("A", k, v)
        assert any(identical(A.pmax(*bars, **base), B.pmax(*bars, **to_b({**base, k: v}))) for bars, base in cands), \
            ("B", k, v)
    for k, (_, alt) in B_ONLY.items():
        assert any(identical(A.pmax(*bars, **base), B.pmax(*bars, **to_b(base), **{k: alt})) for bars, base in cands), \
            ("B", k, alt)


@pytest.mark.parametrize("kind", ["walk", "flat", "dyadic", "zero"])
def test_short_series_and_prefixes_bit_for_bit(kind):
    """Every length from 0 to 30 bars (the warm-up: the ATR's first value on bar 9, the first PMax bar 9, the first
    possible label on bar 10), at the defaults and with short inputs, and each prefix equal to the full run's start
    in both ports (truncation)."""
    rng = np.random.default_rng(4500)
    o, h, lo, c = synthetic(rng, 30, kind)
    for kw in ({}, dict(periods=1, length=1), dict(periods=2, length=3, mav="TSF"), dict(mav="ZLEMA", length=4,
               ema_seed="sma"), dict(change_atr=False, sma_tr0="hl"), dict(cross_na="ieee", dir0=-1)):
        full_a, full_b = both_ports((o, h, lo, c), **kw)
        for n in range(31):
            ra, rb = both_ports((o[:n], h[:n], lo[:n], c[:n]), **kw)
            assert_identical(ra, rb, (kind, kw, n))
            assert_identical(ra, {k: v[:n] for k, v in full_a.items()}, (kind, kw, n, "prefix"))


def test_volume_is_never_read_by_either_port():
    """No volume, NaN volume, zero volume, tick counts: the same bits in both ports (the script reads no volume)."""
    rng = np.random.default_rng(4600)
    o, h, lo, c = synthetic(rng, 500, "walk")
    base_a, base_b = both_ports((o, h, lo, c))
    assert_identical(base_a, base_b, "no volume")
    for v in (np.full(500, NAN), np.zeros(500), rng.integers(1, 5000, 500).astype(float), list(range(500))):
        ra, rb = both_ports((o, h, lo, c), v=v)
        assert_identical(ra, base_a, ("A", v[:3]))
        assert_identical(rb, base_b, ("B", v[:3]))


H1_MAVG = [100.0, 101.0, 99.5, 97.9, 99.0, 101.5]           # the spec's hand test H1 (ATR 1.0, multiplier 3)


def both_bands(mavg, atr, close=None, multiplier=3.0, normalize=False, **kw):
    """Port A's ``bands`` and port B's on the same inputs, port B's readings mapped (``close`` given to both)."""
    kb = to_b(kw)
    assert kb is not None, kw
    ra = A.bands(mavg, atr, multiplier, normalize, close, **kw)
    rb = B.bands(mavg, atr, close=close, multiplier=multiplier, normalize=normalize, **kb)
    return ra, rb


def test_h1_through_both_band_functions():
    """The spec's H1 table (section 9): the same bands, direction, line and labels in both ports' ``bands``, under the
    script's readings and each alternative of the band step (traps 1-5), with closes for the ``close_prev`` one."""
    m, a, close = np.array(H1_MAVG), np.ones(6), np.array(H1_MAVG) + 0.25
    ra, rb = both_bands(m, a, close)
    assert_identical(ra, rb, "H1", A.BAND_KEYS)
    assert ra["long_stop"].tolist() == [97.0, 98.0, 98.0, 94.9, 96.0, 98.5]
    assert ra["short_stop"].tolist() == [103.0, 103.0, 102.5, 100.9, 100.9, 104.5]
    assert ra["dir"].tolist() == [1, 1, 1, -1, -1, 1] and ra["pmax"].tolist() == [97.0, 98.0, 98.0, 100.9, 100.9, 98.5]
    assert ra["sell"].tolist() == [False] * 3 + [True, False, False] and ra["buy"].tolist() == [False] * 5 + [True]
    for k, v in ALTERNATIVES:
        if k in ("ema_seed", "atr_tr0", "sma_tr0", "int_division", "var_wwma_start"):
            continue                                       # not readings of the band step
        ra, rb = both_bands(m, a, close, **{k: v})
        assert_identical(ra, rb, ("H1", k, v), A.BAND_KEYS)


@pytest.mark.parametrize("seed", range(3))
def test_bands_with_na_anywhere_bit_for_bit(seed):
    """Both ``bands`` (outside the contract: the spec's H1 entry point) on averages and ATRs with na anywhere (gaps
    of one bar and of many), ties on a coarse grid, zero and negative multipliers, the normalisation and random band
    readings: Pine's na rules (a comparison with na is false, max / min of na are na, nz falls back to the raw band)
    in both."""
    rng = np.random.default_rng(4700 + seed)
    band_readings = [(k, v) for k, v in ALTERNATIVES if k in ("prev_band", "ratchet_test", "ratchet_strict",
                                                               "flip_band", "flip_strict", "dir0", "cross_na")]
    for case in range(150):
        n = int(rng.integers(1, 120))
        m = np.round(100 + np.cumsum(rng.normal(0, 1, n)) * 2) / 2
        a = np.round(np.abs(rng.normal(1, 0.5, n)) * 4) / 4
        for x in (m, a):
            x[rng.random(n) < rng.choice([0.0, 0.05, 0.3])] = NAN
            if rng.random() < 0.3:
                k = int(rng.integers(0, n))
                x[k:k + int(rng.integers(1, 20))] = NAN
        close = 100 + np.abs(rng.normal(0, 3, n)) + 0.5
        kw = {k: v for k, v in band_readings if rng.random() < 0.2}
        mult = float(rng.choice([3.0, 1.0, 0.0, -1.0, 0.5]))
        ra, rb = both_bands(m, a, close, mult, bool(rng.random() < 0.2), **kw)
        assert_identical(ra, rb, (seed, case, mult, kw), A.BAND_KEYS)


# ───────────────────────────── 5. the contract outside the values ─────────────────────────────

def test_keys_dtypes_signatures_and_defaults():
    """The same KEYS in the same order and the contract's dtypes in both ports; both take (o, h, l, c, v=None) and the
    script's inputs with the script's defaults (L8-L14); every reading of port A maps to one of port B's with the
    script's reading first, and port B's other readings are the ``B_ONLY`` misreadings, default first."""
    assert A.KEYS == B.KEYS and len(A.KEYS) == 16
    ra, rb = both_ports(TA.random_bars(50, 1))
    assert [ra[k].dtype for k in A.KEYS] == [rb[k].dtype for k in B.KEYS] == [np.dtype(DTYPES[k]) for k in A.KEYS]
    pa, pb = A_SIG.parameters, B_SIG.parameters
    assert list(pa)[:5] == list(pb)[:5] == ["o", "h", "l", "c", "v"] and pa["v"].default is pb["v"].default is None
    for k in INPUTS:
        assert pa[k].default == pb[k].default == A.DEFAULTS[k], k
    assert set(pa) == set(list(pa)[:5]) | set(INPUTS) | set(READING_MAP)
    assert set(pb) == set(list(pb)[:5]) | set(INPUTS) | {name for name, _ in READING_MAP.values()} | set(B_ONLY)
    for k, (name, values) in READING_MAP.items():
        assert pa[k].default == A.READINGS[k] == next(iter(values)), k
        assert pb[name].default == B.READINGS[name][0] == values[A.READINGS[k]], k
        assert set(values) == set(A.CHOICES.get(k, (True, False))), k
        assert set(values.values()) == set(B.READINGS[name]), k
    for name, values in B_ONLY.items():
        assert pb[name].default == B.READINGS[name][0] == values[0] and set(values) == set(B.READINGS[name]), name
    assert set(A.SOURCES) == set(B.SOURCES) and A.MA_TYPES == B.MA_TYPES


def test_the_inputs_both_refuse():
    """Bars of unequal lengths, 2-D bars, a price that is na or infinite, a volume of another length, inputs outside
    their types or ranges, an unknown reading value, TSF over one bar, TMA with an inner length of 0, a zero close
    with ``normalize``, display inputs and unknown keywords: ValueError (TypeError for keywords) in both."""
    o, h, lo, c = TA.random_bars(80, 2)
    bars = [o, h, lo, c]
    cases = [([o, h, lo, c[:-1]], {}), ([np.vstack([x, x]) for x in bars], {}), (bars, dict(v=np.ones(79))),
             (bars, dict(v=np.ones((80, 1))))]
    for k in range(4):
        for bad in (NAN, math.inf, -math.inf):
            bb = [x.copy() for x in bars]
            bb[k][40] = bad
            cases.append((bb, {}))
    for kw in ({"src": "hlcc4"}, {"src": "HL2"}, {"mav": "HMA"}, {"mav": "ema"}, {"periods": 0}, {"periods": 2.5},
               {"periods": True}, {"periods": "10"}, {"length": 0}, {"length": 1.5}, {"length": -3},
               {"multiplier": math.nan}, {"multiplier": math.inf}, {"multiplier": "3"}, {"multiplier": True},
               {"change_atr": 1}, {"normalize": "no"}, {"mav": "TSF", "length": 1},
               {"mav": "TMA", "length": 1, "int_division": True}):
        cases.append((bars, kw))
    for k, (name, values) in READING_MAP.items():
        cases.append((bars, {k: "nonsense"}))
    zero = c.copy()
    zero[11] = 0.0
    cases.append(([o, np.maximum(h, 0.0), np.minimum(lo, 0.0), zero], dict(normalize=True)))
    for args, kw in cases:
        kb = to_b(kw)
        if kb is None:                                      # an unknown reading value: refused under both names
            name = READING_MAP[next(iter(kw))][0]
            kb = {name: "nonsense"}
        with pytest.raises(ValueError):
            A.pmax(*args, **kw)
        with pytest.raises(ValueError):
            B.pmax(*args, **kb)
    for kw in (dict(showsupport=True), dict(highlighting=False), dict(precision=2)):
        with pytest.raises(TypeError):
            A.pmax(*bars, **kw)
    with pytest.raises(TypeError):
        B.pmax(*bars, showsupport=True)
    # inside the ranges: a zero close without normalize, integral floats and numpy integers for the lengths
    ra, rb = both_ports([o, np.maximum(h, 0.0), np.minimum(lo, 0.0), zero])
    assert_identical(ra, rb, "zero close")
    ra, rb = both_ports(bars, periods=10.0, length=np.int64(10), multiplier=3)
    assert_identical(ra, rb, "integral float, numpy integer, integer multiplier")
    assert_identical(ra, A.pmax(*bars), "the same as the defaults")


def test_inputs_left_alone_and_the_documented_differences():
    """Neither port modifies its inputs. Outside the values, two differences remain, both by design: port A also
    takes the script's inputs by position (``pmax(o, h, l, c, v, src, periods, ...)``), port B only by keyword
    (TypeError); port B converts ``v`` to floats to check its shape, so it refuses a non-numeric one that port A, which
    only checks the shape, accepts. Neither changes a value: ``v`` is never read."""
    bars = TA.random_bars(120, 3)
    keep = [x.copy() for x in bars]
    v = np.arange(120.0)
    both_ports(bars, v=v, mav="VAR", normalize=True, ratchet_test="close_prev")
    assert all(np.array_equal(x, y) for x, y in zip(bars, keep)) and np.array_equal(v, np.arange(120.0))
    assert not identical(A.pmax(*bars, None, "hl2", 10, 3.0, "EMA", 10), A.pmax(*bars))
    with pytest.raises(TypeError):
        B.pmax(*bars, None, "hl2")
    words = np.array(["x"] * 120)
    assert not identical(A.pmax(*bars, words), A.pmax(*bars))
    with pytest.raises(ValueError):
        B.pmax(*bars, v=words)
