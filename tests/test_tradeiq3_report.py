"""
Study 4's report (``backtesting/research/tradeiq3_report.py``: the tables of RESULTS.md, PREREG 9.1) on a stub study in
temporary folders. Nothing here is a study 4 result and no market is loaded:

* the grid is plan-like: every script module's shared rows (``tradeiq3_rules_common.shared_rows``: the base set, the
  exits, the SA rows), the extra rules that 7.12's comparisons name (ST-SAR, ST-PINE, PP-SAR, RMI-ST, RMI-R, RMI with
  O50, SNP-M, SNP-X, PMAX-SAR, SMB-X1, SMB-CH, SMB with VOL, VS-H, AT-R) and 6.10's COMBO rows, on gold and BTC, and
  EURUSDm's claim rows of ST and PMAX, built by ``tradeiq3_rules_common.variant`` (no rule module is imported) and
  written by the driver's ``grid_frame``;
* run's results are seeded numbers in the driver's layout (results_run.csv with every score of 4.6 at x1.0, x1.5 and
  x2.0; buy_and_hold.csv). Every row loses in d (no qualifier) except the eight the test designs to qualify, so that
  the champions and finalists are known: gold PMAX (4H LO D50), COMBO (PMAX's signal with AG-PPST), PPST (4H E200),
  ST (4H F0, its own matched row) and the VST information champion (VS-T 4H); BTC RMI (4H ADX20) and SMB (4H F0);
  one more gold qualifier that is no champion;
* DATA.md part 2's data_rows.csv and data_status.csv in ``tradeiq3_data``'s layout (its own ``row_status``), and
  select's qualification.csv and champions.csv computed by ``tradeiq3_select`` itself (the ST-PINE rows marked as
  duplicates of their ST rows);
* the other modules' files in their layouts (``tradeiq3_secondary``'s comparisons, multiple testing, cumulative count,
  transfer and placebo files; ``tradeiq3_exam``'s exam.csv, base_rate.csv and rescore_fwd-1.csv; ``tradeiq3_claims``'
  claims.csv and claims_words.csv), with numbers the test designs and a few deliberate inconsistencies the report's
  checks must find; for the sealed windows, FINALISTS.md and its sha256 in this study's and round 2's tmp folders
  (the guard's STUDY_DIR and ROUND2_DIR point at them, so ``both_frozen`` opens);
* where the sibling modules import, their own pure functions (``pairs_of``, ``compare_pairs``, ``words_table``,
  ``claim_words``) write those files on the stub, so that the report reads their real output; every exam line's labels
  are ``tradeiq3_exam.labels_of``'s (3.5's weaker merge check on e0 among them); ``tradeiq3_secondary``'s own
  ``multiple_testing`` and ``cumulative_count`` run on the stub with a seeded weekly file that the stub's dv Sharpe,
  skewness and kurtosis are made from.

What is checked: the counts; 7.12's pairing and words (the report's own, and its checks of comparisons.csv and
comparisons_words.csv); 7.6's legs and words (the check of exam.csv's), the labels, notes, years and the demo sentence,
and the check of e0's merge label; 3.7's waived required windows (data_status.csv's required_waived) said beside the
champions after both freezes only, and the check of the exam's verdicts against them; 7.7's buy-and-hold beside every
verdict and the base rate, 7.8's null rate with the void champions left out; 8.1's claim words, their check and 4.3's
sentence; 7.10's tables with their notes, their check and the placebo's; 7.9's tables and their checks (the report
computes none of 7.9: it checks tradeiq3_secondary's two files against 7.9's settings and the study's own files);
each family's best row (7.11); the comparison page's contract and table (x1.0 account rows only); the banner of moved
inputs (DATA.md's files aside); the guard (nothing sealed read or printed before both freezes, no date before 2021 in
the tables then, any one sealed window of this study's export refused, the exam's every-row results named by the
exam's own file names and never read); the command line; the static scan of PREREG 3.3 on this module and this test.
"""

from __future__ import annotations

import ast
import hashlib
import importlib
import math
import re
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_report as R
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_select as SEL

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, FX = S.GOLD, S.BTC, "EURUSDm"
SUFFIXES = ("", "_x15", "_x2")
SCORES = tuple(M.SCORE_KEYS) + tuple(S.EXTRA_KEYS)
TEXT_SCORES = ("loss_streak_start", "loss_streak_end")
INT_SCORES = ("trades", "pos_q", "n_q", "weeks", "n_long", "n_short", "n_stops", "max_losing_streak", "n_q_exposed",
              "n_decisions", "r_trades", "r14_trades", "loss_streak", "events")
PRE_2021 = re.compile(r"\b20(1\d|20)-\d\d")
# the rows designed to qualify, with their dv P/DD (7.4's ranking)
QUALIFY = {
    "XAUUSDm|4H|PMAX|PMAX|LO|D50|X0|S2": 5.0,
    "XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2": 4.5,
    "XAUUSDm|4H|PPST|PP|LS|E200|X0|S2": 4.0,
    "XAUUSDm|4H|ST|ST|LS|F0|X0|S2": 3.0,
    "XAUUSDm|4H|VST|VS-T|LS|F0|X0|S2": 6.0,
    "XAUUSDm|1H|PMAX|PMAX|LS|F0|X0|S2": 1.0,
    "BTCUSDm|4H|RMI|RMI|LS|ADX20|X0|S2": 3.0,
    "BTCUSDm|4H|SMB|SMB|LS|F0|X0|S2": 2.0,
}
G_PMAX, G_COMBO, G_PPST, G_ST, G_VST, G_PMAX1H, B_RMI, B_SMB = QUALIFY
G_ST_LO = "XAUUSDm|4H|ST|ST|LO|F0|X0|S2"
B_ST = "BTCUSDm|4H|ST|ST|LS|F0|X0|S2"
PINE = "XAUUSDm|4H|ST|ST-PINE|LS|F0|X0|S2"            # a duplicate of G_ST (DEVIATIONS.md entry 5): counted once
ROLES = [("finalist", G_PMAX), ("champion", G_COMBO), ("finalist", G_PPST), ("finalist", G_ST),
         ("vst-information-champion", G_VST), ("finalist", B_RMI), ("finalist", B_SMB)]
# the exam's lines the test designs: (vid, window) -> (net, P/DD, R14 per year, trades, the word as the exam wrote it)
EXAM = {
    (G_ST, "e1"): (200.0, 1.2, 4.0, 60, "passes"), (G_ST_LO, "e1"): (-20.0, -0.1, 0.5, 30, "fails"),
    (G_PMAX, "e1"): (80.0, 0.5, 1.0, 8, "passes"), (G_PPST, "e1"): (150.0, 0.9, 5.0, 40, "passes"),
    (G_COMBO, "e1"): (-10.0, -0.1, 4.5, 40, "beats Supertrend, but loses"),
    (G_VST, "e1"): (30.0, 0.7, 1.0, 12, "makes money, but no better than Supertrend"),
    (G_ST, "e2"): (-50.0, -0.3, -1.0, 50, "fails"), (G_ST_LO, "e2"): (10.0, 0.1, -0.5, 30, "fails"),
    (G_PMAX, "e2"): (60.0, 0.8, 1.0, 30, "passes"), (G_PPST, "e2"): (100.0, 0.6, 2.0, 40, "passes"),
    (G_COMBO, "e2"): (-5.0, -0.05, -2.0, 30, "fails"), (G_VST, "e2"): (40.0, 0.9, 0.5, 11, "passes"),
    (G_ST, "e0"): (10.0, 0.6, 1.0, 20, "passes"), (G_ST_LO, "e0"): (5.0, 0.2, 0.2, 10, "fails"),
    (G_PMAX, "e0"): (-5.0, -0.1, 0.0, 9, "fails"), (G_PPST, "e0"): (5.0, 0.2, 0.5, 10, "fails"),
    (G_COMBO, "e0"): (-8.0, -0.2, -1.0, 10, "passes"),            # a deliberate inconsistency: the check must find it
    (G_VST, "e0"): (1.0, 0.1, 0.0, 4, "fails"),
    (B_ST, "e1"): (20.0, 0.3, 1.0, 40, "fails"), (B_RMI, "e1"): (100.0, 0.7, 2.0, 35, "passes"),
    (B_SMB, "e1"): (50.0, 0.4, 3.0, 30, "beats Supertrend, but loses"),
}
VERDICT = {G_PMAX: "passes the exam", G_COMBO: "fails the exam", G_PPST: "passes the exam", G_ST: "fails the exam",
           G_VST: "fails the exam", B_RMI: "passes the exam", B_SMB: "void (look-ahead)"}
# (the labels are the exam's own: tradeiq3_exam.labels_of on each line, write_exam)
# fwd-1's re-score (rescore_fwd-1.csv): vid -> (net, P/DD, R14 per year, trades, word)
FWD1 = {G_PMAX: (20.0, 0.6, 1.0, 2, "passes"), G_PPST: (-30.0, -0.2, -1.0, 2, "fails"),
        G_ST: (5.0, 0.1, 0.0, 2, "fails"), G_COMBO: (10.0, 0.2, 1.0, 2, "beats Supertrend, but loses"),
        B_RMI: (20.0, 0.6, 1.0, 2, "passes"), B_SMB: (-20.0, -0.2, -1.0, 2, "fails")}
# buy-and-hold on the exam windows: (symbol, window) -> (net, max DD, P/DD)
BH = {(GOLD, "e1"): (300.0, 300.0, 1.0), (GOLD, "e2"): (40.0, 200.0, 0.2), (GOLD, "e0"): (100.0, 80.0, 1.25),
      (BTC, "e1"): (80.0, 100.0, 0.8), (BTC, "e0"): (-50.0, 90.0, -0.56), (GOLD, "fwd-1"): (10.0, 20.0, 0.5),
      (BTC, "fwd-1"): (5.0, 20.0, 0.25)}


def quiet(*_a, **_k):
    pass


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _truthy(x) -> bool:
    return str(x).strip().lower() in ("true", "1", "yes")


# ───────────────────────────── the stub grid and run's results ─────────────────────────────

EXTRA_RULES = (("st", "ST-SAR", "F0", "X0", "S0"), ("st", "ST-PINE", "F0", "X0", "S2"),
               ("ppst", "PP-SAR", "F0", "X0", "S0"), ("rmi", "RMI-ST", "F0", "X0", "S0"),
               ("rmi", "RMI-R", "F0", "X0", "S2"), ("rmi", "RMI", "O50", "X0", "S2"),
               ("ps", "SNP-M", "F0", "XP", "SP"), ("ps", "SNP-X", "F0", "X0", "S2"),
               ("pmax", "PMAX-SAR", "F0", "X0", "S0"), ("smb", "SMB-X1", "F0", "XP", "SP"),
               ("smb", "SMB-CH", "F0", "X0", "S2"), ("smb", "SMB", "VOL", "X0", "S2"),
               ("vst", "VS-H", "F0", "X0", "S2"), ("at", "AT-R", "F0", "X0", "S2"))


def plan_like_rows(symbol: str):
    out = []
    for key in C.SCRIPTS:
        out += [(key, v) for v in C.shared_rows(symbol, key)]
    for tf in C.TFS:
        for side in C.SIDES:
            for key, rule, filt, ex, stop in EXTRA_RULES:
                out.append((key, C.variant(symbol, tf, key, rule, side, filt, ex, stop)))
    for side in C.SIDES:
        specs = [(sig, f, "X0") for sig, f in (("pmax", "AG-PPST"), ("ppst", "AG-PMAX"), ("st", "AG-PMAX"),
                                               ("pmax", "AG-ST"))]
        specs += [(sig, "HF200", "X0") for sig in C.SCRIPTS] + [(sig, "F0", "XAT") for sig in ("smb", "ps")]
        specs += [(sig, f, "X0") for sig in ("ppst", "rmi", "ps", "pmax", "smb", "vst") for f in ("FS", "FR")]
        for sig, f, x in specs:
            out.append(("combo", C.variant(symbol, "4H", "combo", C.MAIN_RULE[sig], side, f, x, signal=sig)))
    for sig in ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst"):
        out.append(("combo", C.variant(symbol, "4H", "combo", C.MAIN_RULE[sig], "LS", "F0", "XM2", signal=sig)))
    order = {k: i for i, k in enumerate(D.MODULE_KEYS)}
    return sorted(out, key=lambda kv: order[kv[0]])


def stub_pairs():
    pairs = plan_like_rows(GOLD) + plan_like_rows(BTC)
    for m in ("st", "pmax"):
        pairs += [(m, v) for v in C.claim_rows(FX, m)]
    return pairs


def _years(window: str, symbol: str) -> float:
    a, z = S.window_span3(window, symbol)
    return (S.s_of(z) - S.s_of(a)) / 86400.0 / 365.25


def score_row(rng, window: str, years: float, design=None) -> dict:
    """Every score of 4.6 at the three costs: seeded, d's net below 0 (no qualifier) unless ``design`` says
    otherwise."""
    base = {k: float(rng.normal()) for k in SCORES}
    for k in TEXT_SCORES:
        base[k] = ""
    for k in INT_SCORES:
        base[k] = int(rng.integers(1, 50))
    trades = int(rng.integers(30, 150))
    net = -abs(float(rng.normal(40.0, 30.0))) - 1.0 if window == "d" else float(rng.normal(10.0, 50.0))
    max_dd = float(rng.uniform(50.0, 300.0))
    share = float(rng.uniform(0.2, 0.8))
    base.update(net=net, trades=trades, max_dd=max_dd, profit_dd=net / max_dd, n_q=12, pos_q=int(round(12 * share)),
                pos_q_share=round(12 * share) / 12, years=years, r14_per_year=float(rng.normal(0.5, 2.0)),
                r14_per_trade=float(rng.normal(0.05, 0.2)), r_per_trade=float(rng.normal(0.05, 0.2)),
                r_per_year=float(rng.normal(0.5, 2.0)), r_total=float(rng.normal(3.0, 10.0)), net_ex5=net - 50.0,
                r_ex5=float(rng.normal()), time_in_mkt=float(rng.uniform(0.1, 0.9)), hole_trades=0, flagged_trades=0,
                x2_same=math.nan, profit_factor=float(rng.uniform(0.6, 1.6)))
    if design:
        base.update(design)
    out = {}
    for sfx, cut in zip(SUFFIXES, (0.0, 5.0, 10.0)):
        for k, v in base.items():
            out[k + sfx] = v
        out["net" + sfx] = base["net"] - cut
    out["x2_same_x2"] = 0.9
    return out


def qualify_design(window: str, tf: str, pdd: float) -> dict:
    """A row that passes the six rules of 7.3 with P/DD ``pdd`` over dv."""
    if window == "d":
        return {"net": 500.0, "trades": 30 if tf == "1D" else 60, "max_dd": 250.0, "profit_dd": 2.0, "pos_q": 9,
                "n_q": 12, "pos_q_share": 0.75}
    if window == "v":
        return {"net": 300.0, "trades": 60, "max_dd": 150.0, "profit_dd": 2.0}
    if window == "dv":
        return {"net": 800.0, "trades": 120, "max_dd": 800.0 / pdd, "profit_dd": pdd, "net_ex5": 300.0, "r_ex5": 10.0}
    return {}


def ident(r) -> dict:
    return {c: getattr(r, c) for c in D.IDENT_COLS}


def build_results(grid: pd.DataFrame, rng) -> pd.DataFrame:
    """results_run.csv's rows: grid order, the run windows of each symbol."""
    rows = []
    for r in grid.itertuples(index=False):
        for w in D.windows_of(r.symbol):
            a, z = S.window_span3(w, r.symbol)
            design = qualify_design(w, r.tf, QUALIFY[r.vid]) if r.vid in QUALIFY else None
            scores = score_row(rng, w, _years(w, r.symbol), design)
            rows.append({**ident(r), "window": w, "start": a, "end": z, **scores, "legs": 1, "lanes": 1,
                         "status": r.status, "matched": r.matched})
    return pd.DataFrame(rows)


def data_rows(grid: pd.DataFrame) -> pd.DataFrame:
    """data_rows.csv (tradeiq3_data's layout): every row examinable on every window of its symbol, except the 1D rows
    with E200, not examinable (warm-up) on gold's e2 and BTC's e1 (3.5: 461 1D bars)."""
    wins = {GOLD: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e2", "e0"),
            BTC: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e0"), FX: ("cw", "cw-a", "cw-b", "e1")}
    out = []
    for r in grid.itertuples(index=False):
        for w in wins[r.symbol]:
            bad = r.tf == "1D" and r.filter == "E200" and ((r.symbol == GOLD and w == "e2") or
                                                          (r.symbol == BTC and w == "e1"))
            out.append({"symbol": r.symbol, "vid": r.vid, "module": r.module, "family": r.family, "script": r.script,
                        "status": r.status, "matched_id": r.matched, "window": w, "examinable": not bad,
                        "reason": "warm-up" if bad else "", "word": "not examinable (warm-up)" if bad else "",
                        "detail": ""})
    return pd.DataFrame(out).astype(str)


def bh_rows() -> pd.DataFrame:
    out = []
    for s in (GOLD, BTC, FX):
        for w in D.windows_of(s):
            a, z = S.window_span3(w, s)
            for cost in S.COSTS:
                out.append({"symbol": s, "window": w, "start": a, "end": z, "cost": cost, "bh_net": 100.0 - cost,
                            "bh_max_dd": 80.0, "bh_profit_dd": (100.0 - cost) / 80.0, "bh_entry": 1.0, "bh_exit": 2.0})
    return pd.DataFrame(out, columns=list(D.BH_COLS))


@pytest.fixture(scope="module")
def stub(tmp_path_factory):
    """The stub study of run, DATA.md part 2 and select (module docstring), built once."""
    d = tmp_path_factory.mktemp("report_stub") / "study"
    d.mkdir()
    pairs = stub_pairs()
    grid = D.grid_frame(pairs)
    D.write_csv(grid, d / D.GRID_FILE)
    D.write_csv(build_results(grid, np.random.default_rng(20261129)), d / D.RESULTS_FILE)
    D.write_csv(bh_rows(), d / D.BH_FILE)
    rows = data_rows(grid)
    rows.to_csv(d / DATA.FILES["rows"], index=False)
    DATA.row_status(rows).astype(object).where(lambda x: pd.notna(x), "").astype(str).to_csv(
        d / DATA.FILES["status"], index=False)
    g = D.read_grid(d)
    status = SEL.statuses(d, g)
    dup = pd.Series({v: (C.make_id(*C.parse_id(v)._replace(rule="ST")) if C.parse_id(v).rule == "ST-PINE" else "")
                     for v in g[g.symbol.isin(S.SYMBOLS)].vid}, name="duplicate_of")
    qual = SEL.qualification(D.read_results(d), g, status, dup)
    D.write_csv(qual, d / SEL.QUAL_FILE)
    D.write_csv(SEL.champions_table(qual), d / SEL.CHAMPS_FILE)
    return SimpleNamespace(dir=d, grid=g, variants={v.id: v for _k, v in pairs})


@pytest.fixture
def folders(stub, tmp_path, monkeypatch):
    """The stub study copied to a tmp folder, the guard's STUDY_DIR pointing at it and ROUND2_DIR at an empty one,
    and a tmp comparison page's data folder (studies 1-3's sources, not this study's)."""
    d, r2, cmp_ = tmp_path / "study4", tmp_path / "round2", tmp_path / "compare"
    shutil.copytree(stub.dir, d)
    r2.mkdir()
    cmp_.mkdir()
    monkeypatch.setattr(S, "STUDY_DIR", d)
    monkeypatch.setattr(S, "ROUND2_DIR", r2)
    write_compare(cmp_, sealed=False)
    return SimpleNamespace(study=d, round2=r2, compare=cmp_, grid=stub.grid, variants=stub.variants)


def run_report(f):
    return R.report(f.study, f.compare, modules={}, log=quiet)


def tables(f) -> str:
    return (f.study / R.REPORT_MD).read_text(encoding="utf-8")


def check_of(t, start: str) -> dict:
    c = [r for r in t["checks"].to_dict("records") if str(r["check"]).startswith(start)]
    assert len(c) == 1, (start, list(t["checks"].check))
    return c[0]


def _cells(line: str) -> list:
    """A markdown table line's cells, the escaped pipes of a cell read back as pipes."""
    return [p.strip().replace("\\|", "|") for p in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def table_rows(md: str, column: str) -> list:
    """The rows of the first markdown table of ``md`` whose header has ``column``, each a dict by header."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("| ") and column in _cells(line):
            head, out = _cells(line), []
            for row in lines[i + 2:]:
                if not row.startswith("| "):
                    break
                out.append(dict(zip(head, _cells(row))))
            return out
    raise AssertionError(f"no table with a column {column!r}")


# ───────────────────────────── the other modules' files, in their layouts ─────────────────────────────

def freeze_both(f, roles=ROLES, inputs=(SEL.QUAL_FILE,)) -> None:
    """FINALISTS.md with the roles and the sha256 of ``inputs`` (qualification.csv's by default), and its .sha256;
    round 2's stub freeze."""
    text = ("# FINALISTS.md (a test stub)\n\n```text\n" + "\n".join(f"{r} {v}" for r, v in roles) + "\n"
            + "".join(f"sha256 {n} {sha(f.study / n)}\n" for n in inputs) + "```\n")
    (f.study / "FINALISTS.md").write_text(text, encoding="utf-8")
    (f.study / "FINALISTS.md.sha256").write_text(f"{sha(f.study / 'FINALISTS.md')}  FINALISTS.md\n")
    (f.round2 / "FINALISTS.md").write_text("# round 2 (a test stub)\n", encoding="utf-8")
    (f.round2 / "FINALISTS.md.sha256").write_text(f"{sha(f.round2 / 'FINALISTS.md')}  FINALISTS.md\n")
    assert S.both_frozen()


def _exam_years(window: str, symbol: str) -> float:
    """The stub exam lines' years (exam.csv's: the total of the window's runs): the window's span, fwd-1 0.1."""
    return _years(window, symbol) if window in ("e1", "e2", "e0") else 0.1


def _exam_line(f, ex, vid: str, role: str, window: str, numbers, verdict: str) -> dict:
    """One line of exam.csv in tradeiq3_exam's layout (its _row_frame's columns that the report reads), its labels
    the exam's own (``ex.labels_of`` on the row's variant, as _row_frame calls it)."""
    net, pdd, r14y, trades, word = numbers
    t = C.parse_id(vid)
    v = f.variants[vid]
    years = _exam_years(window, t.symbol)
    labels = "; ".join(ex.labels_of(t.symbol, v.tf, v.family, str(v.params.get("side")),
                                    str(v.params.get("filter")), window, word, trades, years,
                                    signal=str(v.params.get("signal", ""))))
    mid = C.matched_id(vid)
    m = EXAM.get((mid, window)) if mid != vid else numbers
    b = BH.get((t.symbol, window))
    weight = ("required" if window in DATA.REQUIRED[t.symbol] else
              "information-weighted" if window in ("e0", "fwd-1", "fwd-2") else "information")
    return {"vid": vid, "symbol": t.symbol, "tf": t.tf, "family": t.family, "status": "eligible", "matched": mid,
            "role": role, "window": window, "weight": weight, "required": weight == "required", "examinable": True,
            "word": word, "verdict": verdict, "lookahead_ok": verdict != SEL.VOID, "labels": labels, "net": net,
            "profit_dd": pdd, "trades": trades, "r14_per_year": r14y, "r14_per_trade": r14y / 10.0,
            "matched_r14_per_year": m[2] if m else 0.0, "matched_trades": m[3] if m else 0,
            "bh_net": b[0] if b else "", "bh_max_dd": b[1] if b else "", "bh_profit_dd": b[2] if b else "",
            "bh_exposure_matched_net": 0.5 * b[0] if b else "",
            "edge_over_bh": bool(b and word == "passes" and pdd > b[2]), "word_x0": word, "net_x0": net + 20.0,
            "profit_dd_x0": pdd + 0.1, "word_clean": word, "net_clean": net - 1.0, "profit_dd_clean": pdd,
            "dropped_hole_clean": 1, "dropped_flagged_clean": 0, "thin": "thin" in labels.split("; "),
            "years": years}


def write_exam(f) -> None:
    """exam.csv (the champions and the matched rows they need, every exam window designed), rescore_fwd-1.csv,
    exam_checks.csv and base_rate.csv, in tradeiq3_exam's layouts; the labels are tradeiq3_exam.labels_of's."""
    ex = _sibling("tradeiq3_exam")
    role = {v: r for r, v in ROLES}
    lines = [_exam_line(f, ex, vid, role.get(vid, "matched row"), w, numbers, VERDICT.get(vid, ""))
             for (vid, w), numbers in EXAM.items()]
    D.write_csv(pd.DataFrame(lines), f.study / R.EXAM_CSV)
    fwd = [_exam_line(f, ex, vid, role[vid], "fwd-1", n, VERDICT[vid]) for vid, n in FWD1.items()]
    D.write_csv(pd.DataFrame(fwd), f.study / R.RESCORE_FILES["fwd-1"])
    D.write_csv(pd.DataFrame([{"check": "cut", "scope": "champion", "vid": B_SMB, "window": "e1", "run": 1,
                               "cut": "", "result": False, "differs": "net"}]), f.study / "exam_checks.csv")
    base = []
    for s, w, rows_ in ((GOLD, "e1", 564), (GOLD, "e2", 548), (GOLD, "e1 and e2", 540), (BTC, "e1", 560)):
        for name, n, k in (("all rows", rows_, 30), ("selectable rows", 480, 25), ("qualifiers", 6, 4),
                           ("champions", 4, 3), ("finalists", 3, 3), ("selectable qualifiers", 5, 3),
                           ("selectable non-qualifiers", 475, 22)):
            base.append({"symbol": s, "window": w, "rows": name, "n": n, "void": 1 if name == "all rows" else "",
                         "passes": k, "beats": 0, "makes_money": 0, "fails": n - k, "passes_share": k / n,
                         "beats_share": 0.0, "makes_money_share": 0.0, "fails_share": (n - k) / n,
                         "null_share": 0.05 if w == "e1 and e2" else 0.25})
    D.write_csv(pd.DataFrame(base), f.study / R.BASE_RATE)


# (claim, part, market, window, the part's verdict, whether it counts for the word)
CLAIM_PARTS = (
    (1, "R per trade: F (0.1)", GOLD, "cw", "holds", True),
    (3, "PF: F (1.17)", GOLD, "cw", "holds", True),
    (3, "R per year: F (5)", GOLD, "cw", "consistent (within noise)", True),
    (7, "share removed: F (0.55)", BTC, "cw", "holds", True),
    (7, "R per year at x2.0: F (2.3)", BTC, "cw", "does not hold", True),
    (9, "PF(1H): F (0.98)", BTC, "cw", "does not hold", True),
    (9, "PF(1H) < PF(4H): D", BTC, "cw", "cannot be tested here (a PF that does not exist)", True),
    (35, "BNB", GOLD, "cw", "cannot be tested here (no BNB)", True),
    (53, "the longest streak", GOLD, "cw", "holds", False),
    (1, "R per trade: F (0.1)", GOLD, "e1", "does not hold", True),
)
CLAIM_WORDS_WRITTEN = {(1, GOLD, "cw"): "holds", (3, GOLD, "cw"): "holds or is consistent (within noise)",
                       (7, BTC, "cw"): "holds in part", (9, BTC, "cw"): "does not hold",
                       (35, GOLD, "cw"): "cannot be tested here", (53, GOLD, "cw"): "information (no verdict)",
                       (1, GOLD, "e1"): "holds"}       # the last a deliberate inconsistency: the check must find it


def write_claims(f, words=CLAIM_WORDS_WRITTEN) -> None:
    """claims.csv (cw's parts), claims_e1.csv (e1's) and claims_words.csv in tradeiq3_claims' layouts (all trades,
    and one claim without the trades that hold a flagged bar)."""
    parts = [{"claim": n, "part": p, "symbol": s, "window": w, "trades_set": "all trades", "class": "F", "verdict": v,
              "in_word": iw, "information": w == "e1"} for n, p, s, w, v, iw in CLAIM_PARTS]
    parts.append({"claim": 1, "part": "R per trade: F (0.1)", "symbol": GOLD, "window": "cw",
                  "trades_set": "without the trades that hold a flagged bar", "class": "F", "verdict": "holds",
                  "in_word": True, "information": True})
    df = pd.DataFrame(parts)
    D.write_csv(df[df.window != "e1"], f.study / R.CLAIMS_CSV)
    D.write_csv(df[df.window == "e1"], f.study / R.CLAIMS_E1_CSV)
    wd = [{"claim": n, "symbol": s, "window": w, "trades_set": "all trades", "word": x, "testable": 1, "parts": 1,
           "information": w == "e1",
           "detail": "holds or consistent: share removed: F (0.55). Does not hold: R per year at x2.0: F (2.3)"
           if x == "holds in part" else ""} for (n, s, w), x in words.items()]
    wd.append({"claim": 1, "symbol": GOLD, "window": "cw", "trades_set": "without the trades that hold a flagged bar",
               "word": "holds", "testable": 1, "parts": 1, "information": True, "detail": ""})
    D.write_csv(pd.DataFrame(wd), f.study / R.CLAIMS_WORDS)


# (champion, market) -> R at x1.0, R at x2.0, R14 per year of the champion's row; PPST: 4 of 5 markets (no US30m);
# SMB (the exam's void champion, transferred all the same): exactly 3 of 6 markets above 0 at both costs
TRANSFER = {**{(G_PPST, m): (5.0, 3.0, 1.0) for m in ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm")},
            (G_PPST, "USDCHFm"): (2.0, -1.0, 0.2),
            **{(G_ST, m): (1.0, 0.5, 0.4) for m in ("XAGUSDm", "AUDUSDm")},
            **{(G_ST, m): (-3.0, -4.0, -0.5) for m in ("NZDUSDm", "USDCADm", "USDCHFm", "US30m")},
            **{(B_SMB, m): (2.0, 1.0, 0.3) for m in ("XAGUSDm", "AUDUSDm", "NZDUSDm")},
            (B_SMB, "USDCADm"): (2.0, -0.5, 0.1),
            **{(B_SMB, m): (-1.0, -2.0, -0.2) for m in ("USDCHFm", "US30m")}}
FLAGGED_R = 0.1                    # each line's R without the trades that hold a flagged bar: R - 0.1 x the cost


def placebo_line(role: str, vid: str, window: str, **kw) -> dict:
    """One line of placebo.csv in tradeiq3_secondary's layout (its PLACEBO_COLUMNS that the report reads)."""
    t = C.parse_id(vid)
    return {"role": role, "vid": vid, "symbol": t.symbol, "tf": t.tf, "stop": t.stop, "window": window,
            "examinable": True, "word": "", "note": "", "runs": 1, "real_trades": 40, "real_r14_total": 12.5,
            "r14_total_run": "", "matches_run": "", "r14_total_exam": "", "matches_exam": "", "n_sets": 1000,
            "p": 0.5, "placebo_r14_median": 1.0, "placebo_r14_p05": -8.0, "placebo_r14_p95": 10.0,
            "seed": f"[20261128, crc32(row id), crc32({window})]", **kw}


PLACEBO = (placebo_line("finalist", G_PPST, "dv", real_r14_total=30.0, r14_total_run=30.0, matches_run=True,
                        p=0.012),
           placebo_line("finalist", G_PPST, "e1", r14_total_exam=12.5, matches_exam=True, p=0.034),
           placebo_line("finalist", B_RMI, "e0", examinable=False, word="not examinable (data)", real_trades="",
                        real_r14_total="", p="", placebo_r14_median="", placebo_r14_p05="", placebo_r14_p95=""),
           placebo_line("finalist", B_SMB, "e1", note=SEL.VOID, r14_total_exam=12.5, matches_exam=True, p=0.47))


def write_transfer(f, placebo=PLACEBO) -> None:
    """transfer.csv, transfer_verdicts.csv and placebo.csv in tradeiq3_secondary's layouts. ST's verdict says
    'generalises' with two markets: a deliberate inconsistency the check must find. SMB, the exam's void champion, is
    transferred and its placebo drawn all the same, its lines noted 'void (look-ahead)' (as tradeiq3_secondary notes
    them); its 3 markets do not generalise."""
    role = {v: r for r, v in ROLES}
    rows = []
    for (vid, m), (r1, r2, r14y) in TRANSFER.items():
        for row, rid in (("champion", vid), ("matched Supertrend row", C.matched_id(vid))):
            if row != "champion" and rid == vid:
                continue                                   # the champion is its own matched row
            for cost, rt in ((1.0, r1), (2.0, r2)):
                rows.append({"role": role[vid], "from_id": vid, "family": C.parse_id(vid).family,
                             "vid": C.make_id(m, *C.parse_id(rid)[1:]), "row": row, "market": m, "cost": cost,
                             "start": "2021-01-01", "end": "2026-11-13", "runs": 1, "years": 5.86, "trades": 40,
                             "net": 10.0 * rt, "r_total": rt, "r_per_year": rt / 5.86, "r14_total": rt,
                             "r14_per_year": r14y if row == "champion" else 0.4, "profit_factor": 1.2,
                             "flagged_trades": 1, "r_total_without_flagged": rt - FLAGGED_R * cost,
                             "r_per_year_without_flagged": (rt - FLAGGED_R * cost) / 5.86,
                             "positive": rt > 0, "positive_without_flagged": rt - FLAGGED_R * cost > 0,
                             "label": "not a clean test" if (m == "XAGUSDm" and vid == G_ST and row == "champion")
                             else "", "note": SEL.VOID if (vid == B_SMB and row == "champion") else ""})
    D.write_csv(pd.DataFrame(rows), f.study / R.TRANSFER_FILE)
    D.write_csv(pd.DataFrame([
        {"role": "finalist", "from_id": G_PPST, "family": "PPST", "markets": 6, "examined": 5, "positive": 4,
         "generalises": True, "positive_without_flagged": 4, "generalises_without_flagged": True,
         "not_examined": "US30m (not examinable (data))",
         "word": "generalises (4 of 5 markets with R > 0 at x1.0 and x2.0)", "note": ""},
        {"role": "finalist", "from_id": G_ST, "family": "ST", "markets": 6, "examined": 6, "positive": 2,
         "generalises": True, "positive_without_flagged": 2, "generalises_without_flagged": False, "not_examined": "",
         "word": "generalises (2 of 6 markets with R > 0 at x1.0 and x2.0)", "note": ""},
        {"role": "finalist", "from_id": B_SMB, "family": "SMB", "markets": 6, "examined": 6, "positive": 3,
         "generalises": False, "positive_without_flagged": 3, "generalises_without_flagged": False,
         "not_examined": "", "word": "does not generalise (3 of 6 markets with R > 0 at x1.0 and x2.0)",
         "note": SEL.VOID}]), f.study / R.TRANSFER_VERDICTS)
    D.write_csv(pd.DataFrame(list(placebo)), f.study / R.PLACEBO_FILE)


def write_secondary_open(f, grid: pd.DataFrame, e_columns: bool = False) -> None:
    """comparisons.csv (the report's own pairs in tradeiq3_secondary's layout, with one pair left out, one that is no
    pair of 7.12, and one d win flipped: the check must find all three), comparisons_words.csv (one word against its
    counts), comparisons_unmatched.csv, multiple_testing.csv and cumulative_count.csv. ``e_columns``: comparisons with
    e1 counts (after both freezes only)."""
    pairs, _un = R.pair_rows(grid)
    res = D.read_results(f.study)
    t = R.pairs_table(pairs, {w: res[res.window == w].set_index("vid") for w in R.PAIR_WINDOWS})
    t = t.drop_duplicates(["first", "against"]).reset_index(drop=True)
    cmp_ = pd.DataFrame({"kind": "a kind", "token": t.comparison.str.split(" against ").str[0],
                         "against": t.comparison.str.split(" against ").str[1], "question": "", "symbol": t.symbol,
                         "tf": "", "script": "", "side": "", "vid": t["first"], "base_vid": t["against"]})
    for w in R.PAIR_WINDOWS:
        for k in ("win_net", "win_pdd"):
            cmp_[f"{w}_{k}"] = [("" if math.isnan(x) else str(bool(x))) for x in t[f"{w}_{k}"]]
    if e_columns:
        cmp_["e1_win_net"] = ""
    flip = int(np.flatnonzero(cmp_["d_win_net"] != "")[0])
    cmp_.loc[flip, "d_win_net"] = str(not _truthy(cmp_.loc[flip, "d_win_net"]))
    bogus = {**cmp_.iloc[1].to_dict(), "vid": G_PMAX, "base_vid": B_RMI}
    cmp_ = pd.concat([cmp_.iloc[:-1], pd.DataFrame([bogus])], ignore_index=True)
    D.write_csv(cmp_, f.study / R.COMPARISONS)
    words = [{"kind": "a filter against no filter", "token": "E200", "against": "F0", "level": "symbol",
              "symbol": GOLD, "tf": "", "script": "", "question": "does E200 help?", "pairs": 10, "d_pairs": 10,
              "d_wins_net": 8, "d_pairs_pdd": 10, "d_wins_pdd": 7, "v_pairs": 10, "v_wins_net": 6, "v_pairs_pdd": 9,
              "v_wins_pdd": 5, "dv_pairs": 10, "dv_wins_net": 7, "dv_pairs_pdd": 10, "dv_wins_pdd": 6,
              "d_r14_per_year_median": 0.5, "d_base_r14_per_year_median": 0.3, "v_r14_per_year_median": 0.1,
              "v_base_r14_per_year_median": 0.2, "words": "helps"},
             {"kind": "a filter against no filter", "token": "E200", "against": "F0", "level": "symbol+tf",
              "symbol": GOLD, "tf": "4H", "script": "", "question": "does E200 help?", "pairs": 4, "d_pairs": 4,
              "d_wins_net": 2, "d_pairs_pdd": 4, "d_wins_pdd": 2, "v_pairs": 4, "v_wins_net": 1, "v_pairs_pdd": 4,
              "v_wins_pdd": 1, "dv_pairs": 4, "dv_wins_net": 2, "dv_pairs_pdd": 4, "dv_wins_pdd": 2,
              "words": "mixed"},                         # a deliberate inconsistency: at most half on both in both
             {"kind": "the EMA against the SMA (C1)", "token": "E200", "against": "F1", "level": "symbol",
              "symbol": BTC, "tf": "", "script": "", "question": "does the EMA do better than the SMA? (C1)",
              "pairs": 6, "d_pairs": 6, "d_wins_net": 4, "d_pairs_pdd": 6, "d_wins_pdd": 4, "v_pairs": 6,
              "v_wins_net": 5, "v_pairs_pdd": 6, "v_wins_pdd": 4, "dv_pairs": 6, "dv_wins_net": 4, "dv_pairs_pdd": 6,
              "dv_wins_pdd": 4, "words": "the EMA does better than the SMA"}]
    wd = pd.DataFrame(words)
    if e_columns:
        wd["e1_pairs"], wd["e1_wins_net"], wd["e1_pairs_pdd"], wd["e1_wins_pdd"] = 10, 3, 10, 4
    D.write_csv(wd, f.study / R.COMPARISONS_WORDS)
    D.write_csv(pd.DataFrame([{"kind": "each script against Supertrend", "token": "RMI", "against": "ST",
                               "vid": "XAUUSDm|4H|RMI|RMI|LS|O50|X0|S2", "wanted": "XAUUSDm|4H|ST|ST|LS|O50|X0|S2"}]),
                f.study / R.COMPARISONS_UNMATCHED)
    mt = mt_frame(f)
    D.write_csv(mt, f.study / R.MT_FILE)
    D.write_csv(cumulative_frame(f, mt), f.study / R.CUMULATIVE_FILE)


MT_WEEKS = 306                             # the stub's number of dv weeks (multiple_testing.csv's T)


def mt_frame(f) -> pd.DataFrame:
    """multiple_testing.csv in tradeiq3_secondary's layout as its ``multiple-testing`` writes it on the stub: per symbol
    the SPA and Reality Check of both universes against both benchmarks with 7.9's settings, and the deflated Sharpe of
    the highest dv weekly Sharpe and of each finalist, their N, rows and duplicates counted here from the stub's
    qualification.csv (a duplicate counted once; against Supertrend the rows that are their own matched row left out)
    and results_run.csv's dv Sharpe, skewness and kurtosis; the p-values, E[max] and DSRs are made up (the report
    checks no statistic, it computes none)."""
    q = R.read_qualification(f.study)
    res = D.read_results(f.study)
    dv = res[res.window == "dv"].set_index("vid")
    lines = []
    for s in S.SYMBOLS:
        g = q[q.symbol == s]
        once = list(g.vid[g.mt_once])
        sel = list(g.vid[g.mt_once & (g.status_7_2 == "selectable")])
        base = {"symbol": s, "rows": len(g), "duplicates": len(g) - len(once), "T_weeks": MT_WEEKS, "B": 5000,
                "block": 8.0, "seed": 20261128}
        for universe, ids in zip(R.MT_UNIVERSES, (once, sel)):
            for bench in R.MT_BENCHMARKS:
                n = len(ids) if bench == R.MT_BENCHMARKS[0] else len([v for v in ids if C.matched_id(v) != v])
                lines.append({**base, "test": R.MT_SPA, "universe": universe, "benchmark": bench, "role": "",
                              "vid": "", "N": n, "spa_p": 0.41, "spa_best_vid": ids[0], "rc_p": 0.52,
                              "rc_best_vid": ids[0], "n_in_bootstrap": n})
        sr = dv.loc[once, "sr_w_raw"].to_numpy(np.float64)
        fins = [v for r, v in ROLES if r == "finalist" and v in set(g.vid)]
        picks = [(R.MT_BEST, once[int(np.argmax(sr))])] + [(f"would-be finalist {j}", v) for j, v in enumerate(fins, 1)]
        for role, v in picks:
            lines.append({**base, "test": R.MT_DSR, "universe": R.MT_UNIVERSES[0], "benchmark": "", "role": role,
                          "vid": v, "N": len(once), "sr_w_raw": dv.at[v, "sr_w_raw"], "sharpe_w": dv.at[v, "sharpe_w"],
                          "skew_w": dv.at[v, "skew_w"], "kurt_w": dv.at[v, "kurt_w"],
                          "var_sr_trials": float(np.var(sr, ddof=1)), "var_sr_null": 1.0 / (MT_WEEKS - 1),
                          "e_max_sr": 0.2, "e_max_sr_null": 0.15, "dsr": 0.61, "dsr_null": 0.97})
    return pd.DataFrame(lines)


def cumulative_frame(f, mt: pd.DataFrame) -> pd.DataFrame:
    """cumulative_count.csv in tradeiq3_secondary's layout: two earlier studies' counts, one source whose files are
    missing (round 2), this study's rows counted once (grid.csv's rows less qualification.csv's duplicates), the totals
    (incomplete: a lower bound), the best row of multiple_testing.csv beside each, and 7.9's folders not counted."""
    q = R.read_qualification(f.study)
    rows = []
    for study, unit, counts in (("study 1 (TradeIQ video 1, RSI)", "rows", {GOLD: 336, BTC: 414}),
                                ("the ladder study", "designs", {GOLD: 1493, BTC: 1168}),
                                ("round 2 (entry filters, round 2)", "variants", {})):
        rows += [{"study": study, "symbol": s, "count": counts.get(s, np.nan), "unit": unit, "source": "its files",
                  "how": "counted", "status": "read" if counts else "missing (FileNotFoundError)"} for s in S.SYMBOLS]
    for s in S.SYMBOLS:
        n, dup = int((f.grid.symbol == s).sum()), int((~q.mt_once[q.symbol == s]).sum())
        rows.append({"study": R.CUM_THIS, "symbol": s, "count": n - dup, "unit": "rows counted once", "rows": n,
                     "duplicates": dup, "source": "tradeiq_supertrend/grid.csv, qualification.csv", "how": "rows",
                     "status": "read"})
    tot = []
    for s in S.SYMBOLS:
        b = mt[(mt.symbol == s) & (mt.role == R.MT_BEST)].iloc[0]
        tot.append({"study": R.CUM_TOTAL, "symbol": s,
                    "count": int(np.nansum([r["count"] for r in rows if r["symbol"] == s])),
                    "unit": "rows, variants and designs", "source": "", "how": "the counts above summed",
                    "status": "incomplete", "best_vid": b.vid, "T_weeks": MT_WEEKS, "sr_w_raw": b.sr_w_raw,
                    "e_max_sr_null": 0.3, "dsr_null": 0.55})
    tot.append({"study": R.CUM_TOTAL, "symbol": R.CUM_BOTH, "count": sum(t["count"] for t in tot),
                "unit": "rows, variants and designs", "source": "", "how": "both symbols", "status": "incomplete"})
    nc = [{"study": f"backtest_results/{n}/", "symbol": R.CUM_BOTH, "count": np.nan, "unit": "", "source": f"{n}/",
           "how": "not counted row by row (7.9): the total is a lower bound", "status": "absent"}
          for n in R.NOT_COUNTED]
    return pd.DataFrame(rows + tot + nc)


# the page's other rows that the comparison of 7.11 leaves out: (cost, basis) -> the net they carry (never shown)
OTHER_PAGE_ROWS = {(1.5, "account"): -150000.0, (1.0, "unit"): -100000.0, (1.5, "unit"): -115000.0}


def write_compare(cmp_: Path, sealed: bool, sid_windows=R.PAGE_WINDOWS) -> None:
    """A comparison page's data folder (contract v2): study 1's finalist, the bots' design, buy-and-hold, and
    (``sealed``) this study's finalist and a family best row (tradeiq3_accounts' notes), on the page windows
    (``sid_windows`` for this study's) at x1.0 on the account basis; and, as the committed data hold them, every
    series' x1.5 account rows and its unit rows (``OTHER_PAGE_ROWS``), which the comparison leaves out."""
    srcs = [("tradeiq_rsi", "tradeiq_rsi:XAUUSDm|4H|RSI|R2|F1|S0", "4H RSI R2 F1 S0", "finalist", "pass", ""),
            ("final10", "final10:XAUUSDm|V3-lite", "V3-lite", "design", "", ""),
            ("benchmarks", "benchmarks:XAUUSDm|bh-0.01lot", "Buy and hold 0.01 lot", "benchmark", "", "")]
    if sealed:
        srcs += [(R.SID, f"{R.SID}:{G_PPST}", G_PPST, "finalist", "pass", "finalist"),
                 (R.SID, f"{R.SID}:XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2", "RMI", "variant", "",
                  "best row of RMI, not qualifying")]
    for sid in dict.fromkeys(s[0] for s in srcs):
        mine = [s for s in srcs if s[0] == sid]
        wins = tuple(sid_windows) if sid == R.SID else R.PAGE_WINDOWS
        s = pd.DataFrame([{**{c: "" for c in R.SERIES_COLS}, "series_id": x[1], "source": sid, "symbol": GOLD,
                           "label": x[2], "role": x[3], "exam": x[4], "notes": x[5], "eligible": 1} for x in mine],
                         columns=list(R.SERIES_COLS))
        rows = [{**{c: "" for c in R.METRICS_COLS}, "series_id": x[1], "window": w, "cost": 1.0, "basis": "account",
                 "net_usd": 1000.0 + 100 * k + i, "max_dd_pct": 10.0, "p_dd": 2.0, "trades": 50, "sample": "in"}
                for k, x in enumerate(mine) for i, w in enumerate(wins)]
        rows += [{**r, "cost": cost, "basis": basis, "net_usd": net}
                 for r in list(rows) for (cost, basis), net in OTHER_PAGE_ROWS.items()]
        m = pd.DataFrame(rows, columns=list(R.METRICS_COLS))
        s.to_csv(cmp_ / f"{sid}__series.csv", index=False)
        m.to_csv(cmp_ / f"{sid}__metrics.csv", index=False)


def write_sealed(f) -> None:
    freeze_both(f)
    write_exam(f)
    write_claims(f)
    write_transfer(f)
    write_secondary_open(f, f.grid, e_columns=True)
    write_compare(f.compare, sealed=True)


# ───────────────────────────── the rules the report applies itself ─────────────────────────────

def test_the_words_of_7_12_need_more_than_half_on_both_scores_in_both_halves():
    assert R.words_of((3, 5, 3, 5), (3, 5, 2, 3)) == "helps"
    assert R.words_of((2, 4, 3, 4), (3, 4, 3, 4)) == "mixed"            # exactly half of the net wins is not more
    assert R.words_of((2, 4, 2, 4), (1, 4, 0, 4)) == "does not help"    # at most half on both scores in both halves
    assert R.words_of((3, 4, 0, 0), (3, 4, 3, 4)) == "mixed"            # no P/DD to count is no majority
    assert R.words_of((0, 0, 0, 0), (0, 0, 0, 0)) == "does not help"
    assert R.words_of((3, 5, 3, 5), (3, 5, 3, 5), R.C1_WORDS) == "the EMA does better than the SMA"
    assert R.words_of((1, 5, 1, 5), (1, 5, 1, 5), R.C1_WORDS) == "does not help"     # 7.12 renames "helps" only


def test_a_pair_wins_on_strictly_more_net_and_a_strictly_higher_pdd_and_a_missing_pdd_counts_for_neither():
    pairs = pd.DataFrame({"comparison": ["E200 against F0"] * 2, "symbol": [GOLD] * 2, "first": ["a", "c"],
                          "against": ["b", "b"]})
    fr = pd.DataFrame({"vid": ["a", "b", "c"], "net": [10.0, 10.0, 11.0],
                       "profit_dd": [1.0, np.nan, 2.0]}).set_index("vid")
    t = R.pairs_table(pairs, {"d": fr, "v": fr})
    assert list(t.d_win_net) == [0.0, 1.0]                              # equal net is no win
    assert t.d_win_pdd.isna().all()                                     # b's P/DD does not exist
    assert t.dv_win_net.isna().all()                                    # no dv frame: nothing counted


def test_the_reports_pairs_are_the_rows_7_12_names(stub):
    p, unmatched = R.pair_rows(stub.grid)
    got = {(r.comparison, r.first): r.against for r in p.itertuples(index=False)}
    want = {
        ("PPST against ST", G_PPST): "XAUUSDm|4H|ST|ST|LS|E200|X0|S2",
        ("PPST against ST", "XAUUSDm|1H|PPST|PP-SAR|LO|F0|X0|S0"): "XAUUSDm|1H|ST|ST-SAR|LO|F0|X0|S0",
        ("RMI against ST", "XAUUSDm|4H|RMI|RMI-ST|LS|F0|X0|S0"): "XAUUSDm|4H|ST|ST-SAR|LS|F0|X0|S0",
        ("PMAX against ST", "BTCUSDm|4H|PMAX|PMAX|LS|F0|XTL|S2"): "BTCUSDm|4H|ST|ST|LS|F0|XTL|S2",
        ("PMAX against ST", "XAUUSDm|4H|PMAX|PMAX|LO|F0|X0|SA"): "XAUUSDm|4H|ST|ST|LO|F0|X0|SA",
        ("O50 against F0", "XAUUSDm|4H|RMI|RMI|LS|O50|X0|S2"): "XAUUSDm|4H|RMI|RMI|LS|F0|X0|S2",
        ("E200 against F0", "XAUUSDm|4H|ST|ST|LS|E200|XT2|S2"): "XAUUSDm|4H|ST|ST|LS|F0|XT2|S2",
        ("E200-1D against F2-1D", "XAUUSDm|1H|ST|ST|LS|E200-1D|X0|S2"): "XAUUSDm|1H|ST|ST|LS|F2-1D|X0|S2",
        ("E200 against F1", "BTCUSDm|1D|AT|AT|LO|E200|X0|S2"): "BTCUSDm|1D|AT|AT|LO|F1|X0|S2",
        ("RMI-R against RMI", "XAUUSDm|1H|RMI|RMI-R|LS|F0|X0|S2"): "XAUUSDm|1H|RMI|RMI|LS|F0|X0|S2",
        ("VOL against F0", "BTCUSDm|4H|SMB|SMB|LO|VOL|X0|S2"): "BTCUSDm|4H|SMB|SMB|LO|F0|X0|S2",
        ("VS-H against VS-T", "XAUUSDm|1D|VST|VS-H|LS|F0|X0|S2"): "XAUUSDm|1D|VST|VS-T|LS|F0|X0|S2",
        ("XTL against X0", "XAUUSDm|4H|AT|AT|LS|E200|XTL|S2"): "XAUUSDm|4H|AT|AT|LS|E200|X0|S2",
        ("SNP-M against its F0 x X0 x S2 row", "XAUUSDm|1D|PS|SNP-M|LO|F0|XP|SP"): "XAUUSDm|1D|PS|SNP|LO|F0|X0|S2",
        ("SMB-X1 against its F0 x X0 x S2 row", "BTCUSDm|1H|SMB|SMB-X1|LS|F0|XP|SP"): "BTCUSDm|1H|SMB|SMB|LS|F0|X0|S2",
        ("LO against LS", "XAUUSDm|1D|AT|AT|LO|ADX20|X0|S2"): "XAUUSDm|1D|AT|AT|LS|ADX20|X0|S2",
        ("AG-PPST against F0", G_COMBO): "XAUUSDm|4H|PMAX|PMAX|LS|F0|X0|S2",
        ("AG-PPST against K", G_COMBO): "XAUUSDm|4H|PMAX|PMAX|LS|D50|X0|S2",               # PMAX's K is D50
        ("AG-PPST against ADX20 (two trend lines)", G_COMBO): "XAUUSDm|4H|PMAX|PMAX|LS|ADX20|X0|S2",
        ("HF200 against E200", "XAUUSDm|4H|COMBO|VS-T|LO|HF200|X0|S2"): "XAUUSDm|4H|VST|VS-T|LO|E200|X0|S2",
        ("XAT against X0", "BTCUSDm|4H|COMBO|SNP|LS|F0|XAT|S2"): "BTCUSDm|4H|PS|SNP|LS|F0|X0|S2",
        ("XM2 against X0", "XAUUSDm|4H|COMBO|ST|LS|F0|XM2|S2"): "XAUUSDm|4H|ST|ST|LS|F0|X0|S2",
        ("FR against F0", "XAUUSDm|4H|COMBO|SMB|LO|FR|X0|S2"): "XAUUSDm|4H|SMB|SMB|LO|F0|X0|S2",
        ("STH against D50", "XAUUSDm|4H|SMB|SMB|LS|STH|X0|S2"): "XAUUSDm|4H|SMB|SMB|LS|D50|X0|S2",
    }
    for k, v in want.items():
        assert got.get(k) == v, k
    two = [v for c, v in got if c in ("STH against E200", "STH against ADX20", "STH against D50")]
    assert two and {C.parse_id(v).tf for v in two} == {"4H"}             # claim 66's set: the 4H STH rows only
    assert (p["first"] != p["against"]).all() and not (p.symbol == FX).any()     # the claim markets have no d or v
    lack = set(unmatched["first"])
    assert "XAUUSDm|4H|RMI|RMI|LS|O50|X0|S2" in lack and "XAUUSDm|4H|PS|SNP-M|LS|F0|XP|SP" in lack   # no ST partner
    lo = p[p.comparison == "LO against LS"]
    assert len(lo) == int((stub.grid[stub.grid.symbol.isin(S.SYMBOLS)].side == "LO").sum())


def test_the_exam_has_two_legs_and_four_words():
    assert R.exam_word(*R.exam_legs(1.0, 0.5, 2.0, 2.0, False)) == "passes"              # both inclusive
    assert R.exam_word(*R.exam_legs(1.0, 0.49, 2.0, 1.0, False)) == "beats Supertrend, but loses"
    assert R.exam_word(*R.exam_legs(1.0, 0.8, 0.9, 1.0, False)) == "makes money, but no better than Supertrend"
    assert R.exam_word(*R.exam_legs(0.0, 0.8, 0.5, 1.0, False)) == "fails"               # net > 0 strictly
    assert R.exam_word(*R.exam_legs(5.0, np.nan, 3.0, 1.0, False)) == "beats Supertrend, but loses"
    assert R.exam_legs(5.0, 1.0, np.nan, -0.1, False) == (True, True)    # no R14 per year (no trades): 0
    assert R.exam_word(*R.exam_legs(5.0, 1.0, -9.0, np.nan, True)) == "passes"          # its own matched row
    assert R.exam_word(*R.exam_legs(-5.0, 1.0, 9.0, np.nan, True)) == "fails"


def test_the_notes_beside_the_words():
    """11 item 9's note only: 3.5's weaker merge check is the exam's own e0 label (labels_of), not added again."""
    assert R.notes_of(G_ST) == []
    assert R.notes_of("XAUUSDm|4H|SMB|SMB-X1|LS|F0|XP|SP") == [R.ADJACENT]
    assert R.notes_of("XAUUSDm|4H|SMB|SMB-X3|LS|F0|XP|SP") == [R.ADJACENT]
    assert R.notes_of("XAUUSDm|1H|PS|SNP-X|LO|F0|X0|S2") == [R.ADJACENT]
    assert R.notes_of("XAUUSDm|4H|COMBO|SNP|LS|HF200|X0|S2") == [R.ADJACENT]       # PS's signal in COMBO
    assert R.notes_of(B_SMB) == []


def test_a_claims_word_on_a_market_is_8_1s():
    assert R.claim_word(["holds", "holds"]) == "holds"
    assert R.claim_word(["holds", "consistent (within noise)"]) == "holds or is consistent (within noise)"
    assert R.claim_word(["holds", "does not hold"]) == "holds in part"
    assert R.claim_word(["consistent (within noise)", "does not hold"]) == "holds in part"
    assert R.claim_word(["does not hold", "cannot be tested here (x)"]) == "does not hold"
    assert R.claim_word(["cannot be tested here (no BNB)"]) == "cannot be tested here"
    assert R.claim_word(["holds", "not computed"]) == "not computed"


def test_each_familys_best_row(stub):
    q = R.read_qualification(stub.dir)
    fb = R.family_best(q).set_index(["symbol", "family"])
    assert fb.at[(GOLD, "VST"), "vid"] == G_VST and fb.at[(GOLD, "VST"), "role"] == "vst-information-champion"
    assert fb.at[(GOLD, "COMBO"), "vid"] == G_COMBO and fb.at[(GOLD, "PMAX"), "vid"] == G_PMAX
    best = fb.loc[(BTC, "PMAX")]
    assert best.role == "not qualifying"
    pool = q[(q.symbol == BTC) & (q.family == "PMAX") & (q.status_7_2 == "selectable") & (q.duplicate_of == "")
             & ~q.not_ranked]
    assert best.vid == SEL.rank_order(pool)[0]
    assert fb.at[(BTC, "VST"), "role"] == "not qualifying"              # BTC has no VST information champion
    assert q.set_index("vid").at[fb.at[(BTC, "VST"), "vid"], "status_7_2"] == "VST information"
    assert fb.at[(GOLD, "ST"), "vid"] == G_ST and not (fb.vid == "none").any()


def test_the_caveats_are_the_plans_own_sentences_and_name_no_date_before_2021():
    plan = (ROOT / "backtest_results" / "tradeiq_supertrend" / "PREREG.md").read_text(encoding="utf-8")
    flat = re.sub(r"\s+", " ", plan.replace("`", "").replace("**", ""))
    for sec, text in R.CAVEATS:
        assert not PRE_2021.search(text), text
        for piece in text.split("[...]"):
            piece = piece.strip(" .")
            assert piece and piece in flat, (sec, piece)
    for sentence in (R.EDGE_OVER_BH, R.NO_EDGE_OVER_BH, R.CLEAN_TEST_AGAINST,       # 7.7's and 7.6's words
                     R.COST_CLAIMS_NOTE.strip(" ."), R.REMAIN_WORDS, R.MT_BEST):   # 4.3's two sentences; 3.7, 7.9
        assert sentence in flat, sentence
    assert "A" + R.WAIVER_RULE[1:] in flat                              # 3.7's sentence, beside the champions
    # 9.1: "the caveats (power, 7.8; the soft leaks and unclean windows, 11)", and 3.2's pre-2021 windows
    assert {"7.8", "3.2", "11 item 1", "11 item 2", "11 item 3", "11 item 11", "11 item 12"} <= {s for s, _t in
                                                                                             R.CAVEATS}


def test_the_page_contract_is_compare_pages():
    tree = ast.parse((ROOT / "backtesting" / "research" / "compare_page.py").read_text(encoding="utf-8"))
    lists = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("SERIES_COLS", "SERIES_OPT", "METRICS_COLS", "METRICS_OPT"):
                lists[node.targets[0].id] = ast.literal_eval(node.value)
    assert R.SERIES_COLS == tuple(lists["SERIES_COLS"] + lists["SERIES_OPT"])
    assert R.METRICS_COLS == tuple(lists["METRICS_COLS"] + lists["METRICS_OPT"])


def _sibling(name: str):
    try:
        return importlib.import_module(f"backtesting.research.{name}")
    except Exception as e:                       # noqa: BLE001 - a sibling being written may not import yet
        pytest.skip(f"{name} does not import ({type(e).__name__}): its names cannot be compared")


def test_the_file_names_and_words_are_the_sibling_modules():
    ex = _sibling("tradeiq3_exam")
    assert (ex.FILES["exam"], ex.FILES["base"], ex.FILES["results"]) == (R.EXAM_CSV, R.BASE_RATE, R.EXAM_RESULTS)
    assert (ex.FILES["bh"], ex.FILES["checks"]) == (R.EXAM_BH, R.EXAM_CHECKS)
    # the exam's every-row results of one window (its window_file) on each exam and re-score window it writes
    assert set(R.EXAM_WINDOWS) == set(ex.EXAM_WINDOWS[GOLD]) | set(ex.RESCORE_WINDOWS) >= set(ex.EXAM_WINDOWS[BTC])
    assert {w: ex.window_file(w) for w in R.EXAM_WINDOWS} == R.EXAM_WINDOW_FILES
    assert set(R.EVERY_ROW_FILES) <= set(R.SEALED_FILES) and not set(R.EVERY_ROW_FILES) & set(R.SEALED_READ)
    assert {w: ex._rescore_files(w)["rows"] for w in ex.RESCORE_WINDOWS} == R.RESCORE_FILES
    assert (ex.PASSES, ex.BEATS, ex.MAKES, ex.FAILS) == R.EXAM_WORDS and ex.ROLE_MATCHED == R.ROLE_MATCHED
    assert (ex.NULL_WINDOW, ex.NULL_GOLD_BOTH, ex.EXAM_MIN_PDD) == (R.NULL_WINDOW, R.NULL_GOLD_BOTH, R.EXAM_MIN_PDD)
    assert ex.VOID == R.VOID and set(ex.REQUIRED) == set(S.SYMBOLS) and ex.REQUIRED == R.REQUIRED
    assert (ex.EXAM_PASS, ex.EXAM_REMAIN) == R.PASS_VERDICTS
    assert (ex.EXAM_FAIL, ex.EXAM_NONE) == (R.EXAM_FAIL, R.EXAM_NONE) and R.EXAM_NONE not in R.PASS_VERDICTS
    assert ex.exam_verdict(BTC, {"e1": "not examinable (data)"}) == R.EXAM_NONE                 # 3.7, as the check
    assert ex.exam_verdict(GOLD, {"e1": "passes", "e2": "not examinable (data)"}) == R.EXAM_REMAIN  # reads them
    assert ex.WEAK_MERGE == R.EXAM_WEAK_MERGE                            # 3.5 Part 2: the exam's own e0 label
    assert set(ex.DATA_FILES) == set(DATA.FILES.values())                # the files a re-score leaves uncompared
    cl = _sibling("tradeiq3_claims")
    assert (cl.CLAIMS_CSV, cl.CLAIMS_E1_CSV, cl.WORDS_CSV, cl.ALL_TRADES) == (R.CLAIMS_CSV, R.CLAIMS_E1_CSV,
                                                                           R.CLAIMS_WORDS, R.ALL_TRADES)
    assert (cl.HOLDS, cl.CONSISTENT, cl.NOT_HOLD, cl.CANNOT, cl.HOLDS_OR_CONSISTENT, cl.IN_PART, cl.NOT_COMPUTED,
            cl.NO_VERDICT) == (R.HOLDS, R.CONSISTENT, R.NOT_HOLD, R.CANNOT, R.HOLDS_OR_CONSISTENT, R.IN_PART,
                               R.NOT_COMPUTED, R.NO_VERDICT)
    sec = _sibling("tradeiq3_secondary")
    assert (sec.PAIRS_FILE, sec.WORDS_FILE, sec.UNMATCHED_FILE, sec.MT_FILE, sec.CUMULATIVE_FILE, sec.PLACEBO_FILE,
            sec.TRANSFER_FILE, sec.TRANSFER_VERDICTS_FILE) == (R.COMPARISONS, R.COMPARISONS_WORDS,
                                                               R.COMPARISONS_UNMATCHED, R.MT_FILE, R.CUMULATIVE_FILE,
                                                               R.PLACEBO_FILE, R.TRANSFER_FILE, R.TRANSFER_VERDICTS)
    assert sec.WORDS == R.WORDS and sec.KIND_EMA.startswith("the EMA")
    assert (sec.C1_WORDS[0], sec.C1_WORDS[2]) == (R.C1_WORDS[0], R.C1_WORDS[2])   # C1's second word: the next test
    assert set(sec.KINDS) == set(R.KIND_ORDER)                           # the kinds the tables order by 9.1's list
    assert sec.GENERALISE_MIN == R.TRANSFER_MIN                          # 7.10: 4 of the 6 markets (4 of 5)
    assert set(sec.FROZEN_INPUTS).isdisjoint(DATA.FILES.values())        # secondary compares no DATA.md file either
    # 7.9: the words and settings of the secondary's two files, which the report reads and checks (it computes none)
    assert (sec.MT_SPA, sec.MT_DSR, sec.MT_BEST, sec.MT_WINDOW) == (R.MT_SPA, R.MT_DSR, R.MT_BEST, R.MT_WINDOW)
    assert (sec.CUM_THIS, sec.CUM_TOTAL, sec.CUM_BOTH, sec.NOT_COUNTED) == (R.CUM_THIS, R.CUM_TOTAL, R.CUM_BOTH,
                                                                            R.NOT_COUNTED)
    assert tuple(u for u, _sel in sec.UNIVERSES) == R.MT_UNIVERSES and tuple(sec.BENCHMARKS) == R.MT_BENCHMARKS
    assert dict(R.MT_SETTINGS) == {"B": sec.SPA_RESAMPLES, "block": sec.SPA_BLOCK, "seed": sec.SPA_SEED}
    assert set(R.MT_NEEDS) <= set(sec.MT_COLUMNS) and set(R.CUM_NEEDS) <= set(sec.CUM_COLUMNS)
    assert not any(hasattr(R, n) for n in ("multiple_testing", "cumulative_count", "expected_max_sr", "dsr",
                                           "spa_pvalues", "bootstrap_pvalues"))     # 7.9 is computed there only
    acc = _sibling("tradeiq3_accounts")
    assert acc.SID == R.SID and acc.ALL_WINDOWS == R.OPEN_PAGE_WINDOWS


def test_c1s_words_are_the_plans_in_both_modules():
    """7.12 renames only C1's first word ("For C1, 'helps' reads 'the EMA does better than the SMA'"), so its second is
    'does not help', as the report holds it. tradeiq3_secondary still writes its own reading ('the EMA does not do
    better than the SMA'): until that is settled before run (its C1_WORDS changed to the plan's, or the owner's choice
    logged in DEVIATIONS.md and the report's C1_WORDS set to it), this pin is an expected failure, shown as such."""
    sec = _sibling("tradeiq3_secondary")
    assert R.C1_WORDS == ("the EMA does better than the SMA", "does not help", "mixed")
    if tuple(sec.C1_WORDS) != R.C1_WORDS:
        pytest.xfail(f"tradeiq3_secondary.C1_WORDS[1] is {sec.C1_WORDS[1]!r}, not 7.12's 'does not help' (to be "
                     "settled before run)")
    assert tuple(sec.C1_WORDS) == R.C1_WORDS


# ───────────────────────────── the report on the stub study ─────────────────────────────

def test_the_stub_selection_is_the_designed_one(stub):
    q = R.read_qualification(stub.dir)
    assert SEL.roles_of(q) == ROLES
    assert set(q[q.qualifies].vid) == set(QUALIFY)
    assert set(q[q.duplicate_of != ""].rule) == {"ST-PINE"}
    assert set(q[q.status_7_2 == "not examinable"]["filter"]) == {"E200"}


def test_before_both_freezes_the_report_reads_the_run_windows_and_what_is_computed_on_them(folders):
    t = run_report(folders)
    md = tables(folders)
    assert not PRE_2021.search(md)
    for k in R.OUT_FILES.values():
        assert (folders.study / k).exists()
    assert "would-be champions" in md and "Not computed yet (the exam runs after both freezes" in md
    for what in ("tradeiq3_exam's base_rate.csv", "the claims are computed with the exam",
                 "tradeiq3_secondary's `transfer`", "tradeiq3_secondary's `compare`", "`multiple-testing`"):
        assert what in md, what
    assert set(t["compare"].window) == {"5y", "1y"}                       # 8y and new hold the sealed windows
    assert "study 4 (this study)" in md and "Not exported yet" in md and "Round 2's FINALISTS.md: not frozen" in md
    c = t["counts"].set_index(["symbol", "family"])
    assert int(c.at[(GOLD, "all"), "rows"]) == int((folders.grid.symbol == GOLD).sum())
    assert int(c.at[(GOLD, "ST"), "duplicates"]) == 6 and c.at[(GOLD, "PMAX"), "champion"] == G_PMAX
    assert int(c.at[(GOLD, "all"), "qualifiers"]) == 6 and int(c.at[(BTC, "all"), "qualifiers"]) == 2
    assert c.at[(GOLD, "VST"), "vst_information_champion"] == G_VST and c.at[(GOLD, "VST"), "champion"] == "none"
    assert int(c.at[(FX, "all"), "claim-market information"]) == 4
    g = folders.grid
    e200_1d = (g.symbol == GOLD) & (g.tf == "1D") & (g["filter"] == "E200") & (g.status == "eligible")
    assert int(c.at[(GOLD, "all"), "not_examinable"]) == int(e200_1d.sum()) > 0      # data_rows.csv's warm-up rows
    assert not len(t["exam"]) and not len(t["checks"])
    assert "None yet: the files they check do not exist." in md
    heads = [x for x in md.splitlines() if x.startswith("## ")]
    assert [h.split(".")[0] for h in heads[:-1]] == [f"## {i}" for i in range(1, len(heads))]
    assert heads[-1] == "## Files"


def test_before_both_freezes_the_comparisons_and_multiple_testing_are_read_and_checked(folders):
    write_secondary_open(folders, folders.grid)
    t = run_report(folders)
    md = tables(folders)
    assert not PRE_2021.search(md)
    assert "A filter against no filter (7.12)" in md and "**the EMA does better than the SMA**" in md
    assert "E200 against F0" in md and "tf 4H" in md and "The question: does E200 help?\n" in md
    words = check_of(t, "comparisons_words.csv's words")
    assert not words["result"] and words["detail"] == ("a filter against no filter, E200 against F0, symbol+tf "
                                                       "XAUUSDm: 'mixed', 7.12's rule 'does not help'")
    pairs = check_of(t, "comparisons.csv's pairs")
    assert not pairs["result"] and "1 pairs only here" in pairs["detail"]
    assert f"1 only in comparisons.csv, e.g. [('{G_PMAX}', '{B_RMI}')]" in pairs["detail"]
    wins = check_of(t, "the d and v wins of comparisons.csv")
    assert not wins["result"] and wins["detail"].endswith("(d win_net)") and ";" not in wins["detail"]
    assert "**3 check(s) differ:**" in md and "**DIFFERS**" in md
    assert "SPA and Reality Check" in md and "0.410" in md and "total (a lower bound)" in md
    assert "Rows of a comparison without a counterpart" in md
    for start in MT_CHECKS:                                              # 7.9's files, as the secondary writes them
        assert check_of(t, start)["result"], check_of(t, start)
    assert "the report computes none of 7.9 and checks both files" in md


MT_CHECKS = ("multiple_testing.csv holds 7.9's tests", "multiple_testing.csv's rows, duplicates and N",
             "multiple_testing.csv's deflated Sharpe lines", "cumulative_count.csv's totals")


def test_multiple_testing_and_the_cumulative_count_are_checked_and_never_computed(folders):
    """7.9 is tradeiq3_secondary's alone: the report reads its two files and checks them against 7.9's settings and
    the study's own files. Each check lists what this test breaks in them, and nothing else."""
    write_secondary_open(folders, folders.grid)
    mt = pd.read_csv(folders.study / R.MT_FILE, dtype=str, keep_default_na=False)
    at = lambda s, role: mt.index[(mt.symbol == s) & (mt.role == role)][0]          # noqa: E731
    spa = mt.index[(mt.symbol == GOLD) & (mt.test == R.MT_SPA)]
    n_st = int(mt.at[spa[1], "N"])
    mt.loc[spa[0], "B"] = "4000"                                         # not 7.9's 5,000 resamples
    mt.loc[spa[1], "N"] = str(n_st + 1)                                  # a row too many against Supertrend
    mt.loc[spa[1], "duplicates"] = "0"                                   # the six ST-PINE duplicates not counted
    gold_best, btc_best = mt.at[at(GOLD, R.MT_BEST), "vid"], mt.at[at(BTC, R.MT_BEST), "vid"]
    mt.loc[at(GOLD, R.MT_BEST), "var_sr_trials"] = "0.5"                 # not the rows counted once's variance
    mt.loc[at(GOLD, "would-be finalist 1"), "sr_w_raw"] = "0.123"        # not results_run.csv's
    mt.loc[at(BTC, R.MT_BEST), ["skew_w", "universe"]] = ["9.0", R.MT_UNIVERSES[1]]
    mt.loc[at(BTC, "would-be finalist 2"), "var_sr_null"] = "0.5"        # not 1 / (T - 1)
    b_spa = mt.loc[mt.index[(mt.symbol == BTC) & (mt.test == R.MT_SPA)][0]].to_dict()
    extra = [{**b_spa, "test": "bootstrap"}, {**b_spa, "universe": "the eligible rows"}]      # neither 7.9's
    mt.loc[mt.index[(mt.symbol == BTC) & (mt.test == R.MT_SPA)][0], "T_weeks"] = str(MT_WEEKS - 1)
    mt = pd.concat([mt.drop([spa[3], at(GOLD, "would-be finalist 2")]), pd.DataFrame(extra)], ignore_index=True)
    D.write_csv(mt, folders.study / R.MT_FILE)
    cum = pd.read_csv(folders.study / R.CUMULATIVE_FILE, dtype=str, keep_default_na=False)
    total = (cum.study == R.CUM_TOTAL) & (cum.symbol == GOLD)
    cum.loc[total, "count"] = "1"                                        # not its counts summed (nor both's part)
    cum.loc[(cum.study == R.CUM_TOTAL) & (cum.symbol == BTC), "status"] = "read"     # round 2's count is missing
    cum.loc[(cum.study == R.CUM_THIS) & (cum.symbol == BTC), "count"] = "5"      # (so its total is not its sum)
    cum.loc[total, "best_vid"] = PINE                                    # a duplicate: never the best row
    cum = cum[cum.study != "backtest_results/sweeps/"]
    D.write_csv(cum, folders.study / R.CUMULATIVE_FILE)
    t = run_report(folders)
    q = R.read_qualification(folders.study)
    g = q[q.symbol == GOLD]
    tests = check_of(t, MT_CHECKS[0])
    assert not tests["result"] and tests["detail"].split("; ") == [
        f"{GOLD}: 0 lines of the SPA over the selectable rows (information) against the matched Supertrend row "
        "(information)", f"{GOLD}: B 4000, 5000, 7.9's 5000", f"{BTC}: a test 'bootstrap' that 7.9 does not name",
        f"{BTC}: an SPA over the eligible rows against flat, which 7.9 does not name",
        f"{BTC}: T_weeks {MT_WEEKS - 1}, {MT_WEEKS}: not one number of weeks",
        f"{BTC}: a deflated Sharpe over another universe than every row run on the symbol (7.9: N is every row)"]
    counts = check_of(t, MT_CHECKS[1])
    what = f"{GOLD} SPA over every row run on the symbol against the matched Supertrend row (information)"
    assert not counts["result"] and counts["detail"] == (
        f"{what}: rows {len(g)}, duplicates 0; qualification.csv's {len(g)}, 6; {what}: N {n_st + 1}, {n_st} by "
        "qualification.csv")
    ds = check_of(t, MT_CHECKS[2])
    assert not ds["result"] and ds["detail"].split("; ") == [
        f"{GOLD}: the finalists' lines ['{G_PMAX}', '{G_ST}'], the would-be ['{G_PMAX}', '{G_PPST}', '{G_ST}']",
        f"{GOLD} deflated Sharpe of {R.MT_BEST} ({gold_best}): var_sr_trials",
        f"{GOLD} deflated Sharpe of would-be finalist 1 ({G_PMAX}): sr_w_raw",
        f"{BTC} deflated Sharpe of {R.MT_BEST} ({btc_best}): skew_w",
        f"{BTC} deflated Sharpe of would-be finalist 2 ({B_SMB}): var_sr_null"]
    cu = check_of(t, MT_CHECKS[3])["detail"].split("; ")
    n_btc = int((folders.grid.symbol == BTC).sum()) - int((~q.mt_once[q.symbol == BTC]).sum())   # its 6 ST-PINE
    assert not check_of(t, MT_CHECKS[3])["result"] and len(cu) == 7, cu
    assert cu[0] == "7.9's sweeps/ not listed as not counted"
    assert cu[1].startswith(f"{GOLD}: the total 1, its counts summed ")
    assert cu[2].startswith(f"{GOLD}: the total's best row {PINE} (T {MT_WEEKS}), multiple_testing.csv's ")
    assert cu[3].startswith(f"{BTC}: the total ") and "its counts summed" in cu[3]
    assert cu[4] == f"{BTC}: a count is missing and the total is marked read (7.9: a lower bound)"
    assert cu[5] == f"{BTC}: this study's count [5.0], grid.csv's rows counted once {n_btc}"
    assert cu[6].startswith("the total of both symbols ")
    assert "**7 check(s) differ:**" in tables(folders)                  # 7.12's 3 (the stub's) and 7.9's 4


def weekly_stub(f, weeks: int = 30) -> None:
    """weekly_run.csv.gz (seeded dv weekly P/L at x1.0 for every gold and BTC row) and results_run.csv's dv sr_w_raw,
    sharpe_w, skew_w and kurt_w made from it, as study 1's metrics compute them (ddof 1; Pearson's kurtosis)."""
    q = R.read_qualification(f.study)
    rng = np.random.default_rng(20261130)
    start = S.s_of("2021-01-02")
    days = [str(S.utc(start + 7 * 86400 * k)) for k in range(weeks)]
    pnl = {v: np.round(rng.normal(0.3, 2.0, weeks), 6) for v in q.vid}
    D.write_csv(pd.DataFrame([{"vid": v, "window": "dv", "week_start": w, "pnl": x, "pnl_x15": x - 0.1,
                               "pnl_x2": x - 0.2} for v, xs in pnl.items() for w, x in zip(days, xs)]),
                f.study / D.WEEKLY_FILE)
    res = pd.read_csv(f.study / D.RESULTS_FILE, dtype=str, keep_default_na=False)
    for i in res.index[(res.window == "dv") & res.vid.isin(set(pnl))]:
        x = pnl[res.at[i, "vid"]]
        sr = float(np.mean(x) / np.std(x, ddof=1))
        s = pd.Series(x)
        res.loc[i, ["sr_w_raw", "sharpe_w", "skew_w", "kurt_w"]] = [repr(sr), repr(sr * math.sqrt(52.0)),
                                                                     repr(float(s.skew())), repr(float(s.kurt() + 3))]
    res.to_csv(f.study / D.RESULTS_FILE, index=False)


def test_the_checks_agree_with_the_secondary_modules_own_multiple_testing(folders, tmp_path):
    """tradeiq3_secondary's own multiple_testing (7.9's 5,000 resamples) and cumulative_count on the stub: the report's
    four checks agree with what it wrote; with other resamples (a test's 50) the settings check lists them, and only
    it."""
    sec = _sibling("tradeiq3_secondary")
    weekly_stub(folders)
    root = tmp_path / "results"
    (root / "tradeiq_rsi").mkdir(parents=True)
    pd.DataFrame({"symbol": [GOLD, BTC], "N": [336, 414]}).to_csv(root / "tradeiq_rsi" / "multiple_testing.csv",
                                                                  index=False)
    (root / "improve").mkdir()
    for b_ in (sec.SPA_RESAMPLES, 50):
        mt = sec.multiple_testing(folders.study, B_=b_, log=quiet)
        D.write_csv(mt, folders.study / R.MT_FILE)
        D.write_csv(sec.cumulative_count(folders.study, root, mt), folders.study / R.CUMULATIVE_FILE)
        t = run_report(folders)
        for start in MT_CHECKS[1:]:
            assert check_of(t, start)["result"], check_of(t, start)
        c = check_of(t, MT_CHECKS[0])
        assert c["result"] == (b_ == 5000), c
        if b_ != 5000:
            assert c["detail"] == f"{GOLD}: B 50, 7.9's 5000; {BTC}: B 50, 7.9's 5000"
    md = tables(folders)
    assert R.MT_BEST in md and "the selectable rows (information)" in md and R.CUM_TOTAL in md


def test_before_both_freezes_a_sealed_file_refuses_the_report(folders):
    for name in ("exam.csv", "base_rate.csv", "claims_words.csv", "transfer.csv", "placebo.csv", "rescore_fwd-1.csv",
                 "results_exam.csv", "results_e1.csv", "results_e2.csv", "results_e0.csv", "results_fwd.csv",
                 "results_fwd-1.csv", "results_fwd-2.csv"):                # the exam's every-row results too
        (folders.study / name).write_text("vid,window\n", encoding="utf-8")
        with pytest.raises(S.SealedError, match="sealed"):
            run_report(folders)
        (folders.study / name).unlink()
    write_secondary_open(folders, folders.grid, e_columns=True)          # e1 counts: after both freezes only
    with pytest.raises(S.SealedError, match="e1 and e2 columns"):
        run_report(folders)
    write_secondary_open(folders, folders.grid)
    write_compare(folders.compare, sealed=True)                           # this study's 8y and new before the exams
    with pytest.raises(S.SealedError, match="pre-2021"):
        run_report(folders)
    assert not (folders.study / R.REPORT_MD).exists()                     # nothing written by a refused report


@pytest.mark.parametrize("window", ["new", "8y", "e1", "fwd", "full"])
def test_before_both_freezes_this_studys_export_with_any_sealed_window_refuses_the_report(folders, window):
    """7.11's pre-2021 gate (3.6): an export of this study holding any one window outside the open span refuses the
    report before both freezes, each on its own (so that no single window can be let through unnoticed); the open
    windows alone do not."""
    write_compare(folders.compare, sealed=True, sid_windows=("5y", "1y", window))
    with pytest.raises(S.SealedError, match="pre-2021"):
        run_report(folders)
    assert not (folders.study / R.REPORT_MD).exists()
    write_compare(folders.compare, sealed=True, sid_windows=("5y", "1y"))
    t = run_report(folders)
    assert set(t["compare"].window) == {"5y", "1y"} and R.SID in set(t["compare"].source)


def test_after_both_freezes_the_exams_every_row_results_are_not_read(folders):
    """results_exam.csv and results_<w>.csv (tradeiq3_exam's every-row results, its window_file) are files of the
    sealed windows: named by the guard, and not read after both freezes either (the tables print exam.csv's champion
    lines and base_rate.csv's shares). Files that could not be parsed change nothing."""
    write_sealed(folders)
    before = run_report(folders)
    for name in R.EVERY_ROW_FILES:
        (folders.study / name).write_bytes(b'"\x00 not a csv,\n"unclosed')
    inp = R.read_inputs(folders.study, modules={})
    assert inp.sealed_open and not set(inp.files) & set(R.EVERY_ROW_FILES)
    assert R.DATA_STATUS in inp.files and R.EXAM_CSV in inp.files
    after = run_report(folders)
    assert after["checks"].equals(before["checks"]) and after["exam"].equals(before["exam"])


def test_a_frozen_study_without_round_2s_freeze_stays_sealed(folders):
    freeze_both(folders)
    (folders.round2 / "FINALISTS.md.sha256").write_text("0" * 64 + "  FINALISTS.md\n")
    assert not S.both_frozen()
    (folders.study / "exam.csv").write_text("vid,window\n", encoding="utf-8")
    with pytest.raises(S.SealedError):
        run_report(folders)


def test_a_folder_other_than_the_guards_stays_sealed_without_its_own_freeze(folders, tmp_path):
    freeze_both(folders)                                                  # the guard's two folders are frozen
    other = tmp_path / "other"
    shutil.copytree(folders.study, other, ignore=shutil.ignore_patterns("FINALISTS.md*"))
    (other / "exam.csv").write_text("vid,window\n", encoding="utf-8")
    with pytest.raises(S.SealedError, match="this folder's FINALISTS.md is not frozen"):
        R.report(other, folders.compare, modules={}, log=quiet)


def test_after_both_freezes_the_exam_words_verdicts_labels_and_notes(folders):
    write_sealed(folders)
    t = run_report(folders)
    ex = t["exam"]
    assert set(ex.role) == {"finalist", "champion", "vst-information-champion"}        # no matched row line
    word = {(r.vid, r.window): r.word for r in ex.itertuples(index=False)}
    assert word[(G_COMBO, "e1")] == "beats Supertrend, but loses" and word[(G_PPST, "fwd-1")] == "fails"
    verdict = {(r.vid, r.window): r.verdict for r in ex.itertuples(index=False)}
    assert verdict[(G_PMAX, "e1")] == "passes the exam"
    assert verdict[(G_PPST, "e1")] == "passes the exam; the only clean test went against it (fwd-1)"
    assert verdict[(G_ST, "e2")] == "fails the exam"                       # a failed finalist is proposed for nothing
    assert verdict[(G_COMBO, "e1")] == "fails the exam"                    # a champion, no finalist: no demo
    assert verdict[(B_SMB, "e1")] == "void (look-ahead)"                   # void: proposed for nothing
    assert verdict[(B_RMI, "e1")] == "passes the exam"
    row = ex.set_index(["vid", "window"])
    merge = R.EXAM_WEAK_MERGE
    assert row.at[(G_ST, "e0"), "notes"] == "" and row.at[(G_ST, "e0"), "labels"] == f"short window; {merge}"
    assert row.at[(G_PMAX, "e1"), "labels"] == "matched row not clean; soft leak (idea); thin"   # labels_of's
    assert row.at[(G_ST, "e1"), "labels"] == "not a clean test" and row.at[(G_PPST, "fwd-1"), "labels"] == \
        "short window"
    assert row.at[(G_ST, "e1"), "bh_max_dd"] == 300.0 and row.at[(G_ST, "e1"), "bh_net"] == 300.0     # 7.7
    assert row.at[(G_ST, "e0"), "years"] == pytest.approx(_years("e0", GOLD))                          # 7.6
    assert row.at[(G_ST, "e1"), "against_bh"] == "evidence of an edge over holding the market"         # 1.2 > 1.0
    assert row.at[(G_PPST, "e1"), "against_bh"] == "the pass does not tell the two apart"             # 0.9 < 1.0
    assert row.at[(G_COMBO, "e1"), "against_bh"] == ""                     # only a pass is read against buy-and-hold
    assert row.at[(G_PPST, "e1"), "matched_r14_per_year"] == 4.0 and row.at[(G_ST, "e1"), "net_x0"] == 220.0
    assert row.at[(G_ST, "e1"), "net_clean"] == 199.0 and row.at[(G_ST, "e1"), "dropped_hole_clean"] == 1
    assert row.at[(G_PPST, "fwd-1"), "source"] == "rescore_fwd-1.csv"
    c = check_of(t, "the exam's words")
    assert not c["result"] and c["detail"] == (f"{G_COMBO} on e0 (exam.csv): 'passes', 7.6's rule on its numbers "
                                               "'fails'")
    assert check_of(t, "every examinable e0 line's labels")["result"]        # labels_of writes it on every e0 line
    md = tables(folders)
    assert "The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R" in md
    assert "Information beside the words (7.6): gross of spread" in md
    assert "the frozen champions (FINALISTS.md)" in md
    assert "both studies are frozen: the sealed windows' files are read" in md
    cells = table_rows(md, "B&H max DD")
    st_e1, = [r for r in cells if r["Row"] == f"`{G_ST}`" and r["Window"] == "e1"]
    assert (st_e1["B&H net"], st_e1["B&H max DD"], st_e1["B&H P/DD"]) == ("$300", "$300", "1.00")
    st_e2, = [r for r in cells if r["Row"] == f"`{G_ST}`" and r["Window"] == "e2"]
    assert (st_e2["B&H net"], st_e2["B&H max DD"], st_e2["B&H P/DD"]) == ("$40", "$200", "0.20")   # 7.7: all three
    rmi_e1, = [r for r in cells if r["Row"] == f"`{B_RMI}`" and r["Window"] == "e1"]
    assert (rmi_e1["B&H net"], rmi_e1["B&H max DD"], rmi_e1["Years"]) == ("$80", "$100", f"{_years('e1', BTC):.2f}")
    e0 = [r for r in cells if r["Window"] == "e0"]
    assert len(e0) == 5 and {r["Years"] for r in e0} == {f"{_years('e0', GOLD):.2f}"}     # gold's five champions
    assert all(r["Labels and notes"].count(merge) == 1 for r in e0)       # 3.5's sentence once, the exam's own
    assert {r["Years"] for r in cells if r["Window"] == "fwd-1"} == {"0.10"}


def test_an_e0_word_without_the_weaker_merge_check_is_listed(folders):
    """3.5 Part 2 ("said wherever e0 or T0 is reported"): the exam writes 'the weaker merge check (7 days)' among the
    labels of every e0 word; an examinable e0 line without it is listed by the report's check."""
    write_sealed(folders)
    ex = pd.read_csv(folders.study / R.EXAM_CSV, dtype=str, keep_default_na=False)
    at = (ex.vid == G_PPST) & (ex.window == "e0")
    ex.loc[at, "labels"] = "short window"
    D.write_csv(ex, folders.study / R.EXAM_CSV)
    t = run_report(folders)
    c = check_of(t, "every examinable e0 line's labels")
    assert not c["result"] and c["detail"] == f"{G_PPST} (exam.csv)"
    assert "**7 check(s) differ:**" in tables(folders)


WAIVED_LEAD = ("**The data rule's waived windows (3.7: a required window that is not examinable (data) cannot be "
               "passed):**")


def write_waived(f, windows) -> None:
    """DATA.md part 2's data_rows.csv and data_status.csv as tradeiq3_data writes them when the data rule leaves
    ``windows`` ({symbol: windows}) not examinable (data) (window_data_fail True; its row_status then lists them in
    required_waived on every row of the symbol, reading 15), from the stub's own rows."""
    rows = data_rows(f.grid)
    hit = np.array([w in windows.get(s, ()) for s, w in zip(rows.symbol, rows.window)], bool)
    rows["window_data_fail"] = [str(x) for x in hit]
    rows.loc[hit, ["examinable", "reason", "word"]] = ["False", "data", "not examinable (data)"]
    rows.to_csv(f.study / DATA.FILES["rows"], index=False)
    DATA.row_status(rows).astype(object).where(lambda x: pd.notna(x), "").astype(str).to_csv(
        f.study / DATA.FILES["status"], index=False)


def set_verdicts(f, verdicts) -> None:
    ex = pd.read_csv(f.study / R.EXAM_CSV, dtype=str, keep_default_na=False)
    for vid, v in verdicts.items():
        ex.loc[ex.vid == vid, "verdict"] = v
    D.write_csv(ex, f.study / R.EXAM_CSV)


def test_after_both_freezes_no_waived_window_is_said_so_and_the_verdicts_agree(folders):
    """3.7 on the stub: the data rule keeps every required window (data_status.csv's required_waived is empty), the
    tables say so, and the exam's verdicts (passes and fails) agree."""
    write_sealed(folders)
    t = run_report(folders)
    md = tables(folders)
    assert f"{WAIVED_LEAD} none. The data rule keeps every required window (Gold (XAUUSDm) e1 and e2; BTC (BTCUSDm) " \
           "e1; `data_status.csv`'s required_waived is empty), so no champion is held to \"pass the windows that " \
           "remain\"." in md
    assert check_of(t, "exam.csv's verdicts are 3.7's")["result"]


def test_after_both_freezes_the_waived_windows_are_said_and_the_exams_verdicts_held_to_them(folders):
    """3.7: "A required window that is not examinable (data) cannot be passed: the champions of that symbol can at most
    'pass the windows that remain', and RESULTS.md says so". Gold's e2 waived: its champions can at most pass the
    windows that remain; BTC's e1, its only required window: none remains (tradeiq3_exam.exam_verdict's
    'no required window remains (not examinable (data))'). The check lists a verdict the waiver does not allow."""
    write_sealed(folders)
    write_waived(folders, {GOLD: ("e2",), BTC: ("e1",)})
    t = run_report(folders)
    md = tables(folders)
    gold = f"{R.NAME[GOLD]}: e2, so the champions of {R.NAME[GOLD]} can at most \"pass the windows that remain\""
    btc = (f"{R.NAME[BTC]}: e1, every window it must pass, so none remains to be passed and its champions' verdict is "
           f"at most \"{R.EXAM_NONE}\", which is no pass")
    assert f"{WAIVED_LEAD} {gold}; {btc} (`data_status.csv`'s required_waived)." in md
    c = check_of(t, "exam.csv's verdicts are 3.7's")
    assert not c["result"] and c["detail"] == "; ".join([
        f"{G_PMAX}: 'passes the exam', with {GOLD}'s waived required windows e2 (3.7)",
        f"{G_PPST}: 'passes the exam', with {GOLD}'s waived required windows e2 (3.7)",
        f"{B_RMI}: 'passes the exam', with {BTC}'s waived required windows e1 (3.7)"])   # B_SMB is void: aside
    set_verdicts(folders, {G_PMAX: R.EXAM_REMAIN, G_PPST: R.EXAM_REMAIN, B_RMI: R.EXAM_NONE})
    t = run_report(folders)
    assert check_of(t, "exam.csv's verdicts are 3.7's")["result"]
    verdict = {(r.vid, r.window): r.verdict for r in t["exam"].itertuples(index=False)}
    assert verdict[(G_PMAX, "e1")] == R.EXAM_REMAIN and verdict[(B_RMI, "e1")] == R.EXAM_NONE
    assert verdict[(G_PPST, "e1")] == f"{R.EXAM_REMAIN}; the only clean test went against it (fwd-1)"    # a pass
    set_verdicts(folders, {G_ST: R.EXAM_PASS, B_RMI: R.EXAM_REMAIN})
    c = check_of(run_report(folders), "exam.csv's verdicts are 3.7's")
    assert c["detail"] == (f"{G_ST}: 'passes the exam', with {GOLD}'s waived required windows e2 (3.7); {B_RMI}: "
                           f"'passes the windows that remain', with {BTC}'s waived required windows e1 (3.7)")
    write_waived(folders, {})                                             # nothing waived: no data-rule verdict
    c = check_of(run_report(folders), "exam.csv's verdicts are 3.7's")
    assert c["detail"].split("; ")[:2] == [
        f"{G_PMAX}: 'passes the windows that remain', with {GOLD}'s waived required windows none (3.7)",
        f"{G_PPST}: 'passes the windows that remain', with {GOLD}'s waived required windows none (3.7)"]


def test_a_required_waived_column_that_is_not_one_per_symbol_is_listed(folders):
    """tradeiq3_data's reading 15 waives a window for every row of the symbol, and only a window the symbol must pass
    (7.6): a data_status.csv that differs between a symbol's rows, or names another window, is listed."""
    write_sealed(folders)
    write_waived(folders, {GOLD: ("e2",)})
    p = folders.study / DATA.FILES["status"]
    st = pd.read_csv(p, dtype=str, keep_default_na=False)
    st.loc[st.index[st.symbol == GOLD][0], "required_waived"] = ""
    st.loc[st.index[st.symbol == BTC][0], "required_waived"] = "e2"
    st.to_csv(p, index=False)
    c = check_of(run_report(folders), "exam.csv's verdicts are 3.7's")
    assert not c["result"] and c["detail"].split("; ")[:3] == [
        f"{GOLD}: data_status.csv's required_waived differs between its rows (reading 15: a window is waived for every "
        "row of the symbol)",
        f"{BTC}: data_status.csv's required_waived differs between its rows (reading 15: a window is waived for every "
        "row of the symbol)",
        f"{BTC}: e2 waived, which {BTC} need not pass (7.6: e1)"]


def test_before_both_freezes_no_waived_window_is_named(folders):
    """3.4: before both freezes only DATA.md prints the data rule's decisions on the exam windows; the report says
    where the waived windows are, names none and reads no data_status.csv."""
    write_waived(folders, {GOLD: ("e2",)})
    t = run_report(folders)
    md = tables(folders)
    assert f"{WAIVED_LEAD} DATA.md part 2 names them (`data_status.csv`'s required_waived); these tables name them " \
           "after both freezes (3.4: before them only DATA.md prints the data rule's decisions)." in md
    assert "can at most" not in md and "every window it must pass" not in md and not len(t["checks"])
    assert R.DATA_STATUS not in R.read_inputs(folders.study, modules={}).files


def test_after_both_freezes_the_base_rate_and_the_null_rate(folders):
    write_sealed(folders)
    t = run_report(folders)
    nr = t["null_rate"].set_index(["symbol", "window"])
    assert (nr.at[(GOLD, "e1"), "champions"], nr.at[(GOLD, "e1"), "passes"]) == (5, 3)
    assert nr.at[(GOLD, "e1"), "expected_with_no_edge"] == 1.25 and nr.at[(GOLD, "e1"), "thin_passes"] == 1
    assert (nr.at[(GOLD, "e2"), "champions"], nr.at[(GOLD, "e2"), "passes"]) == (5, 3)
    assert (nr.at[(GOLD, "e1 and e2"), "passes"], nr.at[(GOLD, "e1 and e2"), "expected_with_no_edge"]) == (2, 0.25)
    assert (nr.at[(GOLD, "e0"), "champions"], nr.at[(GOLD, "e0"), "passes"]) == (5, 2)   # ST's, and COMBO's as written
    # 7.5 item 2: BTC's SMB is void (look-ahead): exam.csv keeps its word on e1, but it is left out, as EXAM.md's
    # null-rate lines and base_rate.csv's shares leave it out; RMI is the one champion examined, and it passes
    assert (nr.at[(BTC, "e1"), "champions"], nr.at[(BTC, "e1"), "passes"]) == (1, 1)
    assert nr.at[(BTC, "e1"), "void_left_out"] == 1 and nr.at[(BTC, "e1"), "expected_with_no_edge"] == 0.25
    assert (nr.loc[[(GOLD, w) for w in ("e1", "e2", "e0", "e1 and e2")], "void_left_out"] == 0).all()
    assert "fwd-1" not in set(t["null_rate"].window)                       # the re-scores are not the exam's windows
    assert nr.at[(GOLD, "e1"), "qualifiers_pass_share"] == pytest.approx(3 / 5)
    assert nr.at[(GOLD, "e1"), "non_qualifiers_pass_share"] == pytest.approx(22 / 475)
    md = tables(folders)
    assert "| Gold (XAUUSDm) | e1 | selectable non-qualifiers | 475 |" in md and "about one window in four" in md
    assert "void champions left out" in md
    btc, = [r for r in table_rows(md, "Void champions left out") if r["Symbol"] == "BTC (BTCUSDm)"]
    assert (btc["Champions examined"], btc["Passes"], btc["Void champions left out"]) == ("1", "1", "1")


def test_the_null_rate_leaves_void_champions_out_on_gold_both_windows_too():
    """7.8 with 7.5 item 2 on gold's e1 and e2 together: a void champion with a word on both is left out and counted
    beside; a window whose only champion is void is listed with none examined."""
    def line(vid, window, word, verdict, symbol=GOLD):
        return {"symbol": symbol, "vid": vid, "window": window, "word": word, "verdict": verdict, "thin": False}
    void = "void (look-ahead)"
    exam = pd.DataFrame([line("a", "e1", "passes", "passes the exam"), line("a", "e2", "passes", "passes the exam"),
                         line("b", "e1", "passes", void), line("b", "e2", "passes", void),
                         line("c", "e1", "fails", "fails the exam"), line("c", "e2", "passes", "fails the exam"),
                         line("d", "e1", "passes", void, BTC)])
    nr = R.null_rate(exam, pd.DataFrame()).set_index(["symbol", "window"])
    assert tuple(nr.loc[(GOLD, "e1 and e2"), ["champions", "passes", "void_left_out"]]) == (2, 1, 1)
    assert tuple(nr.loc[(GOLD, "e1"), ["champions", "passes", "void_left_out"]]) == (2, 1, 1)
    assert tuple(nr.loc[(GOLD, "e2"), ["champions", "passes", "void_left_out"]]) == (2, 2, 1)
    assert tuple(nr.loc[(BTC, "e1"), ["champions", "passes", "void_left_out"]]) == (0, 0, 1)
    assert nr.at[(GOLD, "e1 and e2"), "expected_with_no_edge"] == pytest.approx(0.1)


def test_after_both_freezes_the_claims_the_transfer_the_placebo_and_the_comparison(folders):
    write_sealed(folders)
    t = run_report(folders)
    md = tables(folders)
    assert "| Gold (XAUUSDm) | cw | 4 | 1 | 1 | 0 | 0 | 1 | 1 |" in md      # all trades: one 'no verdict' claim
    assert "claim 7, BTC (BTCUSDm) cw: holds or consistent: share removed: F (0.55)" in md
    assert "| Gold (XAUUSDm) | cw | without the trades that hold a flagged bar | 1 | 1 |" in md
    cl = check_of(t, "claims_words.csv's words")
    assert not cl["result"] and cl["detail"] == ("claim 1 XAUUSDm e1 (all trades): 'holds', 8.1's rule on its parts "
                                                 "'does not hold'")
    claims_table = md.split("| Claim |", 1)[1].split("\n\n", 2)
    assert claims_table[1] == ('Claims 7 and 37 compare costs; 4.3: "The video\'s costs include financing; ours are '
                               'Exness spreads with no swap (1.4, question 4). This is disclosed wherever a claim '
                               'compares costs (8.2, claims 7 and 37)."')       # 4.3: under the claims' table
    tr = t["transfer"].set_index(["from_id", "market"])
    assert tr.at[(G_PPST, "AUDUSDm"), "r_total"] == 5.0 and tr.at[(G_PPST, "AUDUSDm"), "r_total_x2"] == 3.0
    assert tr.at[(G_PPST, "AUDUSDm"), "r_total_without_flagged"] == pytest.approx(4.9)
    assert tr.at[(G_PPST, "AUDUSDm"), "r_total_without_flagged_x2"] == pytest.approx(2.8)     # 7.10, at x2.0 too
    assert tr.at[(G_PPST, "AUDUSDm"), "matched_r14_per_year"] == 0.4      # the transferred matched row's
    assert tr.at[(G_ST, "NZDUSDm"), "matched_r14_per_year"] == -0.5       # its own matched row: the champion's own
    assert tr.at[(G_ST, "XAGUSDm"), "label"] == "not a clean test"
    assert set(tr.loc[B_SMB, "note"]) == {"void (look-ahead)"} and set(tr.loc[G_PPST, "note"]) == {""}
    tc = check_of(t, "transfer_verdicts.csv's 'generalises'")
    assert not tc["result"] and G_ST in tc["detail"] and G_PPST not in tc["detail"]
    assert B_SMB not in tc["detail"]                       # 3 markets at both costs: no 'generalises' (TRANSFER_MIN 4)
    assert "generalises (4 of 5 markets" in md and "0.034" in md              # the verdicts and the placebo
    verdicts = {r["Champion"]: r for r in table_rows(md, "Generalises without the trades with a flagged bar")}
    assert verdicts[f"`{B_SMB}`"]["Note"] == "void (look-ahead)" and verdicts[f"`{G_PPST}`"]["Note"] == ""
    markets = {(r["Champion"], r["Market"]): r for r in table_rows(md, "R x2.0 without flagged")}
    assert (markets[(f"`{G_PPST}`", "AUDUSD (AUDUSDm)")]["R x1.0 without flagged"],
            markets[(f"`{G_PPST}`", "AUDUSD (AUDUSDm)")]["R x2.0 without flagged"]) == ("4.9", "2.8")
    assert {r["Note"] for k, r in markets.items() if k[0] == f"`{B_SMB}`"} == {"void (look-ahead)"}
    placebo = {(r["Row"], r["Window"]): r for r in table_rows(md, "Matches exam")}
    assert placebo[(f"`{B_SMB}`", "e1")]["Note"] == "void (look-ahead)"
    assert placebo[(f"`{B_RMI}`", "e0")]["Note"] == "not examinable (data)"
    assert (placebo[(f"`{G_PPST}`", "dv")]["Matches run"], placebo[(f"`{G_PPST}`", "dv")]["Matches exam"]) == \
        ("True", "-")
    assert (placebo[(f"`{G_PPST}`", "e1")]["Matches run"], placebo[(f"`{G_PPST}`", "e1")]["Matches exam"]) == \
        ("-", "True")
    assert check_of(t, "placebo.csv's real R14 totals")["result"]
    assert set(t["compare"].window) == set(R.PAGE_WINDOWS) and R.SID in set(t["compare"].source)
    assert len(t["compare"][t["compare"].source == R.SID]) == 8          # its finalist and its family best row
    # the page's x1.5 account rows and its unit rows are left out: every row is an x1.0 account row
    assert len(t["compare"]) == 5 * len(R.PAGE_WINDOWS) and (t["compare"].net_usd >= 1000.0).all()
    assert not set(t["compare"].net_usd) & set(OTHER_PAGE_ROWS.values())
    assert "Round 2's FINALISTS.md: frozen" in md and "windows 8y, 5y, new and 1y." in md
    assert "e1 wins (net, P/DD; information)" in md                      # 7.12's e1 counts, after both freezes
    for txt in ("This is the fourth study of its kind on the same two markets",
                "The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4).",
                "The pre-2021 windows are not unseen by us.", "and FINAL10 scored its designs on e1.",
                "The Balke study also scored gold and BTC on 8y and on new, which is e1."):
        assert txt in md, txt
    assert "**6 check(s) differ:**" in md                                 # 3 of 7.12, and 7.6's, 8.1's, 7.10's


def test_a_placebo_total_that_is_not_runs_or_the_exams_is_listed(folders):
    """7.10's placebo: tradeiq3_secondary writes whether the real trades' total R14 is results_run.csv's (dv) and the
    exam's (its windows); a line written False is listed by the report's check."""
    write_sealed(folders)
    lines = [dict(r) for r in PLACEBO]
    lines[1]["matches_exam"] = False                                       # G_PPST on e1
    write_transfer(folders, placebo=lines)
    t = run_report(folders)
    c = check_of(t, "placebo.csv's real R14 totals")
    assert not c["result"] and c["detail"] == f"{G_PPST} on e1: its real total R14 is not the exam's on its window"
    assert "**7 check(s) differ:**" in tables(folders)


def test_the_report_reads_the_sibling_modules_own_output(folders):
    """Where the sibling modules import, their own pure functions write the files on the stub, and the report's
    checks agree with them: secondary's pairs (pairs_of on the plan-like grid gives the report's own pairs), its wins
    (compare_pairs) and the words of 7.12 (words_table: while secondary still writes its own wording of C1's second
    word, every line is checked here in full with that wording read as the plan's, and nothing else may differ), and
    the claims' words (claim_words)."""
    sec = _sibling("tradeiq3_secondary")
    grid, res = D.read_grid(folders.study), D.read_results(folders.study)
    pairs, unmatched = sec.pairs_of(grid)
    cmp_ = sec.compare_pairs(pairs, res)
    words = sec.words_table(cmp_)
    D.write_csv(cmp_, folders.study / R.COMPARISONS)
    D.write_csv(words, folders.study / R.COMPARISONS_WORDS)
    D.write_csv(unmatched, folders.study / R.COMPARISONS_UNMATCHED)
    t = run_report(folders)
    for start in ("comparisons.csv's pairs", "the d and v wins of comparisons.csv"):
        c = check_of(t, start)
        assert c["result"], c
    w = check_of(t, "comparisons_words.csv's words")
    if tuple(sec.C1_WORDS) == R.C1_WORDS:
        assert w["result"], w
    else:                                     # test_c1s_words_are_the_plans_in_both_modules: to be settled before run
        as_plan = dict(zip(sec.C1_WORDS, R.C1_WORDS))
        worded = 0
        for r in words.to_dict("records"):
            d = tuple(int(float(r[f"d_{k}"])) for k in ("wins_net", "pairs", "wins_pdd", "pairs_pdd"))
            v = tuple(int(float(r[f"v_{k}"])) for k in ("wins_net", "pairs", "wins_pdd", "pairs_pdd"))
            c1 = r["kind"] == sec.KIND_EMA
            got = as_plan.get(r["words"], "(not a C1 word)") if c1 else r["words"]
            assert got == R.words_of(d, v, R.C1_WORDS if c1 else R.WORDS), r
            worded += c1 and r["words"] == sec.C1_WORDS[1]
        assert worded and not w["result"]                                 # the wording is listed as a difference
        assert all(x.startswith(f"{sec.KIND_EMA}, ") and x.endswith(f"'{sec.C1_WORDS[1]}', 7.12's rule "
                                                                     f"'{R.C1_WORDS[1]}'")
                   for x in w["detail"].split("; ")), w
    md = tables(folders)
    heads = [x for x in md.splitlines() if x.startswith("## ")]
    assert heads[1] == "## 2. Each script against Supertrend (7.12)" and "| script PPST |" in md   # 9.1's order
    assert heads[10] == "## 11. Long only against both sides (C8) (7.12)"
    cl = _sibling("tradeiq3_claims")
    freeze_both(folders)
    parts = pd.DataFrame([{"claim": n, "part": p, "symbol": s, "window": w_, "trades_set": "all trades",
                           "verdict": v, "in_word": iw, "information": w_ == "e1"}
                          for n, p, s, w_, v, iw in CLAIM_PARTS])
    D.write_csv(parts[parts.window != "e1"], folders.study / R.CLAIMS_CSV)
    D.write_csv(parts[parts.window == "e1"], folders.study / R.CLAIMS_E1_CSV)
    D.write_csv(cl.claim_words(parts), folders.study / R.CLAIMS_WORDS)
    t = run_report(folders)
    assert check_of(t, "claims_words.csv's words")["result"]


def test_the_selection_inputs_that_moved_since_the_freeze_are_named(folders):
    freeze_both(folders)
    q = (folders.study / SEL.QUAL_FILE).read_text(encoding="utf-8")
    (folders.study / SEL.QUAL_FILE).write_text(q + "\n", encoding="utf-8")
    run_report(folders)
    md = tables(folders)
    assert "The selection's inputs moved:" in md and SEL.QUAL_FILE in md
    assert "the frozen champions (FINALISTS.md)" in md


def test_datamds_files_that_the_plan_rewrites_after_the_freeze_raise_no_banner(folders):
    """2.4 runs DATA.md part 1 again for tr after both freezes and before the transfer check (9.2 step 12 puts the
    transfer before report), and parts 1 and 2 at each forward re-score, each replacing the rows of the symbols it ran:
    DATA.md's files that FINALISTS.md records (holes.csv, data_runs.csv, data_rows.csv, data_status.csv) move by the
    plan's own order of work, so they raise no 'inputs moved' banner; qualification.csv is still compared."""
    runs, holes = folders.study / DATA.FILES["runs"], folders.study / DATA.FILES["holes"]
    runs.write_text("symbol,window,run,start,end,examinable_data,rule\n"
                    + "".join(f"{s},{w},1,{a},{z},True,one continuous run (3.1)\n" for s in S.SYMBOLS
                              for w, (a, z) in (("d", ("2021-01-01", "2024-01-01")),
                                                ("v", ("2024-01-01", "2026-11-13")))), encoding="utf-8")
    holes.write_text("symbol,start,end,start_s,end_s,seconds\nXAUUSDm,2022-03-07 10:00,2022-03-07 12:00,"
                     "1646647200,1646654400,7200\n", encoding="utf-8")
    recorded = (SEL.QUAL_FILE, DATA.FILES["runs"], DATA.FILES["holes"], DATA.FILES["rows"], DATA.FILES["status"])
    freeze_both(folders, inputs=recorded)
    with open(runs, "a", encoding="utf-8") as fh:                        # part 1 for tr: a transfer market's run
        fh.write("XAGUSDm,tr,1,2021-01-01,2026-11-13,True,one continuous run (3.1)\n")
    with open(holes, "a", encoding="utf-8") as fh:
        fh.write("XAGUSDm,2023-05-01 00:00,2023-05-01 02:00,1682899200,1682906400,7200\n")
    for name in (DATA.FILES["rows"], DATA.FILES["status"]):              # part 2 again at a forward re-score
        p = folders.study / name
        p.write_text(p.read_text(encoding="utf-8") + p.read_text(encoding="utf-8").splitlines()[-1] + "\n",
                     encoding="utf-8")
    run_report(folders)
    assert "The selection's inputs moved" not in tables(folders)
    q = (folders.study / SEL.QUAL_FILE).read_text(encoding="utf-8")
    (folders.study / SEL.QUAL_FILE).write_text(q + "\n", encoding="utf-8")
    run_report(folders)
    banner, = [x for x in tables(folders).splitlines() if x.startswith("**The selection's inputs moved:**")]
    assert banner.startswith(f"**The selection's inputs moved:** {SEL.QUAL_FILE} differ")
    assert not any(n in banner for n in recorded[1:])


def test_finalists_md_must_name_the_selections_champions(folders):
    freeze_both(folders, roles=ROLES[:-1])
    with pytest.raises(R.ReportError, match="FINALISTS.md"):
        run_report(folders)


def test_the_report_needs_run_and_select(folders):
    (folders.study / SEL.QUAL_FILE).unlink()
    with pytest.raises(R.ReportError, match="select"):
        run_report(folders)
    (folders.study / D.RESULTS_FILE).unlink()
    with pytest.raises(R.ReportError, match="run"):
        run_report(folders)


def test_stale_code_is_named_in_the_tables(folders):
    pd.DataFrame([{"symbol": GOLD, "module": "st", "blob tradeiq3_market.py": "0" * 40}]).to_csv(
        folders.study / D.INFO_FILE, index=False)
    run_report(folders)
    md = tables(folders)
    assert "**Stale results:**" in md and "tradeiq3_market.py" in md


def test_the_command_line(folders, monkeypatch, capsys):
    monkeypatch.setattr(R, "COMPARE_DIR", folders.compare)
    monkeypatch.setattr(D, "find_modules", lambda *a, **k: {})
    assert R.main(["report", "--study-dir", str(folders.study)]) == 0
    assert (folders.study / R.REPORT_MD).exists()
    assert R.main(["report", "--study-dir", str(folders.study), "--compare-dir", str(folders.compare)]) == 0
    (folders.study / "exam.csv").write_text("vid,window\n", encoding="utf-8")
    assert R.main(["report", "--study-dir", str(folders.study)]) == 2
    assert "SealedError" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        R.main(["multiple-testing"])                                     # secondary's command, not the report's


def test_the_report_and_its_test_pass_the_static_scan():
    for rel in ("backtesting/research/tradeiq3_report.py", "tests/test_tradeiq3_report.py"):
        found = STATIC.scan(rel).findings
        assert not found, "\n".join(map(str, found))
