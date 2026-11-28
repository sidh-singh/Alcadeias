"""
Round 2 of the entry filters on the bots' designs, the Supertrend family (``backtesting/research/bot_filters2.py``; plan
``backtest_results/bot_filters_trend/PREREG.md``).

Everything here runs on synthetic markets (hand-made M1 random walks; synthetic Binance volume), on stub engine hooks
of bot_filters2 itself (``_prepare``, ``_trend``, ``_warm``, ``SEC_TASK``, ``TICK_TASK``, ``BASKET_TASK``) and on
hand-made result files. No market data is read, no profit or loss is computed on real bars, and no module attribute of
round 1, of study 4's ports or of the engine is assigned (the guards of the frozen studies stay as they are).

* The registry: the 31 filters of PREREG 3.2 in its table order, pairs in that order, the seven Turtle exits, the
  stage-1 ids per base and the plan's maximum of 245 variants; a stacked base's engine ids.
* The windows: T0 per symbol, T1 / T2 as round 1's, the re-scores and the accounts' windows; the stretches of
  consecutive kept periods when the data rule drops one.
* The plan: every command refuses while PREREG.md does not match PREREG.md.sha256 (PREREG 11, step 1).
* The guard: every sealed window (T0, T1, T2, forward) and every load past 2026-11-13 refused before both freezes,
  base designs included, and opened after both; one freeze or a bad hash keeps it shut; study 4's valid abandonment
  needs only this round's freeze, an invalid one does not count (study 4's own rule for the named entry, the two
  studies agreeing), this round's own abandonment opens nothing; the hard floor always. Every wrapper (the stage
  runners, the Turtle runner and its exit plans, the confirmation, the exam, the base rate, the re-score, the
  comparison, the page export, FilterBook2's loads) refuses before it reads anything, and gets past the guard after
  both freezes.
* The filters: each round-2 family equals its definition on study 4's port (port A) on the same bars; PSX equals PS's
  own trend state; round-1 ids are round 1's FilterBook's, so a stacked base's filter is round 1's; steps and masks
  AND the parts across rounds; the always-block reference allows nothing.
* Causality: a value takes effect at the first row at or after its bar's close; the allow series up to T do not change
  when the bars after T are removed, cut where a value changes (sides, masks, exits, every port output, the volume).
* The warm-up rule: W per family as the plan's table; closed bars; the merge check (a planted difference fails, the
  merge bar); zero-volume runs inside and before a period's span; examinability; the eligible set (T0 >= 2 periods,
  T1 / T2 at least half, VST never, pairs on the periods both are warm, the stack left out, T0 waived when the data
  rule leaves it not examinable).
* The data rule: holes against gold's timetable (weekend, daily break, holidays) and BTC's every minute; the expected
  M1 bars pro-rated; the decisions (dropped, kept per second only, kept).
* The runners on stub hooks: a stacked base's variant is the stack AND the filter on the engine, written back as the
  base's own id with its port blobs; resume; a changed port blob makes rows stale and they run again; the identity
  checks (their files, and again on the rows) gate every variant; the entries of PREREG 12, items 7 and 6, the
  eligibility and the warm-up rows on the port of now, and the admitted ports gate every filter; after a port change
  stage 2 ranks the singles of now, reruns the stale pairs, and the old pairs are never candidates.
* The Turtle: its exits from the ports' events through round 1's ``turtle_exit_plan``, its gates through
  ``turtle_filtered``, every account guarded.
* The score, pairs, candidates and finalists (round 1's functions on eligible variants), the exam's words ("passes",
  "passes (loses less)", "fails", "not examinable"), the share blocked, the overall words, the freeze (the audit, the
  blobs, the versions) and its refusal of changed code, multiple testing over rounds 1 and 2, the compare gate and the
  export (compare_page's contract v2, source bot_filters_trend), BUILD.md's blocks.
"""

from __future__ import annotations

import hashlib
import math

import numpy as np
import pandas as pd
import pytest

from backtesting.research import bot_filters as B
from backtesting.research import bot_filters2 as B2
from backtesting.research import compare_page as CP
from backtesting.research import external as X
from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq_market as TM
from backtesting.research import tradeiq3_ind_at as P_AT
from backtesting.research import tradeiq3_ind_pmax as P_PMAX
from backtesting.research import tradeiq3_ind_ppst as P_PPST
from backtesting.research import tradeiq3_ind_ps as P_PS
from backtesting.research import tradeiq3_ind_rmi as P_RMI
from backtesting.research import tradeiq3_ind_smb as P_SMB
from backtesting.research import tradeiq3_ind_st as P_ST
from backtesting.research import tradeiq3_ind_vst as P_VST
from backtesting.research import tradeiq2_ind_coil as COIL

SKELETON = B2.REPO_ROOT / "backtest_results" / "bot_filters_trend" / "BUILD.md"


@pytest.fixture(autouse=True)
def folders(tmp_path, monkeypatch):
    """This round's and study 4's folders, empty: no FINALISTS.md, the sealed windows are shut. This round's holds a
    frozen stand-in plan (PREREG.md with its sha256) and the skeleton's copy of BUILD.md. Round 1's folder (read only)
    and the porting notes point at empty test folders too."""
    d, s4, r1, notes = tmp_path / "round2", tmp_path / "study4", tmp_path / "round1", tmp_path / "porting"
    for p in (d, s4, r1, notes):
        p.mkdir()
    (d / "BUILD.md").write_text(SKELETON.read_text(encoding="utf-8"), encoding="utf-8")
    _freeze_file(d, "PREREG.md", "# the plan (a test's stand-in)\n")
    monkeypatch.setattr(B2, "STUDY_DIR", d)
    monkeypatch.setattr(B2, "STUDY4_DIR", s4)
    monkeypatch.setattr(B2, "ROUND1_DIR", r1)
    monkeypatch.setattr(B2, "PORTING_DIR", notes)
    saved = dict(B._G)
    yield d
    B._G.clear()
    B._G.update(saved)


def _freeze_file(folder, name="FINALISTS.md", body="# frozen\n"):
    (folder / name).write_text(body, encoding="utf-8")
    h = hashlib.sha256((folder / name).read_bytes()).hexdigest()
    (folder / f"{name}.sha256").write_text(f"{h}  {name}\n", encoding="utf-8")


def _finalists_md(folder, chosen=None):
    """FINALISTS.md as ``freeze2`` writes it, with the code identity of now (the exam then accepts it)."""
    chosen = chosen or {}
    lines = ["# frozen", "", "| Base | Finalist | Rule | Development score | Confirmed score |", "|---|---|---|---|---|"]
    for k, b in B2.BASES.items():
        fins = chosen.get(k, [])
        lines += [f"| {b.name} | `{v}` | x | 1.0 | 1.0 |" for v in fins] or [f"| {b.name} | none | | | |"]
    lines += ["", "Code (git blob ids):", ""] + [f"- `{p}`: {bid}" for p, bid in B2.code_identity().items()]
    lines += ["", "Interpreter and libraries:", ""] + [f"- {k}: {v}" for k, v in B2.env_versions().items()]
    _freeze_file(folder, body="\n".join(lines) + "\n")


def _open_both(folders, chosen=None):
    _finalists_md(folders, chosen)
    _freeze_file(B2.STUDY4_DIR)


ITEM7 = "## D1. PREREG 12, item 7: what the drafts printed about bars outside 2021-01-01 to 2026-11-13\n"


def _append_csv(p, rows):
    """Rows appended to a CSV of strings, as the commands append theirs."""
    old = pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame()
    pd.concat([old, pd.DataFrame(rows).astype(str)], ignore_index=True).to_csv(p, index=False)


def _identity_ok(folder, key):
    """A passing identity check of a base in its driver's file (PREREG 2), with the drivers' columns."""
    b = B2.base_of(key)
    if b.role == "stacked":
        rows, name = [dict(base=key, stack=b.stack, accounts=24, five_year_final=2010.0, difference="")], \
            "identity_stacked.csv"
    elif b.engine == "bars":
        rows = [dict(vid=v, final=3546.56, dd=1.0, trades=9, published_final=3546.56, published_dd=1.0,
                     published_trades=9, equals_published=True, windows=24, gate_identical=24,
                     empty_overlay_identical=24, inert_overlay_identical=24, dev_accounts=24)
                for v in ("BASE", "ALLOW")]
        name = "identity_turtle.csv"
    else:
        rows, name = [dict(symbol=b.symbol, base=key, equals_published=True, fills_identical=True, dev_accounts=24)], \
            f"identity_{b.symbol}.csv"
    _append_csv(folder / name, rows)


def _periods_of(symbol):
    return {f"{n}_periods": ";".join(w.name for w in qs) for n, (qs, _) in B2.exam_windows2(symbol).items()}


def _ready(folder, key, vids, ports=(), item7=True):
    """Everything a Development run of ``vids`` on ``key`` waits for, as the commands write it: the base's identity
    check, the entries of PREREG 12, item 7 and item 6 (for ``ports``), the porting notes, and each filter's warm-up
    rows and eligibility (eligible, every period) on the port blobs of now."""
    b = B2.base_of(key)
    _identity_ok(folder, key)
    text = (folder / "DEVIATIONS.md").read_text() if (folder / "DEVIATIONS.md").exists() else ""
    if item7 and ITEM7 not in text:
        text += ITEM7
    for i, k in enumerate(ports):
        (B2.PORTING_DIR / f"{k}.md").write_text("notes\n")
        text += f"## D{6 + i}. PREREG 12, item 6: tradeiq3_ind_{k}.py after the freeze\n"
    (folder / "DEVIATIONS.md").write_text(text)
    el, warm = [], []
    for v in vids:
        var = B.Variant(v)
        for evid, item in ([(v, var.exit)] if var.kind == "exit" else [(f, f) for f in var.fids]):
            el.append(dict(base=key, vid=evid, eligible=True, **_periods_of(b.symbol), port_blobs=B2.port_blobs(evid)))
            warm += [dict(item=item, window=n, period=w.name, examinable=True, port_blobs=B2.item_blobs(item))
                     for n, (qs, _) in B2.exam_windows2(b.symbol).items() for w in qs]
    if el:
        _append_csv(folder / "eligible.csv", el)
        _append_csv(folder / f"warmup_{b.symbol}.csv", warm)


# ───────────────────────────── synthetic markets ─────────────────────────────

def _m1(start: str, days: int, step_s: int = 180, seed: int = 7, level: float = 1800.0, vol: float = 0.6) -> dict:
    """Hand-made M1 bars: a random walk from ``start``, one bar every ``step_s`` seconds (180: 480 a day, so every
    UTC day is a full D1 bar)."""
    rng = np.random.default_rng(seed)
    t0 = TM.s_of(start)
    n = days * 86400 // step_s
    t = t0 + step_s * np.arange(n, dtype=np.int64)
    c = level + np.cumsum(rng.normal(0, vol, n))
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + rng.uniform(0, vol / 2, n)
    lo = np.minimum(o, c) - rng.uniform(0, vol / 2, n)
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": np.full(n, 0.2),
            "n": rng.integers(1, 60, n).astype(float)}


def _book(symbol: str = "XAUUSDm", start: str = "2022-01-03", days: int = 70, seed: int = 7, m1=None,
          zero_hours=()) -> B2.FilterBook2:
    """A FilterBook2 over hand-made bars (no store). BTC gets synthetic hourly Binance volume (``zero_hours``: hours,
    counted from the start, with volume 0)."""
    m1 = m1 or _m1(start, days, seed=seed, level=1800.0 if symbol == "XAUUSDm" else 30000.0,
                   vol=0.6 if symbol == "XAUUSDm" else 25.0)
    bk = object.__new__(B2.FilterBook2)
    bk.symbol, bk.end = symbol, str(TM.utc(int(m1["t"][-1]) + 60).tz_localize(None))
    bk.mk = TM.TMarket(symbol, m1, int(m1["t"][-1]) + 60)
    bk.history_from = str(TM.utc(int(m1["t"][0])))
    bk._lines, bk._sides, bk._ports, bk._volume = {}, {}, {}, {}
    bk.store_dir = B2.REPO_ROOT / "no_store"
    if symbol.startswith("BTC"):
        hours = np.unique((m1["t"] // 3600) * 3600)
        v = np.random.default_rng(seed + 1).uniform(50, 500, len(hours))
        v[list(zero_hours)] = 0.0
        bk.mk._binance = {"t": hours, "volume": v, "off_hour": np.zeros(len(hours), bool)}
    return bk


def _r1_book(bk: B2.FilterBook2) -> B.FilterBook:
    """Round 1's FilterBook on the same market."""
    r1 = object.__new__(B.FilterBook)
    r1.symbol, r1.end, r1.mk, r1.history_from = bk.symbol, bk.end, bk.mk, bk.history_from
    r1._lines, r1._sides = {}, {}
    return r1


# ───────────────────────────── the registry and the windows ─────────────────────────────

def test_the_31_filters_of_prereg_3_2_in_its_table_order():
    want = [f"{f}-{tf}" for f in ("ST", "PMAX", "PPST", "AT", "RMI", "VST", "PSX", "SMB", "E200", "ADX20")
            for tf in ("H1", "H4", "D1")] + ["DE50-D1"]
    assert list(B2.SINGLE_IDS2) == want and len(set(want)) == 31
    with pytest.raises(ValueError):
        B2.filter_of2("HMA-H4")                                     # no HMA filter (the Hull Suite is dropped)
    assert B2.filter_of2("PSX-H4").port is None and B2.filter_of2("SMB-D1").port == "smb"
    with pytest.raises(ValueError):
        B2.filter_of2("DE50-H1")
    assert B2.EXITS2 == ("X-ST-H4", "X-ST-D1", "X-PMAX-H4", "X-PMAX-D1", "X-PPST-H4", "X-PPST-D1", "X-AT-D1")
    # 31 x 7 = 217 singles and 7 Turtle exits; with up to 3 pairs per base, at most 245 variants (PREREG 3.5)
    singles = sum(len([v for v in B2.stage1_vids2(k) if B.Variant(v).kind == "single"]) for k in B2.BASES)
    exits = sum(len([v for v in B2.stage1_vids2(k) if B.Variant(v).kind == "exit"]) for k in B2.BASES)
    assert (singles, exits, singles + exits + 3 * len(B2.BASES)) == (217, 7, 245)
    assert B2.stage1_vids2("xau_top2_s100")[:2] == ["BASE", "ST-H1"]          # no identity filter on a stacked base
    assert B2.stage1_vids2("xau_v3lite")[:2] == ["BASE", "ALLOW"]
    # without the study-4 ports: only the filters that read none (PSX, E200, ADX20, DE50)
    no_port = [v for v in B2.stage1_vids2("btc_turtle", ports=()) if v not in ("BASE", "ALLOW")]
    assert {B2.filter_of2(v).family for v in no_port} == {"PSX", "E200", "ADX20", "DE50"} and len(no_port) == 10
    assert "EXIT:X-AT-D1" in B2.stage1_vids2("btc_turtle", ports=("at",))


def test_pairs_ids_and_engine_ids():
    assert B2.pair_vid2("E200-H1", "ST-D1") == "ST-D1&E200-H1" == B2.pair_vid2("ST-D1", "E200-H1")
    B2.check_vids2(["BASE", "ALLOW", "BLOCK", "ST-D1&E200-H1", "EXIT:X-PPST-H4"])
    for bad in ("E200-H1&ST-D1", "SIDE200-D1", "EXIT:HA-M1-H4", "ST-H1&ST-H1"):
        with pytest.raises(ValueError):
            B2.check_vids2([bad])
    assert B2.engine_vid("xau_top2_s100", "BASE") == "SLOPE100-D1"
    assert B2.engine_vid("xau_top2_msd", "ST-H4&RMI-D1") == "MSD-D1&ST-H4&RMI-D1"
    assert B2.engine_vid("xau_top2", "ST-H4") == "ST-H4"
    assert B2.vid_ports("ST-H4&RMI-D1") == ("rmi", "st") and B2.vid_ports("EXIT:X-AT-D1") == ("at",)
    assert B2.is_info_only("VST-H4") and B2.is_info_only("ST-H1&VST-D1") and not B2.is_info_only("ST-H1")


def test_the_windows_of_prereg_4():
    g, b = B2.T0_QUARTERS["XAUUSDm"], B2.T0_QUARTERS["BTCUSDm"]
    assert [(w.name, w.start, w.end) for w in g] == [("2016Q2", "2016-04-01", "2016-07-01"),
                                                    ("2016Q3", "2016-07-01", "2016-10-01"),
                                                    ("2016Q4", "2016-10-01", "2017-01-01")]
    assert [(w.name, w.start, w.end) for w in b] == [("2018Q2", "2018-04-01", "2018-07-01"),
                                                    ("2018Q3", "2018-07-01", "2018-10-01"),
                                                    ("T0-stub", "2018-10-01", "2018-11-13")]
    assert (B2.T0_CONT["XAUUSDm"].start, B2.T0_CONT["BTCUSDm"].end) == ("2016-04-01", "2018-11-13")
    assert list(B2.exam_windows2("XAUUSDm")) == ["t0", "t1", "t2"] and list(B2.exam_windows2("BTCUSDm")) == ["t0", "t1"]
    assert B2.exam_windows2("XAUUSDm")["t2"] == (B.T2_QUARTERS, B.T2_CONT)
    assert {n: (w.start, w.end) for n, w in B2.RESCORES.items()} == {"fwd-1": ("2026-11-13", "2027-02-13"),
                                                                    "fwd-2": ("2026-11-13", "2027-05-13")}
    assert [w.name for w in B2.compare_windows("BTCUSDm")] == ["8y", "5y", "new", "t0", "1y"]
    assert B2.required_windows("xau_top2") == ("t0", "t1", "t2") and B2.required_windows("btc_top2") == ("t0", "t1")
    assert B2.required_windows("xau_top2_msd") == ("t0",)


# ───────────────────────────── the guard ─────────────────────────────

SEALED = {"XAUUSDm": [("2016-04-01", "2016-07-01"), ("2016-04-01", "2017-01-01"), ("2018-11-13", "2019-01-01"),
                      ("2017-01-03", "2017-04-01"), ("2026-11-13", "2026-11-26"), ("2021-01-01", "2026-11-20")],
          "BTCUSDm": [("2018-04-01", "2018-07-01"), ("2018-10-01", "2018-11-13"), ("2019-01-01", "2019-04-01"),
                      ("2026-11-13", "2026-11-27"), ("2020-12-31", "2021-04-01")]}


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_the_guard_refuses_every_sealed_window_before_both_freezes_and_opens_after(folders, symbol):
    for a, z in SEALED[symbol]:
        with pytest.raises(B2.SealedWindowError):
            B2.guard(symbol, a, z, "test")
    for w in B.DEV_WINDOWS:
        B2.guard(symbol, w.start, w.end, w.name)
    B2.guard_data_end(B2.DEV_END, "dev")
    with pytest.raises(B2.SealedWindowError):
        B2.guard_data_end("2026-11-14", "forward")
    _finalists_md(folders)                                   # this round alone: still shut
    with pytest.raises(B2.SealedWindowError, match="tradeiq_supertrend|study4"):
        B2.guard(symbol, *SEALED[symbol][0], "one freeze")
    _freeze_file(B2.STUDY4_DIR)                              # both: open
    for a, z in SEALED[symbol]:
        B2.guard(symbol, a, z, "after both freezes")
    B2.guard_data_end("2026-11-27", "forward")
    (B2.STUDY4_DIR / "FINALISTS.md").write_text("edited\n")  # study 4's hash no longer matches: shut again
    with pytest.raises(B2.SealedWindowError):
        B2.guard(symbol, *SEALED[symbol][0], "after an edit")


@pytest.mark.parametrize("symbol,a", [("XAUUSDm", "2016-03-31"), ("XAUUSDm", "2016-01-04"), ("BTCUSDm", "2018-03-01")])
def test_the_hard_floor_holds_always(folders, symbol, a):
    _open_both(folders)
    with pytest.raises(B2.SealedWindowError, match="hard floor"):
        B2.guard(symbol, a, "2016-07-01" if symbol == "XAUUSDm" else "2018-07-01", "floor")
    B2.guard(symbol, B2.HARD_FLOOR[symbol], "2018-11-13", "at the floor")


def test_abandonment_by_study_4_needs_this_rounds_freeze_only_if_valid(folders):
    _finalists_md(folders)
    s4 = B2.STUDY4_DIR
    (s4 / "DEVIATIONS.md").write_text("## D9. Study 4 is abandoned: the ports could not be reconciled\n")
    _freeze_file(s4, "ABANDONED.md", "Study 4 is abandoned.\nEntry: D9. Study 4 is abandoned\n")
    assert B2.abandoned(s4)
    B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "study 4 abandoned")
    # an entry that DEVIATIONS.md does not hold, or a bad hash: not an abandonment
    _freeze_file(s4, "ABANDONED.md", "Entry: D10. not there\n")
    assert not B2.abandoned(s4)
    with pytest.raises(B2.SealedWindowError):
        B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "no entry")
    _freeze_file(s4, "ABANDONED.md", "Entry: D9. Study 4 is abandoned\n")
    (s4 / "ABANDONED.md").write_text("Entry: D9. Study 4 is abandoned\nedited\n")
    assert not B2.abandoned(s4)
    # this round's own ABANDONED.md opens nothing, even with both freezes
    _freeze_file(s4)
    B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "both frozen")
    (folders / "ABANDONED.md").write_text("Entry: x\n")
    with pytest.raises(B2.SealedWindowError, match="abandoned"):
        B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "this round abandoned")


@pytest.mark.parametrize("abandoned_md,deviations,valid", [
    ("Entry: D1\n", "## D12. a later entry\n", False),                       # a label that only prefixes another
    ("DEVIATIONS.md entry: D12\n", "## D12. Study 4 is abandoned\n", True),   # study 4's other form of the line
    ("The entry: `D12`\n", "- **D12.** Study 4 is abandoned\n", True),        # quotes and bold marks set aside
    ("Entry: D9\n", "## D1. Readings\n\nSee D9 below for why.\n", False),     # a mention inside an entry's text
    ("Entry: D10\nEntry: D9\n", "## D9. abandoned\n", False),                 # the first Entry line is the one named
    ("Entry: D9\n", "### D9: abandoned\n", True),
    ("No entry named here\n", "## D9. abandoned\n", False),
])
def test_abandonment_reads_the_named_entry_as_study_4_does(folders, abandoned_md, deviations, valid):
    """PREREG 4.3: "it checks that the hash matches and that the named entry exists". Round 2's abandoned() is study
    4's rule exactly (``tradeiq3_market.abandoned``), so the two jointly sealed studies agree on every case."""
    from backtesting.research import tradeiq3_market as M3
    s4 = B2.STUDY4_DIR
    (s4 / "DEVIATIONS.md").write_text("# Deviations\n\n" + deviations)
    _freeze_file(s4, "ABANDONED.md", "Study 4 is abandoned.\n" + abandoned_md)
    assert B2.abandoned(s4) is valid and M3.abandoned(s4) is valid
    _finalists_md(folders)
    if valid:
        B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "study 4 abandoned")
    else:
        with pytest.raises(B2.SealedWindowError):
            B2.guard("XAUUSDm", "2016-04-01", "2016-07-01", "no valid abandonment")


def _wrappers(tmp_path, w: B.Window, symbol: str):
    """Every entry point of 4.3 in front of a window (a missing store: anything that reads would fail otherwise)."""
    nost = tmp_path / "no_store"
    tick = "xau_v3lite" if symbol == "XAUUSDm" else "btc_top2"
    return {
        "sec": lambda: B2.run_sec_stage2(tick, [B2.BASE], (w,), tmp_path / "a.csv", tmp_path / "d.csv", workers=1,
                                         store_dir=nost, log=lambda *x: None),
        "tick": lambda: B2.run_tick_stage2(tick, [B2.BASE], (w,), tmp_path / "a.csv", workers=1, seeds=(1,),
                                           store_dir=nost, log=lambda *x: None, daily_sink=tmp_path / "t.csv"),
        "bar": lambda: B2.run_bar_stage2("btc_turtle", [B2.BASE], (w,), tmp_path / "a.csv", tmp_path / "d.csv",
                                         store_dir=nost, log=lambda *x: None),
        "book": lambda: B2.FilterBook2(symbol, w.end, nost),
        "turtle": lambda: B2.TurtleRunner2(w.end, nost, log=lambda *x: None),
    }


SEALED_WINDOWS = [("XAUUSDm", B2.T0_QUARTERS["XAUUSDm"][0]), ("XAUUSDm", B.T1_QUARTERS[3]),
                  ("XAUUSDm", B.T2_QUARTERS[0]), ("BTCUSDm", B2.T0_QUARTERS["BTCUSDm"][2]),
                  ("BTCUSDm", B.Window("forward", "forward", "forward", "2026-11-13", "2026-11-27", True)),
                  ("XAUUSDm", B.Window("dev", "x", "past", "2026-08-13", "2026-11-20"))]


@pytest.mark.parametrize("symbol,w", SEALED_WINDOWS)
def test_every_wrapper_refuses_before_reading_and_passes_the_guard_after_both_freezes(folders, tmp_path, symbol, w):
    ws = _wrappers(tmp_path, w, symbol)
    for name, fn in ws.items():
        if name in ("book", "turtle") and B2.TM.s_of(w.end) <= B2.DEV_END_S:
            continue                                         # a load to a sealed window's end is not a load past it
        if name == "bar" and symbol != "BTCUSDm":
            continue
        with pytest.raises(B2.SealedWindowError):
            fn()
    _open_both(folders)
    for name, fn in ws.items():
        if name == "bar" and symbol != "BTCUSDm":
            continue
        with pytest.raises(Exception) as e:                  # past the guard: the missing store is what stops it
            fn()
        assert not isinstance(e.value, B2.SealedWindowError), name


def test_the_exam_base_rate_rescore_and_compare_refuse_before_both_freezes(folders, tmp_path):
    nost = tmp_path / "no_store"
    for fn in (lambda: B2.run_exam2("xau_top2", [], workers=1, store_dir=nost),
               lambda: B2.run_baserate2("btc_turtle", workers=1, store_dir=nost),
               lambda: B2.rescore2("xau_v3lite", "fwd-1", [], store_dir=nost),
               lambda: B2.run_compare2("xau_top2_s100", store_dir=nost),
               lambda: B2.compare_gate2("btc_top2")):
        with pytest.raises(B2.SealedWindowError):
            fn()
    with pytest.raises(SystemExit, match="compare refused"):
        B2.main(["compare", "--base", "xau_top2"])
    _open_both(folders)
    # past the guard: the exam then wants its data rule, the re-score a store that reaches its end, compare study
    # 4's exam
    with pytest.raises(FileNotFoundError):
        B2.run_exam2("xau_top2", [], workers=1, store_dir=nost)
    with pytest.raises(PermissionError, match="data end"):
        B2.rescore2("xau_v3lite", "fwd-1", [], store_dir=nost)
    with pytest.raises(B2.CompareRefused, match="study 4's exam"):
        B2.compare_gate2("btc_top2")


def test_the_exam_refuses_code_other_than_the_frozen_blobs(folders):
    _open_both(folders)
    B2.check_frozen_code()
    text = (folders / "FINALISTS.md").read_text()
    k = B2.code_identity()["backtesting/research/bot_filters.py"]
    (folders / "FINALISTS.md").write_text(text.replace(k, "0" * 40))
    with pytest.raises(B2.CodeChanged, match="bot_filters.py"):
        B2.check_frozen_code()
    (folders / "FINALISTS.md").write_text(text.replace(f"numpy: {np.__version__}", "numpy: 0.0.1"))
    with pytest.raises(B2.CodeChanged, match="numpy"):
        B2.check_frozen_code()


# ───────────────────────────── the filters' values ─────────────────────────────

def _complete(bk, tf, x):
    return np.asarray(x)[np.asarray(bk.bars(tf).complete, bool)]


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_each_family_is_its_definition_on_study_4s_ports(symbol):
    """The equality of the filter values with study 4's ports (PREREG 3.1), on the very bars of round 1."""
    bk = _book(symbol, days=75)
    for tf in B2.FILTER_TFS:
        b = bk.bars(tf)
        o, h, l, c = b.o, b.h, b.l, b.c
        v = bk.volume(tf)
        with np.errstate(invalid="ignore"):
            st = P_ST.st(o, h, l, c)
            pm = P_PMAX.pmax(o, h, l, c)
            pp = P_PPST.ppst(o, h, l, c)
            at = P_AT.at(o, h, l, c, v)
            rm = P_RMI.rmi(o, h, l, c, v)
            vs = P_VST.vst(o, h, l, c, v)
            sm = P_SMB.smb(o, h, l, c)
            want = {
                "ST": (np.isfinite(st["line"]) & (st["trend"] == 1), np.isfinite(st["line"]) & (st["trend"] == -1)),
                "PMAX": (np.isfinite(pm["pmax"]) & (pm["dir"] == 1), np.isfinite(pm["pmax"]) & (pm["dir"] == -1)),
                "PPST": (np.isfinite(pp["tsl"]) & (pp["trend"] == 1), np.isfinite(pp["tsl"]) & (pp["trend"] == -1)),
                "RMI": (rm["positive"], rm["negative"]),
                "SMB": (sm["prev_breakout_dir"] == 1, sm["prev_breakout_dir"] == -1),
                "E200": (c > I.ema(c, 200), c < I.ema(c, 200)),
                "ADX20": (COIL.adx(h, l, c, 14, 14) > 20, COIL.adx(h, l, c, 14, 14) > 20),
            }
            ok_v = np.isfinite(vs["st"]) & np.isfinite(I.hist(vs["atr"], 1))
            want["VST"] = (ok_v & (vs["dir"] == -1), ok_v & (vs["dir"] == 1))      # -1 is up in VST's own sign
            a1, a3 = I.hist(at["at"], 1), I.hist(at["at"], 3)
            ok_a = np.isfinite(at["at"]) & np.isfinite(at["at2"]) & ((at["at"] != at["at2"]) | (np.isfinite(a1) &
                                                                                             np.isfinite(a3)))
            want["AT"] = (ok_a & (at["color"] == 1), ok_a & (at["color"] == -1))
            if tf == "D1":
                want["DE50"] = (c > I.ema(c, 50), c < I.ema(c, 50))
        for fam, (wl, ws) in want.items():
            s = bk.sides(f"{fam}-{tf}")
            assert np.array_equal(s.tc, _complete(bk, tf, b.tc)), (fam, tf)
            assert np.array_equal(s.al, _complete(bk, tf, wl)) and np.array_equal(s.as_, _complete(bk, tf, ws)), \
                (fam, tf)
            if fam != "ADX20":
                assert not (s.al & s.as_).any(), (fam, tf)                  # strict: never both sides
        if tf == "H1":
            assert bk.sides("ST-H1").al.sum() > 50 and bk.sides("ST-H1").as_.sum() > 50
    # AT's colour on a tie follows its documented rule: green there only when AT[1] > AT[3]
    s = bk.sides("AT-H4")
    assert s.al.sum() + s.as_.sum() > 0


@pytest.mark.parametrize("tf,secs", [("H1", 3600), ("H4", 14400), ("D1", 86400)])
def test_psx_is_precision_snipers_own_trend_state(tf, secs):
    bk = _book("XAUUSDm", days=80)
    b = bk.bars(tf)
    prof = P_PS.profile(secs)
    assert (prof["fast_len"], prof["slow_len"], prof["trend_len"]) == B2.PSX_LENGTHS[tf]
    out = P_PS.ps(b.o, b.h, b.l, b.c, bk.volume(tf), t=b.t, tc=b.tc, tf_seconds=secs, mintick=0.001)
    assert np.array_equal(B2.psx_state(b.c, *B2.PSX_LENGTHS[tf]), out["trend_dir"])
    s = bk.sides(f"PSX-{tf}")
    assert np.array_equal(s.al, _complete(bk, tf, out["trend_dir"] == 1))
    assert np.array_equal(s.as_, _complete(bk, tf, out["trend_dir"] == -1))


def test_round_1_ids_are_round_1s_filterbook_so_a_stack_is_computed_as_round_1_computed_it():
    bk = _book("XAUUSDm", days=220)
    r1 = _r1_book(bk)
    for fid in ("SLOPE100-D1", "SIDE50-H4", "TSI-H1", "LGATE200-H1", "QQE-D1"):
        a, b = bk.sides(fid), r1.sides(fid)
        assert np.array_equal(a.tc, b.tc) and np.array_equal(a.al, b.al) and np.array_equal(a.as_, b.as_), fid
    assert bk.line("H4", "SMA50") is not None and bk.sides("SLOPE100-D1").al.any()
    rows = np.arange(TM.s_of("2022-03-01") * 1000, TM.s_of("2022-08-01") * 1000, 7_000_000, dtype=np.int64)
    got = bk.steps("SLOPE100-D1&ST-H1&E200-H4", rows)
    want = B.and_steps(B.and_steps(r1.steps("SLOPE100-D1", rows), B.bar_steps(rows, bk.sides("ST-H1"))),
                       B.bar_steps(rows, bk.sides("E200-H4")))
    T = rows[::3]
    assert all(np.array_equal(x, y) for x, y in zip(got.at(T), want.at(T)))
    T_s = np.arange(TM.s_of("2022-03-01"), TM.s_of("2022-08-01"), 5000, dtype=np.int64)
    al, ash = bk.masks("SLOPE100-D1&ST-H1", T_s)
    l1, s1 = r1.masks("SLOPE100-D1", T_s)
    l2, s2 = bk.sides("ST-H1").at(T_s)
    assert np.array_equal(al, l1 & l2) and np.array_equal(ash, s1 & s2)
    st = bk.steps("BLOCK", rows)
    assert not st.at(T)[0].any() and not st.at(T)[1].any()
    assert not any(x.any() for x in bk.masks("BLOCK&ST-H1", T_s))


def test_a_value_never_precedes_its_close_and_later_bars_change_nothing_before_them():
    m1 = _m1("2022-01-03", 75)
    full = _book("XAUUSDm", m1=m1)
    for cut in ("2022-02-17 13:00", "2022-03-08"):
        keep = m1["t"] < TM.s_of(cut)
        part = _book("XAUUSDm", m1={k: v[keep] for k, v in m1.items()})
        for fid in B2.SINGLE_IDS2:
            a, b = full.sides(fid), part.sides(fid)
            k = len(b.tc)
            assert b.tc[-1] <= TM.s_of(cut) and np.array_equal(a.tc[:k], b.tc), fid
            assert np.array_equal(a.al[:k], b.al) and np.array_equal(a.as_[:k], b.as_), (fid, cut)
    # stamped at the first row at or after the close (round 1's bar_steps), never before
    s = full.sides("ST-H4")
    rows = np.sort(np.random.default_rng(3).integers(TM.s_of("2022-02-01") * 1000, TM.s_of("2022-03-01") * 1000, 3000))
    st = full.steps("ST-H4", rows)
    for t_ in st.t[1:]:
        i = np.searchsorted(s.tc * 1000, t_, side="right") - 1
        assert s.tc[i] * 1000 <= t_ and not np.any((rows >= s.tc[i] * 1000) & (rows < t_))


def _equal(a, b) -> bool:
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


@pytest.mark.parametrize("symbol", ["XAUUSDm", "BTCUSDm"])
def test_a_bar_is_never_read_before_its_close_cut_at_the_bars_where_a_value_changes(symbol):
    """Causality where a look-ahead of one bar shows (PREREG 3.1, 11): the market is cut at the close of a bar on
    which a filter's side or an exit's event changes, so that bar is the cut market's last; a value that read the next
    bar early differs there. Every filter's sides and M1-bar masks, every Turtle exit's events, every output of the
    port it reads (line levels included) and the volume (BTC: the Binance path, the klines of the hours closed by the
    cut). Gold has a weekend whose Sunday hour is a short day merged into Monday's D1 bar (external.day_bars)."""
    m1 = _m1("2022-01-03", 90, seed=11, level=1800.0 if symbol == "XAUUSDm" else 30000.0,
             vol=0.6 if symbol == "XAUUSDm" else 25.0)
    if symbol == "XAUUSDm":
        wd = pd.to_datetime(m1["t"], unit="s").dayofweek.to_numpy()
        hr = (m1["t"] % 86400) // 3600
        m1 = {k: v[~((wd == 5) | ((wd == 6) & (hr < 23)))] for k, v in m1.items()}
    full = _book(symbol, m1=m1, zero_hours=range(300, 315) if symbol == "BTCUSDm" else ())
    d1 = full.bars("D1")
    assert ((d1.tc - d1.t) == 2 * 86400).any() == (symbol == "XAUUSDm")      # gold: Sunday merged into Monday
    for item in list(B2.SINGLE_IDS2) + list(B2.EXITS2):
        tf = B2.item_tf(item)
        b = full.bars(tf)
        if item in B2.EXITS2:
            tc, xl, xs = B2.exit_flags2(full, item)
            chg = np.flatnonzero(xl | xs)
        else:
            s = full.sides(item)
            tc = s.tc
            chg = np.flatnonzero((s.al[1:] != s.al[:-1]) | (s.as_[1:] != s.as_[:-1])) + 1
        chg = chg[(chg > 60) & (chg < len(tc) - 1)]
        for k in chg[np.linspace(0, len(chg) - 1, min(3, len(chg))).astype(int)] if len(chg) else []:
            cut = int(tc[k])                                   # the changing bar is the cut market's last
            keep = m1["t"] < cut
            part = _book(symbol, m1={key: v[keep] for key, v in m1.items()})
            part.mk = TM.TMarket(symbol, {key: v[keep] for key, v in m1.items()}, cut)   # it is complete
            if symbol == "BTCUSDm":
                kl = full.mk._binance
                part.mk._binance = {key: v[kl["t"] + 3600 <= cut] for key, v in kl.items()}
            n = int(np.searchsorted(b.tc, cut, side="right"))
            assert _equal(full.volume(tf)[:n], part.volume(tf)[:n]), (item, k)
            fam = B2.item_family(item)
            if fam in B2.PORT_OF:
                fo, po = full.port(tf, B2.PORT_OF[fam]), part.port(tf, B2.PORT_OF[fam])
                for key in fo:
                    if np.ndim(fo[key]) == 1 and len(fo[key]) == len(b):
                        assert _equal(fo[key][:n], po[key][:n]), (item, key, k)
            if item in B2.EXITS2:
                a, p = B2.exit_flags2(full, item), B2.exit_flags2(part, item)
                assert all(np.array_equal(x[:len(p[0])], y) for x, y in zip(a, p)), (item, k)
            else:
                sa, sp = full.sides(item), part.sides(item)
                m = len(sp.tc)
                assert np.array_equal(sa.al[:m], sp.al) and np.array_equal(sa.as_[:m], sp.as_), (item, k)
                T = part.mk.t
                assert all(np.array_equal(x, y) for x, y in zip(full.masks(item, T), part.masks(item, T))), (item, k)


# ───────────────────────────── the warm-up rule ─────────────────────────────

def test_w_per_family_is_the_plans_table():
    want = {"ST": 53, "PMAX": 53, "PPST": 53, "AT": 17, "RMI": 77, "VST": 117, "SMB": 50, "E200": 461,
            "ADX20": 90, "DE50": 116}
    for fam, w in want.items():
        assert B2.warm_bars(fam, "D1") == w, fam
    assert (B2.warm_bars("PSX", "H1"), B2.warm_bars("PSX", "H4"), B2.warm_bars("PSX", "D1")) == (127, 205, 205)
    assert (B2.wilder_tail(10), B2.wilder_tail(14), B2.ema_tail(10), B2.ema_tail(5)) == (44, 63, 23, 12)
    assert B2.item_warm_bars("X-AT-D1") == 17 and B2.item_warm_bars("SLOPE100-D1") == 104
    assert B2.item_memory("X-PPST-H4") and B2.item_memory("MSD-D1") and not B2.item_memory("SLOPE100-D1")
    assert not B2.item_memory("PSX-H1") and B2.MERGE_OFFSETS == {"t0": (7,), "t1": (182, 7), "t2": (182, 7)}


def test_the_merge_check_and_its_merge_bar():
    a = {"al": np.array([1, 0, 1, 1, 0, 1, 1, 1], bool), "at": np.array([np.nan, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])}
    b = {"al": np.array([1, 0, 1, 1, 1, 1], bool), "at": np.array([2.5, 3.0, 4.0, 5.0, 6.0, 7.0])}   # from bar 2
    ok, mb = B2.merge_check(a, b, 2, 5, 7)
    assert ok and mb == 5                       # bars 2, 3, 4 differ (al at 3, 4; the level at 2): agree from 5 on
    assert not B2.merge_check(a, b, 2, 4, 7)[0]
    assert not B2.merge_check(a, b, 2, 1, 7)[0]                 # the period starts before run B's first bar
    b2 = dict(b, at=b["at"].copy())
    b2["at"][-1] = np.nextafter(7.0, 8.0)                       # levels compared bit for bit
    assert B2.merge_check(a, b2, 2, 5, 7) == (False, -1)
    assert B2.zero_runs(np.array([1, 0, 0, 0, 2, 0, 0, 0, 0, 3, 0]), 3) == [(1, 3), (5, 8)]
    assert B2.zero_runs(np.array([0, 0, 1]), 3) == []


def _rule(symbol, periods, decisions=None):
    rows = []
    for wname, (qs, _) in B2.exam_windows2(symbol).items():
        for w in qs:
            rows.append(dict(window=wname, period=w.name, decision=(decisions or {}).get(w.name, "kept")))
    return pd.DataFrame(rows)


def _tiny_windows(symbol):
    """Synthetic sealed windows inside a 2022 synthetic market: T0 three periods, T1 four."""
    t0 = B2._periods("t0", ["2022-02-10", "2022-02-20", "2022-03-02", "2022-03-12"], ["P1", "P2", "P3"])
    t1 = B2._periods("t1", ["2022-03-12", "2022-03-20", "2022-03-28", "2022-04-05", "2022-04-13"],
                     ["Q1", "Q2", "Q3", "Q4"])
    return {"t0": (t0, B.Window("t0", "T0", "T0", t0[0].start, t0[-1].end, True)),
            "t1": (t1, B.Window("t1", "T1", "T1", t1[0].start, t1[-1].end, True))}


def test_warmup_rows_on_a_synthetic_market(monkeypatch):
    """Counts against W, the merge checks from 7 and 182 days on (here: from later bars), the zero-volume rule on the
    MFI of RMI (14 bars): a run inside a period's span makes it not examinable (data), a run before it is settled by a
    merge check from the bar after it."""
    monkeypatch.setattr(B2, "exam_windows2", _tiny_windows)
    monkeypatch.setattr(B2, "MERGE_OFFSETS", {"t0": (3,), "t1": (20, 3)})
    zero = list(range(24 * 30, 24 * 30 + 16)) + list(range(24 * 62, 24 * 62 + 15))   # 2022-02-02, 2022-03-06
    bk = _book("BTCUSDm", start="2022-01-03", days=105, zero_hours=zero)
    rule = _rule("BTCUSDm", None)
    rule = pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in _tiny_windows("x").items()
                         for p in qs])
    rows = B2.warmup_rows(bk, ["RMI-H1", "E200-D1", "ST-H4"], rule)
    r = rows.set_index(["item", "period"])
    # E200 on D1 needs 461 D1 bars: none of these periods; no merge check (no path memory)
    assert not r.loc[("E200-D1", "P1"), "formula"] and r.loc[("E200-D1", "P1"), "merge"] == ""
    assert not rows[rows["item"] == "E200-D1"]["examinable"].any()
    # the zero-volume run of 2022-03-06 lies inside P3 (from 77 bars before its start): not examinable (data)
    assert r.loc[("RMI-H1", "P3"), "zero_volume"] == "inside the span" and not r.loc[("RMI-H1", "P3"), "examinable"]
    assert "zero-volume" in r.loc[("RMI-H1", "P3"), "reason"]
    # T1's Q2 (from 2022-03-20) starts after both runs end, 77 bars and more after: settled by a merge check after it
    assert r.loc[("RMI-H1", "Q2"), "zero_volume"] == "before the span"
    assert "after zero volume" in r.loc[("RMI-H1", "Q2"), "merge"]
    # the merge checks run two offsets on T1, one on T0
    assert r.loc[("ST-H4", "Q1"), "merge"].count("d:") == 2 and r.loc[("ST-H4", "P1"), "merge"].count("d:") == 1
    assert set(rows["bars"].astype(int)) and (rows["W"] > 0).all()
    st = rows[rows["item"] == "ST-H4"]
    assert st["examinable"].astype(bool).any()                   # ST on H4 is warm on the later periods


def test_the_eligible_set_rules(monkeypatch):
    monkeypatch.setattr(B2, "exam_windows2", _tiny_windows)
    rule = pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in _tiny_windows("x").items()
                         for p in qs])

    def warm(item, t0, t1):
        blobs = B2.item_blobs(item)
        return [dict(item=item, window="t0", period=p, examinable=p in t0, port_blobs=blobs)
                for p in ("P1", "P2", "P3")] + \
            [dict(item=item, window="t1", period=p, examinable=p in t1, port_blobs=blobs)
             for p in ("Q1", "Q2", "Q3", "Q4")]
    w = pd.DataFrame(warm("ST-H4", ("P2", "P3"), ("Q1", "Q2")) + warm("E200-H4", ("P3",), ("Q1", "Q2", "Q3", "Q4")) +
                     warm("VST-H1", ("P1", "P2", "P3"), ("Q1", "Q2", "Q3", "Q4")) +
                     warm("RMI-D1", ("P1", "P2"), ("Q1", "Q2", "Q3", "Q4")) + warm("SLOPE100-D1", ("P3",), ()))
    e = B2.eligibility("btc_top2", "ST-H4", w, rule)
    assert e["eligible"] and e["t0_periods"] == "P2;P3" and e["t1_periods"] == "Q1;Q2"   # T1: half of 4 is enough
    assert not B2.eligibility("btc_top2", "E200-H4", w, rule)["eligible"]                # one T0 period only
    v = B2.eligibility("btc_top2", "VST-H1", w, rule)
    assert not v["eligible"] and v["info_only"] and "licence" in v["reason"]             # warm, but VST
    # a pair: on the periods both are warm (ST-H4 on P2, P3; RMI-D1 on P1, P2: P2 only): not eligible
    assert not B2.eligibility("btc_top2", "ST-H4&RMI-D1", w, rule)["eligible"]
    # a stacked base is judged on T0 only, its own filter left out (7.3)
    w2 = pd.DataFrame(warm("ST-H4", ("P2", "P3"), ()) + warm("SLOPE100-D1", ("P3",), ()))
    assert B2.eligibility("xau_top2_s100", "ST-H4", w2, rule)["eligible"]
    assert not B2.eligibility("xau_top2", "ST-H4", w2, rule)["eligible"]                 # a primary base needs T1
    assert B2.exam_periods("xau_top2_s100", "ST-H4", "t0", {"XAUUSDm": w2}, rule) == ["P3"]   # the stack included
    # warm-up rows of another blob of the port, or none at all: the exam refuses to read them (PREREG 3.2, 4.4)
    with pytest.raises(B2.StaleRows):
        B2.exam_periods("xau_top2_s100", "ST-H4", "t0", {"XAUUSDm": w2.assign(port_blobs="st=000000000000")}, rule)
    with pytest.raises(ValueError, match="no warm-up rows"):
        B2.exam_periods("xau_top2_s100", "PSX-H4", "t0", {"XAUUSDm": w2}, rule)
    # T0 not examinable (data) for the base: its condition is waived (finalists at most pass the second-use windows)
    dropped = rule.copy()
    dropped.loc[dropped["period"].isin(["P1", "P2"]), "decision"] = "dropped"
    e = B2.eligibility("btc_top2", "E200-H4", w, dropped)
    assert e["eligible"] and "waived" in e["reason"] and not B2.data_examinable("BTCUSDm", "t0", dropped)


def test_eligible_vids_reads_the_fixed_rows_and_checks_pairs(folders, monkeypatch):
    monkeypatch.setattr(B2, "exam_windows2", _tiny_windows)
    rule = pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in _tiny_windows("x").items()
                         for p in qs])
    rule.to_csv(folders / "datarule_BTCUSDm.csv", index=False)
    el = pd.DataFrame([dict(base="btc_top2", vid="ST-H4", eligible=True, t0_periods="P2;P3", t1_periods="Q1;Q2"),
                       dict(base="btc_top2", vid="RMI-D1", eligible=True, t0_periods="P1;P2", t1_periods="Q1;Q2;Q3"),
                       dict(base="btc_top2", vid="E200-H1", eligible=True, t0_periods="P2;P3", t1_periods="Q1;Q2"),
                       dict(base="btc_top2", vid="VST-H1", eligible=False, t0_periods="P1;P2;P3", t1_periods="Q1")])
    el["port_blobs"] = [B2.port_blobs(v) for v in el["vid"]]
    el.to_csv(folders / "eligible.csv", index=False)
    got = B2.eligible_vids("btc_top2", ["ST-H4", "VST-H1", "ST-H4&RMI-D1", "ST-H4&E200-H1", "PSX-H1"])
    assert got == {"ST-H4", "ST-H4&E200-H1"}
    # ST's port changed since ST-H4's eligibility was fixed: that row is stale, so ST-H4 is not eligible (nor its
    # pairs) until `warmup` fixes it again; the row fixed again later is the one in force (the last of its key)
    raw = pd.read_csv(folders / "eligible.csv", dtype=str, keep_default_na=False)
    raw.loc[raw["vid"] == "ST-H4", "port_blobs"] = "st=000000000000"
    raw.to_csv(folders / "eligible.csv", index=False)
    assert B2.eligible_vids("btc_top2", ["ST-H4", "ST-H4&E200-H1", "E200-H1"]) == {"E200-H1"}
    assert set(B2.ports_check()["file"]) == {"eligible.csv"}
    _append_csv(folders / "eligible.csv", [dict(base="btc_top2", vid="ST-H4", eligible=True, t0_periods="P2;P3",
                                                t1_periods="Q1;Q2", port_blobs=B2.port_blobs("ST-H4"))])
    assert B2.eligible_vids("btc_top2", ["ST-H4", "ST-H4&E200-H1"]) == {"ST-H4", "ST-H4&E200-H1"}
    assert B2.ports_check().empty


# ───────────────────────────── the data rule ─────────────────────────────

def test_holes_against_golds_timetable_and_btcs_every_minute():
    # gold, one week of 2022 in winter (EST): open Sunday 23:00 UTC to Friday 22:00 UTC, the break 22:00-23:00 UTC
    a, z = TM.s_of("2022-01-09 23:00"), TM.s_of("2022-01-15")
    t = np.arange(a, TM.s_of("2022-01-14 22:00"), 60, dtype=np.int64)
    br = np.zeros(len(t), bool)
    for d in range(10, 14):                                     # the daily break, Monday to Thursday
        br |= (t >= TM.s_of(f"2022-01-{d} 22:00")) & (t < TM.s_of(f"2022-01-{d} 23:00"))
    t = t[~br]
    assert B2.holes("XAUUSDm", t, a, z) == []                   # the break and the weekend from Friday are no hole
    hole = (t >= TM.s_of("2022-01-11 03:00")) & (t < TM.s_of("2022-01-12 06:00"))
    h = B2.holes("XAUUSDm", t[~hole], a, z)
    # a 27-hour silence midweek across Tuesday's break: one hole, the break (widened by 5 minutes) left out of it
    assert len(h) == 1 and (h[0][0], h[0][1]) == (TM.s_of("2022-01-11 03:00"), TM.s_of("2022-01-12 06:00"))
    assert h[0][2] == 27 * 3600 - 70 * 60
    short = (t >= TM.s_of("2022-01-11 03:00")) & (t < TM.s_of("2022-01-11 03:01"))
    assert B2.holes("XAUUSDm", t[~short], a, z) == []           # a minute missing is no hole (more than a minute)
    assert B2.holes("BTCUSDm", t, a, z)                          # BTC trades every minute: the break is a hole
    # Christmas 2022 (a Sunday, observed Monday 26): closed from Friday 23 to Monday 26 18:00 New York
    a, z = TM.s_of("2022-12-23"), TM.s_of("2022-12-28")
    t = np.concatenate([np.arange(a, TM.s_of("2022-12-23 22:00"), 60), np.arange(TM.s_of("2022-12-26 23:00"),
                                                                                 TM.s_of("2022-12-27 22:00"), 60),
                        np.arange(TM.s_of("2022-12-27 23:00"), z, 60)]).astype(np.int64)
    assert B2.holes("XAUUSDm", t, a, z) == []
    assert B2._easter(2016) == pd.Timestamp("2016-03-27") and B2._easter(2018) == pd.Timestamp("2018-04-01")


def test_the_expected_m1_bars_and_the_decisions(monkeypatch):
    t = np.concatenate([np.arange(TM.s_of(f"{y}-01-01"), TM.s_of(f"{y + 1}-01-01"), 120, dtype=np.int64)
                        for y in (2019, 2020)])
    counts = B2.m1_quarter_counts(t)
    assert counts[(2019, 1)] == 90 * 720 and counts[(2020, 1)] == 91 * 720 and counts[(2020, 4)] == 92 * 720
    stub = B2.T0_QUARTERS["BTCUSDm"][2]
    assert math.isclose(B2.expected_m1(counts, stub), 92 * 720 * 43 / 92)
    assert math.isclose(B2.expected_m1(counts, B.T2_QUARTERS[0]), (90 + 91) / 2 * 720 * 88 / 90)
    # a synthetic BTC history: 2018 at one bar a minute, a 30-hour hole in 2018Q3, half the bars in 2018Q2's June
    a = np.arange(TM.s_of("2018-01-01"), TM.s_of("2019-01-01"), 60, dtype=np.int64)
    a = a[~((a >= TM.s_of("2018-08-10")) & (a < TM.s_of("2018-08-11 06:00")))]
    full = np.concatenate([a, np.arange(TM.s_of("2019-01-01"), TM.s_of("2021-01-01"), 60, dtype=np.int64)])
    prep = {"2018Q2": dict(sec_ok=True, tick_ok=False, sec_rows=5, tick_rows=0, m1_bars=3),
            "2018Q3": dict(sec_ok=True, tick_ok=True), "T0-stub": dict(sec_ok=False, tick_ok=True)}
    df = B2.data_rule_rows("BTCUSDm", full, prep).set_index("period")
    assert df.loc["2018Q2", "decision"] == "kept (per second only)"
    assert df.loc["2018Q3", "decision"] == "dropped" and "24 hours" in df.loc["2018Q3", "reason"]
    assert df.loc["2018Q3", "holes_over_1h"] == 1 and df.loc["2018Q3", "longest_hole_h"] == 30.0
    assert df.loc["T0-stub", "decision"] == "dropped" and "per-second prepare" in df.loc["T0-stub", "reason"]
    assert (df.loc[df["window"] == "t1", "decision"] == "kept").all()
    assert df.loc["2019Q2", "sec_prepare"] == ""                         # T1 builds no prepare
    rule = df.reset_index()
    assert [w.name for w in B2.kept_periods("BTCUSDm", "t0", rule)] == ["2018Q2"]
    assert B2.sec_only_periods("BTCUSDm", rule) == ["2018Q2"] and not B2.data_examinable("BTCUSDm", "t0", rule)
    assert B2.data_examinable("BTCUSDm", "t1", rule)


def test_the_stretches_of_consecutive_kept_periods():
    """Study 4's PREREG 3.7, the data rule PREREG 4.2 uses: each maximal stretch of consecutive kept periods is one
    continuous account that starts flat, with its own per-second prepare; the window's own account when no period is
    dropped. The comparison's T0 account is the longest stretch (the earliest on a tie)."""
    qs, cont = B2.exam_windows2("XAUUSDm")["t0"]
    assert B2.stretches(qs, [w.name for w in qs], cont) == [(qs, cont)]
    mid = B2.stretches(qs, ["2016Q2", "2016Q4"], cont)
    assert [(tuple(w.name for w in r), c.name, c.start, c.end, c.continuous) for r, c in mid] == [
        (("2016Q2",), "T0-a", "2016-04-01", "2016-07-01", True),
        (("2016Q4",), "T0-b", "2016-10-01", "2017-01-01", True)]
    edge = B2.stretches(qs, ["2016Q3", "2016Q4"], cont)
    assert [(c.name, c.start, c.end) for _, c in edge] == [("T0-a", "2016-07-01", "2017-01-01")]
    assert B2.stretches(qs, [], cont) == []
    rule = _rule("XAUUSDm", None, {"2016Q3": "dropped", "2019Q2": "dropped"})
    note = B2.stretch_note("XAUUSDm", "t0", rule)
    assert "T0-a (2016Q2), T0-b (2016Q4)" in note and "2016Q3 dropped" in note
    assert B2.stretch_note("XAUUSDm", "t2", rule) == ""
    assert [(c.name, r[0].name, r[-1].name) for r, c in B2.exam_stretches("XAUUSDm", "t1", rule)] == [
        ("T1-a", "T1-stub", "2019Q1"), ("T1-b", "2019Q3", "2020Q4")]
    assert (B2.compare_t0("XAUUSDm", rule).start, B2.compare_t0("XAUUSDm", rule).end) == ("2016-10-01", "2017-01-01")
    assert B2.compare_t0("XAUUSDm", _rule("XAUUSDm", None)) == B2.COMPARE_T0["XAUUSDm"]
    early = _rule("XAUUSDm", None, {"2016Q2": "dropped"})
    assert (B2.compare_t0("XAUUSDm", early).start, B2.compare_t0("XAUUSDm", early).end) == ("2016-07-01", "2017-01-01")
    assert "T0 cut to 2016-07-01" in B2.t0_note("XAUUSDm", B2.compare_t0("XAUUSDm", early))
    none = _rule("XAUUSDm", None, {p: "dropped" for p in ("2016Q2", "2016Q3", "2016Q4")})
    assert B2.compare_t0("XAUUSDm", none) is None and [w.name for w in B2.compare_windows("XAUUSDm", none)] == [
        "8y", "5y", "new", "1y"]
    # the continuous figures per stretch, labelled, from rows named by the stretches
    rows = pd.DataFrame([dict(vid=v, window=n, mode="sec", final_equity=f, max_dd_pct=4.0)
                         for v, f0 in (("BASE", 2100.0), ("ST-H4", 2200.0))
                         for n, f in (("T0-a", f0), ("T0-b", f0 + 50.0), ("T1-a", f0), ("T1-b", f0), ("T2", f0))])
    fig = B2.continuous_figures("xau_top2", "ST-H4", rows, rule)
    assert fig["t0-a_cont_final"] == 2200.0 and fig["t0-b_cont_base_final"] == 2150.0 and fig["t2_cont_final"] == 2200.0
    assert "t0_cont_final" not in fig and "2016Q3 dropped" in fig["t0_cont_label"] and "t2_cont_label" not in fig


def test_the_t0_prepare_check_builds_and_counts_only(monkeypatch):
    calls = []

    class P:
        n_rows = 11
        closes = {"M1": np.zeros(9)}
        nwarm = {"M1": 4}

    def prepare(symbol, a, z, tfs, mode="sec", store_dir=None):
        calls.append((symbol, a, mode))
        if mode == "ticks" and a == "2016-07-01":
            raise ValueError("no ticks")
        return P()
    monkeypatch.setattr(B2, "_prepare", prepare)
    out = B2.build_prepares("XAUUSDm", log=lambda *x: None)
    assert [c[2] for c in calls] == ["sec", "ticks"] * 3
    assert out["2016Q2"] == dict(sec_ok=True, sec_rows=11, m1_bars=5, tick_ok=True, tick_rows=11)
    assert out["2016Q3"]["tick_ok"] is False and "no ticks" in out["2016Q3"]["error"]


# ───────────────────────────── the runners on stub hooks ─────────────────────────────

class _Prep:
    mode = "sec"

    def __init__(self, a, z, mode="sec"):
        self.mode = mode
        self.start_ms, self.end_ms = TM.s_of(a) * 1000, TM.s_of(z) * 1000
        self.t_ms = np.arange(self.start_ms, self.end_ms, 60_000, dtype=np.int64)
        self.n_rows = len(self.t_ms)


@pytest.fixture
def stub_engine(monkeypatch):
    """bot_filters2's engine hooks replaced by recorders: the prepare, the trend, the kernel's warm-up and the three
    task functions (each records the regime round 1's ``_regime_of`` composes from ``B._G``). Rows in round 1's
    format, P/L from nothing but the task's id."""
    import types
    eng = types.SimpleNamespace(calls=[], regimes={},
                                trend=(np.asarray([B.ALWAYS_MS], np.int64), np.asarray([1], np.int64)))

    def row(key, vid, w, mode="sec", seed=0):
        net = float(len(vid)) + (0.0 if w.continuous else 1.0)
        return dict(design=key, symbol=B.DESIGNS[key].symbol, vid=vid, kind=B.Variant(vid).kind, stage=w.stage,
                    window=w.name, period=w.period, start=w.start, end=w.end, mode=mode, seed=seed,
                    final_equity=2000 + net, net=net, return_pct=net / 20, max_dd_pct=1.0, trades=3, wiped=False,
                    wiped_at="", blocked_regime=0, blocked_trend=0, skipped_trades=0, run_s=0.0, history_from="x")

    def sec_task(task):
        key, vid, windows = task
        eng.regimes[vid] = B._regime_of(key, vid)
        eng.calls.append(("sec", key, vid))
        return dict(vid=vid, rows=[row(key, vid, w) for w in windows],
                    daily=[dict(design=key, vid=vid, window=w.name, date=w.start, equity=2000.0)
                           for w in windows if w.continuous], seconds=0.0)

    def tick_task(task):
        key, vid, w, seed = task
        eng.calls.append(("tick", key, vid, w.name, seed))
        return dict(vid=vid, rows=[row(key, vid, w, "ticks", seed)], daily=[], seconds=0.0)

    def basket_task(task):
        key, vid, eng_vid, windows = task
        eng.calls.append(("baskets", key, vid))
        return dict(vid=vid, baskets=[dict(vid=vid, window=w.name, mode="sec", open_ms=1000 * i, side="BUY")
                                      for i, w in enumerate(windows)])
    monkeypatch.setattr(B2, "_prepare", lambda s, a, z, tfs, mode="sec", store_dir=None: (
        eng.calls.append(("prepare", s, str(a), str(z), mode)) or _Prep(a, z, mode)))
    monkeypatch.setattr(B2, "_trend", lambda prep, cfg: eng.trend)
    monkeypatch.setattr(B2, "_warm", lambda key, prep: None)
    monkeypatch.setattr(B2, "SEC_TASK", sec_task)
    monkeypatch.setattr(B2, "TICK_TASK", tick_task)
    monkeypatch.setattr(B2, "BASKET_TASK", basket_task)
    return eng


DEVW = (B.DEV_QUARTERS[0], B.DEV_QUARTERS[1], B.FIVE_Y)


def test_a_stacked_bases_variant_is_the_stack_and_the_filter_written_back_as_the_bases_own(tmp_path, stub_engine):
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    sink, daily = tmp_path / "dev.csv", tmp_path / "d.csv"
    rows = B2.run_sec_stage2("xau_top2_s100", [B2.BASE, "ST-H4", "ST-H4&E200-H1"], DEVW, sink, daily, workers=1,
                             book=bk, log=lambda *x: None)
    assert [c[2] for c in stub_engine.calls if c[0] == "sec"] == ["SLOPE100-D1", "SLOPE100-D1&ST-H4",
                                                                  "SLOPE100-D1&ST-H4&E200-H1"]
    prep = _Prep("2021-01-01", "2026-11-13")
    trend = stub_engine.trend
    stack = bk.steps("SLOPE100-D1", prep.t_ms)
    want = B.compose(trend, B.and_steps(stack, bk.steps("ST-H4", prep.t_ms)))
    got = stub_engine.regimes["SLOPE100-D1&ST-H4"]
    T = prep.t_ms[::997]
    assert np.array_equal(B.regime_at(got, T), B.regime_at(want, T))
    assert np.array_equal(B.regime_at(stub_engine.regimes["SLOPE100-D1"], T), B.regime_at(B.compose(trend, stack), T))
    r = rows.set_index(["vid", "window"])
    assert set(rows["design"]) == {"xau_top2_s100"} and set(rows["vid"]) == {"BASE", "ST-H4", "ST-H4&E200-H1"}
    assert r.loc[("ST-H4", "H1"), "engine_vid"] == "SLOPE100-D1&ST-H4" and r.loc[("ST-H4", "H1"), "kind"] == "single"
    assert r.loc[("ST-H4&E200-H1", "5y"), "kind"] == "pair"
    assert r.loc[("ST-H4", "5y"), "port_blobs"] == B2.port_blobs("ST-H4") and B2.port_blobs("ST-H4").startswith("st=")
    assert list(pd.read_csv(sink).columns) == B2.COLUMNS2
    assert set(B.read_daily(daily)["vid"]) == {"BASE", "ST-H4", "ST-H4&E200-H1"}
    # resume: nothing again; a row read on another blob of the port is stale and its variant runs again
    n = len(stub_engine.calls)
    B2.run_sec_stage2("xau_top2_s100", [B2.BASE, "ST-H4"], DEVW, sink, daily, workers=1, book=bk, log=lambda *x: None)
    assert len(stub_engine.calls) == n
    raw = pd.read_csv(sink)
    raw.loc[raw["vid"] == "ST-H4", "port_blobs"] = "st=000000000000"
    raw.to_csv(sink, index=False)
    assert set(B2.stale_rows(B.read_rows(sink))["vid"]) == {"ST-H4"}
    B2.run_sec_stage2("xau_top2_s100", [B2.BASE, "ST-H4"], DEVW, sink, daily, workers=1, book=bk, log=lambda *x: None)
    assert [c[2] for c in stub_engine.calls[n:] if c[0] == "sec"] == ["SLOPE100-D1&ST-H4"]
    assert B2.stale_rows(B.read_rows(sink)).empty                   # the rerun's rows are the last ones read


def test_the_exams_baskets_come_from_the_per_second_prepare_and_resume(tmp_path, stub_engine):
    """The share blocked's baskets (PREREG 7.1) are run in the same per-second prepare as the rows, on the periods
    only (not the continuous account), and a second call runs nothing."""
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    qs = B.DEV_QUARTERS[:2]
    B2.run_sec_stage2("xau_v3lite", [B2.BASE, "PSX-H4"], qs + (B.FIVE_Y,), tmp_path / "s.csv", tmp_path / "d.csv",
                      workers=1, book=bk, log=lambda *x: None, baskets_sink=tmp_path / "b.csv",
                      basket_vids=[B2.BASE, "PSX-H4"])
    assert len([c for c in stub_engine.calls if c[0] == "prepare"]) == 1
    b = pd.read_csv(tmp_path / "b.csv")
    assert set(b["vid"]) == {"BASE", "PSX-H4"} and set(b["window"]) == {q.name for q in qs}
    n = len(stub_engine.calls)
    B2.run_sec_stage2("xau_v3lite", [B2.BASE, "PSX-H4"], qs + (B.FIVE_Y,), tmp_path / "s.csv", tmp_path / "d.csv",
                      workers=1, book=bk, log=lambda *x: None, baskets_sink=tmp_path / "b.csv",
                      basket_vids=[B2.BASE, "PSX-H4"])
    assert len(stub_engine.calls) == n                               # resumed: rows and baskets are there


def test_the_tick_stage_with_a_stub_book(tmp_path, stub_engine, monkeypatch):
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    monkeypatch.setattr(B2, "_book_for", lambda symbol, fids, end, store_dir: bk if fids else None)
    qs = B.DEV_QUARTERS[:2]
    rows = B2.run_tick_stage2("xau_top2_msd", [B2.BASE, "PSX-H4"], qs, tmp_path / "c.csv", workers=1, seeds=(1, 2),
                              log=lambda *x: None)
    prepares = [c for c in stub_engine.calls if c[0] == "prepare"]
    assert prepares == [("prepare", "XAUUSDm", q.start, q.end, "ticks") for q in qs]
    assert [c[2:] for c in stub_engine.calls if c[0] == "tick"] == [
        (e, q.name, s) for q in qs for e in ("MSD-D1", "MSD-D1&PSX-H4") for s in (1, 2)]
    assert set(rows["design"]) == {"xau_top2_msd"} and len(rows) == 8 and set(rows["mode"]) == {"ticks"}
    with pytest.raises(ValueError, match="daily_sink"):
        B2.run_tick_stage2("xau_top2", [B2.BASE], (B.FIVE_Y,), tmp_path / "c.csv", workers=1, seeds=(1,),
                           log=lambda *x: None)


def _identity_rows(key, vids, net=10.0, differ=None):
    rows = []
    for v in vids:
        for i, w in enumerate(B.DEV_WINDOWS):
            fe = 2000.0 + net + i + (0.5 if differ and (v, w.name) == differ else 0.0)
            rows.append(dict(design=key, vid=v, window=w.name, final_equity=fe, max_dd_pct=1.25, trades=4, wiped=False))
    return pd.DataFrame(rows)


def test_identity_check_2_against_round_1s_rows():
    r1 = _identity_rows("xau_top2", ["BASE", "SLOPE100-D1", "MSD-D1"])
    r1.loc[r1["vid"] == "MSD-D1", "final_equity"] += 3.0
    mine = _identity_rows("xau_top2_s100", ["BASE"])
    assert B2.check_stacked(mine, "xau_top2_s100", r1) == 24
    with pytest.raises(B2.IdentityError2, match="MSD-D1"):
        B2.check_stacked(mine, "xau_top2_msd", r1)
    bad = _identity_rows("xau_top2_s100", ["BASE"], differ=("BASE", "C3"))
    with pytest.raises(B2.IdentityError2, match="C3"):
        B2.check_stacked(bad, "xau_top2_s100", r1)
    with pytest.raises(B2.IdentityError2):
        B2.check_stacked(mine.iloc[:-1], "xau_top2_s100", r1)


def test_no_variant_runs_before_its_identity_check_its_eligibility_and_its_port(folders, stub_engine, monkeypatch):
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    monkeypatch.setattr(B2, "_book_for", lambda symbol, fids, end, store_dir: bk if fids else None)
    run = lambda vids, **k: B2.run_dev2("xau_top2", [B2.BASE, B2.IDENTITY] + vids, workers=1,  # noqa: E731
                                        log=lambda *x: None, **k)
    # PREREG 2: no identity check of the base in its driver's file, or a failing one: refused before anything runs
    with pytest.raises(B2.IdentityError2, match="identity --symbol XAUUSDm"):
        run(["PSX-H4"])
    _append_csv(folders / "identity_XAUUSDm.csv", [dict(symbol="XAUUSDm", base="xau_top2", equals_published=False,
                                                        fills_identical=True, dev_accounts=24)])
    with pytest.raises(B2.IdentityError2):
        run(["PSX-H4"])
    (folders / "identity_XAUUSDm.csv").unlink()
    _identity_ok(folders, "xau_top2")
    assert B2.identity_passed("xau_top2") == (True, "identity_XAUUSDm.csv")
    assert not B2.identity_passed("xau_v3lite")[0] and not B2.identity_passed("btc_turtle")[0]
    # PREREG 11, step 4: the singles run after the DEVIATIONS.md entry of 12, item 7; a mention does not count
    (folders / "DEVIATIONS.md").write_text("## D1. Readings\n\n1. **Drafts.** The entry of PREREG 12, item 7 comes "
                                           "later.\n")
    with pytest.raises(B2.EligibilityError, match="item 7"):
        run(["PSX-H4"])
    (folders / "DEVIATIONS.md").write_text(ITEM7)
    assert B2.item7_logged()
    # the eligibility of PSX-H4 is not fixed: refused
    with pytest.raises(B2.EligibilityError, match="PSX-H4"):
        run(["PSX-H4"])
    assert stub_engine.calls == []
    pd.DataFrame([dict(base="xau_top2", vid=v, eligible=True, port_blobs=B2.port_blobs(v)) for v in ("PSX-H4", "ST-H4")]
                 ).to_csv(folders / "eligible.csv", index=False)
    # its warm-up rows are not there either (they are written with the eligibility, and their merge checks printed)
    with pytest.raises(B2.StaleRows, match="warm-up rows"):
        run(["PSX-H4"])
    pd.DataFrame([dict(item=i, window="t0", period="2016Q2", examinable=True, port_blobs=B2.item_blobs(i))
                  for i in ("PSX-H4", "ST-H4")]).to_csv(folders / "warmup_XAUUSDm.csv", index=False)
    # ST-H4 reads study 4's ST port: refused until it is admitted, and admitted only with its porting notes
    with pytest.raises(B2.EligibilityError, match="not admitted"):
        run(["ST-H4"])
    with pytest.raises(B2.EligibilityError, match="not reconciled"):
        B2.admitted_ports(["st"])
    (B2.PORTING_DIR / "st.md").write_text("notes\n")
    assert B2.admitted_ports(["st", "st", ""]) == ("st",)
    with pytest.raises(ValueError):
        B2.admitted_ports(["hull"])
    # admitted, but its rows wait for the entry of PREREG 12, item 6 whose title names the port's file: a readings
    # line that lists the file, or an entry of another item, does not count (PREREG 11, step 4)
    (folders / "DEVIATIONS.md").write_text(ITEM7 + "\n- The ports read: tradeiq3_ind_st.py and tradeiq3_ind_pmax.py; "
                                           "PREREG 12, item 6 follows.\n## D3. PREREG 12, item 5: tradeiq3_ind_st.py\n")
    with pytest.raises(B2.EligibilityError, match="item 6"):
        run(["ST-H4"], ports=("st",))
    assert not B2.item6_logged("st")
    with open(folders / "DEVIATIONS.md", "a") as f:
        f.write("## D4. PREREG 12, item 6: `tradeiq3_ind_st.py` after the freeze\n")
    assert B2.item6_logged("st") and not B2.item6_logged("pmax")
    for title in ("14. **PREREG 12, item 6: tradeiq3_ind_pmax.py.** The port work", "- PREREG 12 item 6: "
                  "backtesting/research/tradeiq3_ind_pmax.py"):
        (folders / "DEVIATIONS.md").write_text(title + "\n")
        assert B2.item6_logged("pmax") and not B2.item6_logged("st")
    (folders / "DEVIATIONS.md").write_text(ITEM7 + "## D4. PREREG 12, item 6: tradeiq3_ind_st.py after the freeze\n")
    # ST's port changes: the eligibility and the warm-up rows read on the old blob no longer count (PREREG 3.2)
    for name, col in (("eligible.csv", "vid"), ("warmup_XAUUSDm.csv", "item")):
        raw = pd.read_csv(folders / name, dtype=str, keep_default_na=False)
        raw.loc[raw[col] == "ST-H4", "port_blobs"] = "st=000000000000"
        raw.to_csv(folders / name, index=False)
        with pytest.raises(B2.StaleRows, match="another blob|blob of now"):
            run(["ST-H4"], ports=("st",))
        raw.loc[raw[col] == "ST-H4", "port_blobs"] = B2.port_blobs("ST-H4")
        raw.to_csv(folders / name, index=False)
    assert stub_engine.calls == []
    # the base and the identity filter first; the stub's identity filter equals the base only by its id length: a
    # difference on the rows stops every variant, even with the driver's file passing
    with pytest.raises(B.IdentityError):
        run(["PSX-H4"])
    assert [c[2] for c in stub_engine.calls if c[0] == "sec"] == ["BASE", "ALLOW"]
    # the base and the identity filter alone need none of these gates (the identity drivers run them)
    (folders / "identity_XAUUSDm.csv").unlink()
    (folders / "DEVIATIONS.md").unlink()
    with pytest.raises(B.IdentityError):
        run([])


def test_a_failing_turtle_or_stacked_identity_file_stops_their_variants(folders):
    _identity_ok(folders, "btc_turtle")
    _identity_ok(folders, "xau_top2_s100")
    assert B2.identity_passed("btc_turtle")[0] and B2.identity_passed("xau_top2_s100")[0]
    assert not B2.identity_passed("xau_top2_msd")[0]
    raw = pd.read_csv(folders / "identity_turtle.csv")
    raw.loc[raw["vid"] == "ALLOW", "inert_overlay_identical"] = 23
    raw.to_csv(folders / "identity_turtle.csv", index=False)
    assert not B2.identity_passed("btc_turtle")[0]
    with pytest.raises(B2.IdentityError2, match="identity-turtle"):
        B2.run_dev2("btc_turtle", [B2.BASE, "PSX-H4"], log=lambda *x: None)
    with pytest.raises(B2.IdentityError2, match="identity-stacked"):
        B2.run_dev2("xau_top2_msd", [B2.BASE, "PSX-H4"], log=lambda *x: None)


def test_a_stacked_bases_variants_wait_for_identity_check_2(folders, stub_engine, monkeypatch):
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    monkeypatch.setattr(B2, "_book_for", lambda symbol, fids, end, store_dir: bk if fids else None)
    _ready(folders, "xau_top2_s100", ["PSX-H4"])          # identity_stacked.csv passing, item 7, PSX-H4's rows
    # round 1's rows of SLOPE100-D1 as the stub writes the stacked base's (the stub's P/L is its id's length)
    r1 = []
    for w in B.DEV_WINDOWS:
        net = float(len("SLOPE100-D1")) + (0.0 if w.continuous else 1.0)
        r1.append(dict(design="xau_top2", vid="SLOPE100-D1", window=w.name, stage="dev", mode="sec", seed=0,
                       final_equity=2000 + net, max_dd_pct=1.0, trades=3, wiped=False))
    B._append(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0], r1)
    rows = B2.run_dev2("xau_top2_s100", [B2.BASE, "PSX-H4"], workers=1, log=lambda *x: None)
    assert [c[2] for c in stub_engine.calls if c[0] == "sec"] == ["SLOPE100-D1", "SLOPE100-D1&PSX-H4"]
    assert set(rows["vid"]) == {"BASE", "PSX-H4"}
    # with round 1's rows different, the stacked base's variants do not run
    raw = pd.read_csv(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0])
    raw.loc[raw["window"] == "H2", "trades"] = 9
    raw.to_csv(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0], index=False)
    with pytest.raises(B2.IdentityError2, match="H2"):
        B2.run_dev2("xau_top2_s100", [B2.BASE, "PSX-H1"], workers=1, log=lambda *x: None, check_ready=False)


# ───────────────────────────── the Turtle ─────────────────────────────

def _turtle_runner(days=320, seed=5):
    """TurtleRunner2 over a hand-made BTC market of 2022 (inside Development, so the guard lets it run): trending
    legs with noise, System 2's plan with every stop-entry mask open."""
    rng = np.random.default_rng(seed)
    n = days * 1440 // 3
    t = TM.s_of("2022-01-03") + 180 * np.arange(n, dtype=np.int64)
    drift = np.repeat(rng.choice([-1.0, 1.0], days // 30 + 1), 30 * 480)[:n] * 2.0
    c = 30000.0 + np.cumsum(drift + rng.normal(0, 25.0, n))
    o = np.concatenate([[c[0]], c[:-1]])
    m1 = {"t": t, "o": o, "h": np.maximum(o, c) + rng.uniform(0, 20, n), "l": np.minimum(o, c) - rng.uniform(0, 20, n),
          "c": c, "spread_mean": np.full(n, 5.0), "n": np.full(n, 10.0)}
    bk = _book("BTCUSDm", m1=m1, seed=seed)
    run = object.__new__(B2.TurtleRunner2)
    run.book, run.m = bk, bk.mk
    plan = X.turtle(run.m, 2).plan
    run.base = plan.copy(m_l=np.ones(len(run.m), bool), m_s=np.ones(len(run.m), bool))
    run.sig, run._plans = None, {}
    return run


def test_the_turtles_exits_come_from_the_ports_events_through_round_1s_overlay():
    run = _turtle_runner()
    w = B.Window("dev", "x", "w", "2022-03-01", "2022-11-01")
    a_ix, z_ix = run.ix(w)
    for e in ("X-ST-H4", "X-PMAX-D1", "X-AT-D1"):
        fam, tf = B2.exit_parts(e)
        tc, xl, xs = B2.exit_flags2(run.book, e)
        out = run.book.port(tf, B2.PORT_OF[fam])
        keep = np.asarray(run.book.bars(tf).complete, bool)
        sell, buy = ("SELL", "BUY") if fam == "AT" else ("sell", "buy")
        assert np.array_equal(xl, np.asarray(out[sell], bool)[keep]) and np.array_equal(xs, np.asarray(out[buy],
                                                                                                    bool)[keep])
        want = B.turtle_exit_plan(run.base, run.m, tc, xl, xs, a_ix, z_ix)
        got = run.plan(f"EXIT:{e}", w)
        assert B.same_path(X.run_path(run.m, want, a_ix, z_ix), X.run_path(run.m, got, a_ix, z_ix)), e
    p0 = X.run_path(run.m, run.plan(B2.BASE, w), a_ix, z_ix)
    pe = X.run_path(run.m, run.plan("EXIT:X-ST-H4", w), a_ix, z_ix)
    assert len(p0) >= 2 and not B.same_path(p0, pe)                # the Supertrend exits do change the Turtle
    # a gate: round 1's turtle_filtered on FilterBook2's masks; the always-block reference opens nothing
    g = run.plan("E200-H4", w)
    want = B.turtle_filtered(run.base, run.m, run.book, "E200-H4")
    assert B.same_path(X.run_path(run.m, g, a_ix, z_ix), X.run_path(run.m, want, a_ix, z_ix))
    assert len(X.run_path(run.m, run.plan("BLOCK", w), a_ix, z_ix)) == 0
    res, daily, trades = run.account("ST-D1", w)
    assert res.final > 0 and len(daily)
    with pytest.raises(B2.SealedWindowError):
        run.account(B2.BASE, B.Window("t1", "T1", "2019Q1", "2019-01-01", "2019-04-01"))
    # an exit's plan runs the Turtle's path on its window (the fixed point of turtle_exit_plan): guarded first
    for sealed in (B2.T0_QUARTERS["BTCUSDm"][0], B2.T0_CONT["BTCUSDm"], B.T1_QUARTERS[1]):
        with pytest.raises(B2.SealedWindowError):
            run.plan("EXIT:X-ST-H4", sealed)


def test_the_bar_stage_writes_rows_and_baskets(tmp_path):
    run = _turtle_runner()
    ws = (B.Window("dev", "x", "A", "2022-03-01", "2022-07-01"), B.Window("dev", "x", "B", "2022-07-01", "2022-11-01"),
          B.Window("dev", "x", "C", "2022-03-01", "2022-11-01", True))
    rows = B2.run_bar_stage2("btc_turtle", [B2.BASE, "EXIT:X-ST-H4", "BLOCK"], ws, tmp_path / "r.csv",
                             tmp_path / "d.csv", runner=run, log=lambda *x: None, baskets_sink=tmp_path / "b.csv")
    assert set(rows["vid"]) == {"BASE", "EXIT:X-ST-H4", "BLOCK"} and set(rows["mode"]) == {"bars"}
    assert rows.loc[rows["vid"] == "BLOCK", "trades"].sum() == 0 and rows.loc[rows["vid"] == "BASE", "trades"].sum() > 0
    assert set(rows["window"]) == {"A", "B", "C"} and set(B.read_daily(tmp_path / "d.csv")["window"]) == {"C"}
    b = pd.read_csv(tmp_path / "b.csv")
    assert set(b.loc[b["vid"] == "BLOCK", "open_ms"]) == {-1}       # no trade: one marker row per window
    assert set(b["window"]) == {"A", "B"}                           # the periods, not the continuous account
    assert B2.share_blocked(b, "BLOCK", ["A", "B"]) == 1.0 and B2.share_blocked(b, "BASE", ["A", "B"]) == 0.0
    n = len(pd.read_csv(tmp_path / "r.csv"))
    B2.run_bar_stage2("btc_turtle", [B2.BASE, "EXIT:X-ST-H4", "BLOCK"], ws, tmp_path / "r.csv", tmp_path / "d.csv",
                      runner=run, log=lambda *x: None, baskets_sink=tmp_path / "b.csv")
    assert len(pd.read_csv(tmp_path / "r.csv")) == n                # resumed


# ───────────────────────────── the score, the selection ─────────────────────────────

def _table(spec):
    rows = []
    for vid, (vals, dd, wiped) in spec.items():
        r = dict(vid=vid, **dict(zip(B.P5, vals)), dd_fresh=dd, wiped=wiped)
        r["periods_up"] = sum(v > 0 for v in vals)
        r["mean_q"] = float(np.mean(vals))
        r["score"] = r["mean_q"] / max(dd, 1.0)
        r["kind"] = B.Variant(vid).kind
        rows.append(r)
    return pd.DataFrame(rows)


def test_pairs_come_from_the_three_best_eligible_singles_that_beat_the_base(folders):
    spec = {"BASE": ([10] * 5, 10.0, False)}
    for i, f in enumerate(B2.SINGLE_IDS2):
        spec[f] = ([10] * 5, 10.0 + i * 0.01, False)                # all below the base's score
    spec["VST-H4"] = ([90] * 5, 1.0, False)                          # the best, but VST: not eligible
    spec["ST-D1"] = ([30] * 5, 2.0, False)
    spec["E200-H1"] = ([30] * 5, 2.0, False)                         # ties ST-D1 on score and mean: by id
    spec["SMB-H4"] = ([20] * 5, 2.0, False)
    spec["ADX20-H4"] = ([25] * 5, 2.0, False)
    Y = _table(spec)
    Y["eligible_r2"] = [v not in ("BASE", "VST-H4") for v in Y["vid"]]
    with pytest.raises(B2.EligibilityError):
        B2.stage2_pairs2("xau_v3lite", Y)                            # the singles' eligibility is not fixed yet
    el = pd.DataFrame([dict(base="xau_v3lite", vid=f, eligible=f != "VST-H4", port_blobs=B2.port_blobs(f))
                       for f in B2.SINGLE_IDS2])
    el.assign(port_blobs=["x=0" if f == "ST-H1" else b for f, b in zip(el["vid"], el["port_blobs"])]).to_csv(
        folders / "eligible.csv", index=False)
    with pytest.raises(B2.EligibilityError, match="ST-H1"):          # fixed on another blob of its port: not fixed
        B2.stage2_pairs2("xau_v3lite", Y)
    el.to_csv(folders / "eligible.csv", index=False)
    pairs = B2.stage2_pairs2("xau_v3lite", Y)
    assert pairs == [B2.pair_vid2("E200-H1", "ST-D1"), B2.pair_vid2("E200-H1", "ADX20-H4"),
                     B2.pair_vid2("ST-D1", "ADX20-H4")]
    assert pairs[0] == "ST-D1&E200-H1"
    with pytest.raises(ValueError, match="every single"):
        B2.stage2_pairs2("xau_v3lite", Y[Y["vid"] != "PSX-H1"])
    assert B2.candidates2(Y)[:1] == ["E200-H1"] and "VST-H4" not in B2.candidates2(Y)


def test_score_dev2_refuses_stale_rows_and_marks_round_2s_eligibility(folders):
    rows = []
    for vid, net in (("BASE", 50.0), ("PSX-H1", 60.0), ("ST-H4", 70.0)):
        for w in B.DEV_QUARTERS:
            rows.append(dict(design="xau_v3lite", vid=vid, kind=B.Variant(vid).kind, stage="dev", window=w.name,
                             period=w.period, start=w.start, end=w.end, mode="sec", seed=0, final_equity=2000 + net,
                             net=net, max_dd_pct=5.0, trades=4, wiped=False, port_blobs=B2.port_blobs(vid)))
    B._append(B2.dev_paths2("xau_v3lite")[0], rows, B2.COLUMNS2)
    pd.DataFrame([dict(base="xau_v3lite", vid="PSX-H1", eligible=True, port_blobs=""),
                  dict(base="xau_v3lite", vid="ST-H4", eligible=False, port_blobs=B2.port_blobs("ST-H4"))]).to_csv(
        folders / "eligible.csv", index=False)
    pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in
                  B2.exam_windows2("XAUUSDm").items() for p in qs]).to_csv(folders / "datarule_XAUUSDm.csv",
                                                                           index=False)
    Y = B2.score_dev2("xau_v3lite").set_index("vid")
    assert Y.loc["PSX-H1", "eligible_r2"] and not Y.loc["ST-H4", "eligible_r2"] and Y.loc["ST-H4", "better"]
    assert B2.candidates2(Y.reset_index()) == ["PSX-H1"]             # ST-H4 is better, but not eligible
    raw = pd.read_csv(B2.dev_paths2("xau_v3lite")[0])
    raw.loc[raw["vid"] == "ST-H4", "port_blobs"] = "st=0"
    raw.to_csv(B2.dev_paths2("xau_v3lite")[0], index=False)
    with pytest.raises(B2.StaleRows, match="`dev --base xau_v3lite`"):
        B2.score_dev2("xau_v3lite")
    assert list(B2.ports_check()["file"]) == ["dev_xau_v3lite.csv"]


def _dev_rows(key, spec, blobs=None, mode="sec", windows=B.DEV_WINDOWS, seeds=(0,), path=None):
    """Development rows of a base appended to its file as the runners write them: ``spec[vid] = (net per period, max DD
    %)``, with the port blobs of now (``blobs``: vid -> the blobs recorded instead)."""
    b = B2.base_of(key)
    rows = [dict(design=key, symbol=b.symbol, vid=vid, kind=B.Variant(vid).kind, stage=w.stage, window=w.name,
                 period=w.period, start=w.start, end=w.end, mode=mode, seed=s, final_equity=2000 + net, net=net,
                 max_dd_pct=dd, trades=4, wiped=False, port_blobs=(blobs or {}).get(vid, B2.port_blobs(vid)))
            for vid, (net, dd) in spec.items() for w in windows for s in seeds]
    B._append(path or B2.dev_paths2(key)[0], rows, B2.COLUMNS2)


def _age(path, port):
    """Every row of a results file that read ``port`` now records an older blob of it (the port changed since)."""
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    raw["port_blobs"] = raw["port_blobs"].map(lambda s: ";".join(
        f"{port}=000000000000" if p.startswith(f"{port}=") else p for p in s.split(";")) if s else s)
    raw.to_csv(path, index=False)


def test_after_a_port_change_stage_2_is_chosen_again_and_old_pairs_are_never_candidates(folders, stub_engine,
                                                                                        monkeypatch):
    """PREREG 3.2: a change to a study-4 port before the freeze "reruns every round 2 row that reads that port, and
    everything chosen from those rows (pairs, candidates, confirmation)". ST's port changes: ST-D1 falls out of the
    three best singles and ST-H4 rises into them. `pairs` refuses until `dev` has rerun the singles, then runs the new
    stage-2 pairs and reruns the stale old ones; the old pairs are listed as not chosen and are never candidates, even
    when "better"; the confirmation reruns a former candidate's stale rows; FINALISTS.md lists the old pairs."""
    key = "xau_v3lite"
    bk = _book("XAUUSDm", start="2020-06-01", days=600, seed=3)
    monkeypatch.setattr(B2, "_book_for", lambda symbol, fids, end, store_dir: bk if fids else None)
    _ready(folders, key, list(B2.SINGLE_IDS2), ports=tuple(B2.PORT_MODULES))
    _rule("XAUUSDm", None).to_csv(folders / "datarule_XAUUSDm.csv", index=False)
    sink = B2.dev_paths2(key)[0]
    spec = {"BASE": (40.0, 10.0), "ALLOW": (40.0, 10.0)}
    spec.update({f: (10.0, 10.0) for f in B2.SINGLE_IDS2})                 # score 1, below the base's 4
    spec.update({"ST-D1": (80.0, 10.0), "PSX-H1": (60.0, 10.0), "E200-H1": (50.0, 10.0), "ADX20-H4": (45.0, 10.0)})
    old = ["ST-D1&PSX-H1", "ST-D1&E200-H1", "PSX-H1&E200-H1"]              # chosen from ST-D1, PSX-H1, E200-H1
    spec.update({"ST-D1&PSX-H1": (95.0, 10.0), "ST-D1&E200-H1": (90.0, 10.0), "PSX-H1&E200-H1": (70.0, 10.0)})
    _dev_rows(key, spec)
    assert B2.dev_selectable2(key)[1:] == (old, [])
    # ST's port changes before the freeze: every row that reads it is stale
    _age(sink, "st")
    with pytest.raises(B2.StaleRows, match="dev --base"):
        B2.dev_selectable2(key)
    with pytest.raises(B2.StaleRows, match="dev --base"):
        B2.run_pairs2(key, workers=1, ports=("st",), log=lambda *x: None)
    assert stub_engine.calls == []
    # `dev` reruns ST's singles on the port of now: ST-D1 falls below the base, ST-H4 rises to the top
    _dev_rows(key, {"ST-H1": (10.0, 10.0), "ST-H4": (99.0, 10.0), "ST-D1": (20.0, 10.0)})
    with pytest.raises(B2.StaleRows, match="pairs --base"):          # the stale old pairs: `pairs` reruns them
        B2.dev_selectable2(key)
    new = B2.run_pairs2(key, workers=1, ports=("st",), log=lambda *x: None)
    assert new == ["ST-H4&PSX-H1", "ST-H4&E200-H1", "PSX-H1&E200-H1"]
    ran = [c[2] for c in stub_engine.calls if c[0] == "sec"]
    assert ran == ["ST-H4&PSX-H1", "ST-H4&E200-H1", "ST-D1&E200-H1", "ST-D1&PSX-H1"]   # PSX-H1&E200-H1 is fresh
    assert B2.stale_rows(B.read_rows(sink)).empty and B2.ports_check().empty
    n = len(stub_engine.calls)
    assert B2.run_pairs2(key, workers=1, ports=("st",), log=lambda *x: None) == new and len(stub_engine.calls) == n
    # the old pairs, "better" than every variant chosen now, are never candidates: they are listed as not chosen
    _dev_rows(key, {"ST-D1&PSX-H1": (300.0, 10.0), "ST-D1&E200-H1": (250.0, 10.0), "ST-H4&PSX-H1": (98.0, 10.0),
                    "ST-H4&E200-H1": (97.0, 10.0)})
    Y, pairs, others = B2.dev_selectable2(key)
    assert pairs == new and others == ["ST-D1&E200-H1", "ST-D1&PSX-H1"] and not set(others) & set(Y["vid"])
    cands = ["ST-H4", "ST-H4&PSX-H1", "ST-H4&E200-H1"]
    assert B2.candidates2(Y) == cands and B.Variant("ST-D1&PSX-H1").kind == "pair"
    # a stage-2 pair whose rows are stale again (a second change of ST's port) is rerun by `pairs`
    _age(sink, "st")
    _dev_rows(key, {"ST-H1": (10.0, 10.0), "ST-H4": (99.0, 10.0), "ST-D1": (20.0, 10.0)})
    n = len(stub_engine.calls)
    B2.run_pairs2(key, workers=1, ports=("st",), log=lambda *x: None)
    assert [c[2] for c in stub_engine.calls[n:] if c[0] == "sec"] == ["ST-H4&PSX-H1", "ST-H4&E200-H1", "ST-D1&E200-H1",
                                                                     "ST-D1&PSX-H1"]
    _dev_rows(key, {"ST-D1&PSX-H1": (300.0, 10.0), "ST-D1&E200-H1": (250.0, 10.0), "ST-H4&PSX-H1": (98.0, 10.0),
                    "ST-H4&E200-H1": (97.0, 10.0)})
    # the confirmation: a former candidate's stale rows are rerun beside the candidates of now
    conf = folders / f"confirm_{key}.csv"
    nets = {"BASE": (40.0, 10.0), "ST-H4": (99.0, 10.0), "ST-H4&PSX-H1": (98.0, 10.0), "ST-H4&E200-H1": (97.0, 10.0),
            "ST-D1&PSX-H1": (95.0, 10.0)}
    _dev_rows(key, nets, blobs={"ST-D1&PSX-H1": "st=000000000000"}, mode="ticks", windows=B.DEV_QUARTERS,
              seeds=B.SEEDS, path=conf)
    with pytest.raises(B2.StaleRows, match="confirm --base"):
        B2.choose2(keys=[key])
    n = len(stub_engine.calls)
    assert B2.confirm2(key, workers=1, log=lambda *x: None) == (cands, ["ST-D1&PSX-H1"])
    assert {c[2] for c in stub_engine.calls[n:] if c[0] == "tick"} == {"ST-D1&PSX-H1"}
    ch = B2.choose2(keys=[key])[key]
    assert (ch["pairs"], ch["not_chosen"], ch["candidates"]) == (new, others, cands)
    assert ch["finalists"] == ["ST-H4", "ST-H4&PSX-H1"]
    sel = B2.selection_frame({key: ch})
    (folders / "AUDIT.md").write_text(hashlib.sha256(sel.to_csv(index=False).encode()).hexdigest())
    text = B2.freeze2({key: ch}).read_text()
    assert "`ST-H4&PSX-H1`, `ST-H4&E200-H1`, `PSX-H1&E200-H1`" in text and "never ranked" in text
    assert "`ST-D1&E200-H1`, `ST-D1&PSX-H1`" in text and B2.read_finalists2() == {key: ["ST-H4", "ST-H4&PSX-H1"]}


# ───────────────────────────── the exam's words ─────────────────────────────

def _exam_files(folder, key, vids, nets, warm_skip=(), mode="ticks"):
    """exam_<key>.csv (raw ticks under 8 timings, or the M1-bar model) and exam_sec_<key>.csv per period, as
    ``run_exam2`` writes them, with ``nets[(vid, window)]`` the net per period; a warm-up file where each filter is
    examinable everywhere but on ``warm_skip`` (item, period) pairs; a data rule keeping every period."""
    b = B2.base_of(key)
    rows, sec, warm, rule = [], [], [], []
    for name, (qs, cont) in B2.exam_windows2(b.symbol).items():
        for w in qs:
            rule.append(dict(window=name, period=w.name, decision="kept"))
            for vid in [B2.BASE] + list(vids):
                net = nets.get((vid, name), 50.0)
                base = dict(design=key, vid=vid, stage=w.stage, window=w.name, period=w.period, start=w.start,
                            end=w.end, final_equity=2000 + net, net=net, max_dd_pct=10.0, trades=5, wiped=False)
                seeds = B.SEEDS if mode == "ticks" else (0,)
                rows += [dict(base, mode=mode, seed=s) for s in seeds]
                sec.append(dict(base, mode="sec", seed=0))
            for item in set(f for v in vids for f in (B.Variant(v).fids or (B.Variant(v).exit,))) | (
                    {b.stack} if b.stack else set()):
                warm.append(dict(item=item, window=name, period=w.name, examinable=(item, w.name) not in warm_skip,
                                 port_blobs=B2.item_blobs(item)))
    p = B2.exam_paths(key, folder)
    B._append(p["ticks"], rows, B2.COLUMNS2)
    B._append(p["sec"], sec, B2.COLUMNS2)
    pd.DataFrame(rule).to_csv(folder / f"datarule_{b.symbol}.csv", index=False)
    pd.DataFrame(warm).to_csv(folder / f"warmup_{b.symbol}.csv", index=False)


def test_the_exams_words_and_overall_verdicts(folders):
    nets = {("PSX-H1", "t0"): 60.0, ("PSX-H1", "t1"): 60.0, ("PSX-H1", "t2"): 60.0,
            ("ST-H4", "t0"): 60.0, ("ST-H4", "t1"): 40.0,
            ("BASE", "t2"): -20.0, ("E200-H4", "t2"): -10.0, ("E200-H4", "t0"): 55.0, ("E200-H4", "t1"): 55.0}
    _exam_files(folders, "xau_top2", ["PSX-H1", "ST-H4", "E200-H4"], nets,
                warm_skip={("E200-H4", "2016Q2")})
    v = B2.exam_verdict2("xau_top2", ["PSX-H1", "ST-H4", "E200-H4"]).set_index("vid")
    assert v.loc["PSX-H1", "verdict"] == "passes the exam" and v.loc["PSX-H1", "supports_live"]
    assert v.loc["ST-H4", "t1_word"] == "fails" and v.loc["ST-H4", "verdict"] == "fails the exam (T1)"
    assert "not a clean test" in v.loc["ST-H4", "t1_labels"]                    # PREREG 4.6
    for vid in ("PSX-H1", "ST-H4", "E200-H4"):                                  # PREREG 7.2: T1 and T2 are a second use
        assert all("second use" in v.loc[vid, f"{n}_labels"] for n in ("t1", "t2"))
        assert "second use" not in v.loc[vid, "t0_labels"]
    # the base loses in T2 and E200-H4 loses less: "passes (loses less)", which cannot support a live proposal
    assert v.loc["E200-H4", "t2_word"] == "passes (loses less)"
    assert v.loc["E200-H4", "verdict"] == "passes the exam" and not v.loc["E200-H4", "supports_live"]
    assert v.loc["E200-H4", "t0_periods"] == "2016Q3;2016Q4" and "two T0 periods only" in v.loc["E200-H4", "t0_labels"]
    assert math.isclose(v.loc["E200-H4", "t0_score"], 55.0 / 10.0) and math.isclose(v.loc["PSX-H1", "t1_base_score"],
                                                                                   5.0)
    assert math.isclose(v.loc["E200-H4", "t0_score_sec"], 5.5) and math.isclose(v.loc["PSX-H1", "t2_score_sec"], 6.0)
    assert v.loc["PSX-H1", "t1_pass_round1"] and not v.loc["ST-H4", "t1_pass_round1"]      # round 1's exam_verdict


def test_t0_not_examinable_and_a_stacked_base_information_weighted(folders):
    _exam_files(folders, "btc_top2", ["PSX-H4"], {}, warm_skip={("PSX-H4", "2018Q2"), ("PSX-H4", "2018Q3")})
    v = B2.exam_verdict2("btc_top2", ["PSX-H4"]).iloc[0]
    assert v["t0_word"] == "not examinable (warm-up)" and v["verdict"].startswith("passes the second-use windows")
    assert not v["supports_live"] and "six weeks" in v["t0_labels"] and "weaker" in v["t0_labels"]
    _exam_files(folders, "xau_top2_s100", ["ST-H1"], {("ST-H1", "t0"): 70.0},
                warm_skip={("SLOPE100-D1", "2016Q2")})
    s = B2.exam_verdict2("xau_top2_s100", ["ST-H1"]).iloc[0]
    assert s["t0_periods"] == "2016Q3;2016Q4" and s["verdict"] == "information-weighted: T0 passes"
    assert not s["supports_live"] and "information" in s["t1_labels"] and "second use" not in s["t1_labels"]


def test_the_share_blocked():
    b = pd.DataFrame([dict(vid=v, window=w, open_ms=t, side=s) for v, w, t, s in (
        ("BASE", "Q1", 1, "BUY"), ("BASE", "Q1", 2, "SELL"), ("BASE", "Q2", 3, "BUY"), ("BASE", "Q2", 4, "BUY"),
        ("F", "Q1", 1, "BUY"), ("F", "Q1", 2, "BUY"), ("F", "Q2", 4, "BUY"), ("F", "Q2", 9, "SELL"),
        ("N", "Q1", -1, ""))])
    assert B2.share_blocked(b, "F", ["Q1", "Q2"]) == 0.5               # (1, BUY) and (4, BUY) are reproduced
    assert B2.share_blocked(b, "F", ["Q1"]) == 0.5 and B2.share_blocked(b, "N", ["Q1"]) == 1.0
    assert B2.window_word({"score": 2.0, "mean_q": 90.0}, {"score": 2.0, "mean_q": 100.0}) == "passes"
    assert B2.window_word({"score": -0.1, "mean_q": -1.0}, {"score": -1.0, "mean_q": -5.0}) == "passes (loses less)"
    assert B2.window_word({"score": 0.5, "mean_q": 3.0}, {"score": -1.0, "mean_q": -5.0}) == "passes"
    assert B2.window_word({"score": 3.0, "mean_q": 89.0}, {"score": 2.0, "mean_q": 100.0}) == "fails"


# ───────────────────────────── the freeze ─────────────────────────────

def test_the_freeze_needs_the_audit_and_records_the_code(folders):
    Y = _table({"BASE": ([10] * 5, 10.0, False), "ST-H4": ([12] * 5, 8.0, False)})
    Y = B.mark_better(Y)
    Yc = B.mark_better(_table({"BASE": ([10] * 5, 10.0, False), "ST-H4": ([11] * 5, 8.0, False)}))
    choice = {"xau_top2": dict(dev=Y, confirm=Yc, candidates=["ST-H4"], finalists=["ST-H4"]),
              "btc_turtle": dict(dev=Y, confirm=None, candidates=[], finalists=[])}
    sel = B2.selection_frame(choice)
    digest = hashlib.sha256(sel.to_csv(index=False).encode("utf-8")).hexdigest()
    with pytest.raises(PermissionError, match="AUDIT.md"):
        B2.freeze2(choice)
    (folders / "AUDIT.md").write_text(f"The audit matched the selection {digest}.\n")
    f = B2.freeze2(choice)
    text = f.read_text()
    assert B2.frozen() and "`ST-H4`" in text and "no filter improved it" in text and "1.500" in text
    assert "backtesting/research/bot_filters2.py" in text and "backtesting/research/tradeiq3_ind_st.py" in text
    assert "backtesting/research/tradeiq2_ind_coil.py" in text and f"numpy: {np.__version__}" in text
    assert B2.read_finalists2() == {k: (["ST-H4"] if k == "xau_top2" else []) for k in choice}
    assert (folders / "selection.csv").read_bytes() == sel.to_csv(index=False).encode("utf-8")
    B2.check_frozen_code()
    with pytest.raises(FileExistsError):
        B2.freeze2(choice)
    assert not B2.sealed_open()                                       # study 4 is not frozen: still shut


# ───────────────────────────── multiple testing ─────────────────────────────

def _daily(key, vids, seed, days=300):
    rng = np.random.default_rng(seed)
    out, finals = [], {}
    for i, v in enumerate(vids):
        eq = 2000 + np.cumsum(rng.normal(0.5 + 0.1 * i, 5.0, days))
        out += [dict(design=key, vid=v, window="5y", date=str(d.date()), equity=float(e))
                for d, e in zip(pd.date_range("2021-11-13", periods=days), eq)]
        finals[v] = float(eq[-1])
    return out, finals


def _dev_files(folder, key, vids, seed, columns=None):
    daily, finals = _daily(key, vids, seed)
    rows = []
    for j, v in enumerate(vids):
        for w in B.DEV_QUARTERS:
            rows.append(dict(design=key, vid=v, kind=B.Variant(v).kind, stage="dev", window=w.name, period=w.period,
                             start=w.start, end=w.end, mode="sec", seed=0, final_equity=2000 + 10 + j, net=10.0 + j,
                             max_dd_pct=5.0, trades=4, wiped=False, port_blobs=B2.port_blobs(v)
                             if columns else ""))
        rows.append(dict(design=key, vid=v, kind=B.Variant(v).kind, stage="dev", window="5y", period="5y",
                         start=B.FIVE_Y.start, end=B.FIVE_Y.end, mode="sec", seed=0, final_equity=finals[v],
                         net=finals[v] - 2000, max_dd_pct=5.0, trades=40, wiped=False,
                         port_blobs=B2.port_blobs(v) if columns else ""))
    sink, dsink = (B2.dev_paths2(key, folder) if columns else B.dev_paths(key, folder))
    B._append(sink, rows, columns or B.COLUMNS)
    B._append(dsink, daily, B2.DAILY_COLUMNS)


def test_multiple_testing_counts_rounds_1_and_2_together(folders):
    _dev_files(B2.ROUND1_DIR, "xau_top2", ["BASE", "ALLOW", "SIDE200-D1", "TSI-H4", "QQE-D1"], seed=1)
    _dev_files(folders, "xau_top2", ["BASE", "ALLOW", "ST-H4", "PSX-H1"], seed=2, columns=B2.COLUMNS2)
    mt = B2.multiple_testing2("xau_top2", B_=200)
    both = mt[mt["scope"] == "rounds 1 and 2"]
    r2 = mt[mt["scope"] == "round 2"]
    assert set(both["N"]) == {5} and set(r2["N"]) == {2}             # 3 of round 1 and 2 of round 2
    assert set(both["spa_best_vid"]) <= {"SIDE200-D1", "TSI-H4", "QQE-D1", "ST-H4", "PSX-H1"}
    # a stacked base: SPA over its own variants, the deflated Sharpe with N over every gold Top 2 variant
    _dev_files(folders, "xau_top2_s100", ["BASE", "ST-H1", "E200-H4", "AT-H4"], seed=3, columns=B2.COLUMNS2)
    s = B2.multiple_testing2("xau_top2_s100", B_=200)
    assert set(s["N"]) == {3 + 2 + 3} and (s["n_in_bootstrap"] == 3).all()
    assert all(0.0 <= x <= 1.0 for x in s["dsr"])


# ───────────────────────────── the comparison and the export ─────────────────────────────

FIN_1Y = {1: 2600.0, 2: 2100.0, 3: 2900.0, 4: 2400.0, 5: 2700.0, 6: 2200.0, 7: 3800.0, 8: 2500.0}


def _compare_files(folder, key, vids, seed=0, rule=None):
    b = B2.base_of(key)
    rng = np.random.default_rng(seed)
    rows, daily, ticks = [], [], []
    for j, vid in enumerate(vids):
        for w in B2.compare_windows(b.symbol, rule):
            mode = "bars" if b.engine == "bars" else ("ticks" if w.name == "1y" else "sec")
            days = pd.date_range(w.start, w.end, freq="D", inclusive="left")
            days = days[days.dayofweek != 5] if b.symbol == "XAUUSDm" else days
            base = dict(design=key, symbol=b.symbol, vid=vid, kind=B.Variant(vid).kind, stage=w.stage, window=w.name,
                        period=w.period, start=w.start, end=w.end, max_dd_pct=12.0, wiped=False, wiped_at="")
            if mode == "ticks":
                for sd in B.SEEDS:
                    rows.append(dict(base, mode=mode, seed=sd, final_equity=FIN_1Y[sd] + 100 * j,
                                     net=FIN_1Y[sd] + 100 * j - 2000, trades=100 + sd))
                    eq = 2000 + np.cumsum(rng.normal(1, 10, len(days)))
                    eq[0] = 2000.0
                    ticks += [dict(design=key, vid=vid, window=w.name, seed=sd, date=str(d.date()), equity=float(e))
                              for d, e in zip(days, eq)]
                continue
            eq = 2000 + np.cumsum(rng.normal(1, 10, len(days)))
            eq[0] = 2000.0
            rows.append(dict(base, mode=mode, seed=0, final_equity=float(eq[-1]), net=float(eq[-1]) - 2000, trades=50))
            daily += [dict(design=key, vid=vid, window=w.name, date=str(d.date()), equity=float(e))
                      for d, e in zip(days, eq)]
    B._append(folder / f"compare_{key}.csv", rows, B2.COLUMNS2)
    B._append(folder / f"daily_compare_{key}.csv", daily, B2.DAILY_COLUMNS)
    if ticks:
        B._append(folder / f"daily_compare_ticks_{key}.csv", ticks, B.TICK_DAILY_COLUMNS)


def test_the_export_writes_the_comparison_pages_contract(folders, tmp_path):
    _compare_files(folders, "xau_top2_s100", ["BASE", "ST-H4"], seed=1)
    _compare_files(folders, "btc_turtle", ["BASE"], seed=2)
    for s in ("XAUUSDm", "BTCUSDm"):
        _rule(s, None).to_csv(folders / f"datarule_{s}.csv", index=False)
    data = tmp_path / "data"
    # PREREG 8 and 10: the page scores T0, T1 (new) and 8y, so it waits for both freezes and study 4's exam
    _finalists_md(folders, {"xau_top2_s100": ["ST-H4"]})
    with pytest.raises(B2.SealedWindowError, match="study 4|tradeiq_supertrend|study4"):
        B2.export_compare2(data, folders, log=lambda *x: None)        # this round frozen, study 4 not
    with pytest.raises(SystemExit, match="export refused"):
        B2.main(["export", "--out", str(data), "--compare-dir", str(folders)])
    _freeze_file(B2.STUDY4_DIR)
    with pytest.raises(B2.CompareRefused, match="study 4's exam"):
        B2.export_compare2(data, folders, log=lambda *x: None)
    (B2.STUDY4_DIR / "EXAM.md").write_text("# study 4's exam\n")
    (folders / "ABANDONED.md").write_text("Entry: x\n")
    with pytest.raises(B2.SealedWindowError):                         # this round abandoned: no export
        B2.export_compare2(data, folders, log=lambda *x: None)
    (folders / "ABANDONED.md").unlink()
    assert not data.exists()
    res = B2.export_compare2(data, folders, log=lambda *x: None)
    rep = CP.validate(data)
    assert rep["errors"] == []
    s = pd.read_csv(data / "bot_filters_trend__series.csv", dtype=str, keep_default_na=False).set_index("series_id")
    assert list(s.index) == ["bot_filters_trend:btc_turtle|BASE", "bot_filters_trend:xau_top2_s100|BASE",
                             "bot_filters_trend:xau_top2_s100|ST-H4"]          # the bases in BASES' order
    assert list(s["role"]) == ["base", "base", "finalist"] and set(s["source"]) == {"bot_filters_trend"}
    assert s.iloc[2]["label"] == "Top 2 + daily MA100 slope + 4H Supertrend direction"
    assert "information-weighted" in s.iloc[2]["notes"] and s.iloc[0]["kind"] == "rule"
    m = pd.read_csv(data / "bot_filters_trend__metrics.csv", dtype=str, keep_default_na=False)
    assert set(m["window"]) == {"8y", "5y", "new", "t0", "1y"} and len(res["metrics"]) == 15
    want = {"8y": "mixed", "5y": "in", "new": "out", "t0": "out", "1y": "in"}
    assert all(r["sample"] == want[r["window"]] for _, r in m.iterrows())
    t0 = m[(m["window"] == "t0")].set_index("series_id")
    assert t0.loc["bot_filters_trend:btc_turtle|BASE", "start"] == "2018-04-01"
    assert t0.loc["bot_filters_trend:xau_top2_s100|BASE", "end"] == "2017-01-01"
    one = m[(m["window"] == "1y") & (m["series_id"] == "bot_filters_trend:xau_top2_s100|BASE")].iloc[0]
    assert float(one["final_usd"]) == 2550.0 and "median" in one["row_notes"]
    assert sorted(p.name for p in data.iterdir()) == sorted(
        [f"bot_filters_trend__curves_{w}.csv.gz" for w in ("1y", "5y", "8y", "new", "t0")] +
        ["bot_filters_trend__metrics.csv", "bot_filters_trend__series.csv"])
    # an incomplete comparison writes nothing
    p = folders / "compare_btc_turtle.csv"
    r = B.read_rows(p)
    r[r["window"] != "t0"].to_csv(p, index=False)
    data2 = tmp_path / "data2"
    with pytest.raises(ValueError, match="BASE t0"):
        B2.export_compare2(data2, folders, log=lambda *x: None)
    assert not data2.exists() or not any(data2.iterdir())
    # the data rule drops gold's 2016Q2: the T0 account is the stretch from 2016Q3 on, labelled so; an account of the
    # whole of T0 no longer matches its window
    (folders / "compare_btc_turtle.csv").unlink()
    cut = _rule("XAUUSDm", None, {"2016Q2": "dropped"})
    cut.to_csv(folders / "datarule_XAUUSDm.csv", index=False)
    with pytest.raises(ValueError, match="another window"):
        B2.export_compare2(data2, folders, log=lambda *x: None)
    for f in ("compare_xau_top2_s100.csv", "daily_compare_xau_top2_s100.csv", "daily_compare_ticks_xau_top2_s100.csv"):
        (folders / f).unlink()
    _compare_files(folders, "xau_top2_s100", ["BASE", "ST-H4"], seed=1, rule=cut)
    B2.export_compare2(data2, folders, log=lambda *x: None)
    m2 = pd.read_csv(data2 / "bot_filters_trend__metrics.csv", dtype=str, keep_default_na=False)
    t0 = m2[m2["window"] == "t0"]
    assert set(t0["start"]) == {"2016-07-01"} and all("T0 cut to 2016-07-01" in n for n in t0["row_notes"])
    assert not any("T0 cut" in n for n in m2.loc[m2["window"] != "t0", "row_notes"])


# ───────────────────────────── BUILD.md ─────────────────────────────

def test_every_command_checks_the_frozen_plan_first(folders):
    """PREREG 11, step 1: the plan is frozen before any work. Every command that runs, fixes or writes anything checks
    that PREREG.md matches PREREG.md.sha256 and refuses otherwise; BUILD.md's section 1 records the sha256 checked."""
    assert B2._hash_ok(SKELETON.parent, "PREREG.md")                  # the repository's plan is the frozen one
    digest = B2.require_prereg("test")
    assert digest in B2.block_text("prereg") and "first checked by `test`" in B2.block_text("prereg")
    B2.require_prereg("again")
    assert "`again`" not in B2.block_text("prereg")                    # written once
    (folders / "PREREG.md").write_text("# the plan, edited after its freeze\n")
    assert not B2.prereg_frozen()
    for fn in (lambda: B2.run_dev2("xau_top2", [B2.BASE]), lambda: B2.warmup("XAUUSDm"),
               lambda: B2.datacheck("BTCUSDm"), lambda: B2.identity_turtle2(), lambda: B2.identity_stacked2(),
               lambda: B2.identity_ticks2("XAUUSDm"), lambda: B2.run_pairs2("xau_top2"),
               lambda: B2.run_confirm2("xau_top2", []), lambda: B2.choose2(keys=["xau_top2"]),
               lambda: B2.run_exam2("xau_top2", []), lambda: B2.run_baserate2("xau_top2"),
               lambda: B2.rescore2("xau_top2", "fwd-1"), lambda: B2.run_compare2("xau_top2"),
               lambda: B2.export_compare2(folders / "x", folders)):
        with pytest.raises(B2.PlanNotFrozen):
            fn()
    for argv in (["score"], ["dev", "--base", "xau_top2"], ["select"], ["verdict"], ["mt"]):
        with pytest.raises(SystemExit, match="PREREG.md"):
            B2.main(argv)
    B2.main(["ports-check"])                                         # read only: no check
    (folders / "PREREG.md.sha256").unlink()
    with pytest.raises(B2.PlanNotFrozen):
        B2.require_prereg("no hash")


def test_build_md_holds_every_block_the_commands_write(folders):
    text = SKELETON.read_text(encoding="utf-8")
    for name in ("prereg", "identity-XAUUSDm", "identity-BTCUSDm", "identity-stacked", "identity-turtle",
                 "datarule-XAUUSDm", "datarule-BTCUSDm", "warmup-XAUUSDm", "warmup-BTCUSDm", "eligible", "bases"):
        a, z = B2._marker(name)
        assert a in text and z in text and text.index(a) < text.index(z), name
    B2.write_block("eligible", "| a |\n|---|\n| 1 |")
    body = (folders / "BUILD.md").read_text()
    assert "| a |\n|---|\n| 1 |\n<!-- /bot_filters2:eligible -->" in body
    B2.write_block("eligible", "second")
    assert "| a |" not in (folders / "BUILD.md").read_text() and "second" in (folders / "BUILD.md").read_text()
    with pytest.raises(ValueError, match="no block"):
        B2.write_block("nothing", "x")


# ───────────────────────────── the identity drivers and the comparison's stages (stub hooks) ─────────────────────────────

class _Res:
    """What identity check 1 reads of a run: final equity, max DD, baskets, fills."""

    def __init__(self, final, dd, trades):
        self.scalars = {"final_equity": final, "max_drawdown_pct": dd}
        self.baskets = pd.DataFrame({"pnl": np.zeros(trades)})
        self.fills = pd.DataFrame({"price": np.arange(2 * trades, dtype=float)})


def _same_task(task):
    """A per-second task whose base and identity filter give the same rows (the identity holds)."""
    key, vid, windows = task
    rows = []
    for w in windows:
        rows.append(dict(design=key, symbol=B.DESIGNS[key].symbol, vid=vid, kind=B.Variant(vid).kind, stage=w.stage,
                         window=w.name, period=w.period, start=w.start, end=w.end, mode="sec", seed=0,
                         final_equity=2010.0, net=10.0, return_pct=0.5, max_dd_pct=1.0, trades=3, wiped=False,
                         wiped_at="", blocked_regime=0, blocked_trend=0, skipped_trades=0, run_s=0.0, history_from=""))
    return dict(vid=vid, rows=rows, daily=[dict(design=key, vid=vid, window="5y", date="2021-11-14", equity=2000.0)],
                seconds=0.0)


def test_identity_check_1_driver_writes_its_file_and_build_md(folders, stub_engine, monkeypatch):
    pub = {k: B.published_5y(k) for k in ("xau_v3lite", "xau_top1", "xau_top2")}

    def run(cfg, prep, light=False, regime=None):
        key = next(k for k, b in B.DESIGNS.items() if b.symbol == cfg.symbol and b.engine == "ticks"
                   and B.design_cfg(k, B.FIVE_Y.start, B.FIVE_Y.end) == cfg)
        p = pub[key]
        return _Res(p["final_equity"], p["max_dd_pct"], p["trades"])
    monkeypatch.setattr(B2, "_engine_run", run)
    monkeypatch.setattr(B2, "SEC_TASK", _same_task)
    df = B2.identity_ticks2("XAUUSDm", workers=1, log=lambda *x: None)
    assert list(df["base"]) == ["xau_v3lite", "xau_top1", "xau_top2"]
    assert df["equals_published"].all() and df["fills_identical"].all() and (df["dev_accounts"] == 24).all()
    assert len([c for c in stub_engine.calls if c[0] == "prepare"]) == 1          # one prepare for the three
    assert (folders / "identity_XAUUSDm.csv").exists()
    assert "equals_published" in (folders / "BUILD.md").read_text()
    for k in ("xau_v3lite", "xau_top1", "xau_top2"):
        assert set(B.read_rows(B2.dev_paths2(k)[0])["vid"]) == {"BASE", "ALLOW"}
        assert B2.identity_passed(k)[0]
    # Top 1's five-year account one cent off FINAL10's: the file and BUILD.md record it, then the check fails loudly
    # and no variant of Top 1 may run (the other two still may)
    def off(cfg, prep, light=False, regime=None):
        r = run(cfg, prep)
        if cfg == B.design_cfg("xau_top1", B.FIVE_Y.start, B.FIVE_Y.end):
            return _Res(r.scalars["final_equity"] + 0.01, r.scalars["max_drawdown_pct"], len(r.baskets))
        return r
    monkeypatch.setattr(B2, "_engine_run", off)
    with pytest.raises(B2.IdentityError2, match="xau_top1"):
        B2.identity_ticks2("XAUUSDm", workers=1, log=lambda *x: None)
    df = pd.read_csv(folders / "identity_XAUUSDm.csv").set_index("base")
    assert not df.loc["xau_top1", "equals_published"] and df.loc["xau_v3lite", "equals_published"]
    assert not B2.identity_passed("xau_top1")[0] and B2.identity_passed("xau_top2")[0]


def test_identity_check_2_driver(folders, stub_engine, monkeypatch):
    monkeypatch.setattr(B2, "SEC_TASK", _same_task)
    monkeypatch.setattr(B2, "_book_for", lambda symbol, fids, end, store_dir: _book("XAUUSDm", start="2020-06-01",
                                                                                     days=400, seed=3))
    r1 = [dict(design="xau_top2", vid=f, window=w.name, stage="dev", mode="sec", seed=0, final_equity=2010.0,
               max_dd_pct=1.0, trades=3, wiped=False) for f in ("SLOPE100-D1", "MSD-D1") for w in B.DEV_WINDOWS]
    B._append(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0], r1)
    df = B2.identity_stacked2(workers=1, log=lambda *x: None)
    assert list(df["base"]) == ["xau_top2_s100", "xau_top2_msd"] and (df["accounts"] == 24).all()
    assert list(df["five_year_final"]) == [2010.0, 2010.0]
    for k, stack in (("xau_top2_s100", "SLOPE100-D1"), ("xau_top2_msd", "MSD-D1")):
        rows = B.read_rows(B2.dev_paths2(k)[0])
        assert set(rows["vid"]) == {"BASE"} and set(rows["engine_vid"]) == {stack} and len(rows) == 24
        assert B2.identity_passed(k)[0]
    assert len([c for c in stub_engine.calls if c[0] == "prepare"]) == 1          # one prepare for both
    # round 1's MSD-D1 rows differ on one quarter: the file records the difference, then the check fails loudly
    raw = pd.read_csv(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0])
    raw.loc[(raw["vid"] == "MSD-D1") & (raw["window"] == "C2"), "trades"] = 7
    raw.to_csv(B.dev_paths("xau_top2", B2.ROUND1_DIR)[0], index=False)
    with pytest.raises(B2.IdentityError2, match="xau_top2_msd"):
        B2.identity_stacked2(workers=1, log=lambda *x: None)
    df = pd.read_csv(folders / "identity_stacked.csv", keep_default_na=False).set_index("base")
    assert df.loc["xau_top2_msd", "accounts"] == 0 and "C2" in df.loc["xau_top2_msd", "difference"]
    assert B2.identity_passed("xau_top2_s100")[0] and not B2.identity_passed("xau_top2_msd")[0]


def test_compare_runs_the_plans_accounts_after_the_gate(folders, monkeypatch):
    seen, spans = [], []

    def rec(stage):
        def run(key, vids, windows, sink, *a, **k):
            seen.append((stage, key, list(vids), tuple(w.name for w in windows), Path(sink).name,
                         Path(k["daily_sink"]).name if k.get("daily_sink") else ""))
            spans.extend((key, w.name, w.start, w.end) for w in windows if w.name == "t0")
            return pd.DataFrame(columns=B2.COLUMNS2)
        return run
    from pathlib import Path
    for s in ("sec", "tick", "bar"):
        monkeypatch.setattr(B2, f"run_{s}_stage2", rec(s))
    for s in ("XAUUSDm", "BTCUSDm"):
        _rule(s, None).to_csv(folders / f"datarule_{s}.csv", index=False)
    _open_both(folders)
    with pytest.raises(B2.CompareRefused, match="study 4's exam"):
        B2.run_compare2("xau_top2")
    (B2.STUDY4_DIR / "EXAM.md").write_text("# study 4's exam\n")
    B2.run_compare2("xau_top2")                                     # no finalist: its base alone, no exam needed
    B2.run_compare2("btc_turtle", ["ST-H4"])
    assert seen == [("sec", "xau_top2", ["BASE"], ("8y", "5y", "new"), "compare_xau_top2.csv", ""),
                    ("sec", "xau_top2", ["BASE"], ("t0",), "compare_xau_top2.csv", ""),
                    ("tick", "xau_top2", ["BASE"], ("1y",), "compare_xau_top2.csv", "daily_compare_ticks_xau_top2.csv"),
                    ("bar", "btc_turtle", ["BASE", "ST-H4"], ("8y", "5y", "new", "t0", "1y"), "compare_btc_turtle.csv",
                     "")]
    assert spans == [("xau_top2", "t0", "2016-04-01", "2017-01-01"), ("btc_turtle", "t0", "2018-04-01", "2018-11-13")]
    # the data rule drops gold's 2016Q2: the T0 account starts flat at 2016Q3 (no prepare spans the dropped period)
    _rule("XAUUSDm", None, {"2016Q2": "dropped"}).to_csv(folders / "datarule_XAUUSDm.csv", index=False)
    spans.clear()
    B2.run_compare2("xau_top2")
    assert spans == [("xau_top2", "t0", "2016-07-01", "2017-01-01")]
    # a finalist's base needs its exam first
    _finalists_md(folders, {"btc_top2": ["ST-H4"]})
    with pytest.raises(B2.CompareRefused, match="not complete"):
        B2.run_compare2("btc_top2")


def test_the_base_rate_gets_past_the_guard_after_both_freezes(folders, tmp_path):
    _open_both(folders)
    with pytest.raises(FileNotFoundError, match="datacheck"):
        B2.run_baserate2("btc_turtle", workers=1, store_dir=tmp_path / "no_store")


def test_the_command_line_on_an_empty_study(folders, capsys):
    B2.main(["ports-check"])
    B2.main(["score"])
    assert "(none)" in (folders / "BUILD.md").read_text() and B2.block_text("prereg").startswith("`PREREG.md` has")
    with pytest.raises(SystemExit):
        B2.main(["dev", "--base", "hull"])
    with pytest.raises(ValueError, match="every single"):            # stage 2 needs every single's result first
        B2.main(["pairs", "--base", "xau_top2"])
    with pytest.raises(ValueError, match="no Development result"):   # the candidates of now need the base's rows
        B2.main(["confirm", "--base", "xau_top2"])


# ───────────────────────────── the commands on a synthetic store ─────────────────────────────

def _write_store(root, symbol, m1, last=None):
    """Hand-made M1 bars in the store's layout (one folder per month: m1.npz and meta.json; no ticks)."""
    import json
    t = np.asarray(m1["t"], np.int64)
    months = pd.to_datetime(t, unit="s").to_period("M")
    for per in sorted(set(months)):
        k = np.asarray(months == per)
        out = root / symbol / f"{per.year:04d}_{per.month:02d}"
        out.mkdir(parents=True, exist_ok=True)
        np.savez(out / "m1.npz", t=t[k], o=m1["o"][k], h=m1["h"][k], l=m1["l"][k], c=m1["c"][k],
                 ask_c=m1["c"][k] + 0.2, spread_mean=m1["spread_mean"][k], spread_max=m1["spread_mean"][k],
                 n=m1["n"][k].astype(np.int64))
        first = pd.Timestamp(int(t[k][0]), unit="s", tz="UTC").isoformat()
        lst = pd.Timestamp(int(t[k][-1]) + 59, unit="s", tz="UTC").isoformat()
        (out / "meta.json").write_text(json.dumps({"symbol": symbol, "first": first, "last": last or lst}))
    return root


def test_filterbook2_loads_round_1s_bars_from_the_store_and_guards_its_end(folders, tmp_path):
    root = _write_store(tmp_path / "store", "XAUUSDm", _m1("2022-01-03", 50))
    bk = B2.FilterBook2("XAUUSDm", "2022-02-15", root)
    ref = B.FilterBook("XAUUSDm", "2022-02-15", root)
    assert bk.history_from == ref.history_from and np.array_equal(bk.bars("D1").tc, ref.bars("D1").tc)
    assert np.array_equal(bk.sides("SIDE50-H4").al, ref.sides("SIDE50-H4").al) and bk.sides("ST-H4").al.any()
    with pytest.raises(B2.SealedWindowError):
        B2.FilterBook2("XAUUSDm", "2026-11-20", root)


def test_datacheck_writes_the_data_rule_from_the_store_and_the_prepares(folders, tmp_path, monkeypatch):
    m = _m1("2019-01-01", 60, step_s=120)                          # 2019Q1 only: the other quarters expect nothing
    root = _write_store(tmp_path / "store", "BTCUSDm", m)

    class P:
        n_rows, closes, nwarm = 7, {"M1": np.zeros(5)}, {"M1": 1}
    monkeypatch.setattr(B2, "_prepare", lambda s, a, z, tfs, mode="sec", store_dir=None: P())
    df = B2.datacheck("BTCUSDm", store_dir=root, log=lambda *x: None)
    assert (folders / "datarule_BTCUSDm.csv").exists() and len(df) == 3 + 9
    assert set(df.loc[df["window"] == "t0", "sec_prepare"]) == {"ok"} and set(df.loc[df["window"] == "t1",
                                                                                 "sec_prepare"]) == {""}
    assert df.set_index("period").loc["2019Q1", "m1_bars"] == 43200
    block = (folders / "BUILD.md").read_text().split("<!-- bot_filters2:datarule-BTCUSDm -->")[1].split("<!--")[0]
    assert "2019Q1" in block and "T0-stub" in block and "(not run yet)" not in block
    assert B2.read_datarule("BTCUSDm").shape[0] == 12


def test_warmup_fixes_each_items_eligibility_once(folders, tmp_path, monkeypatch):
    monkeypatch.setattr(B2, "exam_windows2", _tiny_windows)
    monkeypatch.setattr(B2, "MERGE_OFFSETS", {"t0": (3,), "t1": (20, 3)})
    root = _write_store(tmp_path / "store", "BTCUSDm", _m1("2022-01-03", 105, level=30000.0, vol=25.0))
    rule = pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in _tiny_windows("x").items()
                         for p in qs])
    rule.to_csv(folders / "datarule_BTCUSDm.csv", index=False)
    kl = {"t": np.arange(TM.s_of("2022-01-03"), TM.s_of("2022-04-20"), 3600, dtype=np.int64)}
    kl.update(volume=np.full(len(kl["t"]), 100.0), off_hour=np.zeros(len(kl["t"]), bool))
    real = B2.FilterBook2

    def book(symbol, end=B2.DEV_END, store_dir=None, history_from=None):
        b = real(symbol, end, store_dir, history_from)
        b.mk._binance = kl                                            # synthetic Binance volume
        return b
    monkeypatch.setattr(B2, "FilterBook2", book)
    warm, el = B2.warmup("BTCUSDm", store_dir=root, log=lambda *x: None)
    assert set(warm["item"]) == {f for f in B2.SINGLE_IDS2 if B2.filter_of2(f).port is None}   # no port admitted
    assert set(el["base"]) == {"btc_top2", "btc_turtle"} and len(el) == 2 * 10
    first = (folders / "eligible.csv").read_text()
    (B2.PORTING_DIR / "st.md").write_text("notes\n")
    warm2, el2 = B2.warmup("BTCUSDm", ports=["st"], store_dir=root, log=lambda *x: None)
    assert {"ST-H1", "ST-H4", "ST-D1", "X-ST-H4", "X-ST-D1"} <= set(warm2["item"])
    assert (folders / "eligible.csv").read_text().startswith(first.rstrip("\n").split("\n")[0])
    assert len(el2) == 2 * 13 + 2                                    # ST's three on both bases, the Turtle's two exits
    assert "EXIT:X-ST-D1" in set(el2["vid"])
    old = pd.read_csv(folders / "eligible.csv", dtype=str, keep_default_na=False)
    assert old.iloc[:20].equals(pd.read_csv(pd.io.common.StringIO(first), dtype=str, keep_default_na=False))
    text = (folders / "BUILD.md").read_text()
    assert "Merge checks" in text and "X-ST-H4" in text and "| btc_turtle | EXIT:X-ST-D1 |" in text
    st = {"ST-H1", "ST-H4", "ST-D1", "X-ST-H4", "X-ST-D1"}
    assert set(warm2.loc[warm2["item"].isin(st), "port_blobs"]) == {B2.item_blobs("ST-H1")}
    assert set(warm2.loc[~warm2["item"].isin(st), "port_blobs"]) == {""}
    # ST's port changes after its warm-up (PREREG 3.2): its merge checks and eligibility are stale and listed; a
    # warm-up without ST admitted leaves them so; with ST, they are computed again and appended after the old rows
    n_warm, n_el = len(pd.read_csv(folders / "warmup_BTCUSDm.csv")), len(old)
    _age(folders / "warmup_BTCUSDm.csv", "st")
    _age(folders / "eligible.csv", "st")
    assert set(B2.ports_check()["file"]) == {"warmup_BTCUSDm.csv", "eligible.csv"}
    assert set(B2.stale_warm(B2.read_warm("BTCUSDm"))["item"]) == st
    assert B2.warmup("BTCUSDm", store_dir=root, log=lambda *x: None)[1].shape[0] == len(el2)
    assert len(pd.read_csv(folders / "warmup_BTCUSDm.csv")) == n_warm and len(B2.ports_check()) == 2
    said = []
    warm3, el3 = B2.warmup("BTCUSDm", ports=["st"], store_dir=root, log=said.append)
    assert any("computed again" in s for s in said) and any("fixed again" in s for s in said)
    assert B2.ports_check().empty and B2.stale_warm(warm3).empty and len(el3) == len(el2)
    raw = pd.read_csv(folders / "warmup_BTCUSDm.csv", dtype=str, keep_default_na=False)
    per_item = len(warm2) // warm2["item"].nunique()
    assert len(raw) == n_warm + len(st) * per_item                      # the old rows stay, the new ones follow
    assert (raw.iloc[:n_warm]["port_blobs"].isin(["", "st=000000000000"])).all()
    rel = pd.read_csv(folders / "eligible.csv", dtype=str, keep_default_na=False)
    assert len(rel) == n_el + 2 * 3 + 2 and rel.iloc[:20].equals(old.iloc[:20])
    assert set(B2.fresh_eligible(B2.read_eligible())["vid"]) == set(el2["vid"])


def test_the_exam_and_the_rescore_drivers_after_both_freezes(folders, tmp_path, monkeypatch):
    seen = []

    def rec(stage):
        def run(key, vids, windows, sink, *a, **k):
            seen.append((stage, key, tuple(vids), tuple(w.name for w in windows), Path(sink).name))
            return pd.DataFrame(columns=B2.COLUMNS2)
        return run
    from pathlib import Path
    for s in ("sec", "tick", "bar"):
        monkeypatch.setattr(B2, f"run_{s}_stage2", rec(s))
    root = _write_store(tmp_path / "store", "BTCUSDm", _m1("2026-11-02", 20, level=30000.0, vol=25.0),
                        last="2027-02-20T00:00:00+00:00")
    _open_both(folders, {"btc_top2": ["ST-H4"], "btc_turtle": ["EXIT:X-PPST-D1"]})
    rule = pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in
                         B2.exam_windows2("BTCUSDm").items() for p in qs])
    rule.loc[rule["period"] == "2018Q2", "decision"] = "kept (per second only)"
    rule.loc[rule["period"] == "2019Q2", "decision"] = "dropped"
    rule.to_csv(folders / "datarule_BTCUSDm.csv", index=False)
    # the exam reads the warm-up rule: refused while a finalist's warm-up rows read another blob of its port
    warm = [dict(item=i, window=n, period=w.name, examinable=True, port_blobs=b)
            for i, b in (("ST-H4", "st=000000000000"), ("X-PPST-D1", B2.item_blobs("X-PPST-D1")))
            for n, (qs, _) in B2.exam_windows2("BTCUSDm").items() for w in qs]
    _append_csv(folders / "warmup_BTCUSDm.csv", warm)
    with pytest.raises(B2.StaleRows, match="ST-H4"):
        B2.run_exam2("btc_top2", store_dir=root, log=lambda *x: None)
    assert seen == []
    _append_csv(folders / "warmup_BTCUSDm.csv", [dict(r, port_blobs=B2.item_blobs("ST-H4")) for r in warm
                                                 if r["item"] == "ST-H4"])
    B2.run_exam2("btc_top2", store_dir=root, log=lambda *x: None)
    t0q = ("2018Q2", "2018Q3", "T0-stub")
    t1q = tuple(w.name for w in B.T1_QUARTERS if w.name != "2019Q2")
    # T1 without its 2019Q2: two stretches, each its own continuous account and per-second prepare (T1-a, T1-b)
    assert seen == [("tick", "btc_top2", ("BASE", "ST-H4"), ("2018Q3", "T0-stub"), "exam_btc_top2.csv"),
                    ("sec", "btc_top2", ("BASE", "ST-H4"), t0q + ("T0",), "exam_sec_btc_top2.csv"),
                    ("tick", "btc_top2", ("BASE", "ST-H4"), t1q, "exam_btc_top2.csv"),
                    ("sec", "btc_top2", ("BASE", "ST-H4"), ("T1-stub", "2019Q1", "T1-a"), "exam_sec_btc_top2.csv"),
                    ("sec", "btc_top2", ("BASE", "ST-H4"), t1q[2:] + ("T1-b",), "exam_sec_btc_top2.csv"),
                    ("sec", "btc_top2", ("BASE", "ST-H4"), ("forward",), "forward_btc_top2.csv")]
    assert B2.exam_missing2("btc_top2", ["ST-H4"]) and any("T1 (per second)" in m for m in
                                                            B2.exam_missing2("btc_top2", ["ST-H4"]))
    seen.clear()
    B2.run_exam2("btc_turtle", store_dir=root, log=lambda *x: None)
    assert [s[3][-1] for s in seen] == ["T0", "T1-a", "T1-b", "forward"] and seen[0][2] == ("BASE", "EXIT:X-PPST-D1")
    assert {s[0] for s in seen} == {"bar"}
    seen.clear()
    B2.rescore2("btc_top2", "fwd-1", store_dir=root, log=lambda *x: None)
    assert seen == [("sec", "btc_top2", ("BASE", "ST-H4"), ("fwd-1",), "rescore_btc_top2.csv")]
    with pytest.raises(PermissionError, match="data end"):
        B2.rescore2("btc_top2", "fwd-2", store_dir=root, log=lambda *x: None)
    # the base rate: every eligible single and the always-block reference per second, one prepare per stretch
    seen.clear()
    _append_csv(folders / "eligible.csv", [dict(base="btc_top2", vid=v, eligible=True, **_periods_of("BTCUSDm"),
                                                port_blobs=B2.port_blobs(v)) for v in ("ST-H4", "PSX-H1")])
    _append_csv(folders / "warmup_BTCUSDm.csv", [dict(r, item="PSX-H1", port_blobs="") for r in warm
                                                 if r["item"] == "ST-H4"])
    B2.run_baserate2("btc_top2", workers=1, store_dir=root, log=lambda *x: None)
    vids = ("BASE", "ST-H4", "PSX-H1", "BLOCK")
    assert seen == [("sec", "btc_top2", vids, t0q, "baserate_btc_top2.csv"),
                    ("sec", "btc_top2", vids, ("T1-stub", "2019Q1"), "baserate_btc_top2.csv"),
                    ("sec", "btc_top2", vids, t1q[2:], "baserate_btc_top2.csv")]


def test_the_selection_pipeline_from_the_results_files_to_the_freeze(folders):
    key = "xau_v3lite"
    spec = {f: (10.0, 10.0) for f in B2.SINGLE_IDS2}                   # score 1, below the base's 4
    spec.update({"BASE": (40.0, 10.0), "ALLOW": (40.0, 10.0), "PSX-H1": (45.0, 8.0), "E200-H4": (38.0, 6.0),
                 "ADX20-H1": (60.0, 40.0), "VST-H4": (90.0, 2.0)})
    _dev_rows(key, spec)
    conf = {v: (n * (0.9 if v == "E200-H4" else 1.0), d) for v, (n, d) in spec.items()}
    _dev_rows(key, {v: conf[v] for v in ("BASE", "PSX-H1", "E200-H4")}, mode="ticks", windows=B.DEV_QUARTERS,
              seeds=B.SEEDS, path=folders / f"confirm_{key}.csv")
    _append_csv(folders / "eligible.csv", [dict(base=key, vid=v, eligible=v != "VST-H4", **_periods_of("XAUUSDm"),
                                                port_blobs=B2.port_blobs(v)) for v in B2.SINGLE_IDS2])
    _rule("XAUUSDm", None).to_csv(folders / "datarule_XAUUSDm.csv", index=False)
    # stage 2 (PREREG 3.3): E200-H4 and PSX-H1 beat the base, so their pair is chosen; no selection before it runs
    with pytest.raises(ValueError, match=r"PSX-H1&E200-H4.*pairs --base"):
        B2.choose2(keys=[key])
    _dev_rows(key, {"PSX-H1&E200-H4": (41.0, 9.0)})
    with pytest.raises(ValueError, match="have not been confirmed"):  # a candidate now, not yet confirmed
        B2.choose2(keys=[key])
    _dev_rows(key, {"PSX-H1&E200-H4": (41.0, 9.0)}, mode="ticks", windows=B.DEV_QUARTERS, seeds=B.SEEDS,
              path=folders / f"confirm_{key}.csv")
    ch = B2.choose2(keys=[key])[key]
    assert ch["pairs"] == ["PSX-H1&E200-H4"] and ch["not_chosen"] == []
    # VST-H4 has the best score but is information only; E200-H4 falls below the 90% floor once confirmed
    assert ch["candidates"] == ["E200-H4", "PSX-H1", "PSX-H1&E200-H4"]
    assert ch["finalists"] == ["PSX-H1", "PSX-H1&E200-H4"]
    sel = B2.selection_frame({key: ch})
    (folders / "AUDIT.md").write_text(hashlib.sha256(sel.to_csv(index=False).encode()).hexdigest())
    text = B2.freeze2({key: ch}).read_text()
    assert B2.read_finalists2() == {key: ["PSX-H1", "PSX-H1&E200-H4"]} and B2.frozen()
    assert "- Gold V3-lite: `PSX-H1&E200-H4`" in text and "never ranked" not in text


def test_identity_check_3_driver_on_a_six_year_synthetic_turtle(folders, monkeypatch):
    """The Turtle's identity driver on a hand-made BTC market covering every Development window: the no-op gate, the
    empty overlay and the inert overlay are the base on all 24 windows, and the Development format of the base and
    the identity filter is written and equal (the published comparison is False here: the bars are synthetic)."""
    rng = np.random.default_rng(5)
    step = 240                                                       # 360 bars a day: every UTC day a D1 bar
    n = (TM.s_of("2026-11-14") - TM.s_of("2020-12-28")) // step
    t = TM.s_of("2020-12-28") + step * np.arange(n, dtype=np.int64)
    drift = np.repeat(rng.choice([-1.0, 1.0], n * step // 86400 // 30 + 2), 30 * 360)[:n] * 2.0
    c = 30000.0 + np.cumsum(drift + rng.normal(0, 25.0, n))
    o = np.concatenate([[c[0]], c[:-1]])
    m1 = {"t": t, "o": o, "h": np.maximum(o, c) + rng.uniform(0, 20, n), "l": np.minimum(o, c) - rng.uniform(0, 20, n),
          "c": c, "spread_mean": np.full(n, 5.0), "n": np.full(n, 10.0)}
    bk = _book("BTCUSDm", m1=m1)
    run = object.__new__(B2.TurtleRunner2)
    run.book, run.m, run.sig, run._plans = bk, bk.mk, None, {}
    run.base = X.turtle(run.m, 2).plan.copy(m_l=np.ones(len(run.m), bool), m_s=np.ones(len(run.m), bool))
    monkeypatch.setattr(B2, "TurtleRunner2", lambda *a, **k: run)
    with pytest.raises(B2.IdentityError2, match="equals_published"):       # synthetic bars: not FINAL10's $3,546.56
        B2.identity_turtle2(log=lambda *x: None)
    assert not B2.identity_passed("btc_turtle")[0]
    df = pd.read_csv(folders / "identity_turtle.csv")
    assert list(df["vid"]) == ["BASE", "ALLOW"] and df["final"].nunique() == 1 and df["trades"].iloc[0] > 5
    assert (df[["gate_identical", "empty_overlay_identical", "inert_overlay_identical", "dev_accounts"]] == 24).all().all()
    assert not df["equals_published"].any()
    assert set(B.read_rows(B2.dev_paths2("btc_turtle")[0])["vid"]) == {"BASE", "ALLOW"}
    assert "inert_overlay_identical" in (folders / "BUILD.md").read_text()


def test_warmup_of_the_stacked_bases_own_filters(folders, tmp_path, monkeypatch):
    """Gold's warm-up rows hold the stacked bases' round-1 filters: SLOPE100-D1 by its 104 D1 bars (an SMA, no merge
    check), MSD-D1 by its ready date and a merge check from a later start (a second book from the data start plus the
    offset, round 1's code on it); their eligibility is never written (7.3 covers them), but exam_periods reads them."""
    monkeypatch.setattr(B2, "exam_windows2", _tiny_windows)
    monkeypatch.setattr(B2, "MERGE_OFFSETS", {"t0": (3,), "t1": (20, 3)})
    root = _write_store(tmp_path / "store", "XAUUSDm", _m1("2021-10-04", 190))
    t0 = B2._periods("t0", ["2022-02-10", "2022-03-01", "2022-03-20", "2022-04-05"], ["P1", "P2", "P3"])
    t1 = B2._periods("t1", ["2022-04-05", "2022-04-12", "2022-04-19", "2022-04-26", "2022-05-03"],
                     ["Q1", "Q2", "Q3", "Q4"])
    wins = {"t0": (t0, B.Window("t0", "T0", "T0", t0[0].start, t0[-1].end, True)),
            "t1": (t1, B.Window("t1", "T1", "T1", t1[0].start, t1[-1].end, True))}
    monkeypatch.setattr(B2, "exam_windows2", lambda s: wins)
    pd.DataFrame([dict(window=w, period=p.name, decision="kept") for w, (qs, _) in wins.items() for p in qs]).to_csv(
        folders / "datarule_XAUUSDm.csv", index=False)
    warm, el = B2.warmup("XAUUSDm", store_dir=root, log=lambda *x: None)
    w = warm.set_index(["item", "period"])
    assert {"SLOPE100-D1", "MSD-D1"} <= set(warm["item"]) and not el["vid"].isin(["SLOPE100-D1", "MSD-D1"]).any()
    # SLOPE100-D1: 104 D1 bars; the market starts 2021-10-04, so 2022-02-10 has about 129 and passes
    assert bool(w.loc[("SLOPE100-D1", "P1"), "formula"]) and w.loc[("SLOPE100-D1", "P1"), "merge"] == ""
    assert w.loc[("MSD-D1", "Q1"), "merge"].count("pass") + w.loc[("MSD-D1", "Q1"), "merge"].count("fail") == 2
    # the code each merge check ran: study 2's MSD port for MSD-D1; nothing for SLOPE100-D1 (an SMA, no merge check)
    msd = B2.blob_id(B2.REPO_ROOT / "backtesting" / "research" / "tradeiq2_ind_msd.py")[:12]
    assert set(warm.loc[warm["item"] == "MSD-D1", "port_blobs"]) == {f"msd={msd}"}
    assert set(warm.loc[warm["item"] == "SLOPE100-D1", "port_blobs"]) == {""} and B2.stale_warm(warm).empty
    ps = B2.exam_periods("xau_top2_msd", "PSX-H1", "t0", {"XAUUSDm": warm}, B2.read_datarule("XAUUSDm"))
    assert set(ps) <= {"P1", "P2", "P3"}
    assert set(el["base"]) == set(k for k, b in B2.BASES.items() if b.symbol == "XAUUSDm")


def test_the_eligible_block_compares_with_the_plans_expected_sets():
    exp, cond = B2.expected_eligible("XAUUSDm")
    assert len(exp) == 24 and cond == {"SMB-D1", "DE50-D1"}
    exp_b, cond_b = B2.expected_eligible("BTCUSDm")
    assert len(exp_b) == 25 and cond_b == {"SMB-D1"} and "DE50-D1" in exp_b
    assert not ({"VST-H1", "VST-H4", "VST-D1", "E200-D1", "PSX-D1"} & (exp | cond | exp_b | cond_b))
    rows = [dict(base="btc_top2", vid=v, eligible=v not in ("ST-H1", "VST-H1")) for v in ("ST-H1", "E200-D1", "VST-H1",
                                                                                         "SMB-D1")]
    rows += [dict(base="btc_turtle", vid="EXIT:X-ST-D1", eligible=False)]
    s = B2.eligible_summary(pd.DataFrame(rows)).set_index("base")
    assert s.loc["btc_top2", "missing_from_expected"] == "ST-H1" and s.loc["btc_top2", "beyond_expected"] == "E200-D1"
    assert s.loc["btc_top2", "conditional_eligible"] == "SMB-D1" and s.loc["btc_turtle", "exits_not_eligible"] == \
        "EXIT:X-ST-D1"
    assert "Against the plan's expected sets" in B2.eligible_table(pd.DataFrame(rows))


def test_the_verdict_reports_the_continuous_accounts_and_the_forward_comparison(folders):
    _exam_files(folders, "btc_top2", ["PSX-H4"], {("PSX-H4", "t0"): 70.0})
    sec = []
    for vid, fin in (("BASE", 2100.0), ("PSX-H4", 2300.0)):
        for name, (_, cont) in B2.exam_windows2("BTCUSDm").items():
            sec.append(dict(design="btc_top2", vid=vid, stage=cont.stage, window=cont.name, period=cont.period,
                            start=cont.start, end=cont.end, mode="sec", seed=0, final_equity=fin, net=fin - 2000,
                            max_dd_pct=10.0, trades=20, wiped=False))
    B._append(B2.exam_paths("btc_top2", folders)["sec"], sec, B2.COLUMNS2)
    fw = B.Window("forward", "forward", "forward", "2026-11-13", "2026-11-27", True)
    B._append(folders / "forward_btc_top2.csv", [
        dict(design="btc_top2", vid=v, stage="forward", window="forward", period="forward", start=fw.start, end=fw.end,
             mode="sec", seed=0, final_equity=2000 + n, net=n, max_dd_pct=2.0, trades=3, wiped=False)
        for v, n in (("BASE", -10.0), ("PSX-H4", -4.0))], B2.COLUMNS2)
    v = B2.exam_verdict2("btc_top2", ["PSX-H4"]).iloc[0]
    assert v["t0_cont_final"] == 2300.0 and v["t0_cont_base_final"] == 2100.0 and v["t1_cont_dd"] == 10.0
    years = (TM.s_of("2018-11-13") - TM.s_of("2018-04-01")) / (365.25 * 86400)
    assert math.isclose(v["t0_cont_cagr_dd"], ((2300 / 2000) ** (1 / years) - 1) * 100 / 10.0)
    assert v["forward_word"] == "passes (loses less)" and v["forward_net"] == -4.0 and v["fwd-1_word"] == ""
