"""
Study 4's driver, second half (``backtesting/research/tradeiq3_select.py``: select and freeze, PREREG 7.1-7.5 and the
duplicate rule logged in DEVIATIONS.md before ``run``), on the stub rule modules of ``tests/tradeiq3_stub_select.py``
(``tests/tradeiq3_stub_rules.py``'s seeded stubs, not study 4 rules, and two rows that repeat another row's trades) and
synthetic markets of one bar every 30 minutes from 2020-12-01 to 2026-11-13, run by the first half's ``run`` inside
study 4's open span [2021-01-01, 2026-11-13) (PREREG 3.3). DATA.md part 2's statuses are written for the stub grid in
``tradeiq3_data``'s layout. No real market data is read: the driver's default loader, its Binance and store identities
and its discovery of the real rule modules raise, and the guard's folders are empty tmp folders. One run of the stubs
(``reference``) is shared; each test copies it.

* The rules on frames built here: the six rules at their thresholds (inclusive where the plan says so, a missing P/DD
  failing), 7.4's order (dv P/DD, d P/DD, the id by code point, a missing P/DD last), the champions per family, the
  VST information champion, the finalists (one per signal script, a COMBO row as its signal's, three at most), the
  rows never ranked (duplicates, not examinable, 3.5 Part 3's data), and the duplicate rule itself.
* The statuses come from DATA.md part 2's files and are refused when those are missing, stale or not the grid's.
* ``select`` on the stub run: its files re-derived here independently; the oracle wins its family; the two copies are
  duplicates of their main-rule rows; CANDIDATES.md names every qualifier, every champion with its role and the
  finalists, and nothing before 2021; the re-derivation's decisions rebuild Execs whose trades are run's, line for
  line, on d, v and dv at the three costs.
* ``freeze``: FINALISTS.md and its sha256 once, read back, seen by the guard, with every row in words, the blobs, the
  allow-list, the versions and the data identity; refused for a look-ahead champion (the several-bar peek, "void
  (look-ahead)"), without the re-derivation or REDERIVATION.md, with another selection, other code or other data.
  BTC's kline files are recorded with or without a BTC champion, and refused when they are not run's or the manifest's.
* run's own path (no loader given; the stub markets through the driver's default loader, nothing real read): a store
  refreshed after run refuses the freeze until run and select are run again, which clears it; select's re-derivation
  and freeze's cut checks withhold an exception's message (3.4), as does reading the store's metadata, whatever the
  loader.
* The command line, the guard after the freeze, the test options on the study folder, and the static scan of 3.3.
"""

from __future__ import annotations

import gzip
import json
import re
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq2 as D2
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C
from backtesting.research import tradeiq3_select as SEL

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_stub_rules as STUB  # noqa: E402
import tradeiq3_stub_select as SS  # noqa: E402
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, FX = S.GOLD, S.BTC, SS.FX
REAL_BINANCE_IDENTITY = D.binance_identity            # the seal below replaces it in every test (it reads no kline)
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
PEEKK_OUT = {STUB.PEEKK[s]: ("e1", "warm-up") for s in S.SYMBOLS}       # the several-bar peek kept out of the champions
PRE_2021 = re.compile(r"\b20(1\d|20)-\d\d")


def quiet(*_a, **_k):
    pass


def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


def _seal(mp, s4: Path, r2: Path) -> None:
    """The guard reads empty tmp folders; real market data and the real rule modules cannot be reached; the code
    identity is the frozen harness, the drivers and the stubs (tests/test_tradeiq3.py's seal)."""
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
    """One run of the select stubs (2 workers) and its grid."""
    base = tmp_path_factory.mktemp("select_reference")
    (base / "study4").mkdir()
    (base / "round2").mkdir()
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, base / "study4", base / "round2")
        stats = D.run(base / "run", SS.MODULES, SS.COUNTS, workers=2, loader=SS.LOADER, log=quiet)
    assert stats["computed"] == SS.N_ROWS and stats["missing"] == []
    return SimpleNamespace(dir=base / "run", grid=D.read_grid(base / "run"))


@pytest.fixture(autouse=True)
def sealed(tmp_path, monkeypatch):
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    _seal(monkeypatch, s4, r2)
    return s4


def prepared(reference, d: Path, not_examinable=None, data_unranked=None) -> Path:
    """The reference run copied to ``d`` with DATA.md part 2's statuses (default: the several-bar peek is not
    examinable on e1, so that it is no champion)."""
    shutil.copytree(reference.dir, d, dirs_exist_ok=True)
    SS.write_data_files(d, reference.grid, PEEKK_OUT if not_examinable is None else not_examinable, data_unranked)
    return d


def select_stubs(d: Path, **kw):
    return SEL.select(d, SS.MODULES, SS.COUNTS, loader=SS.LOADER, log=quiet, **kw)


def freeze_stubs(d: Path, modules=None, loader=None, **kw):
    return SEL.freeze(d, SS.MODULES if modules is None else modules, SS.COUNTS, require_all=False,
                      loader=loader or SS.LOADER, log=quiet, **kw)


def report(d: Path, roles) -> None:
    """A stand-in for the re-derivation agents' REDERIVATION.md, naming every would-be champion."""
    (d / SEL.REDERIVATION_MD).write_text("# The independent re-derivation (test)\n\n" + "\n".join(
        f"- `{vid}` ({role}): every trade and score equal" for role, vid in roles) + "\n", encoding="utf-8")


def _moved(symbol, end):
    """The stub market with every price x1.0001: other data."""
    mk = SS.LOADER(symbol, end)
    m1 = {"t": mk.t.copy(), "o": mk.o * 1.0001, "h": mk.h * 1.0001, "l": mk.l * 1.0001, "c": mk.c * 1.0001,
          "spread_mean": mk.sp.copy(), "n": mk.n.copy()}
    out = S.TMarket3(symbol, m1, mk.end_s)
    if symbol == BTC:
        out._binance, out.klines = dict(mk._binance), dict(mk.klines)
    return out


# ───────────────────────────── frames built here: the rules of 7.3 and 7.4 ─────────────────────────────

BASE = {"d": dict(net=100.0, net_x15=90.0, net_x2=80.0, trades=40, max_dd=50.0, profit_dd=2.0, pos_q=8, n_q=12,
                  pos_q_share=8 / 12),
        "v": dict(net=60.0, net_x15=55.0, net_x2=50.0, trades=30, max_dd=30.0, profit_dd=2.0, pos_q=7, n_q=12,
                  pos_q_share=7 / 12),
        "dv": dict(net=160.0, net_x15=145.0, net_x2=130.0, trades=70, max_dd=60.0, profit_dd=3.0, pos_q=15, n_q=24,
                   pos_q_share=15 / 24)}
OTHER = dict(net_ex5=20.0, r_ex5=1.5, r_per_trade=0.2, r_per_year=3.0, r14_per_trade=0.2, r14_per_year=3.0,
             sharpe_w=1.0, x2_same_x2=0.9)


def frames(rows, values=None, status=None, dup=None):
    """grid, results, statuses and duplicates for the Variants ``rows``: every row qualifies on BASE's numbers unless
    ``values`` {vid: {(window, column): value}} says otherwise; every row selectable (or VST information, examinable)
    unless ``status`` {vid: (status_7_2, examinable_required, not_ranked)}."""
    values, status, dup = dict(values or {}), dict(status or {}), dict(dup or {})
    grid = D.grid_frame([(v.params["module"], v) for v in rows])
    recs = []
    for v in rows:
        for w in D.windows_of(v.symbol):
            r = {"vid": v.id, "symbol": v.symbol, "window": w, **OTHER, **BASE.get(w, BASE["d"])}
            r.update({c: x for (ww, c), x in values.get(v.id, {}).items() if ww == w})
            recs.append(r)
    res = pd.DataFrame(recs)
    st = {}
    for v in rows:
        default = (SEL.VST_INFO if v.params["status"] == "VST information" else
                   SEL.SELECTABLE if v.params["status"] == "eligible" else SEL.NOT_ELIGIBLE, True, False)
        s72, exr, nr = status.get(v.id, default)
        st[v.id] = {"status_7_2": s72, "examinable_required": exr, "not_ranked": nr,
                    "not_ranked_on": "dv" if nr else ""}
    status_df = pd.DataFrame.from_dict(st, orient="index")
    status_df.index.name = "vid"
    return grid, res, status_df, pd.Series({v.id: dup.get(v.id, "") for v in rows})


def _v(symbol, tf, module, rule, side="LS", filt="F0", exit="X0", stop="S2", **kw):
    return C.variant(symbol, tf, module, rule, side, filt, exit, stop, **kw)


def test_the_six_rules_at_their_thresholds():
    rows = [_v(GOLD, "4H", "st", "ST", filt=f) for f in ("F0", "E200", "F1", "ADX20", "D50", "STH", "F2-1D")] + [
        _v(GOLD, "1D", "st", "ST", filt=f) for f in ("F0", "E200", "F1")] + [_v(GOLD, "1H", "st", "ST")]
    ids = [v.id for v in rows]
    vals = {
        ids[0]: {("d", "net_x15"): 0.0},                                         # rule 1: > 0 at x1.5, strict
        ids[1]: {("dv", "trades"): 30, ("d", "trades"): 15},                     # rule 2: 30 / 15 inclusive: passes
        ids[2]: {("dv", "trades"): 29},                                          # rule 2: one short on dv
        ids[3]: {("d", "profit_dd"): 1.0, ("d", "pos_q"): 6, ("d", "pos_q_share"): 0.5},   # rule 3 inclusive
        ids[4]: {("d", "profit_dd"): np.nan},                                    # rule 3: no drawdown fails
        ids[5]: {("v", "net"): 0.0, ("dv", "net_ex5"): -1.0},                    # rules 4 and 5
        ids[6]: {("dv", "net_x2"): -0.01, ("d", "pos_q_share"): 5 / 12},         # rules 6 and 3's quarters
        ids[7]: {("dv", "trades"): 15, ("d", "trades"): 8},                      # 1D: 15 and 8, inclusive
        ids[8]: {("d", "trades"): 7},                                            # 1D: 7 of 8 in d
        ids[9]: {("d", "net"): -5.0, ("v", "net"): -1.0},                        # rules 1 and 4
        ids[10]: {("d", "trades"): 14},                                          # 1H: 15 in d
    }
    grid, res, st, dup = frames(rows, vals)
    q = SEL.qualification(res, grid, st, dup).set_index("vid")
    rules = q[list(SEL.RULES)].astype(bool)
    assert not rules.loc[ids[0], "q1"] and rules.loc[ids[0]].drop("q1").all()
    assert q.loc[ids[1], "qualifies"] and not q.loc[ids[2], "q2"]
    assert q.loc[ids[3], "qualifies"] and not q.loc[ids[4], "q3"]
    assert list(rules.loc[ids[5]]) == [True, True, True, False, False, True]
    assert list(rules.loc[ids[6]]) == [True, True, False, True, True, False]
    assert q.loc[ids[7], "qualifies"] and not q.loc[ids[8], "q2"] and not q.loc[ids[10], "q2"]
    assert list(rules.loc[ids[9]]) == [False, True, True, False, True, True]
    assert (q.min_trades.to_dict()[ids[7]], q.min_trades_d.to_dict()[ids[7]]) == (15, 8)
    assert q.qualifies.tolist() == q[list(SEL.RULES)].all(axis=1).tolist()
    assert list(q.reset_index().columns) == list(SEL.QUAL_COLUMNS)


def test_the_order_of_7_4_and_its_ties():
    rows = pd.DataFrame({"vid": ["x|b", "x|B", "x|a", "x|c", "x|d", "x|e", "x|f"],
                         "dv_profit_dd": [2.0, 2.0, 2.0, np.nan, -1.0, 2.0, np.nan],
                         "d_profit_dd": [1.5, 1.5, 1.5, 9.0, 3.0, 4.0, np.nan]})
    # dv P/DD highest first; ties to d's; then the id by code point ('B' < 'a' < 'b'); a missing P/DD last
    assert SEL.rank_order(rows) == ["x|e", "x|B", "x|a", "x|b", "x|d", "x|c", "x|f"]


def test_champions_the_vst_information_champion_and_the_finalists():
    st4 = lambda module, rule, **kw: _v(GOLD, "4H", module, rule, **kw)            # noqa: E731
    rows = [st4("st", "ST"), st4("st", "ST", side="LO"), st4("ppst", "PP"), st4("pmax", "PMAX"),
            _v(GOLD, "4H", "combo", "PMAX", filt="AG-PPST", signal="pmax"), st4("vst", "VS-T"),
            _v(GOLD, "4H", "combo", "VS-T", filt="HF200", signal="vst"), st4("rmi", "RMI"), st4("ps", "SNP"),
            st4("smb", "SMB"), st4("smb", "SMB", side="LO"), st4("at", "AT"),
            _v(BTC, "4H", "st", "ST"), _v(BTC, "4H", "pmax", "PMAX")]
    ids = [v.id for v in rows]
    pdd = dict(zip(ids, (5, 6, 4, 7, 6.5, 10, 11, 20, 15, 9, 8, 3, 2, 1)))
    vals = {vid: {("dv", "profit_dd"): float(x)} for vid, x in pdd.items()}
    vals[ids[13]][("v", "net")] = -1.0                                              # BTC's PMAX does not qualify
    status = {ids[7]: (SEL.NOT_EXAMINABLE, False, False), ids[8]: (SEL.SELECTABLE, True, True)}
    grid, res, st, dup = frames(rows, vals, status, {ids[9]: ids[10]})
    q = SEL.qualification(res, grid, st, dup).set_index("vid")
    assert q.qualifies.sum() == 13 and q.loc[ids[13], "qualifies"] == False                       # noqa: E712
    gold = q[q.symbol == GOLD]
    assert [v for v in gold.index if gold.ranked[v]] == [ids[i] for i in (0, 1, 2, 3, 4, 10, 11)]
    order = gold[gold.ranked].sort_values("rank").index.tolist()
    assert order == [ids[i] for i in (10, 3, 4, 1, 0, 2, 11)]                      # dv P/DD 8, 7, 6.5, 6, 5, 4, 3
    champs = gold[gold.champion].sort_values("champion_rank")
    assert champs.index.tolist() == [ids[10], ids[3], ids[4], ids[1], ids[2], ids[11]]
    assert champs.family.tolist() == ["SMB", "PMAX", "COMBO", "ST", "PPST", "AT"]
    # the finalists: SMB; PMAX; COMBO trades PMAX's signal (skipped); ST; three at most (PPST and AT are not)
    assert gold[gold.finalist].index.tolist() == [ids[1], ids[3], ids[10]]
    assert gold.loc[ids[4], "group"] == "PMAX" and gold.loc[ids[4], "role"] == SEL.ROLE_CHAMPION
    # the VST information champion: COMBO's VST-signal HF200 row (higher P/DD), never COMBO's champion
    assert gold.loc[ids[6], "vst_champion"] and gold.loc[ids[6], "role"] == SEL.ROLE_VST
    assert gold.loc[ids[6], "vst_rank"] == 1 and gold.loc[ids[5], "vst_rank"] == 2 and not gold.loc[ids[6], "ranked"]
    # never ranked: not examinable (RMI), 3.5 Part 3's data (PS), a duplicate (SMB LS); they still qualify
    for i in (7, 8, 9):
        assert gold.loc[ids[i], "qualifies"] and not gold.loc[ids[i], "ranked"] and pd.isna(gold.loc[ids[i], "rank"])
    assert gold.loc[ids[9], "duplicate_of"] == ids[10] and not gold.loc[ids[9], "mt_once"]
    assert gold.mt_once.sum() == len(gold) - 1
    btc = q[q.symbol == BTC]
    assert btc[btc.finalist].index.tolist() == [ids[12]]                            # fewer than three: one
    assert SEL.roles_of(q.reset_index()) == ([(SEL.ROLE_FINALIST, ids[10]), (SEL.ROLE_FINALIST, ids[3]),
                                              (SEL.ROLE_CHAMPION, ids[4]), (SEL.ROLE_FINALIST, ids[1]),
                                              (SEL.ROLE_CHAMPION, ids[2]), (SEL.ROLE_CHAMPION, ids[11]),
                                              (SEL.ROLE_VST, ids[6]), (SEL.ROLE_FINALIST, ids[12])])
    # the VST rows not examinable on a required window: no VST information champion
    grid, res, st, dup = frames(rows, vals, {**status, ids[5]: (SEL.VST_INFO, False, False),
                                             ids[6]: (SEL.VST_INFO, False, False)}, {ids[9]: ids[10]})
    q2 = SEL.qualification(res, grid, st, dup)
    assert not q2.vst_champion.any() and q2.vst_rank.isna().all()
    ch = SEL.champions_table(q.reset_index())
    assert list(ch.columns) == list(SEL.CHAMP_COLUMNS)
    line = ch[(ch.symbol == GOLD)].set_index("family")
    assert line.loc["VST", "champion"] == "none" and line.loc[SEL.VST_INFO, "champion"] == ids[6]
    assert line.loc["RMI", "champion"] == "none" and line.loc["COMBO", "champion"] == ids[4]


def test_the_duplicate_rule():
    st = lambda rule, *a, **kw: _v(GOLD, "4H", "st", rule, *a, **kw)                # noqa: E731
    rows = [st("ST-PINE"), st("ST"), st("ST-SAR", stop="S0"), st("ST", filt="E200"),
            _v(GOLD, "4H", "ppst", "PP"), _v(BTC, "4H", "st", "ST"), _v(BTC, "4H", "st", "ST-PINE"),
            _v(GOLD, "1H", "st", "ST"), _v(GOLD, "1H", "st", "ST-PINE"), st("ST", "LO"), st("ST-PINE", "LO")]
    ids = [v.id for v in rows]
    same = [("2021-02-01 04:00:00+00:00", 1, "2021-02-03 08:00:00+00:00"),
            ("2021-02-03 08:00:00+00:00", -1, "2021-02-09 12:00:00+00:00")]
    other = [("2021-02-01 04:00:00+00:00", 1, "2021-02-03 12:00:00+00:00")]
    lists = {ids[0]: same, ids[1]: same, ids[2]: same, ids[3]: same, ids[4]: same, ids[5]: same, ids[6]: other,
             ids[9]: same, ids[10]: same[:1]}                                       # ids[7], ids[8]: no dv trade
    tr = pd.DataFrame([{"vid": vid, "window": "dv", "cost": 1.0, "entry_time": a, "side": s, "exit_time": z}
                       for vid, xs in lists.items() for a, s, z in xs])
    grid = D.grid_frame([(v.params["module"], v) for v in rows])
    dup = SEL.duplicates(grid, tr)
    assert dup[ids[0]] == ids[1] and dup[ids[1]] == ""            # listed first; the main rule's row is the original
    assert dup[ids[2]] == dup[ids[3]] == dup[ids[4]] == ""        # another stop, filter or module table
    assert dup[ids[6]] == ""                                      # BTC: other trades
    assert dup[ids[8]] == ids[7]                                  # two rows without a dv trade: identical lists
    assert dup[ids[10]] == ""                                     # LO: one trade fewer
    with pytest.raises(ValueError, match="dv trades at x1.0"):
        SEL.duplicates(grid, tr.assign(cost=1.5))


# ───────────────────────────── 7.2: the statuses are DATA.md part 2's ─────────────────────────────

def test_the_statuses_come_from_data_md_part_2(reference, tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    with pytest.raises(D.DataOrderError, match="DATA.md part 2"):
        SEL.statuses(d, reference.grid)
    vst = f"{GOLD}|4H|VST|VS-T|LS|F0|X0|S2"
    SS.write_data_files(d, reference.grid, {STUB.PEEKK[GOLD]: ("e2", "warm-up"), vst: ("e1", "data")},
                        {STUB.PEEK1[BTC]: "dv"})
    st = SEL.statuses(d, reference.grid)
    assert set(st.index) == set(reference.grid[reference.grid.symbol.isin(S.SYMBOLS)].vid)
    assert st.loc[STUB.PEEKK[GOLD], "status_7_2"] == SEL.NOT_EXAMINABLE and st.loc[STUB.PEEKK[BTC],
                                                                                    "status_7_2"] == SEL.SELECTABLE
    assert st.loc[vst, "status_7_2"] == SEL.VST_INFO and not st.loc[vst, "examinable_required"]
    assert st.loc[STUB.PEEK1[BTC], "not_ranked"] and st.loc[STUB.PEEK1[BTC], "not_ranked_on"] == "dv"
    assert st.loc[f"{GOLD}|4H|VST|VS-P|LS|F0|X0|S2", "status_7_2"] == SEL.NOT_ELIGIBLE
    p = d / DATA.FILES["status"]
    good = p.read_text()
    p.write_text(good.replace("not examinable", "selectable", 1))                  # not the rows' statuses
    with pytest.raises(SEL.SelectError, match="is not the statuses"):
        SEL.statuses(d, reference.grid)
    p.write_text(good)
    fewer = reference.grid[reference.grid.vid != STUB.ORACLE[GOLD]]
    with pytest.raises(SEL.SelectError, match="lines of rows not in the grid"):
        SEL.statuses(d, fewer)
    SS.write_data_files(d, fewer)
    with pytest.raises(SEL.SelectError, match="without a line"):
        SEL.statuses(d, reference.grid)


# ───────────────────────────── select on the stub run ─────────────────────────────

def _independent(res: pd.DataFrame, grid: pd.DataFrame, st: pd.DataFrame, dup: pd.Series) -> pd.DataFrame:
    """7.3 and 7.4 written again here from the plan's text (not with tradeiq3_select's functions)."""
    out = []
    by = {w: res[res.window == w].set_index("vid") for w in ("d", "v", "dv")}
    for r in grid[grid.symbol.isin(S.SYMBOLS)].itertuples(index=False):
        d, v, dv = by["d"].loc[r.vid], by["v"].loc[r.vid], by["dv"].loc[r.vid]
        lo_dv, lo_d = (15, 8) if r.tf == "1D" else (30, 15)
        rules = [d.net > 0 and d.net_x15 > 0, dv.trades >= lo_dv and d.trades >= lo_d,
                 bool(d.profit_dd >= 1.0) and bool(d.pos_q_share >= 0.5), v.net > 0, dv.net_ex5 > 0, dv.net_x2 > 0]
        s = st.loc[r.vid]
        ok = all(rules)
        free = dup[r.vid] == "" and not s.not_ranked
        out.append({"vid": r.vid, "symbol": r.symbol, "family": r.family, "group": r.group, "qualifies": ok,
                    "ranked": ok and free and s.status_7_2 == "selectable",
                    "vst": ok and free and s.status_7_2 == "VST information" and bool(s.examinable_required),
                    "a": float(dv.profit_dd), "b": float(d.profit_dd)})
    q = pd.DataFrame(out)

    def key(x):
        return ((0, -x.a) if np.isfinite(x.a) else (1, 0.0)) + ((0, -x.b) if np.isfinite(x.b) else (1, 0.0)) + (x.vid,)
    roles = []
    for s in S.SYMBOLS:
        g = sorted([x for x in q[(q.symbol == s) & q.ranked].itertuples()], key=key)
        champs = [x for i, x in enumerate(g) if x.family not in {y.family for y in g[:i]}]
        groups = []
        for x in champs:
            fin = len(groups) < 3 and x.group not in groups
            groups += [x.group] if fin else []
            roles.append(("finalist" if fin else "champion", x.vid))
        vs = sorted([x for x in q[(q.symbol == s) & q.vst].itertuples()], key=key)
        roles += [("vst-information-champion", vs[0].vid)] if vs else []
    return q, roles


def test_select_writes_the_selection_and_its_files(reference, sealed):
    d = prepared(reference, sealed)
    sel = select_stubs(d)
    qual = pd.read_csv(d / SEL.QUAL_FILE, float_precision="round_trip", keep_default_na=False, na_values=[""])
    for c in ("duplicate_of", "role", "not_ranked_on"):
        qual[c] = qual[c].fillna("").astype(str)
    assert qual.vid.tolist() == reference.grid[reference.grid.symbol.isin(S.SYMBOLS)].vid.tolist()
    assert list(qual.columns) == list(SEL.QUAL_COLUMNS)
    res = D.read_results(d)
    dv = res[res.window == "dv"].set_index("vid")
    assert (qual.set_index("vid").dv_profit_dd.dropna() == dv.profit_dd.loc[qual.vid].dropna()).all()   # exact
    mine, roles = _independent(res, reference.grid, sel.status, sel.dup)
    assert qual.qualifies.astype(bool).tolist() == mine.qualifies.tolist()
    assert qual.ranked.astype(bool).tolist() == mine.ranked.tolist()
    assert sel.roles == roles and roles
    for s in S.SYMBOLS:                                                             # the oracle wins its family
        assert (SEL.ROLE_FINALIST, STUB.ORACLE[s]) in roles or (SEL.ROLE_CHAMPION, STUB.ORACLE[s]) in roles
        assert not any(v == STUB.PEEKK[s] for _r, v in roles)                       # not examinable here
    q = qual.set_index("vid")
    for s in S.SYMBOLS:                                                             # the two copies (the stub's)
        assert q.loc[SS.SNP_A[s], "duplicate_of"] == STUB.PEEK1[s] and q.loc[SS.SNP_A[s], "qualifies"]
        assert not q.loc[SS.SNP_A[s], "ranked"] and not q.loc[SS.SNP_A[s], "mt_once"]
        assert q.loc[SS.PINE[s], "duplicate_of"] == STUB._vid(s, "4H", "ST", "ST")
        assert q.loc[STUB.PEEK1[s], "duplicate_of"] == "" and q.loc[STUB.PEEK1[s], "mt_once"]
    assert set(q.index[q.duplicate_of != ""]) == set(SS.SNP_A.values()) | set(SS.PINE.values())
    ch = pd.read_csv(d / SEL.CHAMPS_FILE, keep_default_na=False)
    assert len(ch) == 2 * (len(SEL.FAMILIES) + 1) and set(ch.champion[ch.champion != "none"]) == {v for _r, v in roles}
    text = (d / SEL.CANDIDATES_MD).read_text()
    for vid in q.index[q.qualifies.astype(bool)]:                                   # every qualifier
        assert f"`{vid.replace('|', chr(92) + '|')}`" in text, vid
    for role, vid in roles:                                                         # every champion with its role
        line = next(x for x in text.splitlines() if f"`{vid.replace('|', chr(92) + '|')}`" in x and role in x)
        assert line
    assert "would-be champions and finalists" in text and "duplicate of" in text
    assert not PRE_2021.search(text)                                                 # 3.4: nothing before 2021
    draft = SEL.read_frozen(d, SEL.DRAFT_MD)
    assert draft.roles == roles and "blob tradeiq3_stub_select.py" in draft.blobs
    assert {"blob tradeiq3.py", "blob tradeiq3_select.py"} <= set(draft.info_blobs)
    assert not (d / SEL.FINALISTS_MD).exists()


def test_select_never_ranks_what_the_data_files_hold_out(reference, sealed):
    vst = f"{GOLD}|4H|VST|VS-T|LS|F0|X0|S2"
    d = prepared(reference, sealed, {**PEEKK_OUT, vst: ("e2", "warm-up")}, {STUB.ORACLE[BTC]: "dv"})
    q = select_stubs(d, decisions=False).qual.set_index("vid")
    assert not q.loc[vst, "vst_champion"] and pd.isna(q.loc[vst, "vst_rank"])     # VST information, not examinable
    assert q.loc[STUB.ORACLE[BTC], "qualifies"] and not q.loc[STUB.ORACLE[BTC], "ranked"]   # 3.5 Part 3
    assert not q.loc[STUB.ORACLE[BTC], "champion"] and q.loc[STUB.ORACLE[GOLD], "champion"]
    assert not (d / SEL.RD_DIR).exists()
    assert "were not written" in (d / SEL.CANDIDATES_MD).read_text()


def _rebuilt(vid: str, e: pd.DataFrame, b: pd.DataFrame, n: int, tf: str, side: str) -> M.Exec:
    """An Exec rebuilt from the re-derivation's two decision tables (nothing of the rule module)."""
    f = lambda c: e[c].to_numpy(np.float64)                                          # noqa: E731
    E = M.entries(e.bar.to_numpy(np.int64), e.side.to_numpy(np.int64), stop_level=f("stop_level"),
                  stop_dist=f("stop_dist"), target_level=f("target_level"), target_dist=f("target_dist"),
                  target_r=f("target_r"), be_r=f("be_r"), risk=f("risk"), tag=e.tag.to_numpy(np.int64),
                  close_gap=e.close_gap.astype(str).eq("True").to_numpy())
    per = {}
    ix = b.bar.to_numpy(np.int64)
    for c in ("exit_long", "exit_short", "tighten_be"):
        a = np.zeros(n, bool)
        a[ix] = b[c].astype(str).eq("True").to_numpy()
        per[c] = a
    for c in ("tighten_long", "tighten_short"):
        a = np.full(n, np.nan)
        a[ix] = b[c].to_numpy(np.float64)
        per[c] = None if np.isnan(a).all() else a
    if side == "LO":
        per["exit_short"] = None
    if not per["tighten_be"].any():
        per["tighten_be"] = None
    return M.event_exec(tf, entries=E, label=vid, **per)


def test_the_rederivation_inputs_rebuild_the_runs_trades(reference, sealed):
    d = prepared(reference, sealed)
    sel = select_stubs(d)
    rd = d / SEL.RD_DIR
    man = SEL.read_manifest(d)
    assert [tuple(x) for x in man["roles"]] == sel.roles and man["export_from"] == "2021-01-01"
    for name, sha in man["files"].items():
        assert SEL._sha256(rd / name) == sha
    ent = pd.read_csv(rd / SEL.RD_FILES["entries"], float_precision="round_trip", keep_default_na=False,
                      na_values={c: [""] for c in ("stop_dist", "stop_level", "target_level", "target_dist",
                                                   "target_r", "be_r", "risk", "atr14", "risk14")})
    bars = pd.read_csv(rd / SEL.RD_FILES["bars"], float_precision="round_trip", keep_default_na=False,
                       na_values={c: [""] for c in ("tighten_long", "tighten_short")})
    assert (pd.to_datetime(ent.close_time) > pd.Timestamp("2021-01-01", tz="UTC")).all()       # 3.4
    assert (pd.to_datetime(bars.close_time) > pd.Timestamp("2021-01-01", tz="UTC")).all()
    for f in rd.iterdir():
        body = gzip.decompress(f.read_bytes()).decode() if f.suffix == ".gz" else f.read_text()
        assert not PRE_2021.search(body) or f.name == SEL.RD_FILES["manifest"], f.name   # its kline file names
    want = pd.read_csv(rd / SEL.RD_FILES["trades"], dtype=str, keep_default_na=False)
    run_lines = pd.concat([pd.read_csv(d / D.trades_file(w), dtype=str, keep_default_na=False)
                           for w in SEL.SELECTION_WINDOWS], ignore_index=True)
    run_lines = run_lines[run_lines.vid.isin([v for _r, v in sel.roles])].reset_index(drop=True)
    pd.testing.assert_frame_equal(want, run_lines)                                   # run's own lines
    vm = sel.vmap
    checked = 0
    for role, vid in sel.roles:
        key, v = vm[vid]
        mk = SS.LOADER(v.symbol, D.RUN_END)
        n = len(S.Context3(mk).bars(v.tf))
        ex = _rebuilt(vid, ent[ent.vid == vid], bars[bars.vid == vid], n, v.tf, v.params["side"])
        for w in SEL.SELECTION_WINDOWS:
            a, z = S.window_span3(w, v.symbol)
            for cost in D.COSTS:
                r = S.run_exec3(mk, ex, a, z, cost)
                tr = r.trades.drop(columns=["entry_ix", "exit_ix"])
                tr.insert(0, "cost", cost)
                tr.insert(0, "window", w)
                tr.insert(0, "vid", vid)
                got = D2._as_str_frame(tr, D.TRADE_COLS)
                exp = want[(want.vid == vid) & (want.window == w) & (want.cost == str(cost))].reset_index(drop=True)
                pd.testing.assert_frame_equal(got, exp)
                checked += len(got)
    assert checked == len(want) > 0
    sc = pd.read_csv(rd / SEL.RD_FILES["scores"], dtype=str, keep_default_na=False)
    res = pd.read_csv(d / D.RESULTS_FILE, dtype=str, keep_default_na=False)
    res = res[res.vid.isin([v for _r, v in sel.roles]) & res.window.isin(SEL.SELECTION_WINDOWS)]
    pd.testing.assert_frame_equal(sc, res.reset_index(drop=True))
    assert set(pd.read_csv(rd / SEL.RD_FILES["quarters"]).window) == set(SEL.SELECTION_WINDOWS)
    assert set(pd.read_csv(rd / SEL.RD_FILES["weekly"]).window) == set(SEL.SELECTION_WINDOWS)


def test_select_refuses_other_data_and_after_the_freeze(reference, sealed, tmp_path, monkeypatch):
    d = prepared(reference, sealed)
    with pytest.raises(SEL.SelectError, match="data_sha1"):
        SEL.select(d, SS.MODULES, SS.COUNTS, loader=_moved, log=quiet)
    assert not (d / SEL.QUAL_FILE).exists() and not (d / SEL.CANDIDATES_MD).exists()    # nothing half-written
    other = prepared(reference, tmp_path / "other")
    (other / SEL.FINALISTS_MD).write_text("frozen")
    with pytest.raises(FileExistsError, match="would rewrite"):
        select_stubs(other)
    (sealed / "ABANDONED.md").write_text("Entry: none\n")
    with pytest.raises(S.SealedError, match="ABANDONED.md"):
        select_stubs(d)
    (sealed / "ABANDONED.md").unlink()
    real = tmp_path / "real"
    real.mkdir()
    monkeypatch.setattr(D, "REAL_STUDY_DIR", real)
    for kw, what in (({"counts": SS.COUNTS}, "count table"), ({"loader": SS.LOADER}, "market loader"),
                     ({}, "rule module 'st' from")):
        args = {"modules": SS.MODULES, "counts": None, "loader": None, **kw}
        with pytest.raises(D.StudyFolderError, match=what):
            SEL.select(real, log=quiet, **args)
        with pytest.raises(D.StudyFolderError, match=what):
            SEL.freeze(real, log=quiet, **args)
    assert not list(real.iterdir())


def test_select_says_when_the_code_is_not_runs_and_then_writes_no_decisions(reference, sealed, tmp_path):
    d = prepared(reference, sealed)
    code = tmp_path / "code" / "tradeiq3_stub_select.py"                # the stubs' file, edited after the run
    code.parent.mkdir()
    code.write_text(Path(SS.__file__).read_text() + "\n# edited after the run\n")
    edited = {k: SimpleNamespace(**{**vars(m), "__file__": str(code)}) for k, m in SS.MODULES.items()}
    logs = []
    SEL.select(d, edited, SS.COUNTS, loader=SS.LOADER, log=logs.append)
    assert any(x.startswith("WARNING: tradeiq3_stub_select.py differ") for x in logs)
    text = (d / SEL.CANDIDATES_MD).read_text()
    assert "**Stale results:** tradeiq3_stub_select.py" in text and "were not written" in text
    assert not (d / SEL.RD_DIR).exists()


def test_the_grammar_of_finalists_md():
    text = "\n".join(["# x", "```text", "finalist XAUUSDm|4H|ST|ST|LS|F0|X0|S2",
                      "vst-information-champion XAUUSDm|4H|VST|VS-T|LS|F0|X0|S2", "sha256 grid.csv ab12",
                      "env python 3.10.11", "blob tradeiq3_market.py 1234", "info-blob tradeiq3.py 5678",
                      "allow tradeiq2_market._marks tradeiq2_market.py 9abc",
                      "data BTCUSDm served_until 2026-11-13 00:00:00+00:00", "data XAUUSDm klines_sha1 (none)",
                      "kline BTCUSDT-1h-2021-01.zip size 1234", "```", "free text with champion words", ""])
    fz = SEL.parse_frozen(text)
    assert fz.roles == [("finalist", "XAUUSDm|4H|ST|ST|LS|F0|X0|S2"),
                        ("vst-information-champion", "XAUUSDm|4H|VST|VS-T|LS|F0|X0|S2")]
    assert fz.inputs == {"grid.csv": "ab12"} and fz.env == {"env python": "3.10.11"}
    assert fz.blobs == {"blob tradeiq3_market.py": "1234"} and fz.info_blobs == {"blob tradeiq3.py": "5678"}
    assert fz.allow == {"tradeiq2_market._marks": ("tradeiq2_market.py", "9abc")}
    assert fz.data == {("BTCUSDm", "served_until"): "2026-11-13 00:00:00+00:00", ("XAUUSDm", "klines_sha1"): ""}
    assert fz.klines == {"BTCUSDT-1h-2021-01.zip": "size 1234"}
    with pytest.raises(ValueError, match="unreadable line"):
        SEL.parse_frozen("```text\nchampion\n```\n")
    with pytest.raises(ValueError, match="unreadable line"):
        SEL.parse_frozen("```text\nwinner XAUUSDm|4H|ST|ST|LS|F0|X0|S2\n```\n")


# ───────────────────────────── freeze ─────────────────────────────

def test_freeze_writes_finalists_md_once_and_the_guard_sees_it(reference, sealed):
    d = prepared(reference, sealed)                                     # the guard's own folder (S.STUDY_DIR)
    sel = select_stubs(d)
    report(d, sel.roles)
    f = freeze_stubs(d)
    assert f == d / SEL.FINALISTS_MD and S.frozen() and not S.both_frozen()        # round 2 is not frozen
    h = (d / (SEL.FINALISTS_MD + ".sha256")).read_text()
    assert h == f"{SEL._sha256(f)}  FINALISTS.md\n"
    fz = SEL.read_frozen(d)
    assert fz.roles == sel.roles
    snap = D.CodeSnapshot.take(SS.MODULES)
    assert fz.blobs == {k: snap.blobs[k] for k in snap.result_keys()} and fz.env == snap.env
    assert set(fz.info_blobs) == {"blob tradeiq3.py", "blob tradeiq3_select.py", "blob tradeiq3_data.py",
                                  "blob tradeiq2.py"}
    assert set(fz.allow) == {a for a, _f in SEL.shim_allow_list()} and len(fz.allow) > 10
    assert fz.allow["tradeiq2_market._run_single"] == ("tradeiq2_market.py", snap.blobs["blob tradeiq2_market.py"])
    info = D.read_run_info(d)
    for s in (GOLD, BTC, FX):
        assert fz.data[(s, "data_sha1")] == info[info.symbol == s].data_sha1.iloc[0]
    assert fz.klines and set(fz.inputs) >= {D.GRID_FILE, D.RESULTS_FILE, SEL.QUAL_FILE, SEL.REDERIVATION_MD,
                                             SEL.CHECKS_FILE, "rederivation/MANIFEST.json", DATA.FILES["status"]}
    for name, sha in fz.inputs.items():
        assert SEL._sha256(d / name) == sha, name
    text = f.read_text()
    for role, vid in sel.roles:                                         # every row, its words and its id
        line = next(x for x in text.splitlines() if x.startswith(tuple(f"{j}. `{vid}`" for j in range(1, 20))))
        assert f"({role};" in line and SS.MODULES["st"].describe(sel.vmap[vid][1]) in line
    chk = pd.read_csv(d / SEL.CHECKS_FILE, keep_default_na=False)
    assert len(chk) == 4 * len(sel.roles) and chk.result.astype(str).eq("True").all()
    assert set(chk.window) == {"d", "cw-a", "cw", "cw-b"}
    assert set(zip(chk.window, chk.cut)) == {("d", "2024-01-01"), ("cw-a", "2024-01-01"), ("cw", "2026-11-01"),
                                              ("cw-b", "2026-11-01")}
    body = text.split("## The data identity")[0]
    assert not PRE_2021.search(body)                    # 3.4: only 7.5 item 3's data block names the store's spans
    with pytest.raises(FileExistsError, match="written once"):
        freeze_stubs(d)
    with pytest.raises(S.SealedError, match="FINALISTS.md"):
        select_stubs(d)
    with pytest.raises(S.SealedError, match="FINALISTS.md"):
        D.run(d, SS.MODULES, SS.COUNTS, loader=SS.LOADER, log=quiet)


def test_freeze_refuses_a_would_be_champion_that_looks_ahead(reference, sealed):
    d = prepared(reference, sealed, not_examinable={})                  # the several-bar peek is selectable
    sel = select_stubs(d)
    assert all((SEL.ROLE_FINALIST, STUB.PEEKK[s]) in sel.roles for s in S.SYMBOLS)
    report(d, sel.roles)
    with pytest.raises(SEL.FreezeError, match=re.escape(SEL.VOID)) as e:
        freeze_stubs(d)
    assert all(STUB.PEEKK[s] in str(e.value) for s in S.SYMBOLS) and STUB.PEEK1[GOLD] not in str(e.value)
    chk = pd.read_csv(d / SEL.CHECKS_FILE, keep_default_na=False)
    bad = chk[chk.result.astype(str) != "True"]
    assert set(bad.vid) == set(STUB.PEEKK.values())                     # caught; the one-bar peek is not (D12)
    assert bad.differs.str.contains("n_candidates").all()
    assert not (d / SEL.FINALISTS_MD).exists() and not S.frozen()


def test_freeze_refuses_until_7_5_is_done(reference, sealed, tmp_path, monkeypatch):
    d = prepared(reference, sealed)
    sel = select_stubs(d, decisions=False)
    with pytest.raises(SEL.FreezeError, match="re-derivation's inputs do not exist"):
        freeze_stubs(d)
    sel = select_stubs(d)
    with pytest.raises(SEL.FreezeError, match="REDERIVATION.md does not exist"):
        freeze_stubs(d)
    report(d, sel.roles[:-1])
    with pytest.raises(SEL.FreezeError, match="does not name 1 would-be"):
        freeze_stubs(d)
    report(d, sel.roles)
    qp = d / SEL.QUAL_FILE
    good = qp.read_text()
    qp.write_text(good.replace(",finalist,", ",champion,", 1))
    with pytest.raises(SEL.FreezeError, match="not the selection"):
        freeze_stubs(d)
    qp.write_text(good)
    cp = d / SEL.CHAMPS_FILE
    champs = cp.read_text()
    cp.write_text(champs.replace(",finalist,", ",champion,", 1))
    with pytest.raises(SEL.FreezeError, match="not the champions"):
        freeze_stubs(d)
    cp.write_text(champs)
    entries = d / SEL.RD_DIR / SEL.RD_FILES["entries"]
    keep = entries.read_bytes()
    entries.write_bytes(gzip.compress(b"vid\n", mtime=0))
    with pytest.raises(SEL.FreezeError, match="not the file the manifest records"):
        freeze_stubs(d)
    entries.write_bytes(keep)
    code = tmp_path / "code" / "tradeiq3_stub_select.py"                # the stubs' file, edited after the run
    code.parent.mkdir()
    code.write_text(Path(SS.__file__).read_text() + "\n# edited after the run\n")
    edited = {k: SimpleNamespace(**{**vars(m), "__file__": str(code)}) for k, m in SS.MODULES.items()}
    with pytest.raises(SEL.FreezeError, match="tradeiq3_stub_select.py differ"):
        freeze_stubs(d, modules=edited)
    with pytest.raises(SEL.FreezeError, match="data_sha1 differ"):
        freeze_stubs(d, loader=_moved)
    with pytest.raises(D.GridError, match="needs every rule module"):
        SEL.freeze(d, {k: m for k, m in SS.MODULES.items() if k != "at"}, SS.COUNTS, loader=SS.LOADER, log=quiet)
    info = pd.read_csv(d / D.INFO_FILE, dtype=str, keep_default_na=False)          # the store's spans (7.5 item 3)
    info.loc[info.symbol == GOLD, ["store_first_tick", "store_last_tick"]] = ["first tick", "last tick"]
    info.to_csv(d / D.INFO_FILE, index=False)
    monkeypatch.setattr(D, "store_spans", lambda: {GOLD: {"store_first_tick": "first tick",
                                                          "store_last_tick": "a later tick"}})
    with pytest.raises(SEL.FreezeError, match="XAUUSDm: the store's span differs from run_info.csv") as e:
        freeze_stubs(d)
    assert "a later tick" not in str(e.value)                           # named, never printed (3.4)
    monkeypatch.setattr(D, "store_spans", lambda: {GOLD: {"store_first_tick": "first tick",
                                                          "store_last_tick": "last tick"}})
    assert not (d / SEL.FINALISTS_MD).exists() and not (d / (SEL.FINALISTS_MD + ".sha256")).exists()
    assert freeze_stubs(d).exists()                                     # all done: it freezes
    assert SEL.read_frozen(d).data[(GOLD, "store_last_tick")] == "last tick"


def test_the_command_line_hands_select_and_freeze_over(reference, sealed, tmp_path, monkeypatch, capsys):
    d = prepared(reference, sealed)
    assert D.main(["select", "--study-dir", str(d), "--rules", SS.__file__]) == 0
    assert (d / SEL.CANDIDATES_MD).exists() and (d / SEL.RD_DIR / SEL.RD_FILES["manifest"]).exists()
    assert D.main(["freeze", "--study-dir", str(d), "--rules", SS.__file__]) == 2
    assert "REDERIVATION.md does not exist" in capsys.readouterr().err
    report(d, SEL.read_manifest(d)["roles"])
    assert D.main(["freeze", "--study-dir", str(d), "--rules", SS.__file__]) == 0 and S.frozen()
    assert D.main(["select", "--study-dir", str(d), "--rules", SS.__file__]) == 2   # refused after the freeze
    assert SEL.main(["select", "--rules", SS.__file__]) == 2                        # --rules needs --study-dir
    real = tmp_path / "real"
    real.mkdir()
    monkeypatch.setattr(D, "REAL_STUDY_DIR", real)
    assert SEL.main(["freeze", "--rules", SS.__file__, "--study-dir", str(real)]) == 2
    assert "--rules is for tests" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        SEL.main(["exam"])


# ───────────────────────────── 7.5 item 3: BTC's kline files; run's own path (the store's spans, 3.4) ──────────────

def test_freeze_records_btcs_kline_files_without_a_btc_champion(reference, sealed):
    """7.5 item 3 has no condition: FINALISTS.md names BTC's Binance files with their sha256 also when BTC has no
    would-be champion (the manifest then lists no BTC market): from the BTC market the data check loads again."""
    g = reference.grid
    d = prepared(reference, sealed, {**PEEKK_OUT, **{v: ("e1", "warm-up") for v in g[g.symbol == BTC].vid}})
    sel = select_stubs(d)
    assert sel.roles and not any(vid.startswith(BTC) for _r, vid in sel.roles)
    assert BTC not in SEL.read_manifest(d)["markets"]
    assert not SEL.read_frozen(d, SEL.DRAFT_MD).klines                         # select loaded no BTC market
    assert "This draft holds no `kline` line" in (d / SEL.DRAFT_MD).read_text()
    report(d, sel.roles)
    freeze_stubs(d)
    want = dict(S.kline_files3(SS.LOADER(BTC, D.RUN_END)))
    assert want and SEL.read_frozen(d).klines == want


def test_freeze_refuses_kline_files_that_are_not_runs_or_the_manifests(reference, sealed, monkeypatch):
    d = prepared(reference, sealed)
    sel = select_stubs(d)
    assert any(vid.startswith(BTC) for _r, vid in sel.roles)
    report(d, sel.roles)
    mp = d / SEL.RD_DIR / SEL.RD_FILES["manifest"]
    good = mp.read_text()
    man = json.loads(good)
    man["markets"][BTC]["klines"][0][1] = "0" * 64                              # one file with another sha256
    mp.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    with pytest.raises(SEL.FreezeError, match="lists other BTC kline files"):
        freeze_stubs(d)
    assert not (d / SEL.CHECKS_FILE).exists()                                   # refused before the cut checks
    mp.write_text(good)
    # the list's sha1 must be run_info.csv's binance_sha1 (on the store's path, where run records one)
    btc = SS.LOADER(BTC, D.RUN_END)
    files = S.kline_files3(btc)
    assert D.kline_sha1(files) == REAL_BINANCE_IDENTITY(btc)                    # binance_identity's own hash
    monkeypatch.setattr(D, "_load_default", SS.LOADER)                          # no loader given
    for sha1 in ("b" * 40, D.kline_sha1(files)):
        info = pd.read_csv(d / D.INFO_FILE, dtype=str, keep_default_na=False)
        info.loc[info.symbol == BTC, "binance_sha1"] = sha1                     # as run's binance_identity gave it
        info.to_csv(d / D.INFO_FILE, index=False)
        monkeypatch.setattr(D, "binance_identity", lambda mk, x=sha1: x)
        sel = SEL.select(d, SS.MODULES, SS.COUNTS, log=quiet)
        report(d, sel.roles)
        if sha1 == "b" * 40:
            with pytest.raises(SEL.FreezeError, match="not run_info.csv's binance_sha1"):
                SEL.freeze(d, SS.MODULES, SS.COUNTS, require_all=False, log=quiet)
            assert not (d / SEL.FINALISTS_MD).exists()
    assert SEL.freeze(d, SS.MODULES, SS.COUNTS, require_all=False, log=quiet).exists()
    fz = SEL.read_frozen(d)
    assert fz.klines == dict(files) and fz.data[(BTC, "binance_sha1")] == D.kline_sha1(files)


def test_a_store_refresh_refuses_the_freeze_until_run_and_select_run_again(reference, sealed, monkeypatch):
    """On run's own path the store's spans are recorded; a refresh after run (later ticks, the same data served to
    2026-11-13) refuses the freeze, naming the symbols and no tick. The remedy the refusal names clears it: run (which
    recomputes no row: the spans stamp its _market part only) and select again. One symbol run again leaves the other
    refused until it is run again too."""
    d = prepared(reference, sealed)
    now = {"spans": {s: {"store_first_tick": f"{s} first tick", "store_last_tick": f"{s} last tick"}
                     for s in (GOLD, BTC, FX)}}
    monkeypatch.setattr(D, "_load_default", SS.LOADER)                          # no loader given: nothing real read
    monkeypatch.setattr(D, "binance_identity", lambda mk: "")                   # the stub run's: no row moves
    monkeypatch.setattr(D, "store_spans", lambda: now["spans"])
    st = D.run(d, SS.MODULES, SS.COUNTS, workers=1, log=quiet)
    assert st["computed"] == 0 and st["missing"] == [] and SEL.store_span_changes(D.read_run_info(d)) == []
    sel = SEL.select(d, SS.MODULES, SS.COUNTS, log=quiet)
    report(d, sel.roles)
    rows = {p: p.stat().st_mtime_ns for p in (d / D.PARTS / D.RUN_JOB).rglob("*.pkl.gz")}
    now["spans"] = {**now["spans"], **{s: {"store_first_tick": f"{s} first tick", "store_last_tick": f"{s} later"}
                                       for s in (GOLD, BTC)}}
    with pytest.raises(SEL.FreezeError, match=re.escape("Run `run` and `select` again")) as e:
        SEL.freeze(d, SS.MODULES, SS.COUNTS, require_all=False, log=quiet)
    msg = str(e.value)
    assert f"{GOLD}: the store's span differs" in msg and f"{BTC}: the store's span differs" in msg
    assert FX not in msg and "later" not in msg and "first tick" not in msg            # 3.4: no tick printed
    assert D.run(d, SS.MODULES, SS.COUNTS, symbols=[GOLD], workers=1, log=quiet)["computed"] == 0
    assert SEL.store_span_changes(D.read_run_info(d)) == [f"{BTC}: the store's span differs from run_info.csv"]
    assert D.run(d, SS.MODULES, SS.COUNTS, workers=1, log=quiet)["computed"] == 0
    assert SEL.store_span_changes(D.read_run_info(d)) == []
    assert {p: p.stat().st_mtime_ns for p in rows} == rows                          # no row part rewritten
    sel = SEL.select(d, SS.MODULES, SS.COUNTS, log=quiet)
    report(d, sel.roles)
    assert SEL.freeze(d, SS.MODULES, SS.COUNTS, require_all=False, log=quiet).exists()
    fz = SEL.read_frozen(d)
    assert fz.data[(GOLD, "store_last_tick")] == f"{GOLD} later"
    assert fz.data[(FX, "store_last_tick")] == f"{FX} last tick"


PLANTED = "bar 2 closes at 2020-12-01 08:00:00 at 1801.25"     # what a message could say about a bar outside dv
LEAKS = ("bar 2", "2020-12", "1801.25", "During handling", "direct cause")


def _failing(vid: str, when=lambda ctx: True):
    """The select stubs with ``vid``'s build raising PLANTED (on the markets ``when`` says)."""
    def build(v, ctx):
        if v.id == vid and when(ctx):
            raise ValueError(PLANTED)
        return SS.build(v, ctx)
    return {k: SimpleNamespace(**{**vars(m), "build": build}) for k, m in SS.MODULES.items()}


def test_on_the_store_path_select_and_freeze_withhold_an_exceptions_message(reference, sealed, monkeypatch):
    d = prepared(reference, sealed)
    sel = select_stubs(d)
    report(d, sel.roles)
    champ = sel.roles[0][1]
    with pytest.raises(ValueError, match=re.escape(PLANTED)):                  # a test's market: the message kept
        SEL.select(d, _failing(champ), SS.COUNTS, loader=SS.LOADER, log=quiet)
    monkeypatch.setattr(D, "_load_default", SS.LOADER)                          # no loader given: nothing real read
    monkeypatch.setattr(D, "binance_identity", lambda mk: "")                   # the stub run's
    with pytest.raises(D.WithheldError) as e:
        SEL.select(d, _failing(champ), SS.COUNTS, log=quiet)
    text = str(e.value)
    assert D.WITHHELD in text and "ValueError at " in text and champ in text and "in build" in text, text
    assert "in rederivation_inputs" in text and "(its decisions for the re-derivation)" in text, text
    assert not any(x in text for x in LEAKS), text
    cut = _failing(champ, lambda ctx: int(ctx.mk.end_s) < STUB.END_S)            # on a market cut at a window's end
    with pytest.raises(D.WithheldError) as e:
        SEL.freeze(d, cut, SS.COUNTS, require_all=False, log=quiet)
    text = str(e.value)
    assert D.WITHHELD in text and "ValueError at " in text and champ in text and "in recompute" in text, text
    assert "a market cut at the window's end" in text and not any(x in text for x in LEAKS), text
    assert not (d / SEL.FINALISTS_MD).exists() and not (d / SEL.CHECKS_FILE).exists()


def test_a_per_bar_array_of_the_wrong_length_is_refused_without_its_shape_or_the_bar_count():
    with pytest.raises(SEL.SelectError) as e:
        SEL._per_bar(np.zeros(1234, bool), 1235, "b", "exit_long")
    assert "exit_long" in str(e.value) and not re.search(r"\d", str(e.value))      # 3.4: no count from the data start
    assert SEL._per_bar(None, 3, "b", "buy") is None
    assert SEL._per_bar([1, 0, 2], 3, "f", "tighten_long").dtype == np.float64
    assert SEL._per_bar([1, 0, 2], 3, "b", "buy").tolist() == [True, False, True]


def test_freeze_withholds_an_exception_reading_the_stores_metadata(monkeypatch):
    """The store's spans are its own metadata whatever the loader (their ticks lie past 2026-11-13): an exception
    reading them is reported by its type and code sites only; a change is named by the symbol, never a tick."""
    info = pd.DataFrame({"symbol": [GOLD, BTC], "store_first_tick": ["gold first tick", "btc first tick"],
                         "store_last_tick": ["gold last tick", "btc last tick"]})

    def broken():
        raise ValueError(PLANTED)
    monkeypatch.setattr(D, "store_spans", broken)
    with pytest.raises(D.WithheldError) as e:
        SEL.store_span_changes(info)
    text = str(e.value)
    assert text.startswith("store_span_changes: the store's spans (its metadata): ValueError at "), text
    assert "in store_span_changes > " in text and "in broken" in text, text
    assert D.WITHHELD in text and not any(x in text for x in LEAKS), text
    monkeypatch.setattr(D, "store_spans", lambda: {GOLD: {"store_first_tick": "gold first tick",
                                                          "store_last_tick": "gold later tick"},
                                                   BTC: {"store_first_tick": "btc first tick",
                                                         "store_last_tick": "btc last tick"}})
    assert SEL.store_span_changes(info) == [f"{GOLD}: the store's span differs from run_info.csv"]
    assert SEL.store_span_changes(info.assign(store_first_tick="", store_last_tick="")) == []   # none recorded


def test_the_kline_problems_are_named_and_none_when_the_lists_agree():
    """7.5 item 3's Binance files at freeze (``kline_problems``): the list of the BTC market loaded again, against
    run_info.csv's binance_sha1 (where run recorded one) and the manifest's list (where BTC has a would-be champion);
    on the store's markets an empty list is refused."""
    files = [("BTCUSDT-1h-2026-10.zip", "a" * 64), ("BTCUSDT-1h-2026-11-01.zip", "b" * 64)]
    info = pd.DataFrame({"symbol": [GOLD, BTC], "binance_sha1": ["", D.kline_sha1(files)]})
    man = {"markets": {BTC: {"klines": [list(x) for x in files]}}}
    for manifest in (None, {"markets": {}}, man):                               # without and with a BTC champion
        assert SEL.kline_problems(info, manifest, files, real=True) == []
    assert SEL.kline_problems(info.assign(binance_sha1=""), None, [], real=False) == []     # a test's loader
    assert SEL.kline_problems(info.assign(binance_sha1=""), None, [], real=True) == [
        "the BTC market loaded again lists no Binance 1h kline file"]
    other = [files[0], (files[1][0], "c" * 64)]                                  # one file with another sha256
    assert SEL.kline_problems(info, None, other, real=True) == [
        "the sha1 of the BTC market's Binance 1h kline files is not run_info.csv's binance_sha1"]
    assert SEL.kline_problems(info.assign(binance_sha1=D.kline_sha1(other)), man, other, real=True) == [
        f"{SEL.RD_DIR}/{SEL.RD_FILES['manifest']} lists other BTC kline files than the BTC market loaded again"]


# ───────────────────────────── the plan's constants and the static scan ─────────────────────────────

def test_the_constants_are_the_plans():
    assert SEL.MIN_TRADES == {"1H": 30, "4H": 30, "1D": 15} and SEL.MIN_TRADES_D == {"1H": 15, "4H": 15, "1D": 8}
    assert (SEL.MIN_PDD, SEL.MIN_POS_Q, SEL.N_FINALISTS) == (1.0, 0.5, 3)               # 7.3, 7.4
    assert SEL.SELECTION_WINDOWS == ("d", "v", "dv") and SEL.FAMILIES == C.FAMILIES      # 7.1, 7.3
    assert D.FREEZE_CUT_WINDOWS == ("d", "cw-a", "cw", "cw-b")                           # 7.5 item 2
    assert {w: S.window_span3(w, GOLD)[1] for w in D.FREEZE_CUT_WINDOWS} == {
        "d": "2024-01-01", "cw-a": "2024-01-01", "cw": "2026-11-01", "cw-b": "2026-11-01"}
    assert SEL.EXPORT_FROM == "2021-01-01" and len(SEL.RULE_TEXT) == 6
    assert D.HANDOVER["select"][:2] == ("backtesting.research.tradeiq3_select", True)
    assert D.HANDOVER["freeze"][:2] == ("backtesting.research.tradeiq3_select", True)
    assert all(len(r) > 40 and "DEVIATIONS.md" not in r[:20] for r in SEL.READINGS)


def test_the_select_module_its_stubs_and_its_tests_pass_the_static_scan():
    for rel in ("backtesting/research/tradeiq3_select.py", "tests/tradeiq3_stub_select.py",
                "tests/test_tradeiq3_select.py"):
        found = STATIC.scan(rel).findings
        assert not found, "\n".join(map(str, found))
