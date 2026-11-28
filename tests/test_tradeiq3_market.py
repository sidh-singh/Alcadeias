"""
Study 4's harness shim (``backtesting/research/tradeiq3_market.py``; PREREG 2, 3.1, 3.3, 3.4, 3.6, 4.1, 4.3, 4.4, 4.6,
4.7, 7.7).

(a) The tables: the markets, their contracts, data starts and ends and hard floors (2.1, 3.3); every window per symbol
    (3.1); the run and exam windows (3.4); the costs (4.3); the minimum trades (7.3).
(b) The guard (3.3, 3.6), with both study folders in tmp_path: the two freezes and their hashes (missing, mismatched,
    both), abandonment (its hash and its named DEVIATIONS.md entry), the open span before both freezes, the hard floors
    always, no transfer market and no load at or after 2026-11-13 before both freezes. Every guarded entry point of
    4.1 refuses e0, e1, e2, the forward windows and the other sealed windows while either FINALISTS.md is missing or
    mismatched, and opens once both match; the scorers refuse a sealed run once a freeze breaks; run and select stop
    at the freeze. This study's own ABANDONED.md shuts it whether or not it is valid; the one written rule for reading
    an ABANDONED.md (the first Entry line, its label beginning a DEVIATIONS.md heading or item whole). A freeze in the
    tmp folders opens a tmp store and never the repository's store or klines (refused before anything is read, with
    the default store moved to an empty folder). The shim's private execution helpers refuse sealed windows too.
(c) load3 and TMarket3 (2.1, 2.2): the store from the data start to the cut, a missing month, gold's and BTC's markets
    equal to study 2's TMarket2, the contracts of the claim and transfer markets, the bars.
(d) BTC's Binance klines (2.3), on synthetic kline folders: hours after 2026-11-26 get their klines' volume, a missing
    file raises, the last_day rule, Context3's refusal of a market without them, the check of 2.3.
(e) The equivalence test (4.1): run_exec3, scores3, metrics3, account_curve3, unit_curve3 and buy_and_hold3 reproduce
    study 2's run_exec, scores, metrics, account_curve, unit_curve and buy_and_hold trade for trade and score for score
    at x1.0, x1.5 and x2.0, for state, event, legs, lanes and order Execs (seeded random entries, not study rows), on
    synthetic markets inside [2021-01-01, 2024-01-01) and, once PREREG.md.sha256 exists, on the real gold and BTC bars
    of 2021-01-01..2024-01-01. The real-bar test runs only when asked for, through the lock for memory-heavy jobs
    (PREREG 3.6): ``zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_EQUIV=1 python3 -m pytest -q
    tests/test_tradeiq3_market.py -k real_bars``; without TRADEIQ3_REAL_EQUIV=1 it skips before the store is touched,
    and it reports pass or fail only. This is the one place where study 4's code calls study 2's scorers (the functions
    named test_equivalence* and _equiv*; tests/test_tradeiq3_static.py). run_variant3's rows equal scores3 of
    run_exec3 on each of its windows.
(f) The score columns of 4.4 and 4.6 on hand-made markets, the cost information of 4.3, the accounts of 4.7 and
    buy-and-hold of 7.7. The data rule's runs (3.7): a window's quarters and the runs its deficient quarters leave;
    scores_runs3 and buy_and_hold_runs3 of one run are scores3 and buy_and_hold3 exactly; two runs are scored on
    their marks placed end to end, equal bit for bit to one run over the same bars glued together.
(g) Context3 (4.1): allow goes to tradeiq3_filters.allow; run, volume, bars and atr.
Every other test runs on synthetic markets: no real bar is loaded, and nothing is scored on real data.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import types
import zipfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from backtesting.data import store
from backtesting.research import external as X
from backtesting.research import tradeiq_market as TM
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_market as T3

DAY, HOUR = 86400, 3600
s_of, utc = TM.s_of, TM.utc
GOLD, BTC = T3.GOLD, T3.BTC
T0 = s_of("2021-03-01")                       # a Monday, 00:00 UTC, inside the span open before both freezes
CUT = T3.PREFREEZE_END_S
REAL_PREREG_SHA = Path(__file__).resolve().parents[1] / "backtest_results" / "tradeiq_supertrend" / "PREREG.md.sha256"
REAL_EQUIV_ENV = "TRADEIQ3_REAL_EQUIV"        # the opt-in of the real-bar equivalence test (run through heavy.sh)


# ───────────────────────────── fixtures and helpers ─────────────────────────────

@pytest.fixture(autouse=True)
def folders(tmp_path, monkeypatch):
    """Both studies' folders as study 4's guard sees them: empty tmp folders (no FINALISTS.md: the seal is closed)."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(T3, "STUDY_DIR", s4)
    monkeypatch.setattr(T3, "ROUND2_DIR", r2)
    monkeypatch.delenv("ALCADEIAS_STORE_DIR", raising=False)
    return NS(s4=s4, r2=r2, tmp=tmp_path)


def freeze(d: Path, text: str = "# Finalists\n\nFinalists: 0\n") -> None:
    (d / "FINALISTS.md").write_text(text, encoding="utf-8")
    (d / "FINALISTS.md.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "  FINALISTS.md\n")


def freeze_both(f) -> None:
    freeze(f.s4)
    freeze(f.r2)


def break_freeze(d: Path) -> None:
    """FINALISTS.md edited after its hash was written."""
    (d / "FINALISTS.md").write_text("# edited after the freeze\n", encoding="utf-8")


def abandon(d: Path, label: str = "D27", entry: str = "- **D27. This study is abandoned.** Its reason.",
            good_hash: bool = True) -> None:
    text = f"# Abandoned\n\nEntry: {label}\n"
    (d / "ABANDONED.md").write_text(text, encoding="utf-8")
    h = hashlib.sha256(text.encode()).hexdigest() if good_hash else "0" * 64
    (d / "ABANDONED.md.sha256").write_text(h + "  ABANDONED.md\n")
    (d / "DEVIATIONS.md").write_text(f"# Deviations from the pre-registration\n\n{entry}\n", encoding="utf-8")


def m1_dict(o, h=None, l=None, c=None, sp=0.2, t=None, n=None, t0=T0, step=60):
    o = np.asarray(o, np.float64)
    k = len(o)
    c = o.copy() if c is None else np.asarray(c, np.float64)
    h = np.maximum(o, c) + 0.02 if h is None else np.asarray(h, np.float64)
    l = np.minimum(o, c) - 0.02 if l is None else np.asarray(l, np.float64)
    t = t0 + step * np.arange(k, dtype=np.int64) if t is None else np.asarray(t, np.int64)
    spa = np.full(k, float(sp)) if np.isscalar(sp) else np.asarray(sp, np.float64)
    nn = np.ones(k) if n is None else np.asarray(n, np.float64)
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": spa, "n": nn}


def market(o, symbol=GOLD, **kw) -> T3.TMarket3:
    end_s = kw.pop("end_s", None)
    return T3.TMarket3(symbol, m1_dict(o, **kw), end_s)


def rising(hours: int, step_up: float = 0.01, p: float = 100.0, **kw) -> T3.TMarket3:
    """M1 bars from T0, the price up ``step_up`` a minute."""
    return market(p + step_up * np.arange(hours * 60), **kw)


def gold_like(days=45, seed=5, start="2021-03-07"):
    """Gold's sessions: Sunday from 22:05 UTC, a daily break 20:57-22:02, Friday until 20:57, nothing on Saturday."""
    rng = np.random.default_rng(seed)
    t0 = s_of(start)
    t = t0 + 60 * np.arange(days * 1440, dtype=np.int64)
    minute = (t % DAY) // 60
    weekday = ((t // DAY) + 4) % 7                           # 0 = Sunday
    keep = ~((minute >= 20 * 60 + 57) & (minute < 22 * 60 + 2)) & (weekday != 6)
    keep &= ~((weekday == 0) & (minute < 22 * 60 + 5)) & ~((weekday == 5) & (minute >= 20 * 60 + 57))
    t = t[keep]
    n = len(t)
    c = 1800.0 + np.cumsum(rng.normal(0.0, 0.4, n))
    o = np.concatenate(([1800.0], c[:-1])) + rng.normal(0.0, 0.02, n)
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.2, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.2, n))
    sp = 0.16 + 0.1 * rng.random(n)
    return dict(t=t, o=o, h=h, l=l, c=c, spread_mean=sp, n=rng.integers(5, 60, n).astype(np.float64))


def btc_like(days=40, seed=7, start="2021-03-01"):
    rng = np.random.default_rng(seed)
    t = s_of(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    n = len(t)
    c = 50000.0 + np.cumsum(rng.normal(0.0, 30.0, n))
    o = np.concatenate(([50000.0], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 20.0, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 20.0, n))
    return dict(t=t, o=o, h=h, l=l, c=c, spread_mean=np.full(n, 10.0) + rng.random(n), n=np.ones(n))


def sparse(start, end, step=2 * HOUR, seed=3, p0=100.0):
    """One M1 bar every ``step`` seconds over [start, end): a quiet random walk (no flagged bar)."""
    t = np.arange(s_of(start), s_of(end), step, dtype=np.int64)
    rng = np.random.default_rng(seed)
    n = len(t)
    c = p0 * np.exp(np.cumsum(rng.normal(0.0, 0.001, n)))
    o = np.concatenate(([p0], c[:-1]))
    return {"t": t, "o": o, "h": np.maximum(o, c) * 1.0005, "l": np.minimum(o, c) * 0.9995, "c": c,
            "spread_mean": np.full(n, 0.01 * p0 / 100.0), "n": np.ones(n)}


def write_store(root: Path, symbol: str, m1) -> None:
    """A store folder per month, as backtesting.data.store builds them (m1.npz and meta.json)."""
    t = np.asarray(m1["t"], np.int64)
    when = pd.to_datetime(t, unit="s")
    key = np.asarray(when.year * 100 + when.month)
    for k in np.unique(key):
        sel = key == k
        y, mo = divmod(int(k), 100)
        d = Path(root) / symbol / f"{y:04d}_{mo:02d}"
        d.mkdir(parents=True, exist_ok=True)
        np.savez(d / "m1.npz", t=t[sel], o=m1["o"][sel], h=m1["h"][sel], l=m1["l"][sel], c=m1["c"][sel],
                 ask_c=m1["c"][sel] + m1["spread_mean"][sel], spread_mean=m1["spread_mean"][sel],
                 spread_max=m1["spread_mean"][sel], n=np.asarray(m1["n"][sel], np.int64))
        (d / "meta.json").write_text(json.dumps({"first": str(utc(t[sel][0])), "last": str(utc(t[sel][-1]))}))


def kline_zip(path: Path, hours, vol, close) -> None:
    """One Binance 1h kline zip: open time (ms), OHLC, volume, close time, quote volume, trades, ..."""
    rows = [f"{int(h) * 1000},{c:.6f},{c + 1:.6f},{c - 1:.6f},{c:.6f},{v:.8f},{int(h) * 1000 + 3_599_999},"
            f"{v * c:.8f},{max(int(v), 1)},0,0,0" for h, v, c in zip(hours, vol, close)]
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(path.name.replace(".zip", ".csv"), "\n".join(rows))


def monthly_zip(root: Path, y: int, m: int) -> Path:
    return Path(root) / "spot" / "monthly" / TM.BINANCE_PATH / f"BTCUSDT-1h-{y:04d}-{m:02d}.zip"


def daily_zip(root: Path, day: str) -> Path:
    return Path(root) / "spot" / "daily" / TM.BINANCE_PATH / f"BTCUSDT-1h-{day}.zip"


def write_klines(root: Path, mk: T3.TMarket3, daily_from: str, skip=()) -> np.ndarray:
    """Klines for every hour of ``mk``'s 1H bars (close = our 1H close, volume = 1 + the hour's number), monthly before
    the month of ``daily_from``, daily from it; hours in ``skip`` get no kline. Returns the volume per 1H bar."""
    b = mk.tbars("1H")
    vol = 1.0 + (b.t - b.t[0]) / HOUR
    keep = ~np.isin(b.t, np.asarray(skip, np.int64))
    cut = s_of(daily_from[:7] + "-01")
    when = pd.to_datetime(b.t, unit="s")
    for y, m in sorted(set(zip(when.year, when.month))):
        sel = keep & (when.year == y) & (when.month == m)
        if s_of(f"{y:04d}-{m:02d}-01") < cut:
            kline_zip(monthly_zip(root, y, m), b.t[sel], vol[sel], b.c[sel])
        else:
            for day in sorted(set(when[sel].strftime("%Y-%m-%d"))):
                ds = sel & (when.strftime("%Y-%m-%d") == day)
                kline_zip(daily_zip(root, day), b.t[ds], vol[ds], b.c[ds])
    return np.where(keep, vol, 0.0)


def ones_exec(mk, tf="1H"):
    """A placeholder state (always long, no stop): not a rule of the study."""
    return M.state_exec(tf, np.ones(len(mk.tbars(tf)), np.int64))


def _arr_eq(a, b) -> bool:
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return False
    if a.dtype.kind == "f" and b.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    if a.dtype.kind == "O" or b.dtype.kind == "O":
        return all(_eq(x, y) for x, y in zip(a.ravel().tolist(), b.ravel().tolist()))
    return bool(np.array_equal(a, b))


def _eq(a, b) -> bool:
    """Exact equality of score values: floats bit for bit (NaN equals NaN), containers element by element."""
    if isinstance(a, pd.DataFrame) or isinstance(b, pd.DataFrame):
        return isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame) and a.equals(b)
    if isinstance(a, dict) or isinstance(b, dict):
        return isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b) and all(_eq(a[k], b[k]) for k in b)
    if isinstance(a, (list, tuple, np.ndarray)) or isinstance(b, (list, tuple, np.ndarray)):
        return _arr_eq(a, b)
    if isinstance(a, (float, np.floating)) or isinstance(b, (float, np.floating)):
        try:
            fa, fb = float(a), float(b)
        except (TypeError, ValueError):
            return False
        return fa == fb or (math.isnan(fa) and math.isnan(fb))
    return a == b


def same_values(d3, d2) -> bool:
    """Every key of study 2's dict, with the same value in study 4's."""
    return all(k in d3 and _eq(d3[k], d2[k]) for k in d2)


def same_run(r3, r2) -> str:
    """'' when the two runs agree trade for trade, mark for mark and count for count; else the field that differs."""
    cols = list(r2.trades.columns)
    if not set(cols) <= set(r3.trades.columns) or not r3.trades[cols].equals(r2.trades):
        return "trades"
    for f in ("symbol", "tf", "start", "end", "a_s", "z_s", "ia", "iz", "cost", "stopped", "net", "max_dd",
              "n_decisions", "kind", "counts", "label", "single"):
        if not _eq(getattr(r3, f), getattr(r2, f)):
            return f
    for f in ("ec", "ew", "pos"):
        if not _arr_eq(getattr(r3, f), getattr(r2, f)):
            return f
    if len(r3.legs) != len(r2.legs):
        return "legs"
    keys = ("dir", "eix", "epx", "xix", "xpx", "why", "risk")
    for (w3, p3), (w2, p2) in zip(r3.legs, r2.legs):
        if w3 != w2 or not all(_arr_eq(getattr(p3, k), getattr(p2, k)) for k in keys):
            return "legs"
    return ""


def random_execs(mk, tf: str, seed: int, tf2: str):
    """Seeded random Execs of every kind (placeholders, not study rows): STATE without overlays (study 1's run),
    STATE with overlays, EVENTS with exits and tightenings, LEGS, LANES and stop ORDERS."""
    b = mk.tbars(tf)
    n = len(b)
    atr = T3.atr14_of(mk, tf)
    good = np.isfinite(atr) & (atr > 0)
    ok = np.flatnonzero(good)
    rng = np.random.default_rng(seed)
    flips = np.cumsum(rng.random(n) < 0.08)
    st = np.where(flips % 3 == 0, 1, np.where(flips % 3 == 1, -1, 0))
    st[~good] = 0
    stop = 2.0 * atr
    be = np.sort(rng.choice(ok, size=max(len(ok) // 12, 4), replace=False))
    side = rng.choice(np.array([-1, 1]), size=len(be))
    xl, xs = np.zeros(n, bool), np.zeros(n, bool)
    xl[be[side == -1]] = True                                  # the opposite event exits
    xs[be[side == 1]] = True
    tl, ts = np.full(n, np.nan), np.full(n, np.nan)
    tight = rng.random(n) < 0.05
    tl[tight] = b.c[tight] - 1.2 * atr[tight]
    ts[tight] = b.c[tight] + 1.2 * atr[tight]
    E = M.entries(be, side, stop_dist=2.0 * atr[be])
    EL = M.entries(be, side, stop_dist=2.0 * atr[be], target_r=2.0)
    bo = np.sort(rng.choice(ok, size=max(len(ok) // 20, 4), replace=False))
    O = M.orders(bo, b.tc[bo] + 4 * HOUR, buy=b.c[bo] + 0.5 * atr[bo], sell=b.c[bo] - 0.5 * atr[bo],
                 stop_dist=2.0 * atr[bo])
    b2 = mk.tbars(tf2)
    a2 = T3.atr14_of(mk, tf2)
    g2 = np.isfinite(a2) & (a2 > 0)
    st2 = np.where(np.cumsum(rng.random(len(b2)) < 0.2) % 2 == 0, 1, -1)
    st2[~g2] = 0
    return {
        "state": M.state_exec(tf, st, stop),
        "state+": M.state_exec(tf, st, stop, target_r=2.5, exit_long=xl, exit_short=xs),
        "events": M.event_exec(tf, entries=E, exit_long=xl, exit_short=xs, tighten_long=tl, tighten_short=ts),
        "legs": M.event_exec(tf, entries=EL, legs=(M.Leg(0.5), M.Leg(0.5, no_target=True)), exit_long=xl,
                             exit_short=xs),
        "lanes": M.lanes_exec([M.event_exec(tf, entries=E, exit_long=xl, exit_short=xs),
                               M.state_exec(tf2, st2, 2.0 * a2)]),
        "orders": M.event_exec(tf, orders=O),
    }


# ───────────────────────────── (a) the tables ─────────────────────────────

def test_a_markets_contracts_starts_ends_and_floors_are_the_plans():
    assert T3.SYMBOLS == (GOLD, BTC)
    assert T3.CLAIM_SYMBOLS == ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")
    assert T3.TRANSFER_SYMBOLS == ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm", "US30m")
    want = {"EURUSDm": (100000.0, 5), "GBPUSDm": (100000.0, 5), "USDJPYm": (100000.0, 3), "USTECm": (1.0, 2),
            "XAGUSDm": (5000.0, 3), "AUDUSDm": (100000.0, 5), "NZDUSDm": (100000.0, 5), "USDCADm": (100000.0, 5),
            "USDCHFm": (100000.0, 5), "US30m": (1.0, 2)}
    for sym, (size, digits) in want.items():
        c = T3.CONTRACTS[sym]
        assert (c.contract_size, c.digits, c.around_the_clock) == (size, digits, False), sym
    from backtesting.config import SYMBOLS as SPECS
    for sym in (GOLD, BTC):                                   # the engine's config
        assert (T3.CONTRACTS[sym].contract_size, T3.CONTRACTS[sym].digits) == (SPECS[sym].contract_size,
                                                                                 SPECS[sym].digits)
    assert T3.CONTRACTS[BTC].around_the_clock and not T3.CONTRACTS[GOLD].around_the_clock
    assert (T3.CONTRACTS["USDJPYm"].quote, T3.CONTRACTS["USDCADm"].quote, T3.CONTRACTS["USDCHFm"].quote) == \
        ("JPY", "CAD", "CHF")
    assert T3.DATA_START[GOLD] == "2016-01-01" and T3.DATA_START[BTC] == "2018-01-01"
    assert {T3.DATA_START[s] for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm",
                                       "USDCHFm")} == {"2017-11-01"}
    assert T3.DATA_START["USTECm"] == T3.DATA_START["US30m"] == "2020-06-01"
    assert (T3.DATA_END[GOLD], T3.DATA_END[BTC], T3.DATA_END["EURUSDm"], T3.DATA_END["GBPUSDm"],
            T3.DATA_END["USTECm"], T3.DATA_END["US30m"]) == ("2026-11-26", "2026-11-27", "2026-11-16", "2026-11-16",
                                                            "2026-11-13 21:55", "2026-11-13 21:54")
    assert all(s_of(T3.DATA_END[s]) > CUT for s in T3.ALL_SYMBOLS)            # every data end lies past the cut
    assert T3.HARD_FLOOR[GOLD] == "2016-04-01" and T3.HARD_FLOOR[BTC] == "2018-04-01"
    assert {T3.HARD_FLOOR[s] for s in ("EURUSDm", "GBPUSDm", "USDJPYm", "XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm",
                                       "USDCHFm")} == {"2018-02-01"}
    assert T3.HARD_FLOOR["USTECm"] == T3.HARD_FLOOR["US30m"] == "2020-09-01"
    assert set(T3.CONTRACTS) == set(T3.ALL_SYMBOLS) == set(T3.DATA_START) == set(T3.DATA_END) == set(T3.HARD_FLOOR) \
        == set(T3.FLAG_SHARE)
    assert T3.FLAG_SHARE[BTC] == 0.10 and T3.FLAG_SHARE[GOLD] == T3.FLAG_SHARE["XAGUSDm"] == T3.FLAG_SHARE["US30m"] \
        == 0.06 and T3.FLAG_SHARE["USDCHFm"] == 0.03
    assert T3.COSTS == (1.0, 1.5, 2.0) and T3.GROSS_COST == 0.0
    assert T3.MIN_TRADES == {"1H": 30, "4H": 30, "1D": 15} and T3.MIN_TRADES_D == {"1H": 15, "4H": 15, "1D": 8}
    assert T3.TFS == ("1H", "4H", "1D") and T3.OPEN_START == "2021-01-01" and T3.PREFREEZE_END == "2026-11-13"
    assert T3.STUDY_DIR.name == "study4"                                  # the fixture's folder (injectable)
    assert [T3.suffix(c) for c in (1.0, 1.5, 2.0, 0.0)] == ["", "_x15", "_x2", "_x0"]


PLAN_WINDOWS = {   # PREREG 3.1, row by row: (gold, BTC), "-" where the symbol has none; None = the data end
    "d": (("2021-01-01", "2024-01-01"), ("2021-01-01", "2024-01-01")),
    "v": (("2024-01-01", "2026-11-13"), ("2024-01-01", "2026-11-13")),
    "dv": (("2021-01-01", "2026-11-13"), ("2021-01-01", "2026-11-13")),
    "cw": (("2021-01-01", "2026-11-01"), ("2021-01-01", "2026-11-01")),
    "cw-a": (("2021-01-01", "2024-01-01"), ("2021-01-01", "2024-01-01")),
    "cw-b": (("2024-01-01", "2026-11-01"), ("2024-01-01", "2026-11-01")),
    "e1": (("2018-11-13", "2021-01-01"), ("2018-11-13", "2021-01-01")),
    "e2": (("2017-01-01", "2018-11-13"), "-"),
    "e0": (("2016-04-01", "2017-01-01"), ("2018-04-01", "2018-11-13")),
    "fwd": (("2026-11-13", None), ("2026-11-13", None)),
    "fwd-1": (("2026-11-13", "2027-02-13"), ("2026-11-13", "2027-02-13")),
    "fwd-2": (("2026-11-13", "2027-05-13"), ("2026-11-13", "2027-05-13")),
    "full": (("2017-01-01", None), ("2018-11-13", None)),
    "8y": (("2018-11-13", "2026-11-13"), ("2018-11-13", "2026-11-13")),
    "5y": (("2021-11-13", "2026-11-13"), ("2021-11-13", "2026-11-13")),
    "new": (("2018-11-13", "2021-01-01"), ("2018-11-13", "2021-01-01")),
    "1y": (("2025-11-13", "2026-11-13"), ("2025-11-13", "2026-11-13")),
    "tr": ("-", "-"),
}


def test_a_windows_are_the_plans_per_symbol():
    assert list(T3.WINDOWS) == list(PLAN_WINDOWS)
    for name, spans in PLAN_WINDOWS.items():
        for sym, span in zip((GOLD, BTC), spans):
            if span == "-":
                with pytest.raises(ValueError):
                    T3.window_span3(name, sym)
                continue
            a, z = span
            assert T3.window_span3(name, sym) == (a, T3.DATA_END[sym] if z is None else z), (name, sym)
    for sym in T3.CLAIM_SYMBOLS:                               # cw and its halves on the four claim markets (6.11)
        for name in T3.CLAIM_WINDOWS:
            assert T3.window_span3(name, sym) == T3.window_span3(name, GOLD)
        for name in ("d", "v", "dv", "e2", "e0", "fwd", "full", "8y", "5y", "new", "1y", "tr"):
            with pytest.raises(ValueError):
                T3.window_span3(name, sym)
    for sym in ("EURUSDm", "GBPUSDm", "USDJPYm"):              # and e1, after both freezes, as information
        assert T3.window_span3("e1", sym) == ("2018-11-13", "2021-01-01")
    with pytest.raises(ValueError):
        T3.window_span3("e1", "USTECm")                         # its hard floor is 2020-09-01
    for sym in T3.TRANSFER_SYMBOLS:                            # tr only (7.10)
        assert T3.window_span3("tr", sym) == ("2021-01-01", "2026-11-13")
        assert [w for w in T3.WINDOWS if sym in T3.WINDOWS[w]] == ["tr"]
    for bad in (("dev", GOLD), ("d", "XAUUSD"), ("e2", BTC)):
        with pytest.raises(ValueError):
            T3.window_span3(*bad)


def test_a_the_run_windows_lie_inside_the_open_span_and_every_other_sealed_window_outside():
    assert T3.RUN_WINDOWS == ("d", "v", "dv", "cw", "cw-a", "cw-b")
    assert T3.EXAM_WINDOWS == ("e1", "e2", "e0", "fwd") and T3.RESCORE_WINDOWS == ("fwd-1", "fwd-2")
    inside = lambda a, z: s_of(a) >= T3.OPEN_START_S and s_of(z) <= CUT
    for w in T3.RUN_WINDOWS + ("5y", "1y"):                    # 5y and 1y lie inside too (3.3), scored after the exam
        assert all(inside(*T3.window_span3(w, s)) for s in T3.WINDOWS[w]), w
    for w in T3.EXAM_WINDOWS + T3.RESCORE_WINDOWS + ("full", "8y", "new"):
        assert not any(inside(*T3.window_span3(w, s)) for s in T3.WINDOWS[w]), w
    assert set(T3.ACCOUNT_WINDOWS) == {"full", "e1", "e2", "e0", "fwd", "fwd-1", "fwd-2", "8y", "5y", "new", "1y"}
    assert {w for w, s in T3.SAMPLE_OF.items() if s == "in"} == {"d", "v", "dv", "cw", "5y", "1y"}
    assert {w for w, s in T3.SAMPLE_OF.items() if s == "mixed"} == {"full", "8y"}
    for sym in (GOLD, BTC):                                    # every window starts at or after the hard floor
        for w in T3.WINDOWS:
            if sym in T3.WINDOWS[w]:
                assert s_of(T3.window_span3(w, sym)[0]) >= s_of(T3.HARD_FLOOR[sym]), (w, sym)


# ───────────────────────────── (b) the guard ─────────────────────────────

def test_b_both_freezes_open_the_seal_and_each_hash_must_match(folders):
    s4, r2 = folders.s4, folders.r2
    assert issubclass(T3.SealedError, M.HoldOutError) and issubclass(T3.SealedError, TM.HoldOutError)
    assert not T3.frozen() and not T3.both_frozen()
    freeze(s4)
    assert T3.frozen() and not T3.round2_frozen() and not T3.both_frozen()          # round 2 missing
    freeze(r2)
    assert T3.both_frozen() and T3.guard_state()["both_frozen"]
    break_freeze(s4)
    assert not T3.frozen() and not T3.both_frozen()                                 # study 4 mismatched
    freeze(s4)
    (r2 / "FINALISTS.md.sha256").write_text("0" * 64 + "  FINALISTS.md\n")
    assert not T3.round2_frozen() and not T3.both_frozen()                          # round 2 mismatched
    (r2 / "FINALISTS.md.sha256").unlink()
    assert not T3.both_frozen()                                                     # round 2's hash missing
    freeze(r2)
    (s4 / "FINALISTS.md").unlink()
    assert not T3.both_frozen()                                                     # study 4 missing
    (r2 / "FINALISTS.md.sha256").write_text("")
    assert not T3.round2_frozen()                                                   # an empty hash file


def test_b_abandonment_needs_its_hash_and_its_named_entry(folders):
    s4, r2 = folders.s4, folders.r2
    freeze(s4)
    abandon(r2)
    assert T3.abandoned(r2) and T3.abandoned_entry(r2) == "D27" and T3.both_frozen()   # its own freeze suffices
    abandon(r2, good_hash=False)
    assert not T3.abandoned(r2) and not T3.both_frozen()
    abandon(r2, label="D28")                                                         # names an entry that is not there
    assert not T3.abandoned(r2) and not T3.both_frozen()
    abandon(r2, label="D2")                                                          # a label is matched whole
    assert not T3.abandoned(r2)
    for entry in ("## D27 Round 2 abandoned", "D27. Round 2 abandoned", "  * D27: the reason"):
        abandon(r2, entry=entry)
        assert T3.abandoned(r2), entry
    (r2 / "DEVIATIONS.md").unlink()
    assert not T3.abandoned(r2)
    abandon(r2)
    (r2 / "ABANDONED.md").unlink()                    # resumed by a logged entry: the joint rule applies again
    assert not T3.both_frozen()
    freeze(r2)
    assert T3.both_frozen()
    abandon(s4)                                       # this study abandoned: its own sealed windows never open to it
    assert T3.abandoned(s4) and not T3.both_frozen()
    with pytest.raises(T3.SealedError, match="abandoned"):
        T3.require_both_frozen("the exam")


def test_b_the_score_guard_the_open_span_the_floors_and_the_transfer_markets(folders):
    g = T3.score_guard
    for sym in (GOLD, BTC) + T3.CLAIM_SYMBOLS:
        g(sym, "2021-01-01", "2026-11-13", "dv")                               # inside the open span
    for sym, a, z in ((GOLD, "2020-12-31 23:59", "2022-01-01"), (BTC, "2021-01-01", "2026-11-13 00:01"),
                      (GOLD, "2018-11-13", "2021-01-01"), (BTC, "2026-11-13", "2026-11-27"),
                      ("EURUSDm", "2018-11-13", "2021-01-01"), ("XAGUSDm", "2021-01-01", "2026-11-13"),
                      ("US30m", "2022-01-01", "2023-01-01")):
        with pytest.raises(T3.SealedError):
            g(sym, a, z, f"{sym} {a}")
    with pytest.raises(T3.SealedError, match="hard floor"):
        g(GOLD, "2016-03-31", "2016-05-01", "before the floor")
    with pytest.raises(ValueError):
        g(GOLD, "2022-01-01", "2022-01-01", "empty")
    with pytest.raises(ValueError):
        g("XAUUSD", "2022-01-01", "2022-02-01", "unknown")
    freeze_both(folders)
    g(GOLD, "2016-04-01", "2017-01-01", "e0, frozen")
    g(BTC, "2026-11-13", "2027-05-13", "fwd-2, frozen")
    g("XAGUSDm", "2021-01-01", "2026-11-13", "tr, frozen")
    for sym in T3.ALL_SYMBOLS:                                                 # the floors hold frozen or not
        floor = s_of(T3.HARD_FLOOR[sym])
        g(sym, floor, floor + DAY, f"{sym} at its floor")
        with pytest.raises(T3.SealedError, match="hard floor"):
            g(sym, floor - 60, floor + DAY, f"{sym} a minute before its floor")


def test_b_the_load_guard_and_the_selection_guard(folders):
    T3.load_guard(GOLD, CUT, "to the cut")
    with pytest.raises(T3.SealedError):
        T3.load_guard(GOLD, CUT + 1, "one second past the cut")
    with pytest.raises(T3.SealedError, match="transfer"):
        T3.load_guard("AUDUSDm", "2022-01-01", "a transfer market")
    T3.selection_guard("run")
    (folders.s4 / "FINALISTS.md").write_text("draft without its hash\n")          # exists: run and select refuse
    for what in ("run", "select"):
        with pytest.raises(T3.SealedError, match="FINALISTS.md"):
            T3.selection_guard(what)
    freeze(folders.s4)
    freeze(folders.r2)
    T3.load_guard(GOLD, "2027-05-13", "after both freezes")
    T3.load_guard("AUDUSDm", "2026-11-13", "a transfer market after both freezes")
    T3.require_both_frozen("the exam")


SEALED = [(GOLD, w) for w in ("e0", "e1", "e2", "fwd", "fwd-1", "fwd-2", "full", "8y", "new")] + \
         [(BTC, w) for w in ("e0", "e1", "fwd", "fwd-1", "fwd-2", "full", "8y", "new")]


@pytest.mark.parametrize("symbol,window", SEALED)
def test_b_every_entry_point_refuses_each_sealed_window_until_both_freezes(symbol, window, folders):
    a, z = T3.window_span3(window, symbol)
    start = T3.DATA_START[symbol]
    mk = T3.TMarket3(symbol, sparse(start, T3.PREFREEZE_END), CUT)            # all a market may hold before
    ex = ones_exec(mk)
    v = T3.Variant(f"{symbol}|1H|TEST|T", symbol, "1H", "TEST", "TEST")
    ctx = T3.Context3(mk)
    calls = {"run_exec3": lambda m, c: T3.run_exec3(m, ones_exec(m), a, z),
             "buy_and_hold3": lambda m, c: T3.buy_and_hold3(m, a, z),
             "spread_diagnostic3": lambda m, c: T3.spread_diagnostic3(m, a, z),
             "Context3.run": lambda m, c: c.run(ones_exec(m), window),
             "run_variant3": lambda m, c: T3.run_variant3(c, v, ones_exec(m), windows=(window,), costs=(1.0, 2.0)),
             "run_runs3": lambda m, c: T3.run_runs3(m, ones_exec(m), [(a, z)]),
             "buy_and_hold_runs3": lambda m, c: T3.buy_and_hold_runs3(m, [(a, z)])}
    for name, call in calls.items():
        with pytest.raises(T3.SealedError):
            call(mk, ctx)
    freeze(folders.s4)                                                        # one freeze is not enough
    for name, call in calls.items():
        with pytest.raises(T3.SealedError):
            call(mk, ctx)
    freeze(folders.r2)
    long = T3.TMarket3(symbol, sparse(start, "2027-06-01"))                    # both frozen: data past the cut
    lctx = T3.Context3(long)
    out = {name: call(long, lctx) for name, call in calls.items()}
    r = out["run_exec3"]
    assert r.a_s == s_of(a) and r.z_s == s_of(z) and len(r.trades) == 1
    assert out["Context3.run"].net == r.net and out["run_variant3"].rows[0]["net"] == r.net
    r2 = T3.run_exec3(long, ones_exec(long), a, z, 2.0)
    scorers = {"metrics3": lambda: T3.metrics3(r), "scores3": lambda: T3.scores3(r2, x1=r),
               "account_curve3": lambda: T3.account_curve3(r), "unit_curve3": lambda: T3.unit_curve3(r),
               "weekly_pnl3": lambda: T3.weekly_pnl3(r), "quarter_pnl3": lambda: T3.quarter_pnl3(r),
               "fixed_x2_trades": lambda: T3.fixed_x2_trades(r), "x2_same": lambda: T3.x2_same(r, r2),
               "scores_runs3": lambda: T3.scores_runs3([r]), "scores_runs3 x2": lambda: T3.scores_runs3([r2], [r])}
    for name, call in scorers.items():
        call()
    break_freeze(folders.r2)                                                  # a freeze breaks: everything refuses
    for name, call in list(scorers.items()) + [(n, (lambda c=c: c(long, lctx))) for n, c in calls.items()]:
        with pytest.raises(T3.SealedError):
            call()
    with pytest.raises(T3.SealedError):
        T3.Context3(long)
    with pytest.raises(T3.SealedError):
        long.tbars("4H")


def test_b_loads_past_the_cut_and_transfer_markets_wait_for_both_freezes(folders):
    m1 = sparse("2026-11-01", "2026-11-20")
    cut = m1["t"] < CUT
    with pytest.raises(T3.SealedError):
        T3.TMarket3(GOLD, m1)                                                 # M1 bars past the cut
    with pytest.raises(T3.SealedError):
        T3.TMarket3(GOLD, {k: v[cut] for k, v in m1.items()}, CUT + 60)       # an end past the cut
    T3.TMarket3(GOLD, {k: v[cut] for k, v in m1.items()}, CUT)
    for sym in T3.TRANSFER_SYMBOLS:
        with pytest.raises(T3.SealedError, match="transfer"):
            T3.TMarket3(sym, sparse("2022-01-01", "2022-02-01"))
    root = folders.tmp / "store"
    write_store(root, "USTECm", sparse("2020-06-01", "2026-11-13 21:55", step=6 * HOUR))
    write_store(root, "US30m", sparse("2020-06-01", "2026-11-13 21:54", step=6 * HOUR))
    mk = T3.load3("USTECm", store_dir=root)
    assert mk.end_s == CUT and int(mk.t[-1]) + 60 <= CUT and isinstance(mk, M.TMarket2)
    for end in ("2026-11-13 00:01", "2026-11-13 21:55", "2026-11-20"):
        with pytest.raises(T3.SealedError):
            T3.load3("USTECm", end=end, store_dir=root)
    with pytest.raises(T3.SealedError, match="transfer"):
        T3.load3("US30m", store_dir=root)
    freeze_both(folders)
    mk = T3.load3("USTECm", store_dir=root)                                   # to its data end
    assert mk.end_s == s_of("2026-11-13 21:55") and int(mk.t[-1]) < mk.end_s
    with pytest.raises(ValueError, match="data end"):
        T3.load3("USTECm", end="2026-11-20", store_dir=root)
    tr = T3.load3("US30m", end="2026-11-13", store_dir=root)
    assert tr.end_s == CUT and tr.k == 0.01 and tr.tick == 0.01
    T3.run_exec3(tr, ones_exec(tr), "2021-01-01", "2026-11-13")                # the transfer check's window
    late = T3.TMarket3(GOLD, m1)
    ex_late = ones_exec(late)
    T3.Context3(late).bars("1H")
    break_freeze(folders.s4)
    for call in (lambda: T3.Context3(late), lambda: late.tbars("1H"),
                 lambda: T3.run_exec3(late, ex_late, "2026-11-02", "2026-11-12")):
        with pytest.raises(T3.SealedError):
            call()
    with pytest.raises(T3.SealedError):
        T3.load3("US30m", end="2026-11-13", store_dir=root)
    with pytest.raises(T3.SealedError):
        T3.load3("USTECm", store_dir=root, end="2026-11-13 21:55")               # mismatched: past the cut refused
    assert T3.load3("USTECm", store_dir=root).end_s == CUT                     # and the default end is the cut again


def test_b_this_studys_own_abandoned_md_shuts_it_whether_or_not_it_is_valid(folders):
    """PREREG 3.3 / 3.6: while this study's own ABANDONED.md exists, valid or not, nothing sealed opens to it and run
    and select refuse (as round 2's guard does with its own); removing it (a logged entry) resumes the joint rule."""
    s4, r2 = folders.s4, folders.r2
    for how in ("valid", "bad hash", "missing entry"):
        if how == "valid":
            abandon(s4)
        elif how == "bad hash":
            abandon(s4, good_hash=False)
        else:
            abandon(s4, label="D99")
        assert T3.abandoning(s4) and T3.abandoned(s4) == (how == "valid"), how
        for what in ("run", "select"):
            with pytest.raises(T3.SealedError, match="ABANDONED.md"):
                T3.selection_guard(what)
        freeze_both(folders)
        assert not T3.both_frozen(), how
        for call in (lambda: T3.require_both_frozen("the exam"), lambda: T3.score_guard(GOLD, "2018-11-13",
                                                                                         "2021-01-01", "e1"),
                     lambda: T3.load_guard(GOLD, "2026-11-20", "past the cut")):
            with pytest.raises(T3.SealedError, match="ABANDONED.md"):
                call()
        (s4 / "FINALISTS.md").unlink()
        (s4 / "ABANDONED.md").unlink()
        T3.selection_guard("run")                                    # resumed: the joint rule applies again
        freeze(s4)
        assert T3.both_frozen()
        (s4 / "FINALISTS.md").unlink()
    assert T3.guard_state()["study4_abandoned_md"] is False


def test_b_the_one_written_rule_for_reading_an_abandoned_md(folders):
    """The first ``Entry: <label>`` line names the entry, whichever line of the file it is; the label must begin a
    heading or an item of DEVIATIONS.md whole. A label met inside a line, a longer label that starts with it, or a
    second Entry line do not count."""
    r2 = folders.r2
    dev = "# Deviations\n\n- **D27. Round 2 is abandoned.** Its reason.\n- D30: see D28 for the reason.\n"

    def write(abandoned_text: str) -> None:
        (r2 / "ABANDONED.md").write_text(abandoned_text, encoding="utf-8")
        (r2 / "ABANDONED.md.sha256").write_text(hashlib.sha256(abandoned_text.encode()).hexdigest() + "  x\n")
        (r2 / "DEVIATIONS.md").write_text(dev, encoding="utf-8")

    cases = {"# Abandoned\n\nWhy: below.\nEntry: D27\n": True,            # not the first line: still read
             "# Abandoned\n\nEntry: D2\n": False,                          # D27 begins with D2: not the whole label
             "# Abandoned\n\nEntry: D28\n": False,                         # named only inside an item's text
             "# Abandoned\n\nEntry: D99\nEntry: D27\n": False,             # the second Entry line is not read
             "# Abandoned\n\nEntry: D27\nEntry: D99\n": True,
             "# Abandoned\n\nentry: `D27`\n": True}
    for text, want in cases.items():
        write(text)
        assert T3.abandoned(r2) == want, text
    write("# Abandoned\n\nWhy: below.\nEntry: D27\n")
    assert T3.abandoned_entry(r2) == "D27"


def test_b_a_temporary_freeze_opens_a_temporary_store_and_never_the_repositorys(folders, monkeypatch):
    """PREREG 3.3 with the folders pointed at tmp: the repository's own store and kline folder open past 2026-11-13
    (and a transfer market at all) only on the repository's own freeze, refused before anything is read. The default
    store is moved to an empty folder here, so nothing real could be read even if the guard failed."""
    root = folders.tmp / "store"
    write_store(root, "USTECm", sparse("2020-06-01", "2026-11-13 21:55", step=6 * HOUR))
    empty = folders.tmp / "empty_store"
    empty.mkdir()
    monkeypatch.setenv("ALCADEIAS_STORE_DIR", str(empty))
    repo = Path(__file__).resolve().parents[1]
    assert T3.real_store(repo / "data" / "store") and T3.real_store(repo / "data" / ".." / "data" / "store")
    assert T3.real_store(empty) and not T3.real_store(root)                   # the folder the variable moves it to
    assert T3.real_klines(repo / "data" / "raw" / "binance") and not T3.real_klines(folders.tmp / "klines")
    results = repo / "backtest_results"
    assert T3.canonical_folders() == (results / "tradeiq_supertrend", results / "bot_filters_trend")
    assert T3.canonical_folders()[0] != T3.STUDY_DIR
    freeze_both(folders)
    assert T3.both_frozen() and T3.load3("USTECm", store_dir=root).end_s == s_of("2026-11-13 21:55")
    if not T3.canonical_both_frozen():                       # the repository's own folders, frozen or not, decide
        for call in (lambda: T3.load3("USTECm"), lambda: T3.load3(GOLD), lambda: T3.load3(GOLD, end="2026-11-20"),
                     lambda: T3.load3("XAGUSDm", end="2026-11-13"),
                     lambda: T3.load3(BTC, end="2026-11-20", store_dir=folders.tmp / "no_store")):
            with pytest.raises(T3.SealedError, match="repository's own"):
                call()
        mk = T3.TMarket3(BTC, btc_like(days=2, start="2026-12-01"))       # a tmp market past the cut, tmp freeze
        with pytest.raises(T3.SealedError, match="repository's own"):
            T3.set_klines3(mk)                                            # the real klines: refused
        with pytest.raises(FileNotFoundError):
            T3.set_klines3(mk, folders.tmp / "klines")                    # a tmp folder: let through (no file)
    with pytest.raises(FileNotFoundError):
        T3.load3(GOLD, end="2026-11-13")                     # to the cut the real store is open: (empty) store read
    monkeypatch.delenv("ALCADEIAS_STORE_DIR")
    write_store(root, "XAGUSDm", sparse("2021-01-04", "2021-02-01", step=6 * HOUR))
    tmp_spans = T3.spans3(root).set_index("symbol")
    assert tmp_spans.loc["XAGUSDm", "last_tick"] != ""                   # a tmp store after a tmp freeze: open
    monkeypatch.setenv("ALCADEIAS_STORE_DIR", str(root))
    if not T3.canonical_both_frozen():
        assert T3.spans3().set_index("symbol").loc["XAGUSDm", "last_tick"] == ""   # the default store: folder names


def test_b_the_lanes_helper_and_the_r14_wrapper_execute_no_sealed_window(folders):
    """PREREG 3.3: the shim's private execution helpers carry the guard themselves, not only run_exec3."""
    mk = T3.TMarket3(GOLD, sparse("2016-01-04", T3.PREFREEZE_END, step=HOUR), CUT)
    lanes = M.lanes_exec([ones_exec(mk), ones_exec(mk, "4H")])
    a, z = s_of("2018-11-13"), s_of("2021-01-01")                              # e1
    ia, iz = int(np.searchsorted(mk.t, a)), int(np.searchsorted(mk.t, z))
    with pytest.raises(T3.SealedError):
        T3._run_lanes(mk, lanes, a, z, ia, iz, 1.0)
    d_a, d_z = s_of("2021-01-01"), s_of("2024-01-01")
    r = T3.run_exec3(mk, lanes, d_a, d_z)
    with pytest.raises(ValueError, match="indices"):
        T3._run_lanes(mk, lanes, d_a, d_z, ia, iz, 1.0)                        # d's span, e1's M1 bars
    with pytest.raises(T3.SealedError):
        T3._with_r14(mk, replace(r, a_s=a, z_s=z), ("1H", "4H"))
    with pytest.raises(TypeError):
        T3._run_lanes(mk.costed(1.5), lanes, d_a, d_z, 0, 1, 1.0)
    freeze_both(folders)
    assert len(T3._run_lanes(mk, lanes, a, z, ia, iz, 1.0).trades) == 2


# ───────────────────────────── (c) load3 and TMarket3 ─────────────────────────────

def test_c_load3_reads_the_store_from_the_data_start_to_2026_11_13(folders):
    root = folders.tmp / "store"
    g = sparse("2016-01-03 23:00", "2026-11-26", step=6 * HOUR, p0=1100.0)
    write_store(root, GOLD, g)
    mk = T3.load3(GOLD, store_dir=root)
    assert isinstance(mk, T3.TMarket3) and isinstance(mk, M.TMarket2) and isinstance(mk, TM.TMarket)
    assert int(mk.t[0]) == s_of("2016-01-03 23:00") and mk.end_s == CUT and int(mk.t[-1]) + 60 <= CUT
    assert np.array_equal(mk.t, g["t"][g["t"] < CUT]) and mk.k == 1.0 and mk.tick == 0.001
    assert T3.data_start3(GOLD, root) == "2016-01-01" and mk.klines is None
    cut = T3.load3(GOLD, end="2024-01-01", store_dir=root)                      # a look-ahead check's cut (7.5)
    assert cut.end_s == s_of("2024-01-01") and np.array_equal(cut.t, mk.t[mk.t < s_of("2024-01-01")])
    freeze_both(folders)
    full = T3.load3(GOLD, store_dir=root)
    assert full.end_s == s_of("2026-11-26") and int(full.t[-1]) == int(g["t"][-1])
    import shutil
    shutil.rmtree(root / GOLD / "2019_05")
    with pytest.raises(FileNotFoundError, match="2019-05"):
        T3.load3(GOLD, store_dir=root)
    with pytest.raises(FileNotFoundError):
        T3.load3("EURUSDm", store_dir=root)


def test_c_gold_and_btc_markets_are_study_2s_tmarket2():
    for sym, m1 in ((GOLD, gold_like(days=12)), (BTC, btc_like(days=12))):
        m3, m2 = T3.TMarket3(sym, m1), M.TMarket2(sym, m1)
        for f in ("symbol", "k", "tick", "around_the_clock", "end_s", "cost"):
            assert getattr(m3, f) == getattr(m2, f), (sym, f)
        for f in ("t", "o", "h", "l", "c", "sp", "n"):
            assert np.array_equal(getattr(m3, f), getattr(m2, f)) and getattr(m3, f).dtype == getattr(m2, f).dtype
        for tf in T3.BAR_TFS:
            b3, b2 = m3.tbars(tf), m2.tbars(tf)
            for f in ("t", "tc", "i0", "i1", "ex", "o", "h", "l", "c", "vol", "spread", "n_m1", "complete"):
                assert _arr_eq(getattr(b3, f), getattr(b2, f)), (sym, tf, f)
        assert m3.costed(1.5).cost == 1.5 and m3.costed(1.0) is m3
        assert _arr_eq(T3.atr14_of(m3, "1H"), M.atr14(m2.tbars("1H")))


def test_c_the_claim_and_transfer_markets_take_their_contracts(folders):
    freeze_both(folders)
    for sym in T3.CLAIM_SYMBOLS + T3.TRANSFER_SYMBOLS:
        mk = T3.TMarket3(sym, sparse("2022-01-03", "2022-01-10"))
        c = T3.CONTRACTS[sym]
        assert mk.k == c.contract_size * 0.01 and mk.tick == 10.0 ** (-c.digits) and not mk.around_the_clock
    assert T3.TMarket3("USDJPYm", sparse("2022-01-03", "2022-01-10")).k == 1000.0
    assert T3.TMarket3("XAGUSDm", sparse("2022-01-03", "2022-01-10")).k == 50.0
    with pytest.raises(ValueError):
        T3.TMarket3("ETHUSDm", sparse("2022-01-03", "2022-01-10"))


def test_c_the_bars_are_1h_4h_1d_and_1w_only():
    mk = T3.TMarket3(GOLD, gold_like(days=15))
    for tf in ("M5", "M15", "2H"):
        with pytest.raises(ValueError, match="2.2"):
            mk.tbars(tf)
    with pytest.raises(ValueError):
        mk.costed(1.5).tbars("1H")
    w = mk.tbars("1W")
    assert len(w) >= 2 and np.all(np.diff(w.t) > 0)


# ───────────────────────────── (d) BTC's Binance klines ─────────────────────────────

def test_d_hours_after_2026_11_26_get_their_klines_volume_and_a_missing_file_raises(folders):
    freeze_both(folders)                                                       # a forward re-score's market
    mk = T3.TMarket3(BTC, btc_like(days=9, start="2026-11-24"))
    root = folders.tmp / "klines"
    vol = write_klines(root, mk, daily_from="2026-12-01")
    assert T3.kline_last_day(mk) == "2026-12-02"
    T3.set_klines3(mk, root)
    assert mk.klines == {"root": str(root), "last_day": "2026-12-02"}
    v, miss = T3.binance_volume3(mk, "1H")
    b = mk.tbars("1H")
    late = b.t >= s_of("2026-11-27")
    assert late.sum() > 100 and np.array_equal(v, vol) and np.all(v[late] > 0) and miss.sum() == 0
    ctx = T3.Context3(mk)
    assert np.array_equal(ctx.volume("1H"), vol) and np.array_equal(ctx.volume("1H", source="tick"), b.vol)
    v4, _ = T3.binance_volume3(mk, "4H")
    own = np.searchsorted(mk.tbars("4H").i0, b.i0, side="right") - 1
    assert np.allclose(v4, np.bincount(own, weights=vol, minlength=len(v4)), rtol=0, atol=1e-9)
    with pytest.raises(ValueError, match="before"):
        T3.set_klines3(T3.TMarket3(BTC, btc_like(days=9, start="2026-11-24")), root, last_day="2026-11-30")
    daily_zip(root, "2026-12-01").unlink()                                     # a missing file is not an outage
    with pytest.raises(FileNotFoundError):
        T3.set_klines3(T3.TMarket3(BTC, btc_like(days=9, start="2026-11-24")), root)
    break_freeze(folders.s4)                                                   # a freeze breaks: the klines refuse too
    for call in (lambda: T3.set_klines3(mk, root), lambda: T3.binance_volume3(mk, "1H"),
                 lambda: T3.binance_check3(mk), lambda: ctx.volume("4H")):
        with pytest.raises(T3.SealedError):
            call()


def test_d_load3_sets_btcs_klines_with_the_last_day_rule(folders):
    root, kroot = folders.tmp / "store", folders.tmp / "klines"
    m1 = btc_like(days=59, start="2018-01-01")
    write_store(root, BTC, m1)
    probe = T3.TMarket3(BTC, m1)
    skip = probe.tbars("1H").t[[5, 6, 7]]                                       # an outage of three hours
    vol = write_klines(kroot, probe, daily_from="2026-11-01", skip=skip)
    mk = T3.load3(BTC, end="2018-03-01", store_dir=root, binance_root=kroot)
    assert mk.klines["last_day"] == "2026-11-26" == T3.kline_last_day(mk)      # the files study 1 downloaded
    v, miss = T3.binance_volume3(mk, "1H")
    assert np.array_equal(v, vol) and miss.sum() == 3 and np.all(v[5:8] == 0.0)
    v1d, miss1d = T3.Context3(mk).volume("1D"), T3.Context3(mk).volume_missing("1D")
    assert v1d.sum() == pytest.approx(vol.sum()) and miss1d.sum() == 3
    monthly_zip(kroot, 2018, 2).unlink()
    with pytest.raises(FileNotFoundError):
        T3.load3(BTC, end="2018-03-01", store_dir=root, binance_root=kroot)


def test_d_kline_files3_names_the_files_a_markets_klines_came_from(folders):
    """PREREG 7.5's data identity: the kline files of the market's span under the root and last_day they were set
    with, each with its published sha256 (.CHECKSUM), else its size; no kline is read."""
    root, kroot = folders.tmp / "store", folders.tmp / "klines"
    m1 = btc_like(days=59, start="2018-01-01")
    write_store(root, BTC, m1)
    write_klines(kroot, T3.TMarket3(BTC, m1), daily_from="2026-11-01")
    mk = T3.load3(BTC, end="2018-02-15", store_dir=root, binance_root=kroot)
    jan = monthly_zip(kroot, 2018, 1)
    jan.with_name(jan.name + ".CHECKSUM").write_text("ABC123  " + jan.name + "\n", encoding="utf-8")
    files = T3.kline_files3(mk)
    assert [f for f, _ in files] == ["BTCUSDT-1h-2018-01.zip", "BTCUSDT-1h-2018-02.zip"]   # the span's files only
    assert files[0][1] == "abc123" and files[1][1] == f"size {monthly_zip(kroot, 2018, 2).stat().st_size}"
    with pytest.raises(ValueError, match="load3"):
        T3.kline_files3(T3.TMarket3(BTC, btc_like(days=3)))


def test_d_context3_refuses_btcs_binance_volume_without_load3s_klines():
    mk = T3.TMarket3(BTC, btc_like(days=5))
    ctx = T3.Context3(mk)
    with pytest.raises(ValueError, match="load3"):
        ctx.volume("1H")
    with pytest.raises(ValueError, match="load3"):
        ctx.volume_missing("4H")
    with pytest.raises(ValueError, match="load3"):
        T3.binance_volume3(mk, "1D")
    assert np.array_equal(ctx.volume("1H", source="tick"), mk.tbars("1H").vol)
    g = T3.Context3(T3.TMarket3(GOLD, gold_like(days=6)))
    assert np.array_equal(g.volume("4H"), g.bars("4H").vol)                       # gold: tick volume
    with pytest.raises(ValueError):
        T3.set_klines3(g.mk)                                                      # gold has no klines
    with pytest.raises(ValueError):
        T3.binance_volume3(T3.TMarket3(BTC, btc_like(days=3)), "M5")


def test_d_the_binance_check_fails_when_an_hour_after_the_cut_lacks_a_kline(folders):
    freeze_both(folders)
    mk = T3.TMarket3(BTC, btc_like(days=6, start="2026-11-24"))
    root = folders.tmp / "k1"
    write_klines(root, mk, daily_from="2026-11-01")
    T3.set_klines3(mk, root)
    chk = T3.binance_check3(mk)
    assert chk["passes"] and chk["corr_close"] > 0.999 and chk["best_lag_h"] == 0
    assert chk["hours_after_cut_without_kline"] == 0 and chk["exness_bars_without_kline"] == 0
    mk2 = T3.TMarket3(BTC, btc_like(days=6, start="2026-11-24"))
    root2 = folders.tmp / "k2"
    write_klines(root2, mk2, daily_from="2026-11-01", skip=mk2.tbars("1H").t[[40]])
    T3.set_klines3(mk2, root2)
    chk2 = T3.binance_check3(mk2)
    assert chk2["hours_after_cut_without_kline"] == 1 and not chk2["passes"]
    with pytest.raises(ValueError):
        T3.binance_check3(T3.TMarket3(BTC, btc_like(days=6, start="2026-11-24")))


# ───────────────────────────── (e) the equivalence test (4.1) ─────────────────────────────

def _equiv_check(mk, a_s, z_s, tf, tf2, seed):
    """Every entry point of 4.1 against study 2's function on [a_s, z_s), at each cost, for every Exec kind. Returns
    the labels of what differs (no value is printed)."""
    bad = []
    for kind, ex in random_execs(mk, tf, seed, tf2).items():
        for cost in T3.COSTS:
            r3 = T3.run_exec3(mk, ex, a_s, z_s, cost)
            r2 = M.run_exec(mk, ex, a_s, z_s, cost)
            why = same_run(r3, r2)
            label = f"{mk.symbol} {tf} {kind} x{cost:g}"
            if why:
                bad.append(f"{label}: run_exec3 against run_exec ({why})")
                continue
            if len(r2.trades) < 3:
                bad.append(f"{label}: too few trades to test")
            if not same_values(T3.scores3(r3), M.scores(r2)):
                bad.append(f"{label}: scores3 against scores")
            if not same_values(T3.metrics3(r3), M.metrics(r2)):
                bad.append(f"{label}: metrics3 against metrics")
            c3, s3 = T3.account_curve3(r3)
            c2, s2 = M.account_curve(r2)
            if not (c3.equals(c2) and same_values(s3, s2)):
                bad.append(f"{label}: account_curve3 against account_curve")
            if not T3.unit_curve3(r3).equals(M.unit_curve(r2)):
                bad.append(f"{label}: unit_curve3 against unit_curve")
    for cost in T3.COSTS:
        if not same_values(T3.buy_and_hold3(mk, a_s, z_s, cost), M.buy_and_hold(mk, a_s, z_s, cost)):
            bad.append(f"{mk.symbol} x{cost:g}: buy_and_hold3 against buy_and_hold")
    return bad


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_equivalence_synthetic_markets_inside_2021_2023(symbol):
    """Study 2's guard admits these windows (gold and BTC, 2021-01-01 to 2024-01-01); seeded random Execs."""
    if symbol == GOLD:
        mk = T3.TMarket3(GOLD, gold_like(days=45, seed=5, start="2021-03-07"))
    else:
        mk = T3.TMarket3(BTC, btc_like(days=40, seed=7, start="2021-03-01"))
    a_s, z_s = int(mk.t[0]) + 3 * DAY, int(mk.t[-1]) + 60
    assert s_of("2021-01-01") <= a_s and z_s <= s_of("2024-01-01")
    bad = _equiv_check(mk, a_s, z_s, "1H", "4H", seed=17)
    assert not bad, "; ".join(bad)
    ex = random_execs(mk, "1H", 17, "4H")["events"]                           # the comparison is sharp
    r15, r10 = T3.run_exec3(mk, ex, a_s, z_s, 1.5), M.run_exec(mk, ex, a_s, z_s, 1.0)
    assert same_run(r15, r10) and not same_values(T3.scores3(r15), M.scores(r10))


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_equivalence_real_bars_2021_2023(symbol):
    r"""PREREG 4.1 on the real bars of 2021-01-01..2024-01-01 only (the market is cut to that span), once the plan is
    frozen (PREREG.md.sha256). It loads real gold and BTC bars, so it runs only when asked for, through the agents'
    lock for memory-heavy jobs (PREREG 3.6), which admits one at a time:

        zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_EQUIV=1 \
            python3 -m pytest -q tests/test_tradeiq3_market.py -k real_bars

    Without TRADEIQ3_REAL_EQUIV=1 it skips before the store is touched. Execs are seeded random entries, not study
    rows, and the test reports pass or fail only."""
    if not REAL_PREREG_SHA.exists():
        pytest.skip("the plan is not frozen yet (PREREG.md.sha256): the real-bar equivalence waits")
    if os.environ.get(REAL_EQUIV_ENV) != "1":
        pytest.skip(f"real-bar equivalence: run it through heavy.sh with {REAL_EQUIV_ENV}=1 (PREREG 3.6)")
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ALCADEIAS_STORE_DIR", raising=False)
        months = set(store.available_months(symbol))
        if not all((y, m) in months for y in (2021, 2022, 2023) for m in range(1, 13)):
            pytest.skip(f"the tick store of {symbol} is not on this machine")
        try:
            full = T3.load3(symbol, end="2024-01-01")
        except FileNotFoundError:
            pytest.skip(f"the store or the Binance files of {symbol} are not on this machine")
    lo, hi = s_of("2021-01-01"), s_of("2024-01-01")
    sel = (full.t >= lo) & (full.t < hi)
    m1 = {"t": full.t[sel], "o": full.o[sel], "h": full.h[sel], "l": full.l[sel], "c": full.c[sel],
          "spread_mean": full.sp[sel], "n": full.n[sel]}
    del full
    bad = []
    try:
        mk = T3.TMarket3(symbol, m1, hi)
        for tf, tf2, seed in (("1H", "4H", 23), ("4H", "1D", 29)):
            bad += _equiv_check(mk, s_of("2021-02-01"), hi, tf, tf2, seed)
    except Exception as e:                       # noqa: BLE001 - pass or fail only (PREREG 11, item 9)
        pytest.fail(f"{symbol}: the real-bar equivalence raised {type(e).__name__}", pytrace=False)
    if bad:
        pytest.fail("; ".join(bad), pytrace=False)


def test_e_run_variant3_rows_are_scores3_of_run_exec3_on_each_window():
    mk = T3.TMarket3(BTC, sparse("2020-12-01", "2026-11-13", step=900, seed=11, p0=20000.0), CUT)
    ctx = T3.Context3(mk)
    b = ctx.bars("1H")
    atr = ctx.atr("1H")
    rng = np.random.default_rng(31)
    st = np.where(np.cumsum(rng.random(len(b)) < 0.03) % 2 == 0, 1, -1)
    st[~(np.isfinite(atr) & (atr > 0))] = 0
    ex = T3.state_exec("1H", st, 2.0 * atr)
    v = T3.Variant("BTCUSDm|1H|TEST|T|LS|F0|X0|S2", BTC, "1H", "TEST", "TEST", params={"stop": "S2"})
    res = T3.run_variant3(ctx, v, ex, keep_runs=True, keep_curves=True)
    assert [row["window"] for row in res.rows] == list(T3.RUN_WINDOWS)
    for row in res.rows:
        a, z = T3.window_span3(row["window"], BTC)
        assert (row["start"], row["end"], row["vid"]) == (a, z, v.id)
        r1 = T3.run_exec3(mk, ex, a, z, 1.0)
        for cost in T3.COSTS:
            r = T3.run_exec3(mk, ex, a, z, cost)
            want = T3.scores3(r, x1=r1 if cost == 2.0 else None)
            got = {k: row[k + T3.suffix(cost)] for k in want}
            assert _eq(got, want), (row["window"], cost)
        assert 0.0 <= row["x2_same_x2"] <= 1.0 and np.isnan(row["x2_same"]) and np.isnan(row["x2_same_x15"])
        assert row["trades"] > 10 and row["trades_x2"] > 10
    assert set(res.trades.window) == {"d", "v"} and set(res.trades.cost) == set(T3.COSTS)
    assert {"r14", "risk14"} <= set(res.trades.columns)
    assert {"pnl", "pnl_x15", "pnl_x2", "held", "held_x15", "held_x2"} <= set(res.quarters.columns)
    assert {"pnl", "pnl_x15", "pnl_x2"} <= set(res.weekly.columns) and len(res.curves) > 0
    slim = res.runs[("dv", 1.0)]
    assert isinstance(slim, T3.Run3) and slim.ec is None and slim.ex is None      # slim runs keep no Exec
    assert T3.account_curve3(slim)[1]["final"] == pytest.approx(X.ACCOUNT + res.rows[2]["net"])
    with pytest.raises(TypeError):
        T3.run_variant3(M.Context(mk), v, ex)
    with pytest.raises(ValueError):
        T3.run_variant3(ctx, T3.Variant("x", GOLD, "1H", "T", "T"), ex)
    with pytest.raises(T3.SealedError):
        T3.run_variant3(ctx, v, ex, windows=("e1",))


def test_e_the_guarded_entry_points_take_study_4s_markets_and_runs_only():
    m1 = gold_like(days=10)
    m2 = M.TMarket2(GOLD, m1)
    mk = T3.TMarket3(GOLD, m1)
    ex = ones_exec(mk)
    a, z = int(mk.t[0]) + DAY, int(mk.t[-1]) + 60
    for call in (lambda: T3.run_exec3(m2, ex, a, z), lambda: T3.run_exec3(mk.costed(1.5), ex, a, z),
                 lambda: T3.buy_and_hold3(m2, a, z), lambda: T3.Context3(m2), lambda: T3.run_exec3(mk, "x", a, z)):
        with pytest.raises(TypeError):
            call()
    r = T3.run_exec3(mk, ex, a, z)
    plain = T3.Run2(**{f: getattr(r, f) for f in T3.Run2.__dataclass_fields__})      # study 2's Run2, not a Run3
    for call in (T3.metrics3, T3.scores3, T3.account_curve3, T3.unit_curve3, T3.fixed_x2_trades):
        with pytest.raises(TypeError):
            call(plain)


# ───────────────────────────── (f) the score columns (4.4, 4.6) and the costs (4.3) ─────────────────────────────

def test_f_r14_is_r_for_s2_and_s0_rows_and_two_atr14_elsewhere():
    mk = rising(60)
    atr = T3.atr14_of(mk, "1H")
    bars = np.array([20, 30, 40])
    E = M.entries(bars, 1, stop_dist=[2.0 * atr[20], 3.0 * atr[30], np.nan], risk=[np.nan, np.nan, 2.0 * atr[40]],
                  exit_bar=bars + 4)
    r = T3.run_exec3(mk, M.event_exec("1H", entries=E), T0, int(mk.t[-1]) + 60)
    tr = r.trades
    assert len(tr) == 3 and np.array_equal(tr.risk14.to_numpy(), 2.0 * atr[bars])
    assert tr.r14[0] == pytest.approx(tr.r[0], rel=1e-12)                    # S2: the stop is 2 x ATR(14)
    assert tr.r14[2] == tr.r[2]                                                 # S0: its risk is 2 x ATR(14)
    assert tr.r14[1] == pytest.approx(1.5 * tr.r[1], rel=1e-12)               # a 3 x ATR stop: R14 in 2 x ATR(14)
    s = T3.scores3(r)
    years = (r.z_s - r.a_s) / DAY / 365.25
    assert s["years"] == years and s["r_total"] == pytest.approx(tr.r.sum()) and s["r14_trades"] == 3
    assert s["r_per_year"] == pytest.approx(tr.r.sum() / years)
    assert s["r14_per_year"] == pytest.approx(tr.r14.sum() / years)
    assert s["r_per_trade"] == pytest.approx(tr.r.mean()) and s["r14_per_trade"] == pytest.approx(tr.r14.mean())
    assert set(M.SCORE_KEYS) <= set(s) and set(T3.EXTRA_KEYS) <= set(s)
    empty = T3.run_exec3(mk, M.event_exec("1H", entries=M.entries(np.zeros(0, np.int64), np.zeros(0, np.int64))),
                         T0, int(mk.t[-1]) + 60)
    se = T3.scores3(empty)
    assert se["r_per_year"] == 0.0 and se["r14_per_year"] == 0.0 and np.isnan(se["r_per_trade"])   # 7.6
    assert se["loss_streak"] == 0 and np.isnan(se["early_losers"]) and se["net_ex5"] == 0.0


def test_f_net_and_r_without_the_five_best_trades():
    mk = T3.TMarket3(GOLD, gold_like(days=20, seed=9))
    ex = random_execs(mk, "1H", 5, "4H")["events"]
    r = T3.run_exec3(mk, ex, int(mk.t[0]) + 2 * DAY, int(mk.t[-1]) + 60)
    tr = r.trades
    assert len(tr) > 10
    s = T3.scores3(r)
    pnl, R = tr.pnl.to_numpy(), tr.r.to_numpy()
    assert s["net_ex5"] == pytest.approx(r.net - np.sort(pnl)[-5:].sum(), abs=1e-9)
    assert s["r_ex5"] == pytest.approx(R.sum() - np.sort(R)[-5:].sum(), abs=1e-9)
    few = rising(30)
    rf = T3.run_exec3(few, M.event_exec("1H", entries=M.entries([2, 8], 1, risk=1.0, exit_bar=[5, 11])), T0,
                      int(few.t[-1]) + 60)
    sf = T3.scores3(rf)
    assert sf["net_ex5"] == pytest.approx(0.0, abs=1e-9) and sf["r_ex5"] == pytest.approx(0.0, abs=1e-9)


def test_f_the_losing_streak_is_counted_in_the_order_of_the_exits():
    mk = rising(12)                                       # up 0.6 an hour, spread 0.2: a 3-hour long wins, shorts lose
    lane_a = M.event_exec("1H", entries=M.entries([0, 6], [1, -1], exit_bar=[3, 7], risk=1.0))
    lane_b = M.event_exec("1H", entries=M.entries([1, 4], [-1, -1], exit_bar=[2, 5], risk=1.0))
    r = T3.run_exec3(mk, M.lanes_exec([lane_a, lane_b]), T0, int(mk.t[-1]) + 60)
    tr = r.trades
    assert list(np.sign(tr.pnl)) == [1, -1, -1, -1]                            # entry order: W, L, L, L
    s = T3.scores3(r)
    assert s["max_losing_streak"] == 3                                         # study 2's column, in entry order
    assert s["loss_streak"] == 2                                               # exit order: L, W, L, L
    assert s["loss_streak_r"] == pytest.approx(-1.6)
    assert s["loss_streak_start"] == str(utc(T0 + 5 * HOUR)) and s["loss_streak_end"] == str(utc(T0 + 8 * HOUR))
    assert s["loss_streak_days"] == pytest.approx(3 / 24)


def test_f_early_losers_are_losers_held_less_than_48_hours():
    mk = rising(120)
    E = M.entries([0, 12, 24, 36], [-1, 1, -1, -1], exit_bar=[10, 22, 34, 86], risk=1.0)
    r = T3.run_exec3(mk, M.event_exec("1H", entries=E), T0, int(mk.t[-1]) + 60)
    assert list(r.trades.hold_h) == [10.0, 10.0, 10.0, 50.0] and list(np.sign(r.trades.r)) == [-1, 1, -1, -1]
    assert T3.scores3(r)["early_losers"] == 0.5                                # two of four trades


def test_f_events_wrong_side_bars_holes_and_flagged_trades():
    mk = rising(48)
    b = mk.tbars("1H")
    ev = np.zeros(len(b), bool)
    ev[[3, 10, 20, 30]] = True
    E = M.entries([5, 20], 1, risk=1.0, exit_bar=[9, 25])
    a_s = T0 + 9 * HOUR
    r = T3.run_exec3(mk, M.event_exec("1H", entries=E), T0, int(mk.t[-1]) + 60)
    rw = T3.run_exec3(mk, M.event_exec("1H", entries=E), a_s, int(mk.t[-1]) + 60)
    years = (rw.z_s - rw.a_s) / DAY / 365.25
    s = T3.scores3(rw, inputs=T3.ScoreInputs(events=ev))
    assert s["events"] == 3 and s["events_per_year"] == pytest.approx(3 / years)   # bars 10, 20, 30 decide inside
    assert T3.scores3(r, inputs=T3.ScoreInputs(events=ev))["events"] == 4
    with pytest.raises(ValueError):
        T3.scores3(r, inputs=T3.ScoreInputs(events=ev[:-1]))
    ws = np.zeros(len(b), bool)
    ws[[4, 6, 8, 9, 12, 21, 25, 26]] = True    # trade 1 (bars 5 -> 9): 6 and 8; trade 2 (20 -> 25): 21. Bars 9 and 25
    assert T3.scores3(r, inputs=T3.ScoreInputs(wrong_side=ws))["wrong_side_bars"] == 3   # act at the exit's own open
    o = 100.0 + 0.01 * np.arange(48 * 60)
    lo = o - 0.02
    lo[7 * 60] = 90.0                                      # a drop inside the M1 bar that opens bar 7 (= ex[6])
    stopped = T3.TMarket3(GOLD, m1_dict(o, l=lo))
    rs = T3.run_exec3(stopped, M.event_exec("1H", entries=M.entries([5], 1, stop_dist=5.0, exit_bar=[9])), T0,
                      int(stopped.t[-1]) + 60)
    assert list(rs.trades.reason) == ["stop"] and rs.trades.exit_ix[0] == stopped.tbars("1H").ex[6]
    ws2 = np.zeros(len(b), bool)
    ws2[[6, 7]] = True                                     # bar 6's level acts inside the stop's M1 bar; 7's after it
    assert T3.scores3(rs, inputs=T3.ScoreInputs(wrong_side=ws2))["wrong_side_bars"] == 1
    holes = np.array([[T0 + int(6.5 * HOUR), T0 + int(7.5 * HOUR)], [T0 + 11 * HOUR, T0 + 13 * HOUR]])
    assert T3.scores3(r, inputs=T3.ScoreInputs(holes=holes))["hole_trades"] == 1
    assert T3.scores3(r, inputs=T3.ScoreInputs(holes=holes[1:]))["hole_trades"] == 0
    plain = T3.scores3(r)
    assert all(np.isnan(plain[k]) for k in ("events", "events_per_year", "wrong_side_bars", "hole_trades", "x2_same"))
    assert plain["flagged_trades"] == 0 and plain["tighten_exits"] == 0
    o = 100.0 + 0.01 * np.arange(48 * 60)
    h = o + 0.02
    spike = 7 * 60 + 5                                    # 07:05, inside trade 1 (06:00 .. 10:00)
    h[spike] = o[spike - 1] * 1.07                        # a bad print: 7 % above the previous close
    for sym, flagged in ((GOLD, 1), (BTC, 0)):            # gold flags 6 % or more, BTC 10 % (3.7)
        m = T3.TMarket3(sym, m1_dict(o, h=h))
        rf = T3.run_exec3(m, M.event_exec("1H", entries=E), T0, int(m.t[-1]) + 60)
        assert T3.scores3(rf)["flagged_trades"] == flagged, sym
        assert len(T3.flagged_bars(m)) == flagged, sym
    assert T3.flagged_bars(T3.TMarket3(GOLD, m1_dict(o, h=h))).time[0] == utc(T0 + spike * 60)
    fx = 1.1 + 0.00001 * np.arange(48 * 60)
    hx = fx + 0.0001
    hx[spike] = fx[spike - 1] * 1.035                     # 3.5 %: flagged on an FX pair (3 %), not on gold (6 %)
    assert len(T3.flagged_bars(T3.TMarket3("EURUSDm", m1_dict(fx, h=hx, l=fx - 0.0001, sp=0.00002)))) == 1
    assert len(T3.flagged_bars(T3.TMarket3(GOLD, m1_dict(fx, h=hx, l=fx - 0.0001, sp=0.00002)))) == 0


def test_f_tighten_exits_are_study_2s_count():
    mk = rising(30)
    n = len(mk.tbars("1H"))
    tl = np.full(n, np.nan)
    tl[6] = 1000.0                                         # a level above the price: a market exit at the next open
    ex = M.event_exec("1H", entries=M.entries([2], 1, stop_dist=1.0), tighten_long=tl)
    s = T3.scores3(T3.run_exec3(mk, ex, T0, int(mk.t[-1]) + 60))
    assert s["tighten_exits"] == 1 == s["n_tighten_exits"]


def test_f_x2_same_is_the_share_of_positions_the_doubled_costs_reproduce():
    mk = market(np.full(24 * 60, 100.0))                   # flat at 100, spread 0.2, high / low 0.02 away
    E = M.entries([2, 10], [1, -1], stop_dist=[0.5, 0.35], exit_bar=[6, 14])
    ex = M.event_exec("1H", entries=E)
    z = int(mk.t[-1]) + 60
    r1, r15, r2 = (T3.run_exec3(mk, ex, T0, z, c) for c in T3.COSTS)
    assert list(r1.trades.reason) == ["signal", "signal"] and list(r2.trades.reason) == ["signal", "stop"]
    assert T3.x2_same(r1, r2) == 0.5                       # the short's stop is reached at x2.0 (100.02 + 0.4)
    assert T3.scores3(r2, x1=r1)["x2_same"] == 0.5 and np.isnan(T3.scores3(r15, x1=r1)["x2_same"])
    with pytest.raises(ValueError):
        T3.x2_same(r15, r2)
    with pytest.raises(ValueError):
        T3.x2_same(r1, T3.run_exec3(mk, ex, T0 + HOUR, z, 2.0))
    none = T3.run_exec3(mk, M.event_exec("1H", entries=M.entries(np.zeros(0, np.int64), np.zeros(0, np.int64))),
                        T0, z, 1.0)
    assert np.isnan(T3.x2_same(none, T3.run_exec3(mk, none_ex(), T0, z, 2.0)))


def none_ex():
    return M.event_exec("1H", entries=M.entries(np.zeros(0, np.int64), np.zeros(0, np.int64)))


def test_f_the_fixed_trade_x2_figure_doubles_every_spread_paid_and_keeps_the_trades():
    mk = market(np.full(24 * 60, 100.0))
    E = M.entries([2, 8, 14], [1, -1, 1], stop_dist=[0.5, 0.5, 0.1], exit_bar=[5, 11, 17])
    ex = M.event_exec("1H", entries=E)
    z = int(mk.t[-1]) + 60
    r1, r2 = T3.run_exec3(mk, ex, T0, z, 1.0), T3.run_exec3(mk, ex, T0, z, 2.0)
    assert list(r1.trades.reason) == ["signal", "signal", "stop"]
    fx = T3.fixed_x2_trades(r1)
    assert list(fx.extra_cost.round(12)) == [0.2, 0.2, 0.4]          # a long's entry; a short's exit; entry + slippage
    assert np.allclose(fx.pnl, r1.trades.pnl - fx.extra_cost, atol=1e-12)
    assert np.allclose(fx.pnl[:2], r2.trades.pnl[:2], atol=1e-12)    # time exits: the x2.0 run's own P/L
    assert np.allclose(fx.r, fx.pnl / r1.trades.risk, atol=1e-12)
    assert list(fx.entry_ix) == list(r1.trades.entry_ix) and list(fx.exit_ix) == list(r1.trades.exit_ix)
    with pytest.raises(ValueError):
        T3.fixed_x2_trades(r2)
    lanes = M.lanes_exec([M.event_exec("1H", entries=M.entries([2], 1, stop_dist=0.5, exit_bar=[5])),
                          M.event_exec("1H", entries=M.entries([3], -1, stop_dist=0.5, exit_bar=[6]))])
    fl = T3.fixed_x2_trades(T3.run_exec3(mk, lanes, T0, z, 1.0))
    assert list(fl.extra_cost.round(12)) == [0.2, 0.2] and list(fl.side) == [1, -1]


def test_f_gross_of_spread_runs_at_x0():
    mk = market(np.full(24 * 60, 100.0))
    ex = M.event_exec("1H", entries=M.entries([2, 8], [1, -1], stop_dist=0.5, exit_bar=[5, 11]))
    r0 = T3.run_exec3(mk, ex, T0, int(mk.t[-1]) + 60, T3.GROSS_COST)
    assert r0.cost == 0.0 and list(r0.trades.pnl) == [0.0, 0.0]                 # flat prices, no spread


def test_f_the_accounts_and_buy_and_hold():
    mk = T3.TMarket3(GOLD, gold_like(days=20, seed=4))
    a, z = int(mk.t[0]) + 2 * DAY, int(mk.t[-1]) + 60
    ex = random_execs(mk, "1H", 3, "4H")
    for kind in ("events", "legs", "lanes"):
        r = T3.run_exec3(mk, ex[kind], a, z)
        curve, acc = T3.account_curve3(r)
        assert acc["start_equity"] == X.ACCOUNT and curve.equity.iloc[0] == X.ACCOUNT and not acc["wiped"]
    bar = int(np.searchsorted(mk.tbars("1H").tc, a)) + 5
    uneq = M.event_exec("1H", entries=M.entries([bar], 1, stop_dist=5.0, target_r=2.0),
                        legs=(M.Leg(0.25), M.Leg(0.75, no_target=True)))
    with pytest.raises(ValueError, match="unequal"):
        T3.account_curve3(T3.run_exec3(mk, uneq, a, z))
    bh = T3.buy_and_hold3(mk, a, z, time_in_mkt=0.25)
    assert bh["bh_matched_net"] == pytest.approx(0.25 * bh["bh_net"]) and "bh_profit_dd" in bh
    assert "bh_matched_net" not in T3.buy_and_hold3(mk, a, z)
    sd = T3.spread_diagnostic3(mk, a, z)
    b4 = mk.tbars("4H")
    atr = T3.atr14_of(mk, "4H")
    sel = (b4.t >= a) & (b4.tc <= z) & np.isfinite(atr)
    assert sd["bars"] == int(sel.sum()) and sd["median_spread_share"] == pytest.approx(
        np.median(b4.spread[sel] / (2.0 * atr[sel])))


# ───────────────────────────── (f) the data rule's runs (3.7) ─────────────────────────────

def test_f_a_windows_quarters_and_the_runs_its_deficient_quarters_leave():
    q = T3.window_quarters3(*T3.window_span3("e0", BTC))                        # 2018-Q2, 2018-Q3 and the stub
    assert [x[0] for x in q] == ["2018-Q2", "2018-Q3", "2018-Q4"] and q[-1][2] == s_of("2018-11-13")
    assert len(T3.window_quarters3(*T3.window_span3("e2", GOLD))) == 8          # seven quarters and the stub
    e1 = T3.window_span3("e1", GOLD)
    assert len(T3.window_quarters3(*e1)) == 9                                   # the stub and eight quarters
    assert T3.kept_runs3(*e1) == [e1]
    assert T3.kept_runs3(*e1, ["2019-Q2"]) == [("2018-11-13", "2019-04-01"), ("2019-07-01", "2021-01-01")]
    assert T3.kept_runs3(*e1, ["2018-Q4", "2020-Q4"]) == [("2019-01-01", "2020-10-01")]
    assert T3.kept_runs3(*e1, ["2016-Q2", "2027-Q1"]) == [e1]                  # quarters of other windows: ignored
    assert T3.kept_runs3("2026-11-13", "2026-11-13 21:55") == [("2026-11-13", "2026-11-13 21:55:00")]
    e0 = T3.window_span3("e0", BTC)
    assert T3.examinable_data3(*e0, ["2018-Q2"]) and not T3.examinable_data3(*e0, ["2018-Q2", "2018-Q4"])
    assert T3.examinable_data3(*e1, ["2019-Q1", "2019-Q2", "2019-Q3", "2019-Q4"])           # 5 of 9 kept
    assert not T3.examinable_data3(*e1, ["2019-Q1", "2019-Q2", "2019-Q3", "2019-Q4", "2020-Q1"])
    with pytest.raises(ValueError, match="YYYY-Qn"):
        T3.kept_runs3(*e1, ["2019Q2"])


@pytest.mark.parametrize("symbol", [GOLD, BTC])
def test_f_scores_runs3_of_one_run_is_scores3_of_it_exactly(symbol):
    """PREREG 3.7 with no deficient quarter: the window's runs are the window, and the composed scores are scores3's
    bit for bit, for every Exec kind, at x1.0 and x2.0 (x2_same from the x1.0 run), with the rule's inputs."""
    mk = T3.TMarket3(GOLD, gold_like(days=30, seed=12)) if symbol == GOLD else \
        T3.TMarket3(BTC, btc_like(days=25, seed=13))
    a, z = int(mk.t[0]) + 3 * DAY, int(mk.t[-1]) + 60
    b = mk.tbars("1H")
    rng = np.random.default_rng(3)
    inputs = T3.ScoreInputs(events=rng.random(len(b)) < 0.1, wrong_side=rng.random(len(b)) < 0.2,
                            holes=np.array([[a + 5 * DAY, a + 5 * DAY + 2 * HOUR]]))
    for kind, ex in random_execs(mk, "1H", 21, "4H").items():
        r1, r2 = T3.run_exec3(mk, ex, a, z, 1.0), T3.run_exec3(mk, ex, a, z, 2.0)
        assert len(r1.trades) >= 3, kind
        for r, x1 in ((r1, None), (r2, r1)):
            for inp in (None, inputs if kind != "lanes" else None):
                want = T3.scores3(r, x1=x1, inputs=inp)
                got = T3.scores_runs3([r], None if x1 is None else [x1], inputs=inp)
                assert set(got) == set(want) and _eq(got, want), (kind, r.cost, [k for k in want
                                                                                 if not _eq(got[k], want[k])])
    for cost in T3.COSTS:
        want, got = T3.buy_and_hold3(mk, a, z, cost, time_in_mkt=0.3), T3.buy_and_hold_runs3(mk, [(a, z)], cost, 0.3)
        assert all(_eq(got[k], want[k]) for k in ("bh_net", "bh_max_dd", "bh_profit_dd", "bh_matched_net")), cost


def _levels(levels, symbol=GOLD) -> T3.TMarket3:
    """M1 bars from T0, flat inside each hour at ``levels[h]`` (open = close), high and low 0.02 away, spread 0.2."""
    return market(np.repeat(np.asarray(levels, np.float64), 60), symbol=symbol)


# hours 0-11: run 1 (a long 100.2 -> 115 exits at an open into a short that loses at once); 12-23: a dropped
# stretch; 24-35: run 2 (a long 120.2 -> 117)
LEVELS = [100] * 4 + [110] * 2 + [115] * 5 + [112] + [130] * 12 + [120] * 6 + [117] * 6
RUN_1, RUN_2 = (T0, T0 + 12 * HOUR), (T0 + 24 * HOUR, T0 + 36 * HOUR)


def _two_lane_execs(shift: int = 0):
    """The trades of runs 1 and 2 (bars of the glued market when ``shift`` = 12) as one EVENTS Exec and as lanes."""
    one = M.event_exec("1H", entries=M.entries([1, 5, 25 - shift], [1, -1, 1], risk=1.0,
                                               exit_bar=[5, 8, 29 - shift]))
    lanes = M.lanes_exec([M.event_exec("1H", entries=M.entries([1, 25 - shift], 1, risk=1.0,
                                                               exit_bar=[5, 29 - shift])),
                          M.event_exec("1H", entries=M.entries([5], -1, risk=1.0, exit_bar=[8]))])
    return {"events": one, "lanes": lanes}


def test_f_two_runs_are_scored_on_their_marks_placed_end_to_end():
    """PREREG 3.7: the drawdown of two runs is the one of their M1 bars joined (here a glued market of the same bars,
    run as one window), measured from the earlier run's peak, the balance after its long's exit included (no close
    mark holds it, as the short that reverses it loses at once): 3.4, not the 3.2 of close marks alone. Net, R,
    trades and time in the market are the runs' together."""
    mk = _levels(LEVELS)
    keep = np.r_[0:12 * 60, 24 * 60:36 * 60]
    glued = T3.TMarket3(GOLD, m1_dict(np.repeat(np.asarray(LEVELS, np.float64), 60)[keep]))
    for kind in ("events", "lanes"):
        ex, exg = _two_lane_execs()[kind], _two_lane_execs(12)[kind]
        r1, r2 = (T3.run_exec3(mk, ex, a, z) for a, z in (RUN_1, RUN_2))
        assert r1.ex is ex and r2.ex is ex
        g = T3.run_exec3(glued, exg, T0, T0 + 24 * HOUR)
        assert [len(r1.trades), len(r2.trades), len(g.trades)] == [2, 1, 3], kind
        s, sg = T3.scores_runs3([r1, r2]), T3.scores3(g)
        assert s["max_dd"] == sg["max_dd"] and s["max_dd"] == pytest.approx(3.4, abs=1e-9), kind
        naive = max(r1.max_dd, r2.max_dd, max(0.0, float(r1.ec.max())) - r1.net - float(r2.ew.min()))
        assert naive == pytest.approx(3.2, abs=1e-9) and r1.max_dd == pytest.approx(0.22, abs=1e-9), kind
        assert s["net"] == r1.net + r2.net and s["net"] == pytest.approx(sg["net"], abs=1e-9)
        assert s["profit_dd"] == s["net"] / s["max_dd"] and s["trades"] == 3 and s["n_long"] == 2
        assert s["time_in_mkt"] == sg["time_in_mkt"] and s["max_losing_streak"] == sg["max_losing_streak"] == 2
        assert s["r_total"] == pytest.approx(r1.trades.r.sum() + r2.trades.r.sum(), abs=1e-12)
        years = (12 * HOUR + 12 * HOUR) / DAY / 365.25
        assert s["years"] == years and s["r_per_year"] == s["r_total"] / years
        assert s["win_rate"] == 100.0 / 3 and s["n_decisions"] == r1.n_decisions + r2.n_decisions
        wk = np.concatenate([T3.weekly_pnl3(r1)[1], T3.weekly_pnl3(r2)[1]])
        assert s["weeks"] == len(wk) and s["n_q"] == len(T3.quarter_pnl3(r1)[1]) + len(T3.quarter_pnl3(r2)[1])
    bh = T3.buy_and_hold_runs3(mk, [RUN_1, RUN_2])
    assert bh["bh_net"] == pytest.approx(11.8 - 3.2, abs=1e-9) and bh["bh_runs"] == 2
    assert bh["bh_max_dd"] == pytest.approx(14.8 - (11.8 - 3.22), abs=1e-9)    # 6.22 against run 1's peak
    assert bh["bh_net"] == T3.buy_and_hold3(mk, *RUN_1)["bh_net"] + T3.buy_and_hold3(mk, *RUN_2)["bh_net"]


def test_f_two_runs_pool_their_trades_counts_and_cost_information():
    mk = T3.TMarket3(GOLD, gold_like(days=40, seed=8))
    ex = random_execs(mk, "1H", 11, "4H")["events"]
    spans = [(int(mk.t[0]) + 3 * DAY, int(mk.t[0]) + 15 * DAY), (int(mk.t[0]) + 22 * DAY, int(mk.t[-1]) + 60)]
    b = mk.tbars("1H")
    inputs = T3.ScoreInputs(events=np.random.default_rng(4).random(len(b)) < 0.1)
    x1 = T3.run_runs3(mk, ex, spans, 1.0)
    x2 = T3.run_runs3(mk, ex, spans, 2.0)
    s = T3.scores_runs3(x2, x1, inputs=inputs)
    one = [T3.scores3(r, x1=q, inputs=inputs) for r, q in zip(x2, x1)]
    n1 = [len(r.trades) for r in x1]
    assert s["trades"] == sum(o["trades"] for o in one) and s["events"] == sum(o["events"] for o in one)
    assert s["x2_same"] == pytest.approx(sum(o["x2_same"] * n for o, n in zip(one, n1)) / sum(n1), abs=1e-12)
    assert s["tighten_exits"] == sum(o["tighten_exits"] for o in one)
    assert s["max_dd"] >= max(o["max_dd"] for o in one)
    pnl = np.concatenate([r.trades.pnl.to_numpy() for r in x2])
    assert s["net_ex5"] == pytest.approx(s["net"] - np.sort(pnl)[-5:].sum(), abs=1e-9)
    assert s["n_candidates"] == sum(o["n_candidates"] for o in one) and s["n_blocks"] == s["n_q"]


def test_f_scores_runs3_takes_the_runs_of_one_row_in_time_order(folders):
    mk = _levels(LEVELS)
    ex = _two_lane_execs()["events"]
    r1, r2 = (T3.run_exec3(mk, ex, a, z) for a, z in (RUN_1, RUN_2))
    r1x = T3.run_exec3(mk, ex, *RUN_1, 2.0)
    other = T3.run_exec3(mk, M.event_exec("1H", entries=M.entries([26], 1, risk=1.0, exit_bar=[28])), *RUN_2)
    for bad in ([], [r2, r1], [r1, T3.run_exec3(mk, ex, T0 + 6 * HOUR, T0 + 18 * HOUR)], [r1x, r2], [r1.slim(), r2],
                [r1, other], [r1, T3.run_exec3(_levels(LEVELS), ex, *RUN_2)]):
        with pytest.raises(ValueError):
            T3.scores_runs3(bad)
    with pytest.raises(ValueError):
        T3.scores_runs3([r1x], [r2])                                        # the x1.0 run of another window
    with pytest.raises(ValueError):
        T3.buy_and_hold_runs3(mk, [RUN_2, RUN_1])
    with pytest.raises(T3.SealedError):
        T3.buy_and_hold_runs3(T3.TMarket3(GOLD, sparse("2016-01-04", "2021-06-01", step=HOUR)),
                              [("2018-11-13", "2019-04-01"), ("2021-01-01", "2021-06-01")])


# ───────────────────────────── (g) Context3 ─────────────────────────────

def test_g_context3_allow_goes_to_tradeiq3_filters(monkeypatch):
    seen = []
    fake = types.ModuleType("backtesting.research.tradeiq3_filters")
    fake.allow = lambda ctx, tf, name: seen.append((ctx, tf, name)) or ("long", "short")
    monkeypatch.setitem(sys.modules, "backtesting.research.tradeiq3_filters", fake)
    ctx = T3.Context3(T3.TMarket3(GOLD, gold_like(days=6)))
    assert ctx.allow("4H", "E200") == ("long", "short") and seen == [(ctx, "4H", "E200")]


def test_g_context3_keeps_study_2s_get_bars_and_atr_and_runs_study_4s_windows():
    mk = T3.TMarket3(GOLD, sparse("2020-12-01", "2026-11-13", step=HOUR, seed=2))
    ctx = T3.Context3(mk)
    assert isinstance(ctx, M.Context) and ctx.mk is mk and ctx.symbol == GOLD
    assert ctx.bars("4H") is mk.tbars("4H") and _arr_eq(ctx.atr("4H"), M.atr14(mk.tbars("4H")))
    calls = []
    f = lambda: calls.append(1) or np.arange(3)
    assert ctx.get("mod", "1H", {"a": 1}, f) is ctx.get("mod", "1H", {"a": 1}, f) and calls == [1]
    ex = ones_exec(mk)
    r = ctx.run(ex, "d")
    a, z = T3.window_span3("d", GOLD)
    assert isinstance(r, T3.Run3) and r.net == T3.run_exec3(mk, ex, a, z).net and r.tfs == ("1H",)
    assert r.market is mk
    with pytest.raises(T3.SealedError):
        ctx.run(ex, "e1")
    with pytest.raises(ValueError):
        ctx.run(ex, "tr")
