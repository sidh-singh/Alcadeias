"""
Study 4's exam (``backtesting/research/tradeiq3_exam.py``: PREREG 3.1, 3.5-3.7, 4.3, 7.5 item 2, 7.6-7.8) on stub rule
modules written here (seeded events and oracles through the plan's protocol, ``tradeiq3_rules_common.exec_of``; NOT
study 4 rules, and none of the plan's signals is coded) and synthetic markets of one bar every 30 minutes from gold's
and BTC's data starts (2016-01-03 23:00, 2018-01-01) to 2027-05-13, past fwd-2's end. A stub study is built in a
temporary folder by the driver itself: DATA.md's holes, runs, examinability and statuses in tradeiq3_data's layout,
``run`` (inside [2021-01-01, 2026-11-13) before both freezes), ``select``, a stand-in REDERIVATION.md and ``freeze``,
then round 2's FINALISTS.md and its sha256 in another temporary folder, so that the guard's both freezes open. The
guard reads only these folders; the driver's default loader, its Binance and store identities and its discovery of the
real rule modules raise; no store month and no kline file is read.

The stub rows of gold and BTC (every status of 7.2 that the exam meets):
* ST's 4H LS and LO and 1H LS rows (seeded): the matched Supertrend rows; ST 4H on e1 is "not a clean test", gold's
  LO row a "soft leak (idea)";
* ORACLE (``PMAX|4H|LS|F0|X0|S2``): reads the next bar's close from the generator (not the market served), so it wins
  everywhere and no cut can see it: a champion that passes the exam;
* VST_ORACLE (``VS-T|4H|LS|F0|X0|S2``): the same, the VST information champion;
* PEEK_PRE (``SMB|4H|LS|F0|X0|S2``): the oracle on bars that close after 2021-01-01, a peek of ``PEEK_K`` bars of the
  served market before: it qualifies and passes freeze's cuts (2024-01-01, 2026-11-01), and the exam's cuts at the
  ends of e1, e2 and e0 catch it: "void (look-ahead)";
* POST (``AT|4H|LS|F0|X0|S2``): the oracle, but on a market that holds bars at or after 2026-11-13 it drops every
  second event of dv: freeze cannot see it (its markets end there), the exam's recheck on the data to the data end
  can: "void (look-ahead)";
* RAND_PEEK (``RMI|4H|LS|F0|X0|S2``): seeded after 2021, the peek before: no champion; the base rate's every-row
  recheck makes it void (and ``--no-recheck`` does not);
* PS's ``SNP|4H|LS|F0|X0|S2`` (seeded) is not examinable on e0 (warm-up, DATA.md's word); PPST's row (seeded); VS-P
  (not eligible); C7's XM2 row (not eligible, words on e0 only; it trades ST's 4H signal, so e1 calls it "not a clean
  test"); BTC's PMAX with F1 (a soft leak on BTC's e1).

A second exam of the same frozen study (``planted``) builds ST's 4H LS rows with the peek before 2021
(``PEEKING_MODULES``): the matched Supertrend row of every 4H LS row, so every champion of the stub is void through it
and so is every 4H LS row of the base rate. A forward re-score is also run with a copy of the shim whose DATA_END and
LAST_TICK are moved (2.1), against FINALISTS.md's blob of the shim as committed (git's objects, read-only).

Gold's e1 has a deficient quarter (2019-Q3: a hole of two days), so it is scored on two runs (3.7); a hole of three
hours in 2020-03 and a flagged bar in 2020-06 lie inside its second run (the figures without such trades).
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2 as D2
from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_exam as EX
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_select as SEL

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tradeiq3_static as STATIC  # noqa: E402

GOLD, BTC = S.GOLD, S.BTC
HOUR, DAY = 3600, 86400
STEP = 1800                                       # one synthetic "M1" bar every 30 minutes
TF_SECONDS = {"1H": HOUR, "4H": 4 * HOUR}
FIRST = {GOLD: S.s_of("2016-01-03 23:00"), BTC: S.s_of("2018-01-01")}
LAST_S = S.s_of("2027-05-13")                     # the generator's end: past fwd-2 (3.1)
N_MAX = 160_000                                   # every seeded stream's length (more bars than any timeframe has)
P_EVENT = {"1H": 0.01, "4H": 0.04}
P_ORACLE = 0.25
PEEK_K = 12                                       # PEEK_PRE's and RAND_PEEK's look-ahead, in bars
PRE_2021 = S.s_of("2021-01-01")
GOLD_GAP = (S.s_of("2019-08-01"), S.s_of("2019-08-03"))                   # > 24 h: 2019-Q3 is deficient (3.7)
GOLD_HOLE = (S.s_of("2020-03-10 03:00"), S.s_of("2020-03-10 06:00"))      # a hole of three hours inside e1's run 2
GOLD_SPIKE = S.s_of("2020-06-10 10:00")                                   # a flagged bar (3.7): bid low 7% down
DEFICIENT = {(GOLD, "e1"): ["2019-Q3"]}
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
PRE_2021_TEXT = re.compile(r"\b20(1\d|20)-\d\d")


def quiet(*_a, **_k):
    pass


# ───────────────────────────── synthetic markets ─────────────────────────────

def _rng(key: str):
    return np.random.default_rng(int(hashlib.sha256(key.encode()).hexdigest()[:12], 16))


def _bars(symbol: str) -> dict:
    """Seeded bars every STEP seconds to 2027-05-13: BTC around the clock; gold from Sunday 23:00 to Friday 21:00 UTC
    (inside the calendar's weekend, so no hole after 2026-11-13), with gold's gap, hole and spike."""
    t = np.arange(FIRST[symbol], LAST_S, STEP, dtype=np.int64)
    if symbol == GOLD:
        hour = (t % DAY) // HOUR
        weekday = ((t // DAY) + 4) % 7                                    # 0 = Sunday
        t = t[(weekday != 6) & ~((weekday == 0) & (hour < 23)) & ~((weekday == 5) & (hour >= 21))]
        t = t[~((t >= GOLD_GAP[0]) & (t < GOLD_GAP[1])) & ~((t >= GOLD_HOLE[0]) & (t < GOLD_HOLE[1]))]
    rng = _rng("bars|" + symbol)
    p0, vol, spread = {GOLD: (1100.0, 0.0015, 0.20), BTC: (14000.0, 0.004, 12.0)}[symbol]
    n = len(t)
    c = p0 * np.exp(np.cumsum(rng.normal(0.00001, vol, n)))
    o = np.concatenate(([p0], c[:-1]))
    h = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.3 * vol, n)))
    lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.3 * vol, n)))
    if symbol == GOLD:
        k = int(np.searchsorted(t, GOLD_SPIKE))
        lo[k] = c[k - 1] * 0.93
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": spread * (1.0 + 0.3 * rng.random(n)),
            "n": rng.integers(5, 60, n).astype(np.float64)}


_RAW: dict = {}
_MARKETS: dict = {}


def raw(symbol: str) -> dict:
    if symbol not in _RAW:
        _RAW[symbol] = _bars(symbol)
    return _RAW[symbol]


def klines() -> dict:
    """BTC's synthetic Binance 1h klines (2.3): every hour, volume above 0, the close of the hour's last bar."""
    r = raw(BTC)
    hours = np.arange(FIRST[BTC], LAST_S, HOUR, dtype=np.int64)
    j = np.searchsorted(r["t"], hours + HOUR, side="left") - 1
    vol = 40.0 + 30.0 * _rng("klines").random(len(hours))
    return {"t": hours, "volume": vol, "close": r["c"][j], "off_hour": np.zeros(len(hours), bool)}


def market(symbol: str, end_s: int) -> S.TMarket3:
    """The synthetic market cut at ``end_s`` (its M1 bars that end by then; BTC with the klines of the hours that end
    by then, as load3 sets them), a TMarket3 (its constructor applies study 4's load guard)."""
    key = (symbol, int(end_s))
    if key not in _MARKETS:
        r = raw(symbol)
        keep = r["t"] + 60 <= end_s
        mk = S.TMarket3(symbol, {k: v[keep] for k, v in r.items()}, int(end_s))
        if symbol == BTC:
            k = klines()
            hold = k["t"] + HOUR <= end_s
            mk._binance = {name: x[hold] for name, x in k.items()}
            mk.klines = {"root": "synthetic", "last_day": str(S.utc(end_s - 1).date())}
        _MARKETS[key] = mk
    return _MARKETS[key]


def LOADER(symbol: str, end=None) -> S.TMarket3:               # noqa: N802 - the driver's loader(symbol, end)
    """The store as refreshed on 28 Nov 2026: ``end`` None is the shim's data end."""
    return market(symbol, S.data_end_s(symbol) if end is None else S.s_of(end))


def LATE(symbol: str, end=None) -> S.TMarket3:                 # noqa: N802
    """A store refreshed past fwd-2's end (the forward re-scores): ``end`` None is 2027-05-13."""
    return market(symbol, LAST_S if end is None else S.s_of(end))


HOLES = None                                                   # the driver's holes: the study folder's holes.csv


# ───────────────────────────── the stub rows and their events ─────────────────────────────

def _stream(key: str, n: int) -> np.ndarray:
    if n > N_MAX:
        raise ValueError(f"{n} bars: more than the stub's stream")
    return _rng(key).random(N_MAX)[:n]


def seeded(ctx, tf: str, vid: str):
    u = _stream(vid + "|events", len(ctx.bars(tf)))
    p = P_EVENT[tf]
    return u < p / 2, (u >= p / 2) & (u < p)


def oracle(ctx, tf: str, vid: str):
    """At a quarter of the bars, buy where the next bar closes higher, sell where lower, read from the generator."""
    b = ctx.bars(tf)
    r = raw(ctx.symbol)
    j = np.searchsorted(r["t"], b.tc + TF_SECONDS[tf], side="left") - 1
    nxt = r["c"][np.clip(j, 0, len(r["c"]) - 1)]
    pick = _stream(vid + "|pick", len(b)) < P_ORACLE
    return (nxt > b.c) & pick, (nxt < b.c) & pick


def peek_before_2021(ctx, tf: str, vid: str, after):
    """``after`` on the bars that close after 2021-01-01; before, the bar PEEK_K bars later in the SERVED market."""
    b = ctx.bars(tf)
    n = len(b)
    buy, sell = (np.asarray(x, bool).copy() for x in after(ctx, tf, vid))
    pre = np.asarray(b.tc, np.int64) <= PRE_2021
    up, dn = np.zeros(n, bool), np.zeros(n, bool)
    if n > PEEK_K:
        up[:-PEEK_K], dn[:-PEEK_K] = b.c[PEEK_K:] > b.c[:-PEEK_K], b.c[PEEK_K:] < b.c[:-PEEK_K]
    buy[pre], sell[pre] = up[pre], dn[pre]                 # every bar decides: each cut changes the last PEEK_K
    return buy, sell


def post(ctx, tf: str, vid: str):
    """The oracle; on a market that holds bars at or after 2026-11-13, every second event of dv dropped."""
    buy, sell = (np.asarray(x, bool).copy() for x in oracle(ctx, tf, vid))
    if int(ctx.mk.t[-1]) >= S.PREFREEZE_END_S:
        tc = np.asarray(ctx.bars(tf).tc, np.int64)
        ev = np.flatnonzero((buy | sell) & (tc > PRE_2021) & (tc < S.PREFREEZE_END_S))[::2]
        buy[ev] = sell[ev] = False
    return buy, sell


def _row(symbol, tf, module, rule, side="LS", filt="F0", exit="X0", stop="S2", **kw):
    return C.variant(symbol, tf, module, rule, side, filt, exit, stop, **kw)


def _vid(symbol, tf, family, rule, side="LS", filt="F0", exit="X0", stop="S2"):
    return C.make_id(symbol, tf, family, rule, side, filt, exit, stop)


ORACLE = {s: _vid(s, "4H", "PMAX", "PMAX") for s in S.SYMBOLS}
VST_ORACLE = {s: _vid(s, "4H", "VST", "VS-T") for s in S.SYMBOLS}
PEEK_PRE = {s: _vid(s, "4H", "SMB", "SMB") for s in S.SYMBOLS}
POST = {s: _vid(s, "4H", "AT", "AT") for s in S.SYMBOLS}
RAND_PEEK = {s: _vid(s, "4H", "RMI", "RMI") for s in S.SYMBOLS}
PS_ROW = {s: _vid(s, "4H", "PS", "SNP") for s in S.SYMBOLS}
ST4 = {s: _vid(s, "4H", "ST", "ST") for s in S.SYMBOLS}
ST4_LO = {s: _vid(s, "4H", "ST", "ST", "LO") for s in S.SYMBOLS}
C7_ROW = {s: _vid(s, "4H", "COMBO", "ST", exit="XM2") for s in S.SYMBOLS}
F1_ROW = _vid(BTC, "4H", "PMAX", "PMAX", filt="F1")
VOID_CHAMPIONS = {*PEEK_PRE.values(), *POST.values()}


def rows_of(symbol: str, module: str):
    if symbol not in S.SYMBOLS:
        return []
    s = symbol
    return {
        "st": [_row(s, "4H", "st", "ST"), _row(s, "4H", "st", "ST", "LO"), _row(s, "1H", "st", "ST")],
        "ppst": [_row(s, "4H", "ppst", "PP")],
        "rmi": [_row(s, "4H", "rmi", "RMI")],
        "ps": [_row(s, "4H", "ps", "SNP")],
        "pmax": [_row(s, "4H", "pmax", "PMAX")] + ([_row(s, "4H", "pmax", "PMAX", filt="F1")] if s == BTC else []),
        "smb": [_row(s, "4H", "smb", "SMB")],
        "vst": [_row(s, "4H", "vst", "VS-T"), _row(s, "4H", "vst", "VS-P", status="not eligible")],
        "at": [_row(s, "4H", "at", "AT")],
        "combo": [_row(s, "4H", "combo", "ST", exit="XM2", signal="st")],
    }[module]


def build(v, ctx):
    tf = v.tf
    if v.id in ORACLE.values() or v.id in VST_ORACLE.values():
        buy, sell = oracle(ctx, tf, v.id)
    elif v.id in PEEK_PRE.values():
        buy, sell = peek_before_2021(ctx, tf, v.id, oracle)
    elif v.id in RAND_PEEK.values():
        buy, sell = peek_before_2021(ctx, tf, v.id, seeded)
    elif v.id in POST.values():
        buy, sell = post(ctx, tf, v.id)
    else:
        buy, sell = seeded(ctx, tf, v.id)
    return C.exec_of(ctx, v, buy, sell)


def describe(v) -> str:
    return f"STUB {v.family} row {v.id.split('|', 2)[2]} (seeded events or an oracle; not a rule)"


def warm(ctx, variants) -> None:
    for v in variants:
        ctx.atr(v.tf, 14)


def _module(key: str, make=None) -> SimpleNamespace:
    return SimpleNamespace(variants=lambda symbol: rows_of(symbol, key), build=make or build, describe=describe,
                           warm=warm, __file__=__file__)


MODULES = {k: _module(k) for k in D.MODULE_KEYS}


def build_peeking_st(v, ctx):
    """The stubs, but ST's 4H LS row of each symbol (the matched Supertrend row of every 4H LS row) peeks PEEK_K bars
    of the served market ahead on the bars that close by 2021-01-01, as RAND_PEEK does: the cuts at the ends of e1, e2
    and e0 change it."""
    if v.id in ST4.values():
        buy, sell = peek_before_2021(ctx, v.tf, v.id, seeded)
        return C.exec_of(ctx, v, buy, sell)
    return build(v, ctx)


PEEKING_MODULES = {k: _module(k, build_peeking_st) for k in D.MODULE_KEYS}
TABLE = (("st", "ST", "eligible", 3, 3, "stub"), ("ppst", "PPST", "eligible", 1, 1, "stub"),
         ("rmi", "RMI", "eligible", 1, 1, "stub"), ("ps", "PS", "eligible", 1, 1, "stub"),
         ("pmax", "PMAX", "eligible", 1, 2, "stub"), ("smb", "SMB", "eligible", 1, 1, "stub"),
         ("vst", "VST", "VST information", 1, 1, "stub"), ("vst", "VST", "not eligible", 1, 1, "stub"),
         ("at", "AT", "eligible", 1, 1, "stub"), ("combo", "COMBO", "not eligible", 1, 1, "stub"))
COUNTS = D.counts_of(TABLE, (), claim_symbols=())


# ───────────────────────────── DATA.md's files for the stub grid ─────────────────────────────

WINDOWS_OF = {GOLD: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e2", "e0"),
              BTC: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e0")}
NOT_EXAMINABLE = {PS_ROW[GOLD]: ("e0", "warm-up"), PS_ROW[BTC]: ("e0", "warm-up")}
ROW_COLUMNS = ("symbol", "vid", "module", "family", "script", "status", "matched_id", "window", "examinable",
               "reason", "word", "detail")
RUN_COLUMNS = ("symbol", "window", "run", "start", "end", "start_s", "end_s", "first_m1", "window_start",
               "window_end", "quarters", "quarters_kept", "examinable_data", "rule")


def _text(df: pd.DataFrame) -> pd.DataFrame:
    return df.astype(object).where(pd.notna(df), "").astype(str)


def _runs_lines(symbol: str, window: str):
    a, z = S.window_span3(window, symbol)
    ruled = window in DATA.DATA_RULE_WINDOWS
    bad = DEFICIENT.get((symbol, window), [])
    runs = S.kept_runs3(a, z, bad) if ruled else [(a, z)]
    nq = len(S.window_quarters3(a, z)) if ruled else 0
    ok = bool(S.examinable_data3(a, z, bad)) if ruled else True
    return [{"symbol": symbol, "window": window, "run": i, "start": ra, "end": rz, "start_s": S.s_of(ra),
             "end_s": S.s_of(rz), "first_m1": "", "window_start": a, "window_end": z, "quarters": nq,
             "quarters_kept": nq - len(bad) if ruled else 0, "examinable_data": ok,
             "rule": "the data rule (3.7)" if ruled else "one continuous run (3.1)"} for i, (ra, rz) in
            enumerate(runs, 1)]


def write_holes(d: Path) -> None:
    rows = [{"symbol": GOLD, "start": S.utc(a).strftime("%Y-%m-%d %H:%M"), "end": S.utc(z).strftime("%Y-%m-%d %H:%M"),
             "start_s": a, "end_s": z, "seconds": z - a} for a, z in (GOLD_GAP, GOLD_HOLE)]
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(d / DATA.FILES["holes"], index=False)


def write_data(d: Path, grid: pd.DataFrame, extra_window=None) -> None:
    """data_runs.csv, data_rows.csv and data_status.csv for the stub grid (tradeiq3_data's layout and its row_status):
    every row examinable on every window of its symbol but NOT_EXAMINABLE; ``extra_window`` (a re-score's) added."""
    runs = [x for s in S.SYMBOLS for w in WINDOWS_OF[s] + ((extra_window,) if extra_window else ())
            for x in _runs_lines(s, w)]
    pd.DataFrame(runs, columns=list(RUN_COLUMNS)).to_csv(d / DATA.FILES["runs"], index=False)
    rows = []
    for r in grid.itertuples(index=False):
        for w in WINDOWS_OF[r.symbol] + ((extra_window,) if extra_window else ()):
            ok, reason = True, ""
            if r.vid in NOT_EXAMINABLE and NOT_EXAMINABLE[r.vid][0] == w:
                ok, reason = False, NOT_EXAMINABLE[r.vid][1]
            rows.append({"symbol": r.symbol, "vid": r.vid, "module": r.module, "family": r.family, "script": r.script,
                         "status": r.status, "matched_id": r.matched, "window": w, "examinable": ok, "reason": reason,
                         "word": "" if ok else f"not examinable ({reason})", "detail": ""})
    text = _text(pd.DataFrame(rows, columns=list(ROW_COLUMNS)))
    text.to_csv(d / DATA.FILES["rows"], index=False)
    _text(DATA.row_status(text)).to_csv(d / DATA.FILES["status"], index=False)


# ───────────────────────────── the stub study, frozen ─────────────────────────────

def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


def _seal(mp, s4: Path, r2: Path) -> None:
    """The guard reads these tmp folders; real data and the real rule modules cannot be reached; the code identity is
    the frozen harness, the drivers and this file (the stubs), as tests/test_tradeiq3_select.py seals it."""
    mp.setattr(S, "STUDY_DIR", s4)
    mp.setattr(S, "ROUND2_DIR", r2)
    mp.setattr(D, "port_files", lambda: [])
    mp.setattr(D, "rule_files", lambda: [])
    mp.setattr(D, "RUN_CODE", FROZEN_RUN_CODE)
    for name in ("_load_default", "binance_identity", "store_spans"):
        mp.setattr(D, name, _real)
    mp.setattr(D, "find_modules", _rules)


def _freeze_round2(r2: Path) -> None:
    r2.mkdir(parents=True, exist_ok=True)
    (r2 / "FINALISTS.md").write_text("# Round 2 (a stub freeze for the tests)\n", encoding="utf-8")
    (r2 / "FINALISTS.md.sha256").write_text(f"{SEL._sha256(r2 / 'FINALISTS.md')}  FINALISTS.md\n", encoding="utf-8")


@pytest.fixture(scope="module")
def frozen(tmp_path_factory):
    """The stub study: DATA.md's files, run, select, REDERIVATION.md, freeze; round 2 frozen beside it."""
    base = tmp_path_factory.mktemp("exam_reference")
    s4, r2 = base / "study4", base / "round2"
    s4.mkdir()
    r2.mkdir()
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, s4, r2)
        write_holes(s4)
        stats = D.run(s4, MODULES, COUNTS, workers=2, loader=LOADER, log=quiet)
        assert stats["missing"] == []
        grid = D.read_grid(s4)
        write_data(s4, grid)
        sel = SEL.select(s4, MODULES, COUNTS, loader=LOADER, log=quiet)
        (s4 / SEL.REDERIVATION_MD).write_text("# The independent re-derivation (test)\n\n" + "\n".join(
            f"- `{vid}` ({role}): every trade and score equal" for role, vid in sel.roles) + "\n", encoding="utf-8")
        SEL.freeze(s4, MODULES, COUNTS, require_all=False, loader=LOADER, log=quiet)
        assert S.frozen() and not S.both_frozen()
    _freeze_round2(r2)
    roles = SEL.read_frozen(s4).roles
    vids = {v for _r, v in roles}
    for s in S.SYMBOLS:
        assert {ORACLE[s], PEEK_PRE[s], POST[s]} <= vids, roles          # the stubs' design: these are champions
        assert (SEL.ROLE_VST, VST_ORACLE[s]) in roles and RAND_PEEK[s] not in vids
    return SimpleNamespace(base=base, grid=grid, roles=roles)


def copy_study(frozen, d: Path) -> SimpleNamespace:
    """A copy of the frozen stub study (its parts too) and of round 2's folder."""
    shutil.copytree(frozen.base / "study4", d / "study4")
    shutil.copytree(frozen.base / "round2", d / "round2")
    return SimpleNamespace(s4=d / "study4", r2=d / "round2")


@pytest.fixture(scope="module")
def examined(frozen, tmp_path_factory):
    """The exam of the stub study with the base rate and every row's rechecks (2 workers)."""
    base = tmp_path_factory.mktemp("exam_examined")
    c = copy_study(frozen, base)
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, c.s4, c.r2)
        assert S.both_frozen()
        with pytest.raises(EX.LookAheadError) as e:
            EX.exam(c.s4, MODULES, COUNTS, workers=2, loader=LOADER, log=quiet)
    assert all(v in str(e.value) for v in VOID_CHAMPIONS) and ORACLE[GOLD] not in str(e.value)
    return SimpleNamespace(dir=c.s4, r2=c.r2, error=str(e.value))


@pytest.fixture(scope="module")
def planted(frozen, tmp_path_factory):
    """The frozen stub study examined with ST's 4H LS rows peeking (PEEKING_MODULES; the files and the selection are
    run's), the base rate without every row's rechecks: only the champions' rechecks, scope 'matched row', see it."""
    base = tmp_path_factory.mktemp("exam_planted")
    c = copy_study(frozen, base)
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, c.s4, c.r2)
        with pytest.raises(EX.LookAheadError) as e:
            EX.exam(c.s4, PEEKING_MODULES, COUNTS, workers=2, loader=LOADER, recheck_every_row=False, log=quiet)
    return SimpleNamespace(dir=c.s4, error=str(e.value))


@pytest.fixture
def opened(examined, monkeypatch):
    """The examined study, sealed again: the guard reads it (for the tests that compute)."""
    _seal(monkeypatch, examined.dir, examined.r2)
    return examined


@pytest.fixture
def sealed(tmp_path, monkeypatch, frozen):
    """A fresh copy of the frozen study, sealed: the guard reads it."""
    c = copy_study(frozen, tmp_path)
    _seal(monkeypatch, c.s4, c.r2)
    return c


def read(d: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(Path(d) / name, float_precision="round_trip", keep_default_na=False,
                       na_values={"net": [""], "profit_dd": [""], "r14_per_year": [""]})


def text(d: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(Path(d) / name, dtype=str, keep_default_na=False)


def _b(x) -> bool:
    return str(x).strip().lower() in ("true", "1")


# ───────────────────────────── the rule of 7.6 on its own ─────────────────────────────

def test_the_legs_and_words_of_7_6():
    assert EX.absolute_leg(1.0, 0.5) and not EX.absolute_leg(0.0, 3.0) and not EX.absolute_leg(5.0, 0.4999)
    assert not EX.absolute_leg(5.0, float("nan")) and not EX.absolute_leg(5.0, float("inf"))     # no drawdown fails
    assert not EX.absolute_leg(float("nan"), 2.0)
    assert EX.relative_leg(1.0, 1.0) and not EX.relative_leg(0.99, 1.0)                           # at least
    assert EX.relative_leg(float("nan"), 0.0) and not EX.relative_leg(float("nan"), 0.1)          # no trades: 0
    assert EX.relative_leg(0.0, -0.5)
    assert [EX.word_of(a, r) for a, r in ((True, True), (False, True), (True, False), (False, False))] == [
        "passes", "beats Supertrend, but loses", "makes money, but no better than Supertrend", "fails"]
    assert EX.word_of(True, None) == "passes" and EX.word_of(False, None) == "fails"             # its own matched row
    ok, ne = EX.PASSES, "not examinable (data)"
    assert EX.exam_verdict(GOLD, {"e1": ok, "e2": ok, "e0": EX.FAILS}) == EX.EXAM_PASS           # e0 never turns it
    assert EX.exam_verdict(GOLD, {"e1": ok, "e2": EX.MAKES}) == EX.EXAM_FAIL
    assert EX.exam_verdict(BTC, {"e1": ok, "e0": EX.FAILS, "fwd": EX.FAILS}) == EX.EXAM_PASS
    assert EX.exam_verdict(BTC, {"e1": EX.BEATS}) == EX.EXAM_FAIL
    assert EX.exam_verdict(GOLD, {"e1": ok, "e2": ne}) == EX.EXAM_REMAIN                         # 3.7
    assert EX.exam_verdict(GOLD, {"e1": ne, "e2": ok}) == EX.EXAM_REMAIN
    assert EX.exam_verdict(GOLD, {"e1": EX.FAILS, "e2": ne}) == EX.EXAM_FAIL
    assert EX.exam_verdict(BTC, {"e1": ne, "e0": EX.PASSES}) == EX.EXAM_NONE       # none remains: nothing is passed
    assert EX.exam_verdict(GOLD, {"e1": ne, "e2": ne}) == EX.EXAM_NONE
    assert EX.EXAM_NONE == "no required window remains (not examinable (data))" and EX.EXAM_NONE not in (
        EX.EXAM_PASS, EX.EXAM_REMAIN)
    assert EX.exam_verdict(GOLD, {"e1": ok, "e2": "not examinable (warm-up)"}) == EX.EXAM_FAIL  # no champion's case
    assert EX.exam_verdict(GOLD, {"e1": ok}) == EX.EXAM_FAIL                             # a window without a word
    assert EX.exam_verdict(GOLD, {"e1": ok, "e2": ok}, void=True) == EX.VOID == "void (look-ahead)"
    assert [EX.weight_of(GOLD, w) for w in ("e1", "e2", "e0", "fwd", "fwd-1")] == [
        "required", "required", "information-weighted", "information", "information-weighted"]
    assert EX.weight_of(BTC, "e2") == "information"


def test_thin_follows_the_plans_pro_rated_minimum():
    years = {w: EX._years([S.window_span3(w, s)]) for w, s in (("e1", GOLD), ("e2", GOLD), ("fwd-1", GOLD))}
    years["e0 gold"], years["e0 btc"] = EX._years([S.window_span3("e0", GOLD)]), EX._years([S.window_span3("e0", BTC)])
    want = {"e1": (10.9, 5.5), "e2": (9.5, 4.8), "e0 gold": (3.9, 1.9), "e0 btc": (3.2, 1.6), "fwd-1": (1.3, 0.6)}
    for w, (h4, d1) in want.items():                                    # 7.6: the plan's numbers, rounded
        assert round(EX.thin_minimum("4H", years[w]), 1) == h4 and round(EX.thin_minimum("1D", years[w]), 1) == d1, w
    assert abs(EX.DV_YEARS - 5.8645) < 1e-3
    lab = EX.labels_of(GOLD, "4H", "PMAX", "LS", "F0", "e1", EX.PASSES, 10, years["e1"])
    assert EX.THIN in lab and EX.BASELINE_KNOWN in lab and EX.NOT_CLEAN not in lab
    assert EX.THIN not in EX.labels_of(GOLD, "4H", "PMAX", "LS", "F0", "e1", EX.PASSES, 11, years["e1"])
    assert EX.THIN not in EX.labels_of(GOLD, "4H", "PMAX", "LS", "F0", "e1", EX.FAILS, 2, years["e1"])   # a pass only


def test_the_labels_beside_the_words():
    lab = lambda *a: EX.labels_of(*a, EX.FAILS, 100, 2.0)                                       # noqa: E731
    assert EX.NOT_CLEAN in lab(GOLD, "4H", "ST", "LS", "F0", "e1")                    # every 4H row of the ST family
    assert EX.NOT_CLEAN in lab(BTC, "1H", "PPST", "LS", "STH", "e1")                  # 1H rows with STH
    assert EX.NOT_CLEAN in lab(BTC, "4H", "COMBO", "LS", "AG-ST", "e1")               # AG-ST
    assert EX.NOT_CLEAN not in lab(GOLD, "1H", "ST", "LS", "F0", "e1") and lab(GOLD, "1H", "ST", "LS", "F0", "e1") == []
    assert EX.NOT_CLEAN not in lab(GOLD, "4H", "ST", "LS", "F0", "e2")                # e1 only
    sig = lambda *a, signal: EX.labels_of(*a, EX.PASSES, 100, 2.0, signal=signal)     # noqa: E731
    for filt, exit in (("AG-PMAX", "X0"), ("HF200", "X0"), ("F0", "XM2")):          # COMBO rows on ST's 4H signal
        for s in S.SYMBOLS:
            got = sig(s, "4H", "COMBO", "LS", filt, "e1", signal="st")
            assert EX.NOT_CLEAN in got and EX.BASELINE_KNOWN not in got, (s, filt, exit)
    assert C.make_id(GOLD, "4H", "COMBO", "ST", "LS", "AG-PMAX", "X0", "S2") == "XAUUSDm|4H|COMBO|ST|LS|AG-PMAX|X0|S2"
    other = sig(GOLD, "4H", "COMBO", "LS", "AG-PMAX", "e1", signal="ppst")            # PPST with AG-PMAX
    assert EX.NOT_CLEAN not in other and EX.BASELINE_KNOWN in other
    assert EX.NOT_CLEAN not in sig(GOLD, "4H", "COMBO", "LS", "AG-PMAX", "e2", signal="st")      # e1 only
    assert EX.NOT_CLEAN in sig(GOLD, "4H", "COMBO", "LS", "AG-ST", "e1", signal="pmax")          # PMAX with AG-ST
    assert EX.NOT_CLEAN not in sig(GOLD, "1H", "ST", "LS", "F0", "e1", signal="st")              # 4H's signal only
    assert EX.SOFT_LEAK in lab(BTC, "4H", "PMAX", "LS", "F1", "e1") and EX.SOFT_LEAK in lab(GOLD, "1H", "AT", "LO",
                                                                                            "F0", "e1")
    assert EX.SOFT_LEAK not in lab(GOLD, "4H", "AT", "LS", "F1", "e1") and EX.SOFT_LEAK not in lab(BTC, "4H", "AT",
                                                                                                  "LO", "F0", "e1")
    for f in ("F2-4H", "F2-1D", "E200-4H", "E200-1D", "STH"):
        assert EX.SOFT_LEAK in lab(BTC, "1H", "RMI", "LS", f, "e1"), f
    assert EX.SHORT in lab(GOLD, "4H", "AT", "LS", "F0", "e0") and EX.SHORT in lab(GOLD, "4H", "AT", "LS", "F0",
                                                                                     "fwd-1")
    assert EX.SHORT not in lab(GOLD, "4H", "AT", "LS", "F0", "e1")
    assert EX.WEAK_MERGE in lab(BTC, "4H", "AT", "LS", "F0", "e0")                   # 3.5 Part 2: said beside e0
    assert all(EX.WEAK_MERGE not in lab(GOLD, "4H", "AT", "LS", "F0", w) for w in ("e1", "e2", "fwd", "fwd-1"))
    assert EX.is_c7({"filter": "FS", "exit": "X0"}) and EX.is_c7({"filter": "F0", "exit": "XM2"})
    assert not EX.is_c7({"filter": "HF200", "exit": "XAT"})


def test_the_constants_are_the_plans():
    assert EX.EXAM_MIN_PDD == 0.5 and EX.COSTS == (1.0, 1.5, 2.0) and EX.GROSS == 0.0                # 7.6, 4.3
    assert EX.REQUIRED == {GOLD: ("e1", "e2"), BTC: ("e1",)}                                         # 7.6
    assert EX.EXAM_WINDOWS == {GOLD: ("e1", "e2", "e0", "fwd"), BTC: ("e1", "e0", "fwd")}
    assert EX.CUT_WINDOWS == ("e1", "e2", "e0") and EX.RECHECK_WINDOWS == ("d", "v", "dv")          # 7.5 item 2
    assert EX.BASE_WINDOWS == EX.EXAM_WINDOWS == dict(zip(S.SYMBOLS, (("e1", "e2", "e0", "fwd"),
                                                                     ("e1", "e0", "fwd"))))      # 7.7, 9.2 step 12
    assert {w: S.window_span3(w, GOLD)[1] for w in EX.CUT_WINDOWS} == {"e1": "2021-01-01", "e2": "2018-11-13",
                                                                        "e0": "2017-01-01"}
    assert {w: S.window_span3(w, BTC)[1] for w in ("e1", "e0")} == {"e1": "2021-01-01", "e0": "2018-11-13"}
    assert EX.RESCORE_WINDOWS == ("fwd-1", "fwd-2") and S.window_span3("fwd-2", GOLD) == ("2026-11-13", "2027-05-13")
    assert (EX.NULL_WINDOW, EX.NULL_GOLD_BOTH, EX.GOLD_BOTH_EDGE) == (0.25, 0.05, (0.15, 0.26))       # 7.8
    assert EX.POWER["ST"] == (47, 276, 101, 88, 35, 29, 0.11, 0.15) and EX.POWER["VST"][-2:] == (1.38, 1.52)
    assert EX.MC_PASS["PS"] == (0.52, 0.24, 0.50) and len(EX.MC_PASS) == 6
    assert EX.SOFT_LEAK_BTC_FILTERS == ("F1", "F2-4H", "F2-1D", "E200-4H", "E200-1D", "STH")         # 7.6
    assert EX.PINNED == ("DATA_END", "LAST_TICK") and EX.SHIM_NAME == Path(D.RUN_CODE[0]).name        # 2.1
    assert all(len(r) > 40 for r in EX.READINGS) and len(EX.READINGS) == 24


# ───────────────────────────── the refusals ─────────────────────────────

def test_the_exam_refuses_before_both_freezes_and_outside_the_guards_folder(sealed, tmp_path, monkeypatch):
    (sealed.r2 / "FINALISTS.md.sha256").unlink()                          # round 2 not frozen: 3.6
    for fn in (lambda: EX.exam(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet),
               lambda: EX.base_rate(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet),
               lambda: EX.rescore("fwd-1", sealed.s4, MODULES, COUNTS, loader=LATE, now="2027-06-01", log=quiet)):
        with pytest.raises(S.SealedError, match="runs only after both freezes"):
            fn()
    assert EX.main(["exam-md", "--study-dir", str(sealed.s4)]) == 2         # it prints sealed results (3.4)
    assert not (sealed.s4 / EX.FILES["exam"]).exists() and not (sealed.s4 / EX.FILES["md"]).exists()
    _freeze_round2(sealed.r2)
    other = tmp_path / "elsewhere"
    shutil.copytree(sealed.s4, other)
    with pytest.raises(EX.ExamError, match="only to the study folder the guard reads"):
        EX.exam(other, MODULES, COUNTS, loader=LOADER, log=quiet)
    with pytest.raises(EX.ExamError, match="after the verdicts"):
        EX.base_rate(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet)
    real = tmp_path / "real"
    real.mkdir()
    monkeypatch.setattr(D, "REAL_STUDY_DIR", sealed.s4)
    with pytest.raises(D.StudyFolderError, match="market loader"):
        EX.exam(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet)


def test_the_exam_refuses_other_inputs_and_other_code(sealed, tmp_path):
    q = sealed.s4 / SEL.QUAL_FILE
    keep = q.read_bytes()
    q.write_bytes(keep + b"\n")
    with pytest.raises(D2.FrozenInputsError, match="qualification.csv differs"):
        EX.exam(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet)
    q.write_bytes(keep)
    code = tmp_path / "code" / "test_tradeiq3_exam.py"                     # the stubs' file, edited after the freeze
    code.parent.mkdir()
    code.write_text(Path(__file__).read_text() + "\n# edited after the freeze\n")
    edited = {k: SimpleNamespace(**{**vars(m), "__file__": str(code)}) for k, m in MODULES.items()}
    with pytest.raises(D.CodeChangedError, match="test_tradeiq3_exam.py differ"):
        EX.exam(sealed.s4, edited, COUNTS, loader=LOADER, log=quiet)
    with pytest.raises(EX.LookAheadError):
        EX.exam(sealed.s4, edited, COUNTS, workers=1, loader=LOADER, do_base_rate=False, allow_code_change=True,
                log=quiet)
    info = text(sealed.s4, EX.FILES["info"])
    assert set(info.code_changed) == {"test_tradeiq3_exam.py"} and not _b(info.code_as_frozen.iloc[0])
    assert "**Not FINALISTS.md's** (`--allow-code-change`" in (sealed.s4 / EX.FILES["md"]).read_text()
    assert not (sealed.s4 / EX.FILES["results"]).exists()                  # no base rate asked
    with pytest.raises(FileExistsError, match="the exam of record is never overwritten"):
        EX.exam(sealed.s4, MODULES, COUNTS, loader=LOADER, log=quiet)      # other code than the exam of record's


# ───────────────────────────── the champions' exam ─────────────────────────────

def test_the_exam_examines_every_champion_with_its_matched_row(examined, frozen):
    ex = read(examined.dir, EX.FILES["exam"])
    roles = dict((v, r) for r, v in frozen.roles)
    want = set(roles) | {C.matched_id(v) for v in roles}
    assert set(ex.vid) == want
    for vid, g in ex.groupby("vid"):
        s = vid.split("|")[0]
        assert list(g.window) == list(EX.EXAM_WINDOWS[s]), vid             # every exam window of its symbol, in order
        assert set(g.role) == {roles.get(vid, EX.ROLE_MATCHED)}
    m = ex[ex.role == EX.ROLE_MATCHED]
    assert set(m.vid) <= {ST4[GOLD], ST4[BTC]} and (m.verdict == "").all()
    for c in ("net_x15", "net_x2", "net_x0", "x2_same_x2", "r14_per_year_x0", "bh_net", "bh_exposure_matched_net",
              "word_clean", "word_x0", "thin_minimum", "r14_se", "hole_trades", "flagged_trades"):
        assert c in ex.columns, c
    assert (ex.weight == [EX.weight_of(s, w) for s, w in zip(ex.symbol, ex.window)]).all()
    assert list(ex.columns[:10]) == list(D.IDENT_COLS)


def test_the_words_follow_the_legs(examined):
    ex = read(examined.dir, EX.FILES["exam"])
    ok = ex[ex.examinable.map(_b)]
    assert len(ok) == len(ex)                                               # every champion sits every window here
    for r in ok.itertuples(index=False):
        a = bool(r.net > 0 and np.isfinite(r.profit_dd) and r.profit_dd >= 0.5)
        own = r.matched == r.vid
        rel = None if own else bool(np.nan_to_num(r.r14_per_year) >= np.nan_to_num(r.matched_r14_per_year))
        want = ("passes" if a else "fails") if rel is None else (
            "passes" if a and rel else "beats Supertrend, but loses" if rel else
            "makes money, but no better than Supertrend" if a else "fails")
        assert r.word == want, (r.vid, r.window)
        assert _b(r.absolute_leg) == a and (str(r.relative_leg) == "" if own else _b(r.relative_leg) == rel)
    for s in S.SYMBOLS:                                                     # the oracles pass every exam window
        for vid in (ORACLE[s], VST_ORACLE[s], PEEK_PRE[s], POST[s]):
            ws = [w for w in EX.EXAM_WINDOWS[s] if w != "fwd"]
            g = ex[(ex.vid == vid) & ex.window.isin(ws)]
            assert (g.word == EX.PASSES).all() and len(g) == len(ws), vid
            assert ex[(ex.vid == vid) & (ex.window == "fwd")].word.isin(EX.WORDS).all()
    verdict = ex.drop_duplicates("vid").set_index("vid").verdict
    for s in S.SYMBOLS:
        assert verdict[ORACLE[s]] == EX.EXAM_PASS and verdict[VST_ORACLE[s]] == EX.EXAM_PASS
        assert verdict[PEEK_PRE[s]] == EX.VOID and verdict[POST[s]] == EX.VOID
    lab = ex.set_index(["vid", "window"]).labels
    assert EX.NOT_CLEAN in lab[(ST4[GOLD], "e1")] and EX.BASELINE_KNOWN in lab[(ORACLE[GOLD], "e1")]
    assert EX.SHORT in lab[(ORACLE[BTC], "e0")] and EX.SHORT in lab[(ORACLE[BTC], "fwd")]
    assert EX.WEAK_MERGE in lab[(ORACLE[GOLD], "e0")] and EX.WEAK_MERGE not in lab[(ORACLE[GOLD], "e1")]
    assert EX.NOT_CLEAN not in lab[(ST4[GOLD], "e2")]


def test_the_scores_are_the_shims_on_the_data_rules_runs(opened):
    examined = opened
    ex = read(examined.dir, EX.FILES["exam"]).set_index(["vid", "window"])
    r = ex.loc[(ORACLE[GOLD], "e1")]
    runs = S.kept_runs3("2018-11-13", "2021-01-01", ["2019-Q3"])
    assert int(r.n_runs) == 2 and r.runs == "; ".join(f"{a} .. {z}" for a, z in runs)
    assert runs == [("2018-11-13", "2019-07-01"), ("2019-10-01", "2021-01-01")]
    mk = LOADER(GOLD)
    ctx = S.Context3(mk)
    v = C.variant(GOLD, "4H", "pmax", "PMAX")
    exn = build(v, ctx)
    holes = np.asarray([GOLD_GAP, GOLD_HOLE], np.int64)
    sc1 = S.scores_runs3(S.run_runs3(mk, exn, runs, 1.0), inputs=C.score_inputs(exn, holes=holes))
    for k in ("net", "max_dd", "profit_dd", "trades", "r14_per_year", "time_in_mkt", "years", "hole_trades",
              "flagged_trades"):
        assert float(r[k]) == float(sc1[k]), k                              # exact: the same calls, the same runs
    assert float(r.years) == pytest.approx(EX._years(runs)) and float(r.hole_trades) >= 1
    sc0 = S.scores_runs3(S.run_runs3(mk, exn, runs, 0.0), inputs=C.score_inputs(exn, holes=holes))
    assert float(r.net_x0) == float(sc0["net"]) and float(r.net_x0) > float(r.net)      # gross of spread
    bh = read(examined.dir, EX.FILES["bh"])
    b = bh[(bh.symbol == GOLD) & (bh.window == "e1") & (bh.cost == 1.0)].iloc[0]
    want = S.buy_and_hold_runs3(mk, runs, 1.0)
    assert (b.bh_net, b.bh_max_dd, int(b.bh_runs)) == (want["bh_net"], want["bh_max_dd"], 2)
    assert (b.start, b.end) == ("2018-11-13", "2021-01-01")
    assert float(r.bh_net) == want["bh_net"]
    assert float(r.bh_exposure_matched_net) == pytest.approx(float(r.time_in_mkt) * want["bh_net"])
    assert _b(r.edge_over_bh) == (r.word == EX.PASSES and float(r.profit_dd) > float(want["bh_profit_dd"]))
    st = ex.loc[(ST4[GOLD], "e1")]
    assert float(r.matched_r14_per_year) == float(st.r14_per_year)          # the matched row on the same runs
    runs_file = read(examined.dir, EX.FILES["runs"])
    g = runs_file[(runs_file.symbol == GOLD) & (runs_file.window == "e1")]
    assert list(zip(g.start, g.end)) == runs


def test_the_figures_without_hole_and_flagged_trades(examined):
    ex = read(examined.dir, EX.FILES["exam"]).set_index(["vid", "window"])
    r = ex.loc[(ORACLE[GOLD], "e1")]
    assert int(r.dropped_clean) == int(r.dropped_hole_clean) + int(r.dropped_flagged_clean) >= 1
    assert _b(r.reproduced_clean)                                           # the other trades are the same trades
    assert int(r.trades_clean) == int(r.trades) - int(r.dropped_clean)
    assert r.word_clean in EX.WORDS
    for vid, w in ex.index:
        x = ex.loc[(vid, w)]
        if int(x.dropped_clean) == 0:
            assert float(x.net_clean) == float(x.net) and _b(x.reproduced_clean)
    tr = read(examined.dir, EX.FILES["trades"])                             # 3.7: such trades are listed
    one = tr[(tr.vid == ORACLE[GOLD]) & (tr.window == "e1") & (tr.cost == 1.0)]
    h, f = one.across_hole.map(_b), one.holds_flagged.map(_b)
    assert int(h.sum()) == int(r.hole_trades) == int(r.dropped_hole_clean) >= 1
    assert int(f.sum()) == int(r.flagged_trades) and int((f & ~h).sum()) == int(r.dropped_flagged_clean)
    assert set(one.run) == {1, 2}
    md = (examined.dir / EX.FILES["md"]).read_text()
    assert "## The data (PREREG 3.7, information)" in md
    assert ("hold a flagged bar (x1.0): " in md) == bool(f.any())


def test_the_rechecks_catch_the_look_ahead_rows(examined):
    chk = text(examined.dir, EX.FILES["checks"])
    la = chk[chk.check.isin([EX.CUT_CHECK, EX.END_CHECK])]
    bad = la[~la.result.map(_b)]
    champ = bad[bad.scope == "champion"]
    for s in S.SYMBOLS:
        cut = champ[champ.check == EX.CUT_CHECK]
        end = champ[champ.check == EX.END_CHECK]
        assert set(cut[cut.vid == PEEK_PRE[s]].window) == {w for w in EX.CUT_WINDOWS if w in EX.EXAM_WINDOWS[s]}
        assert PEEK_PRE[s] not in set(end.vid) and POST[s] not in set(cut.vid)
        assert set(end[end.vid == POST[s]].window) == {"d", "v", "dv"}
    assert set(champ.vid) == VOID_CHAMPIONS                                 # the oracles and the matched rows pass
    g = la[(la.scope == "champion") & (la.vid == ORACLE[GOLD])]
    assert len(g[g.check == EX.CUT_CHECK]) == 4 and len(g[g.check == EX.END_CHECK]) == 3   # e1's two runs, e2, e0
    assert set(g[(g.check == EX.CUT_CHECK) & (g.window == "e1")].cut) == {"2019-07-01", "2021-01-01"}
    every = bad[bad.scope == "every row"]
    assert {RAND_PEEK[GOLD], RAND_PEEK[BTC]} <= set(every.vid) and set(every.vid) <= {*RAND_PEEK.values(),
                                                                                       *VOID_CHAMPIONS}
    res = read(examined.dir, EX.FILES["results"])
    assert (res[res.vid.isin(RAND_PEEK.values()) & res.examinable.map(_b)].word == EX.VOID).all()
    assert "void (look-ahead)" in examined.error and "exam_checks.csv" in examined.error
    gen = chk[chk.scope == "inputs"]
    assert gen.result.map(_b).all() and len(gen) == 6


def test_the_base_rate_and_its_shares(examined, frozen):
    res = read(examined.dir, EX.FILES["results"])
    br = read(examined.dir, EX.FILES["base"])
    grid = frozen.grid[frozen.grid.symbol.isin(S.SYMBOLS)]
    assert len(res) == sum(len(EX.BASE_WINDOWS[s]) for s in grid.symbol)   # every row, every exam window
    r = res.set_index(["vid", "window"])
    for s in S.SYMBOLS:
        assert r.loc[(PS_ROW[s], "e0"), "word"] == "not examinable (warm-up)" and not _b(r.loc[(PS_ROW[s], "e0"),
                                                                                              "examinable"])
        assert r.loc[(C7_ROW[s], "e1"), "word"] == EX.C7_WORD and r.loc[(C7_ROW[s], "e0"), "word"] in EX.WORDS
        assert r.loc[(C7_ROW[s], "fwd"), "word"] in EX.WORDS                      # 6.10: e0 and the forward windows
    assert EX.SOFT_LEAK in r.loc[(ST4_LO[GOLD], "e1"), "labels"] and EX.NOT_CLEAN in r.loc[(ST4_LO[GOLD], "e1"),
                                                                                            "labels"]
    assert EX.SOFT_LEAK in r.loc[(F1_ROW, "e1"), "labels"]
    for s in S.SYMBOLS:                                       # the COMBO row on ST's 4H signal: 7.6, 11 item 1
        assert EX.NOT_CLEAN in r.loc[(C7_ROW[s], "e1"), "labels"] and EX.NOT_CLEAN not in r.loc[(PS_ROW[s], "e1"),
                                                                                                "labels"]
    qual = pd.read_csv(examined.dir / SEL.QUAL_FILE, keep_default_na=False).set_index("vid")
    for x in br.itertuples(index=False):                                    # the shares, derived here again
        if x.rows.startswith("buy-and-hold"):
            continue
        if x.window == "e1 and e2":
            a = res[(res.symbol == x.symbol) & (res.window == "e1")].set_index("vid").word
            b = res[(res.symbol == x.symbol) & (res.window == "e2")].set_index("vid").word
            words = {v: "passes" if (a[v] == "passes" and b[v] == "passes") else "fails" for v in a.index
                     if a[v] in EX.WORDS and b[v] in EX.WORDS}
        else:
            g = res[(res.symbol == x.symbol) & (res.window == x.window)]
            words = {v: w for v, w in zip(g.vid, g.word) if w in EX.WORDS}
        st, qu = qual.status_7_2, qual.qualifies.map(_b)
        member = {"all rows": lambda v: True, "selectable rows": lambda v: st[v] == "selectable",
                  "VST information rows": lambda v: st[v] == "VST information",
                  "not-eligible rows": lambda v: st[v] == "not eligible", "qualifiers": lambda v: qu[v],
                  "champions": lambda v: _b(qual.champion[v]) or _b(qual.vst_champion[v]),     # 7.6, 7.8
                  "finalists": lambda v: _b(qual.finalist[v]),
                  "selectable qualifiers": lambda v: st[v] == "selectable" and qu[v],
                  "selectable non-qualifiers": lambda v: st[v] == "selectable" and not qu[v]}[x.rows]
        ids = [v for v in words if member(v)]
        n_pass = sum(1 for v in ids if words[v] == "passes")
        assert (int(x.n), int(x.passes)) == (len(ids), n_pass), (x.symbol, x.window, x.rows)
        if ids:
            assert x.passes_share == pytest.approx(n_pass / len(ids))
    for s in S.SYMBOLS:                                      # 7.6, 7.8: the VST information champion is a champion
        x = br[(br.symbol == s) & (br.window == "e1") & (br.rows == "champions")].iloc[0]
        want = {v for _r, v in frozen.roles if v.split("|")[0] == s} - VOID_CHAMPIONS
        assert VST_ORACLE[s] in want and int(x.n) == len(want) and int(x.passes) == len(want), s
    gold_e0 = br[(br.symbol == GOLD) & (br.window == "e0") & (br.rows == "all rows")].iloc[0]
    n_e0 = int(((res.symbol == GOLD) & (res.window == "e0") & res.word.isin(EX.WORDS)).sum())
    voids = {RAND_PEEK[GOLD], PEEK_PRE[GOLD], POST[GOLD]}
    assert set(res[(res.symbol == GOLD) & (res.word == EX.VOID)].vid) == voids
    assert int(gold_e0.n) == n_e0 == len(grid[grid.symbol == GOLD]) - 1 - len(voids)   # PS (warm-up), the voids
    assert int(gold_e0.void) == len(voids)
    bh = br[br.rows.str.startswith("buy-and-hold")]
    assert set(zip(bh.symbol, bh.window)) == {(GOLD, "e1"), (GOLD, "e2"), (GOLD, "e0"), (GOLD, "fwd"),
                                              (GOLD, "e1 and e2"), (BTC, "e1"), (BTC, "e0"), (BTC, "fwd")}
    chk = text(examined.dir, EX.FILES["checks"])
    same = chk[chk.check.str.startswith("the champions' rows of every row's results")]
    assert len(same) == 1 and _b(same.result.iloc[0])
    for w in EX.EXAM_WINDOWS[GOLD]:
        assert (examined.dir / f"trades_exam_{w}.csv.gz").exists()
    for w in EX.EXAM_WINDOWS[GOLD]:                                         # the scored lines, one file a window
        one = read(examined.dir, EX.window_file(w))
        want = res[(res.window == w) & res.examinable.map(_b)]
        assert sorted(one.vid) == sorted(want.vid) and set(one.window) == {w}
        head = list(pd.read_csv(examined.dir / D.RESULTS_FILE, nrows=0).columns)
        assert list(one.columns[:len(head)]) == head                         # results_run.csv's layout first
    again = text(examined.dir, EX.FILES["recheck_run"])
    assert set(again.window) == {"d", "v", "dv"} and len(again) == 3 * len(grid)


def test_exam_md_reports_the_exam(examined):
    md = (examined.dir / EX.FILES["md"]).read_text()
    for s in ("The rule (PREREG 7.6)", "The look-ahead checks (PREREG 7.5 item 2)", "## The verdicts",
              "Void (look-ahead)", "What an exam can show (PREREG 7.8)",
              "The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R.",
              "The base rate (PREREG 7.7, information)", "Does the selection carry out of sample?",
              "The spread of the sealed windows (PREREG 2.4)", "Buy-and-hold beside every verdict",
              "The result code, the versions and the inputs are FINALISTS.md's.", EX.EXAM_PASS):
        assert s in md, s
    for vid in (ORACLE[GOLD], VST_ORACLE[BTC]):
        assert f"`{vid.replace('|', chr(92) + '|')}`" in md
    assert EX.exam_md(examined.dir) == md                                  # from the files alone
    sp = read(examined.dir, EX.FILES["spread"])
    assert set(zip(sp.symbol, sp.start.str[:10])) == {(GOLD, "2018-11-13"), (GOLD, "2017-01-01"),
                                                       (GOLD, "2016-04-01"), (BTC, "2018-11-13"),
                                                       (BTC, "2018-04-01")}


def test_no_recheck_leaves_every_rows_rechecks_out_but_not_the_champions(examined, sealed):
    with pytest.raises(EX.LookAheadError):
        EX.exam(sealed.s4, MODULES, COUNTS, workers=1, loader=LOADER, recheck_every_row=False, log=quiet)
    a = text(examined.dir, EX.FILES["exam"])
    b = text(sealed.s4, EX.FILES["exam"])
    pd.testing.assert_frame_equal(a, b)                                     # 1 or 2 workers, with or without
    chk = text(sealed.s4, EX.FILES["checks"])
    assert not (chk.scope == "every row").any() or set(chk[chk.scope == "every row"].differs) <= {"not run", ""}
    assert (chk.scope == "champion").any() and chk.check.str.contains("switched off").any()
    res = read(sealed.s4, EX.FILES["results"])
    assert set(res[res.word == EX.VOID].vid) == VOID_CHAMPIONS              # the champions' rechecks still count
    assert not res[res.vid.isin(RAND_PEEK.values())].word.eq(EX.VOID).any()   # RAND_PEEK is not caught now
    assert not (sealed.s4 / EX.FILES["recheck_cut"]).exists()
    assert "not run (`--no-recheck`)" in (sealed.s4 / EX.FILES["md"]).read_text()


# ───────────────────────────── a matched row that looks ahead (7.5 item 2, reading 11) ─────────────────────────────

def test_a_peeking_matched_row_is_marked_and_voids_its_champions(planted, frozen):
    ex = read(planted.dir, EX.FILES["exam"])
    chk = text(planted.dir, EX.FILES["checks"])
    la = chk[chk.check.isin([EX.CUT_CHECK, EX.END_CHECK])]
    bad = la[~la.result.map(_b)]
    roles = dict((v, r) for r, v in frozen.roles)
    for s in S.SYMBOLS:
        assert ST4[s] in set(bad[bad.scope == "matched row"].vid)              # the champions' rechecks see it
        m = ex[ex.vid == ST4[s]]
        assert list(m.window) == list(EX.EXAM_WINDOWS[s]) and set(m.role) == {EX.ROLE_MATCHED}
        assert not m.lookahead_ok.map(_b).any()                                 # its own lines say so
        assert m.word.isin(EX.WORDS).all()                                      # its words stay (no verdict)
        champs = [v for v in roles if v.split("|")[0] == s]
        assert champs and {C.matched_id(v) for v in champs} == {ST4[s]}       # the stub's champions: 4H LS rows
        g = ex[ex.vid.isin(champs)]
        assert (g.verdict == EX.VOID).all() and not g.lookahead_ok.map(_b).any()
        assert all(v in planted.error for v in champs) and ST4[s] in planted.error
    assert set(bad.vid) == set(ST4.values()) | VOID_CHAMPIONS                   # the oracles' own rechecks pass
    md = (planted.dir / EX.FILES["md"]).read_text()
    assert "**Void (look-ahead):**" in md and f"`{ORACLE[GOLD].replace('|', chr(92) + '|')}`" in md


def test_a_peeking_matched_row_voids_every_row_of_its_base_rate(planted, frozen):
    res = read(planted.dir, EX.FILES["results"])
    r = res.set_index(["vid", "window"])
    for s in S.SYMBOLS:
        for w in EX.EXAM_WINDOWS[s]:                                            # every examinable window
            assert _b(r.loc[(ORACLE[s], w), "examinable"]), (s, w)
            assert r.loc[(ORACLE[s], w), "word"] == EX.VOID and not _b(r.loc[(ORACLE[s], w), "lookahead_ok"]), w
        g = res[(res.symbol == s) & res.examinable.map(_b)]
        mine = g.vid.map(C.matched_id) == ST4[s]
        assert (g[mine].word == EX.VOID).all() and not g[mine].lookahead_ok.map(_b).any()
        rest = g[~mine]                                                         # ST's 4H LO and 1H rows
        assert len(rest) and set(rest.vid) == {ST4_LO[s], _vid(s, "1H", "ST", "ST")}
        assert rest.word.isin(EX.WORDS).all() and rest.lookahead_ok.map(_b).all()
    br = read(planted.dir, EX.FILES["base"])
    for s in S.SYMBOLS:
        for w in EX.EXAM_WINDOWS[s] + (("e1 and e2",) if s == GOLD else ()):
            x = br[(br.symbol == s) & (br.window == w)].set_index("rows")
            assert (int(x.loc["champions", "n"]), int(x.loc["finalists", "n"])) == (0, 0), (s, w)
            if w != "e1 and e2":
                on = (res.symbol == s) & (res.window == w)
                n_void = int((on & (res.word == EX.VOID)).sum())
                n_4h_ls = int((on & res.examinable.map(_b) & (res.vid.map(C.matched_id) == ST4[s])).sum())
                assert int(x.loc["all rows", "void"]) == n_void == n_4h_ls >= 8, (s, w)
    chk = text(planted.dir, EX.FILES["checks"])
    same = chk[chk.check.str.startswith("the champions' rows of every row's results")]
    assert len(same) == 1 and _b(same.result.iloc[0])                         # the scores agree all the same


# ───────────────────────────── fwd's examinability (3.5 on a window DATA.md does not hold) ─────────────────────────

def test_forward_examinability_reads_zero_volume_and_the_klines(monkeypatch, tmp_path):
    s4, r2 = tmp_path / "s4", tmp_path / "r2"
    s4.mkdir()
    _freeze_round2(r2)
    (s4 / "FINALISTS.md").write_text("x\n")
    (s4 / "FINALISTS.md.sha256").write_text(f"{SEL._sha256(s4 / 'FINALISTS.md')}  FINALISTS.md\n")
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    base = LOADER(BTC)
    m1 = {"t": base.t, "o": base.o, "h": base.h, "l": base.l, "c": base.c, "spread_mean": base.sp, "n": base.n}
    mk = S.TMarket3(BTC, m1, base.end_s)
    kl = {k: np.asarray(x).copy() for k, x in base._binance.items()}
    a, z = S.s_of("2026-11-18"), S.s_of("2026-11-18 12:00")              # twelve hours of volume 0 inside fwd
    kl["volume"][(kl["t"] >= a) & (kl["t"] < z)] = 0.0
    mk._binance, mk.klines = kl, dict(base.klines)
    ctx = S.Context3(mk)
    rows = [C.variant(BTC, "1H", "vst", "VS-T"), C.variant(BTC, "4H", "vst", "VS-T"), C.variant(BTC, "1H", "st", "ST"),
            C.variant(BTC, "4H", "pmax", "PMAX")]
    ids = [v.id for v in rows]
    base_words = {vid: (True, "") for vid in ids}
    f0, f1 = S.window_span3("fwd", BTC)
    got = EX.forward_examinability(ctx, rows, f0, f1, base_words, klines_ok=True)
    assert got[ids[0]] == (False, "not examinable (data)")                  # 12 1H bars >= VST's 10
    assert got[ids[1]] == (True, "") and got[ids[2]] == (True, "") and got[ids[3]] == (True, "")   # 3 4H bars < 10
    got = EX.forward_examinability(ctx, rows, f0, f1, base_words, klines_ok=False)
    assert got[ids[1]] == (False, "not examinable (data)") and got[ids[3]] == (True, "")          # no volume read
    got = EX.forward_examinability(ctx, rows, f0, f1, {**base_words, ids[3]: (False, "not examinable (warm-up)")})
    assert got[ids[3]] == (False, "not examinable (warm-up)")
    chk = EX.klines_check(ctx)                                             # 3.5's rule acts on 11-18, not 2.3's
    assert chk["passes"] and chk["zero_volume_hours_from_2026_11_26"] == 0 and chk["binance_check_passes"]
    late = {k: np.asarray(x).copy() for k, x in base._binance.items()}
    late["volume"][late["t"] >= S.s_of("2026-11-26 06:00")] = 0.0           # BTC's volume after 2026-11-26 is zero
    mk2 = S.TMarket3(BTC, m1, base.end_s)
    mk2._binance, mk2.klines = late, dict(base.klines)
    chk = EX.klines_check(S.Context3(mk2))
    assert not chk["passes"] and chk["binance_check_passes"] and chk["zero_volume_hours_from_2026_11_26"] == 18
    assert EX.klines_check(S.Context3(LOADER(BTC)))["passes"]


# ───────────────────────────── the forward re-scores (3.1) ─────────────────────────────

def _log_rescore(d: Path, window: str) -> None:
    p = d / "DEVIATIONS.md"
    p.write_text((p.read_text() if p.exists() else "# Deviations (stub)\n") +
                 f"\n## 9. The forward re-score {window} (the store refreshed; the data end moved)\n\nstub\n")


def test_the_rescore_is_refused_before_its_date_its_entry_and_its_data(sealed, frozen):
    d = sealed.s4
    with pytest.raises(EX.RescoreError, match="refused before 2027-02-13"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-12 23:59", log=quiet)
    with pytest.raises(EX.RescoreError, match="no heading that names fwd-1"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)
    _log_rescore(d, "fwd-10")                                              # another window's name does not count
    with pytest.raises(EX.RescoreError, match="no heading that names fwd-1"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)
    _log_rescore(d, "fwd-1")
    with pytest.raises(D.DataOrderError, match="fwd-1"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)
    write_data(d, frozen.grid, extra_window="fwd-1")
    with pytest.raises(EX.RescoreError, match="before the window's end"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LOADER, now="2027-02-14", log=quiet)   # the store not refreshed
    with pytest.raises(ValueError, match="one of fwd-1, fwd-2"):
        EX.rescore("fwd", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)
    assert not list(d.glob("rescore_*")) and not list(d.glob("RESCORE_*"))


def test_the_rescore_at_its_date(sealed, frozen):
    d = sealed.s4
    _log_rescore(d, "fwd-1")
    write_data(d, frozen.grid, extra_window="fwd-1")                        # DATA.md's counts of fwd-1 (2.4)
    with pytest.raises(EX.LookAheadError, match="fwd-1"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, workers=1, loader=LATE, now="2027-02-14", log=quiet)
    f = EX._rescore_files("fwd-1")
    rows = read(d, f["rows"])
    roles = dict((v, r) for r, v in frozen.roles)
    assert set(rows.vid) == set(roles) | {C.matched_id(v) for v in roles} and set(rows.window) == {"fwd-1"}
    assert (rows.verdict.astype(str) == "").all() and (rows.weight == "information-weighted").all()
    x = rows.set_index("vid")
    for s in S.SYMBOLS:
        assert x.loc[ORACLE[s], "word"] == EX.PASSES and x.loc[ORACLE[s], "end"] == "2027-02-13"
        assert EX.SHORT in x.loc[ORACLE[s], "labels"]
    chk = text(d, f["checks"])
    cut = chk[chk.check == EX.CUT_CHECK]
    assert len(cut) and set(cut.cut) == {"2027-02-13"} and cut.result.map(_b).all()   # cut at the window's end
    bad = chk[(chk.check == EX.END_CHECK) & ~chk.result.map(_b)]
    assert set(bad.vid) == set(POST.values())                               # d, v, dv on the new data end
    info = text(d, f["info"])
    assert set(info[info.symbol == BTC].klines_check) == {"pass"}
    res = read(d, f["results"])                                             # every row's words there (6.10, 7.7)
    grid = frozen.grid[frozen.grid.symbol.isin(S.SYMBOLS)]
    assert len(res) == len(grid) and set(res.window) == {"fwd-1"}
    assert set(res[res.word == EX.VOID].vid) == set(POST.values())          # the champions' and every row's rechecks
    assert res[res.vid.isin(C7_ROW.values())].word.isin(EX.WORDS).all()     # C7's words on the forward windows
    assert set(read(d, EX.window_file("fwd-1")).vid) == set(res[res.examinable.map(_b)].vid)
    br = read(d, f["base"])
    assert set(br.window) == {"fwd-1"} and (br.rows == "selectable qualifiers").sum() == 2
    same = chk[chk.check.str.startswith("the champions' rows of every row's results")]
    assert len(same) == 1 and _b(same.result.iloc[0])
    every = chk[chk.scope == "every row"]
    assert set(every[every.check == EX.CUT_CHECK].cut) == {"2027-02-13"}
    md = (d / f["md"]).read_text()
    assert "forward re-score `fwd-1`" in md and "information-weighted" in md and "The base rate (PREREG 7.7" in md
    assert not (d / EX.FILES["exam"]).exists()                              # a re-score writes its own files only


SHIM_REL = next(f for f in D.RUN_CODE if Path(f).name == EX.SHIM_NAME)
KEY_NAMES = {"GOLD": GOLD, "BTC": BTC}                     # the shim's dicts are keyed by these names and by strings


def _move_pinned(source: str, new: dict) -> str:
    """The shim's ``source`` with the instants of DATA_END and LAST_TICK entries replaced where they stand (``new``:
    {(name, market): instant}), as an entry of DEVIATIONS.md would move them (2.1); nothing else changes."""
    tree = ast.parse(source)
    lines = source.split("\n")
    edits = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in EX.PINNED:
            for k, x in zip(node.value.keys, node.value.values):
                key = (node.targets[0].id, KEY_NAMES[k.id] if isinstance(k, ast.Name) else k.value)
                if key in new:
                    assert x.lineno == x.end_lineno
                    edits.append((x.lineno - 1, x.col_offset, x.end_col_offset, repr(new[key])))
    assert len(edits) == len(new), "an entry to move is not in the shim"
    for i, a, z, s in sorted(edits, reverse=True):
        lines[i] = lines[i][:a] + s + lines[i][z:]
    return "\n".join(lines)


MOVED = {("DATA_END", GOLD): "2027-05-14", ("DATA_END", BTC): "2027-05-14",
         ("LAST_TICK", GOLD): "2027-05-13 23:59:59.100", ("LAST_TICK", BTC): "2027-05-13 23:59:59.900"}


def test_data_end_moves_reads_only_the_pinned_instants():
    src = (D.REPO_ROOT / SHIM_REL).read_text(encoding="utf-8")
    moved = _move_pinned(src, MOVED)
    got = EX.data_end_moves(src, moved)
    assert got[:2] == [f"DATA_END {GOLD} {S.DATA_END[GOLD]} -> 2027-05-14",
                       f"DATA_END {BTC} {S.DATA_END[BTC]} -> 2027-05-14"]
    assert got[2:] == [f"LAST_TICK {GOLD} {S.LAST_TICK[GOLD]} -> 2027-05-13 23:59:59.100",
                       f"LAST_TICK {BTC} {S.LAST_TICK[BTC]} -> 2027-05-13 23:59:59.900"]
    assert EX.data_end_moves(src, src) == [] and EX.data_end_moves(moved, src) is not None   # either way
    lines = moved.split("\n")
    at = next(i for i, x in enumerate(lines) if x.startswith("HARD_FLOOR"))
    for other in (moved + "\nEXTRA = 1\n",                                              # code elsewhere
                  "\n".join(lines[:at] + ["# a comment line"] + lines[at:]),           # a comment elsewhere
                  _move_pinned(src, {("DATA_END", GOLD): "soon"}),                       # not an instant
                  moved.replace("DATA_END = {GOLD:", "DATA_END = {\"XAUUSDm\":", 1),      # a key written otherwise
                  moved.replace("DATA_END = {", "DATA_END = {**{}, ", 1),                 # not a plain dict display
                  moved + "\nDATA_END = dict(DATA_END)\n"):                             # bound twice
        assert EX.data_end_moves(src, other) is None
    assert EX.git_blob_id(src.encode("utf-8")) == D2.blobs_of([SHIM_REL])["blob " + EX.SHIM_NAME]


def _git_bytes(*args) -> bytes:
    return subprocess.run(["git", *args], cwd=D.REPO_ROOT, capture_output=True, check=True).stdout


def _committed_shim() -> bytes:
    """The shim as committed: its blob is in git's objects, as FINALISTS.md's blob of a real freeze is (read-only)."""
    try:
        return _git_bytes("cat-file", "blob", f"HEAD:{SHIM_REL}")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("no git, or the shim is not committed: a moved data end is checked against git's objects")


def _record_blob(d: Path, name: str, blob: str) -> None:
    """FINALISTS.md and its sha256 with the blob line of ``name`` (the stub froze with FROZEN_RUN_CODE, which leaves
    the shim out), as freeze writes one for every result file."""
    p = d / D.FINALISTS_MD
    lines = [x for x in p.read_text(encoding="utf-8").split("\n") if not x.startswith(f"blob {name} ")]
    at = next(i for i, x in enumerate(lines) if x.startswith("blob "))
    p.write_text("\n".join(lines[:at] + [f"blob {name} {blob}"] + lines[at:]), encoding="utf-8")
    (d / "FINALISTS.md.sha256").write_text(f"{SEL._sha256(p)}  FINALISTS.md\n", encoding="utf-8")


def test_a_rescore_takes_a_moved_data_end_and_no_other_code(sealed, frozen, tmp_path, monkeypatch):
    d = sealed.s4
    shim = _committed_shim()
    _record_blob(d, EX.SHIM_NAME, EX.git_blob_id(shim))
    code = tmp_path / "code" / EX.SHIM_NAME                  # the shim with its data ends moved for the re-score (2.1)
    code.parent.mkdir()
    code.write_text(_move_pinned(shim.decode("utf-8"), MOVED), encoding="utf-8")
    monkeypatch.setattr(D, "RUN_CODE", FROZEN_RUN_CODE + (str(code),))
    assert S.both_frozen() and SEL.read_frozen(d).blobs["blob " + EX.SHIM_NAME] == EX.git_blob_id(shim)
    with pytest.raises(D.CodeChangedError, match=f"{EX.SHIM_NAME} differ"):
        EX.exam(d, MODULES, COUNTS, loader=LOADER, log=quiet)          # the exam's fwd ends at the frozen data end
    _log_rescore(d, "fwd-1")
    write_data(d, frozen.grid, extra_window="fwd-1")
    with pytest.raises(EX.LookAheadError, match="fwd-1"):               # POST, as at the re-score's date above
        EX.rescore("fwd-1", d, MODULES, COUNTS, workers=1, loader=LATE, do_base_rate=False, now="2027-02-14",
                   log=quiet)
    f = EX._rescore_files("fwd-1")
    info = text(d, f["info"])
    want = EX.data_end_moves(shim.decode("utf-8"), code.read_text(encoding="utf-8"))
    moved = want[0]
    assert len(want) == 4 and moved.startswith(f"DATA_END {GOLD} ") and moved.endswith(" -> 2027-05-14")
    assert set(info.code_changed) == {""} and info.code_as_frozen.map(_b).all() and info.data_end_moved.map(_b).all()
    assert set(info.data_end_changed) == {"; ".join(want)}
    assert set(info["blob " + EX.SHIM_NAME]) == {EX.git_blob_id(code.read_bytes())}
    chk = text(d, f["checks"])
    gen = chk[chk.scope == "inputs"].set_index("check")
    assert gen.result.map(_b).all() and moved in gen.loc[EX.DATA_END_CHECK, "differs"]
    md = (d / f["md"]).read_text()
    assert "**Not FINALISTS.md's**" not in md and "The shim's pinned data ends were moved" in md and moved in md
    assert "The result code, the versions and the inputs are FINALISTS.md's." in md
    lines = code.read_text(encoding="utf-8").split("\n")                # and any other edit of it is other code
    at = next(i for i, x in enumerate(lines) if x.startswith("HARD_FLOOR"))
    code.write_text("\n".join(lines[:at] + ["# edited after the freeze"] + lines[at:]), encoding="utf-8")
    with pytest.raises(D.CodeChangedError, match="outside the instants of DATA_END and LAST_TICK"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)
    stray = shim + b"\n# a frozen shim this repository never stored\n"   # FINALISTS.md's blob not in git's objects
    _record_blob(d, EX.SHIM_NAME, EX.git_blob_id(stray))
    code.write_text(_move_pinned(stray.decode("utf-8"), MOVED), encoding="utf-8")
    with pytest.raises(D.CodeChangedError, match="not in this repository's git objects"):
        EX.rescore("fwd-1", d, MODULES, COUNTS, loader=LATE, now="2027-02-14", log=quiet)


def test_the_rescore_reports_an_adverse_finalist_first(tmp_path):
    rows = pd.DataFrame([{"symbol": GOLD, "role": SEL.ROLE_FINALIST, "vid": ORACLE[GOLD], "trades": 12, "net": -5.0,
                          "profit_dd": -0.2, "r14_per_year": -1.0, "matched_r14_per_year": 0.5, "word": EX.FAILS,
                          "word_x0": EX.FAILS, "bh_net": 3.0, "bh_profit_dd": 0.4, "labels": EX.SHORT},
                         {"symbol": BTC, "role": SEL.ROLE_CHAMPION, "vid": ORACLE[BTC], "trades": 9, "net": 5.0,
                          "profit_dd": 1.2, "r14_per_year": 1.0, "matched_r14_per_year": 0.5, "word": EX.PASSES,
                          "word_x0": EX.PASSES, "bh_net": 3.0, "bh_profit_dd": 0.4, "labels": EX.SHORT}])
    rows.to_csv(tmp_path / EX._rescore_files("fwd-2")["rows"], index=False)
    md = EX.rescore_md(tmp_path, "fwd-2")
    first = md.index("the only fully clean test went against these finalists")
    assert first < md.index("information-weighted") and f"`{ORACLE[GOLD]}`" in md[first:first + 400]
    assert f"`{ORACLE[BTC]}`" not in md[first:md.index("information-weighted")]


# ───────────────────────────── the command line and the static scan ─────────────────────────────

def test_the_command_line(examined, sealed, monkeypatch, capsys):
    out = sealed.s4
    (out / EX.FILES["md"]).unlink(missing_ok=True)
    shutil.copy(examined.dir / EX.FILES["exam"], out / EX.FILES["exam"])
    assert EX.main(["exam-md", "--study-dir", str(out)]) == 0 and (out / EX.FILES["md"]).exists()
    assert EX.main(["rescore", "fwd-1", "--study-dir", str(out), "--rules", __file__]) == 2
    assert "RescoreError: rescore fwd-1: refused before" in capsys.readouterr().err
    assert EX.main(["exam", "--rules", __file__]) == 2
    assert "--rules is for tests" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        EX.main(["exam", "--workers", "3", "--study-dir", str(out)])


def test_the_exam_module_and_its_tests_pass_the_static_scan():
    for rel in ("backtesting/research/tradeiq3_exam.py", "tests/test_tradeiq3_exam.py"):
        found = STATIC.scan(rel).findings
        assert not found, "\n".join(map(str, found))


def test_cut_markets_get_the_full_markets_vs_p_rates():
    """PREREG 6.7 and 7.5 item 2: a VS-P row keeps each flip with p from dv; a market cut at an exam window's end
    does not hold dv, so the exam gives the cut Context the full market's rates (tradeiq3_rules_vst's reading V6 (f))
    and the recheck compares the same row. Synthetic hourly gold from 2020-12-01 to the end of dv; no real data."""
    import math as _m
    import numpy as _np
    from backtesting.research import tradeiq3_market as _S, tradeiq3_rules_common as _C, tradeiq3_rules_vst as _RV
    t0 = int(pd.Timestamp("2020-12-01", tz="UTC").timestamp())
    t = t0 + 3600 * _np.arange(int((pd.Timestamp("2026-11-12 23:00", tz="UTC").timestamp() - t0) // 3600) + 1)
    rng = _np.random.default_rng(7)
    x = (t - t[0]) / 86400.0
    c = 2000.0 + 60.0 * _np.sin(2 * _m.pi * x / 23.0) + 25.0 * _np.sin(2 * _m.pi * x / 4.3) + _np.cumsum(
        rng.normal(0.0, 0.5, len(t)))
    o = _np.concatenate(([c[0]], c[:-1]))
    mk = _S.TMarket3("XAUUSDm", {"t": t.astype(_np.int64), "o": o, "h": _np.maximum(o, c) + 0.3,
                                 "l": _np.minimum(o, c) - 0.3, "c": c, "spread_mean": _np.full(len(t), 0.2),
                                 "n": rng.integers(1, 60, len(t)).astype(_np.float64)},
                     end_s=_S.s_of("2026-11-13 00:00"))      # the market holds all of dv (its end at dv's end)
    full = _S.Context3(mk)
    rows = [("vst", v) for v in _RV.variants("XAUUSDm")             # 1H and 4H: hourly bars make no 1D bar
            if (v.params or {}).get("rule") == "VS-P" and v.tf in ("1H", "4H")]
    assert rows, "the grid has VS-P rows on gold"
    cut = _S.Context3(_C.cut_market(mk, "2023-01-01 00:00"))
    tf, vol = rows[0][1].tf, rows[0][1].params.get("volume", "auto")
    with pytest.raises(ValueError):
        _RV.placebo_rates(cut, tf, vol)              # a cut market holds no dv: the module refuses by itself
    EX._give_placebo_rates(full, cut, rows + [("st", rows[0][1])])
    for _key, v in rows:
        vol = v.params.get("volume", "auto")
        assert tuple(_RV.placebo_rates(cut, v.tf, vol)) == tuple(_RV.placebo_rates(full, v.tf, vol))


def test_the_placebo_hook_gives_the_rates_after_a_cache_clear():
    """Entry 12: ``_job`` clears the Context's cache after every module, so a cut job gives VS-P's rates through the
    ``before_warm`` hook, right before each module's warm. After a clear, the hook gives them again."""
    import numpy as _np
    from backtesting.research import tradeiq3_market as _S, tradeiq3_rules_common as _C, tradeiq3_rules_vst as _RV
    t0 = int(pd.Timestamp("2020-12-01", tz="UTC").timestamp())
    t = t0 + 3600 * _np.arange(int((pd.Timestamp("2026-11-12 23:00", tz="UTC").timestamp() - t0) // 3600) + 1)
    rng = _np.random.default_rng(8)
    c = 2000.0 + 50.0 * _np.sin(2 * _np.pi * (t - t[0]) / 86400.0 / 11.0) + _np.cumsum(rng.normal(0.0, 0.5, len(t)))
    o = _np.concatenate(([c[0]], c[:-1]))
    mk = _S.TMarket3("XAUUSDm", {"t": t.astype(_np.int64), "o": o, "h": _np.maximum(o, c) + 0.3,
                                 "l": _np.minimum(o, c) - 0.3, "c": c, "spread_mean": _np.full(len(t), 0.2),
                                 "n": rng.integers(1, 60, len(t)).astype(_np.float64)},
                     end_s=_S.s_of("2026-11-13 00:00"))
    full = _S.Context3(mk)
    vsp = [v for v in _RV.variants("XAUUSDm") if (v.params or {}).get("rule") == "VS-P" and v.tf in ("1H", "4H")]
    cut = _S.Context3(_C.cut_market(mk, "2023-01-01 00:00"))
    hook = EX._placebo_hook(full)
    hook("vst", cut, vsp)
    cut.cache.clear()                                   # what _job does after the module before
    with pytest.raises(ValueError):
        _RV.placebo_rates(cut, vsp[0].tf, vsp[0].params.get("volume", "auto"))
    hook("st", cut, vsp)                                # another module's rows: nothing is given
    with pytest.raises(ValueError):
        _RV.placebo_rates(cut, vsp[0].tf, vsp[0].params.get("volume", "auto"))
    hook("vst", cut, vsp)
    for v in vsp:
        vol = v.params.get("volume", "auto")
        assert tuple(_RV.placebo_rates(cut, v.tf, vol)) == tuple(_RV.placebo_rates(full, v.tf, vol))
