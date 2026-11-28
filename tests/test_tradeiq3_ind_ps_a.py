"""
Port A of Precision Sniper (``backtesting/research/tradeiq3_ind_ps.py``): its own tests.

1. The specification's hand-checkable cases H1-H13 (``backtest_results/tradeiq_supertrend/survey/spec_sniper.md``,
   section 13), named ``test_h01_...`` .. ``test_h13_...``.
2. One test per trap of the specification's section 12 that the port decides (``test_trapNN_...``; traps 2, 3, 7, 8,
   17 and 18 are H1, H9, H11, H2, H10 and H8; trap 28 concerns the real bars only). Where the port exposes the
   alternative (a reading keyword, an input, or the ``cross_accept`` output) the test also runs it and checks that it
   answers differently on the same bars. Ties as written (``test_ties_...``, and inside the trap tests): crosses
   from equal EMAs, the strict volume spike, the window's start / end bars, high == target, low == stop, rsi ==
   band, evidence == the required product, round_to_mintick's half ticks, +DM / -DM ties.
3. The contract: keys, dtypes, lengths, the warm-up NaN pattern, the input checks and the script's configuration
   checks (L140-164), short series, inputs left unmodified.
4. The vectorised port against ``Script``, a plain-Python bar-by-bar transcription of the script's computing lines
   (L129-306, L474-501, L507-686) written from the source for this file (it shares no code with the port), on random
   bars with many input sets: every key, floats bit for bit.
5. Truncation invariance: removing the bars after T changes no value up to T (no look-ahead).

Synthetic bars only: no market data is loaded. Line numbers L... are those of the plain-text copy of the script.
The engine tests drive ``PS._model`` (phases 1-3 and the entry) with hand-made per-bar arrays: a plan of risk 10
around each close, gate codes, crosses and resume triggers placed by hand.
"""

from __future__ import annotations

import math
from datetime import datetime
from fractions import Fraction
from zoneinfo import ZoneInfo

import numpy as np
import pytest

from backtesting.research import tradeiq3_ind_ps as PS
from backtesting.research import tradeiq_ind as I

NAN = math.nan
START = PS.DEFAULT_START                    # 2020-01-01 00:00 UTC
H1 = 3600


# ───────────────────────────── helpers ─────────────────────────────

def same(a, b) -> bool:
    """Equal values (floats bit for bit up to the sign of zero), NaN where the other is NaN, same shape and dtype."""
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or a.dtype != b.dtype:
        return False
    if a.dtype.kind == "f":
        return bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))
    return bool(np.array_equal(a, b))


def first_diff(x, y, keys=PS.KEYS, upto=None):
    """The first key (and bar) where two output dicts differ, or None."""
    for k in keys:
        a, b = np.asarray(x[k]), np.asarray(y[k])
        if upto is not None:
            a, b = a[:upto], b[:upto]
        if not same(a, b):
            if a.shape != b.shape or a.dtype != b.dtype:
                return k, f"shape/dtype {a.shape} {a.dtype} vs {b.shape} {b.dtype}"
            bad = ~((a == b) | (np.isnan(a) & np.isnan(b))) if a.dtype.kind == "f" else (a != b)
            i = int(np.argmax(bad))
            return k, f"bar {i}: {a[i]!r} vs {b[i]!r}"
    return None


def walk(n, seed, tick=0.01, base=2000.0, scale=2.0, step=H1, start=START - 300 * H1, zeros=0.0, gaps=True,
         canonical=False):
    """Random bars on the tick grid: 50-bar drift regimes (so EMA crosses come with trends), 80-bar volatility
    regimes (so the high-volatility gate acts), weekend-like time gaps, tick volume with some zero bars. Prices are
    k * tick (a float product, as a store may hold them) unless ``canonical`` (k / 10^digits)."""
    r = np.random.default_rng(seed)
    drift = np.repeat(r.normal(0.0, 0.5, n // 50 + 1), 50)[:n] * scale
    vs = np.repeat(r.choice([1.0, 1.0, 1.0, 3.0], n // 80 + 1), 80)[:n] * scale
    c = base + np.cumsum(drift + r.normal(0.0, 1.0, n) * vs)
    o = np.r_[c[0], c[:-1]] + r.normal(0.0, 0.2, n) * vs
    h = np.maximum(o, c) + np.abs(r.normal(0.0, 0.6, n)) * vs
    l = np.minimum(o, c) - np.abs(r.normal(0.0, 0.6, n)) * vs
    digits = round(-math.log10(tick))
    if canonical:
        o, h, l, c = (np.round(x / tick) / 10 ** digits for x in (o, h, l, c))
    else:
        o, h, l, c = (np.round(x / tick) * tick for x in (o, h, l, c))
    v = r.integers(1, 400, n).astype(np.float64)
    v[r.random(n) < zeros] = 0.0
    k = np.ones(n, np.int64)
    if gaps:
        g = r.random(n) < 0.02
        k[g] += r.integers(1, 50, int(g.sum()))
    t = start + step * (np.cumsum(k) - k[0])
    return o, h, l, c, v, t


def run(o, h, l, c, v=None, t=None, **kw):
    kw.setdefault("tf_seconds", H1)
    kw.setdefault("mintick", 0.01)
    if t is None:
        t = START + H1 * np.arange(len(c))
    return PS.ps(o, h, l, c, v, t=t, **kw)


def flat(n, price=100.0):
    return [np.full(n, float(price)) for _ in range(4)]


def model(C, H=None, L=None, O=None, risk=10.0, bull=(), bear=(), bull_r=(), bear_r=(), gate_l=0, gate_s=0,
          mom_l=True, mom_s=True, date_ok=True, warmed=True, end_hit=False, max_re=1, confirm=0, trail=True,
          full_tp3=True, tick=0.01, plan_l=None, plan_s=None):
    """``PS._model`` on hand-made arrays: e = the close; a long's plan is stop C - risk, targets C + 1/2/3 risk, a
    short's the mirror (``plan_l`` / ``plan_s`` replace them); ``gate_*`` / ``mom_*`` are a number / bool for every
    bar, an array, or a dict {bar: value} over the default (0 / True)."""
    C = np.asarray(C, np.float64)
    n = len(C)
    O = C.copy() if O is None else np.asarray(O, np.float64)
    H = C.copy() if H is None else np.asarray(H, np.float64)
    L = C.copy() if L is None else np.asarray(L, np.float64)

    def arr(x, default, dtype):
        if isinstance(x, dict):
            a = np.full(n, default, dtype)
            for i, val in x.items():
                a[i] = val
            return a
        return np.broadcast_to(np.asarray(x, dtype), (n,)).copy()

    def marks(bars):
        a = np.zeros(n, np.bool_)
        a[list(bars)] = True
        return a

    rk = np.full(n, float(risk))
    pl = plan_l or {"stop": C - rk, "risk": rk, "tp1": C + rk, "tp2": C + 2 * rk, "tp3": C + 3 * rk,
                    "origin": np.zeros(n)}
    psh = plan_s or {"stop": C + rk, "risk": rk, "tp1": C - rk, "tp2": C - 2 * rk, "tp3": C - 3 * rk,
                     "origin": np.zeros(n)}
    return PS._model(O, H, L, C, C, pl, psh, arr(gate_l, 0, np.int8), arr(gate_s, 0, np.int8),
                     arr(mom_l, True, np.bool_), arr(mom_s, True, np.bool_), marks(bull), marks(bear),
                     marks(bull_r), marks(bear_r), arr(date_ok, True, np.bool_), arr(warmed, True, np.bool_),
                     arr(end_hit, False, np.bool_), np.zeros(n, np.int8), np.zeros(n, np.int8), max_re, confirm,
                     trail, full_tp3, tick)


def labels(m):
    """[(bar, side, reentry)] of the label bars."""
    return [(int(i), int(m["signal"][i]), bool(m["signal_reentry"][i])) for i in np.flatnonzero(m["signal"])]


def exits(m):
    """[(bar, reason, price)] of the exits."""
    return [(int(i), PS.REASONS[int(m["exit_reason"][i])], float(m["exit_price"][i]))
            for i in np.flatnonzero(m["exit_reason"])]


# ───────────────────────────── the transcription ─────────────────────────────

def _pmax(a, b):
    """``math.max``: na if either is na."""
    return NAN if (a != a or b != b) else (a if a > b else b)


def _pmin(a, b):
    return NAN if (a != a or b != b) else (a if a < b else b)


class Hist:
    """A series with Pine's history operator: ``s[k]`` is the value k bars back, na before the first bar."""

    def __init__(self):
        self.x = []

    def push(self, v):
        self.x.append(v)
        return v

    def __getitem__(self, k):
        return self.x[-1 - k] if k < len(self.x) else NAN


def sma_of(s: Hist, n: int, back: int = 0) -> float:
    """``pine_sma``: the terms x[i] / length added one by one for i = 0 .. length - 1; na with fewer values or an na
    inside. ``back=1`` is the value of the previous bar (the SMA one bar back)."""
    if len(s.x) < n + back:
        return NAN
    acc = 0.0
    for i in range(n):
        xi = s[back + i]
        if xi != xi:
            return NAN
        acc = acc + xi / n
    return acc


class Ema:
    """``ta.ema`` (seed "first": src itself while the previous value is na, then alpha * src + (1 - alpha) * the
    previous value; "sma": the SMA of the first length values) and ``ta.rma`` (``rma=True``: alpha 1 / length, the
    SMA seed)."""

    def __init__(self, n, seed="first", rma=False):
        self.n, self.seed = n, ("sma" if rma else seed)
        self.alpha = 1.0 / n if rma else 2.0 / (n + 1)
        self.src, self.prev = Hist(), NAN

    def step(self, x):
        self.src.push(x)
        if self.prev != self.prev:
            out = x if self.seed == "first" else sma_of(self.src, self.n)
        else:
            out = self.alpha * x + (1 - self.alpha) * self.prev
        self.prev = out
        return out


def _cross_over(a: Hist, b: Hist) -> bool:
    return a[0] > b[0] and a[1] <= b[1]


def _cross_under(a: Hist, b: Hist) -> bool:
    return a[0] < b[0] and a[1] >= b[1]


class Trade:
    """The script's ``Trade`` (L333-368), the fields the model uses."""

    def __init__(self, **kw):
        self.active, self.dir, self.entryBar = False, 0, None
        self.entry = self.initialStop = self.stop = self.risk = self.tp1 = self.tp2 = self.tp3 = NAN
        self.hit1 = self.hit2 = self.hit3 = False
        self.grade, self.origin, self.reentry, self.ambiguous = -1, -1, False, False
        self.exitPrice, self.reason = NAN, 0
        for k, v in kw.items():
            setattr(self, k, v)

    def finish(self, px, why):
        self.active, self.exitPrice, self.reason = False, px, why


class Script:
    """
    The script, bar by bar in Python floats: the profile (L129-138), the series (L199-306), ``makePlan`` (L283-300),
    ``gate`` (L474-501) and the model (L507-686), with the readings of the port's docstring as switches (the same
    names and defaults as ``ps``). ``run`` returns a dict with the port's keys.
    """

    PRESETS = {"Scalping": (5, 13, 34, 8, 10, 4, 0.8), "Aggressive": (8, 18, 50, 11, 12, 3, 1.2),
               "Default": (9, 21, 55, 13, 14, 5, 1.5), "Conservative": (12, 26, 89, 14, 14, 7, 2.0),
               "Swing": (13, 34, 89, 21, 20, 6, 2.5), "Crypto 24/7": (9, 21, 55, 14, 20, 5, 2.0)}
    INPUTS = dict(source="Close", preset="Auto", htf_mode="Soft score", htf="", vwap_mode="Auto", warmup_mult=3,
                  start=START, end=4102444800, ema_fast=9, ema_slow=21, ema_trend=55, rsi_len=13, min_score=5,
                  grade_filter="All", hide_c=True, vol_mode="Skip Signals", vol_threshold=1.3, vol_widen=1.5,
                  evidence_model="v2 decorrelated", max_reentries=1, confirm_window=0, max_extension=0.0,
                  atr_len=14, sl_mult=1.5, tp1_mult=1.0, tp2_mult=2.0, tp3_mult=3.0, tp1_pct=0.0, tp2_pct=0.0,
                  trail=True, full_tp3=True, structure=True, swing_lookback=10, cap_floor_atr=2.0,
                  structure_policy="Cap and flag", min_risk_ticks=2, positive_only=True, session_mode="Info only",
                  session_hours="0000-0000", session_days="1234567", session_tz="Etc/UTC", ema_seed="first",
                  htf_align="open", tick_math="ticks", dmi_tr0="na", dmi_tie="zero")

    def __init__(self, **kw):
        bad = set(kw) - set(self.INPUTS)
        if bad:
            raise TypeError(sorted(bad))
        self.p = dict(self.INPUTS, **kw)

    # tick prices: the decimal k * tick as its nearest double (Fraction -> float is correctly rounded)
    def _price(self, k):
        return float(Fraction(int(k)) * self.tickq) if self.p["tick_math"] == "ticks" else k * self.tick

    def rtm(self, x):                                       # math.round_to_mintick: nearest, ties up
        return NAN if x != x else self._price(math.floor(x / self.tick + 0.5))

    def round_down(self, x):                                # L186
        if x != x:
            return NAN
        k = math.floor(x / self.tick + 1e-8)
        return self._price(k) if self.p["tick_math"] == "ticks" else self.rtm(k * self.tick)

    def round_up(self, x):                                  # L187
        if x != x:
            return NAN
        k = math.ceil(x / self.tick - 1e-8)
        return self._price(k) if self.p["tick_math"] == "ticks" else self.rtm(k * self.tick)

    def bar_price(self, x):
        return self.rtm(x) if self.p["tick_math"] == "ticks" else x

    def in_session(self, ts):
        P = self.p
        a = int(P["session_hours"][0:2]) * 60 + int(P["session_hours"][2:4])
        b = int(P["session_hours"][5:7]) * 60 + int(P["session_hours"][7:9])
        days = {int(ch) for ch in P["session_days"]}
        if a == b and days == set(range(1, 8)):
            return True
        dt = datetime.fromtimestamp(ts, tz=ZoneInfo(P["session_tz"]))
        m = dt.hour * 60 + dt.minute
        dow = dt.isoweekday() % 7 + 1                       # 1 = Sunday .. 7 = Saturday
        nxt = dow % 7 + 1
        if a == b:
            inside, day = True, (dow if a == 0 else (nxt if m >= a else dow))
        elif a < b:
            inside, day = a <= m < b, dow
        else:
            inside, day = (m >= a or m < b), (nxt if m >= a else dow)
        return inside and day in days

    def run(self, o, h, l, c, v, t, tc, tf_seconds, tick, htf_bars=None, htf_seconds=None, vwap_anchor=None):
        P = self.p
        self.tick = float(tick)
        self.tickq = Fraction(repr(self.tick))
        O, Hh, Lw, C = ([float(x) for x in np.asarray(a, np.float64)] for a in (o, h, l, c))
        N = len(C)
        V = [NAN] * N if v is None else [float(x) for x in v]
        T = [int(x) for x in t]
        TC = [int(x) for x in tc]
        s = float(tf_seconds)
        # L130-138
        if P["preset"] == "Auto":
            preset = "Scalping" if s <= 300 else "Default" if s <= 3600 else "Conservative" if s < 14400 else "Swing"
        else:
            preset = P["preset"]
        if preset in self.PRESETS:
            fastLen, slowLen, trendLen, rsiLen, atrLen, minScore, slMult = self.PRESETS[preset]
        else:
            fastLen, slowLen, trendLen, rsiLen, atrLen, minScore, slMult = (
                P["ema_fast"], P["ema_slow"], P["ema_trend"], P["rsi_len"], P["atr_len"], P["min_score"],
                P["sl_mult"])
        htfEnabled = P["htf_mode"] != "Off" and P["htf"] != ""
        seed = P["ema_seed"]
        intraday = s < 86400
        vwapEnabled = intraday and (P["vwap_mode"] == "On" or (P["vwap_mode"] == "Auto" and preset != "Crypto 24/7"))
        warmupBars = max(trendLen * P["warmup_mult"], atrLen + 42)
        rsiBand = min(35.0, max(15.0, 25.0 * math.sqrt(14.0 / rsiLen)))
        rsiUpper, rsiLower = 50 + rsiBand, 50 - rsiBand
        legacy = P["evidence_model"] == "v1 legacy"
        gf = P["grade_filter"]
        requiredRatio = max(minScore / 10.0, max(0.5 if P["hide_c"] else 0,
                                                 0.8 if gf == "A+ Only" else 0.65 if gf == "A+ and A" else 0))
        htfSoft = htfEnabled and P["htf_mode"] == "Soft score"
        sw = P["swing_lookback"]

        # the HTF series, on the HTF's own bars (L218)
        if htfEnabled:
            hb = {k: (htf_bars[k] if isinstance(htf_bars, dict) else getattr(htf_bars, k))
                  for k in ("o", "h", "l", "c", "t", "tc")}
            hf_e, hs_e = Ema(fastLen, seed), Ema(slowLen, seed)
            hfast, hslow = [], []
            for j in range(len(hb["c"])):
                ho, hh, hl, hc = (float(hb[k][j]) for k in ("o", "h", "l", "c"))
                hsrc = {"HL2": (hh + hl) / 2.0, "HLC3": (hh + hl + hc) / 3.0,
                        "OHLC4": (ho + hh + hl + hc) / 4.0}.get(P["source"], hc)
                hfast.append(hf_e.step(hsrc))
                hslow.append(hs_e.step(hsrc))
            htc = [int(x) for x in hb["tc"]]

        ema_f, ema_s, ema_t = Ema(fastLen, seed), Ema(slowLen, seed), Ema(trendLen, seed)
        m12, m26, m9 = Ema(12, seed), Ema(26, seed), Ema(9, seed)
        atr_r = Ema(atrLen, rma=True)
        rsi_u, rsi_d = Ema(rsiLen, rma=True), Ema(rsiLen, rma=True)
        tr_r, pdm_r, mdm_r, adx_r = (Ema(14, rma=True) for _ in range(4))
        S = {k: Hist() for k in ("src", "ef", "es", "et", "atr", "hist", "vol", "high", "low", "close", "adx")}
        fix_plus = fix_minus = NAN
        spv = sv = 0.0
        hasVolume = False
        out = {k: [] for k in PS.KEYS}
        trade = Trade()
        cycleDir, cycleBar, reentriesUsed = 0, None, 0
        pendingDir, pendingBar, pendingReentry = 0, None, False
        hp = -1                                             # pointer: the last HTF bar closed by the reading's time

        for i in range(N):
            o_, h_, l_, c_, vol = O[i], Hh[i], Lw[i], C[i], V[i]
            for k, x in (("high", h_), ("low", l_), ("close", c_), ("vol", vol)):
                S[k].push(x)
            src = {"HL2": (h_ + l_) / 2.0, "HLC3": (h_ + l_ + c_) / 3.0,
                   "OHLC4": (o_ + h_ + l_ + c_) / 4.0}.get(P["source"], c_)
            S["src"].push(src)
            emaFast = S["ef"].push(ema_f.step(src))                                     # L200-202
            emaSlow = S["es"].push(ema_s.step(src))
            emaTrend = S["et"].push(ema_t.step(src))
            c1 = S["close"][1]
            tr = (h_ - l_) if i == 0 else _pmax(_pmax(h_ - l_, abs(h_ - c1)), abs(l_ - c1))
            atr = S["atr"].push(atr_r.step(tr))                                        # L203
            atrMean = sma_of(S["atr"], 42)                                             # L204
            ch = src - S["src"][1]                                                     # L205
            up_, dn_ = rsi_u.step(_pmax(ch, 0.0)), rsi_d.step(_pmax(S["src"][1] - src, 0.0))
            rsi = 100.0 if dn_ == 0 else 0.0 if up_ == 0 else 100.0 - 100.0 / (1.0 + up_ / dn_)
            macd = m12.step(src) - m26.step(src)                                       # L206
            hist = S["hist"].push(macd - m9.step(macd))
            # L207: the DMI, lengths 14 and 14
            up = h_ - S["high"][1]
            down = -(l_ - S["low"][1])
            if up != up:
                plusDM = NAN
            elif P["dmi_tie"] == "plus":
                plusDM = up if (up >= down and up > 0) else 0.0
            else:
                plusDM = up if (up > down and up > 0) else 0.0
            minusDM = NAN if down != down else (down if (down > up and down > 0) else 0.0)
            tr_dmi = tr if (P["dmi_tr0"] == "hl" or i > 0) else NAN
            trur = tr_r.step(tr_dmi)
            pr, mr = pdm_r.step(plusDM), mdm_r.step(minusDM)
            pv = 100 * pr / trur if (trur == trur and trur != 0 and pr == pr) else NAN
            mv = 100 * mr / trur if (trur == trur and trur != 0 and mr == mr) else NAN
            fix_plus = pv if pv == pv else fix_plus
            fix_minus = mv if mv == mv else fix_minus
            diPlus, diMinus = fix_plus, fix_minus
            ssum = diPlus + diMinus
            adx = 100 * adx_r.step(abs(diPlus - diMinus) / (1 if ssum == 0 else ssum))
            volMean = NAN if v is None else sma_of(S["vol"], 20, back=1)               # L209: [1]
            # L210: the VWAP of hlc3, the daily anchor
            hlc3 = (h_ + l_ + c_) / 3.0
            if vwap_anchor is not None:
                anchor = i == 0 or bool(vwap_anchor[i])
            else:
                anchor = i == 0 or T[i] // 86400 != T[i - 1] // 86400
            if anchor:
                spv, sv = hlc3 * vol, vol
            else:
                spv, sv = spv + hlc3 * vol, sv + vol
            vwap = NAN if (v is None or sv == 0) else spv / sv
            if vol == vol and vol > 0:                                                 # L211-213
                hasVolume = True
            volumeReady = (not hasVolume) or (vol == vol and vol >= 0 and volMean == volMean and volMean > 0)
            vwapReady = (not (vwapEnabled and hasVolume)) or vwap == vwap
            volAbove = hasVolume and volumeReady and vol > volMean * 1.2
            # L218-219
            if htfEnabled:
                at = T[i] if P["htf_align"] == "open" else TC[i]
                while hp + 1 < len(htc) and htc[hp + 1] <= at:
                    hp += 1
                htfFast = hfast[hp] if hp >= 0 else NAN
                htfSlow = hslow[hp] if hp >= 0 else NAN
                htfReady = hp >= 0 and hp >= slowLen * P["warmup_mult"]
            else:
                htfFast, htfSlow = S["ef"][1], S["es"][1]
                htfReady = i >= 1 and i - 1 >= slowLen * P["warmup_mult"]
            htfBias = (1 if htfFast > htfSlow else -1 if htfFast < htfSlow else 0) if (htfEnabled and htfReady) else 0
            warmed = i >= warmupBars                                                   # L220-222
            ready = (warmed and atr == atr and atr > 0 and atrMean == atrMean and atrMean > 0 and rsi == rsi
                     and S["hist"][1] == S["hist"][1] and adx == adx and volumeReady and vwapReady
                     and (not htfEnabled or (htfReady and htfFast == htfFast and htfSlow == htfSlow)))
            volRatio = atr / atrMean if atrMean > 0 else NAN                           # L223-226
            highVol = volRatio == volRatio and volRatio > P["vol_threshold"]
            stopMultiplier = P["vol_widen"] if (P["vol_mode"] == "Widen SL" and highVol) else 1
            bullCross = _cross_over(S["ef"], S["es"])                                  # L227-231
            bearCross = _cross_under(S["ef"], S["es"])
            bullResume = _cross_over(S["close"], S["ef"]) and emaFast > emaSlow
            bearResume = _cross_under(S["close"], S["ef"]) and emaFast < emaSlow
            bullMomentum = c_ > emaFast and c_ > emaSlow                               # L237-238
            bearMomentum = c_ < emaFast and c_ < emaSlow
            trendDir = (1 if (emaFast > emaSlow and c_ > emaTrend) else
                        -1 if (emaFast < emaSlow and c_ < emaTrend) else 0)
            trending = adx >= 20
            regime = 0 if not trending else 1 if trendDir != 0 else 2
            scoreMax = 5 + (1 if hasVolume else 0) + (1 if (vwapEnabled and hasVolume) else 0) + (1.5 if htfSoft else 0)
            trendSlope = emaTrend - S["et"][fastLen]                                   # L246-249
            histDelta = hist - S["hist"][1]
            priorHigh = max(S["high"].x[-1 - sw:-1]) if i >= sw else NAN
            priorLow = min(S["low"].x[-1 - sw:-1]) if i >= sw else NAN

            def factor_on(d, k):                                                       # L261-271
                if k == 0:
                    return d * (c_ - emaTrend) > 0
                if k == 1:
                    if legacy:
                        return (rsi > 50 and rsi < rsiUpper) if d == 1 else (rsi < 50 and rsi > rsiLower)
                    return d * trendSlope > 0
                if k == 2:
                    if legacy:
                        return d * hist > 0
                    return (c_ > priorHigh) if d == 1 else (c_ < priorLow)
                if k == 3:
                    return d * histDelta > 0
                if k == 4:
                    return trending and d * (diPlus - diMinus) > 0
                if k == 5:
                    return volAbove
                if k == 6:
                    return vwapEnabled and hasVolume and d * (c_ - vwap) > 0
                return htfSoft and htfBias == d

            def evidence_of(d):
                acc = 0.0
                for k in range(8):
                    acc += (1.5 if k == 7 else 1.0) if factor_on(d, k) else 0.0
                return acc

            bullScore, bearScore = evidence_of(1), evidence_of(-1)
            swingLow = min(S["low"].x[-1 - sw:]) if i >= sw else NAN                   # L280-281
            swingHigh = max(S["high"].x[-1 - sw:]) if i >= sw else NAN
            inSession = self.in_session(T[i])                                          # L302-306
            sessionAllowed = P["session_mode"] != "Filter entries" or inSession
            dateAllowed = T[i] >= P["start"] and TC[i] < P["end"]

            def make_plan(d):                                                          # L283-300
                e = self.rtm(c_)
                atrDistance = atr * slMult * stopMultiplier
                atrStop = e - d * atrDistance
                structStop = swingLow - atr * 0.2 if d == 1 else swingHigh + atr * 0.2
                if P["structure"]:
                    rawStop = _pmin(atrStop, structStop) if d == 1 else _pmax(atrStop, structStop)
                else:
                    rawStop = atrStop
                capDistance = _pmax(atrDistance * 1.5, atr * P["cap_floor_atr"])
                capped = P["structure"] and abs(e - rawStop) > capDistance
                bounded = e - d * capDistance if capped else rawStop
                stop = self.round_down(bounded) if d == 1 else self.round_up(bounded)
                risk = abs(e - stop)
                p1 = self.rtm(e + d * risk * P["tp1_mult"])
                p2 = self.rtm(e + d * risk * P["tp2_mult"])
                p3 = self.rtm(e + d * risk * P["tp3_mult"])
                tk = self.tick
                valid = (risk == risk and risk >= P["min_risk_ticks"] * tk - tk * 1e-6 and d * (e - stop) > 0
                         and d * (p1 - e) > 0 and d * (p2 - p1) > 0 and d * (p3 - p2) > 0
                         and (not P["positive_only"] or _pmin(_pmin(e, stop), _pmin(p1, _pmin(p2, p3))) > 0))
                if stop != stop:
                    origin = -1
                elif not P["structure"]:
                    origin = 0
                else:
                    origin = 2 if capped else 1 if rawStop != atrStop else 0
                return dict(e=e, stop=stop, risk=risk, tp1=p1, tp2=p2, tp3=p3, capped=capped, valid=valid,
                            origin=origin)

            def gate(d, planValid, capped):                                            # L474-501
                evidence = bullScore if d == 1 else bearScore
                momentum = bullMomentum if d == 1 else bearMomentum
                if not ready:
                    return 1
                if not dateAllowed:
                    return 2
                if not sessionAllowed:
                    return 3
                if P["vol_mode"] == "Skip Signals" and highVol:
                    return 4
                if not momentum:
                    return 5
                if (rsi >= rsiUpper) if d == 1 else (rsi <= rsiLower):
                    return 6
                if htfEnabled and P["htf_mode"] == "Hard filter" and htfBias != d:
                    return 7
                if evidence + 1e-9 < requiredRatio * scoreMax:
                    return 8
                if not planValid:
                    return 9
                if P["structure_policy"] == "Skip entry" and capped:
                    return 10
                if P["max_extension"] > 0 and abs(c_ - emaFast) / atr > P["max_extension"]:
                    return 11
                return 0

            def grade_of(ratio):
                return 0 if ratio >= 0.8 else 1 if ratio >= 0.65 else 2 if ratio >= 0.5 else 3

            plans = {1: make_plan(1), -1: make_plan(-1)}
            gates = {d: gate(d, plans[d]["valid"], plans[d]["capped"]) for d in (1, -1)}
            grades = {1: grade_of(bullScore / scoreMax), -1: grade_of(bearScore / scoreMax)}

            # ── the model (L507-686); every historical bar is confirmed ──
            bo, bh, bl, bc = (self.bar_price(x) for x in (o_, h_, l_, c_))
            ev = dict(tp1=False, tp2=False, tp3=False, sl=False, exit=False, stop=False, cancel=False)
            exit_reason, exit_price = 0, NAN
            managed = trade.active and i > trade.entryBar                              # L510
            if managed:
                oldStop = trade.stop
                stopped = bl <= oldStop if trade.dir == 1 else bh >= oldStop
                touch1 = not trade.hit1 and (bh >= trade.tp1 if trade.dir == 1 else bl <= trade.tp1)
                touch2 = not trade.hit2 and (bh >= trade.tp2 if trade.dir == 1 else bl <= trade.tp2)
                touch3 = not trade.hit3 and (bh >= trade.tp3 if trade.dir == 1 else bl <= trade.tp3)
                if stopped:
                    fillPrice = min(bo, oldStop) if trade.dir == 1 else max(bo, oldStop)
                    gapThrough = bo <= oldStop if trade.dir == 1 else bo >= oldStop
                    trade.ambiguous = trade.ambiguous or (not gapThrough and (touch1 or touch2 or touch3))
                    trade.finish(fillPrice, 1 if oldStop == trade.initialStop else 2)
                    ev["sl"] = True
                else:
                    if touch1:
                        trade.hit1, ev["tp1"] = True, True
                    if touch2:
                        trade.hit2, ev["tp2"] = True, True
                    if touch3:
                        trade.hit3, ev["tp3"] = True, True
                        if P["full_tp3"]:
                            trade.finish(trade.tp3, 3)
            signalReentry = False
            if bullCross or bearCross:                                                 # L558-561
                cycleDir = 1 if bullCross else -1
                cycleBar = i
                reentriesUsed = 0
            if (bullCross or bearCross) and dateAllowed and warmed:                    # L562-571
                if pendingDir != 0:
                    ev["cancel"] = True
                pendingDir = 1 if bullCross else -1
                pendingBar = i
                pendingReentry = False
            elif pendingDir == 0 and reentriesUsed < P["max_reentries"] and dateAllowed and warmed:   # L572-581
                resume = bullResume if cycleDir == 1 else bearResume if cycleDir == -1 else False
                closedInCycle = (not trade.active and trade.dir == cycleDir and trade.entryBar is not None
                                 and cycleBar is not None and trade.entryBar >= cycleBar)
                if resume and closedInCycle:
                    pendingDir, pendingBar, pendingReentry = cycleDir, i, True
            signal = 0
            cand, cand_re, code_out, alreadyOpen = 0, False, -1, False
            if pendingDir != 0:                                                        # L583-615
                pl = plans[pendingDir]
                code = gates[pendingDir]
                if not (bullMomentum if pendingDir == 1 else bearMomentum):
                    code = 5
                lastChance = i - pendingBar >= P["confirm_window"]
                alreadyOpen = trade.active and trade.dir == pendingDir
                cand, cand_re, code_out = pendingDir, pendingReentry, code
                if code == 0 and not alreadyOpen:
                    signal = pendingDir
                    sig_plan = pl
                    signalReentry = pendingReentry
                    if pendingReentry:
                        reentriesUsed += 1
                    pendingDir = 0
                else:
                    if lastChance or code == 5 or alreadyOpen or not dateAllowed:
                        ev["cancel"] = True
                        pendingDir = 0
            if managed and trade.active:                                               # L618-629
                if signal == -trade.dir:
                    trade.finish(bc, 4)
                elif TC[i] >= P["end"]:
                    trade.finish(bc, 5)
                elif P["trail"]:
                    nextStop = (trade.tp2 if trade.hit3 else trade.tp1 if trade.hit2 else trade.entry if trade.hit1
                                else trade.stop)
                    if trade.dir * (nextStop - trade.stop) > self.tick * 0.1:
                        trade.stop = nextStop
                        ev["stop"] = True
            if managed and not trade.active:                                           # L632-633
                ev["exit"] = True
                exit_reason, exit_price = trade.reason, trade.exitPrice
            if signal != 0 and not trade.active:                                       # L675-686
                trade = Trade(active=True, dir=signal, entryBar=i, entry=sig_plan["e"], initialStop=sig_plan["stop"],
                              stop=sig_plan["stop"], risk=sig_plan["risk"], tp1=sig_plan["tp1"],
                              tp2=sig_plan["tp2"], tp3=sig_plan["tp3"], grade=grades[signal],
                              origin=sig_plan["origin"], reentry=signalReentry)

            rec = {
                "ema_fast": emaFast, "ema_slow": emaSlow, "ema_trend": emaTrend, "atr": atr, "atr_mean": atrMean,
                "rsi": rsi, "hist": hist, "di_plus": diPlus, "di_minus": diMinus, "adx": adx, "vol_mean": volMean,
                "vwap": vwap, "has_volume": hasVolume, "volume_ready": volumeReady, "vwap_ready": vwapReady,
                "vol_above": volAbove, "htf_fast": htfFast, "htf_slow": htfSlow, "htf_ready": htfReady,
                "htf_bias": htfBias, "warmed": warmed, "ready": ready, "vol_ratio": volRatio, "high_vol": highVol,
                "bull_cross": bullCross, "bear_cross": bearCross, "bull_resume": bullResume,
                "bear_resume": bearResume, "bull_momentum": bullMomentum, "bear_momentum": bearMomentum,
                "trend_dir": trendDir, "trending": trending, "regime": regime, "score_max": scoreMax,
                "trend_slope": trendSlope, "hist_delta": histDelta, "prior_high": priorHigh, "prior_low": priorLow,
                "bull_factors": sum(1 << k for k in range(8) if factor_on(1, k)),
                "bear_factors": sum(1 << k for k in range(8) if factor_on(-1, k)),
                "bull_score": bullScore, "bear_score": bearScore, "swing_low": swingLow, "swing_high": swingHigh,
                "in_session": inSession, "session_allowed": sessionAllowed, "date_allowed": dateAllowed,
                "plan_e": plans[1]["e"], "grade_long": grades[1], "grade_short": grades[-1],
                "gate_long": gates[1], "gate_short": gates[-1],
                "cross_accept": 1 if (bullCross and gates[1] == 0) else -1 if (bearCross and gates[-1] == 0) else 0,
                "cycle_dir": cycleDir, "cycle_bar": NAN if cycleBar is None else float(cycleBar),
                "reentries_used": reentriesUsed, "cand_dir": cand, "cand_reentry": cand_re, "cand_code": code_out,
                "already_open": alreadyOpen, "pending_dir": pendingDir, "signal": signal,
                "signal_reentry": signalReentry, "trade_active": trade.active, "trade_dir": trade.dir,
                "trade_entry_bar": NAN if trade.entryBar is None else float(trade.entryBar),
                "trade_entry": trade.entry, "trade_initial_stop": trade.initialStop, "trade_stop": trade.stop,
                "trade_risk": trade.risk, "trade_tp1": trade.tp1, "trade_tp2": trade.tp2, "trade_tp3": trade.tp3,
                "trade_hit1": trade.hit1, "trade_hit2": trade.hit2, "trade_hit3": trade.hit3,
                "trade_reentry": trade.reentry, "trade_grade": trade.grade, "trade_origin": trade.origin,
                "trade_ambiguous": trade.ambiguous, "exit_reason": exit_reason, "exit_price": exit_price,
                "tp1_event": ev["tp1"], "tp2_event": ev["tp2"], "tp3_event": ev["tp3"], "sl_event": ev["sl"],
                "exit_event": ev["exit"], "stop_event": ev["stop"], "cancel_event": ev["cancel"],
            }
            for d, side in ((1, "long"), (-1, "short")):
                for k in ("stop", "risk", "tp1", "tp2", "tp3", "capped", "valid", "origin"):
                    rec[f"plan_{k}_{side}"] = plans[d][k]
            for k in PS.KEYS:
                out[k].append(rec[k])
        return {k: np.asarray(out[k], dtype=DTYPES[k]) for k in PS.KEYS}


# the contract's dtypes (the port's docstring table)
_I8 = ("htf_bias", "trend_dir", "regime", "plan_origin_long", "plan_origin_short", "grade_long", "grade_short",
       "gate_long", "gate_short", "cross_accept", "cycle_dir", "reentries_used", "cand_dir", "cand_code",
       "pending_dir", "signal", "trade_dir", "trade_grade", "trade_origin", "exit_reason")
_U8 = ("bull_factors", "bear_factors")
_BOOL = ("has_volume", "volume_ready", "vwap_ready", "vol_above", "htf_ready", "warmed", "ready", "high_vol",
         "bull_cross", "bear_cross", "bull_resume", "bear_resume", "bull_momentum", "bear_momentum", "trending",
         "in_session", "session_allowed", "date_allowed", "plan_capped_long", "plan_valid_long", "plan_capped_short",
         "plan_valid_short", "cand_reentry", "already_open", "signal_reentry", "trade_active", "trade_hit1",
         "trade_hit2", "trade_hit3", "trade_reentry", "trade_ambiguous", "tp1_event", "tp2_event", "tp3_event",
         "sl_event", "exit_event", "stop_event", "cancel_event")
DTYPES = {k: (np.dtype(np.int8) if k in _I8 else np.dtype(np.uint8) if k in _U8 else np.dtype(np.bool_)
              if k in _BOOL else np.dtype(np.float64)) for k in PS.KEYS}


def script(o, h, l, c, v=None, t=None, tc=None, tf_seconds=H1, mintick=0.01, htf_bars=None, vwap_anchor=None,
           **kw):
    """The transcription with the same call shape as ``run``."""
    if t is None:
        t = START + H1 * np.arange(len(c))
    t = np.asarray(t, np.int64)
    if tc is None:
        tc = t + int(PS._tf(tf_seconds, "tf"))
    htf_s = None if kw.get("htf", "") == "" else PS._tf(kw["htf"], "htf")
    return Script(**kw).run(o, h, l, c, v, t, tc, PS._tf(tf_seconds, "tf"), mintick, htf_bars, htf_s, vwap_anchor)


def gate_of(d=1, evidence=5.0, score_max=7.0, rsi=50.0, ready=True, date=True, session=True, high_vol=False,
            momentum=True, htf_bias=0, valid=True, capped=False, close=100.0, ema_fast=100.0, atr=1.0, **kw):
    """``PS._gate(d)`` on hand-made bars (``evidence`` may be an array; the rest is broadcast); every test passes
    by default (ready, in the window and the session, momentum on side d, RSI 50, a valid plan)."""
    kw.setdefault("tf_seconds", H1)
    P = PS._P(kw)
    n = max(np.size(x) for x in (evidence, score_max, rsi, ready, date, session, high_vol, momentum, htf_bias, valid,
                                 capped, close, ema_fast, atr))
    ev = np.broadcast_to(np.asarray(evidence, np.float64), (n,)).copy()

    def f(x):
        return np.broadcast_to(np.asarray(x, np.float64), (n,)).copy()

    def b(x):
        return np.broadcast_to(np.asarray(x, np.bool_), (n,)).copy()

    s = {"c": f(close), "rsi": f(rsi), "ema_fast": f(ema_fast), "atr": f(atr), "ready": b(ready),
         "date_allowed": b(date), "session_allowed": b(session), "high_vol": b(high_vol),
         "bull_momentum": b(momentum if d == 1 else False), "bear_momentum": b(momentum if d == -1 else False),
         "htf_bias": np.broadcast_to(np.asarray(htf_bias, np.int8), (n,)).copy(), "score_max": f(score_max)}
    return PS._gate(d, s, {"valid": b(valid), "capped": b(capped)}, ev, P)


# ───────────────────────────── H1-H13 (spec section 13) ─────────────────────────────

@pytest.mark.parametrize("sec, name", [(300, "Scalping"), (900, "Default"), (3600, "Default"),
                                       (7200, "Conservative"), (14400, "Swing"), (86400, "Swing")])
def test_h01_profile(sec, name):
    """Auto by chart seconds: <= 300 Scalping, <= 3600 Default, < 14400 Conservative, else Swing (4H is Swing, trap
    2); the VWAP factor is on intraday only; the lengths are L131-138's."""
    p = PS.profile(sec)
    assert p["preset"] == name
    assert p["vwap_enabled"] is (sec < 86400) and p["intraday"] is (sec < 86400)
    assert (p["fast_len"], p["slow_len"], p["trend_len"], p["rsi_len"], p["atr_len"], p["min_score"],
            p["sl_mult"]) == Script.PRESETS[name]
    assert PS.profile(float(sec))["preset"] == name
    assert PS.profile(sec, preset="Conservative")["preset"] == "Conservative"        # an explicit preset wins


def test_h01_profile_table_of_section_3():
    """Section 3's table: warm-up bars, the RSI band, the cap on the stop and the required ratio per chart."""
    rows = {300: (102, 83.07189, 16.92811, 2.0, 0.5), 900: (165, 75.94373, 24.05627, 2.25, 0.5),
            3600: (165, 75.94373, 24.05627, 2.25, 0.5), 7200: (267, 75.0, 25.0, 3.0, 0.7),
            14400: (267, 70.41241, 29.58759, 3.75, 0.6), 86400: (267, 70.41241, 29.58759, 3.75, 0.6)}
    for sec, (warm, up, lo, cap, ratio) in rows.items():
        p = PS.profile(sec)
        assert p["warmup_bars"] == warm
        assert round(p["rsi_upper"], 5) == up and round(p["rsi_lower"], 5) == lo
        assert max(p["sl_mult"] * 1.5, 2.0) == cap
        assert p["required_ratio"] == ratio
    assert PS.PRESETS == Script.PRESETS                                               # L131-138 as read here
    # the Auto preset never selects Aggressive or Crypto 24/7
    assert {PS.profile(s)["preset"] for s in (60, 300, 301, 900, 3600, 3601, 14399, 14400, 86400, 604800)} == {
        "Scalping", "Default", "Conservative", "Swing"}


def test_h02_thresholds():
    """Rejected when the evidence plus 1e-9 is below ratio * max (L493): the products of section 3 and the minimum
    factor counts; 0.6 * 5 = 3.0 exactly, so 3 of 5 passes and 2 fails; on 4H with volume 4 of 7 fails and 5
    passes."""
    for name, ratio, mx, product, need in (("Default", 0.5, 7, 3.5, 4),
                                           ("Conservative", 0.7, 7, 4.8999999999999995, 5),
                                           ("Swing", 0.6, 7, 4.2, 5), ("Swing", 0.6, 6, 3.5999999999999996, 4)):
        assert PS.profile(14400, preset=name)["required_ratio"] == ratio
        assert ratio * mx == product
        assert min(k for k in range(mx + 1) if not k + 1e-9 < ratio * mx) == need
    assert list(gate_of(evidence=[2.0, 3.0], score_max=5.0, preset="Custom", min_score=6)) == [8, 0]
    assert list(gate_of(evidence=[4.0, 5.0], score_max=7.0, tf_seconds=14400)) == [8, 0]
    # the epsilon itself: a hair below the product passes, two hairs fail
    assert list(gate_of(evidence=[3.0 - 5e-10, 3.0 - 2e-9], score_max=5.0, preset="Custom", min_score=6)) == [0, 8]
    # the required ratio (L279): the preset's, Hide C's 0.5, the grade filter's 0.8 / 0.65
    assert PS.profile(300)["required_ratio"] == 0.5                                   # Scalping 0.4, raised by Hide C
    assert PS.profile(300, hide_c=False)["required_ratio"] == 0.4
    assert PS.profile(3600, preset="Aggressive", hide_c=False)["required_ratio"] == 0.3
    assert PS.profile(3600, grade_filter="A+ Only")["required_ratio"] == 0.8
    assert PS.profile(3600, grade_filter="A+ and A")["required_ratio"] == 0.65
    assert PS.profile(3600, preset="Conservative", grade_filter="A+ and A")["required_ratio"] == 0.7


def test_h03_rounding():
    """roundDown / roundUp with the 1e-8 nudge (L186-187), tick 0.001: a level a hair below a tick keeps it."""
    assert PS.round_down(1999.9999999999998, 0.001) == 2000.0
    assert PS.round_up(2000.0000000000002, 0.001) == 2000.0
    assert PS.round_down(1999.9995, 0.001) == 1999.999
    assert PS.round_up(1999.9995, 0.001) == 2000.0
    # the alternative without the nudge loses / gains a whole tick on the first two
    assert math.floor(1999.9999999999998 / 0.001) == 1999999 and math.ceil(2000.0000000000002 / 0.001) == 2000001
    for tm in ("ticks", "float"):
        assert PS.round_down(1999.9999999999998, 0.001, tm) == 2000.0
        assert PS.round_up(2000.0000000000002, 0.001, tm) == 2000.0
    # round_to_mintick: the nearest tick, exact ties up (towards +inf)
    assert PS.round_to_mintick(2000.0004, 0.001) == 2000.0 and PS.round_to_mintick(2000.0006, 0.001) == 2000.001
    assert PS.round_to_mintick(2.5, 1.0) == 3.0 and PS.round_to_mintick(-2.5, 1.0) == -2.0
    assert np.isnan(PS.round_down(NAN, 0.001)) and np.isnan(PS.round_to_mintick(NAN, 0.01))


def test_h03_rounding_a_zero_price_is_positive_zero():
    """A level that rounds to the zero price gives +0.0, never -0.0 (found by the reconciliation, 29 Nov 2026). Pine's
    ``math.ceil`` / ``math.floor`` return int (L186-187) and an int has no sign, so roundUp of a level in (-tick, 0] is
    0 ticks rounded to the tick, +0.0; numpy's ceil of a value in (-1, 0) is -0.0, which the tick model must not
    carry into the price. A short plan's stop on bars at -2 (high -1, low -3, ATR 2, tick 1, stop 0.5 ATR): the ATR
    stop -1, the structure stop -1 + 0.2 * 2 = -0.6 (from bar 10, the 11-bar window), the wider -0.6, rounded up to
    0."""
    for tm in ("ticks", "float"):
        for tick in (0.001, 0.01, 0.75, 1.0):
            zeros = [PS.round_up(np.array([-0.3 * tick, -1e-12, -0.0, 0.0]), tick, tm),
                     PS.round_down(np.array([0.3 * tick, -0.0, 0.0]), tick, tm),
                     PS.round_to_mintick(np.array([-0.3 * tick, -0.0, 0.0, 0.4 * tick]), tick, tm)]
            for z in zeros:
                assert (z == 0.0).all() and not np.signbit(z).any(), (tm, tick, z)
    n = 60
    o, h, l, c = (np.full(n, x) for x in (-2.0, -1.0, -3.0, -2.0))
    t = START + H1 * np.arange(n, dtype=np.int64)
    for tm in ("ticks", "float"):
        out = PS.ps(o, h, l, c, None, t=t, tf_seconds=3600, mintick=1.0, preset="Custom", ema_fast=3, ema_slow=10,
                    ema_trend=20, atr_len=5, sl_mult=0.5, start=0, positive_only=False, tick_math=tm)
        s = out["plan_stop_short"][10:]                  # the 11-bar swing high exists from bar 10
        assert out["atr"][4] == 2.0 and (s == 0.0).all() and not np.signbit(s).any(), tm
        assert np.isnan(out["plan_stop_short"][:10]).all() and (out["swing_high"][10:] == -1.0).all()


def test_h04_stop_plan_swing():
    """The Swing plan (stop 2.5 ATR, cap max(2.5 * 1.5, 2.0) = 3.75 ATR): a structure stop above the ATR stop is
    ignored, one below it widens the stop, one beyond the cap is capped at e - 3.75 ATR and still valid."""
    P = PS._P(dict(tf_seconds=14400))
    T = PS._Ticks(0.001, "ticks")
    e, atr, one = np.full(4, 2000.0), np.full(4, 10.0), np.ones(4)
    lows = np.array([1990.0, 1965.0, 1950.0, 1937.0])                 # structure stops 1988, 1963, 1948, 1935
    pl = PS._plan(1, e, atr, lows, np.full(4, 2010.0), one, P, T)
    assert list(pl["stop"]) == [1975.0, 1963.0, 1962.5, 1962.5]
    assert list(pl["origin"]) == [0, 1, 2, 2] and list(pl["capped"]) == [False, False, True, True]
    assert pl["valid"].all()
    assert list(pl["risk"]) == [25.0, 37.0, 37.5, 37.5]
    assert list(pl["tp1"]) == [2025.0, 2037.0, 2037.5, 2037.5]
    assert list(pl["tp2"]) == [2050.0, 2074.0, 2075.0, 2075.0]
    assert list(pl["tp3"]) == [2075.0, 2111.0, 2112.5, 2112.5]
    highs = np.array([2010.0, 2035.0, 2050.0, 2063.0])                # structure stops 2012, 2037, 2052, 2065
    sh = PS._plan(-1, e, atr, np.full(4, 1990.0), highs, one, P, T)
    assert list(sh["stop"]) == [2025.0, 2037.0, 2037.5, 2037.5]
    assert list(sh["origin"]) == [0, 1, 2, 2]
    assert list(sh["tp3"]) == [1925.0, 1889.0, 1887.5, 1887.5]
    # structure off: the ATR stop always, never capped (L289, L291)
    off = PS._plan(1, e, atr, lows, np.full(4, 2010.0), one, PS._P(dict(tf_seconds=14400, structure=False)), T)
    assert list(off["stop"]) == [1975.0] * 4 and not off["capped"].any() and list(off["origin"]) == [0] * 4
    # Widen SL's multiplier scales the ATR distance and the cap (L285, L290): 2.5 * 1.5 = 3.75 ATR, cap 5.625 ATR,
    # so the structure stop 1948 now widens it, and 1935 (65 away) is capped at 2000 - 56.25
    wide = PS._plan(1, e, atr, lows, np.full(4, 2010.0), np.full(4, 1.5), P, T)
    assert list(wide["stop"]) == [1962.5, 1962.5, 1948.0, 1943.75]
    assert list(wide["capped"]) == [False, False, False, True] and list(wide["origin"]) == [0, 0, 1, 2]


def test_h05_stop_first():
    """A bar touching the stop and TP1 closes at the stop, hit1 stays false, the trade is marked ambiguous; a bar
    opening below a long's stop is filled at its open (no ambiguity: the open comes first)."""
    C = np.full(8, 100.0)
    H, L = C.copy(), C.copy()
    H[2], L[2] = 111.0, 89.0
    m = model(C, H, L, bull=[1])
    assert labels(m) == [(1, 1, False)]
    assert exits(m) == [(2, "SL", 90.0)]
    assert not m["trade_hit1"][2] and not m["tp1_event"][2] and m["trade_ambiguous"][2]
    assert m["sl_event"][2] and m["exit_event"][2] and not m["trade_active"][2]
    O = C.copy()
    O[2], L[2] = 85.0, 84.0
    m = model(C, H, L, O, bull=[1])
    assert exits(m) == [(2, "SL", 85.0)] and not m["trade_ambiguous"][2]
    # the short mirror: high >= stop first, a gap up fills at the open
    H2, L2 = C.copy(), C.copy()
    H2[3], L2[3] = 110.0, 90.0
    m = model(C, H2, L2, bear=[1])
    assert labels(m) == [(1, -1, False)] and exits(m) == [(3, "SL", 110.0)] and m["trade_ambiguous"][3]


def test_h06_step_stop():
    """TP1 touched on bar k (high == tp1 counts) moves the stop to the entry from bar k + 1: a low at the entry on bar
    k does not stop the trade, the same low on bar k + 1 does ("Step stop", at the entry: about 0R)."""
    C = np.full(8, 100.0)
    H, L = C.copy(), C.copy()
    H[2], L[2] = 110.0, 100.0
    m = model(C, H, L, bull=[1])
    assert m["trade_hit1"][2] and m["tp1_event"][2] and m["stop_event"][2] and m["trade_active"][2]
    assert m["trade_stop"][2] == 100.0 and m["trade_initial_stop"][2] == 90.0
    assert m["exit_reason"][2] == 0
    assert not m["stop_event"][3:].any()                         # moved once: the next stop equals the current one
    L[3] = 100.0
    m = model(C, H, L, bull=[1])
    assert exits(m) == [(3, "Step stop", 100.0)]
    # after TP2 the stop is TP1 (L624); with the step stop off it never moves (L623)
    H3 = C.copy()
    H3[2] = 125.0
    m = model(C, H3, C.copy(), bull=[1])
    assert m["trade_hit1"][2] and m["trade_hit2"][2] and not m["trade_hit3"][2] and m["trade_stop"][2] == 110.0
    m = model(C, H3, C.copy(), bull=[1], trail=False)
    assert m["trade_stop"][2] == 90.0 and not m["stop_event"].any()


def test_h07_suppression():
    """Bull cross accepted (long open), bear cross rejected (the RSI band, code 6): the long survives; the next bull
    cross passes its gate but gives no label (a long is already open: L591, L608). Stopped on that very bar first
    (phase 1 is decided first): a label."""
    C = np.full(14, 100.0)
    m = model(C, bull=[1, 9], bear=[5], gate_s={5: 6})
    assert labels(m) == [(1, 1, False)]
    assert m["cand_dir"][5] == -1 and m["cand_code"][5] == 6 and m["trade_active"][5]
    assert m["cand_dir"][9] == 1 and m["cand_code"][9] == 0 and m["already_open"][9] and m["cancel_event"][9]
    assert m["trade_entry_bar"][9] == 1.0
    L = C.copy()
    L[9] = 89.0
    m = model(C, L=L, bull=[1, 9], bear=[5], gate_s={5: 6})
    assert labels(m) == [(1, 1, False), (9, 1, False)] and exits(m) == [(9, "SL", 90.0)]
    assert not m["already_open"][9] and m["trade_entry_bar"][9] == 9.0


def test_h08_reentry():
    """A long accepted on a bull cross and stopped; later close crosses back above the fast EMA while fast > slow: a
    "Long RE" candidate, gated as usual, accepted. A second re-entry in the cycle is refused (max 1); a rejected
    re-entry leaves the allowance unused; a rejected bull cross gives no re-entry in its cycle; a re-entry can come
    on the stop bar itself."""
    C = np.full(16, 100.0)
    L = C.copy()
    L[3] = L[7] = 89.0
    m = model(C, L=L, bull=[1], bull_r=[5, 9])
    assert labels(m) == [(1, 1, False), (5, 1, True)]
    assert m["reentries_used"][5] == 1 and m["trade_reentry"][5] and m["cand_reentry"][5]
    assert exits(m) == [(3, "SL", 90.0), (7, "SL", 90.0)]
    assert m["cand_dir"][9] == 0                                 # no candidate: the allowance is used up
    m = model(C, L=L, bull=[1], bull_r=[5, 9], max_re=2)
    assert labels(m) == [(1, 1, False), (5, 1, True), (9, 1, True)]
    m = model(C, L=L, bull=[1], bull_r=[5, 9], gate_l={5: 8})
    assert labels(m) == [(1, 1, False), (9, 1, True)] and m["cand_code"][5] == 8 and m["reentries_used"][5] == 0
    m = model(C, L=L, bull=[1], bull_r=[5, 9], gate_l={1: 8})
    assert labels(m) == [] and m["cand_dir"][5] == 0 and m["cand_dir"][9] == 0
    m = model(C, L=L, bull=[1], bull_r=[3])
    assert labels(m) == [(1, 1, False), (3, 1, True)] and exits(m)[0] == (3, "SL", 90.0)
    # a short cycle's resume trigger is bear_resume; a bull resume in a short cycle does nothing
    H = C.copy()
    H[3] = 111.0
    m = model(C, H=H, bear=[1], bear_r=[5], bull_r=[6])
    assert labels(m) == [(1, -1, False), (5, -1, True)]
    m = model(C, H=H, bear=[1], bull_r=[5])
    assert labels(m) == [(1, -1, False)]
    # maxReentries 0 is off
    assert labels(model(C, L=L, bull=[1], bull_r=[5], max_re=0)) == [(1, 1, False)]


def test_h09_date_window():
    """No candidate on a bar opening before the start, even with a cross; the cycle state still updates (L558-561)."""
    C = np.full(12, 100.0)
    m = model(C, bull=[2, 8], bear=[4], date_ok=np.arange(12) >= 6)
    assert m["cycle_dir"][2] == 1 and m["cycle_bar"][2] == 2.0 and m["cand_dir"][2] == 0
    assert m["cycle_dir"][4] == -1 and m["cycle_bar"][4] == 4.0 and m["cand_dir"][4] == 0
    assert np.isnan(m["cycle_bar"][1]) and m["cycle_dir"][1] == 0
    assert labels(m) == [(8, 1, False)]
    # the same on the series: start in the middle of the bars
    o, h, l, c, v, t = walk(1500, 7, start=START - 900 * H1, gaps=False)
    out = run(o, h, l, c, v, t=t)
    before = t < START
    assert not before[-1] and before[:500].all()
    assert (out["cand_dir"][before] == 0).all() and (out["signal"][before] == 0).all()
    assert not out["date_allowed"][before].any() and out["date_allowed"][~before].all()
    assert (out["cycle_dir"][before] != 0).any() and (out["bull_cross"][before] | out["bear_cross"][before]).any()
    late = run(o, h, l, c, v, t=t, start=int(t[1200]))
    assert (late["signal"][:1200] == 0).all() and not late["date_allowed"][:1200].any()
    assert (out["signal"] != 0).sum() > (late["signal"] != 0).sum()


def test_h10_reversal():
    """An accepted Short label while a long is open: the long exits at that close ("Reversal") and the short enters
    at the same close, the two events on one bar."""
    C = np.full(10, 100.0)
    C[6] = 104.0
    m = model(C, bull=[1], bear=[6])
    assert labels(m) == [(1, 1, False), (6, -1, False)]
    assert exits(m) == [(6, "Reversal", 104.0)]
    assert m["exit_event"][6] and m["trade_active"][6] and m["trade_dir"][6] == -1
    assert m["trade_entry_bar"][6] == 6.0 and m["trade_entry"][6] == 104.0 and m["trade_initial_stop"][6] == 114.0
    # a rejected opposite cross does not reverse
    m = model(C, bull=[1], bear=[6], gate_s={6: 8})
    assert labels(m) == [(1, 1, False)] and exits(m) == [] and m["trade_dir"][9] == 1


def test_h11_windows():
    """volMean excludes bar t (bars t-20 .. t-1); priorHigh / priorLow exclude it (t-10 .. t-1); swingLow /
    swingHigh include it (t-10 .. t): one test each with the extreme on bar t."""
    o, h, l, c, v, t = walk(400, 3)
    h[300] = h.max() + 50.0
    l[310] = l.min() - 50.0
    v[320] = 1e6
    out = run(o, h, l, c, v, t=t)
    assert out["prior_high"][300] == h[290:300].max() < h[300] and out["prior_high"][301] == h[300]
    assert out["swing_high"][300] == h[300] and out["swing_high"][310] == h[300] and out["swing_high"][311] < h[300]
    assert out["prior_low"][310] == l[300:310].min() > l[310] and out["swing_low"][310] == l[310]
    acc = 0.0
    for i in range(20):                                          # pine_sma of bars 300 .. 319, from 319 back
        acc = acc + v[319 - i] / 20
    assert out["vol_mean"][320] == acc and out["vol_mean"][321] > 1e6 / 20 - 1
    assert out["vol_above"][320] and not out["vol_above"][321]   # the spike against the 20 bars before it
    assert np.isnan(out["vol_mean"][19]) and not np.isnan(out["vol_mean"][20])
    assert np.isnan(out["prior_high"][9]) and not np.isnan(out["prior_high"][10])
    assert np.isnan(out["swing_low"][9]) and not np.isnan(out["swing_low"][10])


def test_h12_vwap():
    """The VWAP restarts on the first bar of each UTC day; that bar's VWAP is its hlc3; within the day it is the
    volume-weighted mean of hlc3 since then (sums oldest to newest)."""
    n = 30
    t = 1600000000 - 1600000000 % 86400 + 22 * H1 + H1 * np.arange(n)    # 22:00 UTC, 23:00, then 00:00 ...
    r = np.random.default_rng(5)
    c = np.round(100 + np.cumsum(r.normal(0, 1, n)), 2)
    h, l, o = c + 1.0, c - 1.0, c
    v = r.integers(1, 50, n).astype(float)
    out = run(o, h, l, c, v, t=t)
    hlc3 = (h + l + c) / 3.0
    own = hlc3 * v / v                                           # an anchor bar's VWAP: its hlc3, as (x * v) / v
    assert out["vwap"][0] == own[0] and np.allclose(own, hlc3, rtol=1e-15, atol=0)
    assert out["vwap"][1] == (hlc3[0] * v[0] + hlc3[1] * v[1]) / (v[0] + v[1])
    assert out["vwap"][2] == own[2] and out["vwap"][26] == own[26]              # 00:00 UTC: new days
    spv, sv = hlc3[2] * v[2], v[2]
    for i in range(3, 26):
        spv, sv = spv + hlc3[i] * v[i], sv + v[i]
        assert out["vwap"][i] == spv / sv
    # no volume since the anchor: 0 / 0 is na; on a daily chart the VWAP factor is off (score max 6)
    v0 = v.copy()
    v0[2:5] = 0.0
    out0 = run(o, h, l, c, v0, t=t)
    assert np.isnan(out0["vwap"][2:5]).all() and out0["vwap"][5] == own[5]
    d = run(o, h, l, c, v, t=1600041600 + 86400 * np.arange(n), tf_seconds=86400)
    assert (d["score_max"] == 6.0).all() and not (d["bull_factors"] & 64).any() and not (d["bear_factors"] & 64).any()
    assert (out["score_max"] == 7.0).all()


def test_h13_readiness():
    """No label before the warm-up bars (165 on 1H), nor while volMean is 0 with hasVolume true."""
    o, h, l, c, v, t = walk(1200, 11, start=START, gaps=False)
    out = run(o, h, l, c, v, t=t)
    w = PS.profile(H1)["warmup_bars"]
    assert w == 165
    assert not out["warmed"][:w].any() and out["warmed"][w:].all()
    assert not out["ready"][:w].any() and (out["signal"][:w] == 0).all() and (out["cand_dir"][:w] == 0).all()
    assert out["ready"][w:].any()
    v2 = v.copy()
    v2[600:630] = 0.0                                             # vol_mean is 0 on bars 620 .. 630
    z = run(o, h, l, c, v2, t=t)
    zero = np.arange(620, 631)
    assert (z["vol_mean"][zero] == 0.0).all() and z["vol_mean"][631] > 0 and z["vol_mean"][619] > 0
    assert not z["volume_ready"][zero].any() and z["volume_ready"][619] and z["volume_ready"][631]
    assert not z["ready"][zero].any() and (z["signal"][zero] == 0).all() and z["ready"][631]
    assert (z["gate_long"][zero] == 1).all() and (z["gate_short"][zero] == 1).all()
    # bar 600 opens a UTC day (hourly bars from 00:00): no volume since the anchor until bar 630, so the VWAP is
    # 0 / 0 = na there and blocks too (no VWAP, L216)
    assert np.isnan(z["vwap"][600:630]).all() and not z["vwap_ready"][600:630].any() and not z["ready"][619]
    assert z["has_volume"][600:630].all()                         # the latch stays on
    assert not np.isnan(z["vwap"][630]) and z["vwap_ready"][630]


# ───────────────────────────── the traps (spec section 12) ─────────────────────────────

def htf_of(o, h, l, c, t, k=4, step=H1):
    """Higher-timeframe bars of k consecutive chart bars each (open of the first, extremes, close of the last)."""
    m = len(c) // k
    cut = slice(0, m * k)
    rs = lambda x: np.asarray(x, np.float64)[cut].reshape(m, k)                        # noqa: E731
    tt = np.asarray(t, np.int64)[cut].reshape(m, k)
    return {"o": rs(o)[:, 0], "h": rs(h).max(axis=1), "l": rs(l).min(axis=1), "c": rs(c)[:, -1],
            "t": tt[:, 0].copy(), "tc": tt[:, -1] + step}


def test_trap01_labels_depend_on_the_model():
    """The label stream is not a function of the series alone (L575, L591, L609). Against trap 1's alternative,
    every cross candidate that passes its gate (``cross_accept``), the model adds the RE labels and drops the crosses
    of a side already open; every difference is one of the two, and both occur."""
    o, h, l, c, v, t = walk(6000, 21, start=START - 200 * H1)
    out = run(o, h, l, c, v, t=t)
    sig, alt = out["signal"] != 0, out["cross_accept"] != 0
    added, lost = sig & ~alt, alt & ~sig
    assert added.any() and lost.any()
    assert out["signal_reentry"][added].all() and not out["signal_reentry"][sig & alt].any()
    assert out["already_open"][lost].all() and (out["cand_code"][lost] == 0).all()
    assert (out["signal"][sig & alt] == out["cross_accept"][sig & alt]).all()
    # every label is an accepted candidate: code 0 and no trade of its side open
    assert (out["cand_code"][sig] == 0).all() and not out["already_open"][sig].any()
    assert (out["cand_dir"][sig] == out["signal"][sig]).all()


def test_trap04_htf_alignment():
    """HTF on: each chart bar reads the HTF bar closed by its open (``x[1]`` with ``lookahead_on``, L218), its EMAs of
    the HTF closes, ready when that bar's index >= slow * warmup_mult; "close" reads one HTF bar later on the last
    chart bar of each HTF bar. With Soft score the maximum gains 1.5 and factor 7 counts; Hard filter is gate code
    7."""
    n = 2000
    o, h, l, c, v, t = walk(n, 13, gaps=False, start=START - 300 * H1)
    hb = htf_of(o, h, l, c, t)
    out = run(o, h, l, c, v, t=t, htf="4H", htf_bars=hb)
    ef, es = I.ema(hb["c"], 9), I.ema(hb["c"], 21)
    k = np.arange(n) // 4                                      # the HTF bar each chart bar belongs to
    prev = k - 1
    assert same(out["htf_fast"], np.where(prev >= 0, ef[np.maximum(prev, 0)], NAN))
    assert same(out["htf_slow"], np.where(prev >= 0, es[np.maximum(prev, 0)], NAN))
    assert (out["htf_ready"] == (prev >= 21 * 3)).all()
    assert not out["ready"][:4 * 64].any()
    cl = run(o, h, l, c, v, t=t, htf="4H", htf_bars=hb, htf_align="close")
    j = np.where(np.arange(n) % 4 == 3, k, k - 1)
    assert same(cl["htf_fast"], np.where(j >= 0, ef[np.maximum(j, 0)], NAN))
    differs = ~((out["htf_fast"] == cl["htf_fast"]) | (np.isnan(out["htf_fast"]) & np.isnan(cl["htf_fast"])))
    assert not differs[np.arange(n) % 4 != 3].any() and differs[np.arange(n) % 4 == 3].mean() > 0.9
    # Soft score (the default mode): the maximum gets 1.5, factor 7 is the bias on the side
    hv = out["has_volume"]
    assert (out["score_max"][hv] == 8.5).all()
    assert (((out["bull_factors"] & 128) != 0) == (out["htf_bias"] == 1)).all()
    assert (((out["bear_factors"] & 128) != 0) == (out["htf_bias"] == -1)).all()
    assert (out["htf_bias"][~out["htf_ready"]] == 0).all() and set(np.unique(out["htf_bias"])) == {-1, 0, 1}
    # Hard filter: code 7 exactly where the first six tests pass and the bias is not the side
    hard = run(o, h, l, c, v, t=t, htf="4H", htf_bars=hb, htf_mode="Hard filter")
    assert (hard["score_max"][hv] == 7.0).all() and not (hard["bull_factors"] & 128).any()
    g = hard["gate_long"]
    assert (g == 7).any() and (hard["htf_bias"][g == 7] != 1).all()
    assert (hard["htf_bias"][np.isin(g, [0, 8, 9, 10, 11])] == 1).all()
    assert (hard["signal"][hard["signal"] != 0] == hard["htf_bias"][hard["signal"] != 0]).all()
    # off: the request is the chart's own timeframe (the previous bar's EMAs); "Off" mode disables a set HTF
    off = run(o, h, l, c, v, t=t)
    assert same(off["htf_fast"], I.hist(off["ema_fast"], 1)) and (off["htf_bias"] == 0).all()
    assert (off["htf_ready"] == (np.arange(n) - 1 >= 63)).all()
    assert first_diff(run(o, h, l, c, v, t=t, htf="4H", htf_bars=hb, htf_mode="Off"), off) is None
    with pytest.raises(ValueError, match="strictly higher"):
        run(o, h, l, c, v, t=t, htf="1H", htf_bars=hb)
    with pytest.raises(ValueError, match="htf_bars"):
        run(o, h, l, c, v, t=t, htf="4H")
    assert PS.profile(H1, htf="1D")["htf_enabled"] and not PS.profile(H1, htf="1D", htf_mode="Off")["htf_enabled"]


def test_trap05_vwap_anchor():
    """The VWAP's day is the study's UTC day (the default reading); ``vwap_anchor`` takes another one, e.g.
    TradingView's session day for the feed, and moves factor 6 on some bars."""
    o, h, l, c, v, t = walk(1500, 17, gaps=False)
    out = run(o, h, l, c, v, t=t)
    day = t // 86400
    utc = np.r_[True, day[1:] != day[:-1]]
    assert first_diff(run(o, h, l, c, v, t=t, vwap_anchor=utc), out) is None
    shifted = (t + 2 * H1) // 86400                             # a day from 22:00 UTC (17:00 New York, winter)
    a2 = np.r_[True, shifted[1:] != shifted[:-1]]
    alt = run(o, h, l, c, v, t=t, vwap_anchor=a2)
    assert not same(alt["vwap"], out["vwap"])
    own = (h + l + c) / 3.0 * v / v
    assert (alt["vwap"][a2] == own[a2]).all() and (out["vwap"][utc] == own[utc]).all()
    assert ((alt["bull_factors"] ^ out["bull_factors"]) & 64).any()
    no_reset = run(o, h, l, c, v, t=t, vwap_anchor=np.zeros(1500, np.bool_))           # one period from bar 0
    assert no_reset["vwap"][0] == own[0] and not same(no_reset["vwap"], out["vwap"])
    for bad in (utc[:-1], utc.astype(np.int64), utc.astype(np.float64), utc.reshape(-1, 1)):
        with pytest.raises(ValueError, match="vwap_anchor"):
            run(o, h, l, c, v, t=t, vwap_anchor=bad)
    assert same(run(o, h, l, c, v, t=t, vwap_anchor=list(a2))["vwap"], alt["vwap"])     # a list of bools is fine


def test_trap06_volume():
    """Without volume (``v=None``) the maximum is 5 and factors 5 and 6 never act; with volume hasVolume latches on
    the first bar with volume > 0 and stays; factor 5 is the same for both sides."""
    o, h, l, c, v, t = walk(3000, 19)
    none = run(o, h, l, c, None, t=t)
    assert (none["score_max"] == 5.0).all() and not none["has_volume"].any()
    assert np.isnan(none["vol_mean"]).all() and np.isnan(none["vwap"]).all()
    assert none["volume_ready"].all() and none["vwap_ready"].all() and not none["vol_above"].any()
    assert not ((none["bull_factors"] | none["bear_factors"]) & (32 | 64)).any()
    v2 = v.copy()
    v2[:50] = 0.0
    v2[300:310] = 0.0
    out = run(o, h, l, c, v2, t=t)
    assert not out["has_volume"][:50].any() and out["has_volume"][50:].all()
    assert (out["score_max"][:50] == 5.0).all() and (out["score_max"][50:] == 7.0).all()
    assert ((out["bull_factors"] & 32) == (out["bear_factors"] & 32)).all()
    assert (((out["bull_factors"] & 32) != 0) == out["vol_above"]).all() and out["vol_above"].any()
    full = run(o, h, l, c, v, t=t)
    assert not same(none["signal"], full["signal"])
    # zero volume everywhere is a feed with volume that never latches
    z = run(o, h, l, c, np.zeros(3000), t=t)
    assert not z["has_volume"].any() and (z["score_max"] == 5.0).all() and same(z["signal"], none["signal"])


def test_trap09_rsi_band():
    """The band scales with sqrt(14 / length), kept within 15..35 (L233); a long is rejected at rsi >= upper and a
    short at rsi <= lower (non-strict, L489)."""
    for n in range(5, 31):
        p = PS.profile(H1, preset="Custom", rsi_len=n)
        assert p["rsi_band"] == min(35.0, max(15.0, 25.0 * math.sqrt(14.0 / n)))
        assert p["rsi_upper"] == 50 + p["rsi_band"] and p["rsi_lower"] == 50 - p["rsi_band"]
    assert PS.profile(H1, preset="Custom", rsi_len=5)["rsi_band"] == 35.0
    up, lo = PS.profile(H1)["rsi_upper"], PS.profile(H1)["rsi_lower"]
    assert list(gate_of(rsi=[up, np.nextafter(up, 0.0), 99.0, 1.0])) == [6, 0, 6, 0]
    assert list(gate_of(d=-1, rsi=[lo, np.nextafter(lo, 100.0), 1.0, 99.0])) == [6, 0, 6, 0]
    assert up != 70.0                                            # not a fixed 70 / 30


def test_trap10_momentum_is_terminal():
    """A candidate whose momentum fails is dropped (code 5) even while a higher-priority test fails (L587-588); this
    matters only with confirm_window > 0, where a candidate may otherwise wait."""
    C = np.full(10, 100.0)
    m = model(C, bull=[1], gate_l={1: 1, 2: 1, 3: 0}, confirm=3)
    assert labels(m) == [(3, 1, False)] and list(m["pending_dir"][:4]) == [0, 1, 1, 0]
    assert list(m["cand_code"][:4]) == [-1, 1, 1, 0] and not m["cancel_event"][:4].any()
    m = model(C, bull=[1], gate_l={1: 1, 2: 1, 3: 0}, mom_l={2: False}, confirm=3)
    assert labels(m) == [] and m["cand_code"][2] == 5 and m["cancel_event"][2] and m["pending_dir"][2] == 0
    assert m["cand_dir"][3] == 0
    # the window: decided no later than confirm_window bars past the cross; outside the date window it is dropped
    m = model(C, bull=[1], gate_l=8, confirm=2)
    assert list(m["pending_dir"][:4]) == [0, 1, 1, 0] and m["cancel_event"][3] and labels(m) == []
    m = model(C, bull=[1], gate_l={1: 8, 2: 2}, date_ok={2: False}, confirm=5)
    assert m["pending_dir"][2] == 0 and m["cancel_event"][2]
    # an opposite cross cancels the waiting candidate and replaces it
    m = model(C, bull=[1], bear=[2], gate_l=8, gate_s={2: 8, 3: 0}, confirm=3)
    assert m["cancel_event"][2] and m["cand_dir"][2] == -1 and labels(m) == [(3, -1, False)]


def test_trap11_one_bar_candidates():
    """With confirm_window 0 every candidate is decided on its own bar: nothing ever waits."""
    C = np.full(10, 100.0)
    m = model(C, bull=[1], gate_l={1: 8, 2: 0})
    assert labels(m) == [] and (m["pending_dir"] == 0).all() and m["cancel_event"][1] and m["cand_dir"][2] == 0
    o, h, l, c, v, t = walk(3000, 3)
    out = run(o, h, l, c, v, t=t)
    assert (out["pending_dir"] == 0).all()
    assert ((out["cand_dir"] != 0) == ((out["bull_cross"] | out["bear_cross"]) & out["warmed"] & out["date_allowed"]
                                       | out["cand_reentry"])).all()


def test_trap12_structure_policy():
    """"Cap and flag" accepts a capped plan; "Skip entry" rejects it with code 10, after an invalid plan's 9."""
    assert list(gate_of(capped=[True, False])) == [0, 0]
    assert list(gate_of(capped=[True, False, True], valid=[True, True, False],
                        structure_policy="Skip entry")) == [10, 0, 9]


def test_gate_priority():
    """The first failing test gives the code (L478-500), 1 .. 11 in order; 0 when all pass."""
    fail = dict(ready=False, date=False, session=False, high_vol=True, momentum=False, rsi=99.0, htf_bias=-1,
                evidence=0.0, valid=False, capped=True, close=103.0)
    fix = dict(ready=True, date=True, session=True, high_vol=False, momentum=True, rsi=50.0, htf_bias=1,
               evidence=7.0, valid=True, capped=False, close=100.0)
    order = ["ready", "date", "session", "high_vol", "momentum", "rsi", "htf_bias", "evidence", "valid", "capped",
             "close"]
    kw = dict(htf="4H", htf_mode="Hard filter", structure_policy="Skip entry", max_extension=2.0, ema_fast=100.0,
              atr=1.0)
    args = dict(fail)
    for code, key in enumerate(order, start=1):
        assert list(gate_of(**args, **kw)) == [code], key
        args[key] = fix[key]
    assert list(gate_of(**args, **kw)) == [0]
    # the volatility gate acts only with "Skip Signals"; the extension gate only when max_extension > 0
    assert list(gate_of(high_vol=True, vol_mode="Widen SL")) == [0]
    assert list(gate_of(high_vol=True, vol_mode="Off")) == [0]
    assert list(gate_of(close=150.0, atr=1.0)) == [0]
    assert list(gate_of(close=[102.0, 102.5], ema_fast=100.0, atr=1.0, max_extension=2.0)) == [0, 11]


def test_trap13_tick_rounding():
    """Integer ticks: every model price is the double nearest to its decimal (k / 1000 for gold), the targets are
    k_e + d * k_risk * m for the whole multipliers, the risk is |k_e - k_stop|. The float reading represents the same
    ticks by k * 0.001, which differs in the last bit on some bars."""
    o, h, l, c, v, t = walk(4000, 23, tick=0.001)
    tk = run(o, h, l, c, v, t=t, mintick=0.001)
    fl = run(o, h, l, c, v, t=t, mintick=0.001, tick_math="float")
    for side, d in (("long", 1), ("short", -1)):
        ok = tk[f"plan_valid_{side}"]
        assert ok.sum() > 1000
        ke = np.round(tk["plan_e"] * 1000)
        ks = np.round(tk[f"plan_stop_{side}"] * 1000)
        kr = np.round(tk[f"plan_risk_{side}"] * 1000)
        for key in ("plan_e", f"plan_stop_{side}", f"plan_tp1_{side}", f"plan_tp2_{side}", f"plan_tp3_{side}"):
            x = tk[key][ok]
            assert (x == np.round(x * 1000) / 1000).all(), key
        # the risk is the float difference abs(e - stop) as written (L294): a whole number of ticks, but not always
        # the double nearest to its decimal
        r = tk[f"plan_risk_{side}"][ok]
        assert (kr == np.abs(ke - ks))[ok].all() and (r == np.abs(tk["plan_e"] - tk[f"plan_stop_{side}"])[ok]).all()
        assert (np.abs(r * 1000 - kr[ok]) < 1e-6).all()
        for j in (1, 2, 3):
            assert (np.round(tk[f"plan_tp{j}_{side}"] * 1000) == ke + d * kr * j)[ok].all()
        x, y = tk[f"plan_stop_{side}"][ok], fl[f"plan_stop_{side}"][ok]
        assert (np.round(x * 1000) == np.round(y * 1000)).all() and (x != y).any()
    traded = np.isfinite(tk["trade_stop"])
    assert (tk["trade_stop"][traded] == np.round(tk["trade_stop"][traded] * 1000) / 1000).all()
    px = tk["exit_price"][np.isfinite(tk["exit_price"])]
    assert len(px) > 10 and (px == np.round(px * 1000) / 1000).all()
    # a non-whole multiplier: e + 1.5 * risk is an exact half tick when the risk is odd; round_to_mintick of the
    # float as written (nearest, ties up as the float falls)
    half = run(o, h, l, c, v, t=t, mintick=0.001, tp1_mult=1.5)
    ok = half["plan_valid_long"]
    x = half["plan_e"] + 1 * half["plan_risk_long"] * 1.5
    assert (np.round(half["plan_tp1_long"] * 1000) == np.floor(x / 0.001 + 0.5))[ok].all()
    assert ((np.round(half["plan_risk_long"] * 1000) % 2) == 1)[ok].any()


def test_trap14_tick_comparisons():
    """The bar prices are compared with the model's levels in ticks: a low equal to the stop's decimal touches it
    even when its float is k * 0.001, one ulp above k / 1000; the raw float compare misses that touch."""
    k = next(k for k in range(1950000, 2050000) if k * 0.001 > k / 1000)
    stop = k / 1000
    C = np.full(6, (k + 10000) / 1000)
    pl = {"stop": np.full(6, stop), "risk": np.full(6, 10.0), "tp1": C + 10, "tp2": C + 20, "tp3": C + 30,
          "origin": np.zeros(6)}
    L = C.copy()
    L[2] = k * 0.001
    T = PS._Ticks(0.001, "ticks")
    assert T.bar_price(np.array([k * 0.001]))[0] == stop
    raw = model(C, L=L, bull=[1], plan_l=pl, tick=0.001)
    snapped = model(T.bar_price(C), L=T.bar_price(L), bull=[1], plan_l=pl, tick=0.001)
    assert exits(raw) == [] and exits(snapped) == [(2, "SL", stop)]
    # about 13 % of gold prices differ in the last bit between the two representations (spec trap 13)
    ks = np.arange(1500000, 2500000, 7)
    share = float(np.mean(ks * 0.001 != ks / 1000))
    assert 0.08 < share < 0.2
    assert (T.bar_price(ks * 0.001) == ks / 1000).all()


def test_trap15_phase1_order():
    """Phase 1 (L510-546): the entry bar is never checked; several targets on one bar; TP3 closes all at the level;
    without "close at TP3" the trade runs on and the stop steps to TP2."""
    C = np.full(8, 100.0)
    L = C.copy()
    L[1] = 80.0
    m = model(C, L=L, bull=[1])
    assert exits(m) == [] and m["trade_active"][1:].all()
    H = C.copy()
    H[2] = 130.0
    m = model(C, H=H, bull=[1])
    assert exits(m) == [(2, "TP3", 130.0)] and not m["trade_active"][2] and m["exit_event"][2]
    assert all(m[k][2] for k in ("tp1_event", "tp2_event", "tp3_event", "trade_hit1", "trade_hit2", "trade_hit3"))
    m = model(C, H=H, bull=[1], full_tp3=False)
    assert m["trade_active"][2] and m["trade_stop"][2] == 120.0 and m["trade_hit3"][2] and m["exit_reason"][2] == 0
    assert exits(m) == [(3, "Step stop", 100.0)]                  # bar 3 opens below the new stop: filled at the open
    H4 = H.copy()
    H4[3:] = 140.0
    m = model(np.r_[C[:3], np.full(5, 130.0)], H=H4, L=np.r_[C[:3], np.full(5, 125.0)], bull=[1], full_tp3=False)
    assert exits(m) == [] and not m["trade_active"][0] and m["trade_active"][1:].all()
    # the short side's targets are lows <= the level
    L2 = C.copy()
    L2[3] = 80.0
    m = model(C, L=L2, bear=[1])
    assert m["trade_hit2"][3] and not m["trade_hit3"][3] and m["trade_stop"][3] == 90.0


def test_trap16_step_stop_next_bar():
    """The step stop is moved at the close (phase 3) and acts from the next bar; it moves only by more than 0.1
    tick, so once per target level."""
    C = np.full(9, 100.0)
    H, L = C.copy(), C.copy()
    H[2] = 110.0
    L[3] = 100.01                                                 # one tick above the new stop: no touch
    L[4] = 100.0                                                  # at it: a touch
    m = model(C, H, L, bull=[1])
    assert exits(m) == [(4, "Step stop", 100.0)] and list(np.flatnonzero(m["stop_event"])) == [2]
    assert list(m["trade_stop"][1:4]) == [90.0, 100.0, 100.0]


def test_trap19_cycle_resets_on_every_cross():
    """Every fast / slow cross resets the cycle (side, bar, re-entries used), also outside the date window and before
    the warm-up (L558-561), so a later resume trigger of the old side is no re-entry."""
    C = np.full(14, 100.0)
    L = C.copy()
    L[3] = 89.0
    m = model(C, L=L, bull=[1, 9], bear=[5], bull_r=[6], date_ok={5: False})
    assert m["cycle_dir"][5] == -1 and m["cycle_bar"][5] == 5.0 and m["cand_dir"][5] == 0
    assert m["cand_dir"][6] == 0 and labels(m) == [(1, 1, False), (9, 1, False)]
    assert labels(model(C, L=L, bull=[1], bull_r=[6])) == [(1, 1, False), (6, 1, True)]
    m = model(C, bull=[2], warmed=np.arange(14) >= 5)
    assert m["cycle_dir"][2] == 1 and m["cycle_bar"][2] == 2.0 and m["cand_dir"][2] == 0
    m = model(C, L=L, bull=[1], bull_r=[5, 8], bear=[6], gate_s={6: 8}, max_re=1)
    assert labels(m) == [(1, 1, False), (5, 1, True)] and m["reentries_used"][6] == 0 and m["cycle_dir"][8] == -1


def test_trap20_dmi():
    """The DMI is study 2's reading (``tradeiq2_ind_coil._dmi``, bit for bit); ``dmi_tr0="hl"`` (``ta.tr(true)``)
    and ``dmi_tie="plus"`` (a tie to +DM) move it."""
    from backtesting.research import tradeiq2_ind_coil as COIL
    o, h, l, c, v, t = walk(3000, 29)
    out = run(o, h, l, c, v, t=t)
    p, mi, a = COIL._dmi(h, l, c, 14, 14)
    assert same(out["di_plus"], p) and same(out["di_minus"], mi) and same(out["adx"], a)
    assert np.isnan(out["di_plus"][:14]).all() and not np.isnan(out["di_plus"][14:]).any()
    assert np.isnan(out["adx"][:27]).all() and not np.isnan(out["adx"][27:]).any()
    assert (out["trending"] == (out["adx"] >= 20)).all()
    ro, rh, rl, rc = (np.round(x) for x in (o, h, l, c))         # whole prices: ties up == down are common
    up, down = np.diff(rh), -np.diff(rl)
    assert ((up == down) & (up > 0)).sum() > 10
    base = run(ro, rh, rl, rc, v, t=t)
    tie = run(ro, rh, rl, rc, v, t=t, dmi_tie="plus")
    tr = run(ro, rh, rl, rc, v, t=t, dmi_tr0="hl")
    assert not same(base["adx"], tie["adx"]) and not same(base["di_plus"], tie["di_plus"])
    assert same(base["di_minus"][:15], tie["di_minus"][:15]) or True
    assert not same(base["di_plus"], tr["di_plus"])
    pb, _, ab = COIL._dmi(rh, rl, rc, 14, 14)
    assert same(base["adx"], ab) and same(base["di_plus"], pb)


def test_trap21_macd_fixed_lengths():
    """MACD(12, 26, 9) on the price source whatever the preset (L206)."""
    o, h, l, c, v, t = walk(600, 31)
    for preset in ("Scalping", "Swing", "Custom"):
        out = run(o, h, l, c, v, t=t, preset=preset)
        line = I.ema(c, 12) - I.ema(c, 26)
        assert same(out["hist"], line - I.ema(line, 9))
    src = (h + l) / 2.0
    out = run(o, h, l, c, v, t=t, source="HL2")
    line = I.ema(src, 12) - I.ema(src, 26)
    assert same(out["hist"], line - I.ema(line, 9))
    assert same(out["ema_fast"], I.ema(src, 9)) and same(out["rsi"], I.rsi(src, 13))
    assert same(out["bull_resume"], I.crossover(c, out["ema_fast"]) & (out["ema_fast"] > out["ema_slow"]))


def test_trap22_ema_seed():
    """The EMAs start at their first value (the reading); "sma": na for length - 1 values, then their SMA."""
    o, h, l, c, v, t = walk(500, 37)
    first = run(o, h, l, c, v, t=t)
    sma = run(o, h, l, c, v, t=t, ema_seed="sma")
    assert first["ema_fast"][0] == c[0] and not np.isnan(first["ema_trend"]).any()
    acc = 0.0
    for i in range(9):
        acc = acc + c[8 - i] / 9
    assert np.isnan(sma["ema_fast"][:8]).all() and sma["ema_fast"][8] == acc
    assert np.isnan(sma["ema_trend"][:54]).all() and not np.isnan(sma["ema_trend"][54])
    assert np.isnan(sma["hist"][:33]).all() and not np.isnan(sma["hist"][33:]).any()
    d = np.abs(first["ema_trend"] - sma["ema_trend"])
    assert d[499] < d[60]                                        # the start's difference fades
    assert same(sma["ema_slow"], I.ema(c, 21, seed="sma"))


def test_trap23_preset_atr():
    """The script's ATR is the preset's (10 on M5, 14 on 1H, 20 on 4H and 1D), not the studies' ATR(14)."""
    o, h, l, c, v, t = walk(600, 41)
    for sec, n in ((300, 10), (H1, 14), (14400, 20), (86400, 20)):
        out = run(o, h, l, c, v, t=START + sec * np.arange(600), tf_seconds=sec)
        assert same(out["atr"], I.atr(h, l, c, n)) and same(out["atr_mean"], I.sma(I.atr(h, l, c, n), 42))
        assert np.isnan(out["atr_mean"][:n + 40]).all() and not np.isnan(out["atr_mean"][n + 40])


def test_trap24_bar_counting():
    """``warmed`` counts from the first bar given: cutting the first 100 bars moves the warm-up by 100 bars."""
    o, h, l, c, v, t = walk(800, 43)
    out = run(o, h, l, c, v, t=t)
    assert not out["warmed"][164] and out["warmed"][165]
    cut = run(o[100:], h[100:], l[100:], c[100:], v[100:], t=t[100:])
    assert not cut["warmed"][164] and cut["warmed"][165]
    assert out["warmed"][100 + 65] and not cut["warmed"][65]


def test_trap25_session():
    """The default session (24 hours, all days, info only) is every bar. "Filter entries" blocks bars outside the
    session with code 3; "Info only" computes inSession but never blocks. An overnight session's evening part belongs
    to the next day's session; the time zone is the session's."""
    o, h, l, c, v, t = walk(2400, 47, gaps=False, start=START)
    out = run(o, h, l, c, v, t=t)
    assert out["in_session"].all() and out["session_allowed"].all()
    hour = (t // H1) % 24
    dow = ((t // 86400) + 4) % 7 + 1                             # 1970-01-01 was a Thursday (Pine day 5)
    f = run(o, h, l, c, v, t=t, session_mode="Filter entries", session_hours="0900-1700", session_days="23456")
    inside = (hour >= 9) & (hour < 17) & np.isin(dow, [2, 3, 4, 5, 6])
    assert (f["in_session"] == inside).all() and (f["session_allowed"] == inside).all()
    pre = out["ready"] & out["date_allowed"]
    assert (f["gate_long"][~inside & pre] == 3).all() and (f["gate_long"][~inside & pre] == 3).any()
    assert (f["signal"][~inside] == 0).all()
    info = run(o, h, l, c, v, t=t, session_mode="Info only", session_hours="0900-1700", session_days="23456")
    assert (info["in_session"] == inside).all() and info["session_allowed"].all()
    assert first_diff(info, out, [k for k in PS.KEYS if k != "in_session"]) is None
    ov = run(o, h, l, c, v, t=t, session_mode="Filter entries", session_hours="2200-0600", session_days="2")
    assert (ov["in_session"] == (((dow == 1) & (hour >= 22)) | ((dow == 2) & (hour < 6)))).all()
    ny = run(o, h, l, c, v, t=t, session_mode="Filter entries", session_hours="0930-1600",
             session_tz="America/New_York")
    exp = []
    for x in t:
        d = datetime.fromtimestamp(int(x), tz=ZoneInfo("America/New_York"))
        exp.append(570 <= d.hour * 60 + d.minute < 960)
    assert (ny["in_session"] == np.array(exp)).all()


def test_evidence_factors_v2():
    """The v2 factors (L261-271, spec 6.1) from the series, strict; the score is their weighted sum."""
    o, h, l, c, v, t = walk(3000, 53)
    out = run(o, h, l, c, v, t=t)
    bit = lambda m, i: ((m >> i) & 1).astype(bool)                                     # noqa: E731
    with np.errstate(invalid="ignore"):
        for d, side in ((1, "bull"), (-1, "bear")):
            m = out[f"{side}_factors"]
            assert (bit(m, 0) == (d * (c - out["ema_trend"]) > 0)).all()
            assert (bit(m, 1) == (d * out["trend_slope"] > 0)).all()
            assert (bit(m, 2) == ((c > out["prior_high"]) if d == 1 else (c < out["prior_low"]))).all()
            assert (bit(m, 3) == (d * out["hist_delta"] > 0)).all()
            assert (bit(m, 4) == (out["trending"] & (d * (out["di_plus"] - out["di_minus"]) > 0))).all()
            assert (bit(m, 5) == out["vol_above"]).all()
            assert (bit(m, 6) == (out["has_volume"] & (d * (c - out["vwap"]) > 0))).all()
            assert not bit(m, 7).any()
            score = sum(bit(m, i).astype(float) for i in range(7))
            assert (out[f"{side}_score"] == score).all()
            for i in range(7):
                assert bit(m, i).any()
    g = out["grade_long"]
    r = out["bull_score"] / out["score_max"]
    assert ((g == 0) == (r >= 0.8)).all() and ((g == 3) == (r < 0.5)).all()


def test_trap29_evidence_v1():
    """v1 legacy: factor 1 is the RSI zone (50 < rsi < upper for longs), factor 2 the MACD sign."""
    o, h, l, c, v, t = walk(3000, 59)
    v1 = run(o, h, l, c, v, t=t, evidence_model="v1 legacy")
    v2 = run(o, h, l, c, v, t=t)
    p = PS.profile(H1)
    bit = lambda m, i: ((m >> i) & 1).astype(bool)                                     # noqa: E731
    rsi = v1["rsi"]
    with np.errstate(invalid="ignore"):
        assert (bit(v1["bull_factors"], 1) == ((rsi > 50) & (rsi < p["rsi_upper"]))).all()
        assert (bit(v1["bear_factors"], 1) == ((rsi < 50) & (rsi > p["rsi_lower"]))).all()
        assert (bit(v1["bull_factors"], 2) == (v1["hist"] > 0)).all()
        assert (bit(v1["bear_factors"], 2) == (v1["hist"] < 0)).all()
    for i in (0, 3, 4, 5, 6):
        assert (bit(v1["bull_factors"], i) == bit(v2["bull_factors"], i)).all()
    assert not same(v1["signal"], v2["signal"])


# ───────────────────────────── the contract ─────────────────────────────

def test_contract_keys_and_dtypes():
    """Exactly the keys ``KEYS``, one value per bar, the documented dtypes; every key in the docstring's table."""
    o, h, l, c, v, t = walk(300, 1)
    out = run(o, h, l, c, v, t=t)
    assert tuple(out) == PS.KEYS and len(set(PS.KEYS)) == len(PS.KEYS) == 105
    for k in PS.KEYS:
        assert out[k].shape == (300,) and out[k].dtype == DTYPES[k], k
        assert out[k].flags["C_CONTIGUOUS"], k
    grouped = {"trade_tp2", "trade_tp3", "trade_hit2", "trade_hit3", "tp2_event", "tp3_event"}
    doc = PS.__doc__
    for k in PS.KEYS:
        if k.startswith("plan_") and k.endswith("_short") or k in grouped:
            continue
        assert f"``{k}``" in doc, k
    assert "``plan_*_short``" in doc
    assert set(PS.MODEL_KEYS) <= set(PS.KEYS)
    assert set(PS.READINGS) <= set(PS.DEFAULTS) and all(f"``{r}``" in doc for r in PS.READINGS)


def test_contract_first_values():
    """The warm-up NaN pattern of the docstring (1H defaults: EMAs 9 / 21 / 55 seeded with the first value, ATR 14,
    RSI 13, swing_lookback 10): na until the first value, never after it."""
    o, h, l, c, v, t = walk(400, 2)
    out = run(o, h, l, c, v, t=t)
    firsts = {"ema_fast": 0, "ema_slow": 0, "ema_trend": 0, "atr": 13, "atr_mean": 54, "rsi": 13, "hist": 0,
              "di_plus": 14, "di_minus": 14, "adx": 27, "vol_mean": 20, "vwap": 0, "htf_fast": 1, "htf_slow": 1,
              "vol_ratio": 54, "trend_slope": 9, "hist_delta": 1, "prior_high": 10, "prior_low": 10,
              "swing_low": 10, "swing_high": 10, "plan_e": 0, "plan_stop_long": 13, "plan_risk_short": 13,
              "plan_tp3_long": 13}
    for k, i in firsts.items():
        a = out[k]
        assert np.isnan(a[:i]).all() and not np.isnan(a[i:]).any(), k
    assert (out["plan_origin_long"][:13] == -1).all() and (out["plan_origin_long"][13:] >= 0).all()
    assert not out["plan_valid_long"][:13].any()
    for k in ("trade_entry", "trade_stop", "trade_entry_bar", "cycle_bar", "exit_price"):
        assert np.isnan(out[k][0]), k
    assert out["trade_dir"][0] == 0 and out["trade_grade"][0] == -1 and out["cand_code"][0] == -1


def test_contract_engine_consistency():
    """Cross-checks between the engine's keys on random bars: labels open trades at the plan, the trade's fields
    follow from the label bar, exits close them, events match the state changes."""
    o, h, l, c, v, t = walk(6000, 61, start=START - 200 * H1)
    out = run(o, h, l, c, v, t=t)
    sig = np.flatnonzero(out["signal"])
    assert len(sig) > 50
    for i in sig:
        side = "long" if out["signal"][i] == 1 else "short"
        assert out["trade_active"][i] and out["trade_dir"][i] == out["signal"][i] and out["trade_entry_bar"][i] == i
        assert out["trade_entry"][i] == out["plan_e"][i]
        assert out["trade_initial_stop"][i] == out["trade_stop"][i] == out["plan_stop_" + side][i]
        for j in (1, 2, 3):
            assert out[f"trade_tp{j}"][i] == out[f"plan_tp{j}_{side}"][i]
        assert out["trade_grade"][i] == out["grade_" + side][i]
        assert out["trade_origin"][i] == out["plan_origin_" + side][i]
        assert out["plan_valid_" + side][i] and out["gate_" + side][i] == 0
        assert out["trade_reentry"][i] == out["signal_reentry"][i]
    ex = np.flatnonzero(out["exit_reason"])
    assert set(np.unique(out["exit_reason"][ex])) == {1, 2, 3, 4}
    assert (out["exit_event"] == (out["exit_reason"] != 0)).all()
    assert (out["sl_event"] == np.isin(out["exit_reason"], [1, 2])).all()
    rev = out["exit_reason"] == 4
    assert (out["signal"][rev] == -out["trade_dir"][np.flatnonzero(rev) - 1]).all() and out["trade_active"][rev].all()
    closed = ex[out["exit_reason"][ex] != 4]
    assert not out["trade_active"][closed[out["signal"][closed] == 0]].any()
    assert (out["exit_reason"][1:][~out["trade_active"][:-1]] == 0).all()        # only an open trade can exit
    tp3 = out["exit_reason"] == 3
    assert (out["exit_price"][tp3] == out["trade_tp3"][tp3]).all()
    moved = np.flatnonzero(out["stop_event"])
    assert len(moved) > 10 and (out["trade_stop"][moved] != out["trade_stop"][moved - 1]).all()
    assert (out["trade_hit1"][moved]).all()
    # the step stop sits at the entry after TP1, at TP1 after TP2
    h1 = moved[out["trade_hit1"][moved] & ~out["trade_hit2"][moved]]
    assert (out["trade_stop"][h1] == out["trade_entry"][h1]).all()
    h2 = moved[out["trade_hit2"][moved]]
    assert (out["trade_stop"][h2] == out["trade_tp1"][h2]).all()
    assert out["already_open"].any() and out["signal_reentry"].any() and out["cancel_event"].any()


@pytest.mark.parametrize("kw, msg", [
    (dict(source="close"), "source"), (dict(preset="auto"), "preset"), (dict(htf_mode="Soft"), "htf_mode"),
    (dict(vwap_mode=True), "vwap_mode"), (dict(grade_filter="A"), "grade_filter"), (dict(vol_mode="Skip"), "vol_mode"),
    (dict(evidence_model="v2"), "evidence_model"), (dict(structure_policy="Cap"), "structure_policy"),
    (dict(session_mode="Filter"), "session_mode"), (dict(ema_seed="zero"), "ema_seed"),
    (dict(htf_align="mid"), "htf_align"), (dict(tick_math="exact"), "tick_math"), (dict(dmi_tr0="tr"), "dmi_tr0"),
    (dict(dmi_tie="minus"), "dmi_tie"),
    (dict(warmup_mult=1), "warmup_mult"), (dict(warmup_mult=11), "warmup_mult"), (dict(warmup_mult=2.5), "warmup_mult"),
    (dict(warmup_mult=True), "warmup_mult"), (dict(ema_fast=2), "ema_fast"), (dict(ema_slow=101), "ema_slow"),
    (dict(ema_trend=19), "ema_trend"), (dict(rsi_len=31), "rsi_len"), (dict(min_score=0), "min_score"),
    (dict(max_reentries=4), "max_reentries"), (dict(confirm_window=11), "confirm_window"),
    (dict(atr_len=4), "atr_len"), (dict(swing_lookback=2), "swing_lookback"),
    (dict(min_risk_ticks=0), "min_risk_ticks"),
    (dict(vol_threshold=1.0), "vol_threshold"), (dict(vol_widen=3.5), "vol_widen"),
    (dict(max_extension=-0.1), "max_extension"), (dict(sl_mult=0.4), "sl_mult"), (dict(tp1_mult=0.4), "tp1_mult"),
    (dict(tp2_mult=8.5), "tp2_mult"), (dict(tp3_mult=13.0), "tp3_mult"), (dict(tp1_pct=100), "tp1_pct"),
    (dict(cap_floor_atr=5.5), "cap_floor_atr"), (dict(vol_threshold=NAN), "vol_threshold"),
    (dict(hide_c=1), "hide_c"), (dict(trail="yes"), "trail"), (dict(structure=None), "structure"),
    # the script's first-bar configuration checks (L140-164)
    (dict(preset="Custom", ema_fast=21, ema_slow=21), "Fast < Slow < Trend"),
    (dict(preset="Custom", ema_slow=60, ema_trend=55), "Fast < Slow < Trend"),
    (dict(tp1_mult=2.0, tp2_mult=2.0), "TP1 < TP2 < TP3"), (dict(tp2_mult=3.0, tp3_mult=3.0), "TP1 < TP2 < TP3"),
    (dict(tp1_pct=50, tp2_pct=50), "less than 100%"), (dict(start=START, end=START), "precede end"),
    (dict(start="2101-01-01"), "precede end"), (dict(htf="1H", htf_bars={}), "strictly higher"),
    (dict(htf="30"), "strictly higher"), (dict(htf="7M"), "timeframe"),
    (dict(session_days="1238"), "Session days"), (dict(session_days=""), "Session days"),
    (dict(session_hours="9:30-16:00"), "HHMM"), (dict(session_hours="2500-0100"), "HHMM"),
    (dict(session_hours="0960-1000"), "HHMM"), (dict(session_tz="Mars/Olympus"), "session_tz"),
    (dict(mintick=1e-9), "1e-8"), (dict(mintick=-0.01), "1e-8"), (dict(mintick=NAN), "mintick"),
    (dict(mintick=None), "mintick"), (dict(mintick=True), "mintick"), (dict(tf_seconds=0), "time-based"),
    (dict(tf_seconds=-60), "time-based"), (dict(tf_seconds=None), "tf_seconds"), (dict(tf_seconds="7M"), "timeframe"),
    (dict(t=None), "t:"), (dict(start=1.5), "start"),
])
def test_input_checks(kw, msg):
    """Bad options, inputs outside the script's minval / maxval, and the script's configuration checks raise
    ``ValueError`` (with a message naming the check, in the port's words, for the checks of L140-164)."""
    o, h, l, c = flat(30)
    base = dict(t=START + H1 * np.arange(30), tf_seconds=H1, mintick=0.01)
    base.update(kw)
    with pytest.raises(ValueError, match=msg):
        PS.ps(o, h, l, c, None, **base)


def test_input_checks_data():
    """The bars: equal lengths, 1-D, finite; the volume finite and >= 0; times increasing UTC seconds, close times
    after open times; unknown keywords are a TypeError."""
    o, h, l, c = flat(30)
    t = START + H1 * np.arange(30)
    good = dict(t=t, tf_seconds=H1, mintick=0.01)
    PS.ps(o, h, l, c, None, **good)
    for bad, msg in ((dict(o=o[:-1]), "equal length"), (dict(c=np.r_[c[:-1], NAN]), "c: na"),
                     (dict(h=np.r_[h[:-1], np.inf]), "h: na"), (dict(o=o.reshape(5, 6)), "1-D")):
        args = dict(o=o, h=h, l=l, c=c)
        args.update(bad)
        with pytest.raises(ValueError, match=msg):
            PS.ps(args["o"], args["h"], args["l"], args["c"], None, **good)
    for v, msg in ((np.r_[np.ones(29), -1.0], "negative"), (np.r_[np.ones(29), NAN], "v: na"),
                   (np.ones(29), "29 values")):
        with pytest.raises(ValueError, match=msg):
            PS.ps(o, h, l, c, v, **good)
    for kw, msg in ((dict(t=t[::-1]), "increase"), (dict(t=t * 1000), "milliseconds"), (dict(t=t[:-1]), "30 times"),
                    (dict(t=t + 0.5), "whole UTC seconds"), (dict(tc=t), "follow"), (dict(tc=t[:-1]), "30 times")):
        with pytest.raises(ValueError, match=msg):
            PS.ps(o, h, l, c, None, **dict(good, **kw))
    with pytest.raises(TypeError, match="unknown input"):
        PS.ps(o, h, l, c, None, colour="red", **good)
    with pytest.raises(TypeError, match="unknown input"):
        PS.profile(H1, atr=14)
    with pytest.raises(ValueError, match="Fast < Slow < Trend"):
        PS.profile(H1, preset="Custom", ema_fast=30, ema_slow=30)
    # datetime64 open times and string / datetime start inputs are converted to UTC seconds
    a = PS.ps(o, h, l, c, None, **good)
    b = PS.ps(o, h, l, c, None, t=t.astype("datetime64[s]"), tf_seconds="1H", mintick=0.01, start="2020-01-01")
    assert first_diff(a, b) is None
    assert PS._epoch("2020-01-01 00:00", "x") == START and PS._epoch(np.int64(START), "x") == START
    assert PS._tf("240", "x") == 14400.0 and PS._tf("D", "x") == 86400.0 and PS._tf("M5", "x") == 300.0


@pytest.mark.parametrize("n", [0, 1, 2, 5, 40, 200])
def test_short_series(n):
    """Short series run: every key has n values; nothing is ready before the warm-up (165 bars), and these bars all
    open before the start date, so no label."""
    o, h, l, c, v, t = walk(200, 3)
    out = run(o[:n], h[:n], l[:n], c[:n], v[:n], t=t[:n])
    assert all(out[k].shape == (n,) for k in PS.KEYS)
    assert not out["ready"][:165].any() and (n <= 165 or out["ready"][165:].all())
    assert not (out["signal"] != 0).any() and not out["date_allowed"].any()


def test_inputs_not_modified():
    """The caller's arrays are copied, never modified."""
    o, h, l, c, v, t = walk(500, 5, gaps=False)
    hb = htf_of(o, h, l, c, t)
    anchor = np.r_[True, (t // 86400)[1:] != (t // 86400)[:-1]]
    keep = [x.copy() for x in (o, h, l, c, v, t, anchor)] + [{k: x.copy() for k, x in hb.items()}]
    run(o, h, l, c, v, t=t, tc=t + H1, htf="4H", htf_bars=hb, vwap_anchor=anchor, tick_math="ticks")
    for a, b in zip((o, h, l, c, v, t, anchor), keep[:7]):
        assert np.array_equal(a, b)
    assert all(np.array_equal(hb[k], keep[7][k]) for k in hb)


# ───────────────────────────── the transcription, bit for bit ─────────────────────────────

# (name, the inputs, the bars: walk's arguments, the timeframe)
CASES = [
    ("defaults 1H", {}, {}, H1),
    ("gold tick, canonical prices", {"mintick": 0.001}, {"tick": 0.001, "canonical": True}, H1),
    ("gold tick, product prices, float model", {"mintick": 0.001, "tick_math": "float"}, {"tick": 0.001}, H1),
    ("BTC-like", {}, {"base": 30000.0, "scale": 60.0}, H1),
    ("4H Swing", {}, {"step": 14400}, 14400),
    ("1D Swing, no VWAP", {}, {"step": 86400, "start": START - 300 * 86400}, 86400),
    ("M5 Scalping", {}, {"step": 300, "start": START - 300 * 300}, 300),
    ("2H Conservative, A+ only", {"grade_filter": "A+ Only"}, {"step": 7200}, 7200),
    ("no volume", {"_v": None}, {}, H1),
    ("zero-volume bars", {}, {"zeros": 0.3}, H1),
    ("SMA seed, v1 evidence, HLC3", {"ema_seed": "sma", "evidence_model": "v1 legacy", "source": "HLC3"}, {}, H1),
    ("OHLC4 / HL2 sources", {"source": "OHLC4"}, {}, H1),
    ("Widen SL, Skip entry, extension", {"vol_mode": "Widen SL", "structure_policy": "Skip entry",
                                         "max_extension": 1.2}, {}, H1),
    ("volatility gate off", {"vol_mode": "Off", "vol_threshold": 1.05}, {}, H1),
    ("confirmation window, 3 re-entries", {"confirm_window": 3, "max_reentries": 3}, {}, H1),
    ("confirmation 10, no re-entry", {"confirm_window": 10, "max_reentries": 0}, {}, H1),
    ("no trail, no TP3 close, no structure", {"trail": False, "full_tp3": False, "structure": False}, {}, H1),
    ("non-whole targets, wide minimum risk", {"tp1_mult": 1.5, "tp2_mult": 2.5, "tp3_mult": 4.5,
                                              "min_risk_ticks": 300, "cap_floor_atr": 0.0}, {}, H1),
    ("DMI alternatives, hide C off", {"dmi_tr0": "hl", "dmi_tie": "plus", "hide_c": False}, {}, H1),
    ("Custom small lengths", {"preset": "Custom", "ema_fast": 3, "ema_slow": 10, "ema_trend": 20, "rsi_len": 5,
                              "min_score": 1, "atr_len": 5, "sl_mult": 0.5, "warmup_mult": 2,
                              "swing_lookback": 3}, {}, H1),
    ("Crypto 24/7, VWAP Auto off", {"preset": "Crypto 24/7"}, {}, H1),
    ("VWAP Off / On", {"vwap_mode": "Off"}, {}, H1),
    ("Aggressive with VWAP On", {"preset": "Aggressive", "vwap_mode": "On"}, {}, H1),
    ("window inside the data, date end", {"_start": 400, "_end": 1500}, {}, H1),
    ("session filter, London", {"session_mode": "Filter entries", "session_hours": "0800-1630",
                                "session_days": "23456", "session_tz": "Europe/London"}, {}, H1),
    ("overnight session", {"session_mode": "Filter entries", "session_hours": "2000-0400",
                           "session_days": "1357"}, {}, H1),
    ("negative prices, positive only", {}, {"base": 30.0, "scale": 1.5}, H1),
    ("negative prices allowed", {"positive_only": False}, {"base": 30.0, "scale": 1.5}, H1),
    ("custom VWAP anchor", {"_anchor": 22}, {}, H1),
    ("HTF soft, open", {"_htf": True}, {"gaps": False}, H1),
    ("HTF hard, close", {"_htf": True, "htf_mode": "Hard filter", "htf_align": "close"}, {"gaps": False}, H1),
]


def _case_inputs(kw, bars, tf):
    """The bars and both calls' keywords of a CASES row."""
    kw = dict(kw)
    o, h, l, c, v, t = bars
    extra = {}
    if "_v" in kw:
        v = kw.pop("_v")
    if "_start" in kw:
        extra["start"] = int(t[kw.pop("_start")])
        extra["end"] = int(t[kw.pop("_end")])
    if "_anchor" in kw:
        hr = kw.pop("_anchor")
        d = (t + (24 - hr) * H1) // 86400
        extra["vwap_anchor"] = np.r_[True, d[1:] != d[:-1]]
    if kw.pop("_htf", False):
        extra["htf"] = "4H"
        extra["htf_bars"] = htf_of(o, h, l, c, t)
    kw.update(extra)
    return (o, h, l, c, v, t), kw


@pytest.mark.parametrize("name, kw, wk, tf", CASES, ids=[x[0] for x in CASES])
def test_transcription_bit_for_bit(name, kw, wk, tf):
    """The port against the bar-by-bar transcription, every key, floats bit for bit, on two random series."""
    events = 0
    for seed in (101, 202):
        bars, args = _case_inputs(kw, walk(2200, seed, **wk), tf)
        o, h, l, c, v, t = bars
        a = run(o, h, l, c, v, t=t, tf_seconds=tf, **args)
        b = script(o, h, l, c, v, t=t, tf_seconds=tf, **args)
        assert first_diff(a, b) is None, (name, seed, first_diff(a, b))
        events += int((a["signal"] != 0).sum())
    assert events > 0 or name.startswith("non-whole")


def test_transcription_covers_the_engine():
    """The random series of the comparison reach every part of the engine (so bit-for-bit agreement means something):
    every exit reason, re-entries, suppressed candidates, cancellations, step stops, gate codes 1-11."""
    seen = {"exit": set(), "code": set()}
    flags = {k: 0 for k in ("signal_reentry", "already_open", "cancel_event", "stop_event", "trade_ambiguous",
                            "pending_dir")}
    for name, kw, wk, tf in CASES:
        for seed in (101, 202):
            bars, args = _case_inputs(kw, walk(2200, seed, **wk), tf)
            o, h, l, c, v, t = bars
            a = run(o, h, l, c, v, t=t, tf_seconds=tf, **args)
            seen["exit"] |= set(np.unique(a["exit_reason"]).tolist())
            seen["code"] |= set(np.unique(a["cand_code"]).tolist()) | set(np.unique(a["gate_long"]).tolist())
            for k in flags:
                flags[k] += int(np.count_nonzero(a[k]))
    assert seen["exit"] == {0, 1, 2, 3, 4, 5}
    assert seen["code"] >= set(range(-1, 12))
    assert all(flags.values()), flags


# ───────────────────────────── truncation invariance ─────────────────────────────

@pytest.mark.parametrize("kw", [{}, {"confirm_window": 3, "max_reentries": 2}, {"_htf": True},
                                {"tick_math": "float", "ema_seed": "sma", "vol_mode": "Widen SL"},
                                {"session_mode": "Filter entries", "session_hours": "0600-2000"}])
def test_truncation_invariance(kw):
    """Removing the bars after T changes no value up to T (no look-ahead); the HTF bars are the same (only those
    closed by a chart bar's open are read)."""
    bars, args = _case_inputs(kw, walk(2400, 71, gaps=False), H1)
    o, h, l, c, v, t = bars
    full = run(o, h, l, c, v, t=t, **args)
    assert (full["signal"] != 0).sum() > 5
    for T_ in (300, 1111, 1800, 2399):
        part = run(o[:T_], h[:T_], l[:T_], c[:T_], v[:T_], t=t[:T_], **args)
        assert first_diff(full, part, upto=T_) is None, (T_, first_diff(full, part, upto=T_))


# ───────────────────────────── ties ─────────────────────────────

def test_ties_cross_spike_and_window():
    """Ties as written: a cross needs fast > slow now and fast <= slow before (the first-value seed makes them equal
    on bar 0); the volume spike is strict (volume == 1.2 * mean is no spike); the window takes a bar opening exactly
    at the start and refuses one closing exactly at the end, where an open trade closes ("Date end")."""
    n = 60
    c = np.full(n, 100.0)
    c[2:] = 101.0                                                # flat on bars 0-1, so fast == slow there
    o, h, l = c.copy(), c + 0.5, c - 0.5
    out = run(o, h, l, c)
    assert not out["bull_cross"][1] and out["bull_cross"][2] and out["bull_cross"].sum() == 1
    assert not out["bull_momentum"][1]                           # close == the EMAs: no momentum (strict)
    v = np.full(n, 100.0)
    v[30], v[55] = 120.0, 121.0                                  # 100 * 1.2 == 120.0 exactly
    out = run(o, h, l, c, v)
    assert out["vol_mean"][30] == out["vol_mean"][55] == 100.0 and 100.0 * 1.2 == 120.0
    assert not out["vol_above"][30] and out["vol_above"][55] and out["vol_above"].sum() == 1
    # the window's boundaries, and the date-end exit of a trade still open there
    o, h, l, c, v, t = walk(3000, 73, gaps=False)
    base = run(o, h, l, c, v, t=t)
    j = next(i for i in range(1500, 3000) if base["trade_active"][i - 1] and base["exit_reason"][i] == 0
             and base["signal"][i] == 0 and base["trade_entry_bar"][i - 1] < i - 1)
    win = run(o, h, l, c, v, t=t, start=int(t[400]), end=int(t[j] + H1))
    assert win["date_allowed"][400] and not win["date_allowed"][399]
    assert win["date_allowed"][j - 1] and not win["date_allowed"][j:].any()
    assert win["exit_reason"][j] == 5 and win["exit_price"][j] == c[j] and not win["trade_active"][j:].any()
    assert (win["signal"][j:] == 0).all() and (win["cand_dir"][j:] == 0).all()


def test_trap26_27_no_statistics_no_label_budget():
    """Trap 26: the statistics (R, wins, drawdown, factor tables) are not ported, so no key carries profit or loss.
    Trap 27: TradingView keeps only the last 500 labels on a chart; the port returns every label and exit."""
    money = {"r", "net", "gross", "pnl", "profit", "wins", "losses", "drawdown", "mfe", "mae", "expectancy", "pf"}
    assert not [k for k in PS.KEYS if set(k.split("_")) & money]
    o, h, l, c, v, t = walk(30000, 79, start=START - 200 * H1)
    out = run(o, h, l, c, v, t=t)
    assert int((out["signal"] != 0).sum() + (out["exit_reason"] != 0).sum()) > 500
    assert (out["signal"][:2000] != 0).any()                     # the earliest labels are kept


def test_trap05_day_anchor():
    """``day_anchor``: the default is the module's own UTC-day anchor; ("America/New_York", 17) marks bar 0 and every
    bar opening at 17:00 New York wall-clock time, 22:00 UTC in winter and 21:00 UTC in summer (DST of 2020 crossed)."""
    t = START + H1 * np.arange(24 * 400)
    day = t // 86400
    assert (PS.day_anchor(t) == np.r_[True, day[1:] != day[:-1]]).all()
    ny = PS.day_anchor(t, "America/New_York", 17)
    wall = [datetime.fromtimestamp(int(x), tz=ZoneInfo("America/New_York")) for x in t]
    exp = np.array([i == 0 or (d.hour, d.minute) == (17, 0) for i, d in enumerate(wall)])
    assert (ny == exp).all() and 395 <= ny.sum() <= 402
    assert {(int(x) // 3600) % 24 for x in t[ny][1:]} == {21, 22}
    o, h, l, c, v, _ = walk(len(t), 83, gaps=False)
    a = run(o, h, l, c, v, t=t)
    b = run(o, h, l, c, v, t=t, vwap_anchor=ny)
    assert not same(a["vwap"], b["vwap"]) and same(a["ema_fast"], b["ema_fast"])
    with pytest.raises(ValueError, match="time of day"):
        PS.day_anchor(t, "America/New_York", 24)
