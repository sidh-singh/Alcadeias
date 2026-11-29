"""
Stub rule modules for ``tests/test_tradeiq3.py`` (study 4's driver, ``backtesting/research/tradeiq3.py``). They are NOT
study 4 rules: no script of the study is ported or read here, and none of the plan's signals is coded. Each module key
of PREREG 1.1 (st, ppst, rmi, ps, pmax, smb, vst, at) and combo gives a few rows with the plan's own tokens, built by
``tradeiq3_rules_common.variant``, and its Exec through the plan's protocol (``tradeiq3_rules_common.exec_of``, that is
``signal_exec``) from seeded events.

The markets are synthetic, built as the shim's ``TMarket3`` (through its load guard) on the plan's own run windows
(``tradeiq3_market.WINDOWS``, unpatched: d, v, dv, cw, cw-a and cw-b of 2021-01-01 to 2026-11-13, PREREG 3.1): one bar
every 30 minutes from 2020-12-01 to 2026-11-13, so that six years fit a test. Gold and EURUSDm keep gold's week, BTC
trades around the clock with synthetic Binance klines (2.3). A day of such a market holds fewer than 360 bars, so it
has no 1D bars (2.2's merge rule): the stubs' rows are 1H and 4H rows, and no filter reads the daily bar. The rows
cover what the driver must carry: X0, a target (XT2), break-even (XBE), a trailing line (XTL), the AlphaTrend-style
trail (XAT), the three legs of SMB-X3's plan (XP, SP), the script's own ATR (SA) and no stop (S0); filters that read the
bars (E200) and BTC's volume (VOL); study 2's Heikin Ashi overlay (XM2); every status of 7.2; and the claim market
EURUSDm's two rows (6.11). No port of study 4 is imported (they are edited by other workflows meanwhile).

Every stub is causal in the way the driver's checks see it: what it gives for a bar depends only on the bars up to that
one (the seeded draws are taken per bar position from a fixed-length stream; the lines and plans read bars 0 .. t), so
a market cut at any instant gives the same decisions on the bars it holds. Three 4H rows per symbol are not:

* ORACLE (``PMAX|4H|LS|F0|X0|S2``): at a quarter of the bars (seeded) it reads the next bar's close from the synthetic
  generator itself, not from the market served. It wins, and no check that compares markets cut at different instants
  can see it;
* PEEK1 (``SNP|4H|LS|F0|X0|S2``) reads the NEXT bar of the served market, a one-bar peek: the window cuts of PREREG 7.5
  item 2 miss it (the decision at a window's last bar fills after the window), the truncation test catches it;
* PEEKK (``RMI|4H|LS|F0|X0|S2``) reads the bar ``PEEK_K`` bars ahead in the served market, a several-bar peek: the
  window cuts catch it (its last ``PEEK_K`` bars before a cut decide nothing).

``MODULES`` maps the driver's module keys to the stubs, ``COUNTS`` is their count table (the driver's grid check),
``LOADER(symbol, end)`` gives the synthetic markets cut at ``end``, and ``HOLES`` is none (``hole_trades`` NaN).
"""

from __future__ import annotations

import hashlib
from types import SimpleNamespace

import numpy as np

from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq_ind as I

GOLD, BTC, FX = S.GOLD, S.BTC, "EURUSDm"
DAY, HOUR = 86400, 3600
STEP = 1800                             # one synthetic "M1" bar every 30 minutes
TF_SECONDS = {"1H": HOUR, "4H": 4 * HOUR}
FROM_S = S.s_of("2020-12-01")           # a month before d (2021-01-01) for the indicators' warm-up
END_S = S.PREFREEZE_END_S               # 2026-11-13 00:00 UTC: run's load end (3.3)
N_MAX = 100_000                         # the length of every seeded stream (more than the bars of any timeframe)
PEEK_K = 12                             # PEEKK's look-ahead, in 4H bars (two days)
P_EVENT = {"1H": 0.01, "4H": 0.04}      # the seeded stubs' event rate per bar
P_PEEK = 0.25                           # the share of bars at which ORACLE, PEEK1 and PEEKK decide


# ───────────────────────────── synthetic markets ─────────────────────────────

def m1_bars(symbol: str) -> dict:
    """Seeded bars every STEP seconds: BTC around the clock; gold and EURUSDm in gold's week (Sunday 22:00 to Friday
    21:00 UTC, without the daily hour 21:00-22:00); a quiet random walk with a small upward drift (no flagged bar)."""
    rng = np.random.default_rng(int(hashlib.sha256(symbol.encode()).hexdigest()[:8], 16))
    t = np.arange(FROM_S, END_S, STEP, dtype=np.int64)
    if symbol != BTC:
        hour = (t % DAY) // HOUR
        weekday = ((t // DAY) + 4) % 7                      # 0 = Sunday
        t = t[(weekday != 6) & ~((weekday == 0) & (hour < 22)) & ~((weekday == 5) & (hour >= 21)) & (hour != 21)]
    p0, vol, spread = {GOLD: (1800.0, 0.0015, 0.20), BTC: (30000.0, 0.004, 15.0), FX: (1.2, 0.0006, 0.00008)}[symbol]
    n = len(t)
    c = p0 * np.exp(np.cumsum(rng.normal(0.00002, vol, n)))
    o = np.concatenate(([p0], c[:-1]))
    h = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.3 * vol, n)))
    lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.3 * vol, n)))
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": spread * (1.0 + 0.3 * rng.random(n)),
            "n": rng.integers(5, 60, n).astype(np.float64)}


def klines() -> dict:
    """BTC's synthetic Binance 1h klines (PREREG 2.3): one per hour of the synthetic span, volume above 0."""
    rng = np.random.default_rng(20201201)
    hours = np.arange(FROM_S, END_S, HOUR, dtype=np.int64)
    vol = 40.0 + 25.0 * np.sin(np.arange(len(hours)) / 9.0) ** 2 + 30.0 * rng.random(len(hours))
    return {"t": hours, "volume": vol, "off_hour": np.zeros(len(hours), bool)}


_RAW: dict = {}
_MARKETS: dict = {}


def raw(symbol: str) -> dict:
    """The generator's whole series (to 2026-11-13); the ORACLE reads it, never the market served."""
    if symbol not in _RAW:
        _RAW[symbol] = m1_bars(symbol)
    return _RAW[symbol]


def end_of(end=None) -> int:
    """The served end: ``end`` (the run's 2026-11-13, or a window's end for the cut check), at most 2026-11-13."""
    return END_S if end is None else min(int(S.s_of(end)), END_S)


def market(symbol: str, end=None) -> S.TMarket3:
    """The synthetic market of ``symbol`` cut at ``end`` (exclusive), a ``TMarket3``; BTC with the klines of the hours
    that end by then (as ``load3`` sets them)."""
    end_s = end_of(end)
    key = (symbol, end_s)
    if key not in _MARKETS:
        r = raw(symbol)
        keep = r["t"] + 60 <= end_s
        mk = S.TMarket3(symbol, {k: v[keep] for k, v in r.items()}, end_s)
        if symbol == BTC:
            k = klines()
            hold = k["t"] + HOUR <= end_s
            mk._binance = {name: x[hold] for name, x in k.items()}
            mk.klines = {"root": "synthetic", "last_day": str(S.utc(end_s - 1).date())}
        _MARKETS[key] = mk
    return _MARKETS[key]


def LOADER(symbol: str, end=None) -> S.TMarket3:              # noqa: N802 - the driver's loader(symbol, end)
    return market(symbol, end)


HOLES = None                                                  # the driver's holes: none given (hole_trades NaN)


# ───────────────────────────── seeded events, lines and plans ─────────────────────────────

def _stream(key: str, n: int) -> np.ndarray:
    """A seeded draw per bar position from a stream of fixed length: the first n values are the same for any n (so a
    market cut earlier sees the same draws on the bars it holds)."""
    if n > N_MAX:
        raise ValueError(f"{n} bars: more than the stub's stream ({N_MAX})")
    return np.random.default_rng(int(hashlib.sha256(key.encode()).hexdigest()[:12], 16)).random(N_MAX)[:n]


def seeded_events(ctx, tf: str, vid: str, p: float):
    """Buy at the bars whose draw is below p / 2, sell where it lies in [p / 2, p): never both on one bar."""
    u = _stream(vid + "|events", len(ctx.bars(tf)))
    return u < p / 2, (u >= p / 2) & (u < p)


def oracle_events(ctx, tf: str, vid: str):
    """At a quarter of the bars (seeded), buy where the NEXT bar closes higher and sell where it closes lower, read
    from the generator (look-ahead on purpose: a stub that must win, and one that no cut of the served market can
    reveal)."""
    b = ctx.bars(tf)
    r = raw(ctx.symbol)
    j = np.searchsorted(r["t"], b.tc + TF_SECONDS[tf], side="left") - 1      # the next bar's last bar
    nxt = r["c"][np.clip(j, 0, len(r["c"]) - 1)]
    pick = _stream(vid + "|pick", len(b)) < P_PEEK
    return (nxt > b.c) & pick, (nxt < b.c) & pick


def peek_events(ctx, tf: str, vid: str, k: int):
    """At a quarter of the bars (seeded), buy where the bar ``k`` bars later in the SERVED market closes higher and
    sell where it closes lower; nothing on the last ``k`` bars the market holds (look-ahead the checks can see)."""
    b = ctx.bars(tf)
    n = len(b)
    up, dn = np.zeros(n, bool), np.zeros(n, bool)
    if n > k:
        up[:-k], dn[:-k] = b.c[k:] > b.c[:-k], b.c[k:] < b.c[:-k]
    pick = _stream(vid + "|pick", n) < P_PEEK
    return up & pick, dn & pick


def _atr(ctx, tf: str) -> np.ndarray:
    return np.asarray(ctx.atr(tf, 14), np.float64)


def trail_lines(ctx, tf: str):
    """XTL's lines (a stub's): 1.5 x ATR(14) below and above the close, bar by bar."""
    c, a = ctx.bars(tf).c, _atr(ctx, tf)
    return c - 1.5 * a, c + 1.5 * a


def slow_line(ctx, tf: str) -> np.ndarray:
    """XAT's line (a stub's): the EMA(20) of the close, seeded with the first value."""
    return np.asarray(I.ema(ctx.bars(tf).c, 20, seed="first"), np.float64)


def legs_plan(ctx, tf: str, buy, sell) -> C.Plan:
    """SMB-X3's shape (a stub's plan): a stop 2 x ATR(14) beyond the close and three legs of one third with targets
    1, 2 and 3 x ATR(14) from it, per bar on the side of that bar's event."""
    c, a = ctx.bars(tf).c, _atr(ctx, tf)
    d = np.where(buy, 1.0, np.where(sell, -1.0, np.nan))
    return C.Plan(stop=c - 2.0 * a * d, legs=tuple((1.0 / 3.0, c + m * a * d) for m in (1.0, 2.0, 3.0)))


# ───────────────────────────── the rows ─────────────────────────────

def _row(symbol, tf, module, rule, side="LS", filt="F0", exit="X0", stop="S2", **kw):
    return C.variant(symbol, tf, module, rule, side, filt, exit, stop, **kw)


def _rows(symbol: str, module: str):
    """The stub rows of ``module`` on ``symbol`` (gold and BTC; EURUSDm has ST's two claim rows only)."""
    if symbol == FX:
        return C.claim_rows(FX, "st") if module == "st" else []
    if symbol not in S.SYMBOLS:
        return []
    s = symbol
    return {
        "st": [_row(s, "1H", "st", "ST"), _row(s, "4H", "st", "ST"), _row(s, "4H", "st", "ST", "LO"),
               _row(s, "4H", "st", "ST", filt="E200"), _row(s, "4H", "st", "ST", stop="SA", status="sensitivity"),
               _row(s, "4H", "st", "ST-SAR", stop="S0")],
        "ppst": [_row(s, "4H", "ppst", "PP", exit="XT2"), _row(s, "4H", "ppst", "PP", "LO", exit="XBE")],
        "rmi": [_row(s, "4H", "rmi", "RMI")],                                            # PEEKK
        "ps": [_row(s, "4H", "ps", "SNP")],                                              # PEEK1
        "pmax": [_row(s, "4H", "pmax", "PMAX")],                                         # ORACLE
        "smb": [_row(s, "4H", "smb", "SMB", filt="VOL"),
                _row(s, "4H", "smb", "SMB-X3", exit="XP", stop="SP", status="sensitivity")],
        "vst": [_row(s, "4H", "vst", "VS-T"), _row(s, "4H", "vst", "VS-P", status="not eligible")],
        "at": [_row(s, "4H", "at", "AT", exit="XTL")],
        "combo": [_row(s, "4H", "combo", "SMB", exit="XAT", signal="smb"),
                  _row(s, "4H", "combo", "ST", exit="XM2", signal="st")],
    }[module]


def _vid(symbol, tf, family, rule, side="LS", filt="F0", exit="X0", stop="S2"):
    return C.make_id(symbol, tf, family, rule, side, filt, exit, stop)


ORACLE = {s: _vid(s, "4H", "PMAX", "PMAX") for s in S.SYMBOLS}
PEEK1 = {s: _vid(s, "4H", "PS", "SNP") for s in S.SYMBOLS}
PEEKK = {s: _vid(s, "4H", "RMI", "RMI") for s in S.SYMBOLS}
LOOKS_AHEAD = {*PEEK1.values(), *PEEKK.values()}


def build(v, ctx):
    """The row's Exec through ``exec_of`` (the plan's protocol), from the stub's events and, as its tokens need them,
    a stub's lines, plan or own ATR."""
    tf, p = v.tf, v.params
    if v.id in ORACLE.values():
        buy, sell = oracle_events(ctx, tf, v.id)
    elif v.id in PEEK1.values():
        buy, sell = peek_events(ctx, tf, v.id, 1)
    elif v.id in PEEKK.values():
        buy, sell = peek_events(ctx, tf, v.id, PEEK_K)
    else:
        buy, sell = seeded_events(ctx, tf, v.id, P_EVENT[tf])
    kw = {}
    if p["stop"] == "SA":
        kw["sa_atr"] = np.asarray(ctx.atr(tf, 10), np.float64)
    if p["exit"] == "XTL":
        kw["lines"] = trail_lines(ctx, tf)
    if p["exit"] == "XAT":
        kw["at_line"] = slow_line(ctx, tf)
    if p["exit"] == "XP":
        kw["plan"] = legs_plan(ctx, tf, buy, sell)
    return C.exec_of(ctx, v, buy, sell, **kw)


def describe(v) -> str:
    return f"STUB {v.family} row {v.id.split('|', 2)[2]} (seeded events; not a rule)"


def warm(ctx, variants) -> None:
    for v in variants:
        ctx.atr(v.tf, 14)


def _module(key: str) -> SimpleNamespace:
    return SimpleNamespace(variants=lambda symbol: _rows(symbol, key), build=build, describe=describe, warm=warm,
                           __file__=__file__)


MODULES = {k: _module(k) for k in D.MODULE_KEYS}

# the stubs' count table in the driver's format: (module, family, status, gold, BTC, where) and the claim rows
TABLE = (("st", "ST", "eligible", 5, 5, "stub"), ("st", "ST", "sensitivity", 1, 1, "stub"),
         ("ppst", "PPST", "eligible", 2, 2, "stub"), ("rmi", "RMI", "eligible", 1, 1, "stub"),
         ("ps", "PS", "eligible", 1, 1, "stub"), ("pmax", "PMAX", "eligible", 1, 1, "stub"),
         ("smb", "SMB", "eligible", 1, 1, "stub"), ("smb", "SMB", "sensitivity", 1, 1, "stub"),
         ("vst", "VST", "VST information", 1, 1, "stub"), ("vst", "VST", "not eligible", 1, 1, "stub"),
         ("at", "AT", "eligible", 1, 1, "stub"), ("combo", "COMBO", "eligible", 1, 1, "stub"),
         ("combo", "COMBO", "not eligible", 1, 1, "stub"))
CLAIM_TABLE = (("st", "ST", "claim-market information", 2, "stub"),)
COUNTS = D.counts_of(TABLE, CLAIM_TABLE, claim_symbols=(FX,))
N_SYMBOL = sum(r[3] for r in TABLE)                    # the rows of one symbol (gold and BTC alike)
N_ROWS = 2 * N_SYMBOL + 2                              # gold, BTC and EURUSDm's two claim rows
