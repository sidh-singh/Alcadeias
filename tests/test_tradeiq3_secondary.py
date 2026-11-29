"""
Study 4's secondary checks (``backtesting/research/tradeiq3_secondary.py``): multiple testing and the cumulative count
(PREREG 7.9), the placebo entries and the transfer check (7.10), and the comparison tables of 9.1 with 7.12's pairs,
wins and words. No real market data is read: every test builds a stub study in a temporary folder (a stub grid of the
plan's tokens, stub results in the driver's formats, DATA.md's files in tradeiq3_data's layout, and, where a sealed
window is scored, FINALISTS.md and round 2's FINALISTS.md with matching sha256 files in the folders the guard reads),
on synthetic markets of one bar an hour. The stub rows are NOT study 4 rules: their events are seeded draws through
the plan's protocol (``tradeiq3_rules_common.exec_of``). The driver's default loader, its discovery of the real rule
modules and this module's default loader raise; the code identity leaves out the study 4 files other workflows edit.

* 7.9: silver's deflated Sharpe transcribed verbatim (syntax trees compared with silver's source), the bootstrap with
  the plan's settings reproducing silver's SPA (its code transcribed here, also compared), the universes and the two
  benchmarks, duplicates counted once, the deflated Sharpe of the best row and the finalists against an independent
  computation, and the cumulative count from stub files and from the earlier studies' real count files.
* 7.10, the placebo: the seeds, the pool of bars, the holding, the stop of each stop rule, the time exit, every trade
  run as if alone, the p-value (a tie counts as at or above), the data rule's runs; the placebo with e0, e1, e2 and
  fwd-1 refused through the command and through the shim's guarded entry points (and fwd-1's market past 2026-11-13
  not loaded) while either FINALISTS.md is missing or does not match, and open once both match, fwd-1 at its re-score
  (3.3); the exam first, results_run.csv's and the exam's own totals beside the real trades' (a difference reported),
  a void champion noted; the files merged across calls.
* 7.10, the transfer check: the transferred rows and their matched rows, the later start where the warm-up does not
  fit, the silver label, the trades that hold a flagged bar, the verdict, a void champion noted, DATA.md part 1's
  quarters required and checked against its runs, results_tr.csv's line per start, the refusals.
* 7.5 item 3: other code or versions (a version FINALISTS.md does not record included) refused unless allowed and
  then recorded (in secondary_info.csv and on each placebo line); a code file edited while a command runs, after its
  last symbol or market included, stops it before anything is written; a FINALISTS.md without sha256 lines refused.
* 7.12 and 9.1: every kind of pair (the controls, the exits, C1's extras, C7's rows and the plans included), the
  combinations' K as one comparison, the wins (strict; a P/DD that does not exist left out), the words per symbol, per
  timeframe and per script, dv beside them, e1 and e2 only after both freezes and without the rows the exam made void.
* The command line, the constants of the plan, when the readings are logged, and the static scan of PREREG 3.3 on
  these two files.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import json
import math
import sys
import zlib
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace
from typing import Tuple

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq as T1
from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_secondary as SEC
from backtesting.research import tradeiq3_select as SEL
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SILVER_PY = ROOT / "backtesting" / "research" / "silver.py"
GOLD, BTC = S.GOLD, S.BTC
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
DAY, HOUR = 86400, 3600
STEP = HOUR                           # one synthetic "M1" bar an hour
N_MAX = 100_000                       # the seeded streams' length (more bars than any series here)
P_EVENT = 0.05                        # the stub rows' events per 4H bar


def quiet(*_a, **_k):
    pass


def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


# ───────────────────────────── the stub rows (the plan's tokens; NOT study 4 rules) ─────────────────────────────

def _row(symbol, tf, module, rule, side="LS", filt="F0", exit="X0", stop="S2", **kw):
    return C.variant(symbol, tf, module, rule, side, filt, exit, stop, **kw)


def _rows(symbol: str, key: str):
    if symbol not in S.SYMBOLS:
        return []
    s = symbol
    return {
        "st": [_row(s, "4H", "st", "ST"), _row(s, "4H", "st", "ST", "LO"), _row(s, "4H", "st", "ST", filt="E200"),
               _row(s, "4H", "st", "ST", filt="F1"), _row(s, "4H", "st", "ST", filt="ADX20"),
               _row(s, "4H", "st", "ST", filt="D50"), _row(s, "4H", "st", "ST", filt="STH"),
               _row(s, "4H", "st", "ST", exit="XT2"), _row(s, "4H", "st", "ST-SAR", stop="S0"),
               _row(s, "4H", "st", "ST-PINE"), _row(s, "4H", "st", "ST", stop="SA", status="sensitivity")],
        "ppst": [_row(s, "4H", "ppst", "PP"), _row(s, "4H", "ppst", "PP", filt="E200"),
                 _row(s, "4H", "ppst", "PP-SAR", stop="S0")],
        "rmi": [_row(s, "4H", "rmi", "RMI"), _row(s, "4H", "rmi", "RMI-R")],
        "pmax": [_row(s, "4H", "pmax", "PMAX"), _row(s, "4H", "pmax", "PMAX", "LO"),
                 _row(s, "4H", "pmax", "PMAX", filt="D50"), _row(s, "4H", "pmax", "PMAX", "LO", filt="D50")],
        "smb": [_row(s, "4H", "smb", "SMB"), _row(s, "4H", "smb", "SMB", filt="VOL"),
                _row(s, "4H", "smb", "SMB-X1", exit="XP", stop="SP")],
        "vst": [_row(s, "4H", "vst", "VS-T")],
        "combo": [_row(s, "4H", "combo", "PMAX", filt="AG-PPST", signal="pmax"),
                  _row(s, "4H", "combo", "ST", filt="HF200", signal="st"),
                  _row(s, "4H", "combo", "SMB", exit="XAT", signal="smb")],
    }[key]


def _stream(key: str, n: int) -> np.ndarray:
    """A seeded draw per bar position from a stream of fixed length (a cut market sees the same draws)."""
    if n > N_MAX:
        raise ValueError(f"{n} bars: more than the stream ({N_MAX})")
    return np.random.default_rng(int(hashlib.sha256(key.encode()).hexdigest()[:12], 16)).random(N_MAX)[:n]


def build(v, ctx):
    """The row's Exec through the plan's protocol (``exec_of``) on seeded events: buy where the draw is below
    P_EVENT / 2, sell where it lies in [P_EVENT / 2, P_EVENT); XAT on an EMA(20), XP / SP on a plan 2 x ATR(14) / 3 x
    ATR(14) from the close, SA on ATR(10)."""
    b = ctx.bars(v.tf)
    u = _stream(v.id + "|events", len(b))
    buy, sell = u < P_EVENT / 2, (u >= P_EVENT / 2) & (u < P_EVENT)
    p, kw = v.params, {}
    a = np.asarray(ctx.atr(v.tf, 14), np.float64)
    if p["exit"] == "XAT":
        kw["at_line"] = np.asarray(I.ema(b.c, 20, seed="first"), np.float64)
    if p["exit"] == "XP":
        d = np.where(buy, 1.0, np.where(sell, -1.0, np.nan))
        kw["plan"] = C.Plan(stop=b.c - 2.0 * a * d, target=b.c + 3.0 * a * d)
    if p["stop"] == "SA":
        kw["sa_atr"] = np.asarray(ctx.atr(v.tf, 10), np.float64)
    return C.exec_of(ctx, v, buy, sell, **kw)


def _module(key: str) -> SimpleNamespace:
    return SimpleNamespace(variants=lambda symbol: _rows(symbol, key), build=build,
                           describe=lambda v: f"STUB {v.id} (seeded events; not a rule)", __file__=__file__)


KEYS = ("st", "ppst", "rmi", "pmax", "smb", "vst", "combo")
MODULES = {k: _module(k) for k in KEYS}
TABLE = (("st", "ST", "eligible", 10, 10, "stub"), ("st", "ST", "sensitivity", 1, 1, "stub"),
         ("ppst", "PPST", "eligible", 3, 3, "stub"), ("rmi", "RMI", "eligible", 2, 2, "stub"),
         ("pmax", "PMAX", "eligible", 4, 4, "stub"), ("smb", "SMB", "eligible", 3, 3, "stub"),
         ("vst", "VST", "VST information", 1, 1, "stub"), ("combo", "COMBO", "eligible", 3, 3, "stub"))
COUNTS = D.counts_of(TABLE, (), ())
HOLES = None


def vid(symbol, family, rule, side="LS", filt="F0", exit="X0", stop="S2", tf="4H"):
    return C.make_id(symbol, tf, family, rule, side, filt, exit, stop)


# ───────────────────────────── synthetic markets ─────────────────────────────

PRICE = {GOLD: (1300.0, 0.002, 0.25), BTC: (12000.0, 0.006, 15.0), "XAGUSDm": (17.0, 0.003, 0.02),
         "AUDUSDm": (0.72, 0.0008, 0.00012), "NZDUSDm": (0.66, 0.0008, 0.00015), "USDCADm": (1.31, 0.0008, 0.00015),
         "USDCHFm": (0.92, 0.0008, 0.00015), "US30m": (27000.0, 0.002, 2.0)}
SPAN = {GOLD: ("2016-01-04", "2026-11-13"), BTC: ("2018-01-01", "2026-11-13"),
        **{s: ("2020-06-01", "2026-11-13") for s in ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm")},
        "US30m": ("2020-11-01", "2026-11-13")}   # US30m late: a 200-bar EMA on 4H does not fit by 2021-01-01


def m1_bars(symbol: str, spike_at=None, end=None) -> dict:
    """Seeded hourly bars to ``end`` (default the symbol's SPAN end): BTC around the clock; the others in gold's week
    (Sunday 22:00 to Friday 21:00 UTC, without the daily hour 21:00-22:00); a quiet random walk (no flagged bar),
    unless ``spike_at`` (an M1 index) puts the bid high 5% above the previous close there."""
    rng = np.random.default_rng(int(hashlib.sha256(symbol.encode()).hexdigest()[:8], 16))
    a, z = SPAN[symbol][0], SPAN[symbol][1] if end is None else end
    t = np.arange(S.s_of(a), S.s_of(z), STEP, dtype=np.int64)
    if symbol != BTC:
        hour = (t % DAY) // HOUR
        weekday = ((t // DAY) + 4) % 7                      # 0 = Sunday
        t = t[(weekday != 6) & ~((weekday == 0) & (hour < 22)) & ~((weekday == 5) & (hour >= 21)) & (hour != 21)]
    p0, vol, spread = PRICE[symbol]
    n = len(t)
    c = p0 * np.exp(np.cumsum(rng.normal(0.00001, vol, n)))
    o = np.concatenate(([p0], c[:-1]))
    h = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.3 * vol, n)))
    lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.3 * vol, n)))
    if spike_at is not None:
        h[spike_at] = c[spike_at - 1] * 1.05
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": spread * (1.0 + 0.3 * rng.random(n)),
            "n": rng.integers(5, 60, n).astype(np.float64)}


_MARKETS: dict = {}


def market(symbol: str, spike_at=None, end=None) -> S.TMarket3:
    """The synthetic market of ``symbol`` (cached) to ``end`` (default its SPAN end), a TMarket3 through the shim's
    load guard: a transfer market, or one past 2026-11-13, only after both freezes (the tmp ones); the guard is passed
    again at every tbars call and entry point, so a cached market opens nothing. BTC carries synthetic Binance klines,
    as load3 sets them."""
    key = (symbol, spike_at, end)
    if key not in _MARKETS:
        z = SPAN[symbol][1] if end is None else end
        m1 = m1_bars(symbol, spike_at, end)
        mk = S.TMarket3(symbol, m1, S.s_of(z))
        if symbol == BTC:
            hours = np.arange(S.s_of(SPAN[BTC][0]), S.s_of(z), HOUR, dtype=np.int64)
            vol = 40.0 + 30.0 * np.random.default_rng(20180101).random(len(hours))
            mk._binance = {"t": hours, "volume": vol, "off_hour": np.zeros(len(hours), bool)}
            mk.klines = {"root": "synthetic", "last_day": "2026-11-12"}
        _MARKETS[key] = mk
    return _MARKETS[key]


def LOADER(symbol: str, end=None) -> S.TMarket3:                    # noqa: N802 - the driver's loader(symbol, end)
    return market(symbol)


# ───────────────────────────── the stub study ─────────────────────────────

@pytest.fixture(autouse=True)
def sealed(tmp_path, monkeypatch):
    """The guard reads empty tmp folders; real market data and the real rule modules cannot be reached; the code
    identity is the frozen harness, the drivers and the stubs (tests/test_tradeiq3.py's seal)."""
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", s4)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    monkeypatch.setattr(D, "port_files", lambda: [])
    monkeypatch.setattr(D, "rule_files", lambda: [])
    monkeypatch.setattr(D, "RUN_CODE", FROZEN_RUN_CODE)
    for name in ("_load_default", "binance_identity", "store_spans"):
        monkeypatch.setattr(D, name, _real)
    monkeypatch.setattr(D, "find_modules", _rules)
    monkeypatch.setattr(SEC, "_load_default", _real)
    return SimpleNamespace(s4=s4, r2=r2)


def the_grid() -> pd.DataFrame:
    g, _pairs = D.checked_grid(MODULES, COUNTS)
    return g


def write_grid(d: Path) -> pd.DataFrame:
    g = the_grid()
    D.write_csv(g, Path(d) / D.GRID_FILE)
    return g


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze(sealed, roles, blobs=None, inputs=None, round2=True, env=None, modules=None) -> SEL.Frozen:
    """FINALISTS.md in the study folder the guard reads (its roles, the code blobs of ``modules`` (the stubs) and the
    versions (``env``: other env lines), the sha256 of ``inputs``, by default every one of run's and select's files
    the folder holds, as select's freeze records them) with its sha256, and round 2's; returns it parsed."""
    snap = D.CodeSnapshot.take(MODULES if modules is None else modules)
    bl = {k: snap.blobs[k] for k in snap.result_keys()} if blobs is None else blobs
    if inputs is None:
        inputs = [n for n in SEC.FROZEN_INPUTS if (sealed.s4 / n).exists()]
    lines = ["# FINALISTS.md (a test's)", "", "```text"] + [f"{r} {v}" for r, v in roles] + ["```", "", "```text"]
    lines += [f"sha256 {n} {_sha(sealed.s4 / n)}" for n in inputs]
    lines += [f"{k} {v}" for k, v in (snap.env if env is None else env).items()]
    lines += [f"{k} {v}" for k, v in bl.items()] + ["```", ""]
    f = sealed.s4 / SEL.FINALISTS_MD
    f.write_text("\n".join(lines), encoding="utf-8")
    (sealed.s4 / (SEL.FINALISTS_MD + ".sha256")).write_text(f"{_sha(f)}  FINALISTS.md\n", encoding="utf-8")
    if round2:
        g = sealed.r2 / "FINALISTS.md"
        g.write_text("# round 2's FINALISTS.md (a test's)\n", encoding="utf-8")
        (sealed.r2 / "FINALISTS.md.sha256").write_text(f"{_sha(g)}  FINALISTS.md\n", encoding="utf-8")
    assert S.frozen() and (S.both_frozen() == round2)
    return SEL.read_frozen(sealed.s4)


ROW_COLUMNS = ("symbol", "vid", "module", "family", "script", "status", "matched_id", "window", "examinable",
               "reason", "word", "detail")
RUN_COLUMNS = ("symbol", "window", "run", "start", "end", "start_s", "end_s", "first_m1", "window_start",
               "window_end", "quarters", "quarters_kept", "examinable_data", "rule")


def write_data(d: Path, grid: pd.DataFrame, runs=None, not_examinable=None, windows=("dv", "e1", "e2", "e0")):
    """DATA.md's files in tradeiq3_data's layout for the stub grid: data_runs.csv (each window one run unless ``runs``
    {(symbol, window): [(start, end), ...]} says otherwise) and data_rows.csv (every row examinable on every window
    of its symbol, except ``not_examinable`` {(vid, window): reason})."""
    runs, ne = dict(runs or {}), dict(not_examinable or {})
    rr, rows = [], []
    for s in S.SYMBOLS:
        for w in windows:
            if s not in S.WINDOWS.get(w, {}):
                continue
            a, z = S.window_span3(w, s)
            for k, (x, y) in enumerate(runs.get((s, w), [(a, z)]), 1):
                rr.append({"symbol": s, "window": w, "run": k, "start": x, "end": y, "start_s": S.s_of(x),
                           "end_s": S.s_of(y), "first_m1": "", "window_start": a, "window_end": z, "quarters": "",
                           "quarters_kept": "", "examinable_data": True, "rule": "test"})
    for r in grid[grid.symbol.isin(S.SYMBOLS)].itertuples(index=False):
        for w in windows:
            if r.symbol not in S.WINDOWS.get(w, {}):
                continue
            why = ne.get((r.vid, w))
            rows.append({"symbol": r.symbol, "vid": r.vid, "module": r.module, "family": r.family, "script": r.script,
                         "status": r.status, "matched_id": r.matched, "window": w, "examinable": why is None,
                         "reason": why or "", "word": "" if why is None else f"not examinable ({why})", "detail": ""})
    pd.DataFrame(rr, columns=list(RUN_COLUMNS)).to_csv(Path(d) / DATA.FILES["runs"], index=False)
    pd.DataFrame(rows, columns=list(ROW_COLUMNS)).to_csv(Path(d) / DATA.FILES["rows"], index=False)


def write_transfer_data(d: Path, markets, deficient=None) -> None:
    """DATA.md part 1's files for the transfer markets on tr (as part 1 writes them after both freezes): their runs,
    their quarters (``deficient`` {market: ['YYYY-Qn', ...]}) and no hole."""
    deficient = dict(deficient or {})
    runs = pd.read_csv(Path(d) / DATA.FILES["runs"], dtype=str, keep_default_na=False) \
        if (Path(d) / DATA.FILES["runs"]).exists() else pd.DataFrame(columns=list(RUN_COLUMNS))
    rr, qq = [], []
    for m in markets:
        a, z = S.window_span3("tr", m)
        bad = deficient.get(m, [])
        for k, (x, y) in enumerate(S.kept_runs3(a, z, bad), 1):
            rr.append({"symbol": m, "window": "tr", "run": k, "start": x, "end": y, "start_s": S.s_of(x),
                       "end_s": S.s_of(y), "examinable_data": bool(S.examinable_data3(a, z, bad)), "rule": "test"})
        qq += [{"symbol": m, "window": "tr", "quarter": q, "deficient": q in bad}
               for q, _x, _y in S.window_quarters3(a, z)]
    pd.concat([runs, pd.DataFrame(rr).astype(str)], ignore_index=True).to_csv(Path(d) / DATA.FILES["runs"],
                                                                             index=False)
    pd.DataFrame(qq).to_csv(Path(d) / DATA.FILES["quarters"], index=False)
    pd.DataFrame(columns=["symbol", "start", "end", "start_s", "end_s", "seconds"]).to_csv(
        Path(d) / DATA.FILES["holes"], index=False)


def write_exam(d: Path, roles, void=(), scores: bool = True, windows=("e1", "e2", "e0"), name=None,
               mk_of=None) -> pd.DataFrame:
    """exam.csv in tradeiq3_exam's layout for the rows of ``roles`` (and EXAM.md beside it): one line per row and exam
    window of its symbol (e1, e2 for gold, e0), examinable where data_rows.csv says so, with ``scores`` the total R14
    at x1.0 of the row's Exec on the window's runs through the shim (``scores_runs3``, as the exam scores it; after
    both freezes); the rows of ``void`` with the verdict 'void (look-ahead)' and lookahead_ok False (their words stay,
    as the exam keeps them). ``name``: a re-score's rescore_<w>.csv instead, on its ``windows``, with no verdict (the
    exam writes none there) and no EXAM.md; ``mk_of``: the market of a symbol (default ``market``)."""
    name = SEC.EXAM_CSV if name is None else name
    mk_of = market if mk_of is None else mk_of
    rescore = name != SEC.EXAM_CSV
    rows = []
    for role, v_id in roles:
        v = _champ(v_id)
        s = v.symbol
        mk = mk_of(s) if scores else None
        ex = build(v, S.Context3(mk)) if scores else None
        for w in windows:
            if s not in S.WINDOWS.get(w, {}):
                continue
            ok, word = DATA.row_examinable(v_id, w, out=d)
            r14 = np.nan
            if ok and scores:
                r14 = S.scores_runs3(S.run_runs3(mk, ex, DATA.kept_runs(s, w, out=d), 1.0))["r14_total"]
            verdict = "" if rescore else SEL.VOID if v_id in set(void) else "passes the exam"
            rows.append({"vid": v_id, "symbol": s, "window": w, "role": role, "examinable": ok,
                         "word": "passes" if ok else word, "verdict": verdict, "lookahead_ok": v_id not in set(void),
                         "r14_total": r14})
    df = pd.DataFrame(rows)
    D.write_csv(df, Path(d) / name)
    if not rescore:
        (Path(d) / SEC.EXAM_MD).write_text("# the exam (a test's)\n", encoding="utf-8")
    return df


def _metrics_of(wk: np.ndarray) -> dict:
    """study 1's weekly columns (tradeiq_market.metrics): the raw Sharpe (ddof 1), skewness, kurtosis (Pearson)."""
    sd = float(np.std(wk, ddof=1)) if len(wk) > 2 else 0.0
    sr = float(np.mean(wk) / sd) if sd > 0 else 0.0
    s = pd.Series(wk)
    return {"sr_w_raw": sr, "sharpe_w": sr * math.sqrt(52.0), "skew_w": float(s.skew()), "kurt_w": float(s.kurt() + 3),
            "weeks": int(len(wk))}


WEEKS = 120


def stub_results(d: Path, grid: pd.DataFrame, dup_of=None, finalists=(), selectable=None) -> dict:
    """run's and select's files of a stub study: weekly_run.csv.gz (seeded weekly P/L on dv; a duplicate repeats its
    original's), results_run.csv (d, v and dv; dv's weekly columns from the weekly file, as study 1's metrics computes
    them) and qualification.csv (status_7_2, duplicate_of, mt_once, finalist and champion_rank)."""
    dup_of = dict(dup_of or {})
    g = grid[grid.symbol.isin(S.SYMBOLS)].reset_index(drop=True)
    weeks = [str(S.utc(S.s_of("2021-01-02") + 7 * DAY * k)) for k in range(WEEKS)]
    rng = np.random.default_rng(20261129)
    pnl = {}
    for r in g.itertuples(index=False):
        pnl[r.vid] = np.round(rng.normal(0.4 + 0.2 * rng.random(), 3.0, WEEKS), 6)
    for a, b in dup_of.items():
        pnl[a] = pnl[b].copy()
    wk = pd.DataFrame([{"vid": v, "window": "dv", "week_start": w, "pnl": x, "pnl_x15": x - 0.1, "pnl_x2": x - 0.2}
                       for v, xs in pnl.items() for w, x in zip(weeks, xs)])
    D.write_csv(wk, Path(d) / D.WEEKLY_FILE)
    rows = []
    for r in g.itertuples(index=False):
        for w in ("d", "v", "dv"):
            base = {c: getattr(r, c) for c in D.IDENT_COLS}
            base.update({"window": w, "start": "2021-01-01", "end": "2026-11-13", "net": float(rng.normal(100, 300)),
                         "trades": int(rng.integers(20, 90)), "profit_dd": float(rng.normal(1.0, 0.8)),
                         "r14_per_year": float(rng.normal(2, 3)), "r14_total": float(rng.normal(10, 15))})
            if w == "dv":
                base.update(_metrics_of(pnl[r.vid]))
            rows.append(base)
    res = pd.DataFrame(rows)
    D.write_csv(res, Path(d) / D.RESULTS_FILE)
    sel = selectable if selectable is not None else set(g.vid[g.status == "eligible"])
    q = pd.DataFrame({"vid": g.vid, "module": g.module, "symbol": g.symbol, "family": g.family, "status": g.status,
                      "status_7_2": ["selectable" if v in sel else ("VST information" if st == "VST information" else
                                                                    "not eligible") for v, st in zip(g.vid, g.status)],
                      "duplicate_of": [dup_of.get(v, "") for v in g.vid], "mt_once": [v not in dup_of for v in g.vid],
                      "finalist": [v in set(finalists) for v in g.vid],
                      "champion_rank": [list(finalists).index(v) + 1 if v in set(finalists) else "" for v in g.vid]})
    D.write_csv(q, Path(d) / SEL.QUAL_FILE)
    return {"pnl": pnl, "weeks": weeks, "res": res, "qual": q}


# ───────────────────────────── 7.9: silver's statistics, transcribed and checked ─────────────────────────────

def _defs(path: Path) -> dict:
    """The module-level functions (docstrings left out) and constants of a file, as syntax-tree dumps."""
    out = {}
    for n in ast.parse(Path(path).read_text(encoding="utf-8")).body:
        if isinstance(n, ast.FunctionDef):
            body = n.body[1:] if (n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value,
                                                                                         ast.Constant)
                                  and isinstance(n.body[0].value.value, str)) else n.body
            fn = ast.FunctionDef(name=n.name, args=n.args, body=body, decorator_list=n.decorator_list,
                                 returns=n.returns, type_comment=None)
            out[n.name] = ast.dump(fn)
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            out[n.targets[0].id] = ast.dump(n.value)
    return out


def spa_test(D: np.ndarray, B_: int = 5000, block: float = 8.0, seed: int = 20261117) -> Tuple[float, int]:
    """Hansen (2005) SPA, studentised, stationary bootstrap, benchmark = flat (0). D: weeks x variants of weekly P/L.
    Returns the p-value and the index of the best variant."""
    T, M = D.shape
    keep = np.flatnonzero(D.std(axis=0) > 0)
    D = D[:, keep]
    dbar = D.mean(axis=0)
    rng = np.random.default_rng(seed)
    p_new = 1.0 / block
    stats = np.zeros((B_, D.shape[1]))
    for b in range(B_):
        idx = np.empty(T, np.int64)
        idx[0] = rng.integers(T)
        u = rng.random(T)
        r = rng.integers(T, size=T)
        for t in range(1, T):
            idx[t] = r[t] if u[t] < p_new else (idx[t - 1] + 1) % T
        stats[b] = D[idx].mean(axis=0)
    omega = np.sqrt(T) * stats.std(axis=0)
    omega = np.where(omega > 0, omega, np.inf)
    tstat = np.sqrt(T) * dbar / omega
    t_spa = max(float(tstat.max()), 0.0)
    thr = -math.sqrt(2.0 * math.log(math.log(T)))
    mu_c = np.where(tstat >= thr, dbar, 0.0)
    tb = (np.sqrt(T) * (stats - mu_c[None, :]) / omega).max(axis=1)
    tb = np.maximum(tb, 0.0)
    return float((tb >= t_spa).mean()), int(keep[int(np.argmax(tstat))])


def test_the_deflated_sharpe_is_silvers_verbatim():
    """7.9 names silver.dsr and silver.expected_max_sr; silver is closed to study 4 code, so they are transcribed:
    the syntax trees of _phi, _phinv, EULER, expected_max_sr and dsr are silver's (docstrings aside)."""
    mine, theirs = _defs(Path(SEC.__file__)), _defs(SILVER_PY)
    for name in ("_phi", "_phinv", "EULER", "expected_max_sr", "dsr"):
        assert mine[name] == theirs[name], name


def test_the_spa_transcribed_here_is_silvers_and_the_bootstrap_reproduces_it_with_the_plans_settings():
    """tradeiq.bootstrap_pvalues reproduces silver.spa_test (the plan: 'which reproduces silver.spa_test'): with 7.9's
    block, resamples and seed both give the same SPA p-value and best row."""
    assert _defs(Path(__file__))["spa_test"] == _defs(SILVER_PY)["spa_test"]
    rng = np.random.default_rng(20261128)
    W = rng.normal(0.0, 1.0, (60, 7)) + np.linspace(-0.2, 0.3, 7)
    W[:, 3] = 0.0                                                     # a row without a spread is left out
    p, best = spa_test(W, B_=SEC.SPA_RESAMPLES, block=SEC.SPA_BLOCK, seed=SEC.SPA_SEED)
    got = SEC.spa_pvalues(W)
    assert (got["spa_p"], got["spa_best"]) == (p, best)
    assert got["n_used"] == 6 and 0.0 <= got["rc_p"] <= 1.0
    assert got == T1.bootstrap_pvalues(W, B_=5000, block=8.0, seed=20261128)
    assert np.isnan(SEC.spa_pvalues(np.zeros((60, 3)))["spa_p"])        # no spread: no value
    assert np.isnan(SEC.spa_pvalues(W[:2])["spa_p"])                     # fewer than 3 weeks: no value


def _emax(var, N):
    """E[max] of N trial Sharpe ratios (Bailey and Lopez de Prado), written here from the formula."""
    g, z = 0.5772156649015329, NormalDist()
    return math.sqrt(var) * ((1 - g) * z.inv_cdf(1 - 1 / N) + g * z.inv_cdf(1 - 1 / (N * math.e)))


def _deflated(sr, T, skew, kurt, sr0):
    return NormalDist().cdf((sr - sr0) * math.sqrt(T - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr * sr))


# ───────────────────────────── 7.9: multiple testing on a stub study ─────────────────────────────

def test_multiple_testing_counts_every_row_once_and_both_universes_and_benchmarks(sealed):
    d = sealed.s4
    g = write_grid(d)
    pine, st = vid(GOLD, "ST", "ST-PINE"), vid(GOLD, "ST", "ST")
    fin = vid(GOLD, "PMAX", "PMAX")
    got = stub_results(d, g, dup_of={pine: st}, finalists=[fin])
    mt = SEC.multiple_testing(d, B_=300, log=quiet)
    gold = got["qual"][got["qual"].symbol == GOLD]
    once = [v for v in gold.vid if v != pine]
    W = np.column_stack([got["pnl"][v] for v in once])
    spa = mt[(mt.symbol == GOLD) & (mt.test == "SPA and Reality Check")]
    flat = spa[(spa.universe == SEC.UNIVERSES[0][0]) & (spa.benchmark == SEC.BENCHMARKS[0])].iloc[0]
    want = T1.bootstrap_pvalues(W, B_=300, block=8.0, seed=20261128)
    assert int(flat.N) == len(once) == len(gold) - 1 and int(flat.duplicates) == 1 and int(flat.rows) == len(gold)
    assert (flat.spa_p, flat.rc_p, flat.spa_best_vid) == (want["spa_p"], want["rc_p"], once[want["spa_best"]])
    # the selectable rows (information): eligible and counted once
    sel = [v for v in once if gold.set_index("vid").status_7_2[v] == "selectable"]
    s_row = spa[(spa.universe == SEC.UNIVERSES[1][0]) & (spa.benchmark == SEC.BENCHMARKS[0])].iloc[0]
    want = T1.bootstrap_pvalues(np.column_stack([got["pnl"][v] for v in sel]), B_=300, block=8.0, seed=20261128)
    assert int(s_row.N) == len(sel) and s_row.spa_p == want["spa_p"] and s_row.rc_p == want["rc_p"]
    assert vid(GOLD, "VST", "VS-T") not in sel and pine not in sel
    # against the matched Supertrend row: each row's weekly P/L minus its matched row's, the matched rows left out
    vs = [v for v in once if C.matched_id(v) != v]
    Dm = np.column_stack([got["pnl"][v] - got["pnl"][C.matched_id(v)] for v in vs])
    m_row = spa[(spa.universe == SEC.UNIVERSES[0][0]) & (spa.benchmark == SEC.BENCHMARKS[1])].iloc[0]
    want = T1.bootstrap_pvalues(Dm, B_=300, block=8.0, seed=20261128)
    assert int(m_row.N) == len(vs) and m_row.spa_p == want["spa_p"]
    assert st not in vs and vid(GOLD, "ST", "ST", "LO") not in vs
    assert int(m_row.n_in_bootstrap) == want["n_used"]
    # the deflated Sharpe of the best row and of each finalist: N and the variance over the rows counted once
    ds = mt[(mt.symbol == GOLD) & (mt.test == "deflated Sharpe")].set_index("role")
    sr = np.asarray([_metrics_of(got["pnl"][v])["sr_w_raw"] for v in once])
    var, T = float(np.var(sr, ddof=1)), WEEKS
    best = once[int(np.argmax(sr))]
    b = ds.loc["the highest dv weekly Sharpe"]
    assert b.vid == best and int(b.N) == len(once) and math.isclose(b.var_sr_trials, var, rel_tol=1e-12)
    m = _metrics_of(got["pnl"][best])
    assert math.isclose(b.e_max_sr, _emax(var, len(once)), rel_tol=1e-12)
    assert math.isclose(b.e_max_sr_null, _emax(1 / (T - 1), len(once)), rel_tol=1e-12)
    assert math.isclose(b.dsr, _deflated(m["sr_w_raw"], T, m["skew_w"], m["kurt_w"], b.e_max_sr), rel_tol=1e-9)
    assert math.isclose(b.dsr_null, _deflated(m["sr_w_raw"], T, m["skew_w"], m["kurt_w"], b.e_max_sr_null),
                        rel_tol=1e-9)
    assert ds.loc["would-be finalist 1"].vid == fin                    # before the freeze: the would-be finalists
    assert set(mt.symbol) == {GOLD, BTC} and int(mt.T_weeks.iloc[0]) == WEEKS and (mt.B == 300).all()
    assert set(mt.test) == {SEC.MT_SPA, SEC.MT_DSR} and SEC.MT_BEST in set(ds.index)    # the words the report reads
    assert list(mt.columns) == list(SEC.MT_COLUMNS)


def test_multiple_testing_reads_the_frozen_finalists_and_refuses_inputs_that_moved(sealed):
    d = sealed.s4
    g = write_grid(d)
    a, b = vid(GOLD, "PMAX", "PMAX"), vid(BTC, "ST", "ST")
    stub_results(d, g, finalists=[a, b])
    freeze(sealed, [("finalist", b), ("finalist", a)], inputs=[D.RESULTS_FILE, SEL.QUAL_FILE])
    mt = SEC.multiple_testing(d, B_=50, log=quiet)
    ds = mt[mt.test == "deflated Sharpe"]
    assert set(zip(ds.symbol, ds.role, ds.vid)) >= {(GOLD, "finalist 1", a), (BTC, "finalist 1", b)}
    with open(d / D.RESULTS_FILE, "a", encoding="utf-8") as fh:
        fh.write("\n")
    with pytest.raises(SEC.SecondaryError, match="results_run.csv differs"):
        SEC.multiple_testing(d, B_=50, log=quiet)


def test_multiple_testing_refuses_a_weekly_file_that_is_not_the_results(sealed):
    d = sealed.s4
    g = write_grid(d)
    stub_results(d, g)
    w = D.read_weekly(d)
    w.loc[w.index[5], "pnl"] += 1.0
    D.write_csv(w, d / D.WEEKLY_FILE)
    with pytest.raises(SEC.SecondaryError, match="disagree on the dv weekly Sharpe"):
        SEC.multiple_testing(d, B_=50, log=quiet)


# ───────────────────────────── 7.9: the cumulative count ─────────────────────────────

def stub_results_root(root: Path, with_round2: bool = True) -> None:
    """Each earlier study's own count file, in its own format, with small numbers."""
    (root / "tradeiq_rsi").mkdir(parents=True)
    pd.DataFrame({"symbol": [GOLD, GOLD, BTC], "role": ["best dev Sharpe", "f", "best dev Sharpe"],
                  "vid": ["a", "b", "c"], "N": [11, 11, 12]}).to_csv(root / "tradeiq_rsi" / "multiple_testing.csv",
                                                                      index=False)
    (root / "tradeiq_2027").mkdir()
    pd.DataFrame({"universe": ["all variants run", "all variants run", "eligible variants"],
                  "symbol": [GOLD, BTC, GOLD], "N": [21, 22, 19], "N_all": [21, 22, 21],
                  "N_eligible": [19, 20, 19]}).to_csv(root / "tradeiq_2027" / "multiple_testing.csv", index=False)
    (root / "bot_filters").mkdir()
    pd.DataFrame({"design": ["xau_v3lite", "xau_v3lite", "xau_top1", "btc_top2"], "role": ["a", "b", "a", "a"],
                  "N": [5, 5, 6, 7]}).to_csv(root / "bot_filters" / "multiple_testing.csv", index=False)
    (root / "final10").mkdir()
    (root / "final10" / "selection.json").write_text(json.dumps({"pool_size": {GOLD: 8, BTC: 9}}), encoding="utf-8")
    (root / "ladder").mkdir()
    (root / "ladder" / f"SEARCH_{GOLD}.md").write_text(
        "| x | N = 3 pairs |\n  - Var[SR] = 0.0026 over the 125 R3 per-unit runs. N = 1,493 (1,169 as run).\n",
        encoding="utf-8")
    (root / "ladder" / f"SEARCH_{BTC}.md").write_text(
        "  - Var[SR] = 0.0040 over the 125 R3 per-unit runs (the L0 references dominate it). N = 1,168.\n",
        encoding="utf-8")
    if with_round2:
        (root / "bot_filters_trend").mkdir()
        for name, sym, kinds in (("dev_xau_top2.csv", GOLD, ["base", "identity", "single", "single", "pair"]),
                                 ("dev_btc_top2.csv", BTC, ["base", "single", "exit"])):
            pd.DataFrame({"design": name, "symbol": sym, "vid": [f"v{i}" for i in range(len(kinds))],
                          "kind": kinds}).to_csv(root / "bot_filters_trend" / name, index=False)
    (root / "improve").mkdir()


def test_the_cumulative_count_reads_each_study_and_is_a_lower_bound(sealed, tmp_path):
    d, root = sealed.s4, tmp_path / "results"
    g = write_grid(d)
    pine = vid(GOLD, "ST", "ST-PINE")
    stub_results(d, g, dup_of={pine: vid(GOLD, "ST", "ST")})
    stub_results_root(root)
    mt = SEC.multiple_testing(d, B_=50, log=quiet)
    cum = SEC.cumulative_count(d, root, mt)
    by = {(r.study, r.symbol): r for r in cum.itertuples(index=False)}
    n4 = int((g.symbol == GOLD).sum())
    want = {GOLD: 11 + 21 + (5 + 6) + 1493 + 8 + 3 + (n4 - 1), BTC: 12 + 22 + 7 + 1168 + 9 + 2 + n4}
    for s in S.SYMBOLS:
        assert int(by[("total (a lower bound)", s)].count) == want[s] and by[("total (a lower bound)", s)].status \
            == "read"
    assert int(by[("study 4 (this study)", GOLD)].count) == n4 - 1 and int(by[("study 4 (this study)", GOLD)].rows) \
        == n4 and int(by[("study 4 (this study)", GOLD)].duplicates) == 1
    assert int(by[("the ladder study", BTC)].count) == 1168 and int(by[("round 2 (entry filters, round 2)", GOLD)].count) \
        == 3
    assert int(by[("total (a lower bound)", "both")].count) == want[GOLD] + want[BTC]
    assert {(SEC.CUM_THIS, GOLD), (SEC.CUM_TOTAL, BTC), (SEC.CUM_TOTAL, SEC.CUM_BOTH)} <= set(by)   # the report's words
    assert list(cum.columns) == list(SEC.CUM_COLUMNS)
    nc = cum[cum.how.astype(str).str.startswith("not counted")]
    assert [x.rstrip("/").split("/")[-1] for x in nc.study] == list(SEC.NOT_COUNTED)
    assert dict(zip(nc.study, nc.status))["backtest_results/improve/"] == "exists"
    assert dict(zip(nc.study, nc.status))["backtest_results/sweeps/"] == "absent"
    # the deflated Sharpe of the best row at the cumulative N with the null variance
    b = mt[(mt.test == "deflated Sharpe") & (mt.symbol == GOLD) & (mt.role == "the highest dv weekly Sharpe")].iloc[0]
    t = by[("total (a lower bound)", GOLD)]
    assert t.best_vid == b.vid
    assert math.isclose(t.e_max_sr_null, _emax(1 / (WEEKS - 1), want[GOLD]), rel_tol=1e-12)
    assert math.isclose(t.dsr_null, _deflated(b.sr_w_raw, WEEKS, b.skew_w, b.kurt_w, t.e_max_sr_null), rel_tol=1e-9)


def test_the_cumulative_count_says_what_is_missing(sealed, tmp_path):
    d, root = sealed.s4, tmp_path / "results"
    write_grid(d)
    stub_results_root(root, with_round2=False)
    cum = SEC.cumulative_count(d, root)
    r2 = cum[cum.study == "round 2 (entry filters, round 2)"]
    assert r2.status.str.startswith("missing").all() and r2["count"].isna().all()
    assert (cum[cum.study == "study 4 (this study)"].status == "missing").all()      # no qualification.csv
    assert (cum[cum.study == "total (a lower bound)"].status == "incomplete").all()


def test_the_cumulative_count_reads_the_earlier_studies_own_files():
    """The readers on the repository's own count files of the frozen studies (counts only; no market data): studies
    1-3 about 2,600 rows, the ladder 2,661 (7.9), FINAL10's pool."""
    root = ROOT / "backtest_results"
    if not all((root / p).exists() for p in ("tradeiq_rsi/multiple_testing.csv", "tradeiq_2027/multiple_testing.csv",
                                             "bot_filters/multiple_testing.csv", "final10/selection.json",
                                             f"ladder/SEARCH_{GOLD}.md", f"ladder/SEARCH_{BTC}.md")):
        pytest.skip("the earlier studies' count files are not in this checkout")
    got = {SEC.COUNT_SOURCES[i][0]: SEC.COUNT_SOURCES[i][4](root) for i in range(5)}
    one_to_three = sum(sum(got[k].values()) for k in list(got)[:3])
    assert 2550 <= one_to_three <= 2650                                 # "studies 1-3 (about 2,600 rows)"
    assert got["study 1 (TradeIQ video 1, RSI)"] == {GOLD: 336, BTC: 414}
    assert got["study 2 (TradeIQ video 2, 2027)"] == {GOLD: 775, BTC: 762}
    assert got["the ladder study"] == {GOLD: 1493, BTC: 1168} and sum(got["the ladder study"].values()) == 2661
    assert got["FINAL10"] == {GOLD: 87, BTC: 78}


# ───────────────────────────── 7.12 and 9.1: the comparisons ─────────────────────────────

def test_the_pairs_of_every_kind():
    g = the_grid()
    pairs, unmatched = SEC.pairs_of(g)
    have = {(r.kind, r.token, r.against, r.vid, r.base_vid) for r in pairs.itertuples(index=False)}
    s = GOLD
    want = {
        (SEC.KIND_SCRIPT, "PPST", "ST", vid(s, "PPST", "PP"), vid(s, "ST", "ST")),
        (SEC.KIND_SCRIPT, "PPST", "ST", vid(s, "PPST", "PP", filt="E200"), vid(s, "ST", "ST", filt="E200")),
        (SEC.KIND_SCRIPT, "PPST", "ST", vid(s, "PPST", "PP-SAR", stop="S0"), vid(s, "ST", "ST-SAR", stop="S0")),
        (SEC.KIND_SCRIPT, "PMAX", "ST", vid(s, "PMAX", "PMAX", filt="D50"), vid(s, "ST", "ST", filt="D50")),
        (SEC.KIND_SCRIPT, "VST", "ST", vid(s, "VST", "VS-T"), vid(s, "ST", "ST")),        # ST's main rule, not ST-PINE
        (SEC.KIND_SCRIPT, "RMI", "ST", vid(s, "RMI", "RMI-R"), vid(s, "ST", "ST")),       # every RMI row
        (SEC.KIND_FILTER, "E200", "F0", vid(s, "ST", "ST", filt="E200"), vid(s, "ST", "ST")),
        (SEC.KIND_FILTER, "STH", "F0", vid(s, "ST", "ST", filt="STH"), vid(s, "ST", "ST")),
        (SEC.KIND_FILTER, "D50", "F0", vid(s, "PMAX", "PMAX", "LO", filt="D50"), vid(s, "PMAX", "PMAX", "LO")),
        (SEC.KIND_FILTER, "VOL", "F0", vid(s, "SMB", "SMB", filt="VOL"), vid(s, "SMB", "SMB")),
        (SEC.KIND_VOL, "VOL", "F0", vid(s, "SMB", "SMB", filt="VOL"), vid(s, "SMB", "SMB")),
        (SEC.KIND_EMA, "E200", "F1", vid(s, "ST", "ST", filt="E200"), vid(s, "ST", "ST", filt="F1")),
        (SEC.KIND_CONTROL, "RMI-R", "RMI", vid(s, "RMI", "RMI-R"), vid(s, "RMI", "RMI")),
        (SEC.KIND_EXIT, "XT2", "X0", vid(s, "ST", "ST", exit="XT2"), vid(s, "ST", "ST")),
        (SEC.KIND_PLAN, "SMB-X1", "F0 X0 S2", vid(s, "SMB", "SMB-X1", exit="XP", stop="SP"), vid(s, "SMB", "SMB")),
        (SEC.KIND_TWO, "STH", "F0", vid(s, "ST", "ST", filt="STH"), vid(s, "ST", "ST")),
        (SEC.KIND_TWO, "STH", "ADX20", vid(s, "ST", "ST", filt="STH"), vid(s, "ST", "ST", filt="ADX20")),
        (SEC.KIND_TWO, "AG-PPST", "D50", vid(s, "COMBO", "PMAX", filt="AG-PPST"), vid(s, "PMAX", "PMAX", filt="D50")),
        (SEC.KIND_COMBO, "AG-PPST", "F0", vid(s, "COMBO", "PMAX", filt="AG-PPST"), vid(s, "PMAX", "PMAX")),
        (SEC.KIND_COMBO, "AG-PPST", "K", vid(s, "COMBO", "PMAX", filt="AG-PPST"), vid(s, "PMAX", "PMAX", filt="D50")),
        (SEC.KIND_COMBO, "HF200", "E200", vid(s, "COMBO", "ST", filt="HF200"), vid(s, "ST", "ST", filt="E200")),
        (SEC.KIND_COMBO, "HF200", "K", vid(s, "COMBO", "ST", filt="HF200"), vid(s, "ST", "ST", filt="E200")),
        (SEC.KIND_COMBO, "XAT", "X0", vid(s, "COMBO", "SMB", exit="XAT"), vid(s, "SMB", "SMB")),
        (SEC.KIND_LO, "LO", "LS", vid(s, "PMAX", "PMAX", "LO", filt="D50"), vid(s, "PMAX", "PMAX", filt="D50")),
    }
    assert want <= have
    # 7.12's K pair is one comparison 'against K'; the K itself is the pair's against_filter
    k = pairs[(pairs.kind == SEC.KIND_COMBO) & (pairs.against == SEC.K_AGAINST) & (pairs.symbol == s)]
    k = k.set_index("vid").against_filter
    assert k[vid(s, "COMBO", "PMAX", filt="AG-PPST")] == "D50" and k[vid(s, "COMBO", "ST", filt="HF200")] == "E200"
    assert not pairs.against.astype(str).str.startswith("K (").any()
    assert (pairs.against_filter[pairs.against != SEC.K_AGAINST] == "").all()
    # never: COMBO rows against F0 as a filter, a control against ST, HF200 in the two-trend-line test, X0 rows as exits
    assert not any(k == SEC.KIND_FILTER and "|COMBO|" in v for k, _t, _a, v, _b in have)
    assert not any(k == SEC.KIND_SCRIPT and b == vid(s, "ST", "ST-PINE") for k, _t, _a, _v, b in have)
    assert not any(k == SEC.KIND_TWO and t == "HF200" for k, t, _a, _v, _b in have)
    miss = {(r.kind, r.vid, r.wanted) for r in unmatched.itertuples(index=False)}
    assert (SEC.KIND_EMA, vid(s, "PPST", "PP", filt="E200"), vid(s, "PPST", "PP", filt="F1")) in miss
    assert (SEC.KIND_TWO, vid(s, "COMBO", "PMAX", filt="AG-PPST"), vid(s, "PMAX", "PMAX", filt="E200")) in miss
    assert (SEC.KIND_SCRIPT, vid(s, "SMB", "SMB", filt="VOL"), vid(s, "ST", "ST", filt="VOL")) in miss
    assert (SEC.KIND_SCRIPT, vid(s, "SMB", "SMB-X1", exit="XP", stop="SP"),
            vid(s, "ST", "ST", exit="XP", stop="SP")) in miss                    # ST has no plan of its own
    assert set(pairs.symbol) == {GOLD, BTC}


def _grid_of(rows) -> pd.DataFrame:
    """grid.csv's frame of (module key, Variant) rows (``tradeiq3.grid_frame``), each id once."""
    uniq = {}
    for k, v in rows:
        uniq.setdefault(v.id, (k, v))
    return D.grid_frame(list(uniq.values()))


def _all_won(pairs: pd.DataFrame) -> pd.DataFrame:
    """A comparison table of ``pairs`` in which the first row wins every pair on both scores in every window."""
    cmp = pairs.copy()
    for w in ("d", "v", "dv"):
        for c in ("net", "base_net", "profit_dd", "base_profit_dd", "r14_per_year", "base_r14_per_year", "trades",
                  "base_trades"):
            cmp[f"{w}_{c}"] = 1.0
        cmp[f"{w}_win_net"], cmp[f"{w}_win_pdd"] = True, True
    return cmp


def test_each_hf200_row_against_its_row_with_k_is_one_comparison():
    """7.12: 'each AG or HF200 row against ... its row with K (the script's video filter)'. HF200 rows on ST (K = E200),
    RMI (K = ADX20) and PMAX (K = D50), LS and LO: one per-symbol group 'HF200 against K' holding all six K pairs (as
    tradeiq3_report.pair_rows labels it), one per timeframe, and one per script with that script's K."""
    rows = []
    for key, rule in (("st", "ST"), ("rmi", "RMI"), ("pmax", "PMAX")):
        k = C.VIDEO_FILTER[key]
        for side in ("LS", "LO"):
            rows += [(key, C.variant(GOLD, "4H", key, rule, side, f, "X0", "S2")) for f in ("F0", k, "E200")]
            rows.append(("combo", C.variant(GOLD, "4H", "combo", rule, side, "HF200", "X0", "S2", signal=key)))
    pairs, _unmatched = SEC.pairs_of(_grid_of(rows))
    hf = pairs[(pairs.kind == SEC.KIND_COMBO) & (pairs.token == "HF200")]
    kp = hf[hf.against == SEC.K_AGAINST]
    assert len(kp) == 6 and sorted(kp.against_filter) == ["ADX20", "ADX20", "D50", "D50", "E200", "E200"]
    assert set(hf.against) == {"F0", SEC.K_AGAINST, "E200"}
    words = SEC.words_table(_all_won(hf))
    per = words[(words.level == "symbol") & (words.token == "HF200") & (words.against == SEC.K_AGAINST)]
    assert len(per) == 1 and int(per.pairs.iloc[0]) == 6 and per.symbol.iloc[0] == GOLD
    assert per.words.iloc[0] == "helps" and set(per.against_filters.iloc[0].split()) == {"E200", "ADX20", "D50"}
    assert per.question.iloc[0] == "does HF200 beat the script's video filter K?"
    tf = words[(words.level == "symbol+tf") & (words.against == SEC.K_AGAINST)]
    assert len(tf) == 1 and int(tf.pairs.iloc[0]) == 6
    sc = words[(words.level == "symbol+script") & (words.against == SEC.K_AGAINST)].set_index("script")
    assert dict(sc.pairs.astype(int)) == {"ST": 2, "RMI": 2, "PMAX": 2}
    assert dict(sc.against_filters) == {"ST": "E200", "RMI": "ADX20", "PMAX": "D50"}


def test_the_pairs_of_the_controls_exits_c1_extras_c7_rows_and_plans():
    """7.12's other pairs on rows the stub grid lacks: the controls AT-R, VS-H, SNP-X and SMB-CH against their script's
    main rule; XT3, XBE and XTL against X0 (not XAX); C1's 1H extras (E200-4H against F2-4H, E200-1D against F2-1D on
    1H and 4H); SNP-M against its script's F0 x X0 x S2 row; C7's FS, FR (against F0) and XM2 (against X0)."""
    s = GOLD
    rows = [("at", C.variant(s, "4H", "at", r)) for r in ("AT", "AT-R")]
    rows += [("at", C.variant(s, "4H", "at", "AT", exit=x)) for x in ("XTL", "XAX")]
    rows += [("vst", C.variant(s, "4H", "vst", r)) for r in ("VS-T", "VS-H")]
    rows += [("ps", C.variant(s, "4H", "ps", r)) for r in ("SNP", "SNP-X")]
    rows += [("ps", C.variant(s, "4H", "ps", "SNP-M", exit="XP", stop="SP"))]
    rows += [("smb", C.variant(s, "4H", "smb", r)) for r in ("SMB", "SMB-CH")]
    rows += [("st", C.variant(s, "4H", "st", "ST", exit=x)) for x in ("X0", "XT3", "XBE", "XTL")]
    rows += [("st", C.variant(s, tf, "st", "ST", filt=f)) for tf, fs in (("1H", ("E200-4H", "F2-4H", "E200-1D",
                                                                                 "F2-1D")), ("4H", ("E200-1D", "F2-1D")))
             for f in fs]
    rows += [("combo", C.variant(s, "4H", "combo", "ST", filt=f, signal="st")) for f in ("FS", "FR")]
    rows += [("combo", C.variant(s, "4H", "combo", "ST", exit="XM2", signal="st"))]
    pairs, unmatched = SEC.pairs_of(_grid_of(rows))
    have = {(r.kind, r.token, r.against, r.vid, r.base_vid) for r in pairs.itertuples(index=False)}
    want = {
        (SEC.KIND_CONTROL, "AT-R", "AT", vid(s, "AT", "AT-R"), vid(s, "AT", "AT")),
        (SEC.KIND_CONTROL, "VS-H", "VS-T", vid(s, "VST", "VS-H"), vid(s, "VST", "VS-T")),
        (SEC.KIND_CONTROL, "SNP-X", "SNP", vid(s, "PS", "SNP-X"), vid(s, "PS", "SNP")),
        (SEC.KIND_CONTROL, "SMB-CH", "SMB", vid(s, "SMB", "SMB-CH"), vid(s, "SMB", "SMB")),
        (SEC.KIND_EXIT, "XT3", "X0", vid(s, "ST", "ST", exit="XT3"), vid(s, "ST", "ST")),
        (SEC.KIND_EXIT, "XBE", "X0", vid(s, "ST", "ST", exit="XBE"), vid(s, "ST", "ST")),
        (SEC.KIND_EXIT, "XTL", "X0", vid(s, "ST", "ST", exit="XTL"), vid(s, "ST", "ST")),
        (SEC.KIND_EXIT, "XTL", "X0", vid(s, "AT", "AT", exit="XTL"), vid(s, "AT", "AT")),
        (SEC.KIND_EMA, "E200-4H", "F2-4H", vid(s, "ST", "ST", filt="E200-4H", tf="1H"),
         vid(s, "ST", "ST", filt="F2-4H", tf="1H")),
        (SEC.KIND_EMA, "E200-1D", "F2-1D", vid(s, "ST", "ST", filt="E200-1D", tf="1H"),
         vid(s, "ST", "ST", filt="F2-1D", tf="1H")),
        (SEC.KIND_EMA, "E200-1D", "F2-1D", vid(s, "ST", "ST", filt="E200-1D"), vid(s, "ST", "ST", filt="F2-1D")),
        (SEC.KIND_PLAN, "SNP-M", "F0 X0 S2", vid(s, "PS", "SNP-M", exit="XP", stop="SP"), vid(s, "PS", "SNP")),
        (SEC.KIND_COMBO, "FS", "F0", vid(s, "COMBO", "ST", filt="FS"), vid(s, "ST", "ST")),
        (SEC.KIND_COMBO, "FR", "F0", vid(s, "COMBO", "ST", filt="FR"), vid(s, "ST", "ST")),
        (SEC.KIND_COMBO, "XM2", "X0", vid(s, "COMBO", "ST", exit="XM2"), vid(s, "ST", "ST")),
    }
    assert want <= have, sorted(want - have)
    # XAX is not one of 7.12's exits; a control is never paired against ST's row by the control kind
    assert not any(k == SEC.KIND_EXIT and t == "XAX" for k, t, _a, _v, _b in have)
    assert {t for k, t, _a, _v, _b in have if k == SEC.KIND_CONTROL} == {"AT-R", "VS-H", "SNP-X", "SMB-CH"}
    assert {t for k, t, _a, _v, _b in have if k == SEC.KIND_EMA} == {"E200-4H", "E200-1D"}
    # the C1 extras have no F0 row on 1H here: those filter pairs are listed as unmatched, never dropped silently
    miss = {(r.kind, r.vid) for r in unmatched.itertuples(index=False)}
    assert (SEC.KIND_FILTER, vid(s, "ST", "ST", filt="E200-4H", tf="1H")) in miss


def _cmp_frame(wins):
    """A pair table with given wins per window: wins = [(d_net, d_pdd, v_net, v_pdd), ...] (NaN: no P/DD)."""
    rows = []
    for i, (dn, dp, vn, vp) in enumerate(wins):
        r = {"kind": SEC.KIND_FILTER, "token": "E200", "against": "F0", "question": "q", "symbol": GOLD,
             "tf": "4H" if i % 2 == 0 else "1H", "script": "ST" if i < 2 else "PMAX", "side": "LS", "vid": f"a{i}",
             "base_vid": f"b{i}"}
        for w, wn, wp in (("d", dn, dp), ("v", vn, vp), ("dv", True, True)):
            r.update({f"{w}_win_net": wn, f"{w}_win_pdd": wp, f"{w}_r14_per_year": 1.0 + i,
                      f"{w}_base_r14_per_year": 0.5})
        rows.append(r)
    return pd.DataFrame(rows)


def test_the_words_of_7_12():
    """'helps': more than half on both scores in both halves; 'does not help': at most half on both in both; else
    'mixed'. A P/DD that does not exist leaves the pair out of that score."""
    word = lambda wins, kind=SEC.KIND_FILTER: SEC.words_table(_cmp_frame(wins).assign(kind=kind)).query(  # noqa: E731
        "level == 'symbol'").words.iloc[0]
    T, F, N = True, False, np.nan
    assert word([(T, T, T, T), (T, T, T, T), (F, F, F, F)]) == "helps"
    assert word([(T, T, T, T), (T, T, F, T), (F, F, F, F)]) == "mixed"          # v: 1 of 3 on net
    assert word([(T, T, T, T), (F, F, F, F)]) == "does not help"                # exactly half is at most half
    assert word([(T, N, T, N), (T, N, T, N), (F, F, F, F)]) == "mixed"          # P/DD: 0 of 1 counted
    assert word([(T, N, T, N), (T, N, T, N), (F, T, F, T)]) == "helps"          # P/DD: 1 of 1 counted
    assert word([(F, N, F, N)]) == "does not help"                              # no countable P/DD: at most half
    assert word([(T, T, T, T), (T, T, T, T)], SEC.KIND_EMA) == "the EMA does better than the SMA"
    assert word([(F, F, F, F)], SEC.KIND_EMA) == "does not help"                 # 7.12 renames "helps" only
    t = SEC.words_table(_cmp_frame([(T, T, T, T), (T, N, F, T), (F, F, F, F)]))
    s = t[t.level == "symbol"].iloc[0]
    assert (s.d_pairs, s.d_wins_net, s.d_pairs_pdd, s.d_wins_pdd) == (3, 2, 2, 1)
    assert (s.v_pairs, s.v_wins_net, s.v_pairs_pdd, s.v_wins_pdd) == (3, 1, 3, 2)
    assert s.dv_wins_net == 3 and s.d_r14_per_year_median == 2.0 and s.d_base_r14_per_year_median == 0.5
    assert set(t.level) == {"symbol", "symbol+tf", "symbol+script"}
    assert sorted(t[t.level == "symbol+tf"].tf) == ["1H", "4H"] and sorted(t[t.level == "symbol+script"].script) \
        == ["PMAX", "ST"]


def test_the_wins_are_strict_and_a_missing_pdd_is_left_out():
    pairs = pd.DataFrame([{"kind": SEC.KIND_LO, "token": "LO", "against": "LS", "question": "q", "symbol": GOLD,
                           "tf": "4H", "script": "ST", "side": "LO", "vid": "a", "base_vid": "b"}])
    res = pd.DataFrame([{"vid": "a", "window": "d", "net": 5.0, "profit_dd": np.nan, "r14_per_year": 1.0,
                         "trades": 3}, {"vid": "b", "window": "d", "net": 5.0, "profit_dd": 0.4, "r14_per_year": 0.0,
                                        "trades": 4},
                        {"vid": "a", "window": "v", "net": 6.0, "profit_dd": 1.2, "r14_per_year": 1.0, "trades": 3},
                        {"vid": "b", "window": "v", "net": 5.0, "profit_dd": 1.2, "r14_per_year": 0.0, "trades": 4}])
    c = SEC.compare_pairs(pairs, res, ("d", "v", "dv")).iloc[0]
    assert not pd.isna(c.d_win_net) and not bool(c.d_win_net)          # equal net is no win
    assert np.isnan(c.d_win_pdd) and c.v_win_net and not c.v_win_pdd    # no P/DD: left out; equal P/DD: no win
    assert np.isnan(c.dv_net)                                           # no dv rows: no result


def test_the_comparisons_on_the_stub_study_and_e1_e2_only_after_both_freezes(sealed):
    d = sealed.s4
    g = write_grid(d)
    got = stub_results(d, g)
    out = SEC.comparisons(d, log=quiet)
    cmp, words = out["pairs"], out["words"]
    res = got["res"].set_index(["vid", "window"])
    for r in cmp.sample(15, random_state=20261128).itertuples(index=False):
        for w in ("d", "v", "dv"):
            a, b = res.loc[(r.vid, w)], res.loc[(r.base_vid, w)]
            assert getattr(r, f"{w}_win_net") == bool(a.net > b.net)
            pdd = getattr(r, f"{w}_win_pdd")
            assert (pdd == bool(a.profit_dd > b.profit_dd)) if (math.isfinite(a.profit_dd) and math.isfinite(
                b.profit_dd)) else np.isnan(pdd)
    assert set(words.kind) == set(SEC.KINDS)
    for f in (SEC.PAIRS_FILE, SEC.WORDS_FILE, SEC.UNMATCHED_FILE, SEC.MD_FILE, SEC.INFO_FILE):
        assert (d / f).exists(), f
    assert "the words per symbol" in (d / SEC.MD_FILE).read_text(encoding="utf-8")
    # the exam's every-row results: refused before both freezes, counted after, examinable pairs only
    ex = got["res"][got["res"].window == "dv"].copy()
    ex = pd.concat([ex.assign(window="e1"), ex[ex.symbol == GOLD].assign(window="e2")], ignore_index=True)
    D.write_csv(ex, d / SEC.EXAM_RESULTS_FILE)
    lo = vid(GOLD, "ST", "ST", "LO")
    write_data(d, g, not_examinable={(lo, "e1"): "warm-up"})
    with pytest.raises(S.SealedError):
        SEC.comparisons(d, log=quiet)
    freeze(sealed, [("finalist", vid(GOLD, "PMAX", "PMAX"))])
    out = SEC.comparisons(d, log=quiet)
    c = out["pairs"]
    lo_pair = c[(c.kind == SEC.KIND_LO) & (c.vid == lo)].iloc[0]
    assert np.isnan(lo_pair.e1_net) and not np.isnan(lo_pair.dv_net)    # not examinable on e1: left out there
    other = c[(c.kind == SEC.KIND_FILTER) & (c.vid == vid(GOLD, "ST", "ST", filt="E200"))].iloc[0]
    assert not np.isnan(other.e1_net) and not np.isnan(other.e2_net)
    btc = c[(c.symbol == BTC)]
    assert btc.e2_net.isna().all() and btc.e1_net.notna().any()          # e2 is gold's only
    assert {"e1_pairs", "e2_wins_pdd"} <= set(out["words"].columns)


def test_the_exam_files_own_word_decides_which_pairs_count_on_e1_and_c7_is_left_out(sealed):
    d = sealed.s4
    g = write_grid(d)
    got = stub_results(d, g)
    write_data(d, g)
    freeze(sealed, [("finalist", vid(GOLD, "PMAX", "PMAX"))])
    ex = got["res"][got["res"].window == "dv"].assign(window="e1", examinable=True)
    lo, adx = vid(GOLD, "ST", "ST", "LO"), vid(GOLD, "ST", "ST", filt="ADX20")
    ex.loc[ex.vid.isin([lo, adx]), "examinable"] = False
    ex.loc[ex.vid == lo, "net"] = np.nan                                 # the exam writes no scores there
    c = SEC.comparisons(d, ex, log=quiet)["pairs"]

    def touches(c, ids):
        return c.vid.isin(list(ids)) | c.base_vid.isin(list(ids))

    assert c[touches(c, [lo, adx])].e1_net.isna().all()
    assert touches(c, [adx]).sum() >= 2                                  # the file's own word, numbers or not
    assert c[~touches(c, [lo, adx])].e1_net.notna().all()
    assert SEC._is_c7(vid(GOLD, "COMBO", "ST", filt="FS")) and SEC._is_c7(vid(GOLD, "COMBO", "ST", exit="XM2"))
    assert not SEC._is_c7(vid(GOLD, "COMBO", "ST", filt="HF200"))
    # 6.10: C7's rows count on neither e1 nor e2, whatever the exam's file says of them
    fs, e200 = vid(GOLD, "COMBO", "ST", filt="FS"), vid(GOLD, "ST", "ST", filt="E200")
    _ex, ok = SEC._exam_frame(d, pd.DataFrame({"vid": [fs, e200, fs], "window": ["e1", "e2", "e2"],
                                               "examinable": [True, True, True], "lookahead_ok": [True, True, True]}))
    assert ok == {"e1": set(), "e2": {e200}}
    # a row the exam made void (look-ahead) on e1 is left out there, as from the exam's base rate: by its lookahead_ok
    # (the exam keeps its scores), or by its word where the file has no lookahead_ok
    e200 = vid(GOLD, "ST", "ST", filt="E200")
    for form in ("lookahead_ok", "word"):
        ex2 = ex.assign(lookahead_ok=True, word="passes") if form == "lookahead_ok" else ex.assign(word="passes")
        ex2.loc[ex2.vid == e200, form] = False if form == "lookahead_ok" else SEL.VOID
        c = SEC.comparisons(d, ex2, log=quiet)["pairs"]
        hit = (c.vid == e200) | (c.base_vid == e200)
        assert hit.sum() >= 3 and c[hit].e1_net.isna().all() and c[hit].dv_net.notna().all(), form
        assert c[~hit & ~touches(c, [lo, adx])].e1_net.notna().all(), form


# ───────────────────────────── 7.10: the placebo ─────────────────────────────

def test_the_placebo_draws_use_the_plans_seed():
    v, n, m = vid(GOLD, "ST", "ST"), 37, 901
    got = SEC.placebo_draws(v, "e1", n, m)
    want = np.random.default_rng([20261128, zlib.crc32(v.encode("utf-8")), zlib.crc32(b"e1")]).integers(
        0, m, size=(1000, n))
    assert got.shape == (SEC.PLACEBO_SETS, n) and (got == want).all()
    assert not (SEC.placebo_draws(v, "dv", n, m) == got).all()
    assert not (SEC.placebo_draws(vid(BTC, "ST", "ST"), "e1", n, m) == got).all()


def test_the_holding_counts_signal_bars_to_the_bar_of_the_last_exposed_m1_bar():
    bars = SimpleNamespace(i1=np.array([3, 7, 11, 15, 19, 23]))
    # decided at bar 0: a signal exit at the open of M1 12 (bar 3's first) held bars 1-2; a stop inside M1 12, 3
    got = SEC.hold_bars(bars, [0, 0, 0, 4], [12, 12, 4, 20], ["signal", "stop", "signal", "end"])
    assert got.tolist() == [2, 3, 1, 1]


def test_the_pool_holds_the_bars_at_which_the_row_could_have_entered():
    mk = market(GOLD)
    b = mk.tbars("4H")
    atr = np.asarray(S.atr14_of(mk, "4H"), np.float64)
    runs = [("2019-01-01", "2019-07-01"), ("2019-10-01", "2020-01-01")]
    pool, run = SEC.placebo_pool(b, atr, mk.t, runs)
    for k, (x, y) in enumerate(runs):
        mine = pool[run == k]
        iz = int(np.searchsorted(mk.t, S.s_of(y)))
        want = np.flatnonzero((b.tc > S.s_of(x)) & (b.ex < iz) & np.isfinite(atr) & (atr > 0))
        assert (mine == want).all() and len(mine) > 100
    assert not ((b.tc[pool] > S.s_of("2019-07-01")) & (b.tc[pool] <= S.s_of("2019-10-01"))).any()


def _frozen_placebo_study(sealed, roles):
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    freeze(sealed, roles)
    return d, g


def _champ(v_id):
    _g, pairs = D.checked_grid(MODULES, COUNTS)
    return {v.id: v for _k, v in pairs}[v_id]


def test_the_placebo_mirrors_each_stop_rule_and_exits_on_time(sealed):
    rows = {"S2": vid(GOLD, "ST", "ST"), "S0": vid(GOLD, "ST", "ST-SAR", stop="S0"),
            "SP": vid(GOLD, "SMB", "SMB-X1", exit="XP", stop="SP")}
    _frozen_placebo_study(sealed, [("finalist", rows["S2"])])
    mk = market(GOLD)
    ctx = S.Context3(mk)
    b = mk.tbars("4H")
    atr = np.asarray(S.atr14_of(mk, "4H"), np.float64)
    runs = [S.window_span3("e1", GOLD)]
    for stop, v_id in rows.items():
        v = _champ(v_id)
        got = SEC.placebo_window(mk, build(v, ctx), v, "e1", runs, n_sets=5, keep_trades=True)
        real, pl = got["real"], got["placebo"]
        assert got["real_trades"] == len(real) > 10 and len(pl) == 5 * len(real)
        assert (pl.groupby("set").size() == len(real)).all()
        hold = SEC.hold_bars(b, real.bar, real.exit_ix, real.reason)
        j = pl.trade.to_numpy()
        assert (pl.side.to_numpy() == real.side.to_numpy()[j]).all()   # the real trade's side
        assert (pl.exit_bar_given.to_numpy() == np.where(pl.bar + hold[j] < len(b), pl.bar + hold[j], -1)).all()
        if stop == "S2":
            assert np.allclose(pl.risk, 2.0 * atr[pl.bar], rtol=1e-12)
        elif stop == "SP":
            m = (real.risk / atr[real.bar]).to_numpy()
            assert np.allclose(pl.risk, m[j] * atr[pl.bar], rtol=1e-12) and not np.allclose(m, 2.0)
        else:
            assert not pl.reason.isin(["stop", "gap stop"]).any()      # no stop
            assert np.allclose(pl.risk, 2.0 * atr[pl.bar], rtol=1e-12)
        # the time exit: never after the open that follows the close of bar b + hold (or the window's end)
        xb = pl.exit_bar_given.to_numpy()
        late = (xb >= 0) & (pl.exit_ix.to_numpy() > b.ex[np.maximum(xb, 0)])
        assert not late.any()
        timed = pl[(pl.reason == "signal")]
        assert (timed.exit_ix.to_numpy() == b.ex[timed.exit_bar_given.to_numpy()]).all()
        assert np.allclose(pl.r14, pl.pnl / (mk.k * 2.0 * atr[pl.bar]), rtol=1e-12)
        totals = np.asarray([math.fsum(pl.r14[pl.set == k]) for k in range(5)])
        assert np.allclose(got["totals"], totals, rtol=0, atol=1e-12)
        k = int((got["totals"] >= got["real_r14_total"]).sum())
        assert got["p"] == (1 + k) / 6 and got["sets_at_or_above"] == k


def test_each_placebo_trade_runs_as_if_alone(sealed):
    """Overlaps allowed, each executed alone: a placebo trade run by itself gives the lanes' trade exactly."""
    v_id = vid(GOLD, "ST", "ST")
    _frozen_placebo_study(sealed, [("finalist", v_id)])
    mk, v = market(GOLD), _champ(v_id)
    a, z = S.window_span3("e1", GOLD)
    got = SEC.placebo_window(mk, build(v, S.Context3(mk)), v, "e1", [(a, z)], n_sets=4, keep_trades=True)
    pl = got["placebo"]
    assert got["lanes"] > 1                                              # the sets overlap
    for r in pl.sample(12, random_state=20261128).itertuples(index=False):
        E = S.entries([r.bar], [r.side], stop_dist=[r.stop_dist_given], exit_bar=[r.exit_bar_given], tag=[0])
        alone = S.run_exec3(mk, S.event_exec("4H", entries=E), a, z, 1.0).trades.iloc[0]
        assert (alone.entry_ix, alone.exit_ix, alone.reason) == (r.entry_ix, r.exit_ix, r.reason)
        assert alone.pnl == r.pnl and alone.r14 == r.r14


def test_the_placebo_keeps_to_the_windows_runs(sealed):
    v_id = vid(GOLD, "ST", "ST")
    _frozen_placebo_study(sealed, [("finalist", v_id)])
    mk, v = market(GOLD), _champ(v_id)
    runs = S.kept_runs3(*S.window_span3("e1", GOLD), ["2019-Q3"])
    assert runs == [("2018-11-13", "2019-07-01"), ("2019-10-01", "2021-01-01")]
    got = SEC.placebo_window(mk, build(v, S.Context3(mk)), v, "e1", runs, n_sets=4, keep_trades=True)
    gap_a, gap_z = S.s_of("2019-07-01"), S.s_of("2019-10-01")
    for t in (got["real"], got["placebo"]):
        e = mk.t[t.entry_ix.to_numpy()]
        x = mk.t[t.exit_ix.to_numpy()]
        assert not ((e < gap_z) & (x >= gap_a)).any()                  # no trade holds a bar of the left-out quarter
    assert got["runs"] == 2


def test_the_placebo_command_after_both_freezes(sealed):
    d = sealed.s4
    g = write_grid(d)
    champs = [("finalist", vid(GOLD, "ST", "ST")), ("champion", vid(GOLD, "SMB", "SMB-X1", exit="XP", stop="SP")),
              ("vst-information-champion", vid(GOLD, "VST", "VS-T")), ("finalist", vid(BTC, "PMAX", "PMAX"))]
    write_data(d, g, not_examinable={(vid(GOLD, "VST", "VS-T"), "e1"): "warm-up"})
    with pytest.raises(S.SealedError):                                   # nothing frozen
        SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv", "e1"), n_sets=3, log=quiet)
    freeze(sealed, champs, round2=False)
    with pytest.raises(S.SealedError):                                   # round 2 not frozen
        SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv", "e1"), n_sets=3, log=quiet)
    freeze(sealed, champs)
    # results_run.csv's dv r14_total of each champion, as run computes it (the shim on the same Exec)
    rows = []
    for _role, v_id in champs:
        v = _champ(v_id)
        mk = market(v.symbol)
        r = S.run_exec3(mk, build(v, S.Context3(mk)), "2021-01-01", "2026-11-13", 1.0)
        rows.append({**{c: g.set_index("vid").loc[v_id, c] if c != "vid" else v_id for c in D.IDENT_COLS},
                     "window": "dv", "start": "2021-01-01", "end": "2026-11-13", **S.scores3(r)})
    D.write_csv(pd.DataFrame(rows), d / D.RESULTS_FILE)
    with pytest.raises(D.DataOrderError, match="after the exam"):         # 9.2 step 12: the exam comes first
        SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv", "e1"), n_sets=3, log=quiet)
    smb = vid(GOLD, "SMB", "SMB-X1", exit="XP", stop="SP")
    exam = write_exam(d, champs, void=[smb])                              # the exam made the SMB champion void
    out = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv", "e1"), n_sets=3, log=quiet)
    assert len(out) == 2 * len(champs)
    assert set(out.role) == {"finalist", "champion", "vst-information-champion"}
    vst = out[(out.vid == vid(GOLD, "VST", "VS-T")) & (out.window == "e1")].iloc[0]
    assert not vst.examinable and vst.word == "not examinable (warm-up)" and np.isnan(vst.p)
    dv = out[out.window == "dv"]
    assert dv.matches_run.astype(bool).all()                             # the real dv trades are run's
    ok = out[out.examinable.astype(bool)]
    assert ((ok.p > 0) & (ok.p <= 1)).all() and (ok.n_sets == 3).all()
    # on the exam's windows the real trades' total R14 is the exam's own (exam.csv's r14_total)
    e1 = ok[ok.window == "e1"].set_index("vid")
    ex1 = exam[exam.window == "e1"].set_index("vid")
    assert len(e1) == 3 and e1.matches_exam.astype(bool).all()
    for v_id in e1.index:
        assert math.isclose(e1.loc[v_id, "real_r14_total"], ex1.loc[v_id, "r14_total"], rel_tol=1e-9)
        assert e1.loc[v_id, "r14_total_exam"] == ex1.loc[v_id, "r14_total"]
    # a champion the exam made void is computed all the same, its lines noted
    assert (out[out.vid == smb].note == SEL.VOID).all() and (out[out.vid != smb].note == "").all()
    assert out[out.vid == smb].examinable.astype(bool).all()
    sets = pd.read_csv(d / SEC.PLACEBO_SETS_FILE)
    assert len(sets) == 3 * len(ok)
    md = (d / SEC.MD_FILE).read_text(encoding="utf-8")
    assert "The placebo entries" in md and SEL.VOID in md
    info = pd.read_csv(d / SEC.INFO_FILE, dtype=str, keep_default_na=False).set_index("command")
    assert info.loc["placebo", "code_changes"] == "" and info.loc["placebo", "both_frozen"] == "True"
    assert info.loc["placebo", "windows"] == "dv;e1" and info.loc["placebo", "env_changes"] == ""
    # an exam total the real trades do not reproduce is reported beside them (matches_exam False), not hidden
    exam.loc[(exam.vid == vid(GOLD, "ST", "ST")) & (exam.window == "e1"), "r14_total"] += 1.0
    D.write_csv(exam, d / SEC.EXAM_CSV)
    again = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("e1",), n_sets=3, log=quiet).set_index("vid")
    assert not bool(again.loc[vid(GOLD, "ST", "ST"), "matches_exam"])
    assert bool(again.loc[vid(BTC, "PMAX", "PMAX"), "matches_exam"])
    # and so is a dv total that is not results_run.csv's (matches_run False), in SECONDARY.md too
    res = D.read_results(d)
    res.loc[res.vid == vid(GOLD, "ST", "ST"), "r14_total"] += 1.0
    D.write_csv(res, d / D.RESULTS_FILE)
    again = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=3, log=quiet).set_index("vid")
    assert not bool(again.loc[vid(GOLD, "ST", "ST"), "matches_run"])
    assert bool(again.loc[vid(BTC, "PMAX", "PMAX"), "matches_run"])
    assert f"the real total R14 is not {D.RESULTS_FILE}" in (d / SEC.MD_FILE).read_text(encoding="utf-8")


def test_the_placebo_refuses_other_code_unless_allowed_and_then_records_it(sealed):
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    snap = D.CodeSnapshot.take(MODULES)
    blobs = {k: snap.blobs[k] for k in snap.result_keys()}
    k0 = sorted(blobs)[0]
    blobs[k0] = "0" * 40
    v_id = vid(BTC, "PMAX", "PMAX")
    freeze(sealed, [("finalist", v_id)], blobs=blobs)
    write_exam(d, [("finalist", v_id)], scores=False)
    with pytest.raises(D.CodeChangedError):
        SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=2, log=quiet)
    assert not (d / SEC.PLACEBO_FILE).exists()
    out = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=2, allow_code_change=True,
                      log=quiet)
    assert len(out) == 1 and k0[5:] in out.code_changes.iloc[0]                  # recorded on the line too
    info = pd.read_csv(d / SEC.INFO_FILE, dtype=str, keep_default_na=False).set_index("command")
    assert info.loc["placebo", "allow_code_change"] == "True" and k0[5:] in info.loc["placebo", "code_changes"]


@pytest.mark.parametrize("command", ["placebo", "transfer"])
def test_other_versions_are_refused_as_the_exam_refuses_them_and_recorded_when_allowed(sealed, command):
    """7.5 item 3: the versions (Python, numpy, pandas, numba) are part of the code's identity: one that differs from
    FINALISTS.md's env lines, or that FINALISTS.md does not record, is refused unless allow_code_change, and then
    recorded."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    v_id = vid(GOLD, "ST", "ST")
    env = D.CodeSnapshot.take(MODULES).env
    run = {"placebo": lambda **kw: SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=2,
                                               log=quiet, **kw),
           "transfer": lambda **kw: SEC.transfer(d, MODULES, COUNTS, loader=LOADER, markets=("AUDUSDm",), log=quiet,
                                                 **kw)}[command]
    write_transfer_data(d, ("AUDUSDm",))
    for other in ({**env, "env numpy": "0.0.0"}, {k: x for k, x in env.items() if k != "env numba"}):
        freeze(sealed, [("finalist", v_id)], env=other)
        write_exam(d, [("finalist", v_id)], scores=False)
        name = "numpy" if "env numba" in other else "numba"
        with pytest.raises(D.CodeChangedError, match=name):
            run()
        got = run(allow_code_change=True)
        info = pd.read_csv(d / SEC.INFO_FILE, dtype=str, keep_default_na=False).set_index("command")
        assert info.loc[command, "env_changes"] == name and info.loc[command, "code_changes"] == ""
        assert info.loc[command, "allow_code_change"] == "True"
        if command == "placebo":                                         # and on each placebo line
            assert got.env_changes.tolist() == [name] and got.code_changes.tolist() == [""]
            assert pd.read_csv(d / SEC.PLACEBO_FILE, dtype=str, keep_default_na=False).env_changes.tolist() == [name]


def _edited_modules(tmp_path: Path):
    """The stub modules with ST's rows in a file of their own (``__file__``): a result file of the code identity that
    a test can edit while a command runs."""
    f = tmp_path / "stub_rules_edited_while_running.py"
    f.write_text("# a stub rule file: its blob is part of the code identity (not a rule)\n", encoding="utf-8")
    st = SimpleNamespace(variants=lambda symbol: _rows(symbol, "st"), build=build,
                         describe=lambda v: f"STUB {v.id}", __file__=str(f))
    return {**MODULES, "st": st}, f


@pytest.mark.parametrize("command", ["placebo", "transfer"])
def test_a_code_file_edited_while_the_command_runs_stops_it_before_anything_is_written(sealed, tmp_path, command):
    """7.5 item 3: the code is hashed again after each symbol (placebo) or market (transfer) and before the files are
    written: a result file edited while the command runs raises CodeChangedError, and no file of it is written."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    mods, f = _edited_modules(tmp_path)
    champs = [("finalist", vid(GOLD, "ST", "ST")), ("finalist", vid(BTC, "PMAX", "PMAX"))]
    freeze(sealed, champs, modules=mods)
    write_exam(d, champs, scores=False)
    write_transfer_data(d, ("AUDUSDm", "NZDUSDm"))

    def loader(symbol, end=None):
        f.write_text(f.read_text(encoding="utf-8") + f"# edited while {symbol} loaded\n", encoding="utf-8")
        return market(symbol)

    with pytest.raises(D.CodeChangedError, match=rf"while {command} ran on .*stub_rules_edited_while_running\.py"):
        if command == "placebo":
            SEC.placebo(d, mods, COUNTS, loader=loader, windows=("dv",), n_sets=2, log=quiet)
        else:
            SEC.transfer(d, mods, COUNTS, loader=loader, markets=("AUDUSDm", "NZDUSDm"), log=quiet)
    written = (SEC.PLACEBO_FILE, SEC.PLACEBO_SETS_FILE) if command == "placebo" else (
        SEC.TRANSFER_FILE, SEC.TRANSFER_VERDICTS_FILE, SEC.TRANSFER_EXAMINABLE_FILE, SEC.TRANSFER_RESULTS_FILE)
    assert not any((d / n).exists() for n in written + (SEC.INFO_FILE, SEC.MD_FILE))


@pytest.mark.parametrize("command", ["placebo", "transfer"])
def test_a_code_file_edited_after_the_last_symbol_or_market_stops_it_before_anything_is_written(sealed, tmp_path,
                                                                                                 monkeypatch, command):
    """7.5 item 3: the last hash comes just before the files are written. A result file edited after the last symbol
    (placebo: while this call's lines are merged with the files of record) or the last market (transfer: while the
    verdicts are computed) raises CodeChangedError there, and no file of the command is written."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    mods, f = _edited_modules(tmp_path)
    roles = [("finalist", vid(GOLD, "ST", "ST"))]
    freeze(sealed, roles, modules=mods)
    write_exam(d, roles, scores=False)
    write_transfer_data(d, ("AUDUSDm",))
    name = "_merge_lines" if command == "placebo" else "generalises"
    real = getattr(SEC, name)

    def edit_then(*a, **k):
        f.write_text(f.read_text(encoding="utf-8") + f"# edited during {name}\n", encoding="utf-8")
        return real(*a, **k)

    monkeypatch.setattr(SEC, name, edit_then)
    where = "before placebo.csv was written" if command == "placebo" else "before the transfer files were written"
    with pytest.raises(D.CodeChangedError, match=rf"{where}\): stub_rules_edited_while_running\.py"):
        if command == "placebo":
            SEC.placebo(d, mods, COUNTS, loader=LOADER, windows=("dv",), n_sets=2, log=quiet)
        else:
            SEC.transfer(d, mods, COUNTS, loader=LOADER, markets=("AUDUSDm",), log=quiet)
    written = (SEC.PLACEBO_FILE, SEC.PLACEBO_SETS_FILE) if command == "placebo" else (
        SEC.TRANSFER_FILE, SEC.TRANSFER_VERDICTS_FILE, SEC.TRANSFER_EXAMINABLE_FILE, SEC.TRANSFER_RESULTS_FILE)
    assert not any((d / n).exists() for n in written + (SEC.INFO_FILE, SEC.MD_FILE))


def test_a_finalists_md_that_records_no_sha256_of_its_inputs_is_refused(sealed):
    """7.5 item 3, as the exam reads it: FINALISTS.md without a sha256 line cannot vouch for run's or select's files."""
    d = sealed.s4
    g = write_grid(d)
    stub_results(d, g)
    write_data(d, g)
    freeze(sealed, [("finalist", vid(GOLD, "ST", "ST"))], inputs=())
    write_exam(d, [("finalist", vid(GOLD, "ST", "ST"))], scores=False)
    for call in (lambda: SEC.comparisons(d, log=quiet), lambda: SEC.multiple_testing(d, B_=20, log=quiet),
                 lambda: SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=2, log=quiet)):
        with pytest.raises(SEC.SecondaryError, match="records no sha256"):
            call()
    assert SEC.frozen_inputs_check(d, SEL.read_frozen(d)) == ["FINALISTS.md records no sha256 of its inputs"]


def test_the_placebo_windows_and_the_study_folders_options(sealed):
    assert SEC._placebo_windows(GOLD, None) == ["dv", "e1", "e2", "e0"]
    assert SEC._placebo_windows(BTC, None) == ["dv", "e1", "e0"]         # e2 is gold's only
    assert SEC._placebo_windows(BTC, ["fwd-1"]) == ["fwd-1"]
    with pytest.raises(ValueError):
        SEC._placebo_windows(GOLD, ["fwd"])                              # fwd before its re-scores: none
    with pytest.raises(D.StudyFolderError):
        SEC.placebo(D.REAL_STUDY_DIR, MODULES, COUNTS, loader=LOADER, log=quiet)
    with pytest.raises(D.StudyFolderError):
        SEC.transfer(D.REAL_STUDY_DIR, MODULES, COUNTS, loader=LOADER, log=quiet)
    # the plan's numbers on the study folder, checked before anything else (the real rule modules are not reached)
    with pytest.raises(D.StudyFolderError, match="1000 sets"):
        SEC.placebo(D.REAL_STUDY_DIR, n_sets=5, log=quiet)
    with pytest.raises(D.StudyFolderError, match="six markets"):
        SEC.transfer(D.REAL_STUDY_DIR, markets=("AUDUSDm",), log=quiet)
    with pytest.raises(D.StudyFolderError, match="5000 resamples"):
        SEC.run_multiple_testing(D.REAL_STUDY_DIR, B_=50, log=quiet)
    with pytest.raises(ValueError, match="placebo windows"):             # a window 7.10 does not name, first too
        SEC.placebo(D.REAL_STUDY_DIR, windows=["fwd"], log=quiet)


def test_the_exam_record_is_the_exams_void_verdicts_and_totals(sealed):
    """exam_record: exam.csv must exist (and rescore_<w>.csv for a re-score window); a champion the exam made void
    (verdict 'void (look-ahead)', lookahead_ok False) is void on every window, one a re-score made void on that window
    only; a 'matched row' line is no champion's verdict; the totals are those of the lines the exam scored."""
    d = sealed.s4
    with pytest.raises(D.DataOrderError, match="after the exam"):
        SEC.exam_record(d, "transfer")
    def line(v, w, role, ok, verdict, la, r14):
        return {"vid": v, "window": w, "role": role, "examinable": ok, "verdict": verdict, "lookahead_ok": la,
                "r14_total": r14}

    D.write_csv(pd.DataFrame([line("a", "e1", "finalist", True, SEL.VOID, False, 1.5),
                              line("a", "e2", "finalist", False, SEL.VOID, False, np.nan),
                              line("b", "e1", "champion", True, "passes the exam", True, -2.0),
                              line("m", "e1", SEC.ROLE_MATCHED, True, "", False, 0.5)]), d / SEC.EXAM_CSV)
    with pytest.raises(D.DataOrderError, match="rescore_fwd-1.csv"):
        SEC.exam_record(d, "placebo", ["dv", "fwd-1"])
    D.write_csv(pd.DataFrame([line("b", "fwd-1", "champion", True, "", False, 3.0)]), d / SEC.rescore_csv("fwd-1"))
    rec = SEC.exam_record(d, "placebo", ["dv", "fwd-1"])
    assert rec.is_void("a") and rec.is_void("a", "dv") and rec.note("a", "e2") == SEL.VOID
    assert not rec.is_void("b") and not rec.is_void("b", "e1") and rec.is_void("b", "fwd-1")
    assert rec.note("b", "dv") == "" and rec.note("b", "fwd-1") == SEL.VOID and not rec.is_void("m")
    assert rec.r14 == {("a", "e1"): 1.5, ("b", "e1"): -2.0, ("m", "e1"): 0.5, ("b", "fwd-1"): 3.0}


def test_the_placebo_p_counts_a_tie_as_at_or_above():
    """7.10: p = (1 + the number of sets with total R14 >= the row's) / 1,001 (n_sets + 1): a set equal to the row's
    counts."""
    assert SEC.placebo_k([1.0, 2.0, 2.0], 2.0) == 2 and SEC.placebo_p([1.0, 2.0, 2.0], 2.0, 3) == 3 / 4
    assert SEC.placebo_p([1.0, 2.0, 2.0], 2.0 + 1e-12, 3) == 1 / 4                # strictly above: none
    assert SEC.placebo_p(np.zeros(1000), 0.0, 1000) == 1.0 and SEC.placebo_p(np.zeros(1000), 1.0, 1000) == 1 / 1001
    with pytest.raises(ValueError):
        SEC.placebo_p([1.0, 2.0], 1.0, 3)


FWD_END = "2027-03-01"                # a synthetic market past fwd-1's end (2027-02-13): loaded after both freezes only


@pytest.mark.parametrize("w", ["e0", "e1", "e2", "fwd-1"])
def test_the_placebo_on_each_sealed_window_opens_only_when_both_freezes_match(sealed, w):
    """PREREG 3.3: the placebo with e0, e1, e2 and the forward window is refused while either FINALISTS.md is missing
    or does not match, through its command and through the shim's guarded entry points themselves (placebo_window on
    the window's runs; for fwd-1 also the load of a market past 2026-11-13), and opens once both match. fwd-1 opens at
    its re-score: on a market past 2027-02-13, with DATA.md's runs and rows of fwd-1 and the re-score's
    rescore_fwd-1.csv, before which its placebo waits (DataOrderError)."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    v_id = vid(GOLD, "ST", "ST")
    roles = [("finalist", v_id)]
    v, mk = _champ(v_id), market(GOLD)
    ex = build(v, S.Context3(mk))
    runs = S.kept_runs3(*S.window_span3(w, GOLD))
    loader = LOADER

    def refused(why):
        with pytest.raises(S.SealedError):
            SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=[w], n_sets=2, log=quiet)
        with pytest.raises(S.SealedError):
            SEC.placebo_window(mk, ex, v, w, runs, n_sets=2)
        if w in S.RESCORE_WINDOWS:                                       # nor is the market it needs loaded
            with pytest.raises(S.SealedError):
                S.TMarket3(GOLD, m1_bars(GOLD, end=FWD_END), S.s_of(FWD_END))
        assert not (d / SEC.PLACEBO_FILE).exists(), why

    refused("nothing frozen")
    freeze(sealed, roles, round2=False)
    refused("round 2 not frozen")
    freeze(sealed, roles)
    (d / (SEL.FINALISTS_MD + ".sha256")).write_text("0" * 64 + "  FINALISTS.md\n", encoding="utf-8")
    assert not S.frozen() and not S.both_frozen()
    refused("this study's FINALISTS.md.sha256 does not match")
    freeze(sealed, roles)
    (sealed.r2 / "FINALISTS.md.sha256").write_text("0" * 64 + "  FINALISTS.md\n", encoding="utf-8")
    assert S.frozen() and not S.both_frozen()
    refused("round 2's FINALISTS.md.sha256 does not match")
    freeze(sealed, roles)
    assert S.both_frozen()
    write_exam(d, roles)
    if w in S.RESCORE_WINDOWS:
        with pytest.raises(D.DataOrderError, match=f"rescore_{w}.csv"):
            SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=[w], n_sets=2, log=quiet)
        # its re-score: the market past the window's end (the load guard opens it now), DATA.md's fwd-1 runs and rows,
        # the re-score's own lines
        mk = market(GOLD, end=FWD_END)
        ex = build(v, S.Context3(mk))
        write_data(d, g, windows=("dv", "e1", "e2", "e0", w))
        write_exam(d, roles, windows=(w,), name=SEC.rescore_csv(w), mk_of=lambda s: market(s, end=FWD_END))
        loader = lambda s, end=None: market(s, end=FWD_END)              # noqa: E731
    got = SEC.placebo_window(mk, ex, v, w, runs, n_sets=2)
    assert got["real_trades"] > 0 and len(got["totals"]) == 2
    out = SEC.placebo(d, MODULES, COUNTS, loader=loader, windows=[w], n_sets=2, log=quiet)
    r = out.iloc[0]
    assert len(out) == 1 and r.window == w and bool(r.examinable) and bool(r.matches_exam)
    assert r.real_trades == got["real_trades"] and r.real_r14_total == got["real_r14_total"] and r.p == got["p"]


def test_the_placebo_files_keep_the_windows_other_calls_computed(sealed):
    """A call replaces the lines of the (row, window) pairs it computes and keeps the others (a re-score's placebo
    --windows fwd-1 keeps the placebo results of record); secondary_info.csv names the windows of its call."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    roles = [("finalist", vid(GOLD, "ST", "ST")), ("finalist", vid(BTC, "PMAX", "PMAX"))]
    freeze(sealed, roles)
    write_exam(d, roles)
    a = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=2, log=quiet)
    first = pd.read_csv(d / SEC.PLACEBO_FILE, dtype=str, keep_default_na=False)
    b = SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("e1",), n_sets=3, log=quiet)
    pl = pd.read_csv(d / SEC.PLACEBO_FILE, dtype=str, keep_default_na=False)
    assert len(a) == 2 and len(b) == 2 and len(pl) == 4
    assert list(zip(pl.vid, pl.window)) == [(roles[0][1], "dv"), (roles[0][1], "e1"), (roles[1][1], "dv"),
                                            (roles[1][1], "e1")]                 # FINALISTS.md's order, then windows'
    assert list(pl.columns) == list(SEC.PLACEBO_COLUMNS)
    kept = pl[pl.window == "dv"].reset_index(drop=True)
    assert kept.equals(first.reset_index(drop=True))                          # the dv lines of record, unchanged
    sets = pd.read_csv(d / SEC.PLACEBO_SETS_FILE)
    assert sorted(sets.groupby(["vid", "window"]).size().tolist()) == [2, 2, 3, 3]
    info = pd.read_csv(d / SEC.INFO_FILE, dtype=str, keep_default_na=False).set_index("command")
    assert info.loc["placebo", "windows"] == "e1" and info.loc["placebo", "lines"] == "4"
    # computing a pair again replaces its lines, never duplicates them
    SEC.placebo(d, MODULES, COUNTS, loader=LOADER, windows=("dv",), n_sets=4, log=quiet)
    pl = pd.read_csv(d / SEC.PLACEBO_FILE)
    assert len(pl) == 4 and (pl[pl.window == "dv"].n_sets == 4).all() and (pl[pl.window == "e1"].n_sets == 3).all()
    sets = pd.read_csv(d / SEC.PLACEBO_SETS_FILE)
    assert sorted(sets.groupby(["vid", "window"]).size().tolist()) == [3, 3, 4, 4]


# ───────────────────────────── 7.10: the transfer check ─────────────────────────────

def test_the_verdict_needs_four_markets_at_both_costs():
    def frame(pos):
        return pd.DataFrame([{"row": "champion", "market": m, "cost": c, "positive": p}
                             for m, (p1, p2) in pos.items() for c, p in ((1.0, p1), (2.0, p2))]
                            + [{"row": "matched Supertrend row", "market": "AUDUSDm", "cost": 1.0, "positive": True}])
    six = dict(zip(S.TRANSFER_SYMBOLS, [(True, True)] * 4 + [(True, False), (False, False)]))
    assert SEC.generalises(frame(six)) == {"examined": 6, "positive": 4, "generalises": True}
    three = dict(zip(S.TRANSFER_SYMBOLS, [(True, True)] * 3 + [(True, False)] * 3))
    assert SEC.generalises(frame(three))["generalises"] is False
    five = dict(zip(S.TRANSFER_SYMBOLS[:5], [(True, True)] * 4 + [(False, True)]))       # US30m not examined
    assert SEC.generalises(frame(five)) == {"examined": 5, "positive": 4, "generalises": True}
    assert SEC.GENERALISE_MIN == 4


def test_the_transfer_starts_are_quarter_starts():
    got = SEC.transfer_starts("US30m")
    assert got[0] == ("tr", S.s_of("2021-01-01")) and got[1] == ("tr from 2021-04-01", S.s_of("2021-04-01"))
    assert got[-1][0] == "tr from 2026-10-01" and len(got) == 24


def _closed_4h(mk, at) -> int:
    b = mk.tbars("4H")
    return int(np.searchsorted(np.asarray(b.tc)[np.asarray(b.complete, bool)], S.s_of(at), side="right"))


def test_the_transfer_check_after_both_freezes_and_the_exam(sealed):
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    st, st_e, pm = vid(GOLD, "ST", "ST"), vid(GOLD, "ST", "ST", filt="E200"), vid(BTC, "PMAX", "PMAX")
    champs = [("finalist", st), ("champion", st_e), ("finalist", pm)]
    with pytest.raises(S.SealedError):
        SEC.transfer(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    freeze(sealed, champs)
    with pytest.raises(D.DataOrderError, match="EXAM.md"):
        SEC.transfer(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    (d / SEC.EXAM_MD).write_text("# the exam (a test's)\n", encoding="utf-8")
    with pytest.raises(D.DataOrderError, match="exam.csv"):
        SEC.transfer(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    write_exam(d, champs, void=[st_e], scores=False)                    # the exam made the E200 champion void
    with pytest.raises(D.DataOrderError, match="part 1"):
        SEC.transfer(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    # a trade of the ST champion open on USDCHFm: plant a flagged bar inside it (an earlier decision cannot see it)
    clean = market("USDCHFm")
    tv = C.transfer_variant(_champ(st), "USDCHFm")
    r = S.run_exec3(clean, build(tv, S.Context3(clean)), "2021-01-01", "2026-11-13", 1.0)
    long_ = r.trades[(r.trades.exit_ix - r.trades.entry_ix) > 3].iloc[0]
    spike = int(long_.entry_ix) + 2
    loader = lambda s, end=None: market(s, spike_at=spike if s == "USDCHFm" else None)   # noqa: E731
    write_transfer_data(d, S.TRANSFER_SYMBOLS)
    out = SEC.transfer(d, MODULES, COUNTS, loader=loader, log=quiet)
    tex, tr, ver = out["examinable"], out["transfer"], out["verdicts"]
    assert set(tr.vid.str.split("|").str[0]) == set(S.TRANSFER_SYMBOLS)
    # the rows are the frozen ones moved unchanged, with their matched Supertrend row beside
    e = tex.set_index(["from_id", "market"])
    assert e.loc[(st, "AUDUSDm"), "vid"] == C.transfer_variant(_champ(st), "AUDUSDm").id
    assert e.loc[(pm, "AUDUSDm"), "matched_id"] == vid("AUDUSDm", "ST", "ST")
    # the window: 2021-01-01 where the warm-up fits; US30m's E200 row from the first quarter start at which it fits
    assert e.loc[(st, "AUDUSDm"), "start"] == "2021-01-01" and e.loc[(st, "US30m"), "start"] == "2021-01-01"
    us30 = market("US30m")
    start = e.loc[(st_e, "US30m"), "start"]
    assert start > "2021-01-01" and _closed_4h(us30, start) >= 461
    prev = [q for _n, q in SEC.transfer_starts("US30m") if q < S.s_of(start)][-1]
    assert _closed_4h(us30, S.utc(prev).strftime("%Y-%m-%d")) < 461     # the quarter before did not fit
    # the figures are the shim's on those runs, at x1.0 and x2.0, in R
    row = tr[(tr.from_id == pm) & (tr.market == "AUDUSDm") & (tr.row == "champion") & (tr.cost == 2.0)].iloc[0]
    tvp = C.transfer_variant(_champ(pm), "AUDUSDm")
    mk = market("AUDUSDm")
    ex = build(tvp, S.Context3(mk))
    runs = S.kept_runs3(*S.window_span3("tr", "AUDUSDm"))
    sc = S.scores_runs3(S.run_runs3(mk, ex, runs, 2.0), x1_runs=S.run_runs3(mk, ex, runs, 1.0))
    assert row.r_total == sc["r_total"] and row.r14_per_year == sc["r14_per_year"] and row.trades == sc["trades"]
    assert len(tr[(tr.from_id == pm) & (tr.market == "AUDUSDm")]) == 4  # champion and matched row, two costs
    # silver: the ST-family champion's row is not a clean test
    lab = tr.set_index(["from_id", "market", "row", "cost"]).label
    assert lab[(st, "XAGUSDm", "champion", 1.0)] == SEC.NOT_CLEAN and lab[(pm, "XAGUSDm", "champion", 1.0)] != \
        SEC.NOT_CLEAN
    assert lab[(st, "AUDUSDm", "champion", 1.0)] != SEC.NOT_CLEAN
    # the flagged bar: the trades that hold it are left out of the 'without' figures
    f = tr[(tr.from_id == st) & (tr.market == "USDCHFm") & (tr.row == "champion") & (tr.cost == 1.0)].iloc[0]
    assert f.flagged_trades >= 1 and f.r_total_without_flagged != f.r_total
    # the verdict: R > 0 at both costs on at least 4 of the markets examined
    v = ver.set_index("from_id")
    for c in (st, st_e, pm):
        rows = tr[(tr.from_id == c) & (tr.row == "champion")]
        pos = sum(all(rows[(rows.market == m)].positive.astype(bool)) for m in set(rows.market))
        assert v.loc[c, "positive"] == pos and bool(v.loc[c, "generalises"]) == (pos >= 4)
        assert v.loc[c, "examined"] == len(set(rows.market)) == 6
    # the champion the exam made void is transferred all the same, its verdict and champion lines noted
    assert v.loc[st_e, "note"] == SEL.VOID and (v.loc[[st, pm], "note"].fillna("") == "").all()
    assert (tr[(tr.from_id == st_e) & (tr.row == "champion")].note == SEL.VOID).all()
    assert (tr[(tr.from_id != st_e) | (tr.row != "champion")].note.fillna("") == "").all()
    md = (d / SEC.MD_FILE).read_text(encoding="utf-8")
    assert "The transfer check" in md and SEL.VOID in md
    # results_tr.csv: the transfer rows in results_run.csv's layout (window tr, x1.0 and _x2, from_id in params);
    # gold's and BTC's matched Supertrend rows share an id on a transfer market, and from_id tells them apart
    rt = D.read_results(d, SEC.TRANSFER_RESULTS_FILE)
    assert list(rt.columns[:len(D.IDENT_COLS)]) == list(D.IDENT_COLS) and {"r_total", "r_total_x2", "r14_per_year",
                                                                           "r_total_noflag", "r_total_noflag_x2",
                                                                           "status", "matched"} <= set(rt.columns)
    assert (rt.window == "tr").all() and (rt.status == "transfer information").all() and not rt.eligible.any()
    aud = rt[rt.symbol == "AUDUSDm"]
    froms = sorted(json.loads(x)["from_id"] for x in aud.params)
    assert froms == sorted([st, st_e, pm, vid(BTC, "ST", "ST")])             # st is st_e's matched row as well
    assert (aud.vid == vid("AUDUSDm", "ST", "ST")).sum() == 2
    line = aud[aud.params.map(lambda x: json.loads(x)["from_id"]) == pm].iloc[0]
    assert line.r_total_x2 == row.r_total and line.start == "2021-01-01"


def test_the_transfer_leaves_out_a_market_the_data_rule_cannot_examine(sealed):
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    st = vid(GOLD, "ST", "ST")
    freeze(sealed, [("finalist", st)])
    write_exam(d, [("finalist", st)], scores=False)
    bad = [q for q, _a, _z in S.window_quarters3(*S.window_span3("tr", "NZDUSDm"))][:14]
    write_transfer_data(d, ("AUDUSDm", "NZDUSDm"), deficient={"NZDUSDm": bad})
    out = SEC.transfer(d, MODULES, COUNTS, loader=LOADER, markets=("AUDUSDm", "NZDUSDm"), log=quiet)
    e = out["examinable"].set_index("market")
    assert e.loc["NZDUSDm", "word"] == "not examinable (data)" and not bool(e.loc["NZDUSDm", "examinable"])
    assert e.loc["NZDUSDm", "quarters_kept"] == "10 of 24"
    assert set(out["transfer"].market) == {"AUDUSDm"}
    v = out["verdicts"].iloc[0]
    assert v.examined == 1 and not v.generalises and "NZDUSDm (not examinable (data))" in v.not_examined


def test_the_transfer_needs_part_1s_quarters_and_checks_them_against_its_runs(sealed):
    """3.7 on tr: data_quarters.csv is required (a missing file is not an empty one), must hold the market's quarters
    of tr, and its deficient quarters must give data_runs.csv's runs and examinability (kept_runs3, examinable_data3);
    DataOrderError otherwise, so the data rule is never dropped silently."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    roles = [("finalist", vid(GOLD, "ST", "ST"))]
    freeze(sealed, roles)
    write_exam(d, roles, scores=False)
    write_transfer_data(d, ("AUDUSDm",))
    qp, rp = d / DATA.FILES["quarters"], d / DATA.FILES["runs"]
    good_q = pd.read_csv(qp, dtype=str, keep_default_na=False)
    good_r = pd.read_csv(rp, dtype=str, keep_default_na=False)

    def run():
        return SEC.transfer(d, MODULES, COUNTS, loader=LOADER, markets=("AUDUSDm",), log=quiet)

    qp.unlink()
    with pytest.raises(D.DataOrderError, match="part 1 has not run for it"):   # missing, not read as empty
        run()
    good_q[good_q.symbol != "AUDUSDm"].to_csv(qp, index=False)                 # no quarter of the market's tr
    with pytest.raises(D.DataOrderError, match="quarters of tr"):
        run()
    bad = good_q.copy()
    bad.loc[bad.quarter == "2023-Q2", "deficient"] = "True"                   # a quarter data_runs.csv keeps
    bad.to_csv(qp, index=False)
    with pytest.raises(D.DataOrderError, match="disagree"):
        run()
    good_q.to_csv(qp, index=False)
    r = good_r.copy()
    r.loc[(r.symbol == "AUDUSDm") & (r.window == "tr"), "examinable_data"] = "False"
    r.to_csv(rp, index=False)
    with pytest.raises(D.DataOrderError, match="examinable"):
        run()
    good_r.to_csv(rp, index=False)
    assert not (d / SEC.TRANSFER_FILE).exists()
    assert set(run()["transfer"].market) == {"AUDUSDm"}


def test_results_tr_has_a_line_per_start_of_a_matched_row_two_champions_share(sealed):
    """7.10, results_tr.csv: on US30m (synthetic data from 2020-11) gold's ST|F0 runs tr from 2021-01-01, and gold's
    ST|E200, whose 200-bar EMA on 4H does not fit by then, from a later quarter start, with its matched row (the US30m
    ST row from gold's ST) over the same span. That row has one line per start, each the transfer.csv row of its span."""
    d = sealed.s4
    g = write_grid(d)
    write_data(d, g)
    st, st_e = vid(GOLD, "ST", "ST"), vid(GOLD, "ST", "ST", filt="E200")
    roles = [("finalist", st), ("champion", st_e)]
    freeze(sealed, roles)
    write_exam(d, roles, scores=False)
    write_transfer_data(d, ("US30m",))
    tr = SEC.transfer(d, MODULES, COUNTS, loader=LOADER, markets=("US30m",), log=quiet)["transfer"]
    rt = D.read_results(d, SEC.TRANSFER_RESULTS_FILE)
    rt = rt.assign(from_id=rt.params.map(lambda x: json.loads(x)["from_id"]))
    us = vid("US30m", "ST", "ST")
    mine = rt[(rt.vid == us) & (rt.from_id == st)].sort_values("start").reset_index(drop=True)
    assert len(mine) == 2 and mine.start[0] == "2021-01-01" and mine.start[1] > "2021-01-01"
    assert rt[rt.from_id == st_e].start.tolist() == [mine.start[1]]          # the E200 champion's own line
    for line in mine.itertuples(index=False):
        one = tr[(tr.vid == us) & (tr.start == line.start)]
        assert len(one) == 2                                                 # x1.0 and x2.0 of that span
        x1, x2 = one[one.cost == 1.0].iloc[0], one[one.cost == 2.0].iloc[0]
        assert (line.trades, line.r14_per_year, line.r_total) == (x1.trades, x1.r14_per_year, x1.r_total)
        assert line.r_total_x2 == x2.r_total and line.end == x1.end
    assert mine.trades[0] != mine.trades[1]                                  # two spans, two results
    assert len(rt) == len(set(zip(rt.vid, rt.from_id, rt.start)))


# ───────────────────────────── the command line, the plan's numbers, the static scan ─────────────────────────────

def test_the_command_line(sealed, capsys):
    d = sealed.s4
    g = write_grid(d)
    stub_results(d, g)
    write_data(d, g)
    assert SEC.main(["compare", "--study-dir", str(d)]) == 0
    assert (d / SEC.WORDS_FILE).exists()
    assert SEC.main(["md", "--study-dir", str(d)]) == 0
    assert SEC.main(["secondary-md", "--study-dir", str(d)]) == 0                       # the driver's name for it
    assert "The comparisons" in (d / SEC.MD_FILE).read_text(encoding="utf-8")
    assert SEC.main(["placebo", "--study-dir", str(d), "--rules", __file__]) == 2       # nothing frozen
    assert "SealedError" in capsys.readouterr().err
    assert SEC.main(["placebo", "--rules", __file__]) == 2                              # --rules needs --study-dir
    assert "StudyFolderError" in capsys.readouterr().err
    assert SEC.main(["transfer", "--study-dir", str(d), "--rules", __file__]) == 2
    assert "SealedError" in capsys.readouterr().err


def test_the_plans_numbers():
    assert (SEC.MT_WINDOW, SEC.MT_COST, SEC.SPA_RESAMPLES, SEC.SPA_BLOCK, SEC.SPA_SEED) == ("dv", 1.0, 5000, 8.0,
                                                                                            20261128)
    assert (SEC.PLACEBO_SETS, SEC.PLACEBO_SEED, SEC.PLACEBO_COST, SEC.PLACEBO_EXAMS) == (1000, 20261128, 1.0,
                                                                                         ("e1", "e2", "e0"))
    assert SEC.TRANSFER_SYMBOLS == ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm", "US30m")
    assert (SEC.TRANSFER_WINDOW, SEC.TRANSFER_COSTS, SEC.GENERALISE_MIN) == ("tr", (1.0, 2.0), 4)
    assert S.window_span3("tr", "US30m") == ("2021-01-01", "2026-11-13")
    assert (SEC.COMPARE_WINDOWS, SEC.INFO_WINDOWS, SEC.EXAM_INFO_WINDOWS) == (("d", "v"), ("dv",), ("e1", "e2"))
    assert SEC.LEVELS == (("symbol",), ("symbol", "tf"), ("symbol", "script"))
    assert SEC.NOT_COUNTED == ("improve", "balke", "optimise", "sweeps", "levers", "robustness", "candidates")
    # the words of 7.9's two files (tradeiq3_report reads and checks them by these; it computes none of 7.9)
    assert (SEC.MT_FILE, SEC.CUMULATIVE_FILE) == ("multiple_testing.csv", "cumulative_count.csv")
    assert (SEC.MT_SPA, SEC.MT_DSR, SEC.MT_BEST) == ("SPA and Reality Check", "deflated Sharpe",
                                                     "the highest dv weekly Sharpe")
    assert (SEC.CUM_THIS, SEC.CUM_TOTAL, SEC.CUM_BOTH) == ("study 4 (this study)", "total (a lower bound)", "both")
    assert inspect.signature(SEC.multiple_testing).parameters["B_"].default == 5000
    assert inspect.signature(SEC.placebo).parameters["n_sets"].default == 1000
    assert inspect.signature(SEC.placebo_draws).parameters["seed"].default == 20261128
    # 7.12's lists: the EMA against the SMA (C1), the controls, the exits and plans of C6, the second trend line (C3)
    # and claim 66 (b)'s other family; the combinations' K as one comparison
    assert SEC.EMA_SMA == {"E200": "F1", "E200-4H": "F2-4H", "E200-1D": "F2-1D"}
    assert {k: v[0] for k, v in SEC.CONTROLS.items()} == {"RMI-R": "RMI", "AT-R": "AT", "VS-H": "VS-T", "SNP-X": "SNP",
                                                          "SMB-CH": "SMB"}
    assert SEC.EXIT_TOKENS == ("XT2", "XT3", "XBE", "XTL") and SEC.PLAN_RULES == ("SNP-M", "SMB-X1")
    assert SEC.AG_FILTERS == ("AG-PPST", "AG-PMAX", "AG-ST") and SEC.OTHER_FAMILY == ("E200", "ADX20", "D50")
    assert SEC.K_AGAINST == "K" and SEC.WORDS == ("helps", "does not help", "mixed")
    assert SEC.C1_WORDS[0] == "the EMA does better than the SMA"
    assert SEC.PLACEBO_WINDOW_ORDER == ("dv", "e1", "e2", "e0", "fwd-1", "fwd-2")


def test_the_readings_say_when_they_are_logged():
    """The plan's header: a reading is in DEVIATIONS.md before the result it could affect exists. 7.9's and 7.12's
    (and 7.5 item 3's) before run, since multiple-testing and compare read run's files right after select; 7.10's
    before transfer and placebo."""
    steps = dict(SEC.LOG_BEFORE)
    assert list(steps) == ["run", "transfer and placebo"]
    assert SEC.READINGS == steps["run"] + steps["transfer and placebo"] and len(set(SEC.READINGS)) == len(SEC.READINGS)
    for r in SEC.READINGS:
        early = r.startswith(("7.9", "7.12", "7.5 item 3"))
        assert early == (r in steps["run"]) and (not early) == r.startswith("7.10"), r[:40]
    assert any("'K'" in r and "against_filter" in r for r in steps["run"])          # the K reading, before compare


def test_the_exam_files_named_here_are_the_exams():
    """exam.csv, rescore_<w>.csv, the role of a matched row and the void word are tradeiq3_exam's own."""
    from backtesting.research import tradeiq3_exam as EX
    assert SEC.EXAM_CSV == EX.FILES["exam"] and SEC.EXAM_MD == EX.FILES["md"]
    assert SEC.EXAM_RESULTS_FILE == EX.FILES["results"]
    assert SEC.ROLE_MATCHED == EX.ROLE_MATCHED and SEC.VOID == EX.VOID
    assert all(SEC.rescore_csv(w) == EX._rescore_files(w)["rows"] for w in EX.RESCORE_WINDOWS)


@pytest.mark.parametrize("rel", ["backtesting/research/tradeiq3_secondary.py", "tests/test_tradeiq3_secondary.py"])
def test_the_static_scan_passes_these_files(rel):
    found = STATIC.scan(rel).findings
    assert not found, "\n".join(map(str, found))
