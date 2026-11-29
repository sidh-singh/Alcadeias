"""
Study 4's claims (``backtesting/research/tradeiq3_claims.py``: PREREG 8, 6.11 and 4.3's fixed-trade x2 figure), on
synthetic data only. No market of the store and no Binance file is read, and the study's real rule modules are not
imported in this process (one subprocess test imports them to check the names the claims call, and runs nothing).

* Unit tests, with no market: 8.1's grading (class F with its boundaries and "consistent (within noise)", the other
  classes, the claim words), the intervals (the exact Poisson interval, Clopper-Pearson, the ratio of two counts, the
  bootstrap with the plan's seed), the registry of 8.2 (claims 1-68 with their kinds, extras and graders), and the
  claims on an in-memory evidence of synthetic trades, their figures checked against hand computations; 8.2 typed in
  part by part (class, the video's figure, the boundary, the rows, windows and costs read, graded or information);
  the halves and years against the trades of their own window and year; every bound of classes B and M on both
  sides; 3.5's rows that are not examinable (an information market's part on its own, an M part's script as not
  holding, the retry one market at a time and its errors); the e1 table; the trade sets of 3.7 and 6.11; the claim
  rows' R tables per market (7.11); the extras' rows (their claim, market and window) and CLAIMS.md.
* A stub study, with markets: synthetic markets (30-minute bars from 2018-09-01 to 2026-11-13, so that e1 fits, with
  five flagged bars planted on EURUSDm) and stub rule modules (seeded events through the plan's protocol, ``C.signal_exec``
  with F0: NOT study 4 rules) are run by the driver's own ``run``. FINALISTS.md (with the sha256 of run's files) and
  its sha256 for this study, and round 2's, are written in temporary folders so that the guard opens. The claims then
  run end to end: the refusals (before both freezes, inputs FINALISTS.md does not record or that changed, other
  code), one market at a time with the extras' protocol, the fixed-trade x2 figure against the shim's, the
  re-execution check, the flagged bars and holes, e1 on the data rule's runs, the files, CLAIMS.md and the command
  line.
* The static scan of the module and of this file.

The module exposes ``MODULES``, ``COUNTS``, ``LOADER`` and ``HOLES`` so that the command line's ``--rules`` can take it.
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import zlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_claims as CL
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_tradeiq3_static as STATIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GOLD, BTC, FX = S.GOLD, S.BTC, "EURUSDm"
FROZEN_RUN_CODE = tuple(f for f in D.RUN_CODE if not Path(f).name.startswith("tradeiq3_"))
DAY, HOUR, STEP = 86400, 3600, 1800
FROM_S, END_S = S.s_of("2018-09-01"), S.PREFREEZE_END_S
N_MAX = 250_000                                   # the length of every seeded stream (more than any timeframe's bars)
P_EVENT = {"1H": 0.012, "4H": 0.05}               # the stubs' event rate per bar
SPIKES = ("2022-06-15 10:00", "2023-03-08 14:00", "2024-09-10 09:00", "2025-04-02 13:00", "2026-02-11 11:00")
HOLE_ROWS = ((GOLD, "2022-03-01 00:00:00", "2022-03-01 06:00:00"), (BTC, "2023-05-01 00:00:00", "2023-05-01 03:00:00"))
BTC_E1_DEFICIENT = ("2019-Q3",)                   # the data rule splits BTC's e1 into two runs (3.7)
BOOT_T = 200                                      # the tests' resamples (the plan's 2,000 on the study folder)
INPUTS = ([D.GRID_FILE, D.RESULTS_FILE] + [D.trades_file(w) for w in D.RUN_WINDOWS]
          + [D.QUARTERS_FILE, D.WEEKLY_FILE, D.BH_FILE, D.INFO_FILE, D.HOLES_FILE, DATA.FILES["runs"],
             DATA.FILES["rows"]])
UNEXAMINABLE_E1 = C.video_ids(BTC, "vst")["V1H"]   # 3.5 Part 3: BTC's 1H VST on Binance volume is not examinable on e1


def quiet(*_a, **_k):
    pass


def _real(*_a, **_k):
    raise AssertionError("a test reached for real market data")


def _rules(*_a, **_k):
    raise AssertionError("a test reached for the study's rule modules (only the stubs may run here)")


def _seal(mp, s4: Path, r2: Path) -> None:
    """The guard reads tmp folders; real market data and the real rule modules cannot be reached; the code identity is
    the frozen harness, the drivers and the stubs (the seal of tests/test_tradeiq3.py)."""
    mp.setattr(S, "STUDY_DIR", s4)
    mp.setattr(S, "ROUND2_DIR", r2)
    mp.setattr(D, "port_files", lambda: [])
    mp.setattr(D, "rule_files", lambda: [])
    mp.setattr(D, "RUN_CODE", FROZEN_RUN_CODE)
    for name in ("_load_default", "binance_identity", "store_spans"):
        mp.setattr(D, name, _real)
    mp.setattr(D, "find_modules", _rules)


@pytest.fixture(autouse=True)
def sealed(tmp_path, monkeypatch):
    s4, r2 = tmp_path / "study4", tmp_path / "round2"
    s4.mkdir()
    r2.mkdir()
    _seal(monkeypatch, s4, r2)
    return s4


# ───────────────────────────── synthetic markets and stub rule modules ─────────────────────────────

def m1_bars(symbol: str) -> dict:
    """Seeded bars every 30 minutes: BTC around the clock; gold and EURUSDm in gold's week; a quiet random walk, and on
    EURUSDm five spikes whose bid high lies 3.5% above the previous close (3.7's flagged bars: 3% on the FX pairs)."""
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
    if symbol == FX:
        for ts in SPIKES:
            i = int(np.searchsorted(t, S.s_of(ts)))
            h[i] = max(h[i], 1.035 * c[i - 1])
    return {"t": t, "o": o, "h": h, "l": lo, "c": c, "spread_mean": spread * (1.0 + 0.3 * rng.random(n)),
            "n": rng.integers(5, 60, n).astype(np.float64)}


_RAW: dict = {}
_MARKETS: dict = {}


def LOADER(symbol: str, end=None) -> S.TMarket3:              # noqa: N802 - the driver's loader(symbol, end)
    """The synthetic market of ``symbol`` cut at ``end`` (at most 2026-11-13), a ``TMarket3``."""
    end_s = END_S if end is None else min(int(S.s_of(end)), END_S)
    if (symbol, end_s) not in _MARKETS:
        if symbol not in _RAW:
            _RAW[symbol] = m1_bars(symbol)
        r = _RAW[symbol]
        keep = r["t"] + 60 <= end_s
        _MARKETS[(symbol, end_s)] = S.TMarket3(symbol, {k: v[keep] for k, v in r.items()}, end_s)
    return _MARKETS[(symbol, end_s)]


HOLES = None                                    # the command line's --rules: the holes come from holes.csv


def _stream(key: str, n: int) -> np.ndarray:
    """A seeded draw per bar position from a stream of fixed length (the first n are the same for any n: causal)."""
    if n > N_MAX:
        raise ValueError(f"{n} bars: more than the stub's stream")
    return np.random.default_rng(int(hashlib.sha256(key.encode()).hexdigest()[:12], 16)).random(N_MAX)[:n]


def build(v, ctx):
    """A stub row's Exec: seeded events through the plan's protocol with the row's side, exit and stop, and F0 (the
    stub markets have no 1D bars for D50)."""
    u = _stream(v.id, len(ctx.bars(v.tf)))
    p, q = v.params, P_EVENT[v.tf]
    return C.signal_exec(ctx, v.tf, u < q / 2, (u >= q / 2) & (u < q), side=p["side"], filt="F0", exit=p["exit"],
                         stop=p["stop"], label=v.id)


def stub_rows(symbol: str, key: str):
    """The video's rows of a script (V, K, V1H, VLO on gold and BTC; V and K on EURUSDm), but PMAX's K7: it reads the
    1D EMA(50) (D50), which the driver warms for every row, and a day of 30-minute bars has fewer than 360 bars, so the
    stub markets have no 1D bars (2.2). Claim 47 is then not computed on the stub study; the unit tests grade it."""
    if symbol == FX:
        return [v for v in C.claim_rows(FX, key) if v.params["filter"] != "D50"]
    if symbol not in S.SYMBOLS:
        return []
    out = []
    for which in ("V", "K", "V1H", "VLO"):
        r = C.parse_id(C.video_ids(symbol, key)[which])
        if r.filter != "D50":
            out.append(C.variant(symbol, r.tf, key, r.rule, r.side, r.filter, r.exit, r.stop))
    return out


CALLS: list = []                                # the stub extras' calls: (extra, symbols, windows, context, end)


def stub_claim12(ev):
    """A stub of the ST module's claim-12 extra: V(ST) executed through the shim on each window of the evidence."""
    out = []
    for s in ev.symbols:
        ctx = ev.context(s)
        CALLS.append(("claim12", tuple(ev.symbols), tuple(ev.windows), type(ctx).__name__, int(ctx.mk.end_s)))
        v = [x for x in stub_rows(s, "st") if x.id == C.video_ids(s, "st")["V"]][0]
        for w in ev.windows:
            a, z = ev.span(w, s)
            tr = S.run_exec3(ctx.mk, build(v, ctx), a, z, 1.0).trades
            out.append({"claim": 12, "part": "a stub episode", "symbol": s, "window": w, "rows": v.id,
                        "test": "stub", "class": "E", "holds": bool(len(tr)),
                        "verdict": "holds" if len(tr) else "does not hold", "note": f"{len(tr)} trades",
                        "start": str(tr.entry_time.min()) if len(tr) else "",
                        "end": str(tr.exit_time.max()) if len(tr) else "", "trades": int(len(tr))})
    return out


def stub_claim58(ev):
    """A stub of the VST module's claim-58 extra: it reads BTC's market whatever ``ev.symbols`` says."""
    ctx = ev.context(BTC)
    CALLS.append(("claim58", tuple(ev.symbols), tuple(ev.windows), type(ctx).__name__, int(ctx.mk.end_s)))
    out = []
    for w in ev.windows:
        a, z = ev.span(w, BTC)
        out.append({"claim": 58, "part": "flips", "symbol": BTC, "window": w, "rows": "stub", "test": "stub",
                    "class": "F", "holds": True, "verdict": "holds", "note": "stub", "start": a, "end": z,
                    "ours": 250.0, "video": 246.0, "information": False})
        out.append({"claim": 58, "part": "flips (tick volume)", "symbol": BTC, "window": w, "rows": "stub",
                    "test": "stub", "class": "F", "holds": False, "verdict": "does not hold", "note": "stub",
                    "start": a, "end": z, "information": True})
    return out


def stub_claim33_pairs(symbol: str):
    """A stub of the RMI module's pairs: K(RMI) (ADX20) against V(RMI) standing in for the O50 row."""
    if symbol not in S.SYMBOLS:
        return []
    ids = C.video_ids(symbol, "rmi")
    return [("4H", ids["K"], ids["V"], "D")]


def stub_claim33_part(symbol, window, tf, role, adx_id, o50_id, pf_adx, pf_o50, n_adx, n_o50, start, end):
    holds = None if (math.isnan(pf_adx) or math.isnan(pf_o50)) else bool(pf_adx > pf_o50)
    return {"claim": 33, "part": f"PF(ADX20) > PF(O50) on {tf}", "symbol": symbol, "window": window,
            "rows": f"{adx_id} against {o50_id}", "test": "stub", "class": "D", "holds": holds,
            "verdict": "holds" if holds else "does not hold", "note": f"n {n_adx} / {n_o50}", "start": str(start),
            "end": str(end), "information": role != "D" or window != "cw", "pf_adx20": pf_adx, "pf_o50": pf_o50}


def stub_claim66_pairs(symbol: str):
    if symbol not in S.SYMBOLS:
        return []
    return [("a", C.video_ids(symbol, "pmax")["V"], C.video_ids(symbol, "st")["V"]),
            ("b", C.video_ids(symbol, "pmax")["V"], C.video_ids(symbol, "st")["K"])]


def stub_claim66_grade(symbol, window, pf, start="", end=""):
    out = []
    for part, (a, b) in (("a", stub_claim66_pairs(symbol)[0][1:]), ("b", stub_claim66_pairs(symbol)[1][1:])):
        held = bool(pf[a] <= pf[b]) if part == "a" else bool(pf[b] > pf[a])
        out.append({"claim": 66, "part": f"({part}) stub", "symbol": symbol, "window": window, "rows": f"{a}; {b}",
                    "test": "stub", "class": "M", "holds": held, "verdict": "holds" if held else "does not hold",
                    "note": "stub", "start": str(start), "end": str(end), "information": window != "cw",
                    "pairs": 1})
    return out


def _module(key: str) -> SimpleNamespace:
    ns = {"variants": lambda symbol: stub_rows(symbol, key), "build": build,
          "describe": lambda v: f"STUB {v.id} (seeded events; not a rule)", "__file__": __file__}
    if key == "st":
        ns["claim12"] = stub_claim12
    if key == "vst":
        ns["claim58"] = stub_claim58
    if key == "rmi":
        ns.update(claim33_pairs=stub_claim33_pairs, claim33_part=stub_claim33_part)
    return SimpleNamespace(**ns)


MODULES = {k: _module(k) for k in CL.SEVEN}
MODULES["combo"] = SimpleNamespace(variants=lambda symbol: [], build=build, describe=lambda v: "STUB",
                                   __file__=__file__, claim66_pairs=stub_claim66_pairs,
                                   claim66_grade=stub_claim66_grade)
TABLE = tuple((k, C.FAMILY_OF[k], "VST information" if k == "vst" else "eligible", 3 if k == "pmax" else 4,
               3 if k == "pmax" else 4, "stub") for k in CL.SEVEN)
CLAIM_TABLE = tuple((k, C.FAMILY_OF[k], "claim-market information", 1 if k == "pmax" else 2, "stub") for k in CL.SEVEN)
N_ROWS = 2 * 27 + 13                            # gold and BTC 27 rows each, EURUSDm 13
COUNTS = D.counts_of(TABLE, CLAIM_TABLE, claim_symbols=(FX,))


# ───────────────────────────── the stub study: run's files, then the freezes ─────────────────────────────

def write_holes(d: Path) -> None:
    rows = [{"symbol": s, "start": a, "end": z, "start_s": S.s_of(a), "end_s": S.s_of(z),
             "seconds": S.s_of(z) - S.s_of(a)} for s, a, z in HOLE_ROWS]
    pd.DataFrame(rows).to_csv(d / D.HOLES_FILE, index=False)


def write_runs(d: Path, symbols=(GOLD, BTC, FX)) -> None:
    """data_runs.csv (tradeiq3_data's layout): e1 of every stub market with an e1, as DATA.md part 1 writes it; BTC's
    split by a deficient quarter (3.7), gold's and EURUSDm's one run."""
    rows = []
    for s in symbols:
        a, z = S.window_span3("e1", s)
        deficient = BTC_E1_DEFICIENT if s == BTC else ()
        runs = S.kept_runs3(a, z, deficient)
        nq = len(S.window_quarters3(a, z))
        rows += [{"symbol": s, "window": "e1", "run": i, "start": ra, "end": rz, "start_s": S.s_of(ra),
                  "end_s": S.s_of(rz), "first_m1": "", "window_start": a, "window_end": z, "quarters": nq,
                  "quarters_kept": nq - len(deficient), "examinable_data": True, "rule": "the data rule (3.7)"}
                 for i, (ra, rz) in enumerate(runs, 1)]
    pd.DataFrame(rows).to_csv(d / DATA.FILES["runs"], index=False)


def write_rows(d: Path, grid: pd.DataFrame) -> None:
    """data_rows.csv (tradeiq3_data's layout): every row examinable on cw, its halves and e1, but BTC's V1H(VST) on
    e1, "not examinable (data)" (3.5 Part 3)."""
    rows = []
    for r in grid.itertuples(index=False):
        for w in ("cw", "cw-a", "cw-b", "e1"):
            bad = r.vid == UNEXAMINABLE_E1 and w == "e1"
            rows.append({"symbol": r.symbol, "vid": r.vid, "module": r.module, "family": r.family, "script": r.script,
                         "status": r.status, "matched_id": r.matched, "window": w, "examinable": not bad,
                         "reason": "data" if bad else "", "word": "not examinable (data)" if bad else "",
                         "detail": ""})
    pd.DataFrame(rows).to_csv(d / DATA.FILES["rows"], index=False)


def freeze(d: Path, r2: Path, names=None) -> None:
    """FINALISTS.md (a ```text block of 'sha256 <file> <hash>' lines: tradeiq3_select's grammar) and its sha256 in
    ``d``; round 2's FINALISTS.md and sha256 in ``r2``."""
    names = [n for n in INPUTS if (d / n).exists()] if names is None else names
    text = ("# FINALISTS.md (a stub for the claims' tests)\n\n```text\n"
            + "\n".join(f"sha256 {n} {CL._sha256(d / n)}" for n in names) + "\n```\n")
    (d / "FINALISTS.md").write_text(text, encoding="utf-8")
    (d / "FINALISTS.md.sha256").write_text(f"{hashlib.sha256(text.encode()).hexdigest()}  FINALISTS.md\n")
    r2.mkdir(parents=True, exist_ok=True)
    body = "round 2's FINALISTS.md (a stub)\n"
    (r2 / "FINALISTS.md").write_text(body, encoding="utf-8")
    (r2 / "FINALISTS.md.sha256").write_text(f"{hashlib.sha256(body.encode()).hexdigest()}  FINALISTS.md\n")


@pytest.fixture(scope="module")
def reference(tmp_path_factory):
    """One run of the stubs by the driver's own ``run`` (2 workers), with holes.csv and data_runs.csv written first."""
    base = tmp_path_factory.mktemp("claims_reference")
    (base / "study4").mkdir()
    (base / "round2").mkdir()
    run_dir = base / "run"
    run_dir.mkdir()
    write_holes(run_dir)
    write_runs(run_dir)
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, base / "study4", base / "round2")
        stats = D.run(run_dir, MODULES, COUNTS, workers=2, loader=LOADER, log=quiet)
    assert stats["missing"] == [] and stats["done"] == N_ROWS
    write_rows(run_dir, D.read_grid(run_dir))
    return SimpleNamespace(dir=run_dir)


def frozen_copy(reference, d: Path, r2: Path, mp) -> Path:
    """The reference run copied to ``d`` (without its parts), frozen with round 2, and the guard pointed at both."""
    shutil.copytree(reference.dir, d, ignore=shutil.ignore_patterns(D.PARTS))
    freeze(d, r2)
    mp.setattr(S, "STUDY_DIR", d)
    mp.setattr(S, "ROUND2_DIR", r2)
    return d


@pytest.fixture(scope="module")
def claimed(reference, tmp_path_factory):
    """The claims of the stub study, run once (cw and e1, partial: the stubs have no other extra)."""
    base = tmp_path_factory.mktemp("claims_run")
    CALLS.clear()
    with pytest.MonkeyPatch.context() as mp:
        _seal(mp, base / "unused4", base / "unused2")
        d = frozen_copy(reference, base / "study", base / "round2", mp)
        out = CL.claims(d, MODULES, COUNTS, partial=True, loader=LOADER, boot=BOOT_T, draws=5, log=quiet)
    return SimpleNamespace(dir=d, out=out, calls=list(CALLS))


# ───────────────────────────── 8.1: the intervals ─────────────────────────────

def test_the_exact_poisson_and_clopper_pearson_intervals():
    """8.1's exact Poisson 95% interval of a count (Garwood) and the binomial share interval, against their known
    values; the ratio of two counts is Clopper-Pearson of k1 / (k1 + k2) turned into k1 / k2."""
    for k, (lo, hi) in {0: (0.0, 3.688879), 1: (0.025318, 5.571643), 5: (1.623486, 11.668332),
                        10: (4.795389, 18.390356), 100: (81.363, 121.627)}.items():
        got = CL.poisson_interval(k)
        assert got[0] == pytest.approx(lo, abs=2e-3) and got[1] == pytest.approx(hi, abs=2e-3), k
    assert CL.share_interval(3, 10) == pytest.approx((0.066739, 0.652453), abs=1e-5)
    assert CL.share_interval(0, 10)[0] == 0.0 and CL.share_interval(10, 10)[1] == 1.0
    lo, hi = CL.share_interval(10, 30)
    assert CL.count_ratio_interval(10, 20) == pytest.approx((lo / (1 - lo), hi / (1 - hi)))
    assert all(math.isnan(x) for x in CL.count_ratio_interval(0, 0))
    with pytest.raises(ValueError):
        CL.poisson_interval(-1)
    scipy_stats = pytest.importorskip("scipy.stats")
    for k in (3, 37, 400):
        lo, hi = CL.poisson_interval(k)
        assert lo == pytest.approx(scipy_stats.chi2.ppf(0.025, 2 * k) / 2, rel=1e-6)
        assert hi == pytest.approx(scipy_stats.chi2.ppf(0.975, 2 * k + 2) / 2, rel=1e-6)
    for x, n in ((4, 17), (30, 61)):
        lo, hi = CL.share_interval(x, n)
        assert lo == pytest.approx(scipy_stats.beta.ppf(0.025, x, n - x + 1), rel=1e-6)
        assert hi == pytest.approx(scipy_stats.beta.ppf(0.975, x + 1, n - x), rel=1e-6)


def test_the_bootstrap_draws_with_the_plans_seed_and_keeps_infinite_figures_in_order():
    """8.1: each row's trades resampled 2,000 times with numpy.random.default_rng([20261129, crc32(row id),
    crc32(window)]); the percentiles keep an infinite PF in order (numpy's own rule gives NaN there)."""
    vid = "XAUUSDm|4H|ST|ST|LS|F0|X0|S2"
    assert CL.boot_seed(vid, "cw") == [20261129, zlib.crc32(vid.encode("utf-8")), zlib.crc32(b"cw")]
    want = np.random.default_rng([20261129, zlib.crc32(vid.encode()), zlib.crc32(b"cw")]).integers(0, 7, (2000, 7))
    assert np.array_equal(CL.boot_index(vid, "cw", 7), want)
    assert not np.array_equal(CL.boot_index(vid, "cw-a", 7), want)
    assert CL.boot_index(vid, "cw", 0).shape == (2000, 0)
    assert CL.percentiles([1.0, 2.0, math.inf]) == (pytest.approx(1.05), math.inf)
    assert CL.percentiles([math.inf, math.inf]) == (math.inf, math.inf)
    assert CL.percentiles([math.nan, 3.0]) == (3.0, 3.0)
    assert all(math.isnan(x) for x in CL.percentiles([math.nan]))
    x = np.random.default_rng(5).normal(size=501)
    assert CL.percentiles(x) == pytest.approx(tuple(np.percentile(x, [2.5, 97.5])))


# ───────────────────────────── 8.1: the classes and the words ─────────────────────────────

def test_class_f_its_boundaries_and_consistent_within_noise():
    """8.1 class F: within 25% and on the same side of the boundary (1 for a PF, 0 for an amount of R, 0.5 for a
    share stated as more or less than half); a part that misses but whose interval holds the video's figure is
    "consistent (within noise)"."""
    g = CL.f_grade
    assert g(1.20, 1.17, 1.0, 1.4, 1.0) == (True, CL.HOLDS)
    assert g(1.02, 0.98, 0.9, 1.1, 1.0) == (False, CL.CONSISTENT)          # within 25%, the wrong side of 1
    assert g(1.02, 0.98, 1.01, 1.1, 1.0) == (False, CL.NOT_HOLD)
    assert g(0.96, 0.98, 0.5, 1.1, 1.0) == (True, CL.HOLDS)
    assert g(0.51, 0.55, 0.3, 0.7, 0.5) == (True, CL.HOLDS)                # claim 7: more than half
    assert g(0.48, 0.55, 0.3, 0.7, 0.5)[1] == CL.CONSISTENT
    assert g(0.125, 0.1, 0.0, 0.3, 0.0) == (True, CL.HOLDS)
    assert g(0.126, 0.1, 0.11, 0.3, 0.0) == (False, CL.NOT_HOLD)           # 26% off, the interval misses 0.1
    assert g(-0.02, 0.1, -0.3, 0.2, 0.0) == (False, CL.CONSISTENT)
    assert g(math.inf, 1.17, 1.0, math.inf, 1.0) == (False, CL.CONSISTENT)
    assert g(math.nan, 1.17, math.nan, math.nan, 1.0) == (None, CL.CANNOT)
    assert g(0.31, 0.30, math.nan, math.nan, None) == (True, CL.HOLDS)    # no interval: holds or does not hold
    with pytest.raises(ValueError):
        g(1.0, 1.0, 0.0, 2.0, 1.0)                                         # a figure on its own boundary
    assert CL.BOUNDARY == {"pf": 1.0, "ratio": 1.0, "r": 0.0, "half": 0.5, "none": None}


def test_the_claim_word_over_its_parts():
    """8.1: holds; holds or is consistent (within noise); does not hold; holds in part; cannot be tested here."""
    w = CL.claim_word
    assert w([CL.HOLDS, CL.HOLDS, f"{CL.CANNOT} (x)"]) == CL.HOLDS
    assert w([CL.HOLDS, CL.CONSISTENT]) == CL.HOLDS_OR_CONSISTENT
    assert w([CL.NOT_HOLD, f"{CL.CANNOT} (x)"]) == CL.NOT_HOLD
    assert w([CL.HOLDS, CL.NOT_HOLD]) == CL.IN_PART
    assert w([CL.CONSISTENT, CL.NOT_HOLD]) == CL.IN_PART
    assert w([f"{CL.CANNOT} (y)"]) == CL.CANNOT
    assert w([CL.HOLDS, CL.NOT_COMPUTED]) == CL.NOT_COMPUTED


def test_the_z_tests_the_order_and_the_overlap():
    """8.1 class Z (flat or negative, flat; pro-rated), O (Spearman above 0) and claim 21's overlap."""
    assert CL._flat_or_negative(1.0, 10.0, 1.0) and not CL._flat_or_negative(2.6, 10.0, 1.0)
    assert CL._flat_or_negative(0.0, -3.0, 1.0) and not CL._flat_or_negative(0.01, -3.0, 1.0)
    assert CL._flat(-2.4, 10.0, 1.0) and not CL._flat(-2.6, 10.0, 1.0) and CL._flat(1.2, -5.0, 1.0)
    assert CL.spearman([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert CL.spearman([3, 2, 1], [10, 20, 30]) == pytest.approx(-1.0)
    assert math.isnan(CL.spearman([1, 1, 1], [1, 2, 3]))
    assert CL.overlaps(0, 10, 5, 20)                                      # 5 of the shorter 10
    assert not CL.overlaps(0, 10, 6, 30)                                  # 4 of 10
    assert not CL.overlaps(0, 10, 10, 20)                                 # touching only
    assert CL.overlaps(0, 100, 40, 41)                                    # the shorter lies inside


# ───────────────────────────── 8.2: the registry ─────────────────────────────

def test_the_registry_is_8_2_claim_by_claim():
    """Every claim of 8.2 (1-68) is registered once with its text, rows, test, markets and grader: the extras of the
    rule modules (claims 12, 26, 27, 42, 48, 49, 55, 56, 57, 58), the pure graders (33, 66), the claims that cannot be
    tested (35, 65: BNB) and every other on run's results and trades."""
    assert sorted(CL.CLAIMS) == list(range(1, 69))
    kinds = {k: sorted(n for n, c in CL.CLAIMS.items() if c.kind == k) for k in ("extra", "grader", "none")}
    assert kinds == {"extra": [12, 26, 27, 42, 48, 49, 55, 56, 57, 58], "grader": [33, 66], "none": [35, 65]}
    assert {x[2] for x in CL.EXTRAS.values()} == set(kinds["extra"])
    assert {n: CL.EXTRAS[n][0] for n in CL.EXTRAS} == {
        "claim12": "st", "claim26": "ppst", "claim27": "ppst", "claim42": "ps", "claim48": "pmax", "claim49": "pmax",
        "claim55": "smb", "claim56": "smb", "claim57": "smb", "claim58": "vst"}
    assert CL.EXTRAS["claim57"][3] == (BTC,) and CL.EXTRAS["claim58"][3] == (BTC,)
    assert CL.EXTRAS["claim42"][3] == (GOLD,) and CL.EXTRAS["claim49"][3] == ("USDJPYm",)
    assert "USDJPYm" in CL.EXTRAS["claim12"][3]
    assert {g[2] for g in CL.GRADERS.values()} == {33, 66}
    for n, c in CL.CLAIMS.items():
        assert c.text and c.test and c.markets, n
    assert CL.CLAIMS[18].markets == "info" and CL.CLAIMS[62].markets == "G (BTC: information)"
    assert (CL.F_TOL, CL.LEVEL, CL.BOOT, CL.BOOT_SEED) == (0.25, 0.95, 2000, 20261129)
    assert (CL.VIDEO_MARKET_YEARS, CL.WEEK_DAYS, CL.MONTH_DAYS) == (64.15, 7.0, 30.4375)
    assert (CL.PF_NOTHING, CL.PF_JUST_ABOVE, CL.SAME_HALVES, CL.Z_SHARE) == ((0.9, 1.1), (1.0, 1.1), 1.25, 0.25)
    assert CL.CLAIM13_ORDER == {"ppst": 2.2, "rmi": 2.5, "ps": 2.7, "pmax": 3.4, "smb": 4.4, "vst": 12.9}
    cw = S.window_span3("cw", GOLD)
    assert (S.s_of(cw[1]) - S.s_of(cw[0])) / DAY == 2130                       # 8.1: cw has 2,130 days
    assert len(CL.claim67_pairs(GOLD)) == 32


# ───────────────────────────── an in-memory evidence of synthetic trades ─────────────────────────────

WINDOW_YEARS = {w: (S.s_of(S.window_span3(w, GOLD)[1]) - S.s_of(S.window_span3(w, GOLD)[0])) / DAY / S.YEAR_DAYS
                for w in CL.CW_WINDOWS + ("e1",)}


def default_spec(vid: str, n: int = 80, window: str = "cw") -> dict:
    """A row's synthetic trades: seeded R (30% winners of 0.5R to 4R, losers of -0.4R to -1.1R), alternating sides,
    holdings of 4 to 96 hours, entries evenly spaced over the window."""
    rng = np.random.default_rng(zlib.crc32(vid.encode()))
    win = rng.random(n) < 0.3
    R = np.where(win, rng.uniform(0.5, 4.0, n), -rng.uniform(0.4, 1.1, n))
    a, z = (S.s_of(x) for x in S.window_span3(window, vid.split("|")[0]))
    entries = np.linspace(a + 3 * DAY, z - 8 * DAY, n).astype(np.int64)
    return {"R": R, "side": np.where(np.arange(n) % 2 == 0, 1, -1), "hold": rng.uniform(4.0, 96.0, n),
            "entries": entries}


def trades_frame(vid: str, window: str, cost: float, spec: dict, shift: float = 0.05) -> pd.DataFrame:
    """The trades of ``spec`` that lie inside ``window`` (run's trade columns); at x2.0 each R is ``shift`` lower."""
    R = np.asarray(spec["R"], np.float64) - (shift if cost == 2.0 else 0.0)
    entry = np.asarray(spec["entries"], np.int64)
    hold = np.asarray(spec["hold"], np.float64)
    exit_ = entry + (hold * HOUR).astype(np.int64)
    a, z = (S.s_of(x) for x in S.window_span3(window, vid.split("|")[0]))
    keep = (entry >= a) & (exit_ < z)
    n = int(keep.sum())
    reason = spec.get("reason", "signal")
    return pd.DataFrame({
        "vid": vid, "window": window, "cost": cost,
        "entry_time": pd.to_datetime(entry[keep], unit="s", utc=True),
        "exit_time": pd.to_datetime(exit_[keep], unit="s", utc=True),
        "side": np.asarray(spec["side"])[keep], "entry": 100.0, "exit": 100.0,
        "reason": reason if isinstance(reason, str) else np.asarray(reason)[keep], "pnl": 10.0 * R[keep],
        "slippage": 0.0, "hold_h": hold[keep], "risk": 0.1, "r": R[keep], "tag": np.arange(n), "bar": np.arange(n),
        "lane": 0, "reasons": "", "risk14": 0.1, "r14": R[keep] * spec.get("r14_scale", 1.0)})


def all_vids(symbols, numbers=None):
    nums = sorted(CL.CLAIMS) if numbers is None else numbers
    return {s: CL.claim_vids(s, UNIT_MODULES, nums) for s in symbols}


UNIT_MODULES = {"rmi": SimpleNamespace(claim33_pairs=stub_claim33_pairs, claim33_part=stub_claim33_part),
                "combo": SimpleNamespace(claim66_pairs=stub_claim66_pairs, claim66_grade=stub_claim66_grade)}


def make_ev(overrides=None, symbols=(GOLD, BTC) + S.CLAIM_SYMBOLS, window="cw", modules=None, shift=0.05,
            fixed_shift=0.03, tmp=Path("."), spec_fn=None) -> CL.Evidence3:
    """An Evidence3 of synthetic trades for every claim row of ``symbols`` (``overrides``: {vid: spec}; the others
    ``spec_fn(vid, window)``, default ``default_spec``), its results rows made from the trades (``years``, ``trades``,
    ``r_total``, ``x2_same_x2`` 0.9, no flagged or hole trade), and the fixed-trade x2 copies of the video's rows
    (each R ``fixed_shift`` lower)."""
    overrides = overrides or {}
    spec_fn = spec_fn or (lambda vid, window: default_spec(vid, window=window))
    windows = (window,) + (CL.HALVES if window == "cw" else ())
    res, trs = [], []
    fixed = {}
    for s, vids in all_vids(symbols).items():
        for vid in vids:
            spec = overrides.get(vid) or spec_fn(vid, window)
            for w in windows:
                row = {"vid": vid, "symbol": s, "window": w, "years": WINDOW_YEARS[w], "x2_same_x2": 0.9}
                for cost in (1.0, 2.0):
                    tr = trades_frame(vid, w, cost, spec, shift)
                    trs.append(tr)
                    sfx = S.suffix(cost)
                    row.update({"trades" + sfx: len(tr), "r_total" + sfx: float(tr.r.sum()),
                                "flagged_trades" + sfx: 0, "hole_trades" + sfx: math.nan})
                res.append(row)
            if vid in {CL.vid_of(s, k) for k in CL.SEVEN}:
                fixed[(vid, window)] = trades_frame(vid, window, 1.0, spec).assign(
                    r=lambda f: f.r - fixed_shift, pnl=lambda f: f.r * 10.0)
    ev = CL.Evidence3(tmp, pd.DataFrame(res), pd.concat(trs, ignore_index=True), pd.DataFrame(),
                      dict(UNIT_MODULES if modules is None else modules), window, boot=BOOT_T)
    ev.fixed.update(fixed)
    return ev


def rich_spec(vid: str, window: str = "cw", n: int = 90) -> dict:
    """A row's trades with R per trade, total R and R(longs) above 0 at x1.0 and at x2.0, so that every F part of 8.2
    can be computed: 2 winners of about 2R in every 5 trades (scaled by 1 to 1.5 per row, so that rows differ),
    losers of about -0.7R, alternating sides, holdings of 30 hours, entries evenly spaced over the window."""
    i = np.arange(n)
    scale = 1.0 + (zlib.crc32(vid.encode()) % 997) / 2000.0
    R = np.where(i % 5 < 2, (2.0 + 0.01 * (i % 7)) * scale, -0.7 - 0.01 * (i % 3))
    a, z = (S.s_of(x) for x in S.window_span3(window, vid.split("|")[0]))
    return {"R": R, "side": np.where(i % 2 == 0, 1, -1), "hold": np.full(n, 30.0),
            "entries": np.linspace(a + 3 * DAY, z - 8 * DAY, n).astype(np.int64)}


def spec_r(vid: str, R, window: str = "cw", hold: float = 30.0, entries=None) -> dict:
    """A row's trades with exactly the R values ``R`` (alternating sides, the first long; ``hold`` hours each; entries
    evenly spaced over the window unless given), for the edge tests."""
    R = np.asarray(R, np.float64)
    n = len(R)
    a, z = (S.s_of(x) for x in S.window_span3(window, vid.split("|")[0]))
    ent = np.linspace(a + 3 * DAY, z - 8 * DAY, n).astype(np.int64) if entries is None else np.asarray(entries,
                                                                                                         np.int64)
    return {"R": R, "side": np.where(np.arange(n) % 2 == 0, 1, -1), "hold": np.full(n, float(hold)), "entries": ent}


def set_years(ev: CL.Evidence3, vid: str, years: float, window: str = "cw") -> None:
    """The results row's years of ``vid`` on ``window`` set to ``years`` (the claims divide by the results' years)."""
    ev.res.loc[(ev.res.vid == vid) & (ev.res.window == window), "years"] = years
    ev._index()
    ev._samples = {}


def parts_of(parts: pd.DataFrame, n: int, symbol: str = None, part: str = None) -> pd.DataFrame:
    g = parts[parts.claim == n]
    if symbol is not None:
        g = g[g.symbol == symbol]
    if part is not None:
        g = g[g.part == part]
    return g


def one(parts: pd.DataFrame, n: int, symbol: str, part: str) -> dict:
    g = parts_of(parts, n, symbol, part)
    assert len(g) == 1, (n, symbol, part, list(parts_of(parts, n, symbol).part))
    return g.iloc[0].to_dict()


def video_st_gold() -> dict:
    """V(ST) on gold at the video's own figures: 100 trades, 30 winners of 2R and 70 losers of -5/7 R (R per trade
    0.1, 30% winners, PF 1.2, mean winner 2R), exits spread over cw, 2025's trades summing to about 0."""
    n = 100
    R = np.where(np.arange(n) % 10 < 3, 2.0, -5.0 / 7.0)
    a, z = (S.s_of(x) for x in S.window_span3("cw", GOLD))
    return {"R": R, "side": np.where(np.arange(n) % 2 == 0, 1, -1), "hold": np.full(n, 30.0),
            "entries": np.linspace(a + 3 * DAY, z - 8 * DAY, n).astype(np.int64)}


def test_the_figures_and_words_of_claims_1_to_3_on_the_videos_own_figures():
    """Claims 1-3 on gold's V(ST) at the video's own figures: R per trade 0.1, 30% winners and PF 1.2 hold; R per year
    (10R over 5.83 years) misses the video's 5R, and its interval is the bootstrap of 8.1 with the plan's seed."""
    v = CL.vid_of(GOLD, "st")
    ev = make_ev({v: video_st_gold()})
    parts, words, errors = CL.claims_table(ev, [1, 2, 3], partial=True)
    p1 = one(parts, 1, GOLD, "R per trade")
    assert p1["ours"] == pytest.approx(0.1) and p1["verdict"] == CL.HOLDS and p1["class"] == "F"
    assert one(parts, 2, GOLD, "win rate")["ours"] == pytest.approx(0.30)
    pf = one(parts, 3, GOLD, "PF")
    assert pf["ours"] == pytest.approx(1.2) and pf["verdict"] == CL.HOLDS
    ry = one(parts, 3, GOLD, "R per year")
    years = WINDOW_YEARS["cw"]
    assert ry["ours"] == pytest.approx(10.0 / years)
    R = video_st_gold()["R"]
    idx = np.random.default_rng([20261129, zlib.crc32(v.encode()), zlib.crc32(b"cw")]).integers(0, 100, (BOOT_T, 100))
    lo, hi = np.percentile(R[idx].sum(axis=1) / years, [2.5, 97.5])
    assert (ry["lo"], ry["hi"]) == (pytest.approx(lo), pytest.approx(hi))
    assert ry["verdict"] == (CL.CONSISTENT if lo <= 5.0 <= hi else CL.NOT_HOLD)
    w = words[(words.claim == 3) & (words.symbol == GOLD)].iloc[0]
    assert w.word == CL.claim_word([pf["verdict"], ry["verdict"]])
    assert not errors and set(parts.symbol) == {GOLD, BTC}                 # G, B; no claim market for claims 1-3


def test_a_ratio_to_st_needs_st_above_zero_and_its_direction_stays_testable():
    """8.1: a ratio whose denominator is not above 0 cannot be tested; claim 13's direction parts (D) and the order (O)
    stay testable (8.1's "Where a direction survives")."""
    st = CL.vid_of(BTC, "st")
    spec = default_spec(st)
    spec["R"] = -np.abs(spec["R"]) * 0.2
    ev = make_ev({st: spec, CL.vid_of(GOLD, "st"): video_st_gold()})
    parts, _w, _e = CL.claims_table(ev, [10, 13], partial=True)
    ratios = parts_of(parts, 13, BTC)[parts_of(parts, 13, BTC).part.str.contains("/ R per trade")]
    assert len(ratios) == 6 and all(v.startswith(f"{CL.CANNOT} ({CL.DENOMINATOR}") for v in ratios.verdict)
    dirs = parts_of(parts, 13, BTC)[parts_of(parts, 13, BTC).part.str.contains("> R per trade")]
    assert len(dirs) == 6 and set(dirs.verdict) <= {CL.HOLDS, CL.NOT_HOLD}
    order = one(parts, 13, BTC, "the order")
    assert order["class"] == "O" and order["verdict"] in (CL.HOLDS, CL.NOT_HOLD)
    assert one(parts, 10, BTC, "R per trade(K) / R per trade(V)")["verdict"].startswith(CL.CANNOT)
    assert parts_of(parts, 13, GOLD)[parts_of(parts, 13, GOLD).part.str.contains("/ R per trade")].verdict.map(
        lambda x: not x.startswith(CL.CANNOT)).all()


def test_the_x2_parts_show_the_fixed_trade_figure_and_x2_same_beside_the_x2_run():
    """4.3: where x2.0 is named, the verdict uses the x2.0 run; the fixed-trade x2 figure (here each R 0.03 lower)
    and x2_same are shown beside it (claims 7, 14, 16, 23, 28, 36, 37, 43, 50)."""
    v = CL.vid_of(GOLD, "st")
    ev = make_ev({v: video_st_gold()})
    parts, _w, _e = CL.claims_table(ev, [7, 14, 16, 23, 28, 36, 37, 43, 50], partial=True)
    p = one(parts, 7, GOLD, "R per year at x2.0")
    years = WINDOW_YEARS["cw"]
    R = video_st_gold()["R"]
    assert p["ours"] == pytest.approx((R - 0.05).sum() / years)
    assert p["fixed_x2"] == pytest.approx((R - 0.03).sum() / years)
    assert p["x2_same"] == "ST 0.900"
    share = one(parts, 7, GOLD, "the share of R that doubling the costs removes")
    assert share["ours"] == pytest.approx(1 - (R - 0.05).sum() / R.sum())
    assert share["fixed_x2"] == pytest.approx(1 - (R - 0.03).sum() / R.sum())
    for n in (23, 28, 36, 43, 50):
        q = one(parts, n, GOLD, "R per year at x2.0")
        assert not math.isnan(q["fixed_x2"]) and q["x2_same"].endswith("0.900")
    m = one(parts, 14, GOLD, "the median ratio of R per year at x2.0 > 2")
    assert m["class"] == "B" and len(m["x2_same"].split(";")) == 7
    assert "fixed-trade x2 copies" in one(parts, 16, GOLD, "R at x2.0 > 0, all six")["note"]
    ev.fixed.clear()
    parts, _w, _e = CL.claims_table(ev.with_trades_set(CL.ALL_TRADES), [7], partial=True)
    assert math.isnan(one(parts, 7, GOLD, "R per year at x2.0")["fixed_x2"])


def test_a_share_of_total_r_needs_total_r_above_zero():
    """8.1: the shares of total R (claims 8, 40, 61) cannot be tested where total R is not above 0."""
    ps, vst, st = CL.vid_of(GOLD, "ps"), CL.vid_of(GOLD, "vst"), CL.vid_of(GOLD, "st")
    neg = default_spec(ps)
    neg["R"] = -np.abs(neg["R"])
    ev = make_ev({ps: neg, vst: dict(neg), st: dict(neg)})
    parts, _w, _e = CL.claims_table(ev, [8, 40, 61], partial=True)
    assert one(parts, 40, GOLD, "R(longs) >= 0.75 x total R")["verdict"].startswith(f"{CL.CANNOT} ({CL.DENOMINATOR}")
    assert one(parts, 40, GOLD, "shorts about break-even")["verdict"].startswith(CL.CANNOT)
    assert one(parts, 61, GOLD, "the best trade's share of total R")["verdict"].startswith(CL.CANNOT)
    assert one(parts, 8, GOLD, "the share of total R in the five best trades")["verdict"].startswith(CL.CANNOT)
    assert one(parts, 8, GOLD, "R without the five best trades > 0")["verdict"] == CL.NOT_HOLD
    streak = one(parts, 40, GOLD, "the longest losing streak (reported)")
    assert streak["verdict"] == "information" and not streak["in_word"] and streak["information"]


def test_a_years_r_is_its_exits_and_z_pro_rates_the_row_r_per_year():
    """8.1: a trade's calendar year is its exit's; claim 11's 2025 is flat or negative when at most 0.25 x the row's
    R per year x 365 / 365.25 (and at most 0 if that is not positive)."""
    v = CL.vid_of(GOLD, "st")
    spec = video_st_gold()
    ev = make_ev({v: spec})
    parts, _w, _e = CL.claims_table(ev, [11], partial=True)
    p = one(parts, 11, GOLD, "R of 2025 flat or negative")
    exits = np.asarray(spec["entries"]) + (np.asarray(spec["hold"]) * HOUR).astype(np.int64)
    in25 = (exits >= S.s_of("2025-01-01")) & (exits < S.s_of("2026-01-01"))
    r25 = float(np.asarray(spec["R"])[in25].sum())
    thr = 0.25 * (10.0 / WINDOW_YEARS["cw"]) * 365.0 / 365.25
    assert p["ours"] == pytest.approx(r25) and p["verdict"] == (CL.HOLDS if r25 <= thr else CL.NOT_HOLD)
    assert f"{thr:.2f}" in p["shown"]


def test_claim_21_counts_overlapping_best_trades():
    """Claim 21: when the six's five best trades fall on the same five stretches, each script has 5 overlapping (at
    least 3) and the claim holds; moved apart, none overlaps and it does not hold."""
    def spec(vid, apart):
        s = default_spec(vid)
        s["R"] = np.where(np.arange(80) < 5, 10.0, -0.5)
        s["entries"] = s["entries"].copy()
        if apart:
            s["entries"][:5] += (CL.SIX.index(vid.split("|")[2].lower()) + 1) * 5 * DAY
        s["hold"] = np.full(80, 48.0)
        return s
    vids = {CL.vid_of(GOLD, k): k for k in CL.SIX}
    together = make_ev({v: spec(v, False) for v in vids})
    p = one(CL.claims_table(together, [21], partial=True)[0], 21, GOLD,
            "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6")
    assert p["verdict"] == CL.HOLDS and "PPST 5" in p["note"]
    apart = make_ev({v: spec(v, True) for v in vids})
    q = one(CL.claims_table(apart, [21], partial=True)[0], 21, GOLD,
            "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6")
    assert q["verdict"] == CL.NOT_HOLD and "PPST 0" in q["note"]


def test_claim_67_counts_the_pairs_x0_wins_on_r14_per_year():
    """Claim 67: X0's R14 per year against XT2, XT3 (ST and the six) and SNP-M, SMB-X1, more than half of 32 pairs."""
    ev = make_ev()
    parts, _w, _e = CL.claims_table(ev, [67], partial=True)
    p = one(parts, 67, GOLD, "X0's R14 per year beats the other exit's in more than half of the pairs")
    wins = 0
    for a, b in CL.claim67_pairs(GOLD):
        ra, rb = (float(trades_frame(x, "cw", 1.0, default_spec(x)).r14.sum()) for x in (a, b))
        wins += ra > rb
    assert p["ours"] == wins and p["verdict"] == (CL.HOLDS if wins > 16 else CL.NOT_HOLD) and p["video"] == 17


def test_claims_18_and_64_pool_the_three_pairs_and_62_reads_the_streak_in_exit_order():
    """Claims 18 and 64: the pooled FX PF is the PF of the three pairs' trades together, its interval each pair
    resampled on its own; claim 62's streak is the longest run of losses in exit order and its span in years."""
    ev = make_ev()
    parts, _w, _e = CL.claims_table(ev, [18, 62, 64], partial=True)
    pooled = "+".join(CL.FX)
    R = np.concatenate([trades_frame(CL.vid_of(m, "vst"), "cw", 1.0, default_spec(CL.vid_of(m, "vst"))).r
                        for m in CL.FX])
    want = R[R > 0].sum() / -R[R < 0].sum()
    assert one(parts, 64, pooled, "the three pairs pooled")["ours"] == pytest.approx(want)
    assert one(parts, 18, pooled, "FX pooled: VST's PF")["ours"] == pytest.approx(want)
    assert one(parts, 18, pooled, "FX pooled: VST's PF")["information"]
    v = CL.vid_of(GOLD, "vst")
    tr = trades_frame(v, "cw", 1.0, default_spec(v)).sort_values("exit_time", kind="stable")
    lose = (tr.pnl < 0).to_numpy()
    best = cur = 0
    for x in lose:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    assert one(parts, 62, GOLD, "the longest losing streak")["ours"] == best
    assert not one(parts, 62, GOLD, "the longest losing streak")["information"]
    assert one(parts, 62, BTC, "the longest losing streak")["information"]          # 8.2: BTC is information
    assert one(parts, 62, GOLD, "the streak's span in years")["interval"].startswith("none")


def test_every_claim_runs_on_the_evidence_and_the_extras_rows():
    """The whole registry on an in-memory evidence with the extras' rows given: every claim has a part, no claim is
    "not computed", every graded claim has a word on gold and BTC, and the claim markets' parts are information."""
    ev = make_ev()
    for name, (key, _n, n, markets, _w) in CL.EXTRAS.items():
        ev.extras_run.add(n)
        ev.extras.setdefault(n, []).extend(
            CL.normalize_extra(ev, {"claim": n, "part": f"stub {name}", "symbol": m, "window": "cw", "class": "E",
                                    "holds": True, "verdict": CL.HOLDS}, n, key, name, m)
            for m in markets if m in ev.symbols)
    parts, words, errors = CL.claims_table(ev)
    assert not errors and sorted(set(parts.claim)) == list(range(1, 69))
    assert not (parts.verdict == CL.NOT_COMPUTED).any()
    assert set(parts.columns) == set(CL.PART_COLUMNS)
    for n, c in CL.CLAIMS.items():
        if "G, B" in c.markets and c.kind != "none":
            assert {(n, GOLD), (n, BTC)} <= set(zip(words.claim, words.symbol)), n
    assert parts[parts.symbol.isin(S.CLAIM_SYMBOLS)].information.all()
    assert not parts[(parts.symbol == GOLD) & (parts["class"] == "F")].information.any()
    assert set(parts[(parts.symbol == BTC) & (parts["class"] == "F") & parts.information.astype(bool)].claim) == {62}
    assert (words[words.claim == 53].word == CL.NO_VERDICT).all()
    assert set(parts_of(parts, 35).verdict) == {f"{CL.CANNOT} (no BNB (8.5))"}
    assert set(parts.window) == {"cw"} and set(parts.trades_set) == {CL.ALL_TRADES}
    md = CL.claims_md(parts, words, None, None, pd.DataFrame(columns=list(CL.PART_COLUMNS)),
                      pd.DataFrame(columns=list(CL.FLAGGED_COLUMNS)), CL.code_facts({}), [], ["stub.py"], ["a note"])
    for head in ("## How a part is graded (8.1)", "## The verdicts", "## The claims, part by part (cw)",
                 "### Claim 1. ", "### Claim 68. ", "## Settled by the code (8.4)", "## Not testable here (8.5)",
                 "## e1 (information, after both freezes)", "allow-code-change", "a note"):
        assert head in md, head
    assert "porting/ppst.md confirms it" in md and "BNB" in md


# ───────────────────────────── 8.2 transcribed, part by part ─────────────────────────────

POOLED_GB, POOLED_FX = "+".join(S.SYMBOLS), "+".join(CL.FX)
SIX_NAMES = ("PPST", "RMI", "PS", "PMAX", "SMB", "VST")


def _plan_8_2():
    """PREREG 8.2, typed in from the plan (not read from the module): per part, (claim, markets, part, class, the
    video's figure (an M part's: the count it needs, 8.1), the boundary of 8.1 (1 for a PF or a ratio of two positive
    quantities, 0 for an amount of R, 0.5 for a share stated as more or less than half, None for none), the rows it
    reads as row@window@cost (V(six) is the six scripts' V rows), and its kind: G graded (information on a claim
    market), I information, R reported beside a graded part (information, not in the word)). Markets: GB gold and
    BTC, G gold, B BTC, or the part's own market."""
    v6 = "V(six)@cw@1"
    p = [(1, "GB", "R per trade", "F", 0.1, 0.0, "V(ST)@cw@1", "G"),
         (2, "GB", "win rate", "F", 0.30, None, "V(ST)@cw@1", "G"),
         (3, "GB", "PF", "F", 1.17, 1.0, "V(ST)@cw@1", "G"),
         (3, "GB", "R per year", "F", 5.0, 0.0, "V(ST)@cw@1", "G"),
         (4, "GB", "mean winner", "F", 2.5, 0.0, "V(ST)@cw@1", "G"),
         (5, "GB", "early_losers", "F", 0.40, None, "V(ST)@cw@1", "G"),
         (6, "GB", "trades per week", "F", 0.90, None, "V(ST)@cw@1", "G"),
         (7, "GB", "the share of R that doubling the costs removes", "F", 0.55, 0.5, "V(ST)@cw@1 V(ST)@cw@2", "G"),
         (7, "GB", "R per year at x2.0", "F", 2.3, 0.0, "V(ST)@cw@2", "G"),
         (8, "GB", "the share of total R in the five best trades", "F", 0.85, None, "V(ST)@cw@1", "G"),
         (8, "GB", "R without the five best trades > 0", "D", None, None, "V(ST)@cw@1", "G"),
         (9, "GB", "PF(1H)", "F", 0.98, 1.0, "V1H(ST)@cw@1", "G"),
         (9, "GB", "PF(1H) < PF(4H)", "D", None, None, "V1H(ST)@cw@1 V(ST)@cw@1", "G"),
         (9, "GB", "R per trade(1H) < R per trade(4H)", "D", None, None, "V1H(ST)@cw@1 V(ST)@cw@1", "G"),
         (10, "GB", "trades(K) / trades(V) in [0.375, 0.625]", "B", None, None, "K(ST)@cw@1 V(ST)@cw@1", "G"),
         (10, "GB", "PF(K) > PF(V)", "D", None, None, "K(ST)@cw@1 V(ST)@cw@1", "G"),
         (10, "GB", "PF(K)", "F", 1.33, 1.0, "K(ST)@cw@1", "G"),
         (10, "GB", "R per trade(K) / R per trade(V)", "F", 2.0, 1.0, "K(ST)@cw@1 V(ST)@cw@1", "G"),
         (10, "GB", "R per trade(K) > R per trade(V)", "D", None, None, "K(ST)@cw@1 V(ST)@cw@1", "G"),
         (10, "GB", "PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS)", "D", None, None,
          "K(ST)@cw@1 V(PPST)@cw@1 V(RMI)@cw@1 V(PS)@cw@1", "G")]
    p += [(10, "GB", f"PF(K(ST)) < PF(V({x}))", "D", None, None, f"K(ST)@cw@1 V({x})@cw@1", "G")
          for x in ("PMAX", "SMB", "VST")]
    p += [(11, "GB", "R of 2025 flat or negative", "Z", None, None, "V(ST)@cw@1", "G")]
    for x, fig in (("PPST", 2.2), ("RMI", 2.5), ("PS", 2.7), ("PMAX", 3.4), ("SMB", 4.4), ("VST", 12.9)):
        p += [(13, "GB", f"R per trade({x}) > R per trade(ST)", "D", None, None, f"V({x})@cw@1 V(ST)@cw@1", "G"),
              (13, "GB", f"R per trade({x}) / R per trade(ST)", "F", fig, 1.0, f"V({x})@cw@1 V(ST)@cw@1", "G")]
    p += [(13, "GB", "the order", "O", None, None, v6, "G"),
          (14, "GB", "the median ratio of R per year at x1.0", "F", 1.5, 1.0, "V(six)@cw@1 V(ST)@cw@1", "G"),
          (14, "GB", "the median ratio of R per year at x2.0 > 2", "B", None, None, "V(six)@cw@2 V(ST)@cw@2", "G"),
          (15, "GB", "win rate < ST's, all six", "M", 6, None, "V(six)@cw@1 V(ST)@cw@1", "G"),
          (15, "GB", "mean winner > ST's, all six", "M", 6, None, "V(six)@cw@1 V(ST)@cw@1", "G"),
          (16, "GB", "R > 0 in cw-a and in cw-b, all six", "M", 6, None, "V(six)@cw-a@1 V(six)@cw-b@1", "G"),
          (16, "GB", "R without the five best > 0, all six", "M", 6, None, v6, "G"),
          (16, "GB", "R at x2.0 > 0, all six", "M", 6, None, "V(six)@cw@2", "G"),
          (16, POOLED_GB, "pooled over gold and BTC: at least 37 trades, all six", "M", 6, None, v6, "I"),
          (16, POOLED_GB, "pooled over gold and BTC: R > 0 on both markets, all six", "M", 6, None, v6, "I"),
          (17, "G", "gold: PF in [1.4, 2.8], all six", "M", 6, None, v6, "G"),
          (17, "B", "BTC (the coins): PF > 1.7, all six", "M", 6, None, v6, "G")]
    p += [(18, POOLED_FX, f"FX pooled: {x} about nothing", "Z", None, None, f"V({x})@cw@1", "I")
          for x in ("PPST", "RMI", "PS", "PMAX", "SMB")]
    p += [(18, POOLED_FX, "FX pooled: VST's PF", "F", 2.27, 1.0, "V(VST)@cw@1", "I")]
    p += [(18, "USTECm", f"USTECm: {x}'s PF < 1", "D", None, None, f"V({x})@cw@1", "I")
          for x in ("PPST", "RMI", "PMAX", "SMB", "VST")]
    p += [(18, "USTECm", "USTECm: PS just above water", "Z", None, None, "V(PS)@cw@1", "I"),
          (19, "GB", "R(longs) > R(shorts), all six", "M", 6, None, v6, "G"),
          (19, "GB", "the five other than VST: shorts about break-even or worse", "M", 5, None,
           "V(PPST)@cw@1 V(RMI)@cw@1 V(PS)@cw@1 V(PMAX)@cw@1 V(SMB)@cw@1", "G"),
          (20, "GB", "R of 2025 flat or negative for at least 4 of 6", "M", 4, None, v6, "G"),
          (21, "GB", "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6", "M", 4,
           None, v6, "G"),
          (22, "GB", "the median of the six win rates", "F", 0.25, None, v6, "G"),
          (22, "GB", "the longest losing streak >= 10, all six", "M", 6, None, v6, "G")]
    p += [(23, "GB", what, "F", fig, b, reads, "G") for what, fig, b, reads in (
        ("trades per market-year", 30.2, None, "V(PPST)@cw@1"),
        ("trades / ST's trades", 0.64, 1.0, "V(PPST)@cw@1 V(ST)@cw@1"),
        ("win rate", 0.27, None, "V(PPST)@cw@1"), ("PF", 1.34, 1.0, "V(PPST)@cw@1"),
        ("R per year", 7.0, 0.0, "V(PPST)@cw@1"), ("R per year at x2.0", 4.9, 0.0, "V(PPST)@cw@2"),
        ("mean winner", 3.4, 0.0, "V(PPST)@cw@1"))]
    p += [(24, m, f"{m}: PF < 1", "D", None, None, "V(PPST)@cw@1", "I") for m in ("USTECm", "EURUSDm", "GBPUSDm")]
    p += [(25, "GB", "PF in cw-a", "F", 1.47, 1.0, "K(PPST)@cw-a@1", "G"),
          (25, "GB", "PF in cw-b", "F", 1.47, 1.0, "K(PPST)@cw-b@1", "G"),
          (25, "GB", "R > 0 (reported)", "D", None, None, "K(PPST)@cw@1", "R")]
    p += [(28, "GB", what, "F", fig, b, reads, "G") for what, fig, b, reads in (
        ("trades per market-year", 28.4, None, "V(RMI)@cw@1"), ("win rate", 0.26, None, "V(RMI)@cw@1"),
        ("PF", 1.37, 1.0, "V(RMI)@cw@1"), ("R per year", 7.5, 0.0, "V(RMI)@cw@1"),
        ("R per year at x2.0", 5.3, 0.0, "V(RMI)@cw@2"))]
    p += [(28, "GB", "trades per month in [2, 3]", "B", None, None, "V(RMI)@cw@1", "G"),
          (29, "GB", "PF(cw-a)", "F", 1.48, 1.0, "V(RMI)@cw-a@1", "G"),
          (29, "GB", "PF(cw-b) < PF(cw)", "D", None, None, "V(RMI)@cw-b@1 V(RMI)@cw@1", "G"),
          (29, "GB", "PF(cw-b) > 1", "B", None, None, "V(RMI)@cw-b@1", "G"),
          (30, "G", "gold PF", "F", 1.45, 1.0, "V(RMI)@cw@1", "G"),
          (30, "USTECm", "USTECm: PF < 1", "D", None, None, "V(RMI)@cw@1", "I"),
          (31, "GB", "R of 2022 < 0", "D", None, None, "V(RMI)@cw@1", "G"),
          (31, "GB", "R of 2025 < 0", "D", None, None, "V(RMI)@cw@1", "G"),
          (32, "GB", "PF", "F", 1.43, 1.0, "K(RMI)@cw@1", "G"),
          (32, "GB", "the halves about the same", "Z", None, None, "K(RMI)@cw-a@1 K(RMI)@cw-b@1", "G"),
          (34, "GB", "median holding time > ST's", "D", None, None, "V(RMI)@cw@1 V(ST)@cw@1", "G"),
          (34, "GB", "mean winner > ST's", "D", None, None, "V(RMI)@cw@1 V(ST)@cw@1", "G"),
          (36, "GB", "R per year", "F", 9.0, 0.0, "V(PS)@cw@1", "G"),
          (36, "GB", "the highest R per year of the six", "D", None, None, v6, "G"),
          (36, "GB", "trades per market-year", "F", 31.0, None, "V(PS)@cw@1", "G"),
          (36, "GB", "win rate", "F", 0.26, None, "V(PS)@cw@1", "G"),
          (36, "GB", "PF", "F", 1.42, 1.0, "V(PS)@cw@1", "G"),
          (36, "GB", "R per year at x2.0", "F", 6.5, 0.0, "V(PS)@cw@2", "G"),
          (37, "GB", "PS's share removed by doubling the costs", "F", 0.27, 0.5, "V(PS)@cw@1 V(PS)@cw@2", "G"),
          (37, "GB", "PS's share < ST's", "D", None, None, "V(PS)@cw@1 V(PS)@cw@2 V(ST)@cw@1 V(ST)@cw@2", "G"),
          (38, "GB", "PS: R without the five best > 0", "D", None, None, "V(PS)@cw@1", "G"),
          (38, "GB", "the share of R kept without the five best: PS's > ST's", "D", None, None,
           "V(PS)@cw@1 V(ST)@cw@1", "G"),
          (39, "G", "gold PF", "F", 1.6, 1.0, "V(PS)@cw@1", "G"),
          (39, "GB", "R > 0 (reported)", "D", None, None, "V(PS)@cw@1", "R"),
          (39, "USTECm", "USTECm: PS's PF > 1", "D", None, None, "V(PS)@cw@1", "I"),
          (39, "USTECm", "USTECm: PS's PF the highest of the six", "D", None, None, v6, "I"),
          (40, "GB", "R(longs) >= 0.75 x total R", "B", None, None, "V(PS)@cw@1", "G"),
          (40, "GB", "shorts about break-even", "Z", None, None, "V(PS)@cw@1", "G"),
          (40, "GB", "the longest losing streak (reported)", "info", None, None, "V(PS)@cw@1", "R"),
          (41, "GB", "PF(K) > PF(V)", "D", None, None, "K(PS)@cw@1 V(PS)@cw@1", "G"),
          (41, "GB", "PF(K)", "F", 1.59, 1.0, "K(PS)@cw@1", "G"),
          (41, "GB", "R > 0 (reported)", "D", None, None, "K(PS)@cw@1", "R")]
    p += [(43, "GB", what, "F", fig, b, reads, "G") for what, fig, b, reads in (
        ("trades per market-year", 21.3, None, "V(PMAX)@cw@1"),
        ("trades / ST's trades", 0.45, 1.0, "V(PMAX)@cw@1 V(ST)@cw@1"), ("win rate", 0.26, None, "V(PMAX)@cw@1"),
        ("PF", 1.49, 1.0, "V(PMAX)@cw@1"), ("R per year", 7.8, 0.0, "V(PMAX)@cw@1"),
        ("trades per month", 2.0, None, "V(PMAX)@cw@1"), ("R per year at x2.0", 5.9, 0.0, "V(PMAX)@cw@2"))]
    p += [(43, "GB", "trades / ST's trades < 0.5", "B", None, None, "V(PMAX)@cw@1 V(ST)@cw@1", "G"),
          (44, "B", "BTC PF", "F", 1.8, 1.0, "V(PMAX)@cw@1", "G"),
          (44, "G", "gold PF > 1", "D", None, None, "V(PMAX)@cw@1", "G"),
          (45, "GB", "R(shorts) < 0", "D", None, None, "V(PMAX)@cw@1", "G"),
          (45, "GB", "PF(cw-a)", "F", 1.81, 1.0, "V(PMAX)@cw-a@1", "G"),
          (45, "GB", "PF(cw-b)", "F", 1.2, 1.0, "V(PMAX)@cw-b@1", "G"),
          (45, "GB", "PF(cw-a) > PF(cw-b)", "D", None, None, "V(PMAX)@cw-a@1 V(PMAX)@cw-b@1", "G"),
          (45, "GB", "R of 2025 < 0", "D", None, None, "V(PMAX)@cw@1", "G"),
          (46, "GB", "R per year(LO) > R per year(LS)", "D", None, None, "VLO(PMAX)@cw@1 V(PMAX)@cw@1", "G"),
          (46, "GB", "PF(LO) > PF(LS)", "D", None, None, "VLO(PMAX)@cw@1 V(PMAX)@cw@1", "G"),
          (47, "GB", "PF(K7)", "F", 1.63, 1.0, "K(PMAX)@cw@1", "G"),
          (47, "GB", "PF(K7, cw-b)", "F", 1.53, 1.0, "K(PMAX)@cw-b@1", "G"),
          (47, "GB", "the newer half improves the most", "D", None, None,
           "K(PMAX)@cw-a@1 K(PMAX)@cw-b@1 VLO(PMAX)@cw-a@1 VLO(PMAX)@cw-b@1", "G")]
    p += [(50, "GB", what, "F", fig, b, reads, "G") for what, fig, b, reads in (
        ("trades per market-year", 15.0, None, "V(SMB)@cw@1"),
        ("trades / ST's trades", 0.32, 1.0, "V(SMB)@cw@1 V(ST)@cw@1"), ("PF", 1.58, 1.0, "V(SMB)@cw@1"),
        ("R per year", 7.0, 0.0, "V(SMB)@cw@1"), ("trades per month", 1.0, None, "V(SMB)@cw@1"),
        ("R per year at x2.0", 5.3, 0.0, "V(SMB)@cw@2"))]
    p += [(50, "GB", "trades / ST's trades < 1/3", "B", None, None, "V(SMB)@cw@1 V(ST)@cw@1", "G"),
          (51, "GB", "win rate", "F", 0.20, None, "V(SMB)@cw@1", "G"),
          (51, "GB", "mean winner / |mean loser| > 6", "B", None, None, "V(SMB)@cw@1", "G"),
          (52, "G", "gold PF", "F", 2.8, 1.0, "V(SMB)@cw@1", "G"),
          (52, "GBPUSDm", "GBPUSDm: SMB's PF the lowest of the six", "D", None, None, v6, "I"),
          (52, "USTECm", "USTECm: SMB's PF the lowest of the six", "D", None, None, v6, "I"),
          (53, "GB", "the longest losing streak and its span (reported)", "info", None, None, "V(SMB)@cw@1", "R"),
          (54, "GB", "PF(K) > PF(V)", "D", None, None, "K(SMB)@cw@1 V(SMB)@cw@1", "G"),
          (54, "GB", "PF(K)", "F", 1.65, 1.0, "K(SMB)@cw@1", "G")]
    p += [(59, "GB", what, "F", fig, b, "V(VST)@cw@1", "G") for what, fig, b in (
        ("trades per market-year", 5.3, None), ("win rate", 0.19, None), ("mean winner", 11.9, 0.0),
        ("PF", 2.56, 1.0), ("R per year", 7.27, 0.0))]
    p += [(59, "GB", "R > 0 (reported)", "D", None, None, "V(VST)@cw@1", "R"),
          (60, "GB", "R(shorts) > 0", "D", None, None, "V(VST)@cw@1", "G"),
          (61, "GB", "the best trade's share of total R", "F", 0.42, None, "V(VST)@cw@1", "G"),
          (61, "GB", "R per trade without the best trade / ST's R per trade", "F", 7.5, 1.0,
           "V(VST)@cw@1 V(ST)@cw@1", "G"),
          (61, "GB", "R per trade without the best trade > ST's R per trade", "D", None, None,
           "V(VST)@cw@1 V(ST)@cw@1", "G")]
    for m, kind in (("G", "G"), ("B", "I")):            # 8.2: "The same figures on BTC are information"
        p += [(62, m, "the longest losing streak", "F", 20.0, None, "V(VST)@cw@1", kind),
              (62, m, "the streak's span in years", "F", 3.0, None, "V(VST)@cw@1", kind),
              (62, m, "R of 2024 flat", "Z", None, None, "V(VST)@cw@1", kind)]
    p += [(63, "GB", "PF(K) > PF(V)", "D", None, None, "K(VST)@cw@1 V(VST)@cw@1", "G"),
          (63, "GB", "PF(K)", "F", 2.79, 1.0, "K(VST)@cw@1", "G"),
          (64, "USDJPYm", "USDJPYm PF", "F", 3.3, 1.0, "V(VST)@cw@1", "I"),
          (64, "EURUSDm", "EURUSDm PF", "F", 3.0, 1.0, "V(VST)@cw@1", "I"),
          (64, POOLED_FX, "the three pairs pooled", "F", 2.27, 1.0, "V(VST)@cw@1", "I"),
          (67, "GB", "X0's R14 per year beats the other exit's in more than half of the pairs", "M", 17, None,
           "claim67@cw@1", "G"),
          (68, "GB", "PF(4H) > PF(1H) for at least 4 of the six", "M", 4, None, "V(six)@cw@1 V1H(six)@cw@1", "G")]
    out = {}
    for n, where, part, cls, video, bound, reads, kind in p:
        for m in {"GB": (GOLD, BTC), "G": (GOLD,), "B": (BTC,)}.get(where, (where,)):
            assert (n, m, part) not in out, (n, m, part)
            out[(n, m, part)] = (cls, video, bound, reads, kind)
    return out


def _labels(symbols) -> dict:
    """Row id -> the plan's label (V(ST), K(PMAX), V1H(VST), VLO(PMAX), ...), from the rule modules' video_ids."""
    names = dict(zip(CL.SEVEN, ("ST",) + SIX_NAMES))
    return {v: f"{w}({names[k]})" for s in symbols for k in CL.SEVEN for w, v in C.video_ids(s, k).items()}


def _expand(reads: str, symbol: str, label: dict) -> set:
    """The plan's rows@window@cost of a part on its market(s) as {(market, label, window, cost)} (claim67: every row
    of claim 67's pairs)."""
    out = set()
    for tok in reads.split():
        row, w, cost = tok.split("@")
        rows = [row.replace("six", x) for x in SIX_NAMES] if "(six)" in row else [row]
        for m in symbol.split("+"):
            if row == "claim67":
                out |= {(m, label.get(v, v), w, cost) for pr in CL.claim67_pairs(m) for v in pr}
            else:
                out |= {(m, r, w, cost) for r in rows}
    return out


def test_every_part_is_8_2s_class_figure_boundary_rows_windows_and_costs():
    """8.2 typed in part by part (``_plan_8_2``) against every part the claims compute on an evidence where every F
    part can be computed: its class, the video's figure (an M part's: the count it needs), the boundary of 8.1, the
    rows it reads with their windows and costs (claims.csv's figures), and whether it is graded, information or
    reported beside a graded part. On an evidence of losing rows, where the ratios and shares cannot be tested, the
    class, the figure and the boundary are the same. Claim 67's 32 pairs are 8.2's tokens."""
    plan = _plan_8_2()
    assert {n for n, _m, _p in plan} == {n for n, c in CL.CLAIMS.items() if c.kind == "evidence"}
    symbols = (GOLD, BTC) + S.CLAIM_SYMBOLS
    label = _labels(symbols)
    for spec_fn, check_reads in ((rich_spec, True), (None, False)):
        ev = make_ev(spec_fn=spec_fn) if spec_fn else make_ev(
            spec_fn=lambda v, w: {**default_spec(v, window=w), "R": -np.abs(default_spec(v, window=w)["R"])})
        parts, _w, errors = CL.claims_table(ev, kinds=("evidence",))
        assert not errors
        got = {(int(r["claim"]), r["symbol"], r["part"]): r for r in parts.to_dict("records")}
        assert set(got) == set(plan), (sorted(set(plan) - set(got))[:5], sorted(set(got) - set(plan))[:5])
        for key, (cls, video, bound, reads, kind) in plan.items():
            r = got[key]
            assert r["class"] == cls, key
            assert (math.isnan(r["video"]) if video is None else r["video"] == pytest.approx(video)), key
            assert (math.isnan(r["boundary"]) if bound is None else r["boundary"] == bound), key
            assert (bool(r["information"]), bool(r["in_word"])) == {"G": (False, True), "I": (True, True),
                                                                    "R": (True, False)}[kind], key
            if check_reads:
                assert not r["verdict"].startswith(CL.CANNOT), key            # every part computed here
                seen = {(v.split("|")[0], label.get(v, v), w, f"{c:g}") for v, w, c in
                        json.loads(r["figures"])["samples"]}
                want = _expand(reads, key[1], label)
                assert seen == want, (key, sorted(seen ^ want)[:4])
    # claim 67's pairs (8.2: 4H, F0, LS and LO; X0 against XT2 and XT3 for ST and the six, and against SNP-M (PS)
    # and SMB-X1 (SMB); the X0 rows are S2, SNP-M's and SMB-X1's their plan stops)
    prs = [(C.parse_id(a), C.parse_id(b)) for a, b in CL.claim67_pairs(GOLD)]
    assert len(prs) == 32 and all(a.tf == b.tf == "4H" and a.filter == b.filter == "F0" and a.side == b.side
                                  and a.exit == "X0" and a.stop == "S2" for a, b in prs)
    assert sorted({a.side for a, _b in prs}) == ["LO", "LS"]
    assert sorted((b.rule, b.exit, b.stop) for _a, b in prs if b.exit not in ("XT2", "XT3")) == [
        ("SMB-X1", "XP", "SP")] * 2 + [("SNP-M", "XP", "SP")] * 2
    assert len([1 for _a, b in prs if b.exit in ("XT2", "XT3") and b.stop == "S2"]) == 28


def _pf_of(vid: str, window: str) -> float:
    """PF of make_ev's default trades of ``vid`` that lie inside ``window``."""
    R = trades_frame(vid, window, 1.0, default_spec(vid)).r.to_numpy()
    return float(R[R > 0].sum() / -R[R < 0].sum())


def _year_of(vid: str, year: int) -> float:
    """R of make_ev's default cw trades of ``vid`` that exit in ``year`` (8.1: a trade's year is its exit's)."""
    t = trades_frame(vid, "cw", 1.0, default_spec(vid))
    return float(t.r[t.exit_time.dt.year == year].sum())


def test_the_halves_and_the_years_read_the_trades_of_their_own_window_and_year():
    """8.1: cw-a is 2021-01-01 to 2024-01-01 and cw-b the rest of cw, each its own run; a year's R is the R of the
    trades that exit in it. Claims 25, 29, 32, 45 and 47 against the PF of the trades inside cw-a and cw-b; claims 20,
    31, 45 and 62 against the R of the trades that exit in 2025, 2022 and 2024. The halves (and the years) differ
    here, so a part that read the other half (or year) would show."""
    ev = make_ev(symbols=(GOLD, BTC))
    parts, _w, errors = CL.claims_table(ev, [20, 25, 29, 31, 32, 45, 47, 62])
    assert not errors
    ap = pytest.approx
    for s in (GOLD, BTC):
        kp, vr, kr = CL.vid_of(s, "ppst", "K"), CL.vid_of(s, "rmi"), CL.vid_of(s, "rmi", "K")
        vp, k7, lo, vv = CL.vid_of(s, "pmax"), CL.vid_of(s, "pmax", "K"), CL.vid_of(s, "pmax", "VLO"), \
            CL.vid_of(s, "vst")
        for v in (kp, vr, kr, vp, k7, lo):
            assert _pf_of(v, "cw-a") != ap(_pf_of(v, "cw-b"))
        assert one(parts, 25, s, "PF in cw-a")["ours"] == ap(_pf_of(kp, "cw-a"))
        assert one(parts, 25, s, "PF in cw-b")["ours"] == ap(_pf_of(kp, "cw-b"))
        assert one(parts, 29, s, "PF(cw-a)")["ours"] == ap(_pf_of(vr, "cw-a"))
        f29 = json.loads(one(parts, 29, s, "PF(cw-b) < PF(cw)")["figures"])
        assert (f29["left"], f29["right"], f29["op"]) == (ap(_pf_of(vr, "cw-b")), ap(_pf_of(vr, "cw")), "<")
        assert one(parts, 29, s, "PF(cw-b) > 1")["ours"] == ap(_pf_of(vr, "cw-b"))
        f32 = json.loads(one(parts, 32, s, "the halves about the same")["figures"])
        assert (f32["pf_cw-a"], f32["pf_cw-b"]) == (ap(_pf_of(kr, "cw-a")), ap(_pf_of(kr, "cw-b")))
        assert one(parts, 45, s, "PF(cw-a)")["ours"] == ap(_pf_of(vp, "cw-a"))
        assert one(parts, 45, s, "PF(cw-b)")["ours"] == ap(_pf_of(vp, "cw-b"))
        f45 = json.loads(one(parts, 45, s, "PF(cw-a) > PF(cw-b)")["figures"])
        assert (f45["left"], f45["right"]) == (ap(_pf_of(vp, "cw-a")), ap(_pf_of(vp, "cw-b")))
        assert one(parts, 47, s, "PF(K7)")["ours"] == ap(_pf_of(k7, "cw"))
        assert one(parts, 47, s, "PF(K7, cw-b)")["ours"] == ap(_pf_of(k7, "cw-b"))
        f47 = json.loads(one(parts, 47, s, "the newer half improves the most")["figures"])
        assert (f47["pf_k7_cw-b"], f47["pf_vlo_cw-b"], f47["pf_k7_cw-a"], f47["pf_vlo_cw-a"]) == (
            ap(_pf_of(k7, "cw-b")), ap(_pf_of(lo, "cw-b")), ap(_pf_of(k7, "cw-a")), ap(_pf_of(lo, "cw-a")))
        assert f47["left"] == ap(_pf_of(k7, "cw-b") - _pf_of(lo, "cw-b"))
        assert f47["right"] == ap(_pf_of(k7, "cw-a") - _pf_of(lo, "cw-a"))
        for year in (2022, 2025):
            assert one(parts, 31, s, f"R of {year} < 0")["ours"] == ap(_year_of(vr, year))
        assert one(parts, 45, s, "R of 2025 < 0")["ours"] == ap(_year_of(vp, 2025))
        assert one(parts, 62, s, "R of 2024 flat")["ours"] == ap(_year_of(vv, 2024))
        f20 = json.loads(one(parts, 20, s, "R of 2025 flat or negative for at least 4 of 6")["figures"])
        assert f20["year"] == 2025
        assert {k: x["r_year"] for k, x in f20["r"].items()} == ap(
            {CL.NAME[k]: _year_of(CL.vid_of(s, k), 2025) for k in CL.SIX})
        for v in (vr, vp, vv):
            assert len({round(_year_of(v, y), 9) for y in (2022, 2023, 2024, 2025)}) == 4


def _ev_with(specs: dict, symbols=(GOLD, BTC)) -> CL.Evidence3:
    return make_ev(specs, symbols=symbols)


def _held(parts: pd.DataFrame, n: int, symbol: str, part: str) -> dict:
    """An M part's verdict per script (its figures)."""
    return json.loads(one(parts, n, symbol, part)["figures"])["verdicts"]


def test_the_bounds_of_classes_b_and_m_on_both_sides():
    """8.1 class B: a stated range is closed and 'above', 'more than', 'less than' are strict (READINGS); '>=' as
    written; class M: most is 4 of 6. Each constant on both sides of its edge: claim 10's [0.375, 0.625], claim 16's 37
    trades, claim 17's 1.7 and [1.4, 2.8], claim 21's 3 of 5, claim 22's 10 losses, claim 28's [2, 3] a month, claim
    40's 0.75, claims 43's and 50's 0.5 and 1/3, claim 51's 6, and 4 of 6 (claim 68)."""
    v = lambda s, k, w="V": CL.vid_of(s, k, w)                       # noqa: E731
    # claim 17: BTC PF > 1.7 (1.7 itself does not hold); gold PF in [1.4, 2.8] (both ends hold)
    gold_pf = dict(zip(CL.SIX, (1.4, 2.8, 2.0, 1.4, 2.8, 2.0)))
    specs = {v(GOLD, k): spec_r(v(GOLD, k), [p, -1.0]) for k, p in gold_pf.items()}
    specs.update({v(BTC, k): spec_r(v(BTC, k), [1.75, -1.0]) for k in CL.SIX})
    parts, _w, _e = CL.claims_table(_ev_with(specs), [17])
    assert one(parts, 17, GOLD, "gold: PF in [1.4, 2.8], all six")["verdict"] == CL.HOLDS
    assert one(parts, 17, BTC, "BTC (the coins): PF > 1.7, all six")["verdict"] == CL.HOLDS
    specs.update({v(GOLD, "ppst"): spec_r(v(GOLD, "ppst"), [1.39, -1.0]),
                  v(GOLD, "rmi"): spec_r(v(GOLD, "rmi"), [2.81, -1.0]),
                  v(BTC, "ppst"): spec_r(v(BTC, "ppst"), [1.7, -1.0])})
    parts, _w, _e = CL.claims_table(_ev_with(specs), [17])
    assert _held(parts, 17, GOLD, "gold: PF in [1.4, 2.8], all six") == {
        "PPST": False, "RMI": False, "PS": True, "PMAX": True, "SMB": True, "VST": True}
    assert _held(parts, 17, BTC, "BTC (the coins): PF > 1.7, all six")["PPST"] is False
    assert one(parts, 17, BTC, "BTC (the coins): PF > 1.7, all six")["verdict"] == CL.NOT_HOLD
    # claim 10: trades(K) / trades(V) in [0.375, 0.625], closed
    for k, n, want in ((3, 8, True), (5, 8, True), (29, 80, False), (51, 80, False)):
        sp = {v(GOLD, "st"): spec_r(v(GOLD, "st"), [1.0, -1.0] * (n // 2)),
              v(GOLD, "st", "K"): spec_r(v(GOLD, "st", "K"), ([1.0, -1.0] * k)[:k])}
        p = one(CL.claims_table(_ev_with(sp, (GOLD,)), [10])[0], 10, GOLD, "trades(K) / trades(V) in [0.375, 0.625]")
        assert p["ours"] == pytest.approx(k / n) and p["verdict"] == (CL.HOLDS if want else CL.NOT_HOLD), (k, n)
    # claim 16 (pooled, information): at least 37 trades over gold and BTC; 36 is not enough
    sp = {v(GOLD, k): spec_r(v(GOLD, k), [1.0] * 20) for k in CL.SIX}
    sp.update({v(BTC, k): spec_r(v(BTC, k), [1.0] * 17) for k in CL.SIX})
    parts, _w, _e = CL.claims_table(_ev_with(sp), [16])
    assert one(parts, 16, POOLED_GB, "pooled over gold and BTC: at least 37 trades, all six")["verdict"] == CL.HOLDS
    sp[v(BTC, "vst")] = spec_r(v(BTC, "vst"), [1.0] * 16)
    parts, _w, _e = CL.claims_table(_ev_with(sp), [16])
    p = one(parts, 16, POOLED_GB, "pooled over gold and BTC: at least 37 trades, all six")
    assert p["verdict"] == CL.NOT_HOLD and json.loads(p["figures"])["trades"]["VST"] == 36
    # claim 21: 3 of the five best overlapping holds, 2 does not
    a0 = S.s_of(S.window_span3("cw", GOLD)[0])

    def overlapping(vid, common):
        j = CL.SIX.index(vid.split("|")[2].lower())
        best = [a0 + (100 + 100 * i) * DAY for i in range(common)] + \
               [a0 + (600 + 300 * i + 10 * j) * DAY for i in range(5 - common)]
        rest = np.linspace(a0 + 1200 * DAY, a0 + 2000 * DAY, 20).astype(np.int64)
        return spec_r(vid, [10.0] * 5 + [-0.5] * 20, hold=48.0, entries=np.concatenate([best, rest]))
    for common, want in ((3, CL.HOLDS), (2, CL.NOT_HOLD)):
        sp = {v(GOLD, k): overlapping(v(GOLD, k), common) for k in CL.SIX}
        p = one(CL.claims_table(_ev_with(sp, (GOLD,)), [21])[0], 21, GOLD,
                "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6")
        assert json.loads(p["figures"])["overlapping"] == {CL.NAME[k]: common for k in CL.SIX}
        assert p["verdict"] == want, common
    # claim 22 (b): a losing streak of 10 holds (>= as written), 9 does not
    for streak, want in ((10, CL.HOLDS), (9, CL.NOT_HOLD)):
        sp = {v(GOLD, k): spec_r(v(GOLD, k), [2.0] + [-1.0] * streak + [2.0] * (19 - streak)) for k in CL.SIX}
        p = one(CL.claims_table(_ev_with(sp, (GOLD,)), [22])[0], 22, GOLD, "the longest losing streak >= 10, all six")
        assert json.loads(p["figures"])["streak"] == {CL.NAME[k]: streak for k in CL.SIX} and p["verdict"] == want
    # claim 28: two or three trades a month, both ends held (years 5.0: exactly 60 months)
    for n, want in ((120, True), (180, True), (119, False), (181, False)):
        vr = v(GOLD, "rmi")
        ev = _ev_with({vr: spec_r(vr, [1.0, -1.0] * (n // 2) + [1.0] * (n % 2))}, (GOLD,))
        set_years(ev, vr, 5.0)
        p = one(CL.claims_table(ev, [28])[0], 28, GOLD, "trades per month in [2, 3]")
        assert p["ours"] == pytest.approx(n / 60.0) and p["verdict"] == (CL.HOLDS if want else CL.NOT_HOLD), n
    # claim 40: R(longs) >= 0.75 x total R (exactly 0.75 holds)
    for R, want in (([1.5, 0.5, 1.5, 0.5], CL.HOLDS), ([1.45, 0.55, 1.45, 0.55], CL.NOT_HOLD)):
        vp = v(GOLD, "ps")
        p = one(CL.claims_table(_ev_with({vp: spec_r(vp, R)}, (GOLD,)), [40])[0], 40, GOLD,
                "R(longs) >= 0.75 x total R")
        assert p["verdict"] == want, R
    # claims 43 and 50: trades / ST's < 0.5 and < 1/3, strict (gold on the edge, BTC just inside)
    sp = {}
    for s, n43, n50 in ((GOLD, 30, 20), (BTC, 29, 19)):
        sp.update({v(s, "st"): spec_r(v(s, "st"), [1.0, -1.0] * 30), v(s, "pmax"): spec_r(v(s, "pmax"), [1.0] * n43),
                   v(s, "smb"): spec_r(v(s, "smb"), [1.0] * n50)})
    parts, _w, _e = CL.claims_table(_ev_with(sp), [43, 50])
    assert one(parts, 43, GOLD, "trades / ST's trades < 0.5")["verdict"] == CL.NOT_HOLD
    assert one(parts, 43, BTC, "trades / ST's trades < 0.5")["verdict"] == CL.HOLDS
    assert one(parts, 50, GOLD, "trades / ST's trades < 1/3")["verdict"] == CL.NOT_HOLD
    assert one(parts, 50, BTC, "trades / ST's trades < 1/3")["verdict"] == CL.HOLDS
    # claim 51: the mean winner more than six times the mean loser (6 itself does not hold)
    sp = {v(GOLD, "smb"): spec_r(v(GOLD, "smb"), [6.0, -1.0, 6.0, -1.0]),
          v(BTC, "smb"): spec_r(v(BTC, "smb"), [6.5, -1.0, 6.5, -1.0])}
    parts, _w, _e = CL.claims_table(_ev_with(sp), [51])
    assert one(parts, 51, GOLD, "mean winner / |mean loser| > 6")["ours"] == pytest.approx(6.0)
    assert one(parts, 51, GOLD, "mean winner / |mean loser| > 6")["verdict"] == CL.NOT_HOLD
    assert one(parts, 51, BTC, "mean winner / |mean loser| > 6")["verdict"] == CL.HOLDS
    # class M's 'most': 4 of 6 holds, 3 of 6 does not (claim 68: PF(4H) > PF(1H))
    sp = {}
    for s, wins in ((GOLD, 4), (BTC, 3)):
        for i, k in enumerate(CL.SIX):
            hi, lo1 = ([2.0, -1.0], [1.0, -1.0]) if i < wins else ([1.0, -1.0], [2.0, -1.0])
            sp.update({v(s, k): spec_r(v(s, k), hi), v(s, k, "V1H"): spec_r(v(s, k, "V1H"), lo1)})
    parts, _w, _e = CL.claims_table(_ev_with(sp), [68])
    assert one(parts, 68, GOLD, "PF(4H) > PF(1H) for at least 4 of the six")["ours"] == 4
    assert one(parts, 68, GOLD, "PF(4H) > PF(1H) for at least 4 of the six")["verdict"] == CL.HOLDS
    assert one(parts, 68, BTC, "PF(4H) > PF(1H) for at least 4 of the six")["ours"] == 3
    assert one(parts, 68, BTC, "PF(4H) > PF(1H) for at least 4 of the six")["verdict"] == CL.NOT_HOLD


def test_missing_extras_and_rows_are_not_computed_or_stop_the_table():
    """A claim whose extra a module lacks, or whose row is missing, is "not computed" with what it expected (partial),
    or stops the table naming every such claim."""
    ev = make_ev(modules={})
    ev.extras_run.add(26)
    ev.missing[26] = "tradeiq3_rules_ppst (not found) has none of claim26: expected claim26(ev) -> rows"
    with pytest.raises(CL.MissingExtra, match="claim 26: tradeiq3_rules_ppst"):
        CL.claims_table(ev, [26, 33])
    parts, _w, errors = CL.claims_table(ev, [12, 26, 33, 66], partial=True)
    assert list(parts.verdict) == [CL.NOT_COMPUTED] * 4 and len(errors) == 4
    notes = " ".join(parts.note)
    assert "was not run" in notes and "claim33_pairs / claim33_part" in notes and "claim66_pairs" in notes
    small = make_ev(symbols=(GOLD,))
    parts, _w, errors = CL.claims_table(small, [9], partial=True)
    assert len(parts) == 3 and not errors
    small.res = small.res[small.res.vid != CL.vid_of(GOLD, "st", "V1H")]
    small._index()
    small._samples = {}
    parts, _w, errors = CL.claims_table(small, [9], partial=True)
    assert list(parts.verdict) == [CL.NOT_COMPUTED] and "has no cw row" in errors[0]


def test_a_row_that_is_not_examinable_is_not_read_and_counts_as_not_holding_in_an_m_part(tmp_path):
    """3.5 on the claims: a claim row DATA.md part 2 marks not examinable on the window is not read. In an M part its
    script cannot be tested and counts as not holding (8.1), the reason reported; any other claim that reads it is
    graded again one market at a time and cannot be tested on that market only."""
    ev = make_ev(symbols=(GOLD, BTC))
    vh, sth = CL.vid_of(BTC, "vst", "V1H"), CL.vid_of(BTC, "st", "V1H")
    ev.not_examinable[(vh, "cw")] = "not examinable (data)"
    ev.not_examinable[(sth, "cw")] = "not examinable (warm-up)"
    parts, words, errors = CL.claims_table(ev, [9, 68])
    assert not errors
    m = one(parts, 68, BTC, "PF(4H) > PF(1H) for at least 4 of the six")
    assert "VST cannot be tested" in m["note"] and f"{vh} is not examinable (data) on cw (3.5)" in m["note"]
    assert json.loads(m["figures"])["untestable"] == 1 and m["ours"] <= 5
    assert one(parts, 68, GOLD, "PF(4H) > PF(1H) for at least 4 of the six")["verdict"] in (CL.HOLDS, CL.NOT_HOLD)
    nine = one(parts, 9, BTC, "the claim")
    assert nine["verdict"] == f"{CL.CANNOT} ({sth} is not examinable (warm-up) on cw (3.5))"
    assert len(parts_of(parts, 9, GOLD)) == 3                       # gold's V1H(ST) is examinable: its parts stay
    assert words[(words.claim == 9) & (words.symbol == BTC)].word.iloc[0] == CL.CANNOT
    d = tmp_path
    pd.DataFrame([{"vid": vh, "window": "e1", "examinable": "False", "reason": "data", "word": ""},
                  {"vid": vh, "window": "cw", "examinable": "True", "reason": "", "word": ""}]).to_csv(
        d / DATA.FILES["rows"], index=False)
    assert CL.not_examinable(d, ("cw", "e1")) == {(vh, "e1"): "not examinable (data)"}
    assert CL.not_examinable(d / "absent", ("e1",)) == {}


def _why(vid: str, word: str = "not examinable (warm-up)", window: str = "cw") -> str:
    return f"{CL.CANNOT} ({vid} is {word} on {window} (3.5))"


def test_an_information_markets_row_that_is_not_examinable_leaves_gold_btc_and_the_other_markets_their_parts():
    """3.5 and 6.11: an information market's part is graded on its own. With USTECm's V(PS) and V(PPST), EURUSDm's
    V(VST) and GBPUSDm's V(SMB) not examinable on cw (USTECm's data starts 2020-06-01, so PS's 267-bar 4H warm-up may
    not fit), only the parts that read them cannot be tested there, the reason given; gold's and BTC's graded parts
    (claims 30, 39, 52), the R > 0 reports and the other markets' parts are unchanged, and claims 18, 24 and 64 have
    no gold or BTC part."""
    claims_ = [18, 24, 30, 39, 52, 64]
    base = make_ev()
    bp, _w, _e = CL.claims_table(base, claims_)
    ev = make_ev()
    us_ps, us_pp = CL.vid_of("USTECm", "ps"), CL.vid_of("USTECm", "ppst")
    eu_vst, gb_smb = CL.vid_of("EURUSDm", "vst"), CL.vid_of("GBPUSDm", "smb")
    for vid in (us_ps, us_pp, eu_vst, gb_smb):
        ev.not_examinable[(vid, "cw")] = "not examinable (warm-up)"
    parts, words, errors = CL.claims_table(ev, claims_)                 # not partial: nothing is "not computed"
    assert not errors and not (parts.verdict == CL.NOT_COMPUTED).any()
    hit = {(18, POOLED_FX, "FX pooled: VST's PF"): eu_vst, (18, POOLED_FX, "FX pooled: SMB about nothing"): gb_smb,
           (18, "USTECm", "USTECm: PS just above water"): us_ps, (18, "USTECm", "USTECm: PPST's PF < 1"): us_pp,
           (24, "USTECm", "USTECm: PF < 1"): us_pp, (39, "USTECm", "USTECm: PS's PF > 1"): us_ps,
           (39, "USTECm", "USTECm: PS's PF the highest of the six"): us_pp,
           (52, "GBPUSDm", "GBPUSDm: SMB's PF the lowest of the six"): gb_smb,
           (52, "USTECm", "USTECm: SMB's PF the lowest of the six"): us_pp,
           (64, "EURUSDm", "EURUSDm PF"): eu_vst, (64, POOLED_FX, "the three pairs pooled"): eu_vst}
    key = lambda r: (int(r["claim"]), r["symbol"], r["part"])           # noqa: E731
    got, was = {key(r): r for r in parts.to_dict("records")}, {key(r): r for r in bp.to_dict("records")}
    assert set(got) == set(was)
    for k, r in got.items():
        if k in hit:
            assert r["verdict"] == _why(hit[k]) and r["class"] == was[k]["class"], k
            assert (math.isnan(r["video"]) and math.isnan(was[k]["video"])) or r["video"] == was[k]["video"], k
        else:
            for c in ("verdict", "ours", "lo", "hi", "note", "information", "in_word"):
                assert r[c] == was[k][c] or (r[c] != r[c] and was[k][c] != was[k][c]), (k, c)
    for n in (18, 24, 64):
        assert not set(parts_of(parts, n).symbol) & {GOLD, BTC}, n
    assert one(parts, 39, GOLD, "gold PF")["verdict"] in (CL.HOLDS, CL.CONSISTENT, CL.NOT_HOLD)
    assert set(parts_of(parts, 39, BTC).part) == {"R > 0 (reported)"}
    # with no BTC, and gold's own V(PS) not examinable, the claim markets' parts of claim 39 are kept all the same
    ev2 = make_ev(symbols=(GOLD,) + S.CLAIM_SYMBOLS)
    ev2.not_examinable[(CL.vid_of(GOLD, "ps"), "cw")] = "not examinable (warm-up)"
    p2, _w, e2 = CL.claims_table(ev2, [39])
    assert not e2 and one(p2, 39, GOLD, "the claim")["verdict"] == _why(CL.vid_of(GOLD, "ps"))
    assert set(parts_of(p2, 39, "USTECm").part) == {"USTECm: PS's PF > 1", "USTECm: PS's PF the highest of the six"}


def test_a_row_of_another_market_that_escapes_its_guard_is_not_computed(monkeypatch):
    """The safety net: a claim retried one market at a time cannot be tested only on the market of the row that is not
    examinable; a row of another market (an information read without its guard) makes each pass 'not computed', which
    stops the table unless partial."""
    st_us = CL.vid_of("USTECm", "st")

    def grader(ev):
        out = [ev.part(99, "R > 0", s, "V(ST)", "stub", "D", True, samples=[CL._need(ev, CL.vid_of(s, "st"))])
               for s in ev.graded()]
        CL._need(ev, st_us)                                              # an information read without its guard
        return out
    monkeypatch.setitem(CL.CLAIMS, 99, CL.Claim(99, "a stub claim", "V(ST)", "stub", "G, B; info", grader))
    ev = make_ev()
    ev.not_examinable[(st_us, "cw")] = "not examinable (warm-up)"
    parts, _w, errors = CL.claims_table(ev, [99], partial=True)
    assert set(parts.verdict) == {CL.NOT_COMPUTED} and set(parts.symbol) == {GOLD, BTC, ""}
    assert len(errors) == 3 and all("escaped its part's guard" in e for e in errors)
    with pytest.raises(CL.MissingExtra, match="escaped its part's guard"):
        CL.claims_table(ev, [99])


def test_an_m_part_counts_a_script_that_is_not_examinable_as_not_holding():
    """8.1 class M: in claims 16 (its three parts and its pooled ones), 20, 21, 22 (b), 66 and 67 a script (or pair)
    whose row is not examinable counts as not holding, the reason in the note, and the claim keeps its other parts on
    that market; claim 22 (a)'s median, which needs all six, and claim 33's part of that timeframe cannot be tested."""
    claims_ = [16, 20, 21, 22, 33, 66, 67]
    base, _w, _e = CL.claims_table(make_ev(symbols=(GOLD, BTC)), claims_)
    ev = make_ev(symbols=(GOLD, BTC))
    vb = CL.vid_of(BTC, "vst")
    x2 = C.make_id(GOLD, "4H", C.FAMILY_OF["st"], C.MAIN_RULE["st"], "LS", "F0", "XT2", "S2")
    ks, kr = CL.vid_of(GOLD, "st", "K"), CL.vid_of(GOLD, "rmi", "K")
    for vid in (vb, x2, ks, kr):
        ev.not_examinable[(vid, "cw")] = "not examinable (data)"
    ev.not_examinable[(vb, "cw-a")] = "not examinable (data)"            # the halves have their own examinability
    parts, _w, errors = CL.claims_table(ev, claims_)
    assert not errors and "the claim" not in set(parts.part)
    assert set(zip(parts.claim, parts.symbol, parts.part)) == set(zip(base.claim, base.symbol, base.part))
    reason = f"{vb} is not examinable (data) on cw (3.5)"
    for n, s, part in ((16, BTC, "R > 0 in cw-a and in cw-b, all six"),
                       (16, BTC, "R without the five best > 0, all six"), (16, BTC, "R at x2.0 > 0, all six"),
                       (16, POOLED_GB, "pooled over gold and BTC: at least 37 trades, all six"),
                       (16, POOLED_GB, "pooled over gold and BTC: R > 0 on both markets, all six"),
                       (20, BTC, "R of 2025 flat or negative for at least 4 of 6"),
                       (21, BTC, "the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6"),
                       (22, BTC, "the longest losing streak >= 10, all six")):
        p = one(parts, n, s, part)
        f = json.loads(p["figures"])
        why = reason.replace("on cw ", "on cw-a ") if "cw-a" in part else reason
        assert "VST cannot be tested" in p["note"] and why in p["note"], (n, part)
        assert f["untestable"] == 1 and f["verdicts"]["VST"] is None and p["ours"] <= 5, (n, part)
        if f["need"] == 6:
            assert p["verdict"] == CL.NOT_HOLD, (n, part)
    assert one(parts, 22, BTC, "the median of the six win rates")["verdict"] == f"{CL.CANNOT} ({reason})"
    assert one(parts, 16, BTC, "R at x2.0 > 0, all six")["x2_same"].endswith("VST -")       # not read either
    assert CL._fixed(ev, vb) is None and CL._fixed(ev, CL.vid_of(BTC, "st")) is not None   # nor its fixed copy
    # claim 21: VST's best trades are not among the others'
    assert json.loads(one(parts, 21, BTC, "the five best trades overlap another script's, at least 3 of 5, for at "
                          "least 4 of 6")["figures"])["overlapping"]["VST"] == "-"
    # claim 67: the pair with gold's ST LS XT2 row does not hold, the other 31 are as they were
    p67, b67 = (one(t, 67, GOLD, "X0's R14 per year beats the other exit's in more than half of the pairs")
                for t in (parts, base))
    f67, g67 = json.loads(p67["figures"]), json.loads(b67["figures"])
    gone = [k for k, x in f67["verdicts"].items() if x is None]
    assert len(gone) == 1 and f67["untestable"] == 1 and f"{x2} is not examinable (data) on cw (3.5)" in p67["note"]
    assert {k: x for k, x in f67["verdicts"].items() if k not in gone} == {k: x for k, x in g67["verdicts"].items()
                                                                          if k not in gone}
    # claim 66: K(ST) (the stub's pair b) has no PF, so that pair does not hold; pair a is as it was
    assert one(parts, 66, GOLD, "(b) stub")["verdict"] == CL.NOT_HOLD
    assert f"{ks} is not examinable (data) on cw (3.5)" in one(parts, 66, GOLD, "(b) stub")["note"]
    assert one(parts, 66, GOLD, "(a) stub")["verdict"] == one(base, 66, GOLD, "(a) stub")["verdict"]
    # claim 33: K(RMI) (the stub's ADX20 row) is not examinable: that timeframe's part cannot be tested
    assert one(parts, 33, GOLD, "PF(ADX20) > PF(O50) on 4H")["verdict"] == \
        f"{CL.CANNOT} ({kr} is not examinable (data) on cw (3.5))"
    # gold's parts of the other claims are unchanged
    for n in (16, 20, 21, 22):
        for r in parts_of(parts, n, GOLD).to_dict("records"):
            assert r["verdict"] == one(base, n, GOLD, r["part"])["verdict"], (n, r["part"])
    # claim 20 with all six not examinable: 0 of 6 (class M), the reasons reported; on e1 the year is not inside
    for k in CL.SIX:
        ev.not_examinable[(CL.vid_of(GOLD, k), "cw")] = "not examinable (warm-up)"
    p20 = one(CL.claims_table(ev, [20])[0], 20, GOLD, "R of 2025 flat or negative for at least 4 of 6")
    assert p20["verdict"] == CL.NOT_HOLD and json.loads(p20["figures"])["untestable"] == 6
    assert all(f"{CL.vid_of(GOLD, k)} is not examinable (warm-up) on cw (3.5)" in p20["note"] for k in CL.SIX)
    e1 = make_ev(symbols=(GOLD, BTC), window="e1")
    assert one(CL.claims_table(e1, [20])[0], 20, GOLD, "R of 2025 flat or negative for at least 4 of 6")[
        "verdict"] == f"{CL.CANNOT} (2025 does not lie inside e1)"


def test_a_missing_row_in_the_market_by_market_retry_is_not_computed_on_its_market_or_stops_the_table():
    """A claim retried one market at a time (gold's V1H(ST) not examinable) whose row is missing from the results on
    the other market (BTC's V1H(ST)): gold cannot be tested, BTC is 'not computed' with the reason, and without
    partial the table stops naming it."""
    ev = make_ev(symbols=(GOLD, BTC))
    ev.not_examinable[(CL.vid_of(GOLD, "st", "V1H"), "cw")] = "not examinable (warm-up)"
    ev.res = ev.res[ev.res.vid != CL.vid_of(BTC, "st", "V1H")]
    ev._index()
    ev._samples = {}
    parts, words, errors = CL.claims_table(ev, [9], partial=True)
    assert one(parts, 9, GOLD, "the claim")["verdict"] == _why(CL.vid_of(GOLD, "st", "V1H"))
    nc = one(parts, 9, BTC, "not computed")
    assert nc["verdict"] == CL.NOT_COMPUTED and "has no cw row in the results" in nc["note"]
    assert len(errors) == 1 and errors[0].startswith("claim 9: BTCUSDm: ")
    w = dict(zip(words[words.claim == 9].symbol, words[words.claim == 9].word))
    assert w == {GOLD: CL.CANNOT, BTC: CL.NOT_COMPUTED}
    with pytest.raises(CL.MissingExtra, match="claim 9: BTCUSDm: "):
        CL.claims_table(ev, [9])


def test_the_e1_table_is_information_without_halves_or_the_claims_years():
    """8.1: after both freezes the same table on e1 is information; e1 has no halves (3.1) and holds none of the
    years 2022, 2024 and 2025, so those parts cannot be tested there."""
    ev = make_ev(symbols=(GOLD, BTC, "EURUSDm", "GBPUSDm", "USDJPYm"), window="e1")
    assert ev.windows == ("e1",) and ev.halves == () and ev.information
    parts, words, _e = CL.claims_table(ev, [1, 11, 16, 25, 29, 31, 45, 47, 64], partial=True)
    assert parts.information.all() and set(parts.window) == {"e1"}
    assert one(parts, 16, GOLD, "R > 0 in cw-a and in cw-b, all six")["verdict"] == (
        f"{CL.CANNOT} (e1 has no halves (3.1 defines cw-a and cw-b for cw only))")
    assert one(parts, 11, GOLD, "R of 2025 flat or negative")["verdict"] == f"{CL.CANNOT} (2025 does not lie inside e1)"
    assert one(parts, 31, BTC, "R of 2022 < 0")["verdict"].startswith(CL.CANNOT)
    assert one(parts, 1, GOLD, "R per trade")["verdict"] in (CL.HOLDS, CL.CONSISTENT, CL.NOT_HOLD)
    assert one(parts, 64, "+".join(CL.FX), "the three pairs pooled")["verdict"] != CL.NOT_COMPUTED
    assert words.information.all()
    with pytest.raises(ValueError, match="cw, and after both freezes on e1"):
        CL.Evidence3(Path("."), ev.res, ev.trades, pd.DataFrame(), {}, "dv")


def test_a_market_whose_e1_the_data_rule_cannot_examine_gets_cannot_be_tested_parts():
    """3.7: a window with fewer than half of its quarters kept is "not examinable (data)": each claim of that market
    (8.2's Markets column) cannot be tested there; the claim markets' claims are untouched."""
    ev = make_ev(symbols=(GOLD, BTC, "EURUSDm", "GBPUSDm", "USDJPYm"), window="e1")
    ev.untestable[BTC] = "BTCUSDm's e1 is not examinable (data) (3.7)"
    parts, words, _e = CL.claims_table(ev, [1, 30, 62, 64], partial=True)
    assert one(parts, 1, BTC, "the claim")["verdict"] == f"{CL.CANNOT} (BTCUSDm's e1 is not examinable (data) (3.7))"
    assert len(parts_of(parts, 1, GOLD)) == 1 and len(parts_of(parts, 30, BTC)) == 0      # claim 30: G; info
    assert len(parts_of(parts, 62, BTC)) == 1                                              # 62: BTC as information
    assert set(parts_of(parts, 64).symbol) == {"USDJPYm", "EURUSDm", "+".join(CL.FX)}
    assert CL._graded_markets("G; info") == (GOLD,) and CL._graded_markets("G (BTC: information)") == (GOLD, BTC)
    assert CL._graded_markets("info") == () and CL._graded_markets("B") == (BTC,)


def test_the_trade_sets_leave_out_the_trades_that_hold_a_flagged_bar_or_cross_a_hole():
    """3.7 and 6.11: a trade holds a flagged bar when one opens inside [its entry, its exit] (an exit at the window's
    end, 60 s after its last bar opened); a trade is across a hole when it enters before its end and exits after its
    start; the parts are recomputed without them for the markets that have one."""
    tr = pd.DataFrame({"entry_time": pd.to_datetime([0, 100, 200], unit="s", utc=True),
                       "exit_time": pd.to_datetime([60, 160, 260], unit="s", utc=True),
                       "reason": ["signal", "stop", "end"]})
    assert list(CL.holds_flagged(tr, np.array([60]))) == [True, False, False]
    assert list(CL.holds_flagged(tr, np.array([100]))) == [False, True, False]
    assert list(CL.holds_flagged(tr, np.array([260]))) == [False, False, False]     # after an end exit's last bar
    assert list(CL.holds_flagged(tr, np.array([200]))) == [False, False, True]
    assert list(CL.across_holes(tr, np.array([[30, 40], [150, 170]]))) == [True, True, False]
    assert list(CL.across_holes(tr, np.array([[60, 100]]))) == [False, False, False]
    ev = make_ev()
    v = CL.vid_of(FX, "vst")
    t0 = trades_frame(v, "cw", 1.0, default_spec(v))
    inside = int(S.s_of(t0.entry_time.iloc[3])) + 60
    ev.flagged[FX] = np.array([inside], np.int64)
    evf = ev.with_trades_set(CL.NO_FLAGGED)
    assert evf.affected() == [FX] and ev.affected() == []
    pf, _w, _e = CL.claims_table(evf, [64], partial=True)
    R = t0.r.drop(index=3).to_numpy()
    assert one(pf, 64, FX, "EURUSDm PF")["ours"] == pytest.approx(R[R > 0].sum() / -R[R < 0].sum())
    assert one(pf, 64, FX, "EURUSDm PF")["trades_set"] == CL.NO_FLAGGED
    g = CL.vid_of(GOLD, "st")
    t1 = trades_frame(g, "cw", 1.0, default_spec(g))
    ev.holes = {GOLD: np.array([[int(S.s_of(t1.entry_time.iloc[0])) + 600, int(S.s_of(t1.entry_time.iloc[0])) + 900]])}
    evh = ev.with_trades_set(CL.NO_HOLES)
    assert evh.affected() == [GOLD]
    assert evh.sample(g).n_all == ev.sample(g).n_all - 1
    lst = CL.flagged_list(ev)
    assert v in set(lst.vid) and set(lst.vid.str.split("|").str[0]) == {FX}       # every FX row shares the times
    assert set(lst.cost) == {1.0, 2.0} and list(lst.columns) == list(CL.FLAGGED_COLUMNS)


def test_claims_md_marks_an_information_word_in_the_graded_columns():
    """CLAIMS.md's verdict table: gold and BTC are graded on cw, but claim 62's BTC figures are information (8.2), so
    its BTC word says so (claims_words.csv's information column); claim 53 has no verdict."""
    ev = make_ev(symbols=(GOLD, BTC))
    parts, words, _e = CL.claims_table(ev, [1, 53, 62], partial=True)
    info = {(int(r.claim), r.symbol): bool(r.information) for r in words.itertuples(index=False)}
    assert info[(62, BTC)] and not info[(62, GOLD)] and not info[(1, BTC)]
    md = CL.claims_md(parts, words, None, None, pd.DataFrame(columns=list(CL.PART_COLUMNS)),
                      pd.DataFrame(columns=list(CL.FLAGGED_COLUMNS)), [], [])

    def cells(n):
        line = next(x for x in md.splitlines() if x.startswith(f"| {n} | "))
        return line[2:-2].split(" | ")
    c62, c53, c1 = cells(62), cells(53), cells(1)
    assert c62[3].endswith(" (information)") and not c62[2].endswith("(information)")
    assert c53[2] == c53[3] == CL.NO_VERDICT
    assert "(information)" not in c1[2] + c1[3]
    assert "BTC (BTCUSDm): **" in md and "** (information)" in md


def test_the_claim_rows_tables_per_market_in_r():
    """7.11 ('The claims get R-based tables per market') and 6.11: every claim row of every market (V and K of ST and
    the six; V1H and VLO on gold and BTC) on cw and its halves, in R, its figures those of its trades (x2.0's and the
    fixed-trade copy's beside); a row not examinable on a window gets its word and no figures (3.5); the tables again
    without the trades that hold a flagged bar for the market that has one (information), and CLAIMS.md's section."""
    ev = make_ev()
    us_ps = CL.vid_of("USTECm", "ps")
    ev.not_examinable[(us_ps, "cw-a")] = "not examinable (warm-up)"
    v = CL.vid_of(FX, "vst")
    t0 = trades_frame(v, "cw", 1.0, default_spec(v))
    ev.flagged[FX] = np.array([int(S.s_of(t0.entry_time.iloc[3])) + 60], np.int64)
    t = CL.market_tables(ev)
    assert list(t.columns) == list(CL.TABLE_COLUMNS)
    base = t[t.trades_set == CL.ALL_TRADES]
    for s, n_rows in ((GOLD, 28), (BTC, 28)) + tuple((m, 14) for m in S.CLAIM_SYMBOLS):
        g = base[base.symbol == s]
        assert len(g) == 3 * n_rows and set(g.window) == {"cw", "cw-a", "cw-b"}, s
    assert set(base[base.symbol == GOLD].row) == {f"{w}({x})" for w in ("V", "K", "V1H", "VLO")
                                                  for x in ("ST",) + SIX_NAMES}
    assert set(base[base.symbol == FX].row) == {f"{w}({x})" for w in ("V", "K") for x in ("ST",) + SIX_NAMES}
    ap = pytest.approx
    g = CL.vid_of(GOLD, "st")
    for w in ("cw", "cw-a", "cw-b"):
        r = base[(base.vid == g) & (base.window == w)].iloc[0]
        R = trades_frame(g, w, 1.0, default_spec(g)).r.to_numpy()
        R2 = trades_frame(g, w, 2.0, default_spec(g)).r.to_numpy()
        yrs = WINDOW_YEARS[w]
        assert r.trades == len(R) and r.pf == ap(R[R > 0].sum() / -R[R < 0].sum()) and r.win_rate == ap((R > 0).mean())
        assert (r.r_per_trade, r.r_total, r.r_per_year) == (ap(R.mean()), ap(R.sum()), ap(R.sum() / yrs))
        assert r.r_per_year_x2 == ap(R2.sum() / yrs) and r.x2_same == ap(0.9) and r.row == "V(ST)"
        assert math.isnan(r.flagged_trades) and math.isnan(r.hole_trades)           # none given to this evidence
        assert r.fixed_x2 == ap((R - 0.03).sum() / yrs) if w == "cw" else math.isnan(r.fixed_x2)
    bad = base[(base.vid == us_ps) & (base.window == "cw-a")].iloc[0]
    assert bad.examinable == "not examinable (warm-up)" and math.isnan(bad.trades) and math.isnan(bad.pf)
    nf = t[t.trades_set == CL.NO_FLAGGED]
    assert set(nf.symbol) == {FX} and not len(t[t.trades_set == CL.NO_HOLES])
    a = base[(base.vid == v) & (base.window == "cw")].iloc[0]
    b = nf[(nf.vid == v) & (nf.window == "cw")].iloc[0]
    assert a.flagged_trades == 1 and b.trades == a.trades - 1
    md = "\n".join(CL.tables_md(t))
    assert "## The claim rows per market (6.11, 7.11; in R)" in md and "### Gold (XAUUSDm)\n" in md
    assert "### EURUSD (EURUSDm), without the trades that hold a flagged bar (information)" in md
    assert "No claim row has such a trade" in md and "not examinable (warm-up)" in md


def test_an_extras_row_must_be_of_its_claim_its_market_and_its_window():
    """The extras' rows: of their claim, of the market of the pass and of a window of the evidence, their start and
    end inside it (ClaimWindowError, as study 2's CLAIM_RULE); an extra that asks for another market's context in a
    pass breaks the protocol (the claims hold one market at a time)."""
    def row(**kw):
        return {"claim": 12, "part": "x", "symbol": GOLD, "window": "cw", "class": "E", "holds": True, **kw}
    ev = make_ev(symbols=(GOLD,))
    for bad, err in ((row(start="2020-12-15"), CL.ClaimWindowError), (row(end="2026-11-02"), CL.ClaimWindowError),
                     (row(symbol=BTC), CL.ClaimError), (row(window="e1"), CL.ClaimError),
                     (row(claim=13), CL.ClaimError)):
        mods = {"st": SimpleNamespace(claim12=lambda e, _r=bad: [_r])}
        e2 = make_ev(symbols=(GOLD,), modules=mods)
        with pytest.raises(err):
            CL.run_extras(e2, GOLD, [12])
    ok = CL.normalize_extra(ev, row(start="2021-01-01", end="2026-11-01", information=True), 12, "st", "claim12", GOLD)
    assert ok["source"] == "tradeiq3_rules_st.claim12" and ok["information"] and not ok["in_word"]
    view = ev.only(GOLD)
    assert view.symbols == (GOLD,) and view.windows == ("cw",) and view.span("cw", GOLD) == S.window_span3("cw", GOLD)
    with pytest.raises(CL.ClaimError, match="one market at a time"):
        view.context(BTC)
    with pytest.raises(CL.ClaimError, match="no markets"):
        view.context(GOLD)
    seen = {}
    e3 = make_ev(symbols=(GOLD,), modules={"smb": SimpleNamespace(claim56=lambda e, draws=1000: seen.setdefault(
        "draws", draws) and [])}, )
    e3.draws = 7
    CL.run_extras(e3, GOLD, [56])
    assert seen == {"draws": 7}


# ───────────────────────────── the stub study: the claims end to end ─────────────────────────────

def test_the_claims_refuse_before_both_freezes(reference, tmp_path, monkeypatch):
    """3.4 and 3.6: the claims are computed with the exam, after both freezes: with round 2 not frozen they refuse,
    although cw lies inside the open span, and so does the command line."""
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    (tmp_path / "round2" / "FINALISTS.md.sha256").unlink()
    with pytest.raises(S.SealedError, match="runs only after both freezes"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    assert not (d / CL.CLAIMS_MD).exists()
    assert CL.main(["claims", "--study-dir", str(d), "--rules", __file__]) == 2


def test_the_claims_read_only_runs_files_as_finalists_md_froze_them(reference, tmp_path, monkeypatch):
    """A file the claims read that FINALISTS.md does not record, or whose sha256 differs, stops them."""
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    with open(d / D.RESULTS_FILE, "a", encoding="utf-8") as fh:
        fh.write("\n")
    with pytest.raises(CL.ClaimInputsError, match="results_run.csv: its sha256 differs"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, log=quiet)
    d2 = tmp_path / "study2"
    shutil.copytree(reference.dir, d2, ignore=shutil.ignore_patterns(D.PARTS))
    freeze(d2, tmp_path / "round2", names=[n for n in INPUTS if n != D.trades_file("cw-b")])
    monkeypatch.setattr(S, "STUDY_DIR", d2)
    with pytest.raises(CL.ClaimInputsError, match="trades_cw-b.csv.gz: FINALISTS.md records no sha256"):
        CL.claims(d2, MODULES, COUNTS, loader=LOADER, log=quiet)


def test_the_claims_require_data_mds_rows_and_runs_as_finalists_md_recorded_them(reference, tmp_path, monkeypatch):
    """3.5 and 3.7 on the claims: data_rows.csv (and with e1 data_runs.csv) are read wherever FINALISTS.md records
    them, so one that is recorded but missing stops the claims instead of leaving every row examinable and e1 one
    run; on the study folder both are required; a market with no e1 line in data_runs.csv, or a claim row with no line
    in data_rows.csv, stops them (DataOrderError, as the exam does)."""
    rows, runs = DATA.FILES["rows"], DATA.FILES["runs"]
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    assert CL.data_files(d, True) == [rows, runs] and CL.data_files(d, False) == [rows]
    (d / runs).unlink()
    assert CL.data_files(d, True) == [rows, runs]                          # FINALISTS.md records it
    with pytest.raises(CL.ClaimInputsError, match="data_runs.csv: missing"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, partial=True, numbers=[1], boot=50, log=quiet)
    (d / rows).unlink()
    with pytest.raises(CL.ClaimInputsError, match="data_rows.csv: missing"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, partial=True, numbers=[1], e1=False, boot=50, log=quiet)
    monkeypatch.setattr(D, "REAL_STUDY_DIR", d)
    with pytest.raises(D.DataOrderError, match="data_rows.csv"):
        CL.data_files(d, False)
    w = tmp_path / "data"
    w.mkdir()
    write_runs(w, symbols=(BTC,))
    with pytest.raises(D.DataOrderError, match="XAUUSDm e1: not in DATA.md's data_runs.csv"):
        CL.runs_of(w, GOLD, "e1")
    assert len(CL.runs_of(w, BTC, "e1")[0]) == 2
    pd.DataFrame([{"vid": "a", "window": "cw", "examinable": "True", "reason": "", "word": ""}]).to_csv(w / rows,
                                                                                                     index=False)
    with pytest.raises(D.DataOrderError, match="1 claim rows have no line in DATA.md's data_rows.csv"):
        CL.not_examinable(w, ("cw",), need=[("a", "cw"), ("b", "cw")])
    assert CL.not_examinable(w, ("cw",), need=[("a", "cw")]) == {}


def test_the_claims_refuse_other_code_unless_allowed(reference, tmp_path, monkeypatch):
    """7.5 item 3, as for exam and accounts: other result code than run_info.csv's stops the claims, unless
    allow_code_change; the differences then go into CLAIMS.md."""
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    info = pd.read_csv(d / D.INFO_FILE, dtype=str, keep_default_na=False)
    col = "blob tradeiq2_market.py"
    info[col] = "0" * 40
    info.to_csv(d / D.INFO_FILE, index=False)
    freeze(d, tmp_path / "round2")
    with pytest.raises(D.CodeChangedError, match="tradeiq2_market.py"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, numbers=[1], partial=True, log=quiet)
    out = CL.claims(d, MODULES, COUNTS, loader=LOADER, numbers=[1], partial=True, allow_code_change=True, e1=False,
                    boot=50, log=quiet)
    assert out["stale"] == ["tradeiq2_market.py"]
    assert "allow-code-change" in (d / CL.CLAIMS_MD).read_text() and "tradeiq2_market.py" in (
        d / CL.CLAIMS_MD).read_text()


def test_the_claims_end_to_end_on_the_stub_study(claimed):
    """The files, one market at a time with the extras' protocol, the not-computed extras named, the claim words."""
    d, out = claimed.dir, claimed.out
    for f in (CL.CLAIMS_CSV, CL.CLAIMS_E1_CSV, CL.WORDS_CSV, CL.TABLES_CSV, CL.FLAGGED_CSV, CL.RESULTS_E1,
              CL.TRADES_E1, CL.CLAIMS_MD):
        assert (d / f).exists(), f
    parts = pd.read_csv(d / CL.CLAIMS_CSV)
    assert sorted(set(parts.claim)) == list(range(1, 69)) and list(parts.columns) == list(CL.PART_COLUMNS)
    assert parts[parts["class"] == "F"].boundary.dropna().isin([0.0, 0.5, 1.0]).all()
    # the claim rows' tables (7.11): run's own figures for every row on cw; e1's rows after both freezes
    tb = pd.read_csv(d / CL.TABLES_CSV, keep_default_na=True)
    res = D.read_results(d)
    for vid in (CL.vid_of(GOLD, "st"), CL.vid_of(BTC, "smb", "V1H"), CL.vid_of(FX, "ps", "K")):
        r0 = res[(res.vid == vid) & (res.window == "cw")].iloc[0]
        t0 = tb[(tb.vid == vid) & (tb.window == "cw") & (tb.trades_set == CL.ALL_TRADES)].iloc[0]
        assert t0.trades == r0.trades and t0.pf == pytest.approx(float(r0.pf_r), rel=1e-12), vid
        assert t0.win_rate == pytest.approx(float(r0.win_rate_r) / 100.0, rel=1e-12), vid
        assert (t0.r_per_trade, t0.r_per_year, t0.r_per_year_x2, t0.x2_same) == (
            pytest.approx(float(r0.r_per_trade), rel=1e-12), pytest.approx(float(r0.r_per_year), rel=1e-12),
            pytest.approx(float(r0.r_per_year_x2), rel=1e-12), pytest.approx(float(r0.x2_same_x2), rel=1e-12)), vid
    assert set(tb[tb.window == "e1"].symbol) == {GOLD, BTC, FX}
    assert tb[(tb.vid == UNEXAMINABLE_E1) & (tb.window == "e1")].examinable.tolist() == ["not examinable (data)"]
    assert set(tb[tb.symbol == FX].window) == {"cw", "cw-a", "cw-b", "e1"}
    notes = " ".join(str(x) for x in parts[parts.verdict == CL.NOT_COMPUTED].note)
    for name in ("claim26", "claim27", "claim42", "claim48", "claim55", "claim56", "claim57"):
        assert f"has none of {name}" in notes, name
    assert "its extra claim49 was not run" in notes                       # its market, USDJPYm, is not in the stub
    assert "claim 67" in " ".join(out["errors"]) or (parts[parts.claim == 67].verdict == CL.NOT_COMPUTED).all()
    c12 = parts[parts.claim == 12]
    assert set(c12.symbol) == {GOLD, BTC} and set(c12.source) == {"tradeiq3_rules_st.claim12"}
    assert set(parts[(parts.claim == 58)].symbol) == {BTC}
    assert not parts[(parts.claim == 58) & (parts.part == "flips (tick volume)")].in_word.any()
    # one market at a time; cw first, then e1 where it is one run (BTC's e1 is split by the data rule)
    calls = claimed.calls
    assert [c[:3] for c in calls] == [("claim12", (GOLD,), ("cw",)), ("claim12", (GOLD,), ("e1",)),
                                      ("claim12", (BTC,), ("cw",)), ("claim58", (BTC,), ("cw",))]
    assert all(c[3] == "Context3" and c[4] == END_S for c in calls)
    e1 = pd.read_csv(d / CL.CLAIMS_E1_CSV)
    split = e1[(e1.claim == 12) & (e1.symbol == BTC)]
    assert len(split) == 1 and "the data rule splits e1 into runs" in split.verdict.iloc[0]
    assert e1.information.all()
    words = pd.read_csv(d / CL.WORDS_CSV)
    assert {"cw", "e1"} <= set(words.window)
    w1 = words[(words.claim == 1) & (words.window == "cw") & (words.trades_set == CL.ALL_TRADES)]
    assert set(w1.symbol) == {GOLD, BTC}
    md = (d / CL.CLAIMS_MD).read_text()
    assert "## The claim rows per market (6.11, 7.11; in R)" in md and "### EURUSD (EURUSDm) (information)" in md
    assert "## Not computed" in md and "tradeiq3_rules_ppst has none of claim26" in md
    assert "BTCUSDm: e1 is scored on 2 runs (the data rule (3.7))" in md
    assert f"BTCUSDm: 1 claim rows are not examinable on e1 (3.5; data_rows.csv) and are not run there: " \
           f"{UNEXAMINABLE_E1} (not examinable (data))" in md


def test_the_fixed_trade_x2_figure_is_the_shims_on_the_re_executed_x1_run(claimed):
    """4.3: V(ST) on gold's cw re-executed at x1.0 through its module and the shim, then the shim's fixed_x2_trades:
    claim 7's figure beside the x2.0 run's is R per year of those trades; x2_same is run's x2.0 row's."""
    mk = LOADER(GOLD, D.RUN_END)
    ctx = S.Context3(mk)
    v = [x for x in stub_rows(GOLD, "st") if x.id == CL.vid_of(GOLD, "st")][0]
    a, z = S.window_span3("cw", GOLD)
    r = S.run_exec3(mk, build(v, ctx), a, z, 1.0)
    fx = S.fixed_x2_trades(r)
    years = WINDOW_YEARS["cw"]
    parts = claimed.out["parts"]
    p = one(parts, 7, GOLD, "R per year at x2.0")
    assert p["fixed_x2"] == pytest.approx(float(fx.r.sum()) / years, rel=1e-12)
    res = D.read_results(claimed.dir)
    row = res[(res.vid == v.id) & (res.window == "cw")].iloc[0]
    assert p["ours"] == pytest.approx(float(row["r_per_year_x2"]), rel=1e-12)
    assert p["x2_same"] == f"ST {float(row['x2_same_x2']):.3f}"
    assert one(parts, 1, GOLD, "R per trade")["ours"] == pytest.approx(float(row["r_per_trade"]), rel=1e-12)
    assert one(parts, 3, GOLD, "PF")["ours"] == pytest.approx(float(row["pf_r"]), rel=1e-12)
    assert one(parts, 5, GOLD, "early_losers")["ours"] == pytest.approx(float(row["early_losers"]), rel=1e-12)


def test_the_flagged_bars_and_holes_are_listed_and_the_tables_shown_without_them(claimed):
    """6.11 and 3.7: the claim rows' trades that hold one of EURUSDm's five flagged bars are listed (the shim's
    flagged_trades counts agree, checked by the claims), and the parts are shown again without them; gold's and BTC's
    trades across holes.csv's holes the same way."""
    d = claimed.dir
    fl = pd.read_csv(d / CL.FLAGGED_CSV)
    assert len(fl) and set(fl.vid.str.split("|").str[0]) == {FX}
    res = D.read_results(d)
    cw = res[(res.window == "cw") & (res.symbol == FX)]
    assert int(cw.flagged_trades.sum()) == int(((fl.window == "cw") & (fl.cost == 1.0)).sum()) > 0
    parts = pd.read_csv(d / CL.CLAIMS_CSV)
    assert {CL.NO_FLAGGED, CL.NO_HOLES} <= set(parts.trades_set)
    assert set(parts[parts.trades_set == CL.NO_FLAGGED].symbol.str.split("+").explode()) & {FX}
    assert set(parts[parts.trades_set == CL.NO_HOLES].symbol) <= {GOLD, BTC, "+".join(S.SYMBOLS)}
    assert not (parts[parts.trades_set != CL.ALL_TRADES].source.str.startswith("tradeiq3_rules")).any()
    md = (d / CL.CLAIMS_MD).read_text()
    assert "## The trades that hold a flagged bar (3.7, 6.11)" in md and FX in md
    # 6.11: each claim-row table again without them (claims_tables.csv)
    tb = pd.read_csv(d / CL.TABLES_CSV)
    allt, nf = tb[tb.trades_set == CL.ALL_TRADES], tb[tb.trades_set == CL.NO_FLAGGED]
    assert set(nf.symbol) == {FX}
    assert int(allt[(allt.symbol == FX) & (allt.window == "cw")].flagged_trades.sum()) == int(cw.flagged_trades.sum())
    hit = allt[(allt.symbol == FX) & (allt.flagged_trades > 0)]
    assert len(hit)
    for r in hit.itertuples(index=False):
        x = nf[(nf.vid == r.vid) & (nf.window == r.window)].iloc[0]
        assert x.trades == r.trades - r.flagged_trades, (r.vid, r.window)
    assert set(tb[tb.trades_set == CL.NO_HOLES].symbol) <= {GOLD, BTC}
    assert "without the trades that hold a flagged bar (information)" in md


def test_e1_runs_the_claim_rows_on_the_data_rules_runs(claimed):
    """8.1 and 6.11: the claim rows on e1 (gold, BTC and EURUSDm) at the three costs, in run's formats; BTC's e1 on the
    two runs the data rule leaves (its years their length); e1's parts are information and its halves' cannot be
    tested."""
    d = claimed.dir
    r1 = D.read_results(d, CL.RESULTS_E1)
    assert set(r1.window) == {"e1"} and set(r1.symbol) == {GOLD, BTC, FX}
    assert len(r1) == N_ROWS - 1 and UNEXAMINABLE_E1 not in set(r1.vid)               # 3.5: not run on e1
    assert {"net_x15", "r_per_year_x2", "x2_same_x2", "status", "matched"} <= set(r1.columns)
    a, z = S.window_span3("e1", BTC)
    runs = S.kept_runs3(a, z, BTC_E1_DEFICIENT)
    years = sum(S.s_of(y) - S.s_of(x) for x, y in runs) / DAY / S.YEAR_DAYS
    assert r1[r1.symbol == BTC].years.unique() == pytest.approx([years])
    assert r1[r1.symbol == GOLD].years.unique() == pytest.approx([WINDOW_YEARS["e1"]])
    t1 = pd.read_csv(d / CL.TRADES_E1)
    assert list(t1.columns) == list(D.TRADE_COLS) and set(t1.window) == {"e1"} and set(t1.cost) == {1.0, 1.5, 2.0}
    pe = claimed.out["parts_e1"]
    assert pe.information.all() and set(pe.window) == {"e1"}
    assert "e1 has no halves" in one(pe, 29, GOLD, "PF(cw-a)")["verdict"]
    assert not math.isnan(one(pe, 7, GOLD, "R per year at x2.0")["fixed_x2"])


def test_e1_leaves_out_a_row_that_is_not_examinable_there(claimed):
    """3.5: BTC's V1H(VST) is not examinable (data) on e1 (data_rows.csv): it is not run there, and claim 68 on BTC's
    e1 counts VST as not holding, with the reason (8.1, class M)."""
    pe = claimed.out["parts_e1"]
    m = one(pe, 68, BTC, "PF(4H) > PF(1H) for at least 4 of the six")
    assert f"{UNEXAMINABLE_E1} is not examinable (data) on e1 (3.5)" in m["note"] and "VST cannot be tested" in m["note"]
    assert one(pe, 68, GOLD, "PF(4H) > PF(1H) for at least 4 of the six")["note"].count("cannot be tested") == 0
    assert DATA.FILES["rows"] in claimed.out["inputs"]


def test_a_re_execution_that_differs_from_runs_trades_stops_the_claims(reference, tmp_path, monkeypatch):
    """4.3's re-execution is checked trade for trade against run's trades file: a file changed after run (FINALISTS.md
    re-hashed so that only this check can see it) stops the claims."""
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    f = d / D.trades_file("cw")
    tr = pd.read_csv(f, float_precision="round_trip", dtype={"vid": str})
    i = tr.index[(tr.vid == CL.vid_of(GOLD, "st")) & (tr.cost == 1.0)][0]
    tr.loc[i, "r"] = tr.loc[i, "r"] + 0.5
    tr.to_csv(f, index=False, compression={"method": "gzip", "mtime": 0})
    freeze(d, tmp_path / "round2")
    with pytest.raises(CL.ClaimInputsError, match=r"re-executed by the claims at x1.0, differs .* \(r\)"):
        CL.claims(d, MODULES, COUNTS, loader=LOADER, partial=True, boot=50, log=quiet)


def test_the_command_line_runs_the_claims_and_refuses_test_options_on_the_study_folder(reference, tmp_path,
                                                                                    monkeypatch):
    """``tradeiq3_claims.main(['claims', ...])``, as the driver hands it over: on a stub folder with --rules; --rules
    needs --study-dir; the study folder takes the plan's numbers only."""
    d = frozen_copy(reference, tmp_path / "study", tmp_path / "round2", monkeypatch)
    assert CL.main(["claims", "--study-dir", str(d), "--rules", __file__, "--partial", "--no-e1", "--boot", "50",
                    "--draws", "3"]) == 0
    assert (d / CL.CLAIMS_MD).exists() and not (d / CL.CLAIMS_E1_CSV).exists()
    assert CL.main(["claims", "--rules", __file__]) == 2
    monkeypatch.setattr(D, "REAL_STUDY_DIR", d)
    with pytest.raises(D.StudyFolderError, match="boot=50"):
        CL._refuse_claim_options(d, 50, 1000, None)
    with pytest.raises(D.StudyFolderError, match="a subset of the claims"):
        CL._refuse_claim_options(d, CL.BOOT, CL.SKIP_DRAWS, [1])
    CL._refuse_claim_options(tmp_path, 50, 3, [1])                     # another folder takes them
    assert CL.main(["claims", "--study-dir", str(d), "--rules", __file__]) == 2


# ───────────────────────────── the real modules' names (a subprocess: nothing is run) ─────────────────────────────

def test_the_real_rule_modules_have_every_extra_and_grader_the_claims_call():
    """In a subprocess (importing the real rule modules attaches their series to the shared registry): every extra and
    grader of EXTRAS and GRADERS exists under its name, the extras take the evidence (claim56 its draws too), and the
    rows the claims read on gold and BTC (claims 33, 66, 67's included) are rows of the real grid. Nothing is
    executed and no market is loaded."""
    code = (
        "import inspect, json\n"
        "from backtesting.research import tradeiq3 as D, tradeiq3_claims as CL\n"
        "mods = D.find_modules()\n"
        "grid, pairs = D.checked_grid(mods)\n"
        "ids = set(grid.vid)\n"
        "need = {s: CL.claim_vids(s, mods, sorted(CL.CLAIMS)) for s in ('XAUUSDm', 'BTCUSDm', 'EURUSDm', 'USTECm')}\n"
        "sig = {n: list(inspect.signature(CL.extra_fn(mods, n)).parameters) for n in CL.EXTRAS}\n"
        "print(json.dumps({'missing': CL.missing_extras(mods), 'absent': {s: [v for v in vs if v not in ids]\n"
        "                  for s, vs in need.items()}, 'n': {s: len(vs) for s, vs in need.items()}, 'sig': sig}))\n")
    p = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(ROOT), capture_output=True, text=True,
                       timeout=600, env={**__import__("os").environ, "PYTHONPATH": str(ROOT)})
    assert p.returncode == 0, p.stderr[-3000:]
    got = json.loads(p.stdout.strip().splitlines()[-1])
    assert got["missing"] == []
    assert all(v == [] for v in got["absent"].values()), got["absent"]
    assert got["n"]["XAUUSDm"] > 100 and got["n"]["EURUSDm"] == 14
    assert all(s[0] == "ev" for s in got["sig"].values()) and "draws" in got["sig"]["claim56"]


# ───────────────────────────── the static scan ─────────────────────────────

def test_the_claims_module_and_its_tests_pass_the_static_scan():
    """PREREG 3.3: the claims load and score only through the shim's guarded entry points; nothing of studies 1-3 or
    of the shim is assigned (tests/test_tradeiq3_static.py's scan of this module and this file)."""
    for rel in ("backtesting/research/tradeiq3_claims.py", "tests/test_tradeiq3_claims.py"):
        assert STATIC.scan(rel).findings == [], rel
