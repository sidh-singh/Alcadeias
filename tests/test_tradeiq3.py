"""
Study 4's driver, first half (``backtesting/research/tradeiq3.py``: grid, run, the hand-over of data, select, freeze and
the commands after select, the readers and the look-ahead cut check), on the stub rule modules of
``tests/tradeiq3_stub_rules.py`` (seeded events through the plan's protocol, not study 4 rules) and on synthetic markets
of one bar every 30 minutes from 2020-12-01 to 2026-11-13, so that the plan's own run windows (d, v, dv, cw, cw-a,
cw-b) are run unchanged inside study 4's open span [2021-01-01, 2026-11-13) (PREREG 3.3). No real market data is read:
the driver's default loader (``load3``), its Binance and store identities and its discovery of the real rule modules
raise; the guard's folders are empty tmp folders (the only state of the shim a test may point elsewhere); the code
identity leaves out the study 4 files other workflows edit meanwhile (ports, rule modules, the shim and the filters),
which a test of its own checks against 7.5 item 3. One run of the stubs (``reference``) is shared by the tests that
only read or resume it.

* The plan's tables: the count table is 6.1-6.11's and 6.12's (672 / 678 rows, 56 claim rows, 1,406 in all) and the
  rule layer's (``tradeiq3_rules_common.expected_rows``); 6.12's family lines add up.
* ``grid``: the stub grid is checked, counted and written; bad rows, duplicate ids, a missing matched Supertrend row and
  a wrong count stop it with every difference; the real rule modules that exist pass it.
* ``run``: 2 workers give the bytes of 1; every market is loaded to 2026-11-13; the files and their columns (study 2's
  with study 4's appended); a resumed run skips the complete rows and computes the missing, truncated, damaged,
  unreadable and failed ones; a dying worker stops its batch; a change of the code during a run stops it; a change of
  the data or of the holes recomputes; the holes are counted (3.7) and required on the study folder; the guard: no run
  once FINALISTS.md or ABANDONED.md exists, at most 2 workers, no test option on the study folder; an Exec that is not
  a SignalExec is refused.
* PREREG 7.5 item 2 on the stubs: the oracle row wins; the window cuts miss the one-bar peek and catch the several-bar
  peek; the truncation test catches the one-bar peek and passes the causal rows.
* The readers, the hand-over, the data and code identity and the data check of 7.5 item 3 (column names, never a
  value; BTC's kline files of the market it loads again), and the static scan of PREREG 3.3 on these files.
* The commands after select (compare, exam, exam-md, accounts, export, claims, transfer, placebo, report, rescore):
  each reaches its module's main with its own name first, and a parser of that module that knows it and every option
  the driver's docstring lists for it; through the real modules, on the stub study as select leaves it with a sealed
  window's file planted (``selected``), each ends with exit code 2 and the guard's SealedError, writing nothing, while
  either FINALISTS.md is missing (neither frozen, round 2's only, this study's only).
* run's own path (no loader given; the stub markets through the driver's default loader, its store spans and Binance
  identity patched, so that nothing real is read): a store refreshed after run rewrites the _market part and
  run_info.csv's spans and no row; an exception's message is withheld (3.4) on every step that touches a market (the
  load, buy-and-hold, the warm-up of the arrays, a row's build and scoring, the data and cut checks), reported by its
  type and code sites only, while the guard's own errors pass unchanged.
"""

from __future__ import annotations

import ast
import dataclasses
import gzip
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import traceback
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2 as D2
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_stub_rules as STUB  # noqa: E402
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, FX = S.GOLD, S.BTC, STUB.FX
REAL_PORTS, REAL_RULES, REAL_RUN_CODE = D.port_files, D.rule_files, D.RUN_CODE
REAL_BINANCE_IDENTITY = D.binance_identity            # the seal below replaces it in every test
# the frozen part of 7.5 item 3's list: the files no workflow edits while these tests run
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
OUTPUTS = (D.GRID_FILE, D.RESULTS_FILE, D.QUARTERS_FILE, D.WEEKLY_FILE, D.BH_FILE) + tuple(
    D.trades_file(w) for w in D.RUN_WINDOWS)


def quiet(*_a, **_k):
    pass


def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


def _seal(mp, s4: Path, r2: Path) -> None:
    """The guard reads empty tmp folders; real market data and the real rule modules cannot be reached; the code
    identity is the frozen harness, the driver and the stubs."""
    mp.setattr(S, "STUDY_DIR", s4)
    mp.setattr(S, "ROUND2_DIR", r2)
    mp.setattr(D, "port_files", lambda: [])
    mp.setattr(D, "rule_files", lambda: [])
    mp.setattr(D, "RUN_CODE", FROZEN_RUN_CODE)
    for name in ("_load_default", "binance_identity", "store_spans"):
        mp.setattr(D, name, _real)
    mp.setattr(D, "find_modules", _rules)


@pytest.fixture(scope="module")
def reference(tmp_path_factory):
    """One run of the stubs with one worker, the ends its markets were asked for, and its outputs' bytes."""
    base = tmp_path_factory.mktemp("reference")
    (base / "study4").mkdir()
    (base / "round2").mkdir()
    ends = []

    def loader(symbol, end):
        ends.append((symbol, end))
        return STUB.LOADER(symbol, end)
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, base / "study4", base / "round2")
        stats = D.run(base / "run", STUB.MODULES, STUB.COUNTS, workers=1, loader=loader, log=quiet)
    return SimpleNamespace(dir=base / "run", stats=stats, ends=ends,
                           bytes={f: (base / "run" / f).read_bytes() for f in OUTPUTS})


@pytest.fixture(autouse=True)
def sealed(tmp_path, monkeypatch):
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    _seal(monkeypatch, s4, r2)
    return s4


def copy_of(reference, d: Path) -> Path:
    """The reference run's folder (its parts included) copied to ``d``."""
    shutil.copytree(reference.dir, d, dirs_exist_ok=True)
    return d


def run_stubs(d, workers=1, modules=None, counts=None, loader=None, holes=None, log=quiet, **kw):
    return D.run(d, STUB.MODULES if modules is None else modules, STUB.COUNTS if counts is None else counts,
                 workers=workers, loader=loader or STUB.LOADER, holes=holes, log=log, **kw)


def copied_modules(tmp_path):
    """The stubs with their __file__ on a copy of the stub file, so that a test can change 'the code'."""
    f = tmp_path / "code" / "tradeiq3_stub_rules.py"
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(Path(STUB.__file__).read_bytes())
    return {k: SimpleNamespace(**{**vars(m), "__file__": str(f)}) for k, m in STUB.MODULES.items()}, f


def with_module(key, **changes):
    """The stubs with one module's functions replaced."""
    return dict(STUB.MODULES, **{key: SimpleNamespace(**{**vars(STUB.MODULES[key]), **changes})})


# ───────────────────────────── the plan's tables ─────────────────────────────

def test_the_count_table_is_6_12s_and_the_rule_layers():
    def n(symbol, **kw):
        return sum(c.n for c in D.PREREG_COUNTS
                   if c.symbol == symbol and all(getattr(c, k) == v for k, v in kw.items()))
    assert (n(GOLD), n(BTC)) == (672, 678)                                       # 6.12's Total
    assert sum(n(s) for s in D.CLAIM_SYMBOLS) == D.PLAN_CLAIM_ROWS == 56
    assert n(GOLD) + n(BTC) + D.PLAN_CLAIM_ROWS == D.PLAN_ALL_ROWS == 1406
    for s, sel, nex in ((GOLD, 478, 40), (BTC, 492, 26)):
        assert n(s, status="eligible") == sel + nex == 518
        assert n(s, status="VST information") == 82
        assert n(s, status="sensitivity") + n(s, status="not eligible") == D.PLAN_TOTALS[s]["not_eligible"]
    assert D.rules_common_differences() == []                                     # the rule layer agrees
    for pl in D.PLAN_6_12:
        for s, rows, ne in ((GOLD, pl.gold_rows, pl.not_eligible_gold), (BTC, pl.btc_rows, pl.not_eligible_btc)):
            assert n(s, family=pl.family) == rows, pl.family
            assert n(s, family=pl.family, status="sensitivity") + n(s, family=pl.family, status="not eligible") == ne
            assert n(s, family=pl.family, status="VST information") == pl.vst_rows
    for s in D.CLAIM_SYMBOLS:                                                     # 6.11: ST and the six, 14 per market
        assert n(s) == 14 and {c.module for c in D.PREREG_COUNTS if c.symbol == s} == set(D.CLAIM_MODULES)
    assert D.MODULE_KEYS == ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst", "at", "combo")     # 1.1, 9.1
    assert not any("hull" in k.lower() for k in D.MODULE_KEYS) and "HULL" not in D.FAMILIES    # 6.9: not tested
    assert D.RUN_WINDOWS == ("d", "v", "dv", "cw", "cw-a", "cw-b") and D.COSTS == (1.0, 1.5, 2.0)  # 3.4, 4.3
    assert D.RUN_END == "2026-11-13" and D.MAX_WORKERS == 2                       # 3.3, 9.2


def test_the_6_12_lines_add_up():
    for pl in D.PLAN_6_12:
        for rows, sel, nex, vst, ne in ((pl.gold_rows, pl.gold_selectable, pl.gold_not_examinable, pl.vst_rows,
                                         pl.not_eligible_gold),
                                        (pl.btc_rows, pl.btc_selectable, pl.btc_not_examinable, pl.vst_rows,
                                         pl.not_eligible_btc)):
            assert rows == sel + (nex or 0) + vst + ne, pl.family
    tot = {k: sum(getattr(p, k) or 0 for p in D.PLAN_6_12) for k in (
        "gold_rows", "gold_selectable", "gold_not_examinable", "btc_rows", "btc_selectable", "btc_not_examinable",
        "vst_rows", "vst_examinable_gold", "vst_examinable_btc", "not_eligible_gold", "not_eligible_btc")}
    assert tot == {"gold_rows": 672, "gold_selectable": 478, "gold_not_examinable": 40, "btc_rows": 678,
                   "btc_selectable": 492, "btc_not_examinable": 26, "vst_rows": 82, "vst_examinable_gold": 78,
                   "vst_examinable_btc": 56, "not_eligible_gold": 72, "not_eligible_btc": 78}
    assert all(len(r) > 20 and "DEVIATIONS" not in r for r in D.READINGS)


def test_a_count_table_that_is_not_the_rule_layers_stops_the_grid(monkeypatch):
    bad = tuple(dataclasses.replace(c, n=c.n + 1) if (c.module, c.symbol, c.status) == ("st", GOLD, "eligible")
                else c for c in D.PREREG_COUNTS)
    assert D.rules_common_differences(bad) == [
        "st XAUUSDm: the driver's table {'eligible': 75, 'sensitivity': 2}, tradeiq3_rules_common.expected_rows "
        "{'eligible': 74, 'sensitivity': 2}"]
    monkeypatch.setattr(D, "PREREG_COUNTS", bad)
    with pytest.raises(D.GridError, match="disagree"):
        D.checked_grid(STUB.MODULES)


# ───────────────────────────── grid ─────────────────────────────

def test_the_stub_grid_is_checked_counted_and_written(sealed):
    g, pairs = D.checked_grid(STUB.MODULES, STUB.COUNTS)
    assert len(g) == len(pairs) == STUB.N_ROWS and g.vid.is_unique
    assert list(g.columns) == list(D.GRID_COLUMNS) and list(g.columns[:10]) == list(D2.GRID_COLUMNS)
    assert list(g.symbol.drop_duplicates()) == [GOLD, BTC, FX]
    assert (g.group == g.script).all() and (g.eligible == (g.status == "eligible")).all()
    fx = g[g.symbol == FX]
    assert (fx.status == "claim-market information").all() and not fx.eligible.any()
    gi = g.set_index("vid")
    assert gi.at[f"{GOLD}|4H|COMBO|SMB|LS|F0|XAT|S2", "group"] == "SMB"           # 7.4: the signal's script
    assert gi.at[f"{GOLD}|4H|VST|VS-T|LS|F0|X0|S2", "status"] == "VST information"
    assert gi.at[f"{GOLD}|4H|PPST|PP|LO|F0|XBE|S2", "matched"] == f"{GOLD}|4H|ST|ST|LO|F0|X0|S2"
    assert set(g[g.symbol.isin(S.SYMBOLS)].matched) <= set(g.vid)                 # 7.6: every matched row is a row
    for r in g.itertuples(index=False):
        reads = json.loads(r.reads)
        assert reads[0] == ["ATR(14)", r.tf, ""] and all(len(x) == 3 for x in reads)
    vol = json.loads(gi.at[f"{BTC}|4H|SMB|SMB|LS|VOL|X0|S2", "reads"])
    assert ["SMA(20) of volume", "4H", "auto"] in vol                             # 2.3: the row's volume source
    rep = D.count_report(g, STUB.COUNTS, STUB.MODULES)
    assert set(rep.check) == {"ok"} and list(rep.columns) == list(D.REPORT_COLUMNS)
    assert D.main(["grid", "--study-dir", str(sealed), "--rules", STUB.__file__]) == 0
    back = D.read_grid(sealed)
    assert back.vid.tolist() == g.vid.tolist() and back.eligible.tolist() == g.eligible.tolist()
    assert D._grid_matches(back, g)


def _module_of(rows):
    return SimpleNamespace(variants=lambda s: rows.get(s, []), build=lambda v, ctx: None, __file__=STUB.__file__)


def test_bad_rows_stop_the_grid_with_every_problem():
    good = C.variant(GOLD, "4H", "ppst", "PP")
    rows = {GOLD: [good, good,                                                       # a duplicate id
                   dataclasses.replace(good, id=good.id.replace("|PP|", "|PP-X|")),  # a rule the plan does not have
                   dataclasses.replace(C.variant(GOLD, "1H", "ppst", "PP"), family="ST"),          # wrong family
                   C.variant(GOLD, "4H", "st", "ST", filt="F1"),                     # a row of another module
                   dataclasses.replace(C.variant(GOLD, "1D", "ppst", "PP"), eligible=False),       # status says True
                   dataclasses.replace(C.variant(GOLD, "4H", "ppst", "PP", "LO"), tf="M5"),        # a timeframe
                   "not a variant"],
            FX: [dataclasses.replace(C.claim_rows(FX, "ppst")[0], eligible=True,
                                     params={**C.claim_rows(FX, "ppst")[0].params, "status": "eligible"})]}
    with pytest.raises(D.GridError) as e:
        D.checked_grid({"ppst": _module_of(rows)}, counts=())
    msg = str(e.value)
    assert f"duplicate id '{good.id}'" in msg
    assert "not a row id of the plan" in msg and "PP-X" in msg
    assert f"{GOLD}|1H|PPST|PP|LS|F0|X0|S2" in msg                                   # its tokens are not its fields
    assert f"{GOLD}|4H|ST|ST|LS|F1|X0|S2 is a row of module 'st'" in msg
    assert "has eligible=False with status 'eligible'" in msg
    assert "has timeframe 'M5'" in msg and "is not a tradeiq2_market.Variant" in msg
    assert "the claim markets are information only (6.11)" in msg
    at_fx = {FX: [C.variant(FX, "4H", "at", "AT")]}                                  # AT: no claim rows (6.11)
    with pytest.raises(D.GridError, match=re.escape("the claim markets run ST and the six only (6.11), not at")):
        D.checked_grid({"at": _module_of(at_fx)}, counts=())
    with pytest.raises(D.GridError, match="not a rule module"):
        D.checked_grid({"hull": _module_of({})})                                     # 6.9: not tested
    with pytest.raises(D.GridError, match=re.escape("no build()")):
        D.checked_grid({"ppst": SimpleNamespace(variants=lambda s: [])})
    with pytest.raises(D.GridError, match="no rule module found"):
        D.checked_grid({})


def test_a_wrong_count_stops_with_the_differences():
    g, _ = D.checked_grid(STUB.MODULES, STUB.COUNTS)
    table = list(STUB.TABLE)
    table[0] = ("st", "ST", "eligible", 6, 5, "stub, one too many on gold")
    counts = D.counts_of(tuple(table), STUB.CLAIM_TABLE, claim_symbols=(FX,))
    diff = D.count_differences(g, counts, STUB.MODULES)
    assert diff[["module", "symbol", "family", "status", "expected", "got", "check"]].values.tolist() == [
        ["st", GOLD, "ST", "eligible", 6, 5, "DIFFERS"]]
    with pytest.raises(D.GridError, match=r"st\s+XAUUSDm\s+ST\s+eligible\s+6\s+5\s+DIFFERS"):
        D.checked_grid(STUB.MODULES, counts)
    no_vsp = tuple(r for r in STUB.TABLE if r[:3] != ("vst", "VST", "not eligible"))
    diff = D.count_differences(g, D.counts_of(no_vsp, STUB.CLAIM_TABLE, claim_symbols=(FX,)), STUB.MODULES)
    assert set(diff.check) == {"not in the plan"} and sorted(diff.symbol) == [BTC, GOLD]
    with pytest.raises(D.GridError) as e:                                            # the plan's table, the stubs
        D.checked_grid(STUB.MODULES)
    msg = str(e.value)
    assert re.search(r"st\s+XAUUSDm\s+ST\s+eligible\s+74\s+5\s+DIFFERS", msg)
    assert re.search(r"ppst\s+USTECm\s+PPST\s+claim-market information\s+2\s+0\s+DIFFERS", msg)


def test_a_gold_or_btc_row_needs_its_matched_supertrend_row():
    st = STUB.MODULES["st"]
    mods = with_module("st", variants=lambda s: [v for v in st.variants(s) if v.params["side"] != "LO"])
    with pytest.raises(D.GridError) as e:
        D.checked_grid(mods, counts=())
    msg = str(e.value)
    for s in S.SYMBOLS:                                                              # PP's LO row lost its ST row
        assert f"{s}|4H|PPST|PP|LO|F0|XBE|S2: its matched Supertrend row {s}|4H|ST|ST|LO|F0|X0|S2 is not in" in msg
    pairs, problems = D.collect({k: m for k, m in STUB.MODULES.items() if k != "st"})   # no st: not checked
    assert problems == [] and pairs


REAL_GRID = """
import sys
from backtesting.research import tradeiq3 as D
mods = D.find_modules()
if not mods:
    print("NONE")
    sys.exit(0)
pairs, problems = D.collect(mods)
rep = D.count_report(D.grid_frame(pairs), D.PREREG_COUNTS, mods)
bad = rep[rep.check != "ok"]
print("\\n".join(problems) or "no problem")
print(bad.to_string() if len(bad) else "the counts agree")
print("modules: " + ", ".join(mods))
sys.exit(1 if problems or len(bad) else 0)
"""


def test_the_real_rule_modules_that_exist_pass_the_grid():
    """The rule modules written so far, through the grid's checks and counts, in a fresh interpreter: importing a
    rule module attaches its series to the shared registry (3.5), which other tests of this session expect not yet
    attached. No market data is read."""
    r = subprocess.run([sys.executable, "-c", REAL_GRID], cwd=ROOT, capture_output=True, text=True, timeout=900,
                       env={**os.environ, "PYTHONPATH": str(ROOT)})
    if r.stdout.startswith("NONE"):
        pytest.skip("no rule module tradeiq3_rules_<key>.py exists yet")
    assert r.returncode == 0, r.stdout + r.stderr[-3000:]
    assert "no problem" in r.stdout and "the counts agree" in r.stdout


# ───────────────────────────── run ─────────────────────────────

def test_the_run_and_its_files(reference):
    a = reference.dir
    assert reference.stats["computed"] == STUB.N_ROWS and reference.stats["missing"] == []
    grid = D.read_grid(a)
    res = D.read_results(a)
    D.check_complete(res, grid)
    assert len(res) == 2 * STUB.N_SYMBOL * 6 + 2 * 3
    assert list(res.columns[:13]) == list(D.IDENT_COLS) + ["window", "start", "end"]
    assert list(res.columns[-4:]) == list(D.EXEC_COLS) + list(D.RESULT_EXTRA)
    for k in list(S.EXTRA_KEYS) + ["net", "trades", "profit_dd", "pos_q_share", "avg_r", "n_candidates", "n_busy"]:
        for c in D.COSTS:
            assert k + S.suffix(c) in res.columns, k + S.suffix(c)
    assert set(res[res.symbol == FX].window) == {"cw", "cw-a", "cw-b"}               # 6.11: the claim markets on cw
    assert all(w == D.RUN_WINDOWS for w in res[res.symbol != FX].groupby("vid", sort=False).window.apply(tuple))
    for w in D.RUN_WINDOWS:
        sym = res[res.window == w].symbol.iloc[0]
        assert (res[res.window == w].start + "|" + res[res.window == w].end == "|".join(S.window_span3(w, sym))).all()
    assert (res.status == res.params.map(lambda p: json.loads(p)["status"])).all()
    assert (res.matched == res.vid.map(C.matched_id)).all()
    assert (res[res.vid.str.contains("SMB-X3")].legs == 3).all() and (res.lanes == 0).all()
    assert np.isfinite(res.events_per_year).all() and res.hole_trades.isna().all()  # no holes given
    x2 = res.x2_same_x2.dropna()
    assert len(x2) and ((x2 >= 0) & (x2 <= 1)).all() and res.x2_same.isna().all()
    d = res[res.window == "d"].set_index("vid")
    cwa = res[(res.window == "cw-a") & res.symbol.isin(S.SYMBOLS)].set_index("vid")
    num = [c for c in res.columns if c not in ("vid", "window", "start", "end")]
    pd.testing.assert_frame_equal(d.loc[cwa.index, num], cwa[num])                   # 3.1: cw-a has d's span
    for w in D.RUN_WINDOWS:
        tr = pd.read_csv(a / D.trades_file(w))
        assert list(tr.columns) == list(D.TRADE_COLS) and set(tr.window) == {w} and set(tr.cost) == set(D.COSTS)
        assert (FX in set(tr.vid.str.split("|").str[0])) == (w in ("cw", "cw-a", "cw-b"))
    tr = D.read_trades(a, windows=["dv"], costs=[1.0])
    s2 = tr.vid.map(lambda v: C.parse_id(v).stop).isin(["S2", "S0"]).to_numpy()
    assert np.allclose(tr[s2].r, tr[s2].r14, rtol=1e-12, atol=0) and tr.r14.notna().all()   # 4.4: S2, S0: R14 is R
    assert not np.allclose(tr[~s2].r, tr[~s2].r14, rtol=1e-6, atol=0)                       # SA, SP: their own R
    assert list(pd.read_csv(a / D.QUARTERS_FILE).columns) == list(D.QUARTER_COLS)
    wk = pd.read_csv(a / D.WEEKLY_FILE)
    assert list(wk.columns) == list(D.WEEK_COLS) and set(wk.window) == set(D.RUN_WINDOWS)
    bh = pd.read_csv(a / D.BH_FILE)
    assert list(bh.columns) == list(D.BH_COLS) and len(bh) == (6 + 6 + 3) * 3
    info = pd.read_csv(a / D.INFO_FILE, dtype=str, keep_default_na=False)
    assert list(info.columns[:7]) == list(D.INFO_COLS) + list(D.DATA_COLS)
    assert list(info.columns[-len(D.DATA4_COLS):]) == list(D.DATA4_COLS)
    assert {"env python", "env numpy", "env pandas", "env numba", "blob tradeiq3.py", "blob tradeiq2.py",
            "blob tradeiq3_stub_rules.py", "blob tradeiq2_market.py", "blob config.py"} <= set(info.columns)
    assert (info.done == info.variants).all() and info.data_sha1.str.len().eq(40).all()
    assert (info.end == D.RUN_END).all() and (info.holes == "not given").all()
    assert set(info[info.symbol == BTC].klines_sha1.str.len()) == {40}
    assert (info[info.symbol != BTC].klines_sha1 == "").all()
    assert (info.runs.astype(int) == info.done.astype(int) * info.symbol.map(lambda s: len(D.windows_of(s))) * 3).all()
    assert (a / D.PARTS / ".gitignore").read_text().strip().endswith("*")


def test_a_run_with_two_workers_is_the_run_with_one(reference, sealed):
    logs = []
    st = run_stubs(sealed, workers=2, log=logs.append)
    assert st["computed"] == STUB.N_ROWS and st["missing"] == []
    for f in OUTPUTS:
        assert (sealed / f).read_bytes() == reference.bytes[f], f
    assert any("workers' peak" in x for x in logs)
    assert not any(re.search(r"\b20(1[6-9]|20)-", x) for x in logs)                  # 3.4: no date before 2021
    drop = ["seconds", "workers", "written_utc"]
    pd.testing.assert_frame_equal(pd.read_csv(reference.dir / D.INFO_FILE).drop(columns=drop),
                                  pd.read_csv(sealed / D.INFO_FILE).drop(columns=drop))


def test_run_loads_every_market_to_2026_11_13(reference):
    assert sorted(reference.ends) == sorted((s, "2026-11-13") for s in (GOLD, BTC, FX))   # 3.3: always to the cut


def test_a_resumed_run_skips_the_complete_rows_and_computes_the_rest(reference, sealed):
    n = STUB.N_ROWS
    copy_of(reference, sealed)
    again = run_stubs(sealed)
    assert (again["computed"], again["skipped"], again["markets"]) == (0, n, 3)    # loaded for their identity
    for f, b in reference.bytes.items():
        assert (sealed / f).read_bytes() == b, f
    parts = sorted((sealed / D.PARTS / D.RUN_JOB).rglob("*.pkl.gz"))
    assert len(parts) == n
    p1, p2 = parts[3], parts[17]
    p1.write_bytes(p1.read_bytes()[:50])                      # a half-written part
    D._side(p2).unlink()                                      # a part whose sidecar never got written
    (p1.parent / f".{p1.name}.tmp999").write_bytes(b"half")  # a temporary file left by a killed worker
    st = run_stubs(sealed)
    assert (st["computed"], st["skipped"]) == (2, n - 2)
    assert not list((sealed / D.PARTS).rglob(".*.tmp*"))
    for f, b in reference.bytes.items():
        assert (sealed / f).read_bytes() == b, f
    st = D.run(sealed, STUB.MODULES, STUB.COUNTS, symbols=[BTC], keys=["at"], loader=STUB.LOADER, log=quiet)
    assert (st["computed"], st["done"], st["markets"]) == (0, n, 1)   # one symbol and module: all assembled


def test_a_damaged_or_unreadable_part_is_computed_again(reference, sealed):
    copy_of(reference, sealed)
    parts = sorted((sealed / D.PARTS / D.RUN_JOB).rglob("*.pkl.gz"))
    b = bytearray(parts[5].read_bytes())
    b[-12] ^= 0xFF                                            # one byte flipped: the same size, another sha1
    parts[5].write_bytes(bytes(b))
    assert run_stubs(sealed)["computed"] == 1
    for f, x in reference.bytes.items():
        assert (sealed / f).read_bytes() == x, f
    junk = gzip.compress(b"not a pickle", mtime=0)            # a sidecar that matches, a pickle that does not read
    parts[7].write_bytes(junk)
    side = json.loads(D._side(parts[7]).read_text())
    side.update(size=len(junk), sha1=hashlib.sha1(junk).hexdigest())
    D._side(parts[7]).write_text(json.dumps(side, sort_keys=True))
    st = run_stubs(sealed)
    assert st["computed"] == 0 and len(st["missing"]) == 1 and not D._side(parts[7]).exists()
    st = run_stubs(sealed)
    assert st["computed"] == 1 and st["missing"] == []
    for f, x in reference.bytes.items():
        assert (sealed / f).read_bytes() == x, f


def test_a_failing_row_leaves_no_half_written_csv_and_is_computed_after_the_fix(reference, sealed):
    target = f"{GOLD}|4H|SMB|SMB|LS|VOL|X0|S2"

    def build(v, ctx):
        if v.id == target:
            raise RuntimeError("boom")
        return STUB.build(v, ctx)
    with pytest.raises(D.RunError, match=re.escape(target)):
        run_stubs(sealed, workers=2, modules=with_module("smb", build=build))
    assert not (sealed / D.RESULTS_FILE).exists() and not (sealed / D.trades_file("d")).exists()
    done = len([p for p in (sealed / D.PARTS / D.RUN_JOB).rglob("*.json") if p.parent.name != "_market"])
    order = [v.id for _, v in D.collect(STUB.MODULES)[0]]
    assert done == order.index(target) + 1                    # gold's rows up to its smb module, the broken one out
    st = run_stubs(sealed)
    assert st["computed"] == STUB.N_ROWS - done
    for f, x in reference.bytes.items():
        assert (sealed / f).read_bytes() == x, f


def test_an_exec_that_is_not_a_signal_exec_is_refused(sealed):
    def build(v, ctx):
        ex = STUB.build(v, ctx)
        return M.event_exec(v.tf, entries=ex.entries, exit_long=ex.exit_long, exit_short=ex.exit_short)
    with pytest.raises(D.RunError, match="not a tradeiq3_rules_common.SignalExec"):
        run_stubs(sealed, modules=with_module("rmi", build=build), symbols=[GOLD])


def test_a_worker_that_dies_stops_its_batch_with_the_row_it_held(sealed):
    parent = os.getpid()
    target = f"{GOLD}|4H|ST|ST|LS|E200|X0|S2"

    def build(v, ctx):
        if v.id == target and os.getpid() != parent:
            os.kill(os.getpid(), signal.SIGKILL)                # an OS memory kill, in a worker only
        return STUB.build(v, ctx)
    t0 = time.time()
    with pytest.raises(D.RunError, match=r"died \(exit code -9\).*it held " + re.escape(target)):
        run_stubs(sealed, workers=2, modules=with_module("st", build=build), symbols=[GOLD])
    assert time.time() - t0 < 120
    assert not (sealed / D.RESULTS_FILE).exists()
    st = run_stubs(sealed, symbols=[GOLD], keys=["st"])       # after the fix (in process): the rest only
    assert 0 < st["computed"] < STUB.N_SYMBOL


def test_a_change_of_the_code_during_a_run_stops_it(sealed, tmp_path):
    mods, f = copied_modules(tmp_path)
    old = D2.T1.blob_id(f)

    def loader(symbol, end):
        if symbol == BTC:
            f.write_text(f.read_text() + "\n# edited while gold's parts were being computed\n")
        return STUB.LOADER(symbol, end)
    with pytest.raises(D.CodeChangedError, match="tradeiq3_stub_rules.py"):
        D.run(sealed, mods, STUB.COUNTS, loader=loader, log=quiet)
    sides = [json.loads(p.read_text()) for p in (sealed / D.PARTS / D.RUN_JOB).rglob("*.json")
             if p.parent.name != "_market"]
    assert sides and {s["stamp"]["blobs"]["blob tradeiq3_stub_rules.py"] for s in sides} == {old}
    assert {s["stamp"]["ident"]["symbol"] for s in sides} == {GOLD}
    assert not (sealed / D.RESULTS_FILE).exists()
    st = D.run(sealed, mods, STUB.COUNTS, loader=STUB.LOADER, log=quiet)      # the edited code: every part again
    assert (st["computed"], st["skipped"]) == (STUB.N_ROWS, 0)
    info = pd.read_csv(sealed / D.INFO_FILE)
    assert (info["blob tradeiq3_stub_rules.py"] == D2.T1.blob_id(f)).all()
    assert D.stale_code(info.astype(str), D.CodeSnapshot.take(mods)) == []
    f.write_text(f.read_text() + "\n# edited after the run\n")
    assert D.stale_code(info.astype(str), D.CodeSnapshot.take(mods)) == ["tradeiq3_stub_rules.py"]


def _moved(symbol, end):
    """The stub market with every price x1.0001: other data."""
    mk = STUB.LOADER(symbol, end)
    m1 = {"t": mk.t.copy(), "o": mk.o * 1.0001, "h": mk.h * 1.0001, "l": mk.l * 1.0001, "c": mk.c * 1.0001,
          "spread_mean": mk.sp.copy(), "n": mk.n.copy()}
    out = S.TMarket3(symbol, m1, mk.end_s)
    if symbol == BTC:
        out._binance, out.klines = dict(mk._binance), dict(mk.klines)
    return out


def test_a_change_of_the_data_recomputes_every_part(reference, sealed):
    copy_of(reference, sealed)
    sha = pd.read_csv(sealed / D.INFO_FILE).groupby("symbol").data_sha1.first()
    st = run_stubs(sealed, loader=_moved)
    assert (st["computed"], st["skipped"]) == (STUB.N_ROWS, 0)
    now = pd.read_csv(sealed / D.INFO_FILE).groupby("symbol").data_sha1.first()
    assert (now != sha).all()


def test_the_data_check_names_what_moved_and_no_value(reference, sealed):
    copy_of(reference, sealed)
    assert D.data_check(sealed, loader=STUB.LOADER, log=quiet) == []                 # 7.5 item 3: the same data
    kl = {}                                                                           # BTC's kline files, for FINALISTS
    assert D.data_check(sealed, loader=STUB.LOADER, log=quiet, klines=kl) == []
    assert set(kl) == {BTC} and kl[BTC] and kl[BTC] == list(S.kline_files3(STUB.LOADER(BTC, D.RUN_END)))
    assert D.kline_sha1(kl[BTC]) == REAL_BINANCE_IDENTITY(STUB.LOADER(BTC, D.RUN_END))   # binance_sha1's hash
    assert D.data_check(sealed, loader=_moved, log=quiet) == [
        f"{s}: data_sha1 differ from run_info.csv" for s in (GOLD, BTC, FX)]          # column names, never a value
    moved = D.data_check(sealed, symbols=[GOLD], loader=STUB.LOADER, holes={GOLD: [("2021-03-17", "2021-03-19")]},
                         log=quiet)
    assert moved == [f"{GOLD}: holes_sha1 differ from run_info.csv"]
    assert D.data_check(sealed, symbols=["USTECm"], loader=STUB.LOADER, log=quiet) == [
        "USTECm: run_info.csv records no data identity"]


def test_the_holes_are_counted_and_stamped(reference, sealed):
    copy_of(reference, sealed)                                                    # computed without holes
    a, z = S.s_of("2021-03-17"), S.s_of("2021-03-19")
    one_hour = (S.s_of("2021-03-22 10:00"), S.s_of("2021-03-22 11:00"))          # not more than an hour: no hole
    st = run_stubs(sealed, holes={GOLD: [(a, z), one_hour]})
    assert st["computed"] == STUB.N_ROWS                                          # other holes: every part again
    res = D.read_results(sealed)
    tr = D.read_trades(sealed, times=False)
    et = pd.to_datetime(tr.entry_time, utc=True).astype("int64") // 10 ** 9
    xt = pd.to_datetime(tr.exit_time, utc=True).astype("int64") // 10 ** 9
    want = tr.assign(h=(et < z) & (xt > a)).groupby(["vid", "window", "cost"]).h.sum()
    for r in res[res.symbol == GOLD].itertuples(index=False):
        for c in D.COSTS:
            assert getattr(r, "hole_trades" + S.suffix(c)) == want.get((r.vid, r.window, c), 0), (r.vid, r.window, c)
    assert res[res.symbol == GOLD].hole_trades.sum() > 0
    assert (res[res.symbol != GOLD].hole_trades == 0).all()                       # given: none on BTC and EURUSDm
    info = pd.read_csv(sealed / D.INFO_FILE, dtype=str, keep_default_na=False)
    assert (info.holes == "given").all() and set(info[info.symbol == GOLD].holes_n) == {"1"}


def test_holes_csv_is_read_and_required_on_the_study_folder(tmp_path, monkeypatch):
    real = tmp_path / "real"
    real.mkdir()
    monkeypatch.setattr(D, "REAL_STUDY_DIR", real)
    with pytest.raises(D.DataOrderError, match="DATA.md part 1"):
        D.holes_for(real)
    assert D.holes_for(tmp_path) == (None, "not given")                          # another folder: NaN
    pd.DataFrame({"symbol": [GOLD, GOLD, BTC], "start": ["2021-03-17 10:00", "2021-03-18 10:00", "2021-03-19"],
                  "end": ["2021-03-17 12:00", "2021-03-18 11:00", "2021-03-19 05:00"],
                  "minutes": ["120", "60", "300"]}).to_csv(real / D.HOLES_FILE, index=False)
    hz, src = D.holes_for(real)
    assert src == D.HOLES_FILE and set(hz) == set(D.GRID_SYMBOLS)
    assert hz[GOLD].tolist() == [[S.s_of("2021-03-17 10:00"), S.s_of("2021-03-17 12:00")]]
    assert hz[BTC].shape == (1, 2) and hz[FX].shape == (0, 2)
    pd.DataFrame({"symbol": ["ETHUSDm"], "start": ["2021-03-17"], "end": ["2021-03-18"]}).to_csv(
        real / D.HOLES_FILE, index=False)
    with pytest.raises(ValueError, match="not study 4's"):
        D.holes_for(real)
    pd.DataFrame({"symbol": [GOLD], "from": ["2021-03-17"]}).to_csv(real / D.HOLES_FILE, index=False)
    with pytest.raises(ValueError, match="symbol, start, end"):
        D.holes_for(real)


def test_run_refuses_after_the_freeze_and_more_than_two_workers(sealed, tmp_path):
    with pytest.raises(ValueError, match="at most 2 workers"):
        run_stubs(sealed, workers=3)
    with pytest.raises(SystemExit):
        D.main(["run", "--study-dir", str(sealed), "--rules", STUB.__file__, "--workers", "3"])
    other = tmp_path / "other"
    other.mkdir()
    (other / "FINALISTS.md").write_text("frozen")
    with pytest.raises(FileExistsError, match="would rewrite"):
        run_stubs(other)
    (sealed / "ABANDONED.md").write_text("Entry: none\n")                         # this study's own: run refuses
    with pytest.raises(S.SealedError, match="ABANDONED.md"):
        run_stubs(sealed)
    (sealed / "ABANDONED.md").unlink()
    (sealed / "FINALISTS.md").write_text("frozen")                                # the guard's folder (3.3)
    with pytest.raises(S.SealedError, match="FINALISTS.md"):
        run_stubs(tmp_path / "elsewhere")
    assert D.main(["run", "--study-dir", str(sealed), "--rules", STUB.__file__]) == 2
    assert not (sealed / D.RESULTS_FILE).exists()


def test_the_test_only_options_are_refused_on_the_study_folder(tmp_path, monkeypatch):
    real = tmp_path / "real"
    real.mkdir()
    monkeypatch.setattr(D, "REAL_STUDY_DIR", real)
    for kw, what in (({"counts": STUB.COUNTS}, "count table"), ({"loader": STUB.LOADER}, "market loader"),
                     ({"holes": {}}, "holes other than"), ({}, "rule module 'st' from")):
        args = {"modules": STUB.MODULES, "counts": None, "loader": None, "holes": None, **kw}
        with pytest.raises(D.StudyFolderError, match=what):
            D.run(real, log=quiet, **args)
    with pytest.raises(D.StudyFolderError):
        D.grid_command(real, STUB.MODULES, STUB.COUNTS, log=quiet)
    with pytest.raises(D.StudyFolderError):
        D.cut_check(real, [], STUB.MODULES, STUB.COUNTS, loader=STUB.LOADER, log=quiet)
    assert not list(real.iterdir())
    assert D.main(["run", "--rules", STUB.__file__]) == 2                        # --rules needs --study-dir
    assert D.main(["grid", "--rules", STUB.__file__, "--study-dir", str(real)]) == 2


# ───────────────────────────── run's own path: the store's spans and its errors (7.5 item 3, 3.4) ──────────────────

SPANS = {GOLD: {"store_first_tick": "gold first tick", "store_last_tick": "gold last tick"},
         BTC: {"store_first_tick": "btc first tick", "store_last_tick": "btc last tick"},
         FX: {"store_first_tick": "fx first tick", "store_last_tick": "fx last tick"}}
PLANTED = "bar 2 closes at 2020-12-01 08:00:00 at 1801.25"     # what a message could say about a bar outside dv
LEAKS = ("bar 2", "2020-12", "1801.25", "During handling", "direct cause")


def _store_path(mp, spans=None) -> None:
    """run's own path, no loader given, on the stub markets: the driver's default loader is the stubs', its Binance
    identity '' (that of the stub runs, made with a loader, so no row's stamp moves) and the store's spans ``spans()``
    (default none). Nothing real is read; on this path the spans are recorded and an exception's message withheld."""
    mp.setattr(D, "_load_default", STUB.LOADER)
    mp.setattr(D, "binance_identity", lambda mk: "")
    mp.setattr(D, "store_spans", spans or (lambda: {}))


def _spans_of(d: Path) -> dict:
    info = D.read_run_info(d)
    return {s: sorted(set(zip(g.store_first_tick, g.store_last_tick))) for s, g in info.groupby("symbol")}


def _withheld_ok(text: str, typ: str, *where: str) -> None:
    """A withheld report: the exception's type and the code sites, what was being done, and no word of its message."""
    assert D.WITHHELD in text and f"{typ} at " in text and all(w in text for w in where), text
    assert not any(x in text for x in LEAKS), text


def test_a_store_refresh_rewrites_the_market_part_and_run_info_and_no_row(reference, sealed, monkeypatch):
    """7.5 item 3's store spans on run's own path: read once per run, they stamp the _market part, not a row's. A store
    refreshed after run (later ticks; the data served to 2026-11-13 the same) is recorded by running run again, which
    computes and rewrites no row part and writes the same results and buy-and-hold; a symbol not run again keeps its
    record (freeze keeps refusing it); the same store again rewrites nothing. The note names the symbol, no tick."""
    copy_of(reference, sealed)
    now, calls = {"spans": dict(SPANS)}, []
    _store_path(monkeypatch, lambda: calls.append(1) or now["spans"])
    rows = {p: p.stat().st_mtime_ns for p in (sealed / D.PARTS / D.RUN_JOB).rglob("*.pkl.gz")}
    assert len(rows) == STUB.N_ROWS
    st = D.run(sealed, STUB.MODULES, STUB.COUNTS, workers=1, log=quiet)
    assert (st["computed"], st["missing"], len(calls)) == (0, [], 1)
    assert _spans_of(sealed) == {s: [(v["store_first_tick"], v["store_last_tick"])] for s, v in SPANS.items()}
    out = {f: (sealed / f).read_bytes() for f in OUTPUTS}
    now["spans"] = {**SPANS, GOLD: {"store_first_tick": "gold first tick", "store_last_tick": "gold later tick"},
                    BTC: {"store_first_tick": "btc first tick", "store_last_tick": "btc later tick"}}
    logs = []
    st = D.run(sealed, STUB.MODULES, STUB.COUNTS, symbols=[GOLD], workers=1, log=logs.append)
    assert (st["computed"], st["skipped"], len(calls)) == (0, STUB.N_SYMBOL, 2)
    spans = _spans_of(sealed)
    assert spans[GOLD] == [("gold first tick", "gold later tick")]
    assert spans[BTC] == [("btc first tick", "btc last tick")]                    # not run again: its old record
    assert {p: p.stat().st_mtime_ns for p in rows} == rows                       # no row part rewritten
    for f, b in out.items():
        assert (sealed / f).read_bytes() == b, f                                 # the results and buy-and-hold
    notes = [x for x in logs if "the store's span differs" in x]
    assert len(notes) == 1 and f"run {GOLD}:" in notes[0]
    assert not any("first tick" in x or "later tick" in x for x in logs)         # 3.4: no tick printed
    mj = json.loads(D._market_part(sealed, D.RUN_JOB, GOLD).read_text())
    assert mj["stamp"]["store"] == now["spans"][GOLD] and mj["info"]["store_last_tick"] == "gold later tick"
    mt = {s: D._market_part(sealed, D.RUN_JOB, s).stat().st_mtime_ns for s in (GOLD, BTC, FX)}
    assert D.run(sealed, STUB.MODULES, STUB.COUNTS, symbols=[GOLD], workers=1, log=quiet)["computed"] == 0
    assert D._market_part(sealed, D.RUN_JOB, GOLD).stat().st_mtime_ns == mt[GOLD]   # the same store: not rewritten
    assert D.run(sealed, STUB.MODULES, STUB.COUNTS, workers=1, log=quiet)["computed"] == 0
    assert _spans_of(sealed)[BTC] == [("btc first tick", "btc later tick")]
    assert D._market_part(sealed, D.RUN_JOB, FX).stat().st_mtime_ns == mt[FX]       # its span did not move
    assert {p: p.stat().st_mtime_ns for p in rows} == rows


def test_withheld_turns_an_exception_into_its_type_and_code_sites():
    def boom():
        raise ValueError(PLANTED)
    with pytest.raises(ValueError, match=re.escape(PLANTED)):                     # a test's market: unchanged
        with D.withheld(False, "the row x"):
            boom()
    with pytest.raises(D.WithheldError) as e:
        with D.withheld(True, "the row x"):
            boom()
    msg = str(e.value)
    assert msg.startswith("the row x: ValueError at test_tradeiq3.py:") and " in boom on the real bars (" in msg
    assert isinstance(e.value, D.RunError) and e.value.__cause__ is None and e.value.__suppress_context__
    _withheld_ok("".join(traceback.format_exception(type(e.value), e.value, e.value.__traceback__)), "ValueError",
                 "in test_withheld_turns_an_exception_into_its_type_and_code_sites")
    tb = e.value.__traceback__
    while tb.tb_next is not None:
        tb = tb.tb_next
    assert tb.tb_frame.f_code.co_name == "__exit__" and tb.tb_frame.f_locals["e"] is None   # not left for a report
    for err in (S.SealedError("sealed (a test's)"), D.CodeChangedError("changed (a test's)"), D.WithheldError("x")):
        with pytest.raises(type(err)) as e2:                                       # the guard's, the code check's and
            with D.withheld(True, "the row x"):                                    # one already withheld: unchanged
                raise err
        assert e2.value is err


def test_on_the_store_path_run_withholds_an_exceptions_message(sealed, monkeypatch):
    """A row's build (in the pool, its text in RunError), the rule layer's own guard naming a bar, and a module's warm()
    (in the parent, before the fork): on run's own path each is reported by what, its type and code sites only."""
    target = STUB.PEEKK[GOLD]                                                     # gold's one rmi row

    def build(v, ctx):
        if v.id == target:
            raise ValueError(PLANTED)
        return STUB.build(v, ctx)

    def both_on_bar_2(v, ctx):
        n = len(ctx.bars(v.tf))
        buy, sell = np.zeros(n, bool), np.zeros(n, bool)
        buy[2] = sell[2] = True                                                   # the stub's bar 2 closes in 2020
        return C.exec_of(ctx, v, buy, sell)

    def warm(ctx, variants):
        raise ValueError(PLANTED)
    one = dict(symbols=[GOLD], keys=["rmi"], workers=1, log=quiet)
    with pytest.raises(D.RunError, match=re.escape(PLANTED)):                    # a test's market: the message kept
        D.run(sealed, with_module("rmi", build=build), STUB.COUNTS, loader=STUB.LOADER, **one)
    _store_path(monkeypatch)
    with pytest.raises(D.RunError) as e:
        D.run(sealed, with_module("rmi", build=build), STUB.COUNTS, **one)
    _withheld_ok(str(e.value), "ValueError", target, "WithheldError", "in _score", "test_tradeiq3.py:", "in build")
    with pytest.raises(D.RunError) as e:
        D.run(sealed, with_module("rmi", build=both_on_bar_2), STUB.COUNTS, **one)
    _withheld_ok(str(e.value), "ValueError", target, "tradeiq3_rules_common.py:")
    with pytest.raises(D.WithheldError) as e:
        D.run(sealed, with_module("rmi", warm=warm), STUB.COUNTS, **one)
    _withheld_ok(str(e.value), "ValueError", f"run {GOLD} rmi", "(warm)", "in warm")
    assert not (sealed / D.RESULTS_FILE).exists()


def test_on_the_store_path_the_load_and_the_checks_withhold_too(reference, sealed, monkeypatch):
    copy_of(reference, sealed)
    _store_path(monkeypatch)
    one = dict(symbols=[GOLD], keys=["rmi"], workers=1, log=quiet)

    def sealed_load(symbol, end):
        raise S.SealedError("a sealed request (a test's)")

    def broken(symbol, end):
        raise FileNotFoundError(PLANTED)
    monkeypatch.setattr(D, "_load_default", sealed_load)
    with pytest.raises(S.SealedError, match="a sealed request"):                  # the guard's errors: unchanged
        D.run(sealed, STUB.MODULES, STUB.COUNTS, **one)
    monkeypatch.setattr(D, "_load_default", broken)
    with pytest.raises(D.WithheldError) as e:
        D.run(sealed, STUB.MODULES, STUB.COUNTS, **one)
    _withheld_ok(str(e.value), "FileNotFoundError", f"run {GOLD}: the market", "in broken")
    with pytest.raises(D.WithheldError) as e:
        D.data_check(sealed, symbols=[GOLD], log=quiet)
    _withheld_ok(str(e.value), "FileNotFoundError", f"data_check {GOLD}: the market loaded again", "in broken")
    monkeypatch.setattr(D, "_load_default", STUB.LOADER)
    target = STUB.PEEKK[GOLD]

    def build(v, ctx):
        if v.id == target and int(ctx.mk.end_s) < STUB.END_S:                   # on a cut market only
            raise ValueError(PLANTED)
        return STUB.build(v, ctx)
    mods = with_module("rmi", build=build)
    with pytest.raises(ValueError, match=re.escape(PLANTED)):                    # a test's market: kept
        D.cut_check(sealed, [target], mods, STUB.COUNTS, loader=STUB.LOADER, log=quiet)
    with pytest.raises(D.WithheldError) as e:
        D.cut_check(sealed, [target], mods, STUB.COUNTS, log=quiet)
    _withheld_ok(str(e.value), "ValueError", target, "a market cut at the window's end", "in recompute", "in build")
    assert D.cut_check(sealed, [target], STUB.MODULES, STUB.COUNTS, log=quiet).result.tolist() == [False] * 4


# ───────────────────────────── PREREG 7.5 item 2 on the stubs ─────────────────────────────

def test_the_oracle_row_wins(reference):
    res = D.read_results(reference.dir)
    for s in S.SYMBOLS:
        o = res[res.vid == STUB.ORACLE[s]]
        assert len(o) == 6 and (o[["net", "net_x15", "net_x2"]] > 0).all().all()   # every window and cost
        dv = res[(res.window == "dv") & (res.symbol == s) & ~res.vid.isin(STUB.LOOKS_AHEAD)]
        assert dv.sort_values("profit_dd").vid.iloc[-1] == STUB.ORACLE[s]


def test_the_window_cuts_miss_a_one_bar_peek_and_catch_a_several_bar_peek(reference):
    vids = D.read_grid(reference.dir).vid.tolist()
    chk = D.cut_check(reference.dir, vids, STUB.MODULES, STUB.COUNTS, loader=STUB.LOADER, log=quiet)
    assert list(chk.columns) == list(D.CUT_COLUMNS)
    assert len(chk) == 2 * STUB.N_SYMBOL * 4 + 2 * 3                              # d, cw-a, cw, cw-b; FX cw only
    cut = chk.drop_duplicates("window").set_index("window").cut
    assert cut.to_dict() == {"d": "2024-01-01", "cw-a": "2024-01-01", "cw": "2026-11-01", "cw-b": "2026-11-01"}
    peek1 = chk[chk.vid.isin(STUB.PEEK1.values())]
    assert len(peek1) == 8 and peek1.result.all()                                 # missed: D12's caveat (7.5)
    bad = chk[~chk.result]
    assert set(bad.vid) == set(STUB.PEEKK.values())                               # caught, on both symbols
    assert bad.differs.str.contains(r"\bn_candidates\b").all() and bad.differs.str.contains(r"\bnet\b").any()
    assert chk[~chk.vid.isin(STUB.PEEKK.values())].result.all()                   # every causal row, the oracle too


def test_the_truncation_test_catches_the_one_bar_peek_and_passes_the_causal_rows():
    rows = {v.id: v for k in D.MODULE_KEYS for s in S.SYMBOLS for v in STUB.MODULES[k].variants(s)}
    for s in S.SYMBOLS:
        mk = STUB.LOADER(s, None)
        bad = C.truncation_check(mk, lambda ctx: STUB.build(rows[STUB.PEEK1[s]], ctx), samples=3)
        assert bad and {m.what for m in bad} & {"buy", "sell", "entries.bar", "exit_long", "exit_short"}
        for vid in (STUB.ORACLE[s], f"{s}|4H|ST|ST|LS|E200|X0|S2", f"{s}|4H|SMB|SMB|LS|VOL|X0|S2",
                    f"{s}|4H|COMBO|SMB|LS|F0|XAT|S2", f"{s}|4H|SMB|SMB-X3|LS|F0|XP|SP", f"{s}|4H|AT|AT|LS|F0|XTL|S2"):
            assert C.truncation_check(mk, lambda ctx, v=rows[vid]: STUB.build(v, ctx), samples=2) == [], vid
    with pytest.raises(AssertionError, match="nothing more is printed"):          # the real markets' form (3.4)
        C.assert_causal(STUB.LOADER(BTC, None), lambda ctx: STUB.build(rows[STUB.PEEK1[BTC]], ctx), samples=3,
                        values=False)


# ───────────────────────────── the readers, the hand-over, the identity ─────────────────────────────

def test_the_readers_give_the_run_back(reference):
    ref = reference.dir
    res = D.read_results(ref)
    assert res.eligible.dtype == bool and res.net.dtype == float and res.trades.dtype.kind == "i"
    for c in ("loss_streak_start", "loss_streak_end_x2", "status", "matched", "params"):
        assert res[c].map(type).eq(str).all(), c
    tr = D.read_trades(ref)
    assert list(tr.columns) == list(D.TRADE_COLS) and str(tr.entry_time.dtype) == "datetime64[ns, UTC]"
    assert set(tr.window) == set(D.RUN_WINDOWS)
    one = D.read_trades(ref, windows=["d", "cw"], vids=[STUB.ORACLE[GOLD]], costs=[2.0])
    assert set(one.vid) == {STUB.ORACLE[GOLD]} and set(one.window) == {"d", "cw"} and set(one.cost) == {2.0}
    assert len(one) == int(res[(res.vid == STUB.ORACLE[GOLD]) & res.window.isin(["d", "cw"])].trades_x2.sum())
    assert set(D.read_trades(ref, symbols=[FX]).window) == {"cw", "cw-a", "cw-b"}
    with pytest.raises(FileNotFoundError):
        D.read_trades(ref / "nowhere", windows=["d"])
    assert D.read_trades(ref / "nowhere").empty
    wk = D.read_weekly(ref, windows=("dv",))
    assert set(wk.window) == {"dv"} and list(wk.columns) == list(D.WEEK_COLS)
    q = D.read_quarters(ref)
    assert set(q.quarter) == {f"{y}-Q{k}" for y in range(2021, 2027) for k in (1, 2, 3, 4)}
    assert list(q.columns) == list(D.QUARTER_COLS)
    bh = D.read_buy_and_hold(ref)
    assert set(bh.window[bh.symbol == FX]) == {"cw", "cw-a", "cw-b"} and np.isfinite(bh.bh_net).all()
    info = D.read_run_info(ref)
    assert info.variants.dtype.kind == "i" and (info.done == info.variants).all()


def test_data_select_and_freeze_are_handed_over(monkeypatch, capsys):
    assert {c: D.HANDOVER[c][:2] for c in ("data", "select", "freeze")} == {
        "data": ("backtesting.research.tradeiq3_data", False), "select": ("backtesting.research.tradeiq3_select", True),
        "freeze": ("backtesting.research.tradeiq3_select", True)}
    calls = []
    for c, lead in (("data", False), ("select", True), ("freeze", True)):           # fakes, never the real modules
        monkeypatch.setitem(D.HANDOVER, c, (f"tradeiq3_fake_{c}", lead, "test"))
    monkeypatch.setitem(sys.modules, "tradeiq3_fake_data",
                        SimpleNamespace(main=lambda argv: calls.append(("data", list(argv)))))
    for c in ("select", "freeze"):
        monkeypatch.setitem(sys.modules, f"tradeiq3_fake_{c}",
                            SimpleNamespace(main=lambda argv: calls.append(("select", list(argv))) or 3))
    assert D.main(["data", "part1", "--symbols", GOLD]) == 0
    assert D.main(["select", "--study-dir", "x"]) == 3 and D.main(["freeze"]) == 3
    assert calls == [("data", ["part1", "--symbols", GOLD]), ("select", ["select", "--study-dir", "x"]),
                     ("select", ["freeze"])]
    monkeypatch.setitem(D.HANDOVER, "data", ("tradeiq3_fake_not_written", False, "test"))
    assert D.main(["data"]) == 2 and "not written yet" in capsys.readouterr().err
    monkeypatch.setitem(sys.modules, "tradeiq3_fake_not_written", SimpleNamespace())
    assert D.main(["data"]) == 2 and "no main" in capsys.readouterr().err


# the commands after select (PREREG 9.2 steps 12 and 14) and the modules that write them
AFTER_SELECT = {"compare": "tradeiq3_secondary", "exam": "tradeiq3_exam", "exam-md": "tradeiq3_exam",
                "accounts": "tradeiq3_accounts", "export": "tradeiq3_accounts", "claims": "tradeiq3_claims",
                "transfer": "tradeiq3_secondary", "placebo": "tradeiq3_secondary", "report": "tradeiq3_report",
                "rescore": "tradeiq3_exam"}
FREEZE_STATES = ("nothing frozen", "round 2 frozen", "study 4 frozen")


def _after_select_modules() -> dict:
    """{command: the module it is handed to}: the real modules, imported here (the driver imports none of them)."""
    from backtesting.research import tradeiq3_accounts as A
    from backtesting.research import tradeiq3_claims as CL
    from backtesting.research import tradeiq3_exam as EX
    from backtesting.research import tradeiq3_report as R
    from backtesting.research import tradeiq3_secondary as SEC
    by_name = {m.__name__.rsplit(".", 1)[-1]: m for m in (A, CL, EX, R, SEC)}
    return {c: by_name[name] for c, name in AFTER_SELECT.items()}


def _usage_lines(doc: str) -> dict:
    """The driver's docstring: {command: its line 'python -B -m backtesting.research.tradeiq3 <command> ...'}."""
    out = {}
    for line in doc.splitlines():
        m = re.match(r"^\s+python -B -m backtesting\.research\.tradeiq3 ([a-z][a-z0-9-]*)\s", line)
        if m:
            out[m.group(1)] = line
    return out


def _listed_args(doc: str) -> dict:
    """The driver's docstring: {command after select: the options and the choices ('{a,b}') its ARGS line and its
    continuation list}."""
    out, cur, token = {}, None, r"--[a-z][a-z0-9-]*|\{[a-z0-9,-]+\}"
    for line in doc.splitlines():
        m = re.match(r"^    ([a-z][a-z0-9-]*)\s{2,}([\[{].*)$", line)
        if m and m.group(1) in AFTER_SELECT:
            cur = m.group(1)
            out[cur] = set(re.findall(token, m.group(2)))
        elif cur and re.match(r"^\s{10,}\[", line):
            out[cur] |= set(re.findall(token, line))
        else:
            cur = None
    return out


def test_the_commands_after_select_are_handed_to_their_modules_with_their_name_first(monkeypatch):
    """Each command after select reaches its module's main (the real module, its main replaced by a recorder) with its
    own name first and every other argument unchanged, and the module's exit code is the driver's."""
    assert {c: D.HANDOVER[c][:2] for c in D.HANDOVER} == {
        "data": ("backtesting.research.tradeiq3_data", False), "select": ("backtesting.research.tradeiq3_select", True),
        "freeze": ("backtesting.research.tradeiq3_select", True),
        **{c: (f"backtesting.research.{m}", True) for c, m in AFTER_SELECT.items()}}
    mods = _after_select_modules()
    codes = {c: i for i, c in enumerate(AFTER_SELECT, 10)}
    calls = []
    for mod in set(mods.values()):
        monkeypatch.setattr(mod, "main", lambda argv, m=mod: calls.append((m.__name__, list(argv))) or codes[argv[0]])
    for c, mod in mods.items():
        argv = [c] + (["fwd-1"] if c == "rescore" else []) + ["--study-dir", "elsewhere", "--allow-code-change"]
        assert D.main(argv) == codes[c]
        assert calls[-1] == (mod.__name__, argv)
    assert len(calls) == len(AFTER_SELECT)


def test_each_module_takes_its_commands_and_the_options_the_docstring_lists(capsys):
    """Through the driver, each command after select reaches a parser of its module that knows it (``--help``, exit
    code 0) and takes every option and choice the driver's docstring lists for it; every command handed over has its
    usage line there, naming the module's main."""
    usage, listed = _usage_lines(D.__doc__), _listed_args(D.__doc__)
    for c, (full, _lead, _what) in D.HANDOVER.items():
        assert f"{full.rsplit('.', 1)[-1]}.main" in usage[c], c
    assert set(listed) == set(AFTER_SELECT)
    assert "{fwd-1,fwd-2}" in listed["rescore"] and "{fwd-1,fwd-2}" in usage["rescore"]
    for c in AFTER_SELECT:
        with pytest.raises(SystemExit) as e:
            D.main([c, "--help"])
        out = capsys.readouterr().out
        assert e.value.code == 0 and re.search(rf"backtesting\.research\.tradeiq3 {re.escape(c)}\s", out), c
        assert listed[c] and all(o in out for o in listed[c]), (c, sorted(o for o in listed[c] if o not in out))


@pytest.fixture(scope="module")
def selected(reference, tmp_path_factory):
    """The reference run with DATA.md part 2's two files for its grid (every row examinable: ``write_data_files`` of
    tests/tradeiq3_stub_select.py) and select's files (``tradeiq3_select.select`` without the re-derivation's inputs;
    FINALISTS.draft.md among them): the study folder as select leaves it, its parts left out."""
    from backtesting.research import tradeiq3_select as SEL
    import tradeiq3_stub_select as SSEL
    base = tmp_path_factory.mktemp("selected")
    d = base / "study"
    shutil.copytree(reference.dir, d, ignore=shutil.ignore_patterns(D.PARTS))
    (base / "study4").mkdir()
    (base / "round2").mkdir()
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, base / "study4", base / "round2")
        SSEL.write_data_files(d, D.read_grid(d))
        SEL.select(d, STUB.MODULES, STUB.COUNTS, decisions=False, log=quiet)
    assert all((d / f).exists() for f in (SEL.QUAL_FILE, SEL.CHAMPS_FILE, SEL.DRAFT_MD))
    return d


def _frozen_md(d: Path, text: str) -> None:
    """FINALISTS.md and its sha256 in ``d``, in the guard's format ('<sha256>  FINALISTS.md')."""
    (d / "FINALISTS.md").write_text(text, encoding="utf-8")
    sha = hashlib.sha256((d / "FINALISTS.md").read_bytes()).hexdigest()
    (d / "FINALISTS.md.sha256").write_text(f"{sha}  FINALISTS.md\n", encoding="utf-8")


def _files(d: Path) -> dict:
    """Every file and directory under ``d`` (``d`` included) with its kind, size and modification time."""
    out = {d: ("dir", 0, d.stat().st_mtime_ns)}
    for p in sorted(d.rglob("*")):
        st = p.stat()
        out[p] = ("dir" if p.is_dir() else "file", st.st_size if p.is_file() else 0, st.st_mtime_ns)
    return out


@pytest.mark.parametrize("state", FREEZE_STATES)
def test_the_commands_after_select_refuse_before_both_freezes(selected, sealed, tmp_path, capsys, state):
    """PREREG 3.6 through the driver and the real modules, on the stub study as select leaves it (the guard's folder),
    with a sealed window's file planted in it (the exam's every-row results): while either FINALISTS.md is missing,
    every command after select ends with exit code 2 and the guard's SealedError, which names the FINALISTS.md that is
    missing, and writes nothing anywhere. The study's own freeze alone is select's draft frozen as FINALISTS.md (its
    sha256 lines those of the files here). compare and report read run's windows before both freezes, so theirs is the
    refusal of the sealed file (compare's --exam-results one too); the others refuse before anything else."""
    s4, r2 = sealed, Path(S.ROUND2_DIR)
    shutil.copytree(selected, s4, dirs_exist_ok=True)
    (s4 / "results_exam.csv").write_text("vid,window\n", encoding="utf-8")
    outside = tmp_path / "exam_results.csv"
    outside.write_text("vid,window\n", encoding="utf-8")
    if state == "round 2 frozen":
        _frozen_md(r2, "# Round 2 (a stub freeze for the tests)\n")
    elif state == "study 4 frozen":
        _frozen_md(s4, (s4 / "FINALISTS.draft.md").read_text(encoding="utf-8"))
    assert (S.frozen(), S.round2_frozen(), S.both_frozen()) == (state == "study 4 frozen", state == "round 2 frozen",
                                                               False)
    at, rules = ["--study-dir", str(s4)], ["--rules", STUB.__file__]
    pages = ["--compare-dir", str(tmp_path / "compare"), "--page-dir", str(tmp_path / "page")]
    commands = ((["compare", *at], "the comparisons on e1 and e2"),
                (["compare", *at, "--exam-results", str(outside)], "the comparisons on e1 and e2"),
                (["exam", *at, *rules], "exam"),
                (["exam-md", *at], "exam-md"),
                (["accounts", *at, *pages, *rules], "accounts"),
                (["export", *at, *pages, *rules], "export"),
                (["claims", *at, *rules], "claims"),
                (["transfer", *at, *rules], "transfer"),
                (["placebo", *at, *rules], "placebo"),
                (["report", *at, "--compare-dir", str(tmp_path / "compare")], "report"),
                (["rescore", "fwd-1", *at, *rules], "rescore fwd-1"))
    assert {argv[0] for argv, _what in commands} == set(AFTER_SELECT)
    before = _files(tmp_path)
    for argv, what in commands:
        assert D.main(argv) == 2, argv
        err = capsys.readouterr().err
        assert f"SealedError: {what}:" in err and "runs only after both freezes" in err, (argv, err)
        assert (str(s4 / "FINALISTS.md") in err) == (state != "study 4 frozen"), (argv, err)
        assert (str(r2 / "FINALISTS.md") in err) == (state != "round 2 frozen"), (argv, err)
        assert _files(tmp_path) == before, argv


def test_the_binance_identity_is_the_shims_list_of_the_kline_files():
    """7.5 item 3: BTC's binance_sha1 is the sha1 of the shim's kline_files3 (the 1h files the market's klines came
    from, each with its published sha256), the list FINALISTS.md records; a market of another span lists other
    files. Synthetic markets: their kline root holds no file, so every file reads 'missing' and nothing is read."""
    btc = STUB.LOADER(BTC, None)
    files = S.kline_files3(btc)
    assert files and all(tag == "missing" for _name, tag in files)
    want = hashlib.sha1("".join(f"{name} {tag}\n" for name, tag in files).encode("utf-8")).hexdigest()
    assert REAL_BINANCE_IDENTITY(btc) == want
    assert REAL_BINANCE_IDENTITY(STUB.LOADER(BTC, "2024-01-01")) != want
    with pytest.raises(ValueError):                                       # klines not set: no identity
        REAL_BINANCE_IDENTITY(S.TMarket3(BTC, {k: np.asarray(x)[:100] for k, x in STUB.raw(BTC).items()}))


def test_the_data_identity_is_what_was_served(monkeypatch):
    gold, btc = STUB.LOADER(GOLD, None), STUB.LOADER(BTC, None)
    ig, ib = D.data_identity(gold), D.data_identity(btc)
    assert set(ig) == set(D.INFO_COLS) | set(D.DATA_COLS) | {"klines_last_day", "klines_sha1"}
    assert ig["klines_sha1"] == "" and len(ib["klines_sha1"]) == 40 and ib["klines_last_day"] == "2026-11-12"
    assert ig["binance_sha1"] == ib["binance_sha1"] == "" and ig["served_until"] == "2026-11-13 00:00:00+00:00"
    assert D.data_identity(_moved(GOLD, None))["data_sha1"] != ig["data_sha1"]
    cut = D.data_identity(STUB.LOADER(BTC, "2024-01-01"))
    assert cut["klines_sha1"] != ib["klines_sha1"] and cut["served_until"] == "2024-01-01 00:00:00+00:00"
    monkeypatch.setattr(D, "binance_identity", lambda mk: "f" * 40)               # the repository's files (2.3)
    assert D.data_identity(btc, real=True)["binance_sha1"] == "f" * 40 and D.data_identity(gold, True)[
        "binance_sha1"] == ""


def _imported(path: Path) -> set:
    """The last names of the modules a file imports anywhere (and of the names it imports from them)."""
    out = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom):
            if node.module:
                out.add(node.module.split(".")[-1])
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            out |= {a.name.split(".")[-1] for a in node.names}
    return out


def test_the_code_identity_is_7_5_item_3s():
    research = ROOT / "backtesting" / "research"
    assert {Path(f).name for f in REAL_RUN_CODE} == {
        "tradeiq2_market.py", "tradeiq3_market.py", "tradeiq2_filters.py", "tradeiq3_filters.py", "tradeiq_market.py",
        "tradeiq_ind.py", "tradeiq.py", "external.py", "balke.py", "config.py", "store.py"}
    assert all((ROOT / f).exists() for f in REAL_RUN_CODE + D.STUDY2_PORTS + D.INFO_FILES)
    own = sorted(f"backtesting/research/{p.name}" for p in research.glob("tradeiq3_ind_*.py"))
    assert own and REAL_PORTS() == own + list(D.STUDY2_PORTS)
    assert REAL_RULES() == sorted(f"backtesting/research/{p.name}" for p in research.glob("tradeiq3_rules_*.py"))
    assert "backtesting/research/tradeiq3_rules_common.py" in REAL_RULES()
    # "the study-2 ports used": every tradeiq2_ind_* / tradeiq2_rules_* module study 4 reaches, directly or through
    # tradeiq2_filters and the study 2 modules it reaches in turn
    todo = [p for p in research.glob("tradeiq3*.py") if p.name != "tradeiq3.py"] + [research / "tradeiq2_filters.py"]
    seen, used = set(), set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for name in _imported(p):
            if re.match(r"^tradeiq2_(ind|rules)_[a-z]+$", name):
                used.add(f"backtesting/research/{name}.py")
                todo.append(research / f"{name}.py")
    assert used == set(D.STUDY2_PORTS)
    assert D.INFO_FILES == ("backtesting/research/tradeiq3.py", "backtesting/research/tradeiq2.py")
    assert D.info_keys() == {"blob tradeiq3.py", "blob tradeiq2.py"}
    snap = D.CodeSnapshot.take(STUB.MODULES)
    assert {"blob tradeiq3.py", "blob tradeiq2.py", "blob tradeiq3_stub_rules.py"} <= set(snap.blobs)
    assert "blob tradeiq3.py" not in snap.result_keys() and "blob tradeiq2.py" not in snap.result_keys()


def test_the_driver_its_stubs_and_its_tests_pass_the_static_scan():
    for rel in ("backtesting/research/tradeiq3.py", "tests/tradeiq3_stub_rules.py", "tests/test_tradeiq3.py"):
        found = STATIC.scan(rel).findings
        assert not found, "\n".join(map(str, found))
