"""
Study 4's accounts and the comparison page's files (``backtesting/research/tradeiq3_accounts.py``: PREREG 4.7, 7.11
and 9.1), on the stub rule modules of ``tests/tradeiq3_stub_select.py`` (seeded stubs, not study 4 rules) and
synthetic markets of one bar every 30 minutes from the symbols' data starts (gold 2016-01-03, BTC 2018-01-01) to their
data ends (2026-11-26, 2026-11-27), served as the shim's ``TMarket3`` through its load guard. No real market data is
read: the driver's default loader, its Binance and store identities and its discovery of the real rule modules raise,
and the guard's folders are tmp folders.

One stub study is built once (``base``): the first half's ``run`` inside the open span, DATA.md part 1's runs and part
2's rows and statuses for the stub grid, ``select``, then stub freezes of both studies (FINALISTS.md with the roles,
the inputs' sha256, the versions and the code's blobs, and its .sha256; round 2's), a stub EXAM.md, and the accounts
twice: before round 2's exam (the pre-2021 gate shut) and after it (``exam_verdict.csv``). The tests read it or copy it.

* The plan's numbers and the page's contract (checked against compare_page.py's source, parsed, never imported); the
  names other modules own (tradeiq3_exam's files and verdict words, round 2's exam_verdict.csv, read from
  bot_filters2.py's source, never imported, and tradeiq3_report's note of the best rows).
* The gates: before both freezes (account_of and account_rows3 refuse every window, 5y included), before this study's
  exam, outside the guard's folder, other inputs, other code, other versions, other data served to 2026-11-13 (each
  refused, and with ``allow_code_change`` recorded), the real page folders from a test folder; at a forward re-score
  DATA.md's files are checked by the selection they give, not by sha256.
* 7.11: the focus rows (FINALISTS.md's roles and each family's best row, champion first, else 7.4's order of the
  selectable rows that are no duplicates and not 'not ranked', marked 'not qualifying'; VST's from the VST
  information rows), their windows and costs, e0 where examinable, fwd-1 only once the data reach it, every other row
  on 5y and 1y and, after both exams, 8y and new; the data rule's runs.
* 4.7: the accounts equal the shim's (account_curve3, scores3, buy_and_hold3, day_marks) run for run; the unit rule
  replayed trade by trade gives their finals; the weeks and quarters are the shim's; a wiped account's curve stops at
  the wipe-out.
* 9.1: the main page holds the focus rows and buy-and-hold, the study page every gold and BTC row with its run's
  scores and the exam's (its void lines left out, its words in the row notes); a void champion's rows say so; costs
  1.0 and 1.5; the sample column; the pre-2021 gate; compare_page.validate passes them and refuses a broken export
  with the old files kept; the budget (the study page keeps every curve, compare_page's own log read); the published
  runs beside the accounts; the exam words; the command line; the static scan of 3.3.
"""

from __future__ import annotations

import ast
import hashlib
import math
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
from backtesting.research import tradeiq3_accounts as A
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_exam as E
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_report as R
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_select as SEL

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_stub_select as SS  # noqa: E402
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, FX = S.GOLD, S.BTC, SS.FX
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
DAY, HOUR, STEP = 86400, 3600, 1800
INPUTS = (D.GRID_FILE, D.RESULTS_FILE, SEL.QUAL_FILE, SEL.CHAMPS_FILE, DATA.FILES["rows"], DATA.FILES["status"],
          DATA.FILES["runs"])
# a not-eligible row kept out of e1 (its status stays 'not eligible'): 8y and new say so in their notes
SA_ROW = {s: C.make_id(s, "4H", "ST", "ST", "LS", "F0", "X0", "SA") for s in S.SYMBOLS}


def quiet(*_a, **_k):
    pass


def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


def _seal(mp, s4: Path, r2: Path) -> None:
    """The guard reads tmp folders; real market data and the real rule modules cannot be reached; the code identity is
    the frozen harness, the drivers and the stubs (tests/test_tradeiq3_select.py's seal)."""
    mp.setattr(S, "STUDY_DIR", s4)
    mp.setattr(S, "ROUND2_DIR", r2)
    mp.setattr(D, "port_files", lambda: [])
    mp.setattr(D, "rule_files", lambda: [])
    mp.setattr(D, "RUN_CODE", FROZEN_RUN_CODE)
    for name in ("_load_default", "binance_identity", "store_spans"):
        mp.setattr(D, name, _real)
    mp.setattr(D, "find_modules", _rules)


# ───────────────────────────── synthetic markets from the data start to the data end ─────────────────────────────

START = {GOLD: "2016-01-03", BTC: "2018-01-01", FX: "2020-12-01"}
PRICE = {GOLD: (1200.0, 0.0015, 0.20), BTC: (9000.0, 0.004, 15.0), FX: (1.2, 0.0006, 0.00008)}
_RAW: dict = {}
_MARKETS: dict = {}


def raw(symbol: str) -> dict:
    """Seeded bars every 30 minutes from the symbol's data start to its data end: BTC around the clock, gold and
    EURUSDm in gold's week (Sunday 22:00 to Friday 21:00 UTC, without 21:00-22:00); a random walk with an upward drift
    strong enough that some long accounts outgrow 10 units and some are wiped."""
    if symbol not in _RAW:
        rng = np.random.default_rng(int(hashlib.sha256(("accounts" + symbol).encode()).hexdigest()[:8], 16))
        t = np.arange(S.s_of(START[symbol]), S.data_end_s(symbol) - 60, STEP, dtype=np.int64)
        if symbol != BTC:
            hour, weekday = (t % DAY) // HOUR, ((t // DAY) + 4) % 7          # weekday 0 = Sunday
            t = t[(weekday != 6) & ~((weekday == 0) & (hour < 22)) & ~((weekday == 5) & (hour >= 21)) & (hour != 21)]
        p0, vol, spread = PRICE[symbol]
        n = len(t)
        c = p0 * np.exp(np.cumsum(rng.normal(0.00002, vol, n)))
        o = np.concatenate(([p0], c[:-1]))
        h = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.3 * vol, n)))
        lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.3 * vol, n)))
        _RAW[symbol] = {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": spread * (1.0 + 0.3 * rng.random(n)),
                        "n": rng.integers(5, 60, n).astype(np.float64)}
    return _RAW[symbol]


def LOADER(symbol: str, end=None) -> S.TMarket3:                       # noqa: N802 - the driver's loader(symbol, end)
    """The synthetic market cut at ``end`` (default: the symbol's data end, which the guard opens only after both
    freezes); BTC with synthetic Binance klines of the hours that end by then."""
    end_s = S.data_end_s(symbol) if end is None else int(S.s_of(end))
    key = (symbol, end_s)
    if key not in _MARKETS:
        r = raw(symbol)
        keep = r["t"] + 60 <= end_s
        mk = S.TMarket3(symbol, {k: v[keep] for k, v in r.items()}, end_s)
        if symbol == BTC:
            hours = np.arange(S.s_of(START[BTC]), end_s, HOUR, dtype=np.int64)
            vol = 40.0 + 30.0 * np.random.default_rng(20180101).random(len(hours))
            mk._binance = {"t": hours, "volume": vol, "off_hour": np.zeros(len(hours), bool)}
            mk.klines = {"root": "synthetic", "last_day": str(S.utc(end_s - 1).date())}
        _MARKETS[key] = mk
    return _MARKETS[key]


# ───────────────────────────── the stub study ─────────────────────────────

def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_runs(d: Path, split=None, trim=None, drop=None) -> None:
    """DATA.md part 1's data_runs.csv for the exam windows (tradeiq3_data's layout): one run each, the window itself,
    unless ``split`` {(symbol, window): [(a, z), ...]}, ``trim`` {(symbol, window): (a, z)} or ``drop`` {(symbol,
    window)} (no run kept, not examinable (data)) say otherwise."""
    rows = []
    for s in S.SYMBOLS:
        for w in ("e1", "e2", "e0"):
            if s not in S.WINDOWS[w]:
                continue
            a, z = S.window_span3(w, s)
            runs = (split or {}).get((s, w)) or [(trim or {}).get((s, w), (a, z))]
            if (s, w) in (drop or set()):
                rows.append({"symbol": s, "window": w, "run": 0, "start": "", "end": "", "examinable_data": False,
                             "rule": "the data rule (3.7)"})
                continue
            for k, (x, y) in enumerate(runs, 1):
                rows.append({"symbol": s, "window": w, "run": k, "start": x, "end": y, "examinable_data": True,
                             "rule": "the data rule (3.7)"})
    pd.DataFrame(rows).to_csv(Path(d) / DATA.FILES["runs"], index=False)


def stub_freeze(d: Path, roles, snap: D.CodeSnapshot, inputs=INPUTS, blob_edit=None) -> None:
    """FINALISTS.md in tradeiq3_select's grammar (the roles, the inputs' sha256, the versions, the code's blobs;
    ``blob_edit`` {key: id} records other code) and its .sha256."""
    blobs = {k: snap.blobs[k] for k in snap.result_keys()}
    blobs.update(blob_edit or {})
    lines = ["# stub FINALISTS.md (tests)", "", "```text"] + [f"{r} {v}" for r, v in roles] + ["```", "", "```text"]
    lines += [f"sha256 {n} {sha(Path(d) / n)}" for n in inputs] + ["```", "", "```text"]
    lines += [f"env {k[4:]} {v}" for k, v in snap.env.items()] + [f"{k} {v}" for k, v in blobs.items()] + ["```", ""]
    (Path(d) / "FINALISTS.md").write_text("\n".join(lines), encoding="utf-8")
    (Path(d) / "FINALISTS.md.sha256").write_text(f"{sha(Path(d) / 'FINALISTS.md')}  FINALISTS.md\n", encoding="utf-8")


def freeze_round2(r2: Path) -> None:
    (r2 / "FINALISTS.md").write_text("# round 2's stub FINALISTS.md (tests)\n", encoding="utf-8")
    (r2 / "FINALISTS.md.sha256").write_text(f"{sha(r2 / 'FINALISTS.md')}  FINALISTS.md\n", encoding="utf-8")


def run_accounts(study: Path, compare: Path, **kw):
    return A.accounts(study, compare_dir=compare, page_dir=study / A.PAGE_DATA, modules=SS.MODULES, counts=SS.COUNTS,
                      workers=kw.pop("workers", 2), loader=kw.pop("loader", LOADER), log=kw.pop("log", quiet), **kw)


def rehash(d: Path) -> None:
    """FINALISTS.md.sha256 again, after a test edited FINALISTS.md (the guard then still sees a freeze)."""
    (Path(d) / "FINALISTS.md.sha256").write_text(f"{sha(Path(d) / 'FINALISTS.md')}  FINALISTS.md\n",
                                                  encoding="utf-8")


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    """The stub study: run, DATA.md's files, select, both stub freezes, EXAM.md, then the accounts before round 2's
    exam (``before``: a copy of the study folder's files and both pages) and after it."""
    root = tmp_path_factory.mktemp("accounts")
    study, r2, compare = root / "study", root / "round2", root / "compare"
    r2.mkdir()
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, study, r2)
        stats = D.run(study, SS.MODULES, SS.COUNTS, workers=2, loader=LOADER, log=quiet)
        assert stats["missing"] == []
        grid = D.read_grid(study)
        SS.write_data_files(study, grid, not_examinable={SA_ROW[s]: ("e1", "warm-up") for s in S.SYMBOLS})
        write_runs(study)
        sel = SEL.select(study, SS.MODULES, SS.COUNTS, loader=LOADER, decisions=False, log=quiet)
        focus = A.focus_of(A.read_qualification(study), sel.roles)
        no_e0 = sorted(v for v in focus if v.startswith(GOLD))[0]           # a focus row kept out of e0
        SS.write_data_files(study, grid, not_examinable={**{SA_ROW[s]: ("e1", "warm-up") for s in S.SYMBOLS},
                                                         no_e0: ("e0", "warm-up")})
        snap = D.CodeSnapshot.take(SS.MODULES)
        stub_freeze(study, sel.roles, snap)
        freeze_round2(r2)
        (study / "EXAM.md").write_text("# stub EXAM.md (tests)\n", encoding="utf-8")    # the exam's own name
        assert S.both_frozen() and not A.exams_done()
        first = run_accounts(study, compare)
        before = root / "before"
        shutil.copytree(study, before / "study", ignore=shutil.ignore_patterns("run_parts"))
        shutil.copytree(compare, before / "compare")
        (r2 / "exam_verdict.csv").write_text("vid,window,word\n", encoding="utf-8")       # bot_filters2's own name
        assert A.exams_done()
        second = run_accounts(study, compare)
    return SimpleNamespace(root=root, study=study, r2=r2, compare=compare, before=before, grid=grid, roles=sel.roles,
                           focus=focus, no_e0=no_e0, first=first, second=second)


@pytest.fixture(autouse=True)
def sealed(tmp_path, monkeypatch):
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    _seal(monkeypatch, s4, r2)
    return s4


def use(monkeypatch, study: Path, r2: Path) -> None:
    """The guard reads ``study`` and ``r2`` (the stub study or a copy of it)."""
    monkeypatch.setattr(S, "STUDY_DIR", study)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)


def copy_of(base, d: Path) -> SimpleNamespace:
    """The stub study, round 2's folder and the comparison folder copied into ``d``/copy (the parts included)."""
    d = Path(d) / "copy"
    shutil.copytree(base.study, d / "study")
    shutil.copytree(base.r2, d / "round2")
    shutil.copytree(base.compare, d / "compare")
    return SimpleNamespace(study=d / "study", r2=d / "round2", compare=d / "compare")


TEXT = ("vid", "module", "symbol", "tf", "family", "script", "group", "status", "status_7_2", "role", "best_of",
        "window", "page_window", "start", "end", "sample", "note", "account_wiped_at")


def read_acc(d: Path) -> pd.DataFrame:
    """accounts.csv: its numbers exactly as written (empty: NaN), its text columns as text."""
    return pd.read_csv(Path(d) / A.ACCOUNTS_FILE, float_precision="round_trip", dtype={c: str for c in TEXT})


def same(a, b) -> bool:
    """Two numbers equal, or both missing."""
    a, b = float(a), float(b)
    return a == b or (math.isnan(a) and math.isnan(b))


def contract(d: Path):
    se = pd.read_csv(Path(d) / f"{A.SID}__series.csv", dtype=str, keep_default_na=False)
    me = pd.read_csv(Path(d) / f"{A.SID}__metrics.csv", dtype=str, keep_default_na=False)
    return se, me


# ───────────────────────────── the plan's numbers and the page's contract ─────────────────────────────

def test_the_plans_numbers():
    assert (A.ACCOUNT_USD, A.UNIT_STEP_USD, A.UNIT_MAX) == (2000.0, 2500.0, 10)                     # 4.7
    assert A.FOCUS_WINDOWS == ("full", "e1", "e2", "e0", "fwd", "fwd-1", "fwd-2", "8y", "5y", "new", "1y")  # 7.11
    assert A.FOCUS_COSTS == (1.0, 1.5, 2.0) and A.PAGE_COSTS == (1.0, 1.5) and A.INFO_COSTS == (2.0,)
    assert (A.ALL_WINDOWS, A.LATE_WINDOWS, A.ALL_COSTS) == (("5y", "1y"), ("8y", "new"), (1.0,))
    want = {**{w: "in" for w in ("d", "v", "dv", "cw", "5y", "1y", "cw-a", "cw-b")},                 # 7.11's column
            **{w: "out" for w in ("e1", "new", "e2", "e0", "fwd", "fwd-1", "fwd-2")}, "full": "mixed", "8y": "mixed"}
    assert A.SAMPLE_OF == want
    assert A.page_key("full") == "s4-full" and all(A.page_key(w) == w for w in A.FOCUS_WINDOWS if w != "full")
    assert A.pre_2021("2020-12-31") and not A.pre_2021("2021-01-01")
    assert A.BUDGET_MB == 11.6 and A.SID == "tradeiq_supertrend"
    for w, span in A.COMMON.items():                                     # the page's windows are the plan's (3.1)
        assert S.window_span3(w, GOLD) == span == S.window_span3(w, BTC)
    assert S.window_span3("e1", GOLD) == A.COMMON["new"]                 # new = e1 (3.1)


def test_the_names_other_modules_own():
    """The gates and the study page read files and words other modules write: this study's exam (tradeiq3_exam), round
    2's `verdict` command (bot_filters2.py, its source read, never imported) and tradeiq3_report, which finds the best
    rows by their note. The other tests write those files through this module's constants, so a wrong name would pass
    them all: here each is pinned to its owner's."""
    assert A.EXAM_MD == E.FILES["md"] == "EXAM.md"
    assert A.EXAM_FILE == E.FILES["exam"] and A.EXAM_RESULTS == E.FILES["results"]
    assert A.SCORED_FILES[:2] == ((D.RESULTS_FILE, D.QUARTERS_FILE), (E.FILES["results"], None))
    assert [f for f, _q in A.SCORED_FILES[2:]] == [E._rescore_files(w)["results"] for w in S.RESCORE_WINDOWS]
    assert all(q is None for _f, q in A.SCORED_FILES[1:])               # the exam writes no quarters of these
    assert A.EXAM_PAGE == {E.EXAM_PASS: "pass", E.EXAM_FAIL: "fail", E.VOID: "fail", E.EXAM_REMAIN: ""}
    assert E.VOID == SEL.VOID and A.VOID_NOTE.startswith(SEL.VOID)
    assert A.ROUND2_EXAM == "exam_verdict.csv"
    assert 'Path(STUDY_DIR) / "exam_verdict.csv"' in (ROOT / "backtesting" / "research" / "bot_filters2.py").read_text(
        encoding="utf-8")
    assert A.BEST_ROW_NOTE == R.BEST_ROW_NOTE and A.SID == R.SID


def _page_literals():
    tree = ast.parse((ROOT / "backtesting" / "research" / "compare_page.py").read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                pass
    return out


def test_the_contract_is_compare_pages():
    """The copied contract equals compare_page.py's (its source parsed; the module is never imported here)."""
    P = _page_literals()
    assert A.SERIES_COLS == tuple(P["SERIES_COLS"] + P["SERIES_OPT"])
    assert A.METRIC_COLS == tuple(P["METRICS_COLS"] + P["METRICS_OPT"])
    assert A.CURVE_COLS == tuple(P["CURVE_COLS"])
    for name in ("KINDS", "ROLES", "EXAMS", "DD_MARKS", "BASES", "SIZINGS", "SAMPLES"):
        assert getattr(A, name) == tuple(P[name]), name
    assert A.ROUND == P["ROUND"] and A.COMMON == P["COMMON"] and A.COMMON_ORDER == tuple(P["COMMON_ORDER"])
    assert A.ACCOUNT_USD == P["ACCOUNT"] and A.BUDGET_MB == P["BUDGET_MB"] and A.PAGE_SYMBOLS == tuple(P["SYMBOLS"])


# ───────────────────────────── the gates ─────────────────────────────

def test_accounts_and_export_refuse_before_both_freezes(tmp_path, sealed):
    """PREREG 3.3 / 3.6: nothing of the accounts runs before both FINALISTS.md files are frozen."""
    with pytest.raises(S.SealedError):
        A.accounts(sealed, compare_dir=tmp_path / "c", modules=SS.MODULES, counts=SS.COUNTS, loader=LOADER, log=quiet)
    with pytest.raises(S.SealedError):
        A.export(sealed, compare_dir=tmp_path / "c", modules=SS.MODULES, counts=SS.COUNTS, log=quiet)
    (sealed / "FINALISTS.md").write_text("x\n", encoding="utf-8")         # this study frozen, round 2 not
    (sealed / "FINALISTS.md.sha256").write_text(f"{sha(sealed / 'FINALISTS.md')}  FINALISTS.md\n", encoding="utf-8")
    with pytest.raises(S.SealedError, match="round2"):
        A.accounts(sealed, compare_dir=tmp_path / "c", modules=SS.MODULES, counts=SS.COUNTS, loader=LOADER, log=quiet)
    assert not (tmp_path / "c").exists() and not (sealed / A.ACCOUNTS_FILE).exists()


def test_no_account_before_both_freezes_on_any_window(sealed):
    """3.3: "5y and 1y lie inside the span too, but their accounts are computed after the exam, with the other accounts
    (7.11)": before both freezes account_of refuses e2, 8y and 5y alike (the shim's guard alone would admit 5y), and
    account_rows3 refuses a run of d (one of run's windows, which the shim scores before the freezes); once both
    FINALISTS.md files are frozen it is the shim's account."""
    mk = LOADER(GOLD, "2026-11-13")                    # loadable before the freezes: nothing at or after the cut
    ctx = S.Context3(mk)
    v = C.variant(GOLD, "4H", "st", "ST")
    ex = SS.build(v, ctx)
    for w in ("e2", "8y", "5y"):
        with pytest.raises(S.SealedError, match="both freezes"):
            A.account_of(mk, ex, *S.window_span3(w, GOLD))
    with pytest.raises(S.SealedError, match="both freezes"):
        A.account_rows3(S.run_exec3(mk, ex, *S.window_span3("d", GOLD)))
    for d in (sealed, sealed.parent / "round2"):                       # both freezes (the guard's tmp folders)
        (d / "FINALISTS.md").write_text("# stub FINALISTS.md (tests)\n", encoding="utf-8")
        rehash(d)
    assert S.both_frozen()
    acc, unit, _daily, marks = A.account_of(mk, ex, *S.window_span3("5y", GOLD))
    curve, summ = S.account_curve3(S.run_exec3(mk, ex, *S.window_span3("5y", GOLD)))
    assert acc["final_usd"] == summ["final"] and acc["max_dd_pct"] == summ["max_dd_pct"]
    assert marks.date.iloc[0] == "2021-11-12" and marks.equity_usd.iloc[0] == A.ACCOUNT_USD
    assert A.account_of(mk, ex, *S.window_span3("e2", GOLD))[0]["start_usd"] == A.ACCOUNT_USD    # sealed no more


def test_accounts_refuse_before_the_exam_and_outside_the_guards_folder(base, tmp_path, monkeypatch):
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    with pytest.raises(A.AccountsError, match="guard reads"):
        A.export(base.study, compare_dir=c.compare, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)
    (c.study / A.EXAM_MD).unlink()
    with pytest.raises(A.ExamOrderError, match="9.2 step 12"):
        run_accounts(c.study, c.compare)
    with pytest.raises(D.StudyFolderError):
        A.export(c.study, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)            # no comparison folder given
    with pytest.raises(D.StudyFolderError):
        A.export(c.study, compare_dir=A.COMPARE_DATA, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)
    with pytest.raises(D.StudyFolderError, match="folders of their own"):      # the two pages' files share names
        A.export(c.study, compare_dir=c.study / A.PAGE_DATA, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)


def test_accounts_refuse_other_inputs_and_other_code(base, tmp_path, monkeypatch):
    """7.5 item 3: the inputs FINALISTS.md records (sha256 lines) and its result code (blob lines)."""
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    q = c.study / SEL.QUAL_FILE
    good = q.read_bytes()
    q.write_bytes(good + b"\n")
    with pytest.raises(D2.FrozenInputsError, match="qualification.csv"):
        run_accounts(c.study, c.compare)
    said = []
    out = run_accounts(c.study, c.compare, allow_code_change=True, log=said.append)    # allowed: logged, recorded
    assert out["computed"] == 0 and any(x.startswith("WARNING") and "qualification.csv" in x for x in said)
    info = pd.read_csv(c.study / A.INFO_FILE, dtype=str, keep_default_na=False)
    assert set(info.input_changes) == {"qualification.csv differs from the file FINALISTS.md was frozen from"}
    assert set(info.code_changes) == set(info.env_changes) == set(info.data_changes) == {""}
    assert set(info.rescore) == {"False"}
    q.write_bytes(good)
    snap = D.CodeSnapshot.take(SS.MODULES)
    key = sorted(snap.result_keys())[0]
    stub_freeze(c.study, base.roles, snap, blob_edit={key: "0" * 40})
    with pytest.raises(D.CodeChangedError, match="allow-code-change"):
        run_accounts(c.study, c.compare)
    out = run_accounts(c.study, c.compare, allow_code_change=True)
    assert out["computed"] == 0                                   # the parts are this code's: nothing recomputed
    info = pd.read_csv(c.study / A.INFO_FILE, dtype=str, keep_default_na=False)
    assert set(info.code_changes) == {key[5:]}
    stub_freeze(c.study, [r for r in base.roles][1:], snap)       # roles other than qualification.csv's
    with pytest.raises(A.AccountsError, match="roles"):
        run_accounts(c.study, c.compare)


def test_accounts_refuse_other_versions(base, tmp_path, monkeypatch):
    """7.5 item 3: "exam and accounts refuse ... other versions ... unless --allow-code-change": FINALISTS.md's env
    lines (Python, numpy, pandas, numba); allowed, the difference is logged and recorded in accounts_info.csv; a
    version FINALISTS.md does not record is another version too."""
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    snap = D.CodeSnapshot.take(SS.MODULES)
    stub_freeze(c.study, base.roles, snap)
    md = c.study / "FINALISTS.md"
    text = md.read_text(encoding="utf-8")
    line = f"env numpy {snap.env['env numpy']}\n"
    assert text.count(line) == 1
    md.write_text(text.replace(line, "env numpy 0.0.0\n"), encoding="utf-8")
    rehash(c.study)
    assert S.both_frozen()
    with pytest.raises(D.CodeChangedError, match="numpy"):
        run_accounts(c.study, c.compare)
    with pytest.raises(D.CodeChangedError, match="numpy"):
        A.export(c.study, compare_dir=c.compare, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)
    said = []
    out = run_accounts(c.study, c.compare, allow_code_change=True, log=said.append)
    assert out["computed"] == 0                                   # the parts are this environment's: none recomputed
    assert any(x.startswith("WARNING") and "versions" in x and "numpy" in x for x in said)
    info = pd.read_csv(c.study / A.INFO_FILE, dtype=str, keep_default_na=False)
    assert set(info.env_changes) == {"numpy"} and set(info.code_changes) == {""} and set(info.input_changes) == {""}
    md.write_text("".join(x for x in text.splitlines(keepends=True) if not x.startswith("env numba ")),
                  encoding="utf-8")                               # a version FINALISTS.md does not record
    rehash(c.study)
    with pytest.raises(D.CodeChangedError, match="numba"):
        run_accounts(c.study, c.compare)


_EDITED: dict = {}


def edited_loader(symbol: str, end=None) -> S.TMarket3:
    """``LOADER``, but gold's M1 close of 2022-06-01 12:00 UTC (inside d, before 2026-11-13) moved to the middle of its
    bar, in every market served (a store month edited after run)."""
    if symbol != GOLD:
        return LOADER(symbol, end)
    end_s = S.data_end_s(symbol) if end is None else int(S.s_of(end))
    if end_s not in _EDITED:
        r = {k: v.copy() for k, v in raw(GOLD).items()}
        k = int(np.searchsorted(r["t"], S.s_of("2022-06-01 12:00")))
        r["c"][k] = 0.5 * (r["h"][k] + r["l"][k])
        keep = r["t"] + 60 <= end_s
        _EDITED[end_s] = S.TMarket3(GOLD, {x: v[keep] for x, v in r.items()}, end_s)
    return _EDITED[end_s]


def test_accounts_refuse_other_data_served(base, tmp_path, monkeypatch):
    """7.5 item 3: the data identity FINALISTS.md and run_info.csv record. A gold market that differs from run's in one
    M1 close before 2026-11-13 is refused (tradeiq3.data_check names the column, never a value); allowed, the
    difference is logged and recorded, and gold's accounts are computed again on the data served."""
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    with pytest.raises(A.AccountsError, match="data_sha1") as e:
        run_accounts(c.study, c.compare, loader=edited_loader)
    assert GOLD in str(e.value) and BTC not in str(e.value)
    said = []
    out = run_accounts(c.study, c.compare, loader=edited_loader, allow_code_change=True, log=said.append)
    assert any(x.startswith("WARNING") and "data_sha1" in x for x in said)
    info = pd.read_csv(c.study / A.INFO_FILE, dtype=str, keep_default_na=False)
    assert set(info.data_changes) == {f"{GOLD}: data_sha1 differ from run_info.csv"}
    gold = base.grid[base.grid.symbol == GOLD]
    assert out["computed"] == len(gold)                           # gold's parts: other data served, computed again
    assert info.set_index("symbol").loc[GOLD, "data_sha1"] != pd.read_csv(base.study / A.INFO_FILE, dtype=str).set_index(
        "symbol").loc[GOLD, "data_sha1"]


def test_a_forward_rescore_checks_the_selection_not_datas_sha256(base, tmp_path, monkeypatch):
    """3.1 and 2.4: a forward re-score's counts (DATA.md part 1 and 2 again with --end) rewrite DATA.md's files, which
    FINALISTS.md records by sha256. Before the data end reaches fwd-1's end such a file is refused; from then on
    those files are not compared, the selection they give must be FINALISTS.md's (never waived), every other input is
    still compared, and fwd-1 gets its accounts (7.11: "and later fwd-1 and fwd-2")."""
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    runs = DATA.read_table("runs", out=c.study)
    fwd1 = pd.DataFrame([{"symbol": s, "window": "fwd-1", "run": 1, "start": "2026-11-13", "end": "2027-02-13",
                          "examinable_data": "True", "rule": "the data rule (3.7)"} for s in S.SYMBOLS])
    pd.concat([runs, fwd1], ignore_index=True).fillna("").to_csv(c.study / DATA.FILES["runs"], index=False)
    late = lambda s: S.s_of("2027-02-14")                              # noqa: E731 - past fwd-1's end, not fwd-2's
    assert A.rescore_reached(late) and not A.rescore_reached() and not A.rescore_reached(
        lambda s: S.s_of("2027-02-12"))
    for end in (S.data_end_s, lambda s: S.s_of("2027-02-12")):
        with pytest.raises(D2.FrozenInputsError, match="data_runs.csv"):
            A.frozen_context(c.study, SS.MODULES, SS.COUNTS, log=quiet, data_end=end)
    said = []
    ctx = A.frozen_context(c.study, SS.MODULES, SS.COUNTS, log=said.append, data_end=late)
    assert ctx.rescore and ctx.inputs_changed == [] and any("re-score" in x for x in said)
    focus, plan = A._plan(ctx, True)
    assert set(focus) == set(base.focus)
    for vid, spans in plan.items():
        ws = [s.window for s in spans]
        assert ws.count("fwd-1") == (1 if vid in focus else 0) and "fwd-2" not in ws
    f = next(s for s in plan[sorted(focus)[0]] if s.window == "fwd-1")
    assert (f.start, f.end, f.costs) == ("2026-11-13", "2027-02-13", A.FOCUS_COSTS) and "re-score 1" in f.note
    q = c.study / SEL.QUAL_FILE                                         # every other input is still compared
    good = q.read_bytes()
    q.write_bytes(good + b"\n")
    with pytest.raises(D2.FrozenInputsError, match="qualification.csv"):
        A.frozen_context(c.study, SS.MODULES, SS.COUNTS, log=quiet, data_end=late)
    assert A.frozen_context(c.study, SS.MODULES, SS.COUNTS, log=quiet, data_end=late,
                            allow_code_change=True).inputs_changed == [
        "qualification.csv differs from the file FINALISTS.md was frozen from"]
    q.write_bytes(good)
    champ = next(v for r, v in base.roles if r != SEL.ROLE_VST and v.startswith(GOLD))
    SS.write_data_files(c.study, base.grid, not_examinable={champ: ("e1", "warm-up")})   # another selection
    for allow in (False, True):
        with pytest.raises(A.AccountsError, match="selection"):
            A.frozen_context(c.study, SS.MODULES, SS.COUNTS, log=quiet, data_end=late, allow_code_change=allow)


# ───────────────────────────── 7.11: the focus rows, the windows, the runs ─────────────────────────────

def _qual(rows):
    cols = ("symbol", "family", "vid", "status_7_2", "examinable_required", "duplicate_of", "not_ranked",
            "champion", "vst_champion", "qualifies", "dv_profit_dd", "d_profit_dd")
    return pd.DataFrame([dict(zip(cols, r)) for r in rows], columns=list(cols))


def test_each_familys_best_row():
    g = GOLD
    st = lambda rule, filt="F0": C.make_id(g, "4H", "ST", rule, "LS", filt, "X0", "S2")   # noqa: E731
    pp = lambda rule="PP", filt="F0": C.make_id(g, "4H", "PPST", rule, "LS", filt, "X0", "S2")   # noqa: E731
    vs = C.make_id(g, "4H", "VST", "VS-T", "LS", "F0", "X0", "S2")
    vs1d = C.make_id(g, "1D", "VST", "VS-T", "LS", "E200", "X0", "S2")
    hf = C.make_id(g, "4H", "COMBO", "VS-T", "LS", "HF200", "X0", "S2")
    q = _qual([
        (g, "ST", st("ST"), "selectable", True, "", False, True, False, True, 1.0, 1.0),          # champion
        (g, "ST", st("ST", "E200"), "selectable", True, "", False, False, False, False, 9.0, 9.0),
        (g, "PPST", pp(), "selectable", True, "", False, False, False, False, 2.0, 1.0),
        (g, "PPST", pp(filt="E200"), "selectable", True, "", False, False, False, False, 2.0, 3.0),  # d breaks the tie
        (g, "PPST", pp("PP-TIE-L"), "selectable", True, pp(), False, False, False, False, 5.0, 5.0),   # a duplicate
        (g, "PPST", pp(filt="F1"), "selectable", True, "", True, False, False, False, 7.0, 7.0),   # not ranked
        (g, "PPST", pp(filt="ADX20"), "not examinable", False, "", False, False, False, False, 8.0, 8.0),
        (g, "VST", vs, "VST information", True, "", False, False, False, False, 1.0, 1.0),
        (g, "VST", vs1d, "VST information", False, "", False, False, False, False, 6.0, 6.0),   # not examinable
        (g, "COMBO", hf, "VST information", True, "", False, False, False, False, 3.0, 3.0),   # VST's pool, not COMBO's
    ])
    b = A.family_best(q).set_index("family")
    assert b.loc["ST", "vid"] == st("ST") and bool(b.loc["ST", "champion"]) and not bool(b.loc["ST", "not_qualifying"])
    assert b.loc["PPST", "vid"] == pp(filt="E200") and bool(b.loc["PPST", "not_qualifying"])
    assert b.loc["VST", "vid"] == hf and bool(b.loc["VST", "not_qualifying"])
    assert "COMBO" not in b.index and "RMI" not in b.index            # no selectable COMBO row; no RMI row at all
    q2 = q.copy()
    q2.loc[q2.vid == vs, "vst_champion"] = True                     # the VST information champion comes first
    assert A.family_best(q2).set_index("family").loc["VST", "vid"] == vs
    f = A.focus_of(q, [("finalist", st("ST")), ("champion", pp(filt="F1"))])
    assert f[st("ST")] == A.Focus("finalist", ("ST",), False)
    assert f[pp(filt="F1")].role == "champion" and f[pp(filt="E200")] == A.Focus("", ("PPST",), True)


def test_the_focus_rows_of_the_stub_study(base):
    q = A.read_qualification(base.study)
    roles = {v for _r, v in base.roles}
    assert roles <= set(base.focus)
    best = A.family_best(q)
    assert set(best.vid) <= set(base.focus) and set(base.focus) == roles | set(best.vid)
    for s in S.SYMBOLS:                                              # every family with a selectable row has its best
        qs = q[q.symbol == s]
        free = qs[(qs.duplicate_of == "") & ~qs.not_ranked]
        fams = set(free[free.status_7_2 == "selectable"].family)
        fams |= {"VST"} if ((free.status_7_2 == "VST information") & free.examinable_required).any() else set()
        assert set(best[best.symbol == s].family) == fams
    assert not set(q[q.duplicate_of != ""].vid) & set(base.focus)   # a duplicate is never a best row


def test_the_plan_of_7_11(base):
    rows = DATA.read_table("rows", out=base.study)
    runs = DATA.read_table("runs", out=base.study)
    plan = A.account_plan(base.grid, base.focus, rows, runs, exams=True)
    assert set(plan) == set(base.grid[base.grid.symbol.isin(S.SYMBOLS)].vid)        # no claim-market row
    for vid, spans in plan.items():
        ws = [s.window for s in spans]
        if vid in base.focus:
            want = [w for w in A.FOCUS_WINDOWS if w not in ("fwd-1", "fwd-2") and vid.split("|")[0] in S.WINDOWS[w]]
            if vid == base.no_e0:
                want.remove("e0")
            assert ws == want and all(s.costs == (1.0, 1.5, 2.0) for s in spans)
            assert all((s.start, s.end) == S.window_span3(s.window, vid.split("|")[0]) for s in spans)
        else:
            assert ws == ["5y", "1y", "8y", "new"] and all(s.costs == (1.0,) for s in spans)
    assert "e1, whose start 8y shares" in [s for s in plan[SA_ROW[GOLD]] if s.window == "8y"][0].note
    e0 = [s for v in base.focus for s in plan[v] if s.window == "e0"]
    assert e0 and all("weaker" in s.note for s in e0)                # 3.5: said wherever e0 is reported
    shut = A.account_plan(base.grid, base.focus, rows, runs, exams=False)
    assert all([s.window for s in shut[v]] == ["5y", "1y"] for v in shut if v not in base.focus)
    late = {s: S.s_of("2027-02-14") for s in S.SYMBOLS}               # the data reach fwd-1, not fwd-2
    with pytest.raises(A.AccountsError, match="fwd-1"):
        A.account_plan(base.grid, base.focus, rows, runs, exams=True, data_end=late.get)
    more = pd.concat([runs, pd.DataFrame([{"symbol": s, "window": "fwd-1", "run": 1, "start": "2026-11-13",
                                           "end": "2027-02-13", "examinable_data": "True"} for s in S.SYMBOLS])])
    p = A.account_plan(base.grid, base.focus, rows, more.fillna(""), exams=True, data_end=late.get)
    f = sorted(base.focus)[0]
    assert [s.window for s in p[f]].count("fwd-1") == 1 and "fwd-2" not in [s.window for s in p[f]]


def test_the_data_rules_runs(tmp_path):
    """3.7: a window the data rule trims runs over its run; one it splits is refused; one it keeps nothing of has
    no account."""
    a, z = S.window_span3("e2", GOLD)
    write_runs(tmp_path, trim={(GOLD, "e2"): ("2017-04-01", z)}, split={(BTC, "e1"): [("2018-11-13", "2019-01-01"),
                                                                                       ("2019-04-01", "2021-01-01")]},
               drop={(BTC, "e0")})
    runs = DATA.read_table("runs", out=tmp_path)
    end = S.data_end_s(GOLD)
    assert A.span_of(GOLD, "e2", runs, end) == ("2017-04-01", z, f"the data rule's run 2017-04-01 .. {z} (3.7)")
    assert A.span_of(GOLD, "e1", runs, end) == (*S.window_span3("e1", GOLD), "")
    assert A.span_of(BTC, "e2", runs, end) is None                    # gold's window only
    assert A.span_of(BTC, "e0", runs, end) is None                    # not examinable (data)
    with pytest.raises(A.AccountsError, match="2 runs"):
        A.span_of(BTC, "e1", runs, end)
    assert A.span_of(GOLD, "full", runs, end) == ("2017-01-01", S.DATA_END[GOLD], "")    # one continuous run
    assert A.span_of(GOLD, "fwd-1", runs, end) is None                # the data do not reach it yet
    with pytest.raises(A.AccountsError, match="decides no runs"):
        A.span_of(GOLD, "e0", runs[runs.window != "e0"], end)


# ───────────────────────────── 4.7: the accounts are the shim's ─────────────────────────────

def test_the_accounts_are_the_shims_run_for_run(base, monkeypatch):
    use(monkeypatch, base.study, base.r2)
    acc = read_acc(base.study)
    vm = {v.id: (k, v) for k, v in D.checked_grid(SS.MODULES, SS.COUNTS)[1]}
    fins = [v for r, v in base.roles if r == "finalist"]
    picks = [(fins[0], "full", 1.0), (fins[0], "e2" if fins[0].startswith(GOLD) else "e1", 1.5),
             (sorted(v for v in base.focus if v.startswith(BTC))[0], "e0", 2.0),
             (SA_ROW[BTC], "new", 1.0), (C.make_id(GOLD, "4H", "SMB", "SMB-X3", "LS", "F0", "XP", "SP"), "5y", 1.0)]
    assert fins, "the stub study has no finalist"
    legs = []
    for vid, w, cost in picks:
        key, v = vm[vid]
        mk = LOADER(v.symbol)
        ex = SS.MODULES[key].build(v, S.Context3(mk))
        a, z = S.window_span3(w, v.symbol)
        r = S.run_exec3(mk, ex, a, z, cost)
        curve, summ = S.account_curve3(r)
        sc = S.scores3(r)
        line = acc[(acc.vid == vid) & (acc.window == w) & (acc.cost == cost)]
        assert len(line) == 1, (vid, w, cost)
        line = line.iloc[0]
        assert (line.start, line.end) == (a, z)
        assert line.account_final_usd == summ["final"] and line.account_max_dd_pct == summ["max_dd_pct"]
        assert line.account_net_usd == summ["final"] - 2000.0 and bool(line.account_wiped) == bool(summ["wiped"])
        assert line.unit_net_usd == sc["net"] and line.unit_max_dd_usd == sc["max_dd"]
        assert line.unit_trades == sc["trades"] and line.account_positions == sc["trades"]
        if vid in base.focus:
            b = S.buy_and_hold3(mk, a, z, cost, time_in_mkt=sc["time_in_mkt"])
            assert line.bh_net == b["bh_net"] and line.bh_matched_net == b["bh_matched_net"]
        else:
            assert math.isnan(line.bh_net)
        took_all = not summ["wiped"] and int(summ["skipped"]) == 0
        if "positions" in summ:                                        # legs (SMB-X3's three): the run's positions
            legs.append(vid)
            assert summ["positions"] == sc["trades"]
            assert same(line.account_trades, sc["trades"] if took_all else math.nan)
        else:
            assert line.account_trades == summ["trades"]
        assert same(line.account_win_rate_pct, sc["win_rate"] if took_all else math.nan)
    assert legs, "no legs account was checked"


def replay(pnl, step: float = A.UNIT_STEP_USD, cap: int = A.UNIT_MAX) -> float:
    """4.7's unit rule by hand: from $2,000, each position sized when it opens at floor(balance / step) + 1 units, at
    most ``cap``, the balance moved by units x its P/L per unit when it closes (one position at a time)."""
    bal = A.ACCOUNT_USD
    for p in pnl:
        bal += min(math.floor(bal / step) + 1, cap) * float(p)
    return bal


def test_the_unit_rule_replayed(base, monkeypatch):
    """4.7: "unit = floor(balance / 2,500) + 1, at most 10, set when a position opens". One-leg accounts at x1.0 that
    were never wiped and skipped no position, replayed trade by trade in exit order from $2,000, end on the account's
    final balance: one that reaches the cap of 10 units and one between 2 and 9. A step of 2,000 with a cap of 5 ends
    elsewhere, so the replay tells the plan's rule from another."""
    use(monkeypatch, base.study, base.r2)
    acc = read_acc(base.study)
    assert (acc.account_max_units.dropna() <= A.UNIT_MAX).all() and (acc.account_max_units.dropna() >= 1).all()
    ok = acc[(acc.account_wiped == 0) & (acc.cost == 1.0) & (acc.account_skipped == 0)]
    vm = {v.id: (k, v) for k, v in D.checked_grid(SS.MODULES, SS.COUNTS)[1]}
    done = []
    for want in (lambda u: u == A.UNIT_MAX, lambda u: 1 < u < A.UNIT_MAX):
        for line in ok[ok.account_max_units.map(want)].itertuples(index=False):
            key, v = vm[line.vid]
            mk = LOADER(v.symbol)
            r = S.run_exec3(mk, SS.MODULES[key].build(v, S.Context3(mk)), line.start, line.end, 1.0)
            if not r.single:                                           # legs: balke's multi-position kernel
                continue
            pnl = r.trades.sort_values("exit_ix", kind="stable").pnl.to_numpy(np.float64)
            assert abs(replay(pnl) - line.account_final_usd) < 1e-6, (line.vid, line.window)
            assert abs(replay(pnl, 2000.0, 5) - line.account_final_usd) > 1e-6, (line.vid, line.window)
            done.append((line.vid, line.window, line.account_max_units))
            break
    assert len(done) == 2, f"the stub accounts lack a single-leg account at 10 units or at 2-9 units: {done}"


def test_the_weeks_and_quarters_are_the_shims(base, monkeypatch):
    use(monkeypatch, base.study, base.r2)
    mk = LOADER(GOLD)
    v = C.variant(GOLD, "4H", "st", "ST")
    ex = SS.build(v, S.Context3(mk))
    for w in ("e0", "full", "fwd", "1y"):
        a, z = S.window_span3(w, GOLD)
        r = S.run_exec3(mk, ex, a, z, 1.0)
        assert np.array_equal(A.week_edges(r.a_s, r.z_s)[:-1], S.weekly_pnl3(r)[0])
        assert np.array_equal(A.quarter_edges(r.a_s, r.z_s)[:-1], S.quarter_pnl3(r)[0])
        acc, unit, daily, marks = A.account_rows3(r)
        assert marks.date.iloc[0] == (pd.Timestamp(a) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        assert marks.date.iloc[-1] < z and len(daily) == len(S.unit_curve3(r))
        if not acc["wiped"]:
            assert abs(marks.equity_usd.iloc[-1] - acc["final_usd"]) < 1e-6


def test_a_wiped_account_stops_on_the_wipe_out_day(base):
    """4.7: wiped at equity 0. The stub markets wipe some long accounts: each such curve ends on its wipe-out's day,
    at 0, and only there."""
    acc = read_acc(base.study)
    wiped = acc[(acc.account_wiped == 1) & (acc.cost == 1.0)]
    assert len(wiped), "the stub markets wipe no account: the test markets changed"
    _se, me = contract(base.study / A.PAGE_DATA)
    for r in wiped.head(6).itertuples(index=False):
        cv = pd.read_csv(base.study / A.PAGE_DATA / f"{A.SID}__curves_{A.curve_name(A.page_key(r.window))}.csv.gz",
                         dtype={"series_id": str, "date": str})
        g = cv[cv.series_id == f"{A.SID}:{r.vid}"]
        assert g.date.iloc[-1] == str(pd.Timestamp(r.account_wiped_at).date())
        assert g.equity_usd.iloc[-1] == 0.0 and (g.equity_usd.iloc[:-1] > 0).all()
        assert r.account_final_usd == 0.0 and r.account_max_dd_pct == 100.0 and r.account_cagr_pct == -100.0
    fake = SimpleNamespace(m=SimpleNamespace(t=np.arange(0, 600, 60, dtype=np.int64)))
    assert A.wipe_index(fake, {"wiped": True, "wiped_at": str(S.utc(240))}) == 4
    assert A.wipe_index(fake, {"wiped": False, "wiped_at": ""}) == -1


def test_the_account_basis_reads():
    """The readings of the account basis on a fabricated curve: max DD $ and P/DD only on the summary's own marks,
    the win rate only when every position was opened, the trades of a legs account."""
    a_s, z_s = S.s_of("2021-11-13"), S.s_of("2022-04-02")
    t = np.arange(a_s, z_s + 1, DAY, dtype=np.int64)               # the window's start, every midnight, its end
    steps = [(S.s_of("2021-11-14"), 2100.0), (S.s_of("2022-01-01"), 1900.0), (S.s_of("2022-04-01"), 2500.0),
             (z_s, 2600.0)]
    eq = np.full(len(t), 2000.0)
    for when, value in steps:
        eq[t >= when] = value
    curve = pd.DataFrame({"time": pd.to_datetime(t, unit="s", utc=True), "equity": eq})
    summ = {"final": 2600.0, "max_dd_pct": 12.5, "wiped": False, "wiped_at": "", "trades": 4, "skipped": 0,
            "max_units": 2.0}
    unit = {"trades": 4, "win_rate": 50.0}
    m = A.account_metrics(curve, summ, a_s, z_s, unit)
    assert m["net_usd"] == 600.0 and m["return_pct"] == 30.0 and math.isnan(m["max_dd_usd"]) and math.isnan(m["p_dd"])
    assert m["trades"] == 4 and m["win_rate_pct"] == 50.0 and math.isnan(m["profit_factor"])
    assert m["worst_quarter_usd"] == -100.0 and m["pos_quarters_pct"] == pytest.approx(200.0 / 3)   # -100, +600, +100
    wk = np.diff([2000.0] + [eq[t == x][0] for x in A.week_edges(a_s, z_s)[1:]])
    assert m["sharpe_w"] == pytest.approx(np.mean(wk) / np.std(wk, ddof=1) * math.sqrt(52.0))
    years = (z_s - a_s) / 86400 / 365.25
    assert m["cagr_pct"] == pytest.approx(((2600.0 / 2000.0) ** (1 / years) - 1) * 100)
    m = A.account_metrics(curve, {**summ, "max_dd_usd": 400.0}, a_s, z_s, unit)
    assert m["max_dd_usd"] == 400.0 and m["p_dd"] == 1.5
    m = A.account_metrics(curve, {**summ, "skipped": 1}, a_s, z_s, unit)
    assert math.isnan(m["win_rate_pct"])
    m = A.account_metrics(curve, {**summ, "trades": 12, "positions": 4}, a_s, z_s, unit)     # three legs a position
    assert m["trades"] == 4
    m = A.account_metrics(curve, {**summ, "pnl": [100.0, -50.0, 300.0, -50.0]}, a_s, z_s, unit)
    assert m["profit_factor"] == 4.0 and m["win_rate_pct"] == 50.0


# ───────────────────────────── 9.1: the pages ─────────────────────────────

def test_the_main_page_holds_the_focus_rows(base):
    se, me = contract(base.compare)
    rows = {s for s in se.series_id if not s.endswith("|buy-and-hold")}
    assert rows == {f"{A.SID}:{v}" for v in base.focus}
    assert set(se[se.series_id.str.endswith("|buy-and-hold")].symbol) == set(S.SYMBOLS)
    assert set(me.cost) == {"1.0", "1.5"} and set(me.basis) == {"account", "unit"}
    assert set(me.window) == {"s4-full", "e1", "e2", "e0", "fwd", "8y", "5y", "new", "1y"}
    assert all(A.SAMPLE_OF[{"s4-full": "full"}.get(w, w)] == s for w, s in zip(me.window, me["sample"]))
    bh = me[me.series_id.str.endswith("|buy-and-hold")]
    assert not set(bh.window) & set(A.COMMON) and set(bh.basis) == {"unit"}        # the benchmarks source has those
    assert me[me.window == "e0"].row_notes.str.contains("weaker").all()             # 3.5
    r = se.set_index("series_id")
    for role, vid in base.roles:
        assert r.loc[f"{A.SID}:{vid}", "role"] == ("finalist" if role == "finalist" else "champion")
    nq = [v for v, f in base.focus.items() if f.not_qualifying]
    assert all("not qualifying" in r.loc[f"{A.SID}:{v}", "tags"] for v in nq)
    best = {v for v, f in base.focus.items() if f.best_of}
    assert {s[len(A.SID) + 1:] for s in r.index[r.tags.str.contains(A.FAMILY_BEST_TAG)]} == best
    noted = r.index[r.notes.str.contains(R.BEST_ROW_NOTE, regex=False)]   # tradeiq3_report.compare_table's key
    assert best and {s[len(A.SID) + 1:] for s in noted} == best
    for w in set(me.window):                                          # curves: the account at x1.0, its series only
        cv = pd.read_csv(base.compare / f"{A.SID}__curves_{A.curve_name(w)}.csv.gz", dtype={"series_id": str})
        acc1 = me[(me.window == w) & (me.basis == "account") & (me.cost == "1.0")]
        assert set(cv.series_id) == set(acc1.series_id)
    assert A.page_check(base.compare)["errors"] == []


def test_the_study_page_holds_every_row_and_its_scores(base):
    se, me = contract(base.study / A.PAGE_DATA)
    gb = base.grid[base.grid.symbol.isin(S.SYMBOLS)]
    assert set(se.series_id) - {f"{A.SID}:{s}|buy-and-hold" for s in S.SYMBOLS} == {f"{A.SID}:{v}" for v in gb.vid}
    assert set(me.cost) == {"1.0", "1.5"}
    res = D.read_results(base.study)
    qs = D.read_quarters(base.study)
    m = me.set_index(["series_id", "window", "cost", "basis"])
    for vid in list(gb.vid)[::5]:
        for w in D.RUN_WINDOWS:
            for cost, sfx in ((1.0, ""), (1.5, "_x15")):
                x = res[(res.vid == vid) & (res.window == w)].iloc[0]
                y = m.loc[(f"{A.SID}:{vid}", w, f"{cost}", "unit")]
                assert float(y.net_usd) == round(x["net" + sfx], 4) and int(y.trades) == x["trades" + sfx]
                assert y.source_file == f"backtest_results/{A.SID}/{D.RESULTS_FILE}" and y["sample"] == "in"
                worst = qs[(qs.vid == vid) & (qs.window == w)]["pnl" + sfx].min()
                assert float(y.worst_quarter_usd) == round(worst, 4)
    for vid in set(gb.vid) - set(base.focus):                        # every other row: the page windows at x1.0
        ws = set(me[(me.series_id == f"{A.SID}:{vid}") & (me.basis == "account")].window)
        assert ws == {"5y", "1y", "8y", "new"}
    notes = me[(me.series_id == f"{A.SID}:{SA_ROW[GOLD]}") & (me.window == "8y")].row_notes
    assert notes.str.contains("not examinable").all()
    assert A.page_check(base.study / A.PAGE_DATA)["errors"] == []


def test_the_pre_2021_gate(base):
    """7.11: before both studies' exams, no window that starts before 2021-01-01 on either page, and every other row
    without 8y and new; after them, both."""
    for folder in (base.before / "compare", base.before / "study" / A.PAGE_DATA):
        _se, me = contract(folder)
        assert (me.start >= "2021-01-01").all() and not set(me.window) & {"s4-full", "e1", "e2", "e0", "8y", "new"}
        assert "fwd" in set(me.window)                                # after 2026-11-13: no pre-2021 gate
    acc0 = read_acc(base.before / "study")
    assert not len(acc0[~acc0.focus.astype(bool) & acc0.window.isin(["8y", "new"])])
    assert len(acc0[acc0.focus.astype(bool) & acc0.window.isin(["e1", "e2", "e0", "full"])])  # computed, not exported
    _se, me = contract(base.compare)
    assert (me.start < "2021-01-01").any()
    assert base.first["gate"] is False and base.second["gate"] is True
    assert base.second["computed"] == len(set(base.grid[base.grid.symbol.isin(S.SYMBOLS)].vid) - set(base.focus))


def test_the_study_folders_files(base):
    acc = read_acc(base.study)
    assert list(acc.columns) == list(A.ACC_COLUMNS)
    assert set(acc[acc.cost == 2.0].vid) == set(base.focus)          # x2.0 for information, focus rows only
    cv = pd.read_csv(base.study / A.CURVES_FILE, dtype={"vid": str, "window": str})
    assert set(cv.vid) == set(base.focus)
    bs = pd.read_csv(base.study / A.BESIDE_FILE, dtype=str, keep_default_na=False)
    assert set(bs.what) == {"buy-and-hold of 0.01 lot"}
    info = pd.read_csv(base.study / A.INFO_FILE, dtype=str, keep_default_na=False)
    assert set(info.symbol) == set(S.SYMBOLS) and set(info.exams_done) == {"True"}
    assert set(info.finalists_sha256) == {sha(base.study / "FINALISTS.md")}
    assert (base.study / "run_parts" / A.ACC_JOB).is_dir()


def test_write_contract_refuses_a_broken_export_and_keeps_the_old_files(base, tmp_path):
    target = tmp_path / "data"
    shutil.copytree(base.compare, target)
    before = {p.name: sha(p) for p in target.iterdir()}
    se, me = contract(base.compare)
    bad = me.copy()
    bad.loc[bad.index[0], "cost"] = "2.0"                             # the contract admits 1.0 and 1.5 only
    with pytest.raises(A.ExportError, match="contract"):
        A.write_contract(target, se, bad, {}, log=quiet)
    bad = se.copy()
    bad.loc[bad.index[0], "symbol"] = FX
    with pytest.raises(A.ExportError):
        A.write_contract(target, bad, me, {}, log=quiet)
    assert {p.name: sha(p) for p in target.iterdir()} == before      # nothing replaced, no temporary folder left
    out = A.write_contract(target, se, me, {}, log=quiet)            # a good export replaces this source's files
    assert out["metrics"] == len(me) and not list(target.glob(f"{A.SID}__curves_*"))


def test_page_check_is_compare_pages_validate(tmp_path):
    se = pd.DataFrame([{c: "" for c in A.SERIES_COLS}])
    se = se.assign(series_id=f"{A.SID}:x", source=A.SID, symbol="EURUSDm", kind="rule", role="variant", eligible="0")
    me = pd.DataFrame(columns=list(A.METRIC_COLS))
    se.to_csv(tmp_path / f"{A.SID}__series.csv", index=False)
    me.to_csv(tmp_path / f"{A.SID}__metrics.csv", index=False)
    rep = A.page_check(tmp_path)
    assert rep["errors"] and "symbol EURUSDm" in rep["errors"][0]


def test_the_budget(base, tmp_path, monkeypatch):
    """9.1: the page compare_page builds from the files fits the budget; above it, nothing is replaced."""
    se, me = contract(base.compare)
    cv = {w: pd.read_csv(base.compare / f"{A.SID}__curves_{A.curve_name(w)}.csv.gz", dtype={"series_id": str,
                                                                                            "date": str})
          for w in set(me.window) if (base.compare / f"{A.SID}__curves_{A.curve_name(w)}.csv.gz").exists()}
    out = A.write_contract(tmp_path / "ok", se, me, cv, budget=True, others=tmp_path / "ok", log=quiet,
                           every_curve=True)
    assert out["budget"]["fits"] and 0 < out["budget"]["mb"] <= A.BUDGET_MB
    assert (out["budget"]["step"], out["budget"]["dropped"]) == (7, 0)   # compare_page's own log line, read
    monkeypatch.setattr(A, "BUDGET_MB", 0.5)
    with pytest.raises(A.ExportError, match="budget"):
        A.write_contract(tmp_path / "over", se, me, cv, budget=True, log=quiet)
    assert not list((tmp_path / "over").glob(f"{A.SID}__*"))


def test_compare_pages_build_line():
    """build_thinning reads compare_page.build's log line: the non-featured curves every N days, K left out."""
    line = ("wrote backtest_results/compare/index.html: 9.87 MB (310 series, 25000 metrics rows, 1200 curves; "
            "non-featured curves every 14 days, 0 left out; tries [(7, '', 12.31), (14, '', 9.87)]); 2 warnings")
    assert A.build_thinning(line) == (14, 0)
    assert A.build_thinning(line.replace("every 14 days, 0 left out", "every 56 days, 37 left out")) == (56, 37)
    assert A.build_thinning("first line\n" + line + "\n  bot_filters on BTCUSDm: no account rows on 8y") == (14, 0)
    assert A.build_thinning("wrote index.html: 1.00 MB") == (None, None) and A.build_thinning("") == (None, None)


def fake_build(monkeypatch, dropped_of):
    """compare_page's command line with its build replaced: it writes a 1 kB page and logs that it left out
    ``dropped_of(data folder)`` curves (the check still runs compare_page.validate)."""
    real = A._page_cli

    def cli(args, timeout):
        if args[0] != "build":
            return real(args, timeout)
        d = Path(args[list(args).index("--data") + 1])
        (d.parent / "index.html").write_text("x" * 1000, encoding="utf-8")
        line = (f"wrote {d.parent / 'index.html'}: 0.00 MB (9 series, 99 metrics rows, 9 curves; non-featured curves "
                f"every 56 days, {dropped_of(d)} left out; tries [(7, '', 12.5), (56, 'own', 0.0)]); 0 warnings\n")
        return subprocess.CompletedProcess(list(args), 0, stdout=line, stderr="")

    monkeypatch.setattr(A, "_page_cli", cli)


def test_the_study_page_keeps_every_curve(base, tmp_path, monkeypatch):
    """7.11 and 9.1: the study page "shows every row's curve": a build that fits the budget only by leaving curves out
    refuses it, and then neither page's files are replaced; the main page may leave out non-featured curves, as
    compare_page does for every source, and the export says how many."""
    se, me = contract(base.study / A.PAGE_DATA)
    fake_build(monkeypatch, lambda d: 3)
    with pytest.raises(A.ExportError, match="every row's curve"):
        A.write_contract(tmp_path / "study", se, me, {}, budget=True, every_curve=True, log=quiet)
    assert not list((tmp_path / "study").glob(f"{A.SID}__*")) and not list((tmp_path / "study").glob(".*"))
    out = A.write_contract(tmp_path / "main", se, me, {}, budget=True, log=quiet)
    assert out["budget"]["fits"] and (out["budget"]["step"], out["budget"]["dropped"]) == (56, 3)
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    folders = (c.compare, c.study / A.PAGE_DATA)
    before = {p: sha(p) for d in folders for p in d.iterdir()}
    with pytest.raises(A.ExportError, match="every row's curve"):
        A.export(c.study, compare_dir=c.compare, modules=SS.MODULES, counts=SS.COUNTS, budget=True, log=quiet)
    assert {p: sha(p) for d in folders for p in d.iterdir()} == before          # neither page replaced
    n_study = len(se)
    fake_build(monkeypatch, lambda d: 0 if len(pd.read_csv(d / f"{A.SID}__series.csv")) == n_study else 3)
    said = []
    got = A.export(c.study, compare_dir=c.compare, modules=SS.MODULES, counts=SS.COUNTS, budget=True,
                   log=said.append)
    assert got["study"]["budget"]["dropped"] == 0 and got["main"]["budget"]["dropped"] == 3
    assert any(x.startswith("WARNING") and "left out 3 curves" in x for x in said)
    assert contract(c.compare)[1].equals(contract(base.compare)[1])


def exam_results(res: pd.DataFrame, lines) -> pd.DataFrame:
    """results_exam.csv's lines (tradeiq3_exam's base rate: results_run.csv's layout with examinable and word): each
    of ``lines`` (vid, window, examinable, word) is the row's d line of ``res`` (results_run.csv as text) moved to the
    window, without scores where it is not examinable."""
    rows = []
    for vid, w, ok, word in lines:
        x = res[(res.vid == vid) & (res.window == "d")].copy()
        x["window"], x["examinable"], x["word"] = w, ok, word
        x["start"], x["end"] = S.window_span3(w, vid.split("|", 1)[0])
        if not ok:
            for c in [c for c in x.columns if c.startswith(("net", "trades", "max_dd", "profit_dd"))]:
                x[c] = ""
        rows.append(x)
    return pd.concat(rows, ignore_index=True)


def test_the_study_page_reads_the_exams_rows_and_leaves_out_its_unscored_lines(base, tmp_path):
    """9.1: results_exam.csv (tradeiq3_exam's base rate, results_run.csv's layout) on the study page; a line without
    scores (not examinable) is left out, so is a line whose word is 'void (look-ahead)' (its recheck of 7.5 item 2
    failed; the base rate leaves it out of its shares), counted in the log; every line it keeps carries its window's
    note (3.5 on e0) and its word."""
    res = pd.read_csv(base.study / D.RESULTS_FILE, dtype=str, keep_default_na=False)
    v = list(res[res.vid.str.startswith(GOLD) & (res.window == "d")].vid.head(4))
    exam_results(res, [(v[0], "e1", True, "passes"), (v[1], "e0", True, "fails"),
                       (v[2], "e2", False, "not examinable (warm-up)"), (v[3], "e1", True, SEL.VOID)]).to_csv(
        tmp_path / A.EXAM_RESULTS, index=False)
    said = []
    got = A.scored_rows(tmp_path, set(v), files=((A.EXAM_RESULTS, None),), log=said.append)
    assert sorted((vid, x[0], x[3]) for vid, xs in got.items() for x in xs) == sorted(
        [(v[0], "e1", 1.0), (v[0], "e1", 1.5), (v[1], "e0", 1.0), (v[1], "e0", 1.5)])
    assert all(math.isnan(x[4]["worst_quarter_usd"]) for xs in got.values() for x in xs)    # no quarters file
    assert {x[6] for x in got[v[0]]} == {"exam word: passes"}
    assert {x[6] for x in got[v[1]]} == {A.WINDOW_NOTES["e0"] + "; exam word: fails"}
    assert any("1 lines" in x and SEL.VOID in x for x in said)
    run = A.scored_rows(base.study, set(v), files=A.SCORED_FILES[:1], log=quiet)        # run's: no word, no note
    assert {x[6] for xs in run.values() for x in xs} == {""} and {x[5] for xs in run.values() for x in xs} == {
        f"backtest_results/{A.SID}/{D.RESULTS_FILE}"}


def test_a_void_champion_and_the_exams_words_on_the_pages(base, tmp_path, monkeypatch):
    """7.5 item 2 on the pages: every metrics row of a champion whose exam verdict is 'void (look-ahead)' opens its row
    notes with VOID_NOTE, on both pages, and no other row's does; the exam's lines reach the study page with their
    words, its void lines do not."""
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    champ = next(v for r, v in base.roles if r != SEL.ROLE_VST and v.startswith(GOLD))
    other = next(v for r, v in base.roles if v != champ)
    pd.DataFrame([(champ, "e1", "passes", SEL.VOID), (champ, "e2", "passes", SEL.VOID),
                  (other, "e1", "passes", "passes the exam")],
                 columns=["vid", "window", "word", "verdict"]).to_csv(c.study / A.EXAM_FILE, index=False)
    assert A.read_verdicts(c.study) == {champ: SEL.VOID, other: "passes the exam"}
    res = pd.read_csv(c.study / D.RESULTS_FILE, dtype=str, keep_default_na=False)
    plain = sorted(v for v in base.grid[base.grid.symbol == GOLD].vid if v not in base.focus)[:2]
    exam_results(res, [(plain[0], "e0", True, "fails"), (plain[1], "e0", True, SEL.VOID)]).to_csv(
        c.study / A.EXAM_RESULTS, index=False)
    A.export(c.study, compare_dir=c.compare, modules=SS.MODULES, counts=SS.COUNTS, log=quiet)
    for folder in (c.compare, c.study / A.PAGE_DATA):
        se, me = contract(folder)
        mine = me.series_id == f"{A.SID}:{champ}"
        assert mine.any() and me[mine].row_notes.str.startswith(A.VOID_NOTE).all()
        assert not me[~mine].row_notes.str.contains(SEL.VOID, regex=False).any()
        assert se.set_index("series_id").loc[f"{A.SID}:{champ}", "exam"] == "fail"
        assert A.page_check(folder)["errors"] == []
    _se, me = contract(c.study / A.PAGE_DATA)
    e0 = me[(me.window == "e0") & (me.source_file == f"backtest_results/{A.SID}/{A.EXAM_RESULTS}")]
    assert set(e0.series_id) == {f"{A.SID}:{plain[0]}"} and set(e0.basis) == {"unit"}
    assert set(e0.row_notes) == {A.WINDOW_NOTES["e0"] + "; exam word: fails"}


def test_the_published_runs_beside_them(tmp_path):
    """7.11: studies 1-3's finalists and the bots' designs on the same spans, from the comparison page's data."""
    se = pd.DataFrame([{**{c: "" for c in A.SERIES_COLS}, "series_id": f"tradeiq_rsi:{x}", "source": "tradeiq_rsi",
                        "symbol": GOLD, "label": x, "role": role, "kind": "rule", "eligible": "1"}
                       for x, role in (("f", "finalist"), ("v", "variant"))])
    me = pd.DataFrame([{**{c: "" for c in A.METRIC_COLS}, "series_id": f"tradeiq_rsi:{x}", "window": w, "start": a,
                        "end": z, "cost": "1.0", "basis": "account", "net_usd": "10", "dd_marks": "M1"}
                       for x in ("f", "v") for w, (a, z) in (("5y", A.COMMON["5y"]), ("full", ("2019-01-01",
                                                                                                "2026-11-26")))])
    se.to_csv(tmp_path / "tradeiq_rsi__series.csv", index=False)
    me.to_csv(tmp_path / "tradeiq_rsi__metrics.csv", index=False)
    ref = A.references(tmp_path, [(GOLD, "5y", *A.COMMON["5y"]), (GOLD, "full", "2017-01-01", "2026-11-26"),
                                  (BTC, "5y", *A.COMMON["5y"])])
    assert list(ref.series_id) == ["tradeiq_rsi:f"] and list(ref.window) == ["5y"] and list(ref.columns) == list(
        A.BESIDE_COLS)


def test_the_exam_words(tmp_path):
    g = C.make_id(GOLD, "4H", "ST", "ST", "LS", "F0", "X0", "S2")
    b = C.make_id(BTC, "4H", "ST", "ST", "LS", "F0", "X0", "S2")
    g2 = C.make_id(GOLD, "4H", "ST", "ST", "LO", "F0", "X0", "S2")
    pd.DataFrame([(g, "e1", "passes"), (g, "e2", "passes"), (g, "e0", "fails"), (b, "e1", "passes"),
                  (g2, "e1", "passes"), (g2, "e2", "beats Supertrend, but loses")],
                 columns=["vid", "window", "word"]).to_csv(tmp_path / A.EXAM_FILE, index=False)
    exam, words = A.read_exam_words(tmp_path, log=quiet)
    assert exam == {g: "pass", b: "pass", g2: "fail"} and words[g] == "e1 passes; e2 passes; e0 fails"
    # tradeiq3_exam's exam.csv: a verdict per champion (its own words, E.*); its matched rows have none
    pm = C.make_id(GOLD, "4H", "PMAX", "PMAX", "LO", "D50", "X0", "S2")
    g1 = C.make_id(GOLD, "1H", "ST", "ST", "LS", "F0", "X0", "S2")
    pd.DataFrame([(g, "e1", "passes", E.EXAM_REMAIN), (g, "e2", "not examinable (data)", E.EXAM_REMAIN),
                  (b, "e1", "fails", E.VOID), (pm, "e1", "passes", E.EXAM_PASS),
                  (pm, "e2", "passes", E.EXAM_PASS), (C.matched_id(pm), "e1", "fails", ""),
                  (g1, "e1", "passes", E.EXAM_FAIL), (g1, "e2", "fails", E.EXAM_FAIL)],
                 columns=["vid", "window", "word", "verdict"]).to_csv(tmp_path / A.EXAM_FILE, index=False)
    exam, words = A.read_exam_words(tmp_path, log=quiet)
    assert exam == {g: "", b: "fail", pm: "pass", g1: "fail"} and C.matched_id(pm) == g2 and g2 not in exam
    assert words[pm] == "passes the exam (e1 passes; e2 passes)" and words[g2] == "e1 fails"
    assert words[g1] == "fails the exam (e1 passes; e2 fails)"
    assert A.read_verdicts(tmp_path) == {g: E.EXAM_REMAIN, b: E.VOID, pm: E.EXAM_PASS, g1: E.EXAM_FAIL}
    pd.DataFrame({"vid": [g], "verdict": ["x"]}).to_csv(tmp_path / A.EXAM_FILE, index=False)
    said = []
    assert A.read_exam_words(tmp_path, log=said.append) == ({}, {}) and "no columns" in said[0]
    assert A.read_verdicts(tmp_path / "none") == {}


def test_the_command_line(base, tmp_path, monkeypatch, sealed, capsys):
    assert A.main(["accounts", "--rules", "x.py"]) == 2                              # --rules needs --study-dir
    rules = str(ROOT / "tests" / "tradeiq3_stub_select.py")
    assert A.main(["export", "--study-dir", str(sealed), "--compare-dir", str(tmp_path / "c"), "--rules", rules]) == 2
    assert "SealedError" in capsys.readouterr().err
    c = copy_of(base, tmp_path)
    use(monkeypatch, c.study, c.r2)
    shutil.rmtree(c.compare)
    assert A.main(["export", "--study-dir", str(c.study), "--compare-dir", str(c.compare), "--rules", rules]) == 0
    assert contract(c.compare)[1].equals(contract(base.compare)[1])


def test_the_accounts_module_and_its_tests_pass_the_static_scan():
    for rel in ("backtesting/research/tradeiq3_accounts.py", "tests/test_tradeiq3_accounts.py"):
        found = STATIC.scan(rel).findings
        assert not found, "\n".join(map(str, found))
