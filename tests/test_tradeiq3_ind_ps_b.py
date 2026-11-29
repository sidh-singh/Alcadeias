"""
Port B (the oracle) of Precision Sniper [WillyAlgoTrader] v2.3.0, ``tests/tradeiq3_oracle_ps.py`` (TradeIQ study 4,
key ``ps``; the spec is ``backtest_results/tradeiq_supertrend/survey/spec_sniper.md``).

0. The contract: the signature and its defaults (the script's inputs, L34-L82), the keys, their dtypes, the inputs
   refused (the script's run-time checks, L140-L164, and what the transcription does not port).
1. The spec's hand-checkable cases H1-H13 (section 13), each on bars built by hand. The engine cases use a
   "loose" configuration whose EMA and RMA weights are powers of two (EMA 3 / 7 / 15, RSI and ATR 4), so that every
   EMA and ATR value on the event bars is exact and stated in the test as a literal; the gate is opened (no score, no
   volatility skip, an RSI band wider than 0-100) so that only the crossover, the momentum, the plan and the model
   trade decide.
2. One test per trap of the spec's section 12 that the cases above do not already cover.
3. Cross-checks on random walks: the indicator lines against an independent numpy formulation (to rounding); the
   factors, the evidence, the grades, the plan and the gate of both sides recomputed at every bar from the output
   series; the engine's invariants (the labels, the candidates, the exits, the Trade object's fields from bar to bar,
   the re-entries, the trap-1 stream); and the alternative readings' keywords.
4. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed.
5. Real bars (opt-in: only with TRADEIQ3_REAL_PORTS=1, through the agents' memory lock, PREREG 3.6; skipped
   otherwise, before the store is touched, and when the tick store is absent):

       zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 python3 -m pytest -q \\
           tests/test_tradeiq3_ind_ps_b.py -k real_bars

   XAUUSDm and BTCUSDm, 1H / 4H / 1D, from the shim (PREREG 3.3): ``tradeiq3_market.load3(symbol,
   end="2026-11-13")`` and ``Context3(mk).bars(tf)``, from each data start (nothing at or after 2026-11-13 00:00 UTC
   is loaded), with the volume of ``Context3.volume`` (gold tick volume, BTC Binance volume from the klines load3 set;
   BTC's tick volume as the second reading): it runs, the contract and the invariants hold, a cut at one T changes
   nothing before it. Indicator values and event counts only: no profit or loss is computed. The test reads bars
   before 2021-01-01, so it reports pass or fail only, with the name of the step that failed (PREREG 3.4, 11 item 9;
   ``real_step``, whose failure has no traceback and is not chained to the error; never ``--full-trace``).

Port A (``backtesting/research/tradeiq3_ind_ps.py``) is not imported; its code was not read, only its module
docstring's contract (the key names, their dtypes, the keyword names), which port B follows; the two are compared
later.
Line numbers L... are those of the plain-text copy of the owner's script (third-party code, cited, never copied).
"""

from __future__ import annotations

import contextlib
import inspect
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_ps as O  # noqa: E402

nan = math.nan
HOUR, DAY = 3600, 86400
MON_2024 = 1704067200                     # 2024-01-01 00:00 UTC, a Monday

# the "loose" configuration of the engine cases: EMA alphas 1/2, 1/4, 1/8, RMA alpha 1/4, an open gate
LOOSE = dict(tf_seconds=HOUR, mintick=1.0, preset="Custom", ema_fast=3, ema_slow=7,
             ema_trend=15, rsi_len=4, atr_len=4, sl_mult=1.0, min_score=0, hide_c=False,
             vol_mode="Off", rsi_band=60.0, warmup_mult=2, start=0, structure=False)
# warm-up of LOOSE: max(15 * 2, 4 + 42) = 46 bars; flat bars at 100 with high 101 / low 99 give an ATR of exactly 2
FLAT = [(100.0, 101.0, 99.0, 100.0)] * 60
UP = (100.0, 101.0, 100.0, 101.0)         # bar 60 of most cases: the bull cross (fast 100.5 > slow 100.25)


# ───────────────────────────── helpers ─────────────────────────────

def arrays(rows):
    a = np.asarray(rows, dtype=np.float64)
    return a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(), a[:, 3].copy()


def run(rows, v=None, t0=MON_2024 - 60 * HOUR, **kw):
    """O.ps on hand-made rows (o, h, l, c), with LOOSE overridden by ``kw``; bar i opens at t0 + i * tf."""
    p = {**LOOSE, **kw}
    o, h, l, c = arrays(rows)
    t = t0 + p["tf_seconds"] * np.arange(len(rows), dtype=np.int64)
    return O.ps(o, h, l, c, v, t=t, **p)


def same(a, b) -> bool:
    """Bit-for-bit equality (NaN equal to NaN), dtypes and shapes included."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True) and np.array_equal(np.isnan(a), np.isnan(b)))
    return bool(np.array_equal(a, b))


def walk(n, seed, p0=2000.0, vol=2.0, tick=0.001, with_volume=True):
    """A random walk with wicks and a few gaps, every price a tick multiple k / 10^digits (as a quote is)."""
    rng = np.random.default_rng(seed)
    c = p0 + np.cumsum(rng.normal(0.0, vol, n))
    o = np.r_[p0, c[:-1]] + rng.normal(0.0, vol / 4, n) * (rng.random(n) < 0.05)
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    scale = round(1 / tick)
    q = [np.round(x * scale) / scale for x in (o, h, l, c)]
    v = rng.integers(20, 400, n).astype(np.float64) if with_volume else None
    return q[0], q[1], q[2], q[3], v


def walk_run(n, seed, tf=HOUR, p0=2000.0, vol=2.0, tick=0.001, with_volume=True, **kw):
    o, h, l, c, v = walk(n, seed, p0, vol, tick, with_volume)
    t = MON_2024 - 2000 * DAY + tf * np.arange(n, dtype=np.int64)
    p = dict(tf_seconds=tf, mintick=tick, start=0)
    p.update(kw)
    return O.ps(o, h, l, c, v, t=t, **p), (o, h, l, c, v, t)


def ema_first(x, n):
    a = 2.0 / (n + 1)
    out, prev = [], None
    for v in x:
        prev = v if prev is None else a * v + (1 - a) * prev
        out.append(prev)
    return np.array(out)


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_signature_defaults_keys_dtypes():
    sig = inspect.signature(O.ps)
    params = list(sig.parameters)
    assert params[:5] == ["o", "h", "l", "c", "v"]
    assert all(sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY for k in params[5:])
    d = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    script = dict(source="Close", preset="Auto", htf_mode="Soft score", htf="", vwap_mode="Auto",
                  warmup_mult=3, start=1577836800, end=4102444800, ema_fast=9, ema_slow=21,
                  ema_trend=55, rsi_len=13, min_score=5, grade_filter="All", hide_c=True,
                  vol_mode="Skip Signals", vol_threshold=1.3, vol_widen=1.5, evidence_model="v2 decorrelated",
                  max_reentries=1, confirm_window=0, max_extension=0.0, atr_len=14, sl_mult=1.5,
                  tp1_mult=1.0, tp2_mult=2.0, tp3_mult=3.0, tp1_pct=0.0, tp2_pct=0.0, trail=True,
                  full_tp3=True, structure=True, swing_lookback=10, cap_floor_atr=2.0,
                  structure_policy="Cap and flag", min_risk_ticks=2, positive_only=True, session_mode="Info only",
                  session_hours="0000-0000", session_days="1234567", session_tz="Etc/UTC")
    readings = dict(ema_seed="first", dmi_tr0="na", dmi_tie="zero", htf_align="open", vwap_anchor=None,
                    tick_math="ticks", rsi_band=None, score_eps=1e-9, engine=True, first_bar_index=0)
    data = dict(v=None, t=None, tc=None, tf_seconds=None, mintick=None, htf_bars=None)
    assert d == {**data, **script, **readings}
    assert O.START_DEFAULT == 1577836800 and O.END_DEFAULT == 4102444800        # 2020-01-01 / 2100-01-01 UTC
    assert O.parse_time("2020-01-01") == O.START_DEFAULT and O.parse_time("2100-01-01 00:00") == O.END_DEFAULT
    r, _ = walk_run(400, 1)
    assert tuple(r) == O.KEYS and len(set(O.KEYS)) == len(O.KEYS)
    groups = (O.FLOAT_KEYS, O.BOOL_KEYS, O.INT8_KEYS, O.UINT8_KEYS)
    assert sum(len(g) for g in groups) == len(O.KEYS) == 105 and set().union(*groups) == set(O.KEYS)
    for k in O.KEYS:
        assert r[k].shape == (400,) and r[k].dtype == O.DTYPES[k], k
    assert O.KEYS[:3] == ("ema_fast", "ema_slow", "ema_trend") and O.KEYS[-1] == "cancel_event"
    assert O.UINT8_KEYS == ("bull_factors", "bear_factors")
    for side in ("long", "short"):
        assert [k for k in O.KEYS if k.startswith("plan_") and k.endswith(side)] == [
            f"plan_{x}_{side}" for x in ("stop", "risk", "tp1", "tp2", "tp3", "capped", "valid", "origin")]
    e = O.ps([], [], [], [], t=[], tf_seconds=HOUR, mintick=0.001)
    assert tuple(e) == O.KEYS and all(e[k].size == 0 and e[k].dtype == O.DTYPES[k] for k in O.KEYS)


def test_inputs_refused_and_left_alone():
    o, h, l, c, v = walk(200, 2)
    t = MON_2024 + HOUR * np.arange(200)
    keep = [x.copy() for x in (o, h, l, c, v)]
    base = dict(t=t, tf_seconds=HOUR, mintick=0.001)
    O.ps(o, h, l, c, v, **base)
    assert all(same(a, b) for a, b in zip(keep, (o, h, l, c, v)))

    def bad(**kw):
        with pytest.raises(ValueError):
            O.ps(o, h, l, c, v, **{**base, **kw})

    bad(ema_fast=21, ema_slow=21, preset="Custom")      # L149-L150: fast < slow < trend
    bad(tp1_mult=2.0)                                                      # L151-L152: TP1 < TP2 < TP3
    bad(tp1_pct=60.0, tp2_pct=40.0)                                        # L153-L154: TP1% + TP2% < 100
    bad(start="2030-01-01", end="2025-01-01")                  # L155-L156
    bad(htf="60", htf_bars=dict(t=t, tc=t + HOUR, o=o, h=h, l=l, c=c))   # L157-L158: strictly higher
    bad(htf="240")                                                   # the higher bars are needed
    bad(session_days="1238")                                               # L159-L160
    bad(session_hours="9:30-16:00")                                        # L161-L162
    O.ps(o, h, l, c, v, session_hours="1700-1600", **base)               # an overnight session runs (reading 11)
    bad(dmi_tr0="true")
    bad(htf_align="later")
    bad(mintick=1e-9)                                                         # L143-L144: tick >= 1e-8
    bad(mintick=None)
    bad(tf_seconds=0)                                                      # L147-L148
    bad(tf_seconds="hourly")
    assert same(O.ps(o, h, l, c, v, **{**base, "tf_seconds": "1H"})["signal"],
                O.ps(o, h, l, c, v, **base)["signal"])                     # a name: "1H" = 3600 s
    bad(tf_seconds=None)
    bad(t=None)
    bad(t=t[::-1].copy())                                                  # times must increase
    bad(preset="Turbo")
    bad(tick_math="decimal")
    bad(vwap_anchor=np.ones(5, bool))
    with pytest.raises(ValueError):
        O.ps(o, h, l, c + 0.0004, v, **base)                               # not a tick multiple ("ticks")
    O.ps(o, h, l, c + 0.0004, v, tick_math="float", **base)                # the float reading takes any price
    with pytest.raises(ValueError):
        cc = c.copy()
        cc[7] = nan
        O.ps(o, h, l, cc, v, **base)
    with pytest.raises(ValueError):
        O.ps(o, h, l, c[:-1], v, **base)


# ───────────────────────────── 1. the spec's cases H1-H13 ─────────────────────────────

def test_h1_profile_auto_preset_and_vwap():
    """Auto at 300, 900, 3600, 7200, 14400, 86400 s: Scalping, Default, Default, Conservative, Swing, Swing (L130;
    4H is Swing, trap 2). The VWAP (and its point) is used intraday only (L214, L243)."""
    got = [O.preset_of("Auto", s) for s in (300, 900, 3600, 7200, 14400, 86400)]
    assert got == ["Scalping", "Default", "Default", "Conservative", "Swing", "Swing"]
    assert O.preset_of("Auto", 14399) == "Conservative" and O.preset_of("Auto", 301) == "Default"
    assert O.profile("Swing") == (13, 34, 89, 21, 20, 6, 2.5)
    assert O.profile("Default") == (9, 21, 55, 13, 14, 5, 1.5)
    assert O.profile("Custom", 4, 8, 16, 5, 6, 3, 1.1) == (4, 8, 16, 5, 6, 3, 1.1)
    assert O.preset_of("Crypto 24/7", 3600) == "Crypto 24/7"
    for tf, want in ((HOUR, 7.0), (4 * HOUR, 7.0), (DAY, 6.0)):            # with volume: 5 + 1 + (1 intraday)
        r, _ = walk_run(300, 3, tf=tf)
        assert np.all(r["score_max"] == want), tf
    r, _ = walk_run(300, 3, tf=HOUR, preset="Crypto 24/7")           # Auto VWAP is off for Crypto 24/7
    assert np.all(r["score_max"] == 6.0)
    r, _ = walk_run(300, 3, tf=HOUR, vwap_mode="Off")
    assert np.all(r["score_max"] == 6.0)
    r, _ = walk_run(300, 3, tf=DAY, vwap_mode="On")                        # "On" is intraday only
    assert np.all(r["score_max"] == 6.0)


def test_h2_evidence_thresholds():
    """Spec H2 and section 3: an evidence equal to ratio x max passes (0.6 x 5 = 3.0 exactly); the minimum whole
    counts are 4 of 7 (1H), 5 of 7 (4H), 4 of 6 (1D), 5 of 7 (2H)."""
    def code(evidence, ratio, score_max, eps=1e-9):
        return O.gate_code(1, ready=True, date_allowed=True, session_allowed=True, vol_mode="Skip Signals",
                           high_vol=False, momentum=True, rsi=55.0, rsi_upper=70.0, rsi_lower=30.0,
                           htf_enabled=False, htf_mode="Soft score", htf_bias=0, evidence=evidence,
                           required_ratio=ratio, score_max=score_max, plan_valid=True,
                           structure_policy="Cap and flag", capped=False, max_extension=0.0, close=1.0,
                           ema_fast=1.0, atr=1.0, score_eps=eps)
    assert 0.6 * 5 == 3.0
    assert code(3.0, 0.6, 5.0) == 0 and code(2.0, 0.6, 5.0) == 8
    assert code(4.0, 0.6, 7.0) == 8 and code(5.0, 0.6, 7.0) == 0            # 4H Swing: 4.2
    for ratio, mx, need in ((O.required_ratio_of(5, True, "All"), 7.0, 4),   # 1H Default: 3.5
                            (O.required_ratio_of(6, True, "All"), 7.0, 5),   # 4H Swing: 4.2
                            (O.required_ratio_of(6, True, "All"), 6.0, 4),   # 1D Swing: 3.5999999999999996
                            (O.required_ratio_of(7, True, "All"), 7.0, 5)):  # 2H Conservative: 4.8999999999999995
        assert code(float(need), ratio, mx) == 0 and code(float(need - 1), ratio, mx) == 8
    # the ratio (L279): Hide C lifts every preset to 0.5; the grade filter to 0.8 / 0.65
    assert O.required_ratio_of(4, True, "All") == 0.5 and O.required_ratio_of(4, False, "All") == 0.4
    assert O.required_ratio_of(5, True, "A+ Only") == 0.8 and O.required_ratio_of(5, True, "A+ and A") == 0.65
    assert O.required_ratio_of(7, True, "A+ and A") == 0.7


def test_h3_tick_rounding():
    """Spec H3 (tick 0.001): the 1e-8 nudge of roundDown / roundUp (L186-L187)."""
    px = O.TickPrices(0.001)
    assert px.round_down(1999.9999999999998) == 2000000 and px.fl(2000000) == 2000.0
    assert math.floor(1999.9999999999998 / 0.001) == 1999999                # without the nudge: 1999.999
    assert px.round_up(2000.0000000000002) == 2000000
    assert math.ceil(2000.0000000000002 / 0.001) == 2000001                  # without the nudge: 2000.001
    assert px.round_down(1999.9995) == 1999999 and px.fl(1999999) == 1999.999
    # round_to_mintick, ties up: these decimal halves divide to exact halves in float64 and round up
    assert 2000.0005 / 0.001 == 2000000.5 and px.rtm(2000.0005) == 2000001
    assert 0.0015 / 0.001 == 1.5 and px.rtm(0.0015) == 2 and px.rtm(2000.0015) == 2000002
    assert px.rtm(2000.00049) == 2000000 and px.rtm(1999.99951) == 2000000
    fp = O.FloatPrices(0.001)
    assert fp.round_down(1999.9999999999998) == 2000000 * 0.001
    # the float of k ticks is the double nearest to the decimal k * tick for any decimal tick m / 10^d, not k * tick
    # (reconciliation, 29 Nov 2026): 6704 ticks of 0.3 are 2011.2, while 6704 * 0.3 is 2011.1999999999998
    from fractions import Fraction
    for tick, k in ((0.3, 6704), (0.03, 66655), (0.75, 2681), (0.25, 8001), (0.05, 40001), (0.001, 1999999),
                    (0.01, 9876543), (0.00001, 108765)):
        px3 = O.TickPrices(tick)
        assert px3.fl(k) == float(Fraction(k) * Fraction(str(tick))), (tick, k)
    assert O.TickPrices(0.3).fl(6704) == 2011.2 and 6704 * 0.3 != 2011.2
    with pytest.raises(ValueError):                    # not a decimal of at most 12 digits (to 1e-9 relative)
        O.TickPrices(math.pi * 1e-8)


def test_h4_stop_plan_swing():
    """Spec H4 (Swing: stop 2.5 ATR, cap max(1.5 x 2.5, 2.0) = 3.75 ATR), tick 0.001, close 2000, ATR 10."""
    px = O.TickPrices(0.001)

    def plan(d, swing_low=1990.0, swing_high=2010.0, structure=True, **kw):
        args = dict(close=2000.0, atr=10.0, swing_low=swing_low, swing_high=swing_high, sl_mult=2.5,
                    stop_multiplier=1, structure=structure, cap_floor_atr=2.0, tp_mults=(1.0, 2.0, 3.0),
                    min_risk_ticks=2, positive_only=True, px=px)
        args.update(kw)
        return O.make_plan(d, **args)

    a = plan(1, swing_low=1970.0)               # structure 1970 - 2 = 1968 below the ATR stop 1975, inside the cap
    assert (a["e"], a["stop"], a["risk"], a["p1"], a["p2"], a["p3"]) == (2000000, 1968000, 32.0, 2032000, 2064000,
                                                                          2096000)
    assert a["origin"] == O.ORIGIN_STRUCTURE and not a["capped"] and a["valid"]
    b = plan(1, swing_low=1950.0)               # structure 1948: 52 away, beyond the cap 37.5 -> capped at 1962.5
    assert (b["stop"], b["risk"], b["p1"], b["p2"], b["p3"]) == (1962500, 37.5, 2037500, 2075000, 2112500)
    assert b["origin"] == O.ORIGIN_CAPPED and b["capped"] and b["valid"]
    c = plan(1, swing_low=1990.0)               # structure 1988 above the ATR stop: ignored (it never tightens)
    assert c["stop"] == 1975000 and c["origin"] == O.ORIGIN_ATR and not c["capped"]
    d = plan(1, swing_low=1950.0, structure=False)
    assert d["stop"] == 1975000 and d["origin"] == O.ORIGIN_ATR and not d["capped"]
    s = plan(-1, swing_high=2030.0)             # the short mirror: 2030 + 2 = 2032
    assert (s["stop"], s["risk"], s["p1"], s["p2"], s["p3"]) == (2032000, 32.0, 1968000, 1936000, 1904000)
    assert s["origin"] == O.ORIGIN_STRUCTURE and s["valid"]
    w = plan(1, swing_low=1970.0, stop_multiplier=1.5)   # Widen SL: 37.5 ATR distance, cap 56.25: structure inside
    assert w["stop"] == 1962500 and w["origin"] == O.ORIGIN_ATR
    two = plan(1, atr=0.0008, structure=False)           # a 2.5 x 0.0008 = 0.002 stop: 2 ticks of risk, valid
    assert two["stop"] == 1999998 and two["valid"]
    tiny = plan(1, atr=0.0004, structure=False)          # 0.001: 1 tick of risk < 2 ticks -> invalid (L298)
    assert tiny["stop"] == 1999999 and not tiny["valid"]
    assert plan(1, atr=0.0004, structure=False, min_risk_ticks=1)["valid"]
    neg = plan(1, close=5.0, atr=4.0, swing_low=4.0)     # a stop below 0 with positive_only -> invalid
    assert neg["stop"] < 0 and not neg["valid"]
    assert plan(1, close=5.0, atr=4.0, swing_low=4.0, positive_only=False)["valid"]


def long_at_60(*rows, **kw):
    """FLAT + UP + rows: a long opens at bar 60 at 101, ATR 1.75, stop 99, risk 2, TP 103 / 105 / 107."""
    r = run(FLAT + [UP] + list(rows), **kw)
    assert r["signal"][60] == 1 and r["cand_code"][60] == 0 and not r["signal_reentry"][60]
    assert (r["ema_fast"][60], r["ema_slow"][60], r["atr"][60]) == (100.5, 100.25, 1.75)
    assert (r["plan_e"][60], r["plan_stop_long"][60], r["plan_risk_long"][60]) == (101.0, 99.0, 2.0)
    assert (r["plan_tp1_long"][60], r["plan_tp2_long"][60], r["plan_tp3_long"][60]) == (103.0, 105.0, 107.0)
    assert r["plan_valid_long"][60] and r["plan_origin_long"][60] == O.ORIGIN_ATR and not r["plan_capped_long"][60]
    assert r["trade_active"][60] and r["trade_dir"][60] == 1 and r["trade_entry_bar"][60] == 60.0
    assert (r["trade_entry"][60], r["trade_initial_stop"][60], r["trade_stop"][60], r["trade_risk"][60]) == (
        101.0, 99.0, 99.0, 2.0)
    assert (r["trade_tp1"][60], r["trade_tp2"][60], r["trade_tp3"][60]) == (103.0, 105.0, 107.0)
    assert r["cycle_dir"][60] == 1 and r["cycle_bar"][60] == 60.0 and r["reentries_used"][60] == 0
    assert not r["trade_active"][59] and r["trade_dir"][59] == 0 and np.isnan(r["trade_entry"][59])
    assert r["trade_grade"][59] == -1 and r["trade_origin"][59] == -1
    assert not np.any(r["signal"][:60])
    return r


def test_h5_stop_first_and_gap_fill():
    """Spec H5 (L513-L524): a bar touching the stop and TP1 closes at the stop and TP1 stays unhit; a bar opening
    below a long's stop is filled at its open."""
    r = long_at_60((101.0, 103.0, 99.0, 101.0))                 # low 99 <= stop 99, high 103 >= TP1 103
    assert r["exit_reason"][61] == O.EXIT_SL and r["exit_price"][61] == 99.0     # min(open 101, stop 99)
    assert not r["tp1_event"][61] and not r["trade_active"][61] and not r["trade_hit1"][61]
    assert r["sl_event"][61] and r["exit_event"][61] and r["trade_ambiguous"][61]     # a target touched too
    assert r["trade_dir"][61] == 1 and r["trade_entry"][61] == 101.0                   # the last trade's fields
    g = long_at_60((98.0, 101.0, 97.0, 101.0))                  # opens at 98, below the stop: filled at the open
    assert g["exit_reason"][61] == O.EXIT_SL and g["exit_price"][61] == 98.0
    assert not g["trade_ambiguous"][61]                                       # a gap through: no ambiguity
    assert not np.any(g["signal"][61:]) and not g["bear_cross"][61]


def test_h6_step_stop_next_bar():
    """Spec H6 (L623-L629, trap 16): TP1 touched on bar k moves the stop to the entry from bar k + 1; a low at the
    entry on bar k itself does not stop the trade, the same low on bar k + 1 does ("Step stop", 0 R)."""
    r = long_at_60((101.0, 103.0, 101.0, 102.0),                # 61: TP1; low 101 = entry, but the stop is still 99
                   (102.0, 102.0, 101.0, 101.0))                # 62: low 101 <= stop 101
    assert r["tp1_event"][61] and r["stop_event"][61] and r["exit_reason"][61] == 0
    assert r["trade_stop"][61] == 101.0 and r["trade_active"][61] and r["trade_hit1"][61]
    assert r["trade_initial_stop"][61] == 99.0
    assert r["exit_reason"][62] == O.EXIT_STEP and r["exit_price"][62] == 101.0
    # TP2 moves the stop to TP1; that stop then fills at min(open, 103)
    r = long_at_60((101.0, 103.0, 101.0, 102.0), (102.0, 105.0, 102.0, 104.0), (104.0, 106.0, 103.0, 105.0))
    assert r["tp1_event"][61] and r["trade_stop"][61] == 101.0
    assert r["tp2_event"][62] and r["stop_event"][62] and r["trade_stop"][62] == 103.0
    assert r["exit_reason"][63] == O.EXIT_STEP and r["exit_price"][63] == 103.0
    # several targets on one bar, TP3 closes the whole position at TP3 (L537-L544)
    r = long_at_60((101.0, 108.0, 101.0, 102.0))
    assert r["tp1_event"][61] and r["tp2_event"][61] and r["tp3_event"][61]
    assert r["exit_reason"][61] == O.EXIT_TP3 and r["exit_price"][61] == 107.0 and not r["trade_active"][61]
    assert r["exit_event"][61] and not r["sl_event"][61] and r["trade_hit3"][61]
    assert not r["stop_event"][61]
    # without the step stop the stop stays; without full TP3 the trade stays open after TP3 and steps to TP2
    r = long_at_60((101.0, 103.0, 101.0, 102.0), (102.0, 102.0, 101.0, 101.0), trail=False)
    assert not r["stop_event"][61] and r["trade_stop"][62] == 99.0 and r["exit_reason"][62] == 0
    r = long_at_60((101.0, 108.0, 101.0, 102.0), full_tp3=False)
    assert r["tp3_event"][61] and r["exit_reason"][61] == 0 and r["trade_stop"][61] == 105.0


def daily(first_weekday_at_60: int):
    """Daily bars whose bar 60 opens 00:00 UTC on the given weekday (0 = Monday, as in 2024-01-01 + k days)."""
    return MON_2024 + first_weekday_at_60 * DAY - 60 * DAY


def test_h7_same_direction_already_open():
    """Spec H7 (L591, L608): a long accepted, a bear cross rejected (here by the session, on a Sunday), the long
    survives, the next bull cross is dropped, as a long is already open. If the long is stopped on that very bar
    before the cross, the cross gives a label."""
    rest = [(101.0, 102.0, 100.0, 101.0)] * 5 + [(101.0, 101.0, 100.0, 100.0)] + [(100.0, 101.0, 100.0, 100.0)] * 3
    kw = dict(tf_seconds=DAY, t0=daily(0), session_mode="Filter entries", session_days="234567")   # Mon-Sat
    r = long_at_60(*rest, (100.0, 101.0, 100.0, 101.0), **kw)
    # bar 66 (Sunday): fast 100.4921875 < slow 100.61651611328125, from 100.984375 >= 100.822021484375
    assert (r["ema_fast"][65], r["ema_slow"][65]) == (100.984375, 100.822021484375)
    assert (r["ema_fast"][66], r["ema_slow"][66]) == (100.4921875, 100.61651611328125)
    assert r["bear_cross"][66] and not r["in_session"][66] and r["cand_dir"][66] == -1 and r["cand_code"][66] == 3
    assert r["signal"][66] == 0 and r["trade_active"][66] and r["trade_dir"][66] == 1 and r["cycle_dir"][66] == -1
    assert r["gate_short"][66] == 3 and r["cross_accept"][66] == 0
    assert r["bull_cross"][70] and r["in_session"][70] and r["cand_code"][70] == 0 and r["cand_dir"][70] == 1
    assert r["already_open"][70] and r["signal"][70] == 0 and r["cancel_event"][70]
    assert r["trade_active"][70] and r["trade_entry_bar"][70] == 60.0 and r["cycle_dir"][70] == 1
    assert r["cross_accept"][70] == 1 and r["cycle_bar"][70] == 70.0
    assert list(np.flatnonzero(r["signal"])) == [60]
    s = long_at_60(*rest, (100.0, 101.0, 99.0, 101.0), **kw)    # bar 70's low 99 hits the stop first
    assert s["exit_reason"][70] == O.EXIT_SL and s["exit_price"][70] == 99.0
    assert not s["already_open"][70] and s["signal"][70] == 1 and s["trade_active"][70]
    assert s["trade_entry_bar"][70] == 70.0 and s["exit_event"][70] and s["sl_event"][70]


RE_ROWS = [(101.0, 102.0, 101.0, 102.0),                         # 61
           (102.0, 102.0, 98.0, 101.0),                          # 62: the wick stops the long at 99
           (101.0, 102.0, 101.0, 102.0),                         # 63: close back above the fast EMA: resume
           (102.0, 102.0, 99.0, 101.0),                          # 64: the wick stops the RE long at 100
           (101.0, 102.0, 101.0, 102.0)]                         # 65: resume again


def test_h8_reentry():
    """Spec H8 (L572-L581, L602-L603, trap 18): after the cycle's long is stopped, the close crossing back above the
    fast EMA while fast > slow is a "Long RE" candidate; one re-entry per cycle at the default; a rejected first
    re-entry leaves the allowance unused; a rejected cross gives no re-entry in its cycle."""
    r = long_at_60(*RE_ROWS)
    fast = (100.5, 101.25, 101.125, 101.5625, 101.28125, 101.640625)
    slow = (100.25, 100.6875, 100.765625, 101.07421875, 101.0556640625, 101.291748046875)
    assert tuple(r["ema_fast"][60:66]) == fast and tuple(r["ema_slow"][60:66]) == slow
    assert not np.any(r["bull_cross"][61:66] | r["bear_cross"][61:66])
    assert r["exit_reason"][62] == O.EXIT_SL and r["exit_price"][62] == 99.0
    # the resume trigger also fires on the cross bar 60 itself (close 101 over fast 100.5 from 100 <= 100), where
    # the cross branch takes precedence (L562 before L572)
    assert list(np.flatnonzero(r["bull_resume"][60:66]) + 60) == [60, 63, 65] and not r["cand_reentry"][60]
    assert r["cand_dir"][63] == 1 and r["cand_reentry"][63] and r["cand_code"][63] == 0
    assert r["signal"][63] == 1 and r["signal_reentry"][63]
    assert r["atr"][63] == 1.87890625 and r["plan_stop_long"][63] == 100.0 and r["plan_tp1_long"][63] == 104.0
    assert r["reentries_used"][62] == 0 and r["reentries_used"][63] == 1 and r["trade_reentry"][63]
    assert r["exit_reason"][64] == O.EXIT_SL and r["exit_price"][64] == 100.0
    assert r["cand_dir"][65] == 0 and r["signal"][65] == 0                        # the allowance is used
    two = long_at_60(*RE_ROWS, max_reentries=2)
    assert two["signal"][65] == 1 and two["signal_reentry"][65]
    off = long_at_60(*RE_ROWS, max_reentries=0)
    assert not np.any(off["cand_dir"][61:] != 0) and list(np.flatnonzero(off["signal"])) == [60]
    # bar 60 a Thursday, bar 63 a Sunday outside the session: the first RE candidate is rejected (code 3) and the
    # second (bar 65, Tuesday) is accepted
    kw = dict(tf_seconds=DAY, t0=daily(3), session_mode="Filter entries", session_days="234567")
    s = long_at_60(*RE_ROWS, **kw)
    assert s["cand_reentry"][63] and s["cand_code"][63] == 3 and s["signal"][63] == 0 and s["cancel_event"][63]
    assert s["exit_reason"][64] == 0
    assert s["cand_reentry"][65] and s["cand_code"][65] == 0 and s["signal"][65] == 1 and s["signal_reentry"][65]
    # bar 60 a Sunday: the cross itself is rejected; no trade in the cycle, so the resumes make no candidate
    kw = dict(tf_seconds=DAY, t0=daily(6), session_mode="Filter entries", session_days="234567")
    q = run(FLAT + [UP] + RE_ROWS, **kw)
    assert q["bull_cross"][60] and q["cand_code"][60] == 3 and q["signal"][60] == 0
    assert q["bull_resume"][63] and q["bull_resume"][65] and not np.any(q["cand_dir"][61:] != 0)


def test_h9_date_window_and_cycle():
    """Spec H9 (L306, L558-L562, trap 19): no candidate on a bar that opens before the start, even with a cross;
    the cycle still updates. The same holds before the warm-up."""
    t0 = MON_2024 - 60 * HOUR
    r = run(FLAT + [UP, (101.0, 102.0, 101.0, 102.0)], start=int(t0 + 61 * HOUR))
    assert r["bull_cross"][60] and not r["date_allowed"][60] and r["date_allowed"][61]
    assert r["cand_dir"][60] == 0 and r["cand_code"][60] == -1 and r["signal"][60] == 0 and r["cycle_dir"][60] == 1
    early = [(100.0, 101.0, 99.0, 100.0)] * 30 + [(100.0, 101.0, 100.0, 101.0)] + [(101.0, 102.0, 100.0, 101.0)] * 3 \
        + [(101.0, 101.0, 99.0, 99.0)] + [(99.0, 100.0, 98.0, 99.0)] * 25
    e = run(early)
    assert e["bull_cross"][30] and e["cycle_dir"][30] == 1 and not e["warmed"][30] and e["cand_code"][30] == -1
    assert e["bear_cross"][34] and e["cycle_dir"][34] == -1 and e["cycle_dir"][59] == -1
    assert not np.any(e["cand_dir"] != 0)
    # the end of the window: no entry from the end on, and a trade still open is closed by the first close at or
    # after the end
    t_end = int(t0 + 63 * HOUR + HOUR)                            # bar 63 closes at the end
    d = long_at_60((101.0, 102.0, 100.0, 101.0), (101.0, 102.0, 100.0, 101.0), (101.0, 102.0, 100.0, 101.0),
                   end=t_end)
    assert d["date_allowed"][62] and not d["date_allowed"][63]
    assert d["exit_reason"][63] == O.EXIT_DATE_END and d["exit_price"][63] == 101.0 and not d["trade_active"][63]
    assert d["exit_event"][63] and not d["sl_event"][63]


def test_h10_reversal():
    """Spec H10 (L619-L620, L675, trap 17): an accepted Short while a long is open: the long exits at that close
    ("Reversal") and the short enters at the same close."""
    r = long_at_60(*[(101.0, 102.0, 100.0, 101.0)] * 3, (101.0, 101.0, 100.0, 100.0))
    assert (r["ema_fast"][64], r["ema_slow"][64]) == (100.46875, 100.5126953125)
    assert r["bear_cross"][64] and r["cand_code"][64] == 0 and r["signal"][64] == -1
    assert r["exit_reason"][64] == O.EXIT_REVERSAL and r["exit_price"][64] == 100.0
    assert r["atr"][64] == 1.6708984375 and r["plan_stop_short"][64] == 102.0 and r["plan_tp3_short"][64] == 94.0
    assert r["trade_active"][64] and r["trade_dir"][64] == -1 and r["trade_entry"][64] == 100.0
    assert r["trade_stop"][64] == 102.0 and r["trade_entry_bar"][64] == 64.0 and r["exit_event"][64]
    assert r["cycle_dir"][64] == -1


def test_h11_windows():
    """Spec H11 (trap 7): vol_mean excludes bar t (L209), prior_high / prior_low exclude bar t (L248-L249),
    swing_low / swing_high include it (L280-L281)."""
    n = 45
    rows = [(100.0, 101.0, 99.0, 100.0)] * n
    rows[30] = (100.0, 120.0, 80.0, 100.0)
    v = np.full(n, 40.0)
    v[30] = 4000.0
    v[:10] = 20.0 * np.arange(1, 11)
    r = run(rows, v=v)
    assert r["prior_high"][30] == 101.0 and r["prior_high"][31] == 120.0 and r["prior_high"][40] == 120.0
    assert r["prior_high"][41] == 101.0                                          # bars 31 .. 40
    assert r["prior_low"][30] == 99.0 and r["prior_low"][31] == 80.0 and r["prior_low"][41] == 99.0
    assert r["swing_low"][30] == 80.0 and r["swing_high"][30] == 120.0 and r["swing_low"][29] == 99.0
    assert r["swing_low"][40] == 80.0 and r["swing_low"][41] == 99.0             # bars 30 .. 40, then 31 .. 41
    assert np.all(np.isnan(r["prior_high"][:10])) and r["prior_high"][10] == 101.0
    assert np.all(np.isnan(r["swing_low"][:10])) and r["swing_low"][10] == 99.0
    assert r["vol_mean"][30] == 40.0 and r["vol_mean"][31] == 238.0              # (19 x 40 + 4000) / 20
    assert np.all(np.isnan(r["vol_mean"][:20])) and r["vol_mean"][20] == sum(v[:20]) / 20     # bars 0 .. 19
    assert r["vol_above"][30] and not r["vol_above"][31]


def test_h12_vwap_anchor():
    """Spec H12 (L210, trap 5): the VWAP restarts on the first bar of a new UTC day; the first bar's VWAP is its
    hlc3. With an anchor array the period follows the caller's days."""
    t0 = MON_2024 - 2 * HOUR                                      # 22:00, 23:00, then 00:00, 01:00 of the next day
    rows = [(100.0, 103.0, 99.0, 101.0), (101.0, 104.0, 101.0, 104.0), (104.0, 108.0, 103.0, 106.0),
            (106.0, 106.0, 102.0, 104.0)]
    v = np.array([1.0, 3.0, 2.0, 2.0])
    r = run(rows, v=v, t0=t0)
    hlc3 = [101.0, 103.0, 317.0 / 3, 104.0]
    assert r["vwap"][0] == 101.0
    assert r["vwap"][1] == (101.0 * 1.0 + 103.0 * 3.0) / 4.0 == 102.5
    assert r["vwap"][2] == hlc3[2] * 2.0 / 2.0                    # the new day: this bar only
    assert r["vwap"][3] == (hlc3[2] * 2.0 + 104.0 * 2.0) / 4.0
    a = run(rows, v=v, t0=t0, vwap_anchor=np.array([True, False, False, False]))      # one period from 22:00
    assert a["vwap"][2] == (101.0 + 103.0 * 3.0 + hlc3[2] * 2.0) / 6.0
    z = run(rows, v=np.array([0.0, 0.0, 1.0, 1.0]), t0=t0)        # 0 / 0 is na
    assert np.isnan(z["vwap"][0]) and np.isnan(z["vwap"][1]) and z["vwap"][2] == hlc3[2]
    assert np.all(np.isnan(run(rows, t0=t0)["vwap"]))             # no volume: na


def test_h13_readiness():
    """Spec H13 (L215, L220-L222): no candidate before the warm-up; a cross while volume is seen but its 20-bar mean
    is 0 is rejected as not ready (code 1)."""
    rows = [(100.0, 101.0, 99.0, 100.0)] * 40 + [(100.0, 101.0, 100.0, 101.0)] + [(101.0, 102.0, 100.0, 101.0)] * 2 \
        + [(101.0, 101.0, 99.0, 99.0)] + [(99.0, 100.0, 98.0, 99.0)] * 16 + [UP]
    r = run(rows)
    assert r["bull_cross"][40] and not r["warmed"][40] and r["cand_dir"][40] == 0
    assert r["warmed"][46] and not r["warmed"][45]
    v = np.zeros(len(rows))
    v[0] = 5.0
    z = run(rows, v=v)
    assert z["has_volume"][0] and z["vol_mean"][60] == 0.0 and not z["volume_ready"][60]
    assert z["bull_cross"][60] and z["cand_code"][60] == 1 and z["signal"][60] == 0
    ok = run(rows, v=np.full(len(rows), 10.0))
    assert ok["bull_cross"][60] and ok["cand_code"][60] == 0 and ok["signal"][60] == 1


# ───────────────────────────── 2. the other traps (spec section 12) ─────────────────────────────

def test_trap1_labels_depend_on_the_model():
    """Trap 1: with ``engine=False`` (the alternative) every gate-accepted cross candidate is a label, so the
    already-open drop disappears and no re-entry exists."""
    rest = [(101.0, 102.0, 100.0, 101.0)] * 5 + [(101.0, 101.0, 100.0, 100.0)] + [(100.0, 101.0, 100.0, 100.0)] * 3
    kw = dict(tf_seconds=DAY, t0=daily(0), session_mode="Filter entries", session_days="234567")
    rows = FLAT + [UP] + rest + [(100.0, 101.0, 100.0, 101.0)]
    model = run(rows, **kw)
    alt = run(rows, engine=False, **kw)
    assert list(np.flatnonzero(model["signal"])) == [60] and list(np.flatnonzero(alt["signal"])) == [60, 70]
    assert not np.any(alt["trade_active"]) and not np.any(alt["trade_dir"]) and not np.any(alt["exit_reason"])
    assert not np.any(alt["already_open"])
    assert list(np.flatnonzero(model["cross_accept"])) == [60, 70]           # the same stream as a key
    a = run(FLAT + [UP] + RE_ROWS, engine=False)
    assert list(np.flatnonzero(a["signal"])) == [60] and not np.any(a["cand_reentry"])
    r, _ = walk_run(3000, 5)
    acc = np.flatnonzero((r["bull_cross"] | r["bear_cross"]) & (r["cand_code"] == 0))
    r2, _ = walk_run(3000, 5, engine=False)
    assert list(np.flatnonzero(r2["signal"])) == list(acc)
    assert same(r2["signal"], r["cross_accept"])
    assert len(acc) >= (r["signal"] != 0).sum() - r["signal_reentry"].sum()      # the model drops some


def test_trap3_default_start_2020():
    """Trap 3: by default nothing enters before 2020-01-01 00:00 UTC (the bar's open time >= the start)."""
    r, (o, h, l, c, v, t) = walk_run(4000, 6, tf=4 * HOUR, start=O.START_DEFAULT)
    assert t[0] < O.START_DEFAULT < t[-1]
    before = t < O.START_DEFAULT
    assert not np.any(r["date_allowed"][before]) and np.all(r["date_allowed"][~before])
    assert not np.any(r["cand_dir"][before]) and not np.any(r["signal"][before])
    assert np.any(r["signal"][~before])
    assert np.any((r["bull_cross"] | r["bear_cross"])[before & r["warmed"]])       # crosses there, no candidates


def test_trap4_htf_reads_the_bar_closed_at_the_open():
    """Trap 4 (L218-L219): with an HTF set, a chart bar reads the higher bar closed by its OPEN (``[1]`` with
    ``lookahead_on``); ``htf_align="close"`` reads the bar closed by its close. With Soft score the maximum gains
    1.5."""
    n = 400
    o, h, l, c, v = walk(n, 7, tick=0.25, p0=100.0, vol=1.0)
    t = MON_2024 + HOUR * np.arange(n, dtype=np.int64)
    k = n // 4
    hb = dict(t=t[::4].copy(), tc=t[::4] + 4 * HOUR, o=o[::4].copy(), h=h.reshape(k, 4).max(1),
              l=l.reshape(k, 4).min(1), c=c[3::4].copy())
    p = dict(LOOSE, mintick=0.25)
    del p["tf_seconds"]
    r = O.ps(o, h, l, c, None, t=t, tf_seconds=HOUR, htf="240", htf_bars=hb, **p)
    hf, hs = ema_first(hb["c"], 3), ema_first(hb["c"], 7)
    i = np.arange(n)
    j = i // 4 - 1                                                    # the previous 4H bar
    want_f = np.where(j >= 0, hf[np.maximum(j, 0)], nan)
    assert same(r["htf_fast"], want_f) and same(r["htf_slow"], np.where(j >= 0, hs[np.maximum(j, 0)], nan))
    assert same(r["htf_ready"], j >= 14)                              # slow 7 x warmup 2
    bias = np.where(j >= 14, np.sign(want_f - np.where(j >= 0, hs[np.maximum(j, 0)], nan)), 0)
    assert same(r["htf_bias"], np.nan_to_num(bias).astype(np.int8))
    assert np.all(r["score_max"] == 6.5)                              # 5 + 1.5, no volume
    assert not np.any(r["ready"][j < 14] & r["warmed"][j < 14])
    c2 = O.ps(o, h, l, c, None, t=t, tf_seconds=HOUR, htf="240", htf_bars=hb, htf_align="close", **p)
    j2 = np.where(i % 4 == 3, i // 4, i // 4 - 1)
    assert same(c2["htf_fast"], np.where(j2 >= 0, hf[np.maximum(j2, 0)], nan))
    off = O.ps(o, h, l, c, None, t=t, tf_seconds=HOUR, htf="", htf_bars=hb, **p)
    assert np.all(off["htf_bias"] == 0) and np.all(off["score_max"] == 5.0)
    assert same(off["htf_fast"][1:], off["ema_fast"][:-1]) and np.isnan(off["htf_fast"][0])   # the chart's own [1]
    hard = O.ps(o, h, l, c, None, t=t, tf_seconds=HOUR, htf="4H", htf_bars=hb, htf_mode="Hard filter", **p)
    cand = hard["cand_dir"] != 0
    assert np.all(hard["score_max"] == 5.0)
    bad = cand & hard["ready"] & (hard["htf_bias"] != hard["cand_dir"]) & (hard["cand_code"] >= 7)
    assert np.all(hard["cand_code"][bad] == 7) and np.any(hard["cand_code"] == 7)
    assert not np.any(hard["signal"][hard["signal"] != 0] != hard["htf_bias"][hard["signal"] != 0])


def test_trap6_volume_reading():
    """Trap 6 (L211-L217, L243): no volume (``v=None``) keeps two factors off and the maximum at 5; volume latches
    has_volume on the first bar with volume > 0."""
    r, _ = walk_run(300, 8, with_volume=False)
    assert not np.any(r["has_volume"]) and np.all(r["score_max"] == 5.0) and np.all(np.isnan(r["vol_mean"]))
    assert np.all(r["volume_ready"]) and np.all(r["vwap_ready"]) and not np.any(r["vol_above"])
    o, h, l, c, v = walk(300, 8)
    v[:50] = 0.0
    t = MON_2024 + HOUR * np.arange(300)
    q = O.ps(o, h, l, c, v, t=t, tf_seconds=HOUR, mintick=0.001, start=0)
    assert not np.any(q["has_volume"][:50]) and np.all(q["has_volume"][50:])
    assert np.all(q["score_max"][:50] == 5.0) and np.all(q["score_max"][50:] == 7.0)
    assert np.all(q["volume_ready"][:50])                               # no volume seen yet
    assert not q["volume_ready"][50] and q["vol_mean"][50] == 0.0        # the 20 bars before are all 0
    assert np.all(q["volume_ready"][51:])                               # one positive bar makes the mean > 0


def test_trap8_evidence_epsilon():
    """Trap 8 (L493): the evidence passes when it equals ratio x max up to 1e-9; ``score_eps=0`` compares exactly."""
    args = dict(ready=True, date_allowed=True, session_allowed=True, vol_mode="Off", high_vol=False, momentum=True,
                rsi=50.0, rsi_upper=70.0, rsi_lower=30.0, htf_enabled=False, htf_mode="Off", htf_bias=0,
                plan_valid=True, structure_policy="Cap and flag", capped=False, max_extension=0.0, close=1.0,
                ema_fast=1.0, atr=1.0)
    m = 5.000000000000001                                              # 0.6 x m = 3.0000000000000004
    assert 0.6 * m > 3.0
    assert O.gate_code(1, evidence=3.0, required_ratio=0.6, score_max=m, **args) == 0
    assert O.gate_code(1, evidence=3.0, required_ratio=0.6, score_max=m, score_eps=0.0, **args) == 8


def test_trap9_rsi_band():
    """Trap 9 (L233-L235, L489): the band scales with sqrt(14 / length) inside 15 .. 35, and the extreme is
    non-strict: rsi == upper rejects a long, rsi == lower a short. ``rsi_band`` fixes the band."""
    assert O.rsi_band_of(14) == 25.0 and O.rsi_band_of(21) == 25 * math.sqrt(14.0 / 21)
    assert O.rsi_band_of(1) == 35.0 and O.rsi_band_of(100) == 15.0
    assert 50 + O.rsi_band_of(13) == 75.94372608313854 and 50 + O.rsi_band_of(8) == 83.07189138830739
    base = dict(ready=True, date_allowed=True, session_allowed=True, vol_mode="Off", high_vol=False, momentum=True,
                htf_enabled=False, htf_mode="Off", htf_bias=0, evidence=5.0, required_ratio=0.5, score_max=5.0,
                plan_valid=True, structure_policy="Cap and flag", capped=False, max_extension=0.0, close=1.0,
                ema_fast=1.0, atr=1.0, rsi_upper=70.0, rsi_lower=30.0)
    assert O.gate_code(1, rsi=70.0, **base) == 6 and O.gate_code(1, rsi=69.999, **base) == 0
    assert O.gate_code(-1, rsi=30.0, **base) == 6 and O.gate_code(-1, rsi=30.001, **base) == 0
    r, _ = walk_run(500, 9, rsi_band=20.0, preset="Default")
    cand = r["cand_dir"] != 0
    six = cand & (r["cand_code"] == 6)
    assert np.all(((r["rsi"] >= 70.0) & (r["cand_dir"] == 1) | (r["rsi"] <= 30.0) & (r["cand_dir"] == -1))[six])


def test_trap10_11_candidate_lifecycle():
    """Traps 10-11 (L583-L615): with confirm_window 0 every candidate is decided on its own bar. With a window, a
    candidate rejected for a temporary reason waits (and is accepted later), but one without momentum is dropped at
    once (code 5 overrides the code of an earlier test); an opposite cross cancels it."""
    rows = FLAT + [UP, (101.0, 102.0, 101.0, 102.0), (102.0, 103.0, 102.0, 103.0)]
    kw = dict(tf_seconds=DAY, t0=daily(6), session_mode="Filter entries", session_days="234567")   # bar 60 Sunday
    zero = run(rows, **kw)
    assert zero["cand_code"][60] == 3 and zero["pending_dir"][60] == 0 and zero["cand_dir"][61] == 0
    one = run(rows, confirm_window=1, **kw)
    assert one["cand_code"][60] == 3 and one["pending_dir"][60] == 1 and not one["cancel_event"][60]
    assert one["cand_dir"][61] == 1 and one["cand_code"][61] == 0 and one["signal"][61] == 1
    assert one["plan_e"][61] == 102.0 and one["trade_entry"][61] == 102.0      # the plan of the decision bar
    # Sunday cross, then a close back below the fast EMA on Monday: momentum lost -> dropped (code 5)
    lost = run(FLAT + [UP, (101.0, 101.0, 100.0, 100.0)], confirm_window=3, **kw)
    assert lost["cand_code"][60] == 3 and lost["pending_dir"][60] == 1
    assert lost["cand_code"][61] == 5 and lost["pending_dir"][61] == 0 and lost["cancel_event"][61]
    # code 5 overrides an earlier failing test: outside the date window from bar 61 on, momentum lost there too
    t0 = daily(6)
    gone = run(FLAT + [UP, (101.0, 101.0, 100.0, 100.0)], confirm_window=3, end=int(t0 + 61 * DAY + 1), **kw)
    assert gone["date_allowed"][60] and not gone["date_allowed"][61]
    assert gone["cand_code"][60] == 3 and gone["cand_code"][61] == 5 and gone["pending_dir"][61] == 0
    # the window expires: rejected on bars 60 .. 62 (Sunday .. Tuesday, outside "4567"), dropped at bar 60 + 2
    exp = run(rows + [(103.0, 104.0, 103.0, 104.0)], confirm_window=2, **{**kw, "session_days": "4567"})
    assert list(exp["cand_code"][60:63]) == [3, 3, 3] and list(exp["pending_dir"][60:63]) == [1, 1, 0]
    assert exp["cancel_event"][62] and not exp["cancel_event"][61]
    assert exp["in_session"][63] and exp["cand_dir"][63] == 0 and not np.any(exp["signal"])
    # an opposite crossover cancels the pending long (L563-L566) and its own candidate is decided at once
    opp = run(FLAT + [UP, (100.0, 100.0, 98.0, 99.0)], confirm_window=3, **kw)
    assert opp["pending_dir"][60] == 1 and opp["bear_cross"][61] and opp["cancel_event"][61]
    assert (opp["ema_fast"][61], opp["ema_slow"][61], opp["atr"][61]) == (99.75, 99.9375, 2.0625)
    assert opp["cand_dir"][61] == -1 and opp["cand_code"][61] == 0 and opp["signal"][61] == -1
    assert opp["plan_stop_short"][61] == 102.0 and opp["plan_risk_short"][61] == 3.0


def test_trap13_14_integer_ticks():
    """Traps 13-14: a tick price is k ticks with the float k / 10^digits (k * 0.001 differs from it in the last bit
    for a share of gold prices: 0.001 as a double is above 1/1000, so k * 0.001 is never below k / 1000), and a data
    price is compared with a model level in integer ticks. Built here: a short whose stop k is a price where
    k * 0.001 > k / 1000, and a later bar whose high is exactly that price: stopped in ticks, not stopped with raw
    float compares (``tick_math="float"``)."""
    px = O.TickPrices(0.001)
    ks = np.arange(1_990_000, 2_010_000)
    differ = np.array([k * 0.001 != k / 1000 for k in ks.tolist()])
    assert 0.05 < differ.mean() < 0.30
    assert not any(k * 0.001 < k / 1000 for k in ks.tolist())
    assert all(px.fl(int(k)) == k / 1000 for k in ks[:1000].tolist())
    above = [k for k in range(2_000_100, 2_000_900) if k * 0.001 > k / 1000]
    assert above
    k = above[0]
    flat = [(2000.0, 2001.0, 1999.0, 2000.0)] * 60
    down = (2000.0, 2000.0, 1999.0, 1999.0)                         # bear cross: fast 1999.5 < slow 1999.75
    sl = (k / 1000 - 0.0004 - 1999.0) / 1.75                        # ATR 1.75 at the cross: bounded = k - 0.4 tick
    nxt = (1999.0, k / 1000, 1998.5, 1999.0)
    kw = dict(LOOSE, mintick=0.001, sl_mult=sl)
    kw.pop("tf_seconds")
    o, h, l, c = arrays(flat + [down, nxt])
    t = MON_2024 + HOUR * np.arange(62)
    a = O.ps(o, h, l, c, t=t, tf_seconds=HOUR, **kw)
    b = O.ps(o, h, l, c, t=t, tf_seconds=HOUR, tick_math="float", **kw)
    assert a["signal"][60] == -1 and a["plan_stop_short"][60] == k / 1000 and a["atr"][60] == 1.75
    assert b["signal"][60] == -1 and b["plan_stop_short"][60] == k * 0.001 > k / 1000
    assert a["exit_reason"][61] == O.EXIT_SL and a["exit_price"][61] == k / 1000
    assert b["exit_reason"][61] == 0 and b["trade_active"][61] and b["trade_dir"][61] == -1


def test_trap20_dmi_readings():
    """Trap 20 (L207): DMI(14, 14) as the built-in DMI script: +DI / -DI from bar 14, the ADX from bar 27; the
    true range na on bar 0 (``dmi_tr0="hl"`` gives high - low: only the early bars move); a tie of the up
    and down moves gives 0 to both (``dmi_tie_to_plus=True`` gives it to +DM)."""
    r, (o, h, l, c, v, t) = walk_run(400, 10)
    assert np.all(np.isnan(r["di_plus"][:14])) and np.all(np.isfinite(r["di_plus"][14:]))
    assert np.all(np.isnan(r["adx"][:27])) and np.all(np.isfinite(r["adx"][27:]))
    q = O.ps(o, h, l, c, v, t=t, tf_seconds=HOUR, mintick=0.001, start=0, dmi_tr0="hl")
    assert np.isnan(q["di_plus"][13]) and np.all(np.isfinite(q["di_plus"][14:]))      # +DM still starts on bar 1
    assert not same(q["di_plus"], r["di_plus"])
    assert np.allclose(q["adx"][300:], r["adx"][300:], rtol=1e-9, atol=1e-9)
    # a tie bar: high + 1 and low - 1 on bar 1
    rows = [(100.0, 101.0, 99.0, 100.0), (100.0, 102.0, 98.0, 100.0)] + [(100.0, 101.0, 99.0, 100.0)] * 40
    d0 = O.Dmi(14, 14)
    d1 = O.Dmi(14, 14, tie_to_plus=True)
    a = [d0(hh, ll, cc) for _, hh, ll, cc in rows]
    b = [d1(hh, ll, cc) for _, hh, ll, cc in rows]
    assert a[14][0] == 0.0 and b[14][0] > 0.0                         # +DI: the tie counted only by tie_to_plus
    assert a[14][1] == 0.0 and b[14][1] == 0.0


def test_trap21_22_macd_and_ema_seed():
    """Trap 21: the MACD is 12 / 26 / 9 whatever the preset. Trap 22: ``ema_seed="sma"`` starts each EMA with the
    SMA of its first n values (na before), the default with the first value."""
    r1, (o, h, l, c, v, t) = walk_run(300, 11, preset="Default")
    r2, _ = walk_run(300, 11, preset="Swing")
    assert same(r1["hist"], r2["hist"]) and not same(r1["ema_fast"], r2["ema_fast"])
    assert r1["ema_fast"][0] == c[0] and r1["hist"][0] == 0.0
    s = O.ps(o, h, l, c, v, t=t, tf_seconds=HOUR, mintick=0.001, start=0, ema_seed="sma")
    assert np.all(np.isnan(s["ema_fast"][:8])) and s["ema_fast"][8] == sum(c[8 - i] / 9 for i in range(9))
    assert np.all(np.isnan(s["hist"][:33])) and np.isfinite(s["hist"][33])        # 26 - 1 + 9 - 1
    assert abs(s["ema_trend"][-1] - r1["ema_trend"][-1]) < 1e-6 * abs(c[-1])


def test_trap23_24_atr_and_bar_counting():
    """Trap 23: the preset's ATR (20 on Swing: first value on bar 19; atr_mean on bar 60). Trap 24:
    ``first_bar_index`` moves the warm-up only."""
    r, (o, h, l, c, v, t) = walk_run(400, 12, tf=4 * HOUR)
    assert np.all(np.isnan(r["atr"][:19])) and np.isfinite(r["atr"][19])
    assert np.all(np.isnan(r["atr_mean"][:60])) and np.isfinite(r["atr_mean"][60])
    assert not r["warmed"][266] and r["warmed"][267]                  # max(89 x 3, 20 + 42)
    s = O.ps(o, h, l, c, v, t=t, tf_seconds=4 * HOUR, mintick=0.001, start=0, first_bar_index=100)
    assert not s["warmed"][166] and s["warmed"][167]
    for k in ("ema_fast", "atr", "rsi", "adx", "bull_score", "vwap"):
        assert same(s[k], r[k]), k


def test_trap25_session():
    """Trap 25 (L302-L305): "0000-0000" on days 1-7 is always in session; otherwise the bar's open time in the
    session's timezone, start inclusive, end exclusive; days 1 = Sunday .. 7 = Saturday."""
    always = O.session_checker("0000-0000", "1234567", "Etc/UTC")
    assert all(always(MON_2024 + k * 3571) for k in range(200))
    ny = O.session_checker("0930-1600", "23456", "America/New_York")
    jan = MON_2024 + 2 * DAY                                           # Wednesday 2024-01-03 (EST = UTC - 5)
    assert ny(jan + 14 * HOUR + 30 * 60) and not ny(jan + 14 * HOUR + 29 * 60)
    assert ny(jan + 20 * HOUR + 59 * 60) and not ny(jan + 21 * HOUR)
    jul = 1720569600                                                   # Wednesday 2024-07-10 (EDT = UTC - 4)
    assert ny(jul + 13 * HOUR + 30 * 60) and not ny(jul + 20 * HOUR)
    assert not ny(MON_2024 + 5 * DAY + 15 * HOUR)                      # Saturday
    sun = O.session_checker("0000-0000", "1", "Etc/UTC")
    assert sun(MON_2024 - DAY) and not sun(MON_2024)
    night = O.session_checker("1700-0900", "23456", "Etc/UTC")       # an overnight session, Monday .. Friday
    assert night(MON_2024 - DAY + 18 * HOUR)                           # Sunday evening: Monday's session
    assert night(MON_2024 + 8 * HOUR) and not night(MON_2024 + 9 * HOUR) and not night(MON_2024 + 16 * HOUR)
    assert night(MON_2024 + 17 * HOUR)                                 # Monday evening: Tuesday's session
    assert not night(MON_2024 + 4 * DAY + 18 * HOUR)                   # Friday evening: Saturday's, not a day
    assert night(MON_2024 + 4 * DAY + 8 * HOUR)                        # Friday morning
    # 24 hours from 17:00 New York on days 2-6 (the FX week, Sunday 17:00 to Friday 17:00): the evening part is the
    # next day's session, as for an overnight spec (reconciliation, 29 Nov 2026; EST = UTC - 5 in this week)
    fx = O.session_checker("1700-1700", "23456", "America/New_York")
    assert fx(MON_2024 - 2 * HOUR) and not fx(MON_2024 - 2 * HOUR - 60)      # Sunday 17:00 in, 16:59 out
    assert fx(MON_2024 + 22 * HOUR)                                           # Monday 17:00: Tuesday's session
    assert fx(MON_2024 + 4 * DAY + 21 * HOUR + 59 * 60)                       # Friday 16:59 in
    assert not fx(MON_2024 + 4 * DAY + 22 * HOUR)                             # Friday 17:00: Saturday's, out
    assert all(O.session_checker("1700-1700", "1234567", "America/New_York")(MON_2024 + k * 3571) for k in range(50))
    noon = O.session_checker("0000-0000", "23456", "Etc/UTC")                 # from midnight: the calendar day
    assert noon(MON_2024 + 23 * HOUR) and not noon(MON_2024 - HOUR) and not noon(MON_2024 + 5 * DAY)
    r, _ = walk_run(200, 13, session_mode="Info only", session_hours="0000-1200")
    assert np.all(r["session_allowed"]) and not np.all(r["in_session"])


def test_trap29_evidence_model_and_factors():
    """Trap 29 and L261-L278: the evidence of both sides recomputed from the output series, for v2 and v1."""
    for model in ("v2 decorrelated", "v1 legacy"):
        r, (o, h, l, c, v, t) = walk_run(1500, 14, evidence_model=model, preset="Default")
        for d, key in ((1, "bull_score"), (-1, "bear_score")):
            assert same(r[key], evidence_from(r, c, d, model, 75.94372608313854, 24.05627391686146)), (model, key)
    r1, _ = walk_run(1500, 14, evidence_model="v1 legacy")
    r2, _ = walk_run(1500, 14)
    assert not same(r1["bull_score"], r2["bull_score"])


# ───────────────────────────── 3. cross-checks on random walks ─────────────────────────────

def factors_from(r, c, d, model, upper, lower):
    """The eight factors of side d (L261-L271) from the output series and the closes (HTF off)."""
    with np.errstate(invalid="ignore"):
        f0 = d * (c - r["ema_trend"]) > 0
        if model == "v1 legacy":
            f1 = (r["rsi"] > 50) & (r["rsi"] < upper) if d == 1 else (r["rsi"] < 50) & (r["rsi"] > lower)
            f2 = d * r["hist"] > 0
        else:
            f1 = d * r["trend_slope"] > 0
            f2 = c > r["prior_high"] if d == 1 else c < r["prior_low"]
        f3 = d * r["hist_delta"] > 0
        f4 = (r["adx"] >= 20) & (d * (r["di_plus"] - r["di_minus"]) > 0)
        f5 = r["vol_above"].copy()
        f6 = (r["score_max"] >= 7) & (d * (c - r["vwap"]) > 0)
    return [f0, f1, f2, f3, f4, f5, f6, np.zeros(len(c), bool)]


def evidence_from(r, c, d, model, upper, lower):
    """The evidence of side d (L272-L276): the factors that are on, each weighing 1."""
    f = factors_from(r, c, d, model, upper, lower)
    return (f[0].astype(float) + f[1] + f[2] + f[3] + f[4] + f[5] + f[6]).astype(np.float64)


def np_lines(o, h, l, c, v, t, fast, slow, trend, rsi_n, atr_n):
    """An independent numpy formulation of the indicator lines (other arithmetic: equal to rounding only)."""
    n = len(c)

    def rec(x, alpha, start, seed):
        out = np.full(n, np.nan)
        if start < n:
            out[start] = seed
            for i in range(start + 1, n):
                out[i] = out[i - 1] + alpha * (x[i] - out[i - 1])
        return out

    def ema(x, k):
        return rec(x, 2.0 / (k + 1), 0, x[0])

    def rma(x, k, first=0):
        s = first + k - 1
        return rec(x, 1.0 / k, s, np.mean(x[first:s + 1]) if s < n else nan)

    tr = np.r_[h[0] - l[0], np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])])]
    atr = rma(tr, atr_n)
    ch = np.r_[nan, np.diff(c)]
    up, dn = rma(np.maximum(ch, 0), rsi_n, 1), rma(np.maximum(-ch, 0), rsi_n, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        rsi = np.where(dn == 0, 100.0, np.where(up == 0, 0.0, 100.0 * up / (up + dn)))
    line = ema(c, 12) - ema(c, 26)
    hist = line - ema(line, 9)
    upm = np.r_[nan, np.diff(h)]
    dnm = np.r_[nan, -np.diff(l)]
    pdm = np.where((upm > dnm) & (upm > 0), upm, 0.0)
    mdm = np.where((dnm > upm) & (dnm > 0), dnm, 0.0)
    trur = rma(np.r_[nan, tr[1:]], 14, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        pdi = 100 * rma(pdm, 14, 1) / trur
        mdi = 100 * rma(mdm, 14, 1) / trur
        dx = np.abs(pdi - mdi) / np.where(pdi + mdi == 0, 1.0, pdi + mdi)
    adx = 100 * rma(dx, 14, 14)
    sma42 = np.full(n, np.nan)
    sma42[atr_n - 1 + 41:] = sliding_window_view(atr[atr_n - 1:], 42).mean(axis=1)
    vm = np.full(n, np.nan)
    vm[20:] = sliding_window_view(v, 20).mean(axis=1)[:-1]
    ph = np.full(n, np.nan)
    ph[10:] = sliding_window_view(h, 10).max(axis=1)[:-1]
    sl = np.full(n, np.nan)
    sl[10:] = sliding_window_view(l, 11).min(axis=1)
    day = t // DAY
    hl3 = (h + l + c) / 3
    vw = np.full(n, np.nan)
    for i in range(n):
        j = i
        while j > 0 and day[j - 1] == day[i]:
            j -= 1
        vw[i] = np.sum(hl3[j:i + 1] * v[j:i + 1]) / np.sum(v[j:i + 1])
    return {"ema_fast": ema(c, fast), "ema_slow": ema(c, slow), "ema_trend": ema(c, trend), "atr": atr,
            "atr_mean": sma42, "rsi": rsi, "hist": hist, "di_plus": pdi, "di_minus": mdi, "adx": adx,
            "vol_mean": vm, "prior_high": ph, "swing_low": sl, "vwap": vw}


@pytest.mark.parametrize("seed, p0, vol, tick", [(21, 2000.0, 2.0, 0.001), (22, 60000.0, 150.0, 0.01)])
def test_indicator_lines_against_numpy(seed, p0, vol, tick):
    r, (o, h, l, c, v, t) = walk_run(1200, seed, p0=p0, vol=vol, tick=tick, preset="Default")
    q = np_lines(o, h, l, c, v, t, 9, 21, 55, 13, 14)
    scale = float(np.max(np.abs(c)))
    for k, x in q.items():
        a = r[k]
        assert same(np.isnan(a), np.isnan(x)), k
        tol = 1e-9 * scale if k in ("ema_fast", "ema_slow", "ema_trend", "vwap", "prior_high", "swing_low") \
            else 1e-7 * max(1.0, float(np.nanmax(np.abs(x))))
        assert np.allclose(a, x, rtol=0, atol=tol, equal_nan=True), k


def gate_from(r, i, d, p):
    """``gate(d, ...)`` at bar i recomputed from the outputs (L474-L501; HTF off, "Cap and flag", no extension
    limit): the first failing test, before phase 2's momentum rule."""
    momentum = r["bull_momentum"][i] if d == 1 else r["bear_momentum"][i]
    side = "long" if d == 1 else "short"
    if not r["ready"][i]:
        return 1
    if not r["date_allowed"][i]:
        return 2
    if not r["session_allowed"][i]:
        return 3
    if p["vol_mode"] == "Skip Signals" and r["high_vol"][i]:
        return 4
    if not momentum:
        return 5
    if (r["rsi"][i] >= p["upper"]) if d == 1 else (r["rsi"][i] <= p["lower"]):
        return 6
    if (r["bull_score"][i] if d == 1 else r["bear_score"][i]) + 1e-9 < p["ratio"] * r["score_max"][i]:
        return 8
    if not r[f"plan_valid_{side}"][i]:
        return 9
    return 0


@pytest.mark.parametrize("tf, preset", [(HOUR, "Default"), (4 * HOUR, "Swing"), (DAY, "Swing")])
def test_plan_gate_and_factors_recomputed(tf, preset):
    """At every bar and for both sides: the plan (L283-L300) and the gate (L474-L501) recomputed from the output
    series; the factor bits and the evidence (L261-L278); a candidate's code is its side's gate, 5 without momentum."""
    r, (o, h, l, c, v, t) = walk_run(2500, 30 + tf // HOUR, tf=tf)
    fast, slow, trend, rsi_n, atr_n, score, sl_mult = O.profile(preset)
    band = O.rsi_band_of(rsi_n)
    p = dict(vol_mode="Skip Signals", upper=50 + band, lower=50 - band, ratio=O.required_ratio_of(score, True, "All"))
    px = O.TickPrices(0.001)
    n = len(c)
    assert np.all(r["swing_high"][10:] == sliding_window_view(h, 11).max(axis=1))
    assert np.all(r["swing_low"][10:] == sliding_window_view(l, 11).min(axis=1))
    for i in range(n):
        for d, side in ((1, "long"), (-1, "short")):
            assert r[f"gate_{side}"][i] == gate_from(r, i, d, p), (i, side)
            pl = O.make_plan(d, c[i], r["atr"][i], r["swing_low"][i], r["swing_high"][i], sl_mult, 1, True, 2.0,
                             (1.0, 2.0, 3.0), 2, True, px)
            got = tuple(r[f"plan_{k}_{side}"][i] for k in ("stop", "risk", "tp1", "tp2", "tp3"))
            want = (px.fl(pl["stop"]), pl["risk"], px.fl(pl["p1"]), px.fl(pl["p2"]), px.fl(pl["p3"]))
            assert same(np.array(got), np.array(want)), (i, side)
            assert r[f"plan_origin_{side}"][i] == pl["origin"] and r[f"plan_valid_{side}"][i] == pl["valid"]
            assert r[f"plan_capped_{side}"][i] == pl["capped"]
    warm = np.isfinite(r["atr"]) & np.isfinite(r["swing_low"])
    assert np.all(r["plan_origin_long"][~warm] == -1) and not np.any(r["plan_valid_long"][~warm])
    assert np.all(r["plan_stop_long"][warm] < c[warm]) and np.all(r["plan_stop_short"][warm] > c[warm])
    cap = {HOUR: 2.25, 4 * HOUR: 3.75, DAY: 3.75}[tf]                  # max(1.5 x stop ATR, 2 ATR)
    assert np.all(c[warm] - r["plan_stop_long"][warm] <= cap * r["atr"][warm] * (1 + 1e-12) + 0.001)
    assert np.all(r["plan_e"] == c)
    cd = r["cand_dir"] != 0
    assert cd.sum() > 20
    gate = np.where(r["cand_dir"] == 1, r["gate_long"], r["gate_short"])
    mom = np.where(r["cand_dir"] == 1, r["bull_momentum"], r["bear_momentum"])
    assert np.all(r["cand_code"][cd] == np.where(mom, gate, 5)[cd]) and np.all(r["cand_code"][~cd] == -1)
    for d, side, key in ((1, "long", "bull"), (-1, "short", "bear")):
        f = factors_from(r, c, d, "v2 decorrelated", 50 + band, 50 - band)
        bits = sum((f[k].astype(np.int64) << k) for k in range(8)).astype(np.uint8)
        assert same(r[f"{key}_factors"], bits), side
        assert same(r[f"{key}_score"], evidence_from(r, c, d, "v2 decorrelated", 50 + band, 50 - band)), side
        grades = np.array([O.grade_of(x) for x in (r[f"{key}_score"] / r["score_max"]).tolist()], np.int8)
        assert same(r[f"grade_{side}"], grades), side


def check_engine_invariants(r, o, h, l, c, t, start=0):
    """The model trade's state machine (L507-L686), from the outputs only."""
    n = len(c)
    sig = r["signal"]
    on = sig != 0
    pos = np.where(r["trade_active"], r["trade_dir"], 0).astype(np.int64)    # the open trade's side at the close
    prev = np.r_[0, pos[:-1]]
    ex = r["exit_reason"] != 0
    assert same(ex, r["exit_event"])
    assert same(r["sl_event"], np.isin(r["exit_reason"], (O.EXIT_SL, O.EXIT_STEP)))
    # the labels: accepted candidates, only on ready bars of the window
    assert np.all(sig[on] == r["cand_dir"][on]) and np.all(r["cand_code"][on] == 0)
    assert not np.any(r["already_open"][on])
    assert np.all(r["ready"][on] & r["date_allowed"][on] & r["warmed"][on]) and not np.any(sig[t < start])
    assert np.all(pos[on] == sig[on]) and not np.any(r["signal_reentry"] & ~on)
    cd = r["cand_dir"] != 0
    assert not np.any(r["already_open"][~cd] | r["cand_reentry"][~cd]) and np.all(r["cand_code"][~cd] == -1)
    gate = np.where(r["cand_dir"] == 1, r["gate_long"], r["gate_short"])
    mom = np.where(r["cand_dir"] == 1, r["bull_momentum"], r["bear_momentum"])
    assert np.all(r["cand_code"][cd] == np.where(mom, gate, 5)[cd])
    cs = np.where(r["bull_cross"] & (r["gate_long"] == 0), 1, np.where(r["bear_cross"] & (r["gate_short"] == 0), -1, 0))
    assert same(r["cross_accept"], cs.astype(np.int8))
    # the exits: only of a trade open at the previous close; nothing else changes the position
    assert np.all(prev[ex] != 0)
    assert np.all(np.isnan(r["exit_price"][~ex])) and np.all(np.isfinite(r["exit_price"][ex]))
    keep = ~on & ~ex
    assert np.all(pos[keep] == prev[keep]) and np.all(pos[ex & ~on] == 0)
    rev = r["exit_reason"] == O.EXIT_REVERSAL
    assert np.all(sig[rev] == -prev[rev]) and np.all(r["exit_price"][rev] == c[rev])
    for i in np.flatnonzero(ex).tolist():
        s, s0 = r["trade_stop"][i - 1], r["trade_initial_stop"][i - 1]
        why = int(r["exit_reason"][i])
        if why in (O.EXIT_SL, O.EXIT_STEP):
            assert (why == O.EXIT_SL) == (s == s0), i
            if prev[i] == 1:
                assert l[i] <= s + 1e-9 and r["exit_price"][i] == min(o[i], s), i
            else:
                assert h[i] >= s - 1e-9 and r["exit_price"][i] == max(o[i], s), i
        elif why == O.EXIT_TP3:
            assert r["tp3_event"][i] and r["exit_price"][i] == r["trade_tp3"][i - 1], i
            assert (h[i] >= r["trade_tp3"][i - 1]) if prev[i] == 1 else (l[i] <= r["trade_tp3"][i - 1])
    # the same trade from bar to bar: its fixed fields stay, its stop moves only on stop events and only ahead
    fixed = ("trade_entry_bar", "trade_entry", "trade_initial_stop", "trade_risk", "trade_tp1", "trade_tp2",
             "trade_tp3")
    for i in range(1, n):
        if pos[i] != 0 and prev[i] == pos[i] and not on[i]:
            assert all(r[k][i] == r[k][i - 1] for k in fixed), i
            if r["stop_event"][i]:
                assert pos[i] * (r["trade_stop"][i] - r["trade_stop"][i - 1]) > 0, i
            else:
                assert r["trade_stop"][i] == r["trade_stop"][i - 1], i
    # a re-entry label follows a stop / TP3 exit of a trade of the same cycle; reentries_used counts them
    for i in np.flatnonzero(r["signal_reentry"]).tolist():
        side = int(sig[i])
        j = int(r["cycle_bar"][i])
        assert r["cycle_dir"][i] == side and (r["bull_cross"][j] if side == 1 else r["bear_cross"][j])
        assert np.any(np.isin(r["exit_reason"][j:i + 1], (O.EXIT_SL, O.EXIT_STEP, O.EXIT_TP3)))
        assert prev[i] == 0 or r["exit_reason"][i] != 0
        assert r["reentries_used"][i] == np.sum(r["signal_reentry"][j:i + 1])
    crosses = r["bull_cross"] | r["bear_cross"]
    assert np.all(r["cycle_bar"][crosses] == np.flatnonzero(crosses))
    # the entry: a new trade with its side's plan of the label bar
    for i in np.flatnonzero(on).tolist():
        side = "long" if sig[i] == 1 else "short"
        assert r[f"plan_valid_{side}"][i] and r["trade_entry_bar"][i] == i and r["trade_entry"][i] == r["plan_e"][i]
        for k in ("stop", "risk", "tp1", "tp2", "tp3"):
            want = r[f"plan_{k}_{side}"][i]
            assert r[f"trade_{'initial_stop' if k == 'stop' else k}"][i] == want, (i, k)
        assert r["trade_origin"][i] == r[f"plan_origin_{side}"][i] and r["trade_grade"][i] == r[f"grade_{side}"][i]
        assert r["trade_reentry"][i] == r["signal_reentry"][i]
        assert not (r["trade_hit1"][i] or r["trade_hit2"][i] or r["trade_hit3"][i] or r["trade_ambiguous"][i])


@pytest.mark.parametrize("seed, tf, kw", [(40, HOUR, {}), (41, 4 * HOUR, {}), (42, DAY, {}),
                                          (43, HOUR, dict(max_reentries=3, confirm_window=2)),
                                          (44, 4 * HOUR, dict(vol_mode="Widen SL", structure_policy="Skip entry",
                                                              max_extension=1.0, grade_filter="A+ and A")),
                                          (45, HOUR, dict(tick_math="float", trail=False, full_tp3=False))])
def test_engine_invariants_on_walks(seed, tf, kw):
    r, (o, h, l, c, v, t) = walk_run(4000, seed, tf=tf, **kw)
    need = 5 if not kw else 1
    assert (r["signal"] == 1).sum() >= need and (r["signal"] == -1).sum() >= need
    check_engine_invariants(r, o, h, l, c, t)
    if not kw:
        assert r["signal_reentry"].sum() >= 1
        assert np.all(r["pending_dir"] == 0)


def test_alternative_readings_change_only_what_they_read():
    """Each reading's keyword changes the lines it reads and leaves the others bit for bit."""
    r, (o, h, l, c, v, t) = walk_run(1500, 50)
    base = dict(t=t, tf_seconds=HOUR, mintick=0.001, start=0)
    a = O.ps(o, h, l, c, v, rsi_band=20.0, **base)
    assert same(a["rsi"], r["rsi"]) and same(a["bull_score"], r["bull_score"])
    b = O.ps(o, h, l, c, v, score_eps=0.0, **base)
    assert same(b["signal"], r["signal"])                              # no product sits a hair above a score
    anchors = np.zeros(len(c), bool)
    anchors[::24] = True
    d = O.ps(o, h, l, c, v, vwap_anchor=anchors, **base)
    assert same(d["vwap"], r["vwap"])                                  # bars from 00:00: the same days
    anchors[::12] = True
    d = O.ps(o, h, l, c, v, vwap_anchor=anchors, **base)
    assert not same(d["vwap"], r["vwap"]) and same(d["ema_fast"], r["ema_fast"])
    f = O.ps(o, h, l, c, v, tick_math="float", **base)
    for k in O.FLOAT_KEYS:
        if not k.startswith(("plan_", "trade_", "exit_")):
            assert same(f[k], r[k]), k


# ───────────────────────────── 4. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed, tf, kw", [(60, HOUR, {}), (61, 4 * HOUR, dict(confirm_window=2, max_reentries=2))])
def test_truncation_invariance(seed, tf, kw):
    full, (o, h, l, c, v, t) = walk_run(1500, seed, tf=tf, **kw)
    sig = np.flatnonzero(full["signal"])
    ex = np.flatnonzero(full["exit_reason"])
    cuts = sorted({0, 1, 13, 14, 27, 46, 164, 165, 166, 700, 1499} | set(sig[:3].tolist())
                  | set((sig[:3] - 1).tolist()) | set(ex[:3].tolist()))
    for T in cuts:
        part = O.ps(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], v[:T + 1], t=t[:T + 1], tf_seconds=tf, mintick=0.001,
                    start=0, **kw)
        for k in O.KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)


# ───────────────────────────── 5. the real bars (to 2026-11-13) ─────────────────────────────

TFS = {"1H": 3600, "4H": 14400, "1D": 86400}
REAL_END = "2026-11-13"                 # exclusive: load3's own end before both freezes, written out
REAL_ENV = "TRADEIQ3_REAL_PORTS"         # the opt-in of the real-bar test (run through heavy.sh)


@contextlib.contextmanager
def real_step(symbol, tf, step):
    """A step of the real-bar test, which reads bars before 2021-01-01: it reports pass or fail only, with the step's
    name and the error's type (PREREG 3.4, 11 item 9). Neither an assertion's message nor pytest's introspection of
    it (this module's asserts are rewritten) is printed, since either could name a bar or a value of the whole span:
    the failure has no traceback (``pytrace=False``) and is not chained to the error (``from None``; in a
    ``contextlib`` helper the ``with`` statement is still handling the error when this frame raises, so raising after
    the handler alone would still chain it). Skips pass through. Never run the real-bar test with ``--full-trace``
    before both freezes: it prints ``contextlib``'s frames with their arguments, the error among them."""
    failed = None
    try:
        yield
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 3.4, 11 item 9)
        failed = type(e).__name__
    if failed is not None:
        raise pytest.fail.Exception(f"{symbol} {tf}: {step} failed ({failed})", pytrace=False) from None


@pytest.fixture(scope="module")
def real():
    """The study's 1H / 4H / 1D bars of one symbol from the shim (PREREG 3.3): ``tradeiq3_market.load3(symbol,
    end="2026-11-13")``, from its data start to 2026-11-13 00:00 UTC (exclusive), and ``Context3``, with the PREREG
    volume of ``Context3.volume`` (gold tick volume, BTC Binance volume from the klines load3 set) and the tick volume;
    only the arrays the script reads are kept (one symbol in memory). Opt-in: without TRADEIQ3_REAL_PORTS=1 the test
    skips here, before the store is touched (run it through heavy.sh, PREREG 3.6). A missing store skips; any other
    error of ``load3`` is reported by its type only (``real_step``)."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    from backtesting.data import store
    from backtesting.research import tradeiq3_market as T3
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            start = T3.DATA_START[symbol]
            with pytest.MonkeyPatch.context() as mp:
                mp.delenv("ALCADEIAS_STORE_DIR", raising=False)  # the repository's own store, as the shim's tests do
                months = store.available_months(symbol)
                if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                    pytest.skip(f"the tick store of {symbol} is not on this machine")
                with real_step(symbol, "1H / 4H / 1D", "load3"):
                    try:
                        mk = T3.load3(symbol, end=REAL_END)
                    except FileNotFoundError:
                        pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
            out = {}
            with real_step(symbol, "1H / 4H / 1D", "building the bars"):
                ctx = T3.Context3(mk)
                for tf in TFS:
                    b = ctx.bars(tf)
                    keep = np.asarray(b.complete, bool)
                    out[tf] = NS(t=b.t[keep].copy(), tc=b.tc[keep].copy(), o=b.o[keep].copy(), h=b.h[keep].copy(),
                                 l=b.l[keep].copy(), c=b.c[keep].copy(),
                                 v=np.asarray(ctx.volume(tf), np.float64)[keep].copy(),
                                 tick_v=np.asarray(ctx.volume(tf, source="tick"), np.float64)[keep].copy(),
                                 tick=float(mk.tick), m1_end=int(mk.t[-1]) + 60, klines=mk.klines is not None)
                del ctx, mk
            cache[symbol] = out
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_real_bars_smoke(symbol, real):
    bars = real(symbol)
    cut = O.parse_time(REAL_END)
    T = O.parse_time("2023-06-15 12:00")
    for tf, sec in TFS.items():
        b = bars[tf]
        with real_step(symbol, tf, "the cut, the tick grid and the volume source"):
            assert int(b.tc[-1]) <= cut and b.m1_end <= cut                 # nothing after 2026-11-13
            scale = round(1 / b.tick)
            for x in (b.o, b.h, b.l, b.c):                             # the store's prices are k / 10^digits
                assert np.array_equal(np.round(x * scale) / scale, x)
            assert b.klines == symbol.startswith("BTC")                 # BTC's Binance volume: load3's klines
        with real_step(symbol, tf, "the contract"):
            r = O.ps(b.o, b.h, b.l, b.c, b.v, t=b.t, tc=b.tc, tf_seconds=sec, mintick=b.tick)
            assert tuple(r) == O.KEYS and all(r[k].dtype == O.DTYPES[k] and r[k].size == b.c.size for k in O.KEYS)
        with real_step(symbol, tf, "the engine's invariants"):
            check_engine_invariants(r, b.o, b.h, b.l, b.c, b.t, start=O.START_DEFAULT)
        with real_step(symbol, tf, "the labels, the warm-up and the series after the start date"):
            after = b.t >= O.START_DEFAULT
            assert (r["signal"][after] == 1).sum() >= 5 and (r["signal"][after] == -1).sum() >= 5
            assert np.all(r["warmed"][after])                          # the data start leaves the warm-up done
            assert np.all(r["score_max"][after] == (6.0 if tf == "1D" else 7.0))
            assert np.all(r["pending_dir"] == 0) and np.all(r["htf_bias"] == 0)
            for k in ("ema_fast", "atr", "rsi", "hist", "adx", "atr_mean", "vol_mean"):
                assert np.all(np.isfinite(r[k][after])), k
        with real_step(symbol, tf, "a cut at one T"):
            i = int(np.searchsorted(b.tc, T, side="right")) - 1
            part = O.ps(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1], b.v[:i + 1], t=b.t[:i + 1],
                        tc=b.tc[:i + 1], tf_seconds=sec, mintick=b.tick)
            for k in O.KEYS:
                assert same(part[k], r[k][:i + 1]), k
        if symbol.startswith("BTC"):                                   # the second volume reading runs as well
            with real_step(symbol, tf, "the tick volume reading"):
                q = O.ps(b.o, b.h, b.l, b.c, b.tick_v, t=b.t, tc=b.tc, tf_seconds=sec, mintick=b.tick)
                check_engine_invariants(q, b.o, b.h, b.l, b.c, b.t, start=O.START_DEFAULT)
                assert same(q["ema_fast"], r["ema_fast"]) and same(q["adx"], r["adx"])


def test_real_step_reports_pass_or_fail_only():
    """``real_step`` on planted failures (synthetic values, no market data): one failure with the step's name and the
    error's type, no traceback, not chained to the error, so pytest's report (``-l`` too) holds neither the error's
    message nor the rewritten introspection of a failed assert; skips pass through."""
    secret = 1234.567
    x = np.array([secret, 1999.75])                                 # "the whole span's prices"

    def failure_of(fn):
        with pytest.raises(pytest.fail.Exception) as ei:
            with real_step("XAUUSDm", "4H", "the tick grid"):
                fn()
        f = ei.value
        shown = str(ei.getrepr(style="value", funcargs=True, showlocals=True, chain=True))
        assert f.pytrace is False and f.__cause__ is None and f.__suppress_context__
        assert "1234.567" not in shown and "1999.75" not in shown and "During handling" not in shown, shown
        return str(f)

    def value_error():
        raise ValueError(f"o: {secret} is not a multiple of the tick 0.01")

    def rewritten_assert():
        assert np.array_equal(np.round(x * 100) / 100, x)

    assert failure_of(value_error) == "XAUUSDm 4H: the tick grid failed (ValueError)"
    assert failure_of(rewritten_assert) == "XAUUSDm 4H: the tick grid failed (AssertionError)"
    with pytest.raises(pytest.skip.Exception):
        with real_step("XAUUSDm", "1H / 4H / 1D", "load3"):
            pytest.skip("the tick store is not on this machine")
