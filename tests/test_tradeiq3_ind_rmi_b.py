"""
Port B (the oracle) of TZack88's RMI Trend Sniper, ``tests/tradeiq3_oracle_rmi.py`` (TradeIQ study 4; the
specification is ``backtest_results/tradeiq_supertrend/survey/spec_rmi.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone, short
   series, and the oracle's imports (the standard library and numpy only).
1. Pine's built-ins equal study 1's verified helpers bit for bit (spec section 3): ``rsi`` is ``tradeiq_ind.rsi``,
   ``up`` / ``down`` its two RMAs, ``e`` is ``tradeiq_ind.ema`` (both seeds), ``ATR30`` is ``tradeiq_ind.atr``, and
   the three sums are ``tradeiq_ind.math_sum``. The MFI, new in the house, equals a vectorised ``pine_mfi`` bit for
   bit and an exact rational one to rounding. The call sites also work on their own, and ``math.min`` /
   ``math.max`` order -0.0 below +0.0 (the reconciliation's one fix in port B, ``test_tradeiq3_ind_rmi.py``).
2. The spec's seven hand tests (section 10), on bars built by hand, with the arithmetic stated.
3. One test per trap of the spec's section 9 (16 rows), named after it. Where a wrong reading is easy to write, the
   reading's keyword is shown to give another value.
4. The invariants, a vectorised formulation of every key (equal bit for bit, also with other inputs), and the
   sharpness check of the spec's section 10: each deliberate break changes the outputs, the EMA seed only early.
5. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed or changed.
6. The line the tests read, ``osc`` (PREREG 6.3's RMI-R rows: the RSI alone in place of the average), on synthetic
   bars only. The keyword and its refusals. The vectorised formulation with the RSI as the line (the key ``rsi_mfi``)
   in the four operands (L31-L33, L36), bit for bit, also with other inputs. Everything outside the signal chain
   unchanged, the MFI included, and neither the line nor a signal key reading the volume. Hand-checked cases where
   the RSI and the average part: a cross of the RSI alone, the volume moving the average, the SELL level, no volume at
   all. The RSI exactly at 66.0 and at 30.0, and an EMA that stops. The warm-up (under the first-value seed the line
   starts on bar 1). Short series and truncation. Every reading composed with it. For each of the four operands, a
   case that a port reading the average there fails.
7. Real bars (skipped when the tick store is absent), through study 4's shim: ``tradeiq3_market.load3(symbol,
   end="2026-11-13")`` and ``Context3(mk).bars(tf)``, gold and BTC at 1H / 4H / 1D and the claim markets EURUSDm,
   GBPUSDm, USDJPYm and USTECm at 4H (PREREG 5.6, 6.11), with the volumes ``Context3`` serves: every market's tick
   volume, and BTC's Binance volume of the klines ``load3`` sets (PREREG 2.3; BTC's tick volume is the sensitivity of
   the spec's section 7). Both lines (``osc``). Nothing at or after 2026-11-13 00:00 UTC is loaded. Indicator values
   only; every check reports pass or fail and nothing else (PREREG 3.4; 11, item 9). One market's M1 bars are in
   memory at a time.

Port A (``backtesting/research/tradeiq3_ind_rmi.py``) is not imported, and its code was not read (only its docstring's
contract, to confirm the KEYS names and dtypes); the two are compared later, in ``tests/test_tradeiq3_ind_rmi.py``.
Section 6 was written with port A and its tests unopened.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_rmi_b.py
"""

from __future__ import annotations

import ast
import inspect
import math
import os
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_rmi as O  # noqa: E402

nan = math.nan
BOOLS = ("p_mom", "n_mom", "positive", "negative", "BUY", "SELL")
FLOATS = tuple(k for k in O.KEYS if k not in BOOLS)
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]] + [("momentum", 4)]
# the first bar with a value, default inputs (spec section 4 and hand test 7)
FIRST = dict(dc=1, up=14, down=14, rsi=14, tp=0, upper=13, lower=13, mf=13, rsi_mfi=14, e=0, de=1,
             ATR30=29, m=29, Band=49, S=19, weight=19, num=38, tw=38, rwma=38)


# ───────────────────────────── helpers ─────────────────────────────

def walk(n, seed, p0=1500.0, vol=2.0, vmax=1000):
    """A random walk with wicks and random integer volumes (gold-like for p0 = 1500, BTC-like for p0 = 30000 and
    vol = 100)."""
    rng = np.random.default_rng(seed)
    c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    o = np.r_[p0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    v = rng.integers(1, vmax, n).astype(np.float64)
    return o, h, l, c, v


def from_close(c, w=1.0, v=100.0):
    """Bars from closes: open = the previous close (the first bar opens at its close), high / low = close +- w, so
    hlc3 is the close exactly on integer closes. A constant volume unless an array is given."""
    c = np.asarray(c, np.float64)
    vv = np.full(c.size, float(v)) if np.isscalar(v) else np.asarray(v, np.float64)
    return np.r_[c[0], c[:-1]], c + w, c - w, c.copy(), vv


def same(a, b) -> bool:
    """Equal dtypes and shapes, and equal values (NaN equal to NaN; +0.0 equal to -0.0)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def bits(a, b) -> bool:
    """Equal bit for bit, the sign of zero included (NaN where NaN)."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape or not np.array_equal(np.isnan(a), np.isnan(b)):
        return False
    ok = ~np.isnan(a)
    return bool(np.array_equal(a[ok].view(np.int64), b[ok].view(np.int64)))


def changed(r1, r2):
    return [k for k in O.KEYS if not same(r1[k], r2[k])]


def first_value(x) -> int:
    f = np.flatnonzero(~np.isnan(x))
    return int(f[0]) if f.size else -1


def np_mfi(tp, v, n=14):
    """``pine_mfi`` vectorised: the change of tp (na on bar 0, so both terms there), the two terms, the house
    ``math_sum`` (the oracle's order), IEEE division."""
    dtp = I.change(tp)
    with np.errstate(invalid="ignore"):
        up_t = v * np.where(dtp <= 0.0, 0.0, tp)
        lo_t = v * np.where(dtp >= 0.0, 0.0, tp)
    upper, lower = I.math_sum(up_t, n), I.math_sum(lo_t, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        mf = 100.0 - (100.0 / (1.0 + upper / lower))
    return upper, lower, mf


def np_rmi(o, h, l, c, v, length=14, pmom=66, nmom=30, osc="rsi_mfi"):
    """A vectorised formulation of every key: study 1's helpers for the RSI, the EMA, the ATR, the history and the
    sums, ``np_mfi``, numpy for the rest and a plain loop for the state. The arithmetic order is the oracle's, so the
    two agree bit for bit. (``math_sum`` refuses an na inside a series: no window may have a zero range sum.)
    ``osc="rsi"``: the house RSI in place of the average as the line ``rsi_mfi``, and so in the two conditions;
    nothing else changed."""
    o, h, l, c, v = (np.asarray(x, np.float64) for x in (o, h, l, c, v))
    n = c.size
    dc = I.change(c)
    with np.errstate(invalid="ignore"):
        up = I.rma(np.maximum(dc, 0.0), length)
        down = I.rma(np.maximum(-dc, 0.0), length)
    rsi = I.rsi(c, length)
    tp = (h + l + c) / 3
    upper, lower, mf = np_mfi(tp, v, length)
    rsi_mfi = rsi.copy() if osc == "rsi" else (rsi + mf) / 2         # the line x (L25; RMI-R: the RSI alone)
    e = I.ema(c, 5)
    de = I.change(e)
    x = rsi_mfi                                                      # the line L31-L33 and L36 read
    rm1 = I.hist(x, 1)
    with np.errstate(invalid="ignore"):
        p_mom = (rm1 < pmom) & (x > pmom) & (x > nmom) & (de > 0)
        n_mom = (x < nmom) & (de < 0)
    side = np.zeros(n, np.int8)
    s = 0
    for t in range(n):
        if p_mom[t]:
            s = 1
        if n_mom[t]:
            s = -1
        side[t] = s
    positive, negative = side == 1, side == -1
    was = np.r_[0, side[:-1]]
    later = np.arange(n) > 0
    atr = I.atr(h, l, c, 30)
    m = np.minimum(atr * 0.3, c * (0.3 / 100))
    band = I.hist(m, 20) / 2 * 8
    rng = h - l
    S = I.math_sum(rng, 20)
    with np.errstate(divide="ignore", invalid="ignore"):
        weight = rng / S
        num = I.math_sum(c * weight, 20)
        tw = I.math_sum(weight, 20)
        rwma = num / tw
        line = np.where(positive, rwma - band, np.where(negative, rwma + band, np.nan))
    return dict(dc=dc, up=up, down=down, rsi=rsi, tp=tp, upper=upper, lower=lower, mf=mf, rsi_mfi=rsi_mfi, e=e,
                de=de, p_mom=p_mom, n_mom=n_mom, positive=positive, negative=negative,
                BUY=positive & (was != 1) & later, SELL=negative & (was != -1) & later, ATR30=atr, m=m, Band=band,
                S=S, weight=weight, num=num, tw=tw, rwma=rwma, RWMA=line, max=line + band, min=line - band)


def check_invariants(r, start="none"):
    """The state machine of L40-L46 and L90-L101, and the line of L70 / L81-L82, on any bars and inputs (``start``:
    the reading ``start_state`` the output was computed with)."""
    pos, neg, buy, sell = r["positive"], r["negative"], r["BUY"], r["SELL"]
    assert not np.any(r["p_mom"] & r["n_mom"])                       # p_mom needs > nmom, n_mom < nmom
    assert not np.any(pos & neg) and not np.any(buy & sell)
    ev = O.events(r)
    t0 = ev[0][0] if ev else pos.size
    if start == "none":                                              # before the first event neither state
        assert not pos[:t0].any() and not neg[:t0].any()
    else:                                                            # before it, the starting side
        assert np.all(r[start][:t0]) and not r["negative" if start == "positive" else "positive"][:t0].any()
    if ev:
        assert np.all(pos[t0:] ^ neg[t0:])                           # after it, exactly one
        sides = [s for _, s in ev]
        assert all(a != b for a, b in zip(sides, sides[1:]))         # BUY and SELL alternate
    assert not buy[:1].any() and not sell[:1].any()
    assert np.array_equal(buy[1:], pos[1:] & ~pos[:-1]) and np.array_equal(sell[1:], neg[1:] & ~neg[:-1])
    # the state changes only on an event bar, and an event sets its side
    assert np.all(pos[r["p_mom"]]) and np.all(neg[r["n_mom"]])
    moved = np.r_[False, (pos[1:] != pos[:-1]) | (neg[1:] != neg[:-1])]
    assert np.all(r["p_mom"][moved] | r["n_mom"][moved])
    with np.errstate(invalid="ignore"):
        want = np.where(pos, r["rwma"] - r["Band"], np.where(neg, r["rwma"] + r["Band"], np.nan))
    assert same(r["RWMA"], want)
    assert same(r["max"], r["RWMA"] + r["Band"]) and same(r["min"], r["RWMA"] - r["Band"])


# ───────────────────────────── hand-built bars ─────────────────────────────

def hand1(close_15=1000.0):
    """Hand test 1: rsi = 36 and mf = 96 exactly on bar 14, so rsi_mfi[14] = 66.0 exactly.

    Closes 1000 (bars 0-1), 776 (bars 2-9: a loss of 224 on bar 2), 902 (bars 10-14: a gain of 126 on bar 10), then
    ``close_15`` (bars 15-19). High / low = close +- 1, so tp = close. Volume 1000, but 451 on bar 2 and 9312 on bar
    10, the only bars of 1-14 whose tp moves:
      up[14]   = SMA of the gains of bars 1-14 = 126 / 14 = 9 exactly; down[14] = 224 / 14 = 16 exactly
      rsi[14]  = 100 - 100 / (1 + 9 / 16) = 100 - 100 / 1.5625 = 100 - 64 = 36 exactly
      upper[14] = 9312 x 902 = 8,399,424; lower[14] = 451 x 776 = 349,976 = upper / 24
      mf[14]   = 100 - 100 / (1 + 24) = 96 exactly;  rsi_mfi[14] = (36 + 96) / 2 = 66.0 exactly
    """
    c = np.r_[1000.0, 1000.0, np.full(8, 776.0), np.full(5, 902.0), np.full(5, close_15)]
    v = np.full(c.size, 1000.0)
    v[2], v[10] = 451.0, 9312.0
    return from_close(c, 1.0, v)


def hand2():
    """Hand test 2: closes 1100 - 5 t on bars 0-18, then 1100 (bar 19) and 1000 (bar 20); high / low = close +- 1,
    volume 100. No close ever rises before bar 19, so up = 0 and rsi = 0 from bar 14; every tp of bars 1-18 falls, so
    upper = 0 and mf = 0 from bar 14: rsi_mfi = 0 < 30 on bars 14-18, with a falling EMA."""
    return from_close(np.r_[1100.0 - 5.0 * np.arange(19), [1100.0, 1000.0]])


def hand3():
    """Hand test 3: 60 flat bars at 1000 (high 1001, low 999), then 995, 990 .. 950 (bars 60-69) and 950 to bar 79.
    While flat, both RSI averages are 0 (rsi = 100) and no tp moves (upper = lower = 0, so mf = 0 / 0 = na): no event
    can happen. Bar 60 is the first loss: rsi = 0 (up = 0), mf = 0 (lower > 0 = upper), de < 0: a SELL."""
    return from_close(np.r_[np.full(60, 1000.0), 1000.0 - 5.0 * np.arange(1, 11), np.full(10, 950.0)])


def hand5():
    """Hand test 5: closes 1000 + t; ranges alternate 1 and 3 on bars 0-59 and are 3 from bar 60 (high / low = close
    +- range / 2, exact). Volume 1."""
    n = 100
    rr = np.where(np.arange(n) % 2 == 0, 1.0, 3.0)
    rr[60:] = 3.0
    c = 1000.0 + np.arange(n, dtype=np.float64)
    return c.copy(), c + rr / 2, c - rr / 2, c, np.ones(n), rr


def hand6_flat(tick_21=False):
    """Hand test 6, the BUY side: every close is 1024, a power of two, so the EMA is exactly 1024 and de is exactly 0
    from bar 1; both RSI averages are 0, so rsi = 100 (L23: down = 0). The lows fall by 1 a bar on bars 1-20 (tp
    falls, volume 1) and return to 1023 on bar 21 with a volume of 1000 (tp rises): rsi_mfi = (100 + 0) / 2 = 50 on
    bars 14-20 and about 99.4 on bar 21. ``tick_21``: the close of bar 21 is 1025 (high 1026), so de > 0 there."""
    n = 30
    c = np.full(n, 1024.0)
    h = np.full(n, 1025.0)
    l = 1023.0 - np.minimum(np.arange(n), 20).astype(np.float64)
    l[21:] = 1023.0
    v = np.ones(n)
    v[21] = 1000.0
    if tick_21:
        c[21], h[21] = 1025.0, 1026.0
    return c.copy(), h, l, c, v


def hand6_stuck():
    """Hand test 6, the SELL side: closes 2048 (bars 0-19), then 1024; lows fall by 0.5 a bar from bar 20 (tp falls,
    volume 10). From bar 20 rsi = 0 (no gain ever) and mf = 0, so rsi_mfi = 0 < 30 on every bar. The EMA falls toward
    1024 and stops at the double 1024.0000000000005, where alpha x 1024 + (1 - alpha) x e rounds back to e: from then
    on de is exactly 0 while the close is 1024."""
    n = 200
    c = np.r_[np.full(20, 2048.0), np.full(n - 20, 1024.0)]
    l = c - 1.0 - np.r_[np.zeros(20), 0.5 * np.arange(1, n - 19)]
    return np.r_[c[0], c[:-1]], c + 1.0, l, c, np.full(n, 10.0)


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_signature_keys_dtypes():
    sig = inspect.signature(O.rmi)
    assert list(sig.parameters) == ["o", "h", "l", "c", "v", "length", "pmom", "nmom", "osc", "momentum", "loss",
                                    "rma_seed", "rsi_guard", "div0", "buy_prev", "sell_test", "ema_seed",
                                    "lazy_and", "range_mean", "band_delay", "start_state"]
    defaults = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    assert defaults == dict(v=None, length=14, pmom=66, nmom=30, osc="rsi_mfi", momentum=1, loss="neg_min",
                            rma_seed="sma", rsi_guard="script", div0="ieee", buy_prev="lt", sell_test="level",
                            ema_seed="first", lazy_and=False, range_mean="own_sum", band_delay="min",
                            start_state="none")
    for k, vals in O.READINGS.items():                             # every reading's default is the script's
        assert defaults[k] == vals[0] and type(defaults[k]) is type(vals[0]), k
    assert defaults["osc"] == O.OSCS[0] and "osc" not in O.READINGS   # an input of the study's rows (section 6)
    assert all(sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY for k in list(sig.parameters)[5:])
    assert len(O.KEYS) == len(set(O.KEYS)) == 28
    r = O.rmi(*walk(300, 1))
    assert tuple(r) == O.KEYS
    for k in FLOATS:
        assert r[k].dtype == np.float64 and r[k].shape == (300,), k
    for k in BOOLS:
        assert r[k].dtype == np.bool_ and r[k].shape == (300,), k
    t = O.rmi_trace(*walk(300, 1))
    assert tuple(t) == O.KEYS + O.EXTRA_KEYS and all(same(t[k], r[k]) for k in O.KEYS)


def test_inputs_refused_and_left_alone():
    o, h, l, c, v = walk(120, 3)
    keep = [x.copy() for x in (o, h, l, c, v)]
    O.rmi(o, h, l, c, v)
    assert all(bits(a, b) for a, b in zip(keep, (o, h, l, c, v)))
    with pytest.raises(ValueError):
        O.rmi(o, h, l, c)                                          # the script reads volume
    for bad in (o, h, l, c, v):
        x = bad.copy()
        x[50] = nan
        args = [x if y is bad else y for y in (o, h, l, c, v)]
        with pytest.raises(ValueError):
            O.rmi(*args)
    with pytest.raises(ValueError):
        O.rmi(o, h, l, c, v[:-1])
    with pytest.raises(ValueError):
        O.rmi(o, h, l, c[:-1], v)
    with pytest.raises(ValueError):
        O.rmi(o.reshape(10, 12), h, l, c, v)
    for kw in (dict(length=0), dict(length=2.5), dict(length=True), dict(momentum=0), dict(pmom=True),
               dict(nmom="30"), dict(pmom=nan), dict(loss="max"), dict(lazy_and=1), dict(lazy_and="True"),
               dict(band_delay="atr"), dict(start_state=None), dict(ema_seed="SMA")):
        with pytest.raises(ValueError):
            O.rmi(o, h, l, c, v, **kw)
    with pytest.raises(TypeError):
        O.rmi(o, h, l, c, v, filleshow=True)                       # display inputs are not accepted
    with pytest.raises(TypeError):
        O.rmi_trace(o, h, l, c, v, filleshow=True)
    assert O.rmi(o, h, l, c, v, length=14.0)["rsi"].tobytes() == O.rmi(o, h, l, c, v)["rsi"].tobytes()


def test_short_series():
    for n in (0, 1, 2, 13, 14, 15, 30, 50):
        o, h, l, c, v = walk(60, 4)
        r = O.rmi(o[:n], h[:n], l[:n], c[:n], v[:n])
        assert tuple(r) == O.KEYS and all(len(x) == n for x in r.values()), n
        full = O.rmi(o, h, l, c, v)
        assert all(same(r[k], full[k][:n]) for k in O.KEYS), n


def test_oracle_imports_only_stdlib_and_numpy():
    """Independence: the oracle imports nothing from the repository (no port A, no house helper)."""
    tree = ast.parse(Path(O.__file__).read_text(encoding="utf-8"))
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    assert mods <= {"__future__", "math", "typing", "numpy"}, mods


# ───────────────────────────── 1. the built-ins against the house helpers ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(5, 1500.0, 2.0), (6, 30000.0, 100.0), (7, 50.0, 0.3)])
def test_builtins_equal_house_helpers(seed, p0, vol):
    o, h, l, c, v = walk(1500, seed, p0, vol)
    r = O.rmi(o, h, l, c, v)
    assert same(r["dc"], I.change(c))
    with np.errstate(invalid="ignore"):
        assert same(r["up"], I.rma(np.maximum(I.change(c), 0.0), 14))
        assert same(r["down"], I.rma(np.maximum(-I.change(c), 0.0), 14))
    assert same(r["rsi"], I.rsi(c, 14))                              # spec step 3: exactly the house RSI
    assert same(r["e"], I.ema(c, 5)) and same(r["de"], I.change(I.ema(c, 5)))
    assert same(O.rmi(o, h, l, c, v, ema_seed="sma")["e"], I.ema(c, 5, seed="sma"))
    assert same(r["ATR30"], I.atr(h, l, c, 30))
    assert same(r["S"], I.math_sum(h - l, 20))
    assert same(r["num"], I.math_sum(c * r["weight"], 20)) and same(r["tw"], I.math_sum(r["weight"], 20))
    assert same(r["tp"], (h + l + c) / 3)
    for length in (1, 2, 5, 30):
        assert same(O.rmi(o, h, l, c, v, length=length)["rsi"], I.rsi(c, length)), length


@pytest.mark.parametrize("seed, p0, vol", [(8, 1500.0, 2.0), (9, 30000.0, 100.0)])
def test_mfi_equals_vectorised_pine_mfi(seed, p0, vol):
    o, h, l, c, v = walk(1200, seed, p0, vol)
    v[3::7] = 0.0                                                    # hours without a Binance kline add nothing
    for length in (14, 1, 3, 50):
        r = O.rmi(o, h, l, c, v, length=length)
        upper, lower, mf = np_mfi((h + l + c) / 3, v, length)
        assert same(r["upper"], upper) and same(r["lower"], lower) and same(r["mf"], mf), length
        assert first_value(r["mf"]) == length - 1
    # with length 1 a bar without volume has upper = lower = 0: mf is 0 / 0 = na there
    r1 = O.rmi(o, h, l, c, v, length=1)
    assert np.all(np.isnan(r1["mf"][3::7])) and np.all(np.isnan(r1["rsi_mfi"][3::7]))


def test_mfi_exact_rational():
    """On small integer bars the MFI equals the exact rational value of ``pine_mfi`` (from the doubles of tp) to
    rounding, and the sums are exact."""
    rng = np.random.default_rng(10)
    n = 80
    c = 100.0 + np.cumsum(rng.integers(-3, 4, n)).astype(np.float64)
    h = c + rng.integers(0, 3, n)
    l = c - rng.integers(0, 3, n)
    v = rng.integers(0, 50, n).astype(np.float64)
    r = O.rmi(c, h, l, c, v, length=5)
    tp = [Fraction(float(x)) for x in r["tp"]]
    for t in range(4, n):
        up = sum(Fraction(v[k]) * tp[k] for k in range(t - 4, t + 1) if k == 0 or tp[k] > tp[k - 1])
        lo = sum(Fraction(v[k]) * tp[k] for k in range(t - 4, t + 1) if k == 0 or tp[k] < tp[k - 1])
        assert r["upper"][t] == pytest.approx(float(up), rel=1e-15, abs=0) and \
            r["lower"][t] == pytest.approx(float(lo), rel=1e-15, abs=0), t
        if lo == 0 and up == 0:
            assert math.isnan(r["mf"][t])
        elif lo == 0:
            assert r["mf"][t] == 100.0
        else:
            assert r["mf"][t] == pytest.approx(float(100 - Fraction(100) / (1 + up / lo)), rel=1e-12, abs=1e-12), t


def test_math_min_and_max_of_two_zeros():
    """``math.min`` / ``math.max`` (``pmin`` / ``pmax``) order -0.0 below +0.0, as IEEE 754-2019's minimum / maximum
    (and numpy's ``minimum`` / ``maximum``): min of two zeros is -0.0 unless both are +0.0, max +0.0 unless both are
    -0.0; na with an na. The reconciliation found the earlier rule (the first operand on a tie) on a constant market
    at -0.0, where L52's min(0.3 x ATR30, 0.003 x close) is min(+0.0, -0.0): m and Band are -0.0 now, as numpy gives."""
    for a in (0.0, -0.0):
        for b in (0.0, -0.0):
            assert np.signbit(O.pmin(a, b)) == np.signbit(np.minimum(a, b)) == (np.signbit(a) or np.signbit(b))
            assert np.signbit(O.pmax(a, b)) == np.signbit(np.maximum(a, b)) == (np.signbit(a) and np.signbit(b))
    assert math.isnan(O.pmin(nan, 0.0)) and math.isnan(O.pmax(1.0, nan)) and O.pmin(1.0, 2.0) == 1.0
    assert O.pmax(-1.0, -2.0) == -1.0 and O.pmin(math.inf, 3.0) == 3.0 and O.pmax(-math.inf, 3.0) == 3.0
    x = np.full(60, -0.0)
    r = O.rmi(x, x, x, x, np.ones(60))
    assert np.all(r["ATR30"][29:] == 0.0) and not np.signbit(r["ATR30"][29:]).any()
    assert np.signbit(r["m"][29:]).all() and np.signbit(r["Band"][49:]).all()


def test_call_sites_on_their_own():
    ch = O.Change(1)
    assert [ch(x) for x in (3.0, 5.0, 4.0)][1:] == [2.0, -1.0] and math.isnan(O.Change(1)(3.0))
    ch2 = O.Change(2)
    got = [ch2(x) for x in (1.0, 2.0, 4.0, 8.0)]
    assert all(math.isnan(g) for g in got[:2]) and got[2:] == [3.0, 6.0]
    s = O.Sum(3)
    got = [s(x) for x in (1.0, 2.0, 4.0, 8.0, nan, 1.0, 1.0, 1.0)]
    assert all(math.isnan(g) for g in got[:2]) and got[2:4] == [7.0, 14.0]
    assert all(math.isnan(g) for g in got[4:7]) and got[7] == 3.0           # an na stays 3 bars in the window
    sm = O.Sma(4)
    got = [sm(x) for x in (4.0, 8.0, 12.0, 16.0, 20.0)]
    assert got[3:] == [10.0, 14.0]                                           # 16/4 + 12/4 + 8/4 + 4/4
    rm = O.Rma(4)
    got = [rm(x) for x in (nan, 4.0, 8.0, 12.0, 16.0, 20.0)]
    assert all(math.isnan(g) for g in got[:4]) and got[4] == 10.0           # the SMA of bars 1-4
    assert got[5] == 0.25 * 20.0 + 0.75 * 10.0 == 12.5
    first = O.Rma(4, "first")
    got = [first(x) for x in (nan, 4.0, 8.0)]
    assert math.isnan(got[0]) and got[1:] == [4.0, 0.25 * 8.0 + 0.75 * 4.0]
    em = O.Ema(3)                                                            # alpha = 2 / 4 = 0.5
    assert [em(x) for x in (8.0, 4.0, 2.0)] == [8.0, 6.0, 4.0]
    es = O.Ema(3, "sma")
    got = [es(x) for x in (8.0, 4.0, 3.0, 1.0)]
    assert all(math.isnan(g) for g in got[:2])
    assert got[2] == ((0.0 + 3.0 / 3) + 4.0 / 3) + 8.0 / 3 == 5.0          # pine_sma: the newest first
    assert got[3] == 0.5 * 1.0 + 0.5 * 5.0 == 3.0
    at = O.Atr(2)
    h1 = c1 = nan
    got = []
    for hh, ll, cc in ((107.0, 93.0, 100.0), (112.0, 109.0, 111.0), (101.0, 99.0, 100.0)):
        got.append((at(hh, ll, h1, c1), at.tr))
        h1, c1 = hh, cc
    # TR: 14 (bar 0: high - low), max(3, 12, 9) = 12, max(2, 10, 12) = 12; ATR(2): na, (12 + 14) / 2, 0.5 12 + 0.5 13
    assert [g[1] for g in got] == [14.0, 12.0, 12.0]
    assert math.isnan(got[0][0]) and got[1][0] == 13.0 and got[2][0] == 12.5
    mf = O.Mfi(2)
    vals = [mf(tp, vol) for tp, vol in ((10.0, 1.0), (12.0, 2.0), (12.0, 3.0), (9.0, 4.0))]
    # terms: bar 0 both 10; bar 1 up 24; bar 2 none (no change); bar 3 down 36
    assert math.isnan(vals[0]) and vals[1] == 100.0 - 100.0 / (1.0 + 34.0 / 10.0)
    assert vals[2] == 100.0 and (mf.upper, mf.lower) == (0.0, 36.0) and vals[3] == 0.0


# ───────────────────────────── 2. the spec's hand tests (section 10) ─────────────────────────────

def test_hand_1_previous_exactly_66_is_no_buy():
    """rsi_mfi[14] = 66.0 exactly; on bar 15 rsi_mfi = 73.6 > 66 with a rising EMA. L31's test of the previous rsi_mfi
    against pmom is strict: no BUY. ``buy_prev="le"`` (``ta.crossover``'s <=) would BUY on bar 15."""
    o, h, l, c, v = hand1()
    r = O.rmi(o, h, l, c, v)
    assert r["dc"][2] == -224.0 and r["dc"][10] == 126.0 and r["dc"][15] == 98.0
    assert np.count_nonzero(r["dc"][1:]) == 3
    assert (r["up"][14], r["down"][14], r["rsi"][14]) == (9.0, 16.0, 36.0)
    assert np.all(r["tp"] == c)
    assert (r["upper"][14], r["lower"][14]) == (8399424.0, 349976.0) and r["upper"][14] == 24 * r["lower"][14]
    assert r["mf"][14] == 96.0 and r["rsi_mfi"][14] == 66.0
    # bar 15: a gain of 98, tp up with volume 1000
    up15 = (1.0 / 14) * 98.0 + (1.0 - 1.0 / 14) * 9.0
    down15 = (1.0 / 14) * -0.0 + (1.0 - 1.0 / 14) * 16.0
    assert (r["up"][15], r["down"][15]) == (up15, down15)
    assert r["rsi"][15] == 100.0 - 100.0 / (1.0 + up15 / down15) == pytest.approx(50.8274231678487, rel=1e-13)
    assert r["upper"][15] == 8399424.0 + 1000.0 * 1000.0 and r["lower"][15] == 349976.0
    assert r["rsi_mfi"][15] == pytest.approx(73.61885241310358, rel=1e-13)
    assert r["de"][15] > 30.0 and r["rsi_mfi"][15] > 66.0
    assert not r["p_mom"][15] and O.events(r) == []
    le = O.rmi(o, h, l, c, v, buy_prev="le")
    assert le["p_mom"][15] and O.events(le) == [(15, 1)]
    assert changed(le, r) == ["p_mom", "positive", "BUY"]            # 20 bars: no band yet, so no line


def test_hand_2_n_mom_five_bars_one_sell():
    """n_mom on bars 14-18 (rsi_mfi = 0, the EMA falling): one SELL, on bar 14. Bar 19 jumps to 1100 (de > 0, no
    n_mom); bar 20 falls back to 1000 with rsi_mfi = 20.9 < 30 and de < 0: n_mom again, no new SELL."""
    o, h, l, c, v = hand2()
    r = O.rmi(o, h, l, c, v)
    assert np.all(r["up"][14:19] == 0.0) and np.all(r["rsi"][14:19] == 0.0)
    assert np.all(r["upper"][14:19] == 0.0) and np.all(r["mf"][14:19] == 0.0)
    assert np.all(r["rsi_mfi"][14:19] == 0.0) and np.all(r["de"][1:19] < 0)
    assert np.flatnonzero(r["n_mom"]).tolist() == [14, 15, 16, 17, 18, 20]
    assert O.events(r) == [(14, -1)]
    assert np.all(r["negative"][14:]) and not r["negative"][:14].any() and not r["positive"].any()
    assert r["de"][19] > 0 and r["rsi_mfi"][19] == pytest.approx(32.79422797, rel=1e-8)
    assert r["rsi_mfi"][20] == pytest.approx(20.9103762, rel=1e-7) and r["de"][20] < 0
    # the bar-13 MFI holds bar 0's two terms: 100 x 1100 up, and down the same plus 13 falls
    assert r["upper"][13] == 110000.0 and math.isnan(r["rsi_mfi"][13])


def test_hand_3_first_event_is_a_sell():
    """The first event is an n_mom: the first signal is a SELL (bar 60). Before it RWMA is na and both states are
    false, although rwma (from bar 38) and Band (from bar 49) exist."""
    o, h, l, c, v = hand3()
    r = O.rmi(o, h, l, c, v)
    assert np.all(r["rsi"][14:60] == 100.0) and np.all((r["up"][14:60] == 0.0) & (r["down"][14:60] == 0.0))
    assert r["mf"][13] == 50.0                                       # bar 0's two equal terms
    assert np.all(np.isnan(r["mf"][14:60])) and np.all(np.isnan(r["rsi_mfi"][14:60]))
    assert (r["rsi"][60], r["mf"][60], r["rsi_mfi"][60]) == (0.0, 0.0, 0.0) and r["de"][60] < 0
    assert r["e"][59] == 1000.0
    assert O.events(r) == [(60, -1)]
    assert not r["positive"].any() and not r["negative"][:60].any() and np.all(r["negative"][60:])
    assert np.all(np.isnan(r["RWMA"][:60])) and np.all(np.isfinite(r["rwma"][38:60])) and np.all(
        np.isfinite(r["Band"][49:60]))
    assert r["RWMA"][60] == r["rwma"][60] + r["Band"][60]
    assert np.all(r["RWMA"][60:] == r["rwma"][60:] + r["Band"][60:])
    assert np.all(r["max"][60:] == r["RWMA"][60:] + r["Band"][60:])


def test_hand_4_band_is_four_times_the_min_20_bars_back():
    """Band[t] = 4 x min(0.3 x ATR30[t-20], 0.003 x close[t-20]) exactly, first on bar 49. The walk is calm (the ATR
    term is the smaller) for 300 bars and wild (the close term) for 300."""
    rng = np.random.default_rng(11)
    vol = np.r_[np.full(300, 1.0), np.full(300, 6.0)]
    c = 500.0 + np.cumsum(rng.normal(0.0, 1.0, 600) * vol)
    o = np.r_[500.0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0, 1, 600) * vol
    l = np.minimum(o, c) - rng.uniform(0, 1, 600) * vol
    v = np.ones(600)
    r = O.rmi(o, h, l, c, v)
    atr = I.atr(h, l, c, 30)
    assert same(r["ATR30"], atr) and first_value(r["ATR30"]) == 29
    m = np.minimum(0.3 * atr, 0.003 * c)
    assert same(r["m"], m)
    assert np.all(np.isnan(r["Band"][:49])) and np.all(np.isfinite(r["Band"][49:]))
    assert np.array_equal(r["Band"][49:], 4.0 * m[29:-20])
    assert np.array_equal(r["Band"][49:], m[29:-20] / 2 * 8)
    atr_term = (0.3 * atr < 0.003 * c)[29:]
    assert atr_term[:250].mean() > 0.9 and atr_term[320:].mean() < 0.1     # both branches of the min occur


def test_hand_5_rwma_weights_by_own_window_sum():
    """rwma weighs each bar by its range over ITS OWN 20-bar range sum (L59). Where every sum of the window is the
    same, the result is the simple sum(close x range) / sum(range): with ranges alternating 1 and 3 every 20-bar sum
    is 40 (bars 38-59), and with ranges of 3 it is 60 (from bar 97). Where the sums vary (the change of pattern, bars
    60-96) the two differ, here by up to 0.68 price units. So hand test 5's "alternating ranges 1 and 3" shows the
    difference only around a change of the alternation."""
    o, h, l, c, v, rr = hand5()
    r = O.rmi(o, h, l, c, v)
    simple = O.rmi(o, h, l, c, v, range_mean="simple")
    assert np.array_equal(r["S"][19:], I.math_sum(rr, 20)[19:]) and np.all(r["S"][19:59] == 40.0)
    n = c.size
    S = [None] * n
    w = [None] * n
    exact = [None] * n
    plain = [None] * n
    for t in range(19, n):
        S[t] = sum(Fraction(rr[k]) for k in range(t - 19, t + 1))
        w[t] = Fraction(rr[t]) / S[t]
    for t in range(38, n):
        exact[t] = sum(Fraction(c[k]) * w[k] for k in range(t - 19, t + 1)) / sum(w[k] for k in range(t - 19, t + 1))
        plain[t] = sum(Fraction(c[k]) * Fraction(rr[k]) for k in range(t - 19, t + 1)) / S[t]
        assert r["rwma"][t] == pytest.approx(float(exact[t]), rel=1e-14, abs=0), t
        assert simple["rwma"][t] == pytest.approx(float(plain[t]), rel=1e-15, abs=0), t
    differ = [t for t in range(38, n) if exact[t] != plain[t]]
    assert differ[0] == 60 and differ[-1] == 96
    assert all(exact[t] == plain[t] for t in range(38, 60)) and all(exact[t] == plain[t] for t in range(97, n))
    gap = max(abs(float(exact[t] - plain[t])) for t in differ)
    assert 0.6 < gap < 0.7
    assert np.max(np.abs(r["rwma"][60:97] - simple["rwma"][60:97])) > 0.6
    # the simple reading's tw is S itself (the same sum in the same order)
    assert same(simple["tw"], simple["S"]) and same(simple["weight"], h - l)


def test_hand_6_de_zero_is_no_event():
    """de = 0 exactly: neither p_mom nor n_mom, whatever rsi_mfi does.

    BUY side (``hand6_flat``): every close equals the previous EMA (1024); rsi_mfi crosses 66 on bar 21 (50 -> 99.4)
    with de = 0: no p_mom. With the close of bar 21 at 1025, de = 1/3 > 0: a BUY on bar 21.
    SELL side (``hand6_stuck``): rsi_mfi = 0 on every bar from 20 and the EMA stops 4.5e-13 above the close: n_mom
    holds exactly where de < 0 and not on the 92 bars where de is exactly 0."""
    o, h, l, c, v = hand6_flat()
    r = O.rmi(o, h, l, c, v)
    assert np.all(r["e"] == 1024.0) and np.all(r["de"][1:] == 0.0)
    assert np.all(r["rsi"][14:] == 100.0) and np.all(r["rsi_mfi"][14:21] == 50.0)
    assert r["rsi_mfi"][21] == pytest.approx(99.36122843, rel=1e-8)
    assert not r["p_mom"].any() and not r["n_mom"].any() and O.events(r) == []
    o2, h2, l2, c2, v2 = hand6_flat(tick_21=True)
    r2 = O.rmi(o2, h2, l2, c2, v2)
    assert r2["de"][21] == (2.0 / 6) * 1025.0 + (1.0 - 2.0 / 6) * 1024.0 - 1024.0 > 0
    assert r2["rsi"][21] == 100.0 and O.events(r2) == [(21, 1)]
    o, h, l, c, v = hand6_stuck()
    r = O.rmi(o, h, l, c, v)
    zero = np.flatnonzero((r["de"] == 0.0) & (np.arange(c.size) >= 20))
    assert zero.size == 92 and zero[0] == 108 and np.all(np.diff(zero) == 1)
    assert np.all(r["e"][zero] == 1024.0000000000005) and np.all(c[zero] == 1024.0)
    assert np.all(r["rsi_mfi"][20:] == 0.0)
    assert not r["n_mom"][zero].any()
    assert np.array_equal(r["n_mom"][20:], r["de"][20:] < 0) and r["n_mom"][20:108].all()
    assert O.events(r) == [(20, -1)]


def test_hand_7_warm_up():
    """The first value of every key: rsi on bar 14, mf on 13, rsi_mfi on 14, rwma on 38, Band on 49 (the spec's
    list), and every float key from its first bar on is a number on bars with ranges and volumes."""
    for seed, p0, vol in ((12, 1500.0, 2.0), (13, 30000.0, 100.0)):
        o, h, l, c, v = walk(400, seed, p0, vol)
        r = O.rmi(o, h, l, c, v)
        for k, f in FIRST.items():
            assert first_value(r[k]) == f, k
            assert np.all(np.isfinite(r[k][f:])), k
        ev = O.events(r)
        assert ev and first_value(r["RWMA"]) == max(49, ev[0][0])
        assert not r["p_mom"][:15].any() and not r["n_mom"][:14].any()
    # other lengths (the display keys do not move)
    o, h, l, c, v = walk(400, 14)
    for length in (1, 5, 30):
        r = O.rmi(o, h, l, c, v, length=length)
        assert first_value(r["rsi"]) == length and first_value(r["mf"]) == length - 1
        assert first_value(r["rsi_mfi"]) == length and first_value(r["Band"]) == 49 and first_value(r["rwma"]) == 38


# ───────────────────────────── 3. the traps (spec section 9) ─────────────────────────────

def test_trap_01_the_rsi_of_one_bar_changes_not_the_classic_rmi():
    """L21-L22 take the close's 1-bar change (``ta.change``): the script's "RMI" is the plain RSI(14).
    ``momentum=4`` (the classic RMI's lookback) is another indicator."""
    o, h, l, c, v = walk(600, 15)
    r = O.rmi(o, h, l, c, v)
    assert same(r["rsi"], I.rsi(c, 14))
    k4 = O.rmi(o, h, l, c, v, momentum=4)
    d4 = c - I.hist(c, 4)
    assert same(k4["dc"], d4) and first_value(k4["dc"]) == 4
    with np.errstate(invalid="ignore"):
        up, down = I.rma(np.maximum(d4, 0.0), 14), I.rma(np.maximum(-d4, 0.0), 14)
    assert same(k4["up"], up) and same(k4["down"], down) and first_value(k4["rsi"]) == 17
    assert np.nanmax(np.abs(k4["rsi"] - r["rsi"])) > 10


def test_trap_02_the_loss_series_is_minus_zero_on_rising_bars():
    """L22's -min(dc, 0) is -0.0 on rising (and flat) bars; the house max(-dc, 0) is +0.0 on rising bars. The RMA's
    sums give +0.0 either way, so every key is the same, bit for bit, sign of zero included."""
    o, h, l, c, v = walk(500, 16)
    c[100:120] = c[99]                                               # zero changes too
    t = O.rmi_trace(o, h, l, c, v)
    dc = t["dc"]
    rising, flat, falling = dc > 0, dc == 0, dc < 0
    assert rising.sum() > 100 and flat.sum() >= 20 and falling.sum() > 100
    assert np.all(t["loss"][rising] == 0.0) and np.all(np.signbit(t["loss"][rising]))
    assert np.all(np.signbit(t["loss"][flat])) and np.all(t["loss"][falling] == -dc[falling])
    alt = O.rmi_trace(o, h, l, c, v, loss="max_neg")
    assert np.all(~np.signbit(alt["loss"][rising]))
    assert all(bits(alt[k], t[k]) for k in FLOATS) and all(same(alt[k], t[k]) for k in BOOLS)
    assert not np.any(np.signbit(t["down"][14:])) and not np.any(np.signbit(t["up"][14:]))
    # a run of rising closes only: down is +0.0 exactly and rsi is 100
    up_only = from_close(1000.0 + np.arange(40.0))
    rr = O.rmi(*up_only)
    assert np.all(rr["down"][14:] == 0.0) and not np.any(np.signbit(rr["down"][14:])) and np.all(rr["rsi"][14:] == 100)


def test_trap_03_the_rma_seed():
    """``ta.rma`` starts on bar 14 with the reference SMA of the 14 gains (losses) of bars 1-14. ``rma_seed="first"``
    starts on bar 1 from the first value: the RSI then differs, by several points at first, and agrees only after
    hundreds of bars."""
    o, h, l, c, v = walk(1500, 17)
    r = O.rmi(o, h, l, c, v)
    gains = np.maximum(np.diff(c), 0.0)                              # bars 1 ..
    seed = 0.0
    for i in range(14):                                              # pine_sma: x[i] / 14 from the newest
        seed = seed + gains[13 - i] / 14
    assert r["up"][14] == seed and math.isnan(r["up"][13])
    f = O.rmi(o, h, l, c, v, rma_seed="first")
    want = np.full(c.size, nan)
    want[1] = gains[0]
    for t in range(2, c.size):
        want[t] = (1.0 / 14) * gains[t - 1] + (1.0 - 1.0 / 14) * want[t - 1]
    assert same(f["up"], want) and first_value(f["rsi"]) == 1 and first_value(f["rsi_mfi"]) == 13
    d = np.abs(f["rsi"] - r["rsi"])
    assert d[14] > 1.0
    last = int(np.flatnonzero(d[14:] != 0)[-1]) + 14
    assert 300 < last < 1200 and np.all(f["rsi"][last + 1:] == r["rsi"][last + 1:])


def test_trap_04_the_rsi_guard():
    """L23 tests down = 0 (100) before up = 0 (0). ``rsi_guard="reference"`` (``pine_rsi``) gives na when both
    averages are 0 (a flat 14 bars), and the same values otherwise."""
    flat = O.rmi(*from_close(np.full(40, 1000.0)))
    ref = O.rmi(*from_close(np.full(40, 1000.0)), rsi_guard="reference")
    assert np.all(flat["rsi"][14:] == 100.0) and np.all(np.isnan(ref["rsi"][14:]))
    for path, want in ((1000.0 + np.arange(40.0), 100.0), (1000.0 - np.arange(40.0), 0.0)):
        a = O.rmi(*from_close(path))
        b = O.rmi(*from_close(path), rsi_guard="reference")
        assert np.all(a["rsi"][14:] == want) and same(a["rsi"], b["rsi"])
    o, h, l, c, v = walk(800, 18)
    assert changed(O.rmi(o, h, l, c, v, rsi_guard="reference"), O.rmi(o, h, l, c, v)) == []
    # where it matters: hand test 6's flat closes, with the tick up on bar 21. The script's rsi is 100 and the
    # cross of 66 on bar 21 is a BUY; the reference RSI is na until bar 21, so rsi_mfi[20] is na and there is none
    args = hand6_flat(tick_21=True)
    assert O.events(O.rmi(*args)) == [(21, 1)]
    g = O.rmi(*args, rsi_guard="reference")
    assert np.all(np.isnan(g["rsi"][14:21])) and g["rsi"][21] == 100.0 and O.events(g) == []


def test_trap_05_the_mfi():
    """``ta.mfi`` is ``pine_mfi``: the change of hlc3; a zero change adds to neither sum; bar 0 (change na) adds its
    term to BOTH; the sums run from this bar back; the division is IEEE (lower = 0 < upper gives 100, 0 / 0 na).
    Length 3, tp = 10, 12, 12, 9, 15 with volumes 1-5 (high = low = close = tp):
      terms up   10 (bar 0), 24 (rise), 0 (no change), 0 (fall), 75 (rise)
      terms down 10 (bar 0),  0,        0,             36,       0
      upper = 34, 24, 75 and lower = 10, 36, 36 on bars 2-4
    """
    tp = np.array([10.0, 12.0, 12.0, 9.0, 15.0])
    vol = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    r = O.rmi(tp, tp, tp, tp, vol, length=3)
    assert np.all(np.isnan(r["upper"][:2])) and r["upper"][2:].tolist() == [34.0, 24.0, 75.0]
    assert r["lower"][2:].tolist() == [10.0, 36.0, 36.0]
    assert r["mf"][2] == 100.0 - 100.0 / (1.0 + 34.0 / 10.0) == pytest.approx(77.2727272727, rel=1e-10)
    assert r["mf"][3] == 100.0 - 100.0 / (1.0 + 24.0 / 36.0) == pytest.approx(40.0, rel=1e-14)
    assert r["mf"][4] == pytest.approx(float(100 - Fraction(100) / (1 + Fraction(75, 36))), rel=1e-14)
    # the misreadings give other values: bar 0 on neither side (upper 24, lower 0: mf 100), a zero change counted as
    # a rise (upper 34 + 36 = 70 on bar 2)
    assert r["mf"][2] != 100.0 and r["mf"][2] != 100.0 - 100.0 / (1.0 + 70.0 / 10.0)
    # lower = 0 < upper (14 bars of rising tp): 100 under IEEE, na under div0="na"; upper = lower = 0: na in both
    up = from_close(1000.0 + np.arange(40.0))
    a, b = O.rmi(*up), O.rmi(*up, div0="na")
    assert np.all(a["lower"][14:] == 0.0) and np.all(a["mf"][14:] == 100.0) and np.all(np.isnan(b["mf"][14:]))
    assert np.all(np.isnan(b["rsi_mfi"][14:])) and np.all(a["rsi_mfi"][14:] == 100.0)
    flat = from_close(np.full(40, 1000.0))
    assert np.all(np.isnan(O.rmi(*flat)["mf"][14:])) and np.all(np.isnan(O.rmi(*flat, div0="na")["mf"][14:]))
    o, h, l, c, v = walk(800, 19)
    assert changed(O.rmi(o, h, l, c, v, div0="na"), O.rmi(o, h, l, c, v)) == []      # finite divisions: the same
    # an hour without volume adds nothing to either side
    v0 = v.copy()
    v0[300] = 0.0
    z = O.rmi(o, h, l, c, v0)
    tp_ = (h + l + c) / 3
    side = "upper" if tp_[300] > tp_[299] else "lower"
    other = "lower" if side == "upper" else "upper"
    full = O.rmi(o, h, l, c, v)
    assert z[side][300] < full[side][300] and z[other][300] == full[other][300]


def test_trap_06_the_buy_cross_is_strict():
    """L31-L32: previous < 66 and current > 66, both strict (hand test 1 has the tie on the previous bar). A current
    value of exactly 66 is no BUY either; ``buy_prev="le"`` only changes the previous bar's test."""
    o, h, l, c, v = hand1()
    r = O.rmi(o, h, l, c, v)
    assert r["rsi_mfi"][14] == 66.0 and not r["p_mom"][14]          # 66 > 66 is false (and rsi_mfi[13] is na)
    assert not O.rmi(o, h, l, c, v, buy_prev="le")["p_mom"][14]
    # pmom set to rsi_mfi[15] exactly: the current test is strict too
    x = O.rmi(o, h, l, c, v, pmom=float(r["rsi_mfi"][15]), buy_prev="le")
    assert not x["p_mom"][15]
    y = O.rmi(o, h, l, c, v, pmom=float(np.nextafter(r["rsi_mfi"][15], -np.inf)), buy_prev="le")
    assert y["p_mom"][15]


def test_trap_07_the_sell_is_a_level_not_a_cross():
    """L36 is a level test. On hand test 2's bars the level reading SELLs on bar 14, the first of five n_mom bars.
    ``sell_test="cross"`` (``ta.crossunder``) has no SELL there (rsi_mfi[13] is na and rsi_mfi stays at 0) and SELLs
    only on bar 20, after rsi_mfi has been back above 30: a later SELL."""
    o, h, l, c, v = hand2()
    r = O.rmi(o, h, l, c, v)
    x = O.rmi(o, h, l, c, v, sell_test="cross")
    assert O.events(r) == [(14, -1)] and O.events(x) == [(20, -1)]
    assert np.flatnonzero(x["n_mom"]).tolist() == [20]
    assert r["rsi_mfi"][19] >= 30.0 and r["rsi_mfi"][20] < 30.0


def test_trap_08_the_ema_seed():
    """The 5-bar ``ta.ema`` of the close is seeded with the first close (the house reading). ``ema_seed="sma"``: na on
    bars 0-3, the reference SMA of the first five closes on bar 4, de from bar 5. The gap shrinks by 2/3 a bar: the
    EMAs are equal bit for bit within about 60-100 bars, and nothing else differs from there on."""
    o, h, l, c, v = walk(600, 20)
    r = O.rmi(o, h, l, c, v)
    s = O.rmi(o, h, l, c, v, ema_seed="sma")
    assert r["e"][0] == c[0] and math.isnan(r["de"][0])
    assert np.all(np.isnan(s["e"][:4])) and first_value(s["de"]) == 5
    sma5 = 0.0
    for i in range(5):
        sma5 = sma5 + c[4 - i] / 5
    assert s["e"][4] == sma5
    diff = np.flatnonzero(s["e"][4:] != r["e"][4:]) + 4
    assert 40 < diff[-1] < 100
    T = diff[-1] + 2                                                  # de reads e[t-1]
    for k in O.KEYS:
        assert same(s[k][T:], r[k][T:]), k


def test_trap_09_pine_v5_evaluates_every_operand():
    """Pine v5 evaluates every operand of L31-L37 on every bar, so both EMA call sites run on every bar and agree. Under
    v6's lazy ``and`` (``lazy_and=True``) L34's call site runs only where the three comparisons of L31-L33 hold, and
    L37's only where rsi_mfi < 30. Each EMA then averages the closes of its own executions, and its change is taken
    against its previous execution."""
    o, h, l, c, v = walk(2000, 21)
    t = O.rmi_trace(o, h, l, c, v)
    assert bits(t["e_sell"], t["e"]) and bits(t["de_sell"], t["de"])
    z = O.rmi_trace(o, h, l, c, v, lazy_and=True)
    rm = t["rsi_mfi"]
    rm1 = I.hist(rm, 1)
    with np.errstate(invalid="ignore"):
        run_34 = (rm1 < 66) & (rm > 66) & (rm > 30)
        run_37 = rm < 30
    for site, runs in (("e", run_34), ("e_sell", run_37)):
        de_key = "de" if site == "e" else "de_sell"
        assert np.array_equal(~np.isnan(z[site]), runs), site
        sub = I.ema(c[runs], 5)                                       # the EMA of the executed bars' closes
        assert same(z[site][runs], sub) and same(z[de_key][runs], I.change(sub)), site
    assert 0 < run_34.sum() < 100 and run_37.sum() > 50
    assert O.events(z) != O.events(t) and len(O.events(z)) < len(O.events(t))


def test_trap_10_range_weights():
    """L58-L62 (hand test 5): the weights divide by each bar's own window sum. ``range_mean="simple"`` is the plain
    range-weighted mean, ``math_sum(close x range) / math_sum(range)`` in the house order."""
    o, h, l, c, v, rr = hand5()
    s = O.rmi(o, h, l, c, v, range_mean="simple")
    assert same(s["rwma"], I.math_sum(c * rr, 20) / I.math_sum(rr, 20))
    q = walk(500, 22)
    a, b = O.rmi(*q), O.rmi(*q, range_mean="simple")
    assert set(changed(a, b)) == {"weight", "num", "tw", "rwma", "RWMA", "max", "min"}
    assert np.nanmax(np.abs(a["rwma"] - b["rwma"])) > 0.05


def test_trap_11_the_band_delay_binds_to_the_min():
    """L52's 20-bar history operator applies to the ``math.min`` result, and ATR30 uses ``ta.tr(true)`` (bar 0's true
    range is high - low). ``band_delay="close"`` delays the close term only, ``band_delay="none"`` nothing: other
    bands, from bar 29. Where the close term is the smaller one both at t and at t - 20 (BTC 1D always), "close" gives
    the script's band; where the ATR term is (gold 1H almost always), it gives the undelayed one."""
    rng = np.random.default_rng(23)
    vol = np.r_[np.full(200, 1.0), np.full(200, 6.0)]               # calm (the ATR term), then wild (the close)
    c = 500.0 + np.cumsum(rng.normal(0.0, 1.0, 400) * vol)
    o = np.r_[500.0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0, 1, 400) * vol
    l = np.minimum(o, c) - rng.uniform(0, 1, 400) * vol
    v = np.ones(400)
    r = O.rmi(o, h, l, c, v)
    atr = O.Atr(30)
    h1 = c1 = nan
    for t in range(c.size):
        atr(float(h[t]), float(l[t]), h1, c1)
        if t == 0:
            assert atr.tr == h[0] - l[0]
        h1, c1 = float(h[t]), float(c[t])
    m = np.minimum(r["ATR30"] * 0.3, c * 0.003)
    cl = O.rmi(o, h, l, c, v, band_delay="close")
    no = O.rmi(o, h, l, c, v, band_delay="none")
    with np.errstate(invalid="ignore"):
        want_close = np.minimum(r["ATR30"] * 0.3, I.hist(c, 20) * 0.003) / 2 * 8
    assert same(cl["Band"], want_close) and first_value(cl["Band"]) == 29
    assert same(no["Band"], m / 2 * 8) and first_value(no["Band"]) == 29
    assert same(r["Band"], I.hist(m, 20) / 2 * 8)
    for alt in (cl, no):
        assert np.nanmax(np.abs(alt["Band"][49:200] - r["Band"][49:200])) > 0.01
        assert set(changed(alt, r)) <= {"m", "Band", "RWMA", "max", "min"}
    with np.errstate(invalid="ignore"):
        close_term = 0.003 * c < 0.3 * r["ATR30"]
    both = np.r_[np.zeros(20, bool), close_term[20:] & close_term[:-20]]
    assert both[49:].sum() > 100 and np.array_equal(cl["Band"][both], r["Band"][both])


def test_trap_12_a_zero_range_sum():
    """20 bars with high == low (bars 40-59): S[59] = 0, so weight[59] = 0 / 0 = na, and that na stays 20 bars in the
    sums: num, tw and rwma are na on bars 59-78 only. Inside the stretch S > 0, so the weights are 0, not na."""
    o, h, l, c, v = walk(120, 24)
    h[40:60] = c[40:60]
    l[40:60] = c[40:60]
    r = O.rmi(o, h, l, c, v)
    assert np.flatnonzero(r["S"] == 0.0).tolist() == [59]
    assert np.all(r["weight"][40:59] == 0.0) and math.isnan(r["weight"][59])
    gone = np.flatnonzero(np.isnan(r["rwma"][38:])) + 38
    assert gone.tolist() == list(range(59, 79))
    assert np.all(np.isnan(r["num"][59:79])) and np.all(np.isnan(r["tw"][59:79]))
    assert np.all(np.isfinite(r["rwma"][79:]))


def test_trap_13_the_first_state():
    """Both states start false: no line and no state before the first event, and the first signal can be a SELL
    (hand test 3). ``start_state="negative"`` makes bar 60's n_mom no SELL and draws RWMA = rwma + Band from bar 49;
    ``"positive"`` keeps the SELL and draws rwma - Band on bars 49-59. Bar 0's signal is false in every case."""
    o, h, l, c, v = hand3()
    r = O.rmi(o, h, l, c, v)
    neg = O.rmi(o, h, l, c, v, start_state="negative")
    pos = O.rmi(o, h, l, c, v, start_state="positive")
    assert O.events(r) == [(60, -1)] and O.events(neg) == [] and O.events(pos) == [(60, -1)]
    assert np.all(neg["negative"]) and not neg["SELL"].any()
    assert np.all(neg["RWMA"][49:] == neg["rwma"][49:] + neg["Band"][49:]) and np.all(np.isnan(neg["RWMA"][:49]))
    assert np.all(pos["positive"][:60]) and np.all(pos["RWMA"][49:60] == pos["rwma"][49:60] - pos["Band"][49:60])
    assert not pos["BUY"][0] and not neg["SELL"][0]
    # hand test 1 with "le": its BUY of bar 15 vanishes when the state starts positive
    args = hand1()
    assert O.events(O.rmi(*args, buy_prev="le")) == [(15, 1)]
    assert O.events(O.rmi(*args, buy_prev="le", start_state="positive")) == []


def test_trap_14_int_thresholds_compare_as_floats():
    """``pmom`` / ``nmom`` are int inputs compared with floats; an int is exact as a double, so 66 and 66.0 (and
    numpy ints) give the same bits."""
    o, h, l, c, v = walk(800, 25)
    r = O.rmi(o, h, l, c, v)
    for kw in (dict(pmom=66.0), dict(nmom=30.0), dict(pmom=np.int64(66), nmom=np.int32(30)), dict(length=np.int64(14))):
        x = O.rmi(o, h, l, c, v, **kw)
        assert all(bits(x[k], r[k]) for k in FLOATS) and all(same(x[k], r[k]) for k in BOOLS), kw


def test_trap_15_the_labels():
    """L90-L93: a SELL label at max + Band / 2, a BUY label at min - Band / 2, on the signal bar itself (display only;
    the 500-label limit of L5 is the chart's, not the port's)."""
    o, h, l, c, v = walk(1500, 26)
    t = O.rmi_trace(o, h, l, c, v)
    buy, sell = t["BUY"], t["SELL"]
    assert buy.sum() > 3 and sell.sum() > 3
    with np.errstate(invalid="ignore"):
        assert same(t["label_buy"], np.where(buy, t["min"] - t["Band"] / 2, np.nan))
        assert same(t["label_sell"], np.where(sell, t["max"] + t["Band"] / 2, np.nan))


def test_trap_16_nothing_else_no_lookahead():
    """No ``request.security``, no pivots, no higher timeframe: each bar reads only bars 0 .. t (section 5 checks it
    by truncation), and the oracle reads nothing but the five arrays."""
    src = Path(O.__file__).read_text(encoding="utf-8")
    for token in ("security", "pivot", "lookahead", "barstate", "timeframe"):
        assert token not in src.split("from __future__")[1], token


# ───────────────────────────── 4. invariants, formulation, sharpness ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(27, 1500.0, 2.0), (28, 30000.0, 100.0), (29, 50.0, 0.3)])
def test_vectorised_formulation_and_invariants(seed, p0, vol):
    o, h, l, c, v = walk(2500, seed, p0, vol)
    r = O.rmi(o, h, l, c, v)
    q = np_rmi(o, h, l, c, v)
    for k in O.KEYS:
        assert same(r[k], q[k]), k
    check_invariants(r)
    assert len(O.events(r)) > 20


def test_other_inputs():
    """Random inputs (no input has a range in the script): lengths 1-60, thresholds anywhere in 0-100, also pmom below
    nmom. The vectorised formulation agrees bit for bit and the invariants hold."""
    rng = np.random.default_rng(30)
    for i in range(12):
        p0 = float(rng.choice([50.0, 1500.0, 30000.0]))
        o, h, l, c, v = walk(700, 100 + i, p0=p0, vol=float(rng.uniform(0.1, 50)))
        length = int(rng.integers(1, 61))
        pmom, nmom = int(rng.integers(0, 101)), int(rng.integers(0, 101))
        r = O.rmi(o, h, l, c, v, length=length, pmom=pmom, nmom=nmom)
        q = np_rmi(o, h, l, c, v, length=length, pmom=pmom, nmom=nmom)
        for k in O.KEYS:
            assert same(r[k], q[k]), (i, length, pmom, nmom, k)
        check_invariants(r)


def test_state_closed_form():
    """The state at bar t is the side of the most recent p_mom / n_mom bar at or before t (none before the first)."""
    o, h, l, c, v = walk(3000, 31)
    r = O.rmi(o, h, l, c, v)
    side = 0
    for t in range(c.size):
        if r["p_mom"][t]:
            side = 1
        elif r["n_mom"][t]:
            side = -1
        assert r["positive"][t] == (side == 1) and r["negative"][t] == (side == -1), t
    # a p_mom while positive, or an n_mom while negative, changes nothing
    again = (r["p_mom"][1:] & r["positive"][:-1]) | (r["n_mom"][1:] & r["negative"][:-1])
    assert again.sum() > 10 and not np.any((r["BUY"][1:] | r["SELL"][1:]) & again)


def test_sharpness_of_the_deliberate_breaks():
    """The spec's section 10: rerun with each deliberate break; the outputs change (so a port making that mistake is
    caught), and the SMA seed of the EMA only in the first ~100 bars. Every other reading changes something on bars
    built for it (traps 1-13), except ``loss``, which by IEEE cannot (trap 2)."""
    a1 = hand1()
    assert O.events(O.rmi(*a1, buy_prev="le")) != O.events(O.rmi(*a1))                 # <= on the previous bar
    a2 = hand2()
    assert O.events(O.rmi(*a2, sell_test="cross")) != O.events(O.rmi(*a2))             # a crossing SELL
    w = walk(800, 32)
    base = O.rmi(*w)
    s = O.rmi(*w, ema_seed="sma")                                                      # the SMA seed of the EMA
    bad = [k for k in O.KEYS if not same(s[k], base[k])]
    assert "e" in bad and all(same(s[k][100:], base[k][100:]) for k in O.KEYS)
    a5 = hand5()[:5]
    assert np.nanmax(np.abs(O.rmi(*a5, range_mean="simple")["rwma"] - O.rmi(*a5)["rwma"])) > 0.6   # simple mean
    assert "Band" in changed(O.rmi(*w, band_delay="close"), base)                       # delay on one term only
    # the other readings, each on bars where it bites
    assert changed(O.rmi(*w, momentum=4), base)
    assert changed(O.rmi(*w, rma_seed="first"), base)
    assert changed(O.rmi(*hand6_flat(True), rsi_guard="reference"), O.rmi(*hand6_flat(True)))
    up = from_close(1000.0 + np.arange(40.0))
    assert changed(O.rmi(*up, div0="na"), O.rmi(*up))
    assert changed(O.rmi(*w, lazy_and=True), base)
    assert changed(O.rmi(*w, band_delay="none"), base)
    assert changed(O.rmi(*hand3(), start_state="negative"), O.rmi(*hand3()))
    assert changed(O.rmi(*hand3(), start_state="positive"), O.rmi(*hand3()))
    assert changed(O.rmi(*w, loss="max_neg"), base) == []


# ───────────────────────────── 5. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(33, 1500.0, 2.0), (34, 30000.0, 100.0)])
def test_truncation_invariance(seed, p0, vol):
    o, h, l, c, v = walk(700, seed, p0, vol)
    full = O.rmi_trace(o, h, l, c, v)
    ev = [t for t, _ in O.events(full)]
    cuts = sorted({0, 1, 13, 14, 15, 19, 29, 38, 48, 49, 100, 350, 699} | set(ev[:4]) | {t - 1 for t in ev[:4]})
    for T in cuts:
        part = O.rmi_trace(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], v[:T + 1])
        for k in O.KEYS + O.EXTRA_KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)
    T = 300                                                         # other bars after T change nothing up to T
    rng = np.random.default_rng(seed)
    o2, h2, l2, c2, v2 = (x.copy() for x in (o, h, l, c, v))
    c2[T + 1:] = c2[T + 1:] * rng.uniform(0.8, 1.2, c.size - T - 1)
    h2[T + 1:] = np.maximum(h2[T + 1:], c2[T + 1:]) + 5.0
    l2[T + 1:] = np.minimum(l2[T + 1:], c2[T + 1:]) - 5.0
    v2[T + 1:] = rng.integers(0, 10 ** 6, c.size - T - 1)
    other = O.rmi_trace(o2, h2, l2, c2, v2)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.KEYS + O.EXTRA_KEYS)


# ───────────────────────────── 6. the line the tests read: osc (the RMI-R rows) ─────────────────────────────
# PREREG 6.3's RMI-R: the RSI alone in place of the average x. Synthetic bars only.

# the line (the key rsi_mfi, the RSI under osc="rsi") and the keys that read it; the keys that read the volume
SIGNAL_KEYS = ("rsi_mfi", "p_mom", "n_mom", "positive", "negative", "BUY", "SELL", "RWMA", "max", "min")
VOLUME_KEYS = ("upper", "lower", "mf")


def tie66(n=20):
    """The RSI exactly 66.0 on bar 14. Closes 1000, then 1231 (a gain of 231 on bar 1), then 1112 (a loss of 119 on
    bar 2) to bar 14, then 1212 (a gain of 100 on bar 15) to the end; high / low = close +- 1, volume 100.
      up[14] = 231 / 14 = 16.5 and down[14] = 119 / 14 = 8.5, both exact (the other 13 terms of each SMA are 0)
      rsi[14] = 100 - 100 / (1 + 16.5 / 8.5) = 66 (33 / 17 rounds, but the double of the result is 66.0 exactly)
      up[15] = 100 / 14 + 13 / 14 x 16.5 = 314.5 / 14 and down[15] = 13 / 14 x 8.5 = 110.5 / 14:
      rsi[15] = 100 - 100 x 110.5 / 425 = 74 (the double is 74.0), and so on to the end (both averages decay alike)
    The closes stay above the EMA, so it rises on every bar from bar 1."""
    return from_close(np.r_[1000.0, 1231.0, np.full(13, 1112.0), np.full(n - 15, 1212.0)])


def tie30(n=20):
    """The RSI exactly 30.0 on bar 14. Closes 1000, then 1021 (a gain of 21 on bar 1), then 972 (a loss of 49 on bar
    2) to bar 14, then 962 (a loss of 10 on bar 15) to the end; high / low = close +- 1, volume 100.
      up[14] = 21 / 14 = 1.5 and down[14] = 49 / 14 = 3.5, both exact: rsi[14] = 100 - 100 / (1 + 1.5 / 3.5) = 30.0
      up[15] = 13 / 14 x 1.5 = 19.5 / 14 and down[15] = 10 / 14 + 13 / 14 x 3.5 = 55.5 / 14:
      rsi[15] = 100 - 100 x 55.5 / 75 = 26 (the double is 26.0), and so on to the end
    The closes stay below the EMA from bar 2, so it falls on every bar from bar 2."""
    return from_close(np.r_[1000.0, 1021.0, np.full(13, 972.0), np.full(n - 15, 962.0)])


def line_tests(t, osc="rsi_mfi", pmom=66, nmom=30, buy_prev="lt", sell_test="level"):
    """L31-L37 recomputed with numpy from a trace's own line (``rsi_mfi``, or ``rsi`` under ``osc="rsi"``) and its
    two EMA call sites (``de`` for L34, ``de_sell`` for L37), under the readings of traps 6 and 7: (p_mom, n_mom, the
    first three operands of the BUY test, the first operand of the SELL test). The last two are where the two EMA
    call sites run under v6's lazy ``and`` (trap 9)."""
    x = t["rsi"] if osc == "rsi" else t["rsi_mfi"]
    x1 = I.hist(x, 1)
    with np.errstate(invalid="ignore"):
        first3 = ((x1 < pmom) if buy_prev == "lt" else (x1 <= pmom)) & (x > pmom) & (x > nmom)
        below = (x < nmom) if sell_test == "level" else (x1 >= nmom) & (x < nmom)
        return first3 & (t["de"] > 0), below & (t["de_sell"] < 0), first3, below


def test_osc_the_keyword_and_its_refusals():
    """``osc`` is keyword-only, ``"rsi_mfi"`` by default (the script as written), and an input of the study's rows,
    not a reading of the script (it is not in ``READINGS``). Given explicitly, the default gives the same bits. Any
    other value is refused, and so is a missing volume under ``osc="rsi"`` (L24 still runs). ``rmi_trace`` takes it,
    and its ``x`` is the line the tests read, the key ``rsi_mfi``: the average, or the RSI."""
    assert O.OSCS == ("rsi_mfi", "rsi") and "osc" not in O.READINGS
    p = inspect.signature(O.rmi).parameters["osc"]
    assert p.kind is inspect.Parameter.KEYWORD_ONLY and p.default == "rsi_mfi"
    w = walk(300, 40)
    r, s = O.rmi(*w), O.rmi(*w, osc="rsi_mfi")
    assert all(bits(s[k], r[k]) for k in FLOATS) and all(same(s[k], r[k]) for k in BOOLS)
    for bad in ("RSI", "Rsi", "rsi ", " rsi", "RSI_MFI", "rsi_mfi ", "mfi", "rsi-mfi", "", None, True, False, 0, 1,
                14.0, b"rsi", ("rsi",)):
        with pytest.raises(ValueError):
            O.rmi(*w, osc=bad)
        with pytest.raises(ValueError):
            O.rmi_trace(*w, osc=bad)
    with pytest.raises(ValueError):
        O.rmi(*w[:4], osc="rsi")                                     # the volume is still required
    with pytest.raises(TypeError):
        O.rmi(*w, "rsi")                                             # keyword-only
    t, u = O.rmi_trace(*w), O.rmi_trace(*w, osc="rsi")
    assert tuple(u) == O.KEYS + O.EXTRA_KEYS and all(len(x) == 300 for x in u.values())
    assert bits(t["x"], t["rsi_mfi"]) and bits(u["x"], u["rsi"]) and bits(u["rsi_mfi"], u["rsi"])
    assert bits(t["rsi_mfi"], (t["rsi"] + t["mf"]) / 2) and not same(t["rsi_mfi"], u["rsi_mfi"])


@pytest.mark.parametrize("seed, p0, vol", [(56, 1500.0, 2.0), (57, 30000.0, 100.0), (58, 50.0, 0.3)])
def test_osc_rsi_vectorised_formulation_and_invariants(seed, p0, vol):
    """Under ``osc="rsi"`` every key equals the vectorised formulation, whose two conditions read the house RSI
    (``tradeiq_ind.rsi``), bit for bit, and the state machine's invariants hold."""
    o, h, l, c, v = walk(2500, seed, p0, vol)
    r = O.rmi(o, h, l, c, v, osc="rsi")
    q = np_rmi(o, h, l, c, v, osc="rsi")
    for k in O.KEYS:
        assert same(r[k], q[k]), k
    check_invariants(r)
    assert len(O.events(r)) > 10


def test_osc_rsi_other_inputs():
    """Random inputs (lengths 1-60, thresholds anywhere in 0-100, pmom below nmom too): the vectorised formulation
    agrees bit for bit under ``osc="rsi"``, the invariants hold, and the line's warm-up is the RSI's (``length``):
    no n_mom before bar ``length``, no p_mom before bar ``length`` + 1."""
    rng = np.random.default_rng(59)
    for i in range(12):
        p0 = float(rng.choice([50.0, 1500.0, 30000.0]))
        o, h, l, c, v = walk(700, 200 + i, p0=p0, vol=float(rng.uniform(0.1, 50)))
        length = int(rng.integers(1, 61))
        pmom, nmom = int(rng.integers(0, 101)), int(rng.integers(0, 101))
        r = O.rmi(o, h, l, c, v, length=length, pmom=pmom, nmom=nmom, osc="rsi")
        q = np_rmi(o, h, l, c, v, length=length, pmom=pmom, nmom=nmom, osc="rsi")
        for k in O.KEYS:
            assert same(r[k], q[k]), (i, length, pmom, nmom, k)
        check_invariants(r)
        assert first_value(r["rsi"]) == length
        assert not r["n_mom"][:length].any() and not r["p_mom"][:length + 1].any(), (i, length)


def test_osc_rsi_changes_the_signal_chain_only():
    """``osc="rsi"`` puts L23's rsi in L25's place as the line x that L31-L33 and L36 read, and changes nothing else.
    On walks, every key outside the signal chain has the same bits as under the default: the MFI and its two money
    flows (L24 still runs and nothing reads them), the two EMA call sites, the band, and the trace's gains, losses and
    L37 call site. The key ``rsi_mfi`` is the line, so it is the RSI bit for bit. The two conditions are the closed
    form on the trace's own rsi, and the signals are not the script's."""
    for seed, p0, vol in ((60, 1500.0, 2.0), (61, 30000.0, 100.0)):
        w = walk(2000, seed, p0, vol)
        a, b = O.rmi_trace(*w), O.rmi_trace(*w, osc="rsi")
        moved = changed(a, b)
        assert set(moved) <= set(SIGNAL_KEYS) and {"rsi_mfi", "p_mom", "n_mom", "BUY", "SELL"} <= set(moved), moved
        assert all(bits(a[k], b[k]) for k in FLOATS if k not in SIGNAL_KEYS)
        assert all(bits(a[k], b[k]) for k in ("gain", "loss", "e_sell", "de_sell"))
        assert bits(a["x"], a["rsi_mfi"]) and bits(b["x"], b["rsi"]) and not same(a["x"], b["x"])
        assert bits(b["rsi_mfi"], b["rsi"]) and bits(a["rsi_mfi"], (a["rsi"] + a["mf"]) / 2)
        p, n, _, _ = line_tests(b, "rsi")
        assert np.array_equal(b["p_mom"], p) and np.array_equal(b["n_mom"], n)
        p, n, _, _ = line_tests(a)                                   # and the default reads the average
        assert np.array_equal(a["p_mom"], p) and np.array_equal(a["n_mom"], n)
        assert O.events(a) != O.events(b)


def test_osc_rsi_reads_no_volume():
    """Does volume help? Under ``osc="rsi"`` the volume moves only ``upper``, ``lower`` and ``mf``. The same prices
    with random, constant, much larger or no volume give every other key bit for bit, the line ``rsi_mfi`` and every
    signal included. Under the script's average the volume moves the signals. With no volume at all, mf is 0 / 0 = na
    from bar 13 (both money flows are 0), so the average is na and the script never signals."""
    o, h, l, c, v = walk(2000, 62)
    n = c.size
    base = O.rmi_trace(o, h, l, c, v, osc="rsi")
    script = O.rmi(o, h, l, c, v)
    for vv in (np.ones(n), np.zeros(n), np.random.default_rng(63).integers(0, 10 ** 6, n).astype(np.float64)):
        r = O.rmi_trace(o, h, l, c, vv, osc="rsi")
        assert changed(r, base) == list(VOLUME_KEYS)
        assert all(bits(r[k], base[k]) for k in FLOATS + O.EXTRA_KEYS if k not in VOLUME_KEYS)
        assert all(same(r[k], base[k]) for k in BOOLS)
        assert O.events(O.rmi(o, h, l, c, vv)) != O.events(script)
    z = O.rmi(o, h, l, c, np.zeros(n))
    assert np.all(np.isnan(z["mf"][13:])) and np.all(np.isnan(z["rsi_mfi"])) and O.events(z) == []
    assert len(O.events(base)) > 10


def test_osc_rsi_hand_a_cross_of_the_rsi_alone():
    """Hand test 1's bars with a close of 1202 from bar 15 (``hand1(1202.0)``). The average is exactly 66.0 on bar 14,
    so the script has no BUY (hand test 1). The RSI is 36 on bar 14 (up 9, down 16), then a gain of 300:
      up[15] = 300 / 14 + 13 / 14 x 9 = 417 / 14 and down[15] = 13 / 14 x 16 = 208 / 14 (the loss term is -0.0)
      rsi[15] = 100 - 100 / (1 + 417 / 208) = 100 - 100 x 208 / 625 = 100 - 33.28 = 66.72
    with the EMA rising: a BUY on bar 15 under ``osc="rsi"``, the first bar a BUY can come on. Nothing else moves but
    the line itself, the key ``rsi_mfi`` (20 bars: no band yet, so no plotted line). A port reading the average in
    L31 alone would have no BUY here."""
    bars = hand1(1202.0)
    a, b = O.rmi(*bars), O.rmi(*bars, osc="rsi")
    assert (a["rsi"][14], a["mf"][14], a["rsi_mfi"][14]) == (36.0, 96.0, 66.0)
    up15 = (1.0 / 14) * 300.0 + (1.0 - 1.0 / 14) * 9.0
    down15 = (1.0 / 14) * -0.0 + (1.0 - 1.0 / 14) * 16.0
    assert (b["up"][15], b["down"][15]) == (up15, down15)
    assert b["rsi"][15] == 100.0 - 100.0 / (1.0 + up15 / down15) == pytest.approx(66.72, rel=1e-14)
    assert b["rsi"][15] == pytest.approx(float(100 - Fraction(100) / (1 + Fraction(417, 208))), rel=1e-14)
    assert b["de"][15] > 0 and np.all(b["rsi"][16:] > 66.0)
    assert O.events(a) == [] and O.events(b) == [(15, 1)]
    assert np.flatnonzero(b["p_mom"]).tolist() == [15] and not b["n_mom"].any()
    assert changed(a, b) == ["rsi_mfi", "p_mom", "positive", "BUY"] and bits(b["rsi_mfi"], b["rsi"])
    assert all(bits(a[k], b[k]) for k in FLOATS if k != "rsi_mfi")


def test_osc_rsi_hand_the_volume_moves_the_average_not_the_rsi():
    """Three hand cases where the average and the RSI part.

    * Hand test 1 with a volume of 9311 instead of 9312 on bar 10: upper[14] = 9311 x 902 = 8,398,522, below
      24 x lower[14] = 8,399,424, so mf[14] < 96 and the average is just below 66 on bar 14 (65.9998): the script
      BUYs on bar 15 (73.6). The RSI (36, then 50.8) never reaches 66: no BUY under ``osc="rsi"``. The prices are the
      same; the volume decides. A port reading the average in L32 alone would BUY on bar 15.
    * Hand test 6's flat closes with the tick on bar 21 (``hand6_flat(True)``): no close falls, so down = 0 and
      rsi = 100 from bar 14. The average crosses 66 on bar 21 (50 -> 99.4) because the MFI does: the script BUYs. The
      RSI never sits below 66 before bar 22: no BUY under ``osc="rsi"``.
    * Hand test 2 with no volume: both money flows are 0, mf is 0 / 0 = na from bar 13, and so is the average: the
      script has no SELL. The RSI is 0 on bars 14-18 with the EMA falling: the SELL on bar 14 under ``osc="rsi"``, as
      with any volume. A port reading the average in L36 would have no SELL."""
    o, h, l, c, v = hand1()
    v = v.copy()
    v[10] = 9311.0
    a, b = O.rmi(o, h, l, c, v), O.rmi(o, h, l, c, v, osc="rsi")
    assert a["upper"][14] == 9311.0 * 902.0 == 8398522.0 < 24 * a["lower"][14] == 8399424.0
    assert a["mf"][14] < 96.0 and 65.999 < a["rsi_mfi"][14] < 66.0 < a["rsi_mfi"][15]
    assert a["rsi"][14] == 36.0 and 50.0 < a["rsi"][15] < 51.0 and a["de"][15] > 0
    assert O.events(a) == [(15, 1)] and O.events(b) == []
    bars = hand6_flat(True)
    a, b = O.rmi(*bars), O.rmi(*bars, osc="rsi")
    assert np.all(a["rsi"][14:22] == 100.0) and np.all(a["down"][14:22] == 0.0)
    assert a["rsi_mfi"][20] == 50.0 and a["rsi_mfi"][21] > 99.0
    assert O.events(a) == [(21, 1)] and O.events(b) == [] and not b["p_mom"].any()
    o, h, l, c, v = hand2()
    z = np.zeros(c.size)
    a, b = O.rmi(o, h, l, c, z), O.rmi(o, h, l, c, z, osc="rsi")
    assert np.all((a["upper"][13:] == 0.0) & (a["lower"][13:] == 0.0)) and np.all(np.isnan(a["rsi_mfi"]))
    assert O.events(a) == [] and O.events(b) == [(14, -1)] == O.events(O.rmi(o, h, l, c, v, osc="rsi"))
    assert np.all(b["rsi"][14:19] == 0.0) and np.all(b["de"][14:19] < 0)


def test_osc_rsi_hand_the_sell_is_a_level_of_the_rsi():
    """Hand test 2 (closes 1100 - 5 t to bar 18, then 1100 and 1000). Under ``osc="rsi"``: rsi = 0 on bars 14-18 with
    the EMA falling, so n_mom holds on all five and the one SELL is on bar 14 (the first bar one can come on). Bar 19
    rises by 90 and bar 20 falls by 100:
      up[19] = 90 / 14 and down[19] = 13 / 14 x 5: rsi[19] = 100 - 100 / (1 + 90 / 65) = 100 - 6500 / 155 = 58.06
      up[20] = 13 / 14 x up[19] = 1170 / 196 and down[20] = 100 / 14 + 13 / 14 x down[19] = 2245 / 196:
      rsi[20] = 100 - 100 / (1 + 1170 / 2245) = 34.26
    (down[14] is the SMA of fourteen 5s, 4.999999999999999 as a double, so the rationals hold to rounding.) Bar 20 is
    an n_mom of the average (20.9 < 30) but not of the RSI (34.26 > 30). Under ``sell_test="cross"`` the RSI never
    crosses 30 from at or above (rsi[13] is na, and bar 20 stays above): no SELL."""
    o, h, l, c, v = hand2()
    a, b = O.rmi(o, h, l, c, v), O.rmi(o, h, l, c, v, osc="rsi")
    assert np.flatnonzero(a["n_mom"]).tolist() == [14, 15, 16, 17, 18, 20]
    assert np.flatnonzero(b["n_mom"]).tolist() == [14, 15, 16, 17, 18]
    assert O.events(a) == O.events(b) == [(14, -1)]
    assert np.all(b["rsi"][14:19] == 0.0) and np.all(b["de"][14:19] < 0)
    assert b["rsi"][19] == pytest.approx(float(100 - Fraction(6500, 155)), rel=1e-13)
    assert b["rsi"][20] == pytest.approx(float(100 - 100 / (1 + Fraction(1170, 2245))), rel=1e-13)
    assert a["rsi_mfi"][20] < 30.0 < b["rsi"][20] and b["de"][20] < 0
    assert O.events(O.rmi(o, h, l, c, v, osc="rsi", sell_test="cross")) == []


def test_osc_rsi_is_the_guarded_rsi_of_l23():
    """The RSI-only line is L23's rsi with its guards (the house ``tradeiq_ind.rsi``), not an unguarded RSI. On hand
    test 3's 60 flat bars both RSI averages are 0. L23 gives 100 there (down = 0 is tested first), and that is the
    line under ``osc="rsi"`` (the key ``rsi_mfi``); the script's average is na (mf = 0 / 0). Bar 60 falls by 5:
    up = 0 < down, so rsi = 0, with the EMA falling: the SELL on bar 60 under both lines. Under
    ``rsi_guard="reference"`` (trap 4) the line is 0 / 0 = na on the flat bars instead, and the SELL is the same."""
    bars = hand3()
    t = O.rmi_trace(*bars, osc="rsi")
    assert np.all((t["up"][14:60] == 0.0) & (t["down"][14:60] == 0.0)) and np.all(t["rsi_mfi"][14:60] == 100.0)
    assert np.all(np.isnan(O.rmi(*bars)["rsi_mfi"][14:60])) and bits(t["rsi_mfi"], t["rsi"])
    assert np.all(t["x"][14:60] == 100.0) and bits(t["x"], t["rsi"]) and same(t["rsi"], I.rsi(bars[3], 14))
    assert t["x"][60] == 0.0 and t["de"][60] < 0 and O.events(t) == O.events(O.rmi(*bars)) == [(60, -1)]
    g = O.rmi_trace(*bars, osc="rsi", rsi_guard="reference")
    assert np.all(np.isnan(g["x"][14:60])) and g["x"][60] == 0.0 and O.events(g) == [(60, -1)]


def test_osc_rsi_ties_at_the_levels():
    """The RSI exactly on a level: the tests stay strict under ``osc="rsi"``.

    * ``tie66``: rsi[14] = 66.0 exactly, then 74.0 with the EMA rising. No BUY on bar 15 (L31: 66 < 66 is false), and
      none later (the RSI stays at 74). ``buy_prev="le"`` BUYs on bar 15. The script's average (59.3 on bar 14, 63.1 on
      bar 15, then 87 when bar 2's fall leaves the MFI's 14-bar window and mf turns 100) BUYs on bar 16.
    * ``tie30``: rsi[14] = 30.0 exactly with the EMA falling. No n_mom on bar 14 (L36: 30 < 30 is false); rsi[15] =
      26.0: the SELL on bar 15. Under ``sell_test="cross"`` the tie counts as "at or above" on the bar before: the SELL
      on bar 15 too, with n_mom on bar 15 only.
    * An EMA that stops moving (``hand6_stuck``: de exactly 0 on 92 bars while rsi = 0): no n_mom on those bars under
      ``osc="rsi"`` either."""
    b = O.rmi(*tie66(), osc="rsi")
    assert (b["up"][14], b["down"][14], b["rsi"][14]) == (16.5, 8.5, 66.0)
    assert np.all(b["rsi"][15:] == 74.0) and np.all(b["de"][1:] > 0)
    assert not b["p_mom"].any() and not b["n_mom"].any() and O.events(b) == []
    le = O.rmi(*tie66(), osc="rsi", buy_prev="le")
    assert np.flatnonzero(le["p_mom"]).tolist() == [15] and O.events(le) == [(15, 1)]
    a = O.rmi(*tie66())
    assert a["rsi_mfi"][14] == pytest.approx((66 + float(100 - Fraction(100) / (1 + Fraction(1231, 1112)))) / 2,
                                             rel=1e-14)
    assert a["rsi_mfi"][15] < 66.0 and (a["lower"][16], a["mf"][16], a["rsi_mfi"][16]) == (0.0, 100.0, 87.0)
    assert O.events(a) == [(16, 1)]
    s = O.rmi(*tie30(), osc="rsi")
    assert (s["up"][14], s["down"][14], s["rsi"][14]) == (1.5, 3.5, 30.0)
    assert np.all(s["de"][2:] < 0) and np.all(s["rsi"][15:] == 26.0)
    assert np.flatnonzero(s["n_mom"]).tolist() == [15, 16, 17, 18, 19] and O.events(s) == [(15, -1)]
    x = O.rmi(*tie30(), osc="rsi", sell_test="cross")
    assert np.flatnonzero(x["n_mom"]).tolist() == [15] and O.events(x) == [(15, -1)]
    st = O.rmi(*hand6_stuck(), osc="rsi")
    zero = np.flatnonzero((st["de"] == 0.0) & (np.arange(st["de"].size) >= 20))
    assert zero.size == 92 and np.all(st["rsi"][20:] == 0.0) and not st["n_mom"][zero].any()
    assert np.array_equal(st["n_mom"][20:], st["de"][20:] < 0) and O.events(st) == [(20, -1)]


def test_osc_rsi_warm_up():
    """The RSI-only line's warm-up is the RSI's. Under the defaults every key's first bar is unchanged (``FIRST``), and
    n_mom can first hold on bar 14 and p_mom on bar 15, as with the average (hand test 2's SELL on bar 14,
    ``hand1(1202.0)``'s BUY on bar 15; PREREG 3.5 gives RMI-R the RMI's W = 77). Under ``rma_seed="first"`` the RSI
    starts on bar 1 and the average on bar 13 (the MFI's first value): on closes falling by 10 a bar, rsi[1] = 0
    (up = 0, down = 10) with the EMA falling, so the RSI-only line SELLs on bar 1 and the script on bar 13. Under the
    SMA seed both SELL on bar 14."""
    for seed, p0, vol in ((64, 1500.0, 2.0), (65, 30000.0, 100.0)):
        r = O.rmi_trace(*walk(400, seed, p0, vol), osc="rsi")
        for k, f in FIRST.items():
            assert first_value(r[k]) == f, k
            assert np.all(np.isfinite(r[k][f:])), k
        assert first_value(r["x"]) == 14
        ev = O.events(r)
        assert ev and first_value(r["RWMA"]) == max(49, ev[0][0])
        assert not r["p_mom"][:15].any() and not r["n_mom"][:14].any()
    falling = from_close(1000.0 - 10.0 * np.arange(20))
    f = O.rmi_trace(*falling, osc="rsi", rma_seed="first")
    assert first_value(f["x"]) == 1 and (f["up"][1], f["down"][1], f["rsi"][1]) == (0.0, 10.0, 0.0) and f["de"][1] < 0
    assert O.events(f) == [(1, -1)]
    g = O.rmi_trace(*falling, rma_seed="first")
    assert first_value(g["x"]) == 13 and O.events(g) == [(13, -1)]
    assert O.events(O.rmi(*falling, osc="rsi")) == O.events(O.rmi(*falling)) == [(14, -1)]
    o, h, l, c, v = walk(400, 66)                                    # other lengths: the line from bar ``length``
    for length in (1, 5, 30):
        r = O.rmi_trace(o, h, l, c, v, length=length, osc="rsi")
        assert first_value(r["x"]) == length and not r["n_mom"][:length].any(), length
        assert not r["p_mom"][:length + 1].any(), length


def test_osc_rsi_short_series():
    """Series of 0 to 50 bars under ``osc="rsi"``: the contract's keys and lengths, and every value equal to the full
    series' (no look-ahead at the start either). The hand bars cut just before and just after their signal."""
    o, h, l, c, v = walk(60, 67)
    full = O.rmi_trace(o, h, l, c, v, osc="rsi")
    for n in (0, 1, 2, 13, 14, 15, 16, 30, 50):
        r = O.rmi_trace(o[:n], h[:n], l[:n], c[:n], v[:n], osc="rsi")
        assert tuple(r) == O.KEYS + O.EXTRA_KEYS and all(len(x) == n for x in r.values()), n
        assert all(same(r[k], full[k][:n]) for k in O.KEYS + O.EXTRA_KEYS), n
    for bars, want in ((hand1(1202.0), {15: [], 16: [(15, 1)]}), (hand2(), {14: [], 15: [(14, -1)]}),
                       (tie30(), {15: [], 16: [(15, -1)]})):
        for n, ev in want.items():
            assert O.events(O.rmi(*(x[:n] for x in bars), osc="rsi")) == ev, n


@pytest.mark.parametrize("seed, p0, vol", [(68, 1500.0, 2.0), (69, 30000.0, 100.0)])
def test_osc_rsi_truncation_invariance(seed, p0, vol):
    """Under ``osc="rsi"`` the outputs up to bar T are those of the bars up to T, at the warm-up's edges and around
    the first signals."""
    o, h, l, c, v = walk(700, seed, p0, vol)
    full = O.rmi_trace(o, h, l, c, v, osc="rsi")
    ev = [t for t, _ in O.events(full)]
    cuts = sorted({0, 1, 13, 14, 15, 49, 350, 699} | set(ev[:4]) | {t - 1 for t in ev[:4]})
    for T in cuts:
        part = O.rmi_trace(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], v[:T + 1], osc="rsi")
        for k in O.KEYS + O.EXTRA_KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)


@pytest.mark.parametrize("reading", ALTERNATIVES, ids=lambda r: f"{r[0]}={r[1]}")
def test_osc_rsi_composes_with_every_reading(reading):
    """Each alternative reading (and ``momentum=4``) with ``osc="rsi"``. The two conditions are the reading's tests on
    the trace's own rsi; under v6's lazy ``and`` each EMA call site runs exactly where the RSI's operands before it
    hold. The state machine's invariants hold. Every key outside the signal chain has the same bits as under the same
    reading with the script's average (under the lazy ``and`` the EMA call sites aside, since they run on other
    bars)."""
    k, val = reading
    sig = set(SIGNAL_KEYS) | ({"e", "de"} if k == "lazy_and" else set())
    same_extra = [x for x in ("gain", "loss", "e_sell", "de_sell") if not (k == "lazy_and" and x.endswith("_sell"))]
    tests = dict(buy_prev=val if k == "buy_prev" else "lt", sell_test=val if k == "sell_test" else "level")
    for w in (walk(1500, 70), walk(1500, 71, 30000.0, 100.0)):
        a, b = O.rmi_trace(*w, **{k: val}), O.rmi_trace(*w, osc="rsi", **{k: val})
        p, n, first3, below = line_tests(b, "rsi", **tests)
        assert np.array_equal(b["p_mom"], p) and np.array_equal(b["n_mom"], n)
        if k == "lazy_and":
            assert np.array_equal(~np.isnan(b["e"]), first3) and np.array_equal(~np.isnan(b["e_sell"]), below)
        check_invariants(b, start=val if k == "start_state" else "none")
        assert set(changed(a, b)) <= sig, changed(a, b)
        assert all(bits(a[x], b[x]) for x in FLOATS if x not in sig)
        assert all(bits(a[x], b[x]) for x in same_extra) and bits(b["x"], b["rsi"])


def test_osc_rsi_each_operand_reads_the_rsi():
    """The sharpness of the reading: for each of the four operands that read the line, bars on which a port that left
    the average there (and read the RSI in the other three) gives other values.

    * L31, the bar before: ``hand1(1202.0)``. The average is exactly 66.0 on bar 14, the RSI 36: with the average
      there, no BUY on bar 15.
    * L32, this bar against pmom: hand test 1. The RSI is 36 then 50.8 and the average 73.6 on bar 15: with the
      average there, a BUY on bar 15.
    * L33, this bar against nmom: with pmom = 50 below nmom = 60 (L33 binds only then), hand test 1's bar 15 has the
      RSI at 50.8 (above 50, not above 60) and the average at 73.6: with the average there, a BUY on bar 15.
    * L36, the SELL level: hand test 2 with no volume. The average is na everywhere and the RSI is 0 on bars 14-18:
      with the average there, no SELL (and with volume, an n_mom on bar 20).
    Each line states the RSI-only line's events and what the average there would see."""
    a = O.rmi(*hand1(1202.0), osc="rsi")
    assert a["rsi"][14] == 36.0 and O.events(a) == [(15, 1)]
    assert O.rmi(*hand1(1202.0))["rsi_mfi"][14] == 66.0                  # L31 on the average: 66 < 66 fails
    b = O.rmi(*hand1(), osc="rsi")
    assert O.events(b) == [] and b["rsi"][15] < 66.0 < O.rmi(*hand1())["rsi_mfi"][15] and b["de"][15] > 0
    c3 = O.rmi(*hand1(), osc="rsi", pmom=50, nmom=60)
    avg = O.rmi(*hand1(), pmom=50, nmom=60)
    assert 50.0 < c3["rsi"][15] < 60.0 < avg["rsi_mfi"][15] and c3["rsi"][14] < 50.0 and c3["de"][15] > 0
    assert O.events(c3) == [] and not c3["p_mom"].any()
    o, h, l, c, v = hand2()
    z = np.zeros(c.size)
    d = O.rmi(o, h, l, c, z, osc="rsi")
    assert O.events(d) == [(14, -1)] and np.all(np.isnan(O.rmi(o, h, l, c, z)["rsi_mfi"]))
    assert not O.rmi(o, h, l, c, v, osc="rsi")["n_mom"][20] and O.rmi(o, h, l, c, v)["n_mom"][20]


# ───────────────────────────── 7. the real bars (to 2026-11-13) ─────────────────────────────

END = "2026-11-13"                                   # exclusive: load3's own end before both freezes, written out
TFS = ("1H", "4H", "1D")
CLAIMS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")  # PREREG 6.11: the claim markets, their 4H bars (5.6)
SERIES = {"XAUUSDm": TFS, "BTCUSDm": TFS, **{s: ("4H",) for s in CLAIMS}}
FIRST_MONTH = {"XAUUSDm": (2016, 1), "BTCUSDm": (2018, 1), "EURUSDm": (2017, 11), "GBPUSDm": (2017, 11),
               "USDJPYm": (2017, 11), "USTECm": (2020, 6)}                    # PREREG 2.1: each store's first month


def check(ok, what) -> None:
    """A real-bar check, reported as pass or fail only (PREREG 3.4; 11, item 9): ``what`` names the series and the
    check, never a value, a bar or a count. (A bare ``assert`` on arrays would let pytest print them on a failure.)"""
    if not bool(ok):
        pytest.fail(f"real bars, failed: {what}", pytrace=False)


def holds(f, *args, **kw) -> bool:
    """Whether a check made of bare asserts (``check_invariants``) passes, without its message: on the real bars a
    failure is reported by ``check`` (pass or fail), never with the arrays an assert would print."""
    try:
        f(*args, **kw)
    except AssertionError:
        return False
    return True


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per market, its bars from its data start to 2026-11-13 00:00 UTC (exclusive) through study 4's shim,
    ``tradeiq3_market.load3(symbol, end=END)`` and ``Context3(mk).bars(tf)`` (gold and BTC 1H / 4H / 1D, the claim
    markets 4H), with the volumes ``Context3`` serves: every market's tick volume, and BTC's Binance volume of the
    klines ``load3`` set (PREREG 2.3). Only the arrays the tests read are kept; one market's M1 bars are in memory at
    a time."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
                months = set(store.available_months(symbol))
                if (2026, 11) not in months or FIRST_MONTH[symbol] not in months:
                    pytest.skip(f"the tick store of {symbol} is not on this machine")
                try:
                    mk = T3.load3(symbol, end=END)
                except FileNotFoundError:
                    pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
                ctx = T3.Context3(mk)
                rows = {}
                for tf in SERIES[symbol]:
                    b = ctx.bars(tf)
                    vols = {"tick": np.array(ctx.volume(tf, "tick"), dtype=np.float64)}
                    if symbol.startswith("BTC"):
                        vols = {"binance": np.array(ctx.volume(tf), dtype=np.float64), **vols}
                    rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(),
                                  c=b.c.copy(), complete=b.complete.copy(), vols=vols)
                del ctx, mk
            cache[symbol] = rows
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm", *CLAIMS])
def test_real_bars(symbol, real):
    """Port B on the real bars, with every volume source, each check reported as pass or fail only: the vectorised
    formulation bit for bit under both lines (``osc``); the state machine's invariants; the first values; mf na only
    where both money flows are 0; every other float finite from its first value; a plausible number of signals a year;
    the outputs at a cut inside `dv` equal to the full series' (no look-ahead); and the claims of the docstring's "What
    the readings change on our bars": no tie at the levels, no flat EMA, never both RSI averages 0, the loss series'
    -0.0 changes no bit, and the EMA's SMA seed changes no event and nothing from bar 100. Under ``osc="rsi"`` the line
    is study 1's RSI(14) bit for bit, and a constant volume (the rule module's call) moves only the MFI's three keys."""
    try:
        _real_bars(symbol, real(symbol))
    except (pytest.skip.Exception, pytest.fail.Exception):
        raise
    except Exception as e:  # noqa: BLE001 - an error message could name a bar or a value: its type only
        kind = type(e).__name__
    else:
        return
    raise pytest.fail.Exception(f"real bars, raised {kind}: {symbol}", pytrace=False) from None


def _real_bars(symbol, rows):
    z = T3.s_of(END)
    T = T3.s_of("2021-06-15 12:00")
    for tf, b in rows.items():
        check(int(b.tc[-1]) <= z and bool(b.complete.all()), (symbol, tf, "nothing after 2026-11-13"))
        for source, vol in b.vols.items():
            what = (symbol, tf, source)
            r = O.rmi(b.o, b.h, b.l, b.c, vol)
            q = np_rmi(b.o, b.h, b.l, b.c, vol)
            check(all(same(r[k], q[k]) for k in O.KEYS), (what, "the vectorised formulation"))
            check(holds(check_invariants, r), (what, "the invariants"))
            check(all(first_value(r[k]) == f for k, f in FIRST.items()), (what, "the first values"))
            # mf (and rsi_mfi) is na only where both sums are 0; the other keys are numbers from their first bar
            check(np.array_equal(np.isnan(r["mf"][13:]), (r["upper"][13:] == 0) & (r["lower"][13:] == 0)),
                  (what, "mf na only where both money flows are 0"))
            check(all(np.all(np.isfinite(r[k][FIRST[k]:])) for k in FLOATS
                      if k not in ("mf", "rsi_mfi", "RWMA", "max", "min")), (what, "finite from the first value"))
            years = (int(b.tc[-1]) - int(b.t[0])) / (365.25 * 86400)
            per_year = len(O.events(r)) / years
            check({"1H": 20 <= per_year <= 200, "4H": 5 <= per_year <= 60, "1D": 0.5 <= per_year <= 15}[tf],
                  (what, "the signals a year"))
            i = int(np.searchsorted(b.tc, T, side="right")) - 1                    # a cut at one T, inside dv
            part = O.rmi(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1], vol[:i + 1])
            check(all(same(part[k], r[k][:i + 1]) for k in O.KEYS), (what, "the cut"))
            # the oracle's "What the readings change on our bars": no ties, so readings 4 and 6 cannot bite; the
            # loss series' -0.0 changes no bit; the EMA's SMA seed changes nothing from bar 100 and no event
            check(not np.any(r["rsi_mfi"] == 66.0) and not np.any(r["rsi_mfi"] == 30.0), (what, "no tie at a level"))
            check(not np.any(r["de"][1:] == 0.0), (what, "no flat EMA"))
            check(not np.any((r["up"][14:] == 0.0) & (r["down"][14:] == 0.0)), (what, "never both averages 0"))
            alt = O.rmi(b.o, b.h, b.l, b.c, vol, loss="max_neg")
            check(all(bits(alt[k], r[k]) for k in FLOATS) and all(same(alt[k], r[k]) for k in BOOLS),
                  (what, "the loss series' -0.0"))
            sma = O.rmi(b.o, b.h, b.l, b.c, vol, ema_seed="sma")
            check(O.events(sma) == O.events(r) and all(same(sma[k][100:], r[k][100:]) for k in O.KEYS),
                  (what, "the EMA's SMA seed"))
            # RMI-R's line (osc="rsi", PREREG 6.3): the vectorised formulation, the house RSI(14), the invariants,
            # the cut, and a constant volume of 1 (the rule module's call) moving the MFI's three keys only
            s = O.rmi(b.o, b.h, b.l, b.c, vol, osc="rsi")
            check(all(same(s[k], q2) for k, q2 in np_rmi(b.o, b.h, b.l, b.c, vol, osc="rsi").items()),
                  (what, "osc=rsi: the vectorised formulation"))
            check(bits(s["rsi_mfi"], I.rsi(b.c, 14)) and bits(s["rsi_mfi"], s["rsi"]), (what, "osc=rsi: the line"))
            check(holds(check_invariants, s) and len(O.events(s)) > 0, (what, "osc=rsi: the invariants"))
            part = O.rmi(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1], vol[:i + 1], osc="rsi")
            check(all(same(part[k], s[k][:i + 1]) for k in O.KEYS), (what, "osc=rsi: the cut"))
            one = O.rmi(b.o, b.h, b.l, b.c, np.ones(b.c.size), osc="rsi")
            check(all(bits(one[k], s[k]) for k in FLOATS if k not in VOLUME_KEYS)
                  and all(same(one[k], s[k]) for k in BOOLS), (what, "osc=rsi: no volume moves the line"))
