"""
Study 4's shared rule machinery (``backtesting/research/tradeiq3_rules_common.py``): the row ids, families and
statuses (PREREG 6, 7.1, 7.2), the shared builders and the counts (6, 6.11, 6.12), the video's protocol
``signal_exec`` with every exit and stop token (4.2, 4.5, 5.5), what the shim reads for R14 and the event counts (4.4,
4.6), the series registry of the warm-up rule (3.5), the truncation test (7.5 item 2) and the words.

(a) Ids, families, statuses and the token checks, from the plan's text (restated here); 7.10's transfer rows and 7.6's
    matched Supertrend row as a Variant.
(b) The builders: the base set (38 rows = 5.4's CF on 1H, 4H, 1D), the C1 extras (8), the exit variants (12 / 16),
    the SA rows, the claim rows (6.11), the video's rows (V, K, V1H and VLO on gold and BTC; on a claim market V and K,
    its claim rows); the counts per module and status add up to 6.12's totals (672 / 678 rows; Hull is not tested,
    6.9), and ST's 76 rows pass the grid's check once its extras are added.
(c) ``signal_exec`` on synthetic markets (``tradeiq2_market.Context``, hand-made events): what it hands the harness,
    token by token, and what it drops before the harness (no ATR(14), no SA stop, no plan level).
(d) Execution through the shim (``tradeiq3_market.run_exec3`` and ``scores3`` on a synthetic ``TMarket3`` in its
    ``Context3``): reversal at the same open, same-side events busy, a candidate without a positive ATR(14) (none, or
    0) opening nothing and making nothing busy, LO, the filter never closing, XTL's first level at bar e + 1 and a
    crossed level as a market exit, XAT's wrong-side count on LS and LO rows (``score_inputs``), R14 and the events
    equal to the shim's, and one row of every exit and stop token run and scored at x1.0, x1.5 and x2.0.
(e) The series registry: 3.5's table (every row's W and merge flag), ``reads_of``, the filters' series names
    (``tradeiq3_filters.series_of``), the compute functions (causal, run B from a later bar, equal to the filters'
    masks), the compute protocol's keywords (close times, timeframe, symbol, the market's tick) and PS's pattern on
    it, and FS's ``compute_ctx`` with its first ready bar F and its run B on a late-start market.
(f) The truncation test: causal rules pass; a planted one-bar-peek rule is caught; without values a failure says only
    that it failed; FS's week-closing bars on gold (the trading schedule taken as known, reading 17) are found and
    skipped; ``cut_market``'s late start.
(g) The words; (h) no loader or scorer of studies 1-2 is called here (PREREG 3.3).

Synthetic markets only (PREREG 3.3): no store, no Binance file. They start on 2021-03-01, inside study 4's open span
[2021-01-01, 2026-11-13) and before the hold-out starts of studies 1 and 2 (2024-07-01), so every guard passes.
"""

from __future__ import annotations

import ast
import importlib
import json
from pathlib import Path

import numpy as np
import pytest

from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq2_rules_ha as H
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_at as AT
from backtesting.research import tradeiq3_ind_pmax as PM
from backtesting.research import tradeiq3_ind_st as ST
from backtesting.research import tradeiq3_rules_common as C

DAY = 86400
T0 = M.s_of("2021-03-01")                     # a Monday, 00:00 UTC
NAN = float("nan")
ROOT = Path(__file__).resolve().parents[1]


# ───────────────────────────── synthetic markets ─────────────────────────────

def walk(days, seed, start=T0, weekends=False, symbol="XAUUSDm", sp=0.2, drop=()):
    """M1 bars of a random walk on swings of about 23, 4.3 and 0.9 days (so that the trend rules flip on every
    timeframe, 20-80 times on 1H and 4H over 40-120 days, and lines change sides); ``weekends``: shut from Friday 21:00
    to Sunday 23:00 UTC as gold is (each Sunday stub merges into Monday's 1D bar); ``drop``: (start, end) spans of UTC
    seconds without bars (a holiday, a short day); tick counts 1-59."""
    rng = np.random.default_rng(seed)
    t = int(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7
        tod = t % DAY
        t = t[~(((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600)))]
    for a, z in drop:
        t = t[(t < a) | (t >= z)]
    n = len(t)
    x = (t - t[0]) / DAY
    c = (2000.0 + 60.0 * np.sin(2 * np.pi * x / 23.0) + 25.0 * np.sin(2 * np.pi * x / 4.3)
         + 8.0 * np.sin(2 * np.pi * x / 0.9) + np.cumsum(rng.normal(0.0, 0.12, n)))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.3, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.3, n))
    return M.TMarket2(symbol, {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, sp),
                               "n": rng.integers(1, 60, n).astype(np.float64)})


def flat(hours, p=100.0, sp=0.02, symbol="XAUUSDm"):
    """Continuous M1 bars from T0 at one price (high p + 0.02, low p - 0.02): 1H bar b holds minutes 60b .. 60b + 59, a
    decision at its close fills at minute 60 (b + 1); ATR(14) of 1H is 0.04 from bar 13, so S2 = 0.08 and no stop is
    reached (a long fills at p + sp, its stop below p - 0.02; a short's above p + 0.04)."""
    k = 60 * hours
    o = np.full(k, p)
    return M.TMarket2(symbol, {"t": T0 + 60 * np.arange(k, dtype=np.int64), "o": o, "h": o + 0.02, "l": o - 0.02,
                               "c": o.copy(), "spread_mean": np.full(k, sp), "n": np.ones(k)})


def events(n, buys=(), sells=()):
    b, s = np.zeros(n, bool), np.zeros(n, bool)
    b[list(buys)] = True
    s[list(sells)] = True
    return b, s


@pytest.fixture(scope="module")
def gold():
    return M.Context(walk(40, 3))


@pytest.fixture(scope="module")
def flat_ctx():
    return M.Context(flat(80))


@pytest.fixture(scope="module")
def gold400():
    """400 days of gold-like sessions: long enough for every row of study 2's dashboard (FS) to be ready."""
    return walk(400, 52, weekends=True)


def vid(symbol, tf, family, rule, side="LS", filt="F0", exit="X0", stop="S2"):
    return "|".join((symbol, tf, family, rule, side, filt, exit, stop))


# ───────────────────────────── (a) ids, families, statuses ─────────────────────────────

def test_a_ids_round_trip_and_refuse_tokens_outside_the_plan():
    k1 = C.make_id("XAUUSDm", "4H", "ST", "ST", "LS", "E200", "X0", "S2")
    assert k1 == "XAUUSDm|4H|ST|ST|LS|E200|X0|S2"                     # PREREG 6: "... is K1"
    assert C.parse_id(k1) == C.RowId("XAUUSDm", "4H", "ST", "ST", "LS", "E200", "X0", "S2")
    combo = "XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2"                   # PREREG 6's COMBO example
    assert C.make_id(*C.parse_id(combo)) == combo
    good = ["XAUUSDm", "4H", "ST", "ST", "LS", "F0", "X0", "S2"]
    for i, bad in enumerate(["ETHUSDm", "15m", "HULL", "S|T", "LX", "E100", "X9", "S3"]):
        with pytest.raises(ValueError):
            C.make_id(*(good[:i] + [bad] + good[i + 1:]))
    for bad in ("XAUUSDm|4H|ST|ST|LS|F0|X0", "XAUUSDm|4H|ST|ST|LS|F0|X0|S2|", "XAUUSDm|4H|ST|S T|LS|F0|X0|S2"):
        with pytest.raises(ValueError):
            C.parse_id(bad)
    assert "HULL" not in C.FAMILIES and "hull" not in C.MODULES          # 1.4 question 2, 6.9: Hull Suite not tested
    assert C.FAMILIES == ("ST", "PPST", "RMI", "PS", "PMAX", "SMB", "VST", "AT", "COMBO")      # 7.1
    assert C.MODULES == ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst", "at", "combo")      # 1.1
    assert [C.MAIN_RULE[m] for m in C.SCRIPTS] == ["ST", "PP", "RMI", "SNP", "PMAX", "SMB", "VS-T", "AT"]   # 6


def test_a_variant_carries_family_module_status_and_params():
    v = C.variant("BTCUSDm", "1H", "ppst", "PP", "LO", "STH", "X0", "S2")
    assert isinstance(v, M.Variant)
    assert (v.id, v.symbol, v.tf, v.script, v.family, v.eligible, v.info) == (
        "BTCUSDm|1H|PPST|PP|LO|STH|X0|S2", "BTCUSDm", "1H", "PPST", "PPST", True, "eligible")
    p = v.params
    assert (p["module"], p["signal"], p["rule"], p["side"], p["filter"], p["exit"], p["stop"], p["status"]) == (
        "ppst", "ppst", "PP", "LO", "STH", "X0", "S2", "eligible")
    assert p["series"] == ("PPST",) and p["volume"] == "auto" and p["note"] == ""
    assert json.loads(v.ident()["params"])["series"] == ["PPST"]          # JSON-able (study 2's ident)
    assert C.tokens(v) == C.parse_id(v.id)
    w = C.variant("XAUUSDm", "4H", "rmi", "RMI-R", status="sensitivity", note="control", reading="rsi-only")
    assert w.info == "sensitivity; control" and not w.eligible and w.params["reading"] == "rsi-only"
    assert w.params["series"] == ("RMI-R",)                              # RULE_SERIES
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "rmi", "RMI", filter="F1")            # a key variant() sets itself
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "rmi", "RSI")                         # not a rule of 6.3
    with pytest.raises(ValueError):
        C.variant("XAGUSDm", "4H", "st", "ST")                           # a transfer market has no grid row
    with pytest.raises(TypeError):
        C.variant("XAUUSDm", "4H", "st", "ST", arr=np.zeros(2))         # params must be JSON-able


def test_a_families_follow_7_1_and_combo_rows_name_their_signal():
    # a second script's filter or exit, or a C7 tool: COMBO, built by the combo module only
    for filt, exit, sig in (("AG-PPST", "X0", "pmax"), ("AG-PMAX", "X0", "ppst"), ("AG-PMAX", "X0", "st"),
                            ("AG-ST", "X0", "pmax"), ("HF200", "X0", "rmi"), ("F0", "XAT", "smb"),
                            ("F0", "XAT", "ps"), ("FS", "X0", "smb"), ("FR", "X0", "vst"), ("F0", "XM2", "st")):
        v = C.variant("XAUUSDm", "4H", "combo", C.MAIN_RULE[sig], "LS", filt, exit, "S2", signal=sig)
        assert v.family == "COMBO" and v.script == C.FAMILY_OF[sig] and v.params["signal"] == sig
        assert v.id == vid("XAUUSDm", "4H", "COMBO", C.MAIN_RULE[sig], "LS", filt, exit)
        with pytest.raises(ValueError):
            C.variant("XAUUSDm", "4H", sig, C.MAIN_RULE[sig], "LS", filt, exit, "S2")   # not the script's own row
    # STH stays the script's (6.10 C2), and a combo row must read a COMBO token
    assert C.variant("XAUUSDm", "4H", "smb", "SMB", filt="STH").family == "SMB"
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "combo", "SMB", filt="E200", signal="smb")
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "combo", "SMB", filt="HF200")         # signal missing
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "combo", "SMB-CH", filt="HF200", signal="smb")   # the main rule token only
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "st", "ST", signal="pmax")


def test_a_statuses_follow_7_2():
    assert C.STATUSES == ("eligible", "sensitivity", "not eligible", "VST information", "claim-market information",
                          "transfer information")                      # 7.2, 6.11 and 7.10's rows
    assert C.variant("XAUUSDm", "4H", "st", "ST").params["status"] == "eligible"
    assert C.variant("XAUUSDm", "4H", "vst", "VS-T").params["status"] == "VST information"
    hf = C.variant("XAUUSDm", "4H", "combo", "VS-T", filt="HF200", signal="vst")   # 6.10: VST information
    assert hf.params["status"] == "VST information" and not hf.eligible
    for filt, exit in (("FS", "X0"), ("FR", "X0"), ("F0", "XM2")):             # C7, VST's included
        for sig in ("ppst", "vst"):
            v = C.variant("BTCUSDm", "4H", "combo", C.MAIN_RULE[sig], "LS", filt, exit, signal=sig)
            assert v.params["status"] == "not eligible" and not v.eligible
            with pytest.raises(ValueError):
                C.variant("BTCUSDm", "4H", "combo", C.MAIN_RULE[sig], "LS", filt, exit, status="eligible",
                          signal=sig)
    for sym in C.CLAIM_SYMBOLS:                                                # 6.11
        v = C.variant(sym, "4H", "pmax", "PMAX", "LO", "D50")
        assert v.params["status"] == "claim-market information" and not v.eligible
        with pytest.raises(ValueError):
            C.variant(sym, "4H", "pmax", "PMAX", status="eligible")
    assert C.variant("XAUUSDm", "4H", "vst", "VS-T", stop="SA", status="sensitivity").params["status"] == \
        "sensitivity"
    assert C.variant("XAUUSDm", "4H", "vst", "VS-P", status="not eligible").params["status"] == "not eligible"
    for bad in (dict(module="vst", rule="VS-T", status="eligible"), dict(module="st", rule="ST",
                                                                          status="VST information"),
                dict(module="st", rule="ST", status="claim-market information"),
                dict(module="st", rule="ST", status="transfer information"),
                dict(module="st", rule="ST", status="selectable")):
        m, r = bad.pop("module"), bad.pop("rule")
        with pytest.raises(ValueError):
            C.variant("XAUUSDm", "4H", m, r, **bad)
    assert C.default_status("US30m", "st", "F0", "X0") == "transfer information"


def test_a_transfer_rows_follow_7_10():
    """7.10: every champion (the VST information champion included) runs unchanged on the six transfer markets, with
    its matched Supertrend row's R14 per year beside it. ``transfer_variant`` moves a frozen row there: the same tokens
    and params, the transfer symbol in the id, status "transfer information", and the frozen row's id."""
    v = C.variant("BTCUSDm", "4H", "smb", "SMB", "LO", "ADX20")
    tv = C.transfer_variant(v, "XAGUSDm")
    assert isinstance(tv, M.Variant)
    assert (tv.id, tv.symbol, tv.tf, tv.script, tv.family, tv.eligible) == (
        "XAGUSDm|4H|SMB|SMB|LO|ADX20|X0|S2", "XAGUSDm", "4H", "SMB", "SMB", False)
    assert tv.params["status"] == "transfer information" and tv.params["from_id"] == v.id
    assert tv.info == f"transfer information; from {v.id}"
    def rule_of(p):                                       # every param but the status and the frozen row's id
        return {k: x for k, x in p.items() if k not in ("status", "from_id")}
    assert rule_of(tv.params) == rule_of(v.params) and tv.params["volume"] == "auto"   # 2.3: tick volume there
    assert C.tokens(tv) == C.parse_id(tv.id)
    assert json.loads(tv.ident()["params"])["from_id"] == v.id
    # gold's and BTC's champions can share every token: one id, two rows told apart by their frozen row
    g = C.transfer_variant(C.variant("XAUUSDm", "4H", "smb", "SMB", "LO", "ADX20"), "XAGUSDm")
    assert g.id == tv.id and g.ident() != tv.ident()
    # the matched Supertrend row (7.6), on the grid and transferred
    assert C.matched_id(tv) == "XAGUSDm|4H|ST|ST|LO|F0|X0|S2"
    m = C.matched_variant(tv)
    assert m.id == C.matched_id(tv) and m.params["from_id"] == "BTCUSDm|4H|ST|ST|LO|F0|X0|S2"
    assert m.params["status"] == "transfer information" and m.params["module"] == "st"
    for w in (v, C.variant("XAUUSDm", "1H", "combo", "PP", filt="FR", signal="ppst"),
              C.variant("EURUSDm", "4H", "pmax", "PMAX", "LO", "D50")):
        mv = C.matched_variant(w)
        assert mv.id == C.matched_id(w) and mv.params["module"] == "st" and mv.symbol == w.symbol
    assert C.matched_variant(v).params["status"] == "eligible"
    assert C.matched_variant(C.variant("EURUSDm", "4H", "st", "ST")).params["status"] == "claim-market information"
    # the VST information champion and a COMBO row transfer the same way
    hv = C.transfer_variant(C.variant("XAUUSDm", "4H", "combo", "VS-T", filt="HF200", signal="vst"), "US30m")
    assert (hv.family, hv.script, hv.params["status"], hv.params["signal"]) == (
        "COMBO", "VST", "transfer information", "vst")
    # only frozen rows of gold and BTC that could be champions, and only to a transfer market
    sens = C.variant("XAUUSDm", "4H", "st", "ST", stop="SA", status="sensitivity")
    for bad in ((v, "XAUUSDm"), (v, "EURUSDm"), (v, "ETHUSDm"), (tv, "AUDUSDm"), (sens, "AUDUSDm"),
                (C.variant("EURUSDm", "4H", "st", "ST"), "AUDUSDm"),
                (C.variant("XAUUSDm", "4H", "combo", "PP", filt="FS", signal="ppst"), "AUDUSDm")):
        with pytest.raises(ValueError):
            C.transfer_variant(*bad)
    with pytest.raises(ValueError):
        C.variant("XAGUSDm", "4H", "st", "ST", status="transfer information")      # variant() has no transfer row
    with pytest.raises(ValueError):
        C.exec_of(M.Context(walk(5, 1)), tv, np.zeros(1, bool), np.zeros(1, bool))   # not a row of gold


def test_a_token_combinations_are_4_5s_and_5_3s():
    ok = [("st", "ST", "XTL", "S2"), ("ppst", "PP", "XTL", "S2"), ("pmax", "PMAX", "XTL", "S2"),
          ("at", "AT", "XTL", "S2"), ("at", "AT", "XAX", "S2"), ("vst", "VS-T", "XCOL", "S2"),
          ("pmax", "PMAX", "XPX", "S2"), ("ps", "SNP-M", "XP", "SP"), ("smb", "SMB-X1", "XP", "SP"),
          ("st", "ST-SAR", "X0", "S0"), ("at", "AT", "X0", "SA")]
    for m, r, x, s in ok:
        st = "sensitivity" if m == "vst" else None
        assert C.variant("XAUUSDm", "4H", m, r, exit=x, stop=s, status=st).params["exit"] == x
    bad = [("rmi", "RMI", "XTL", "S2"), ("st", "ST", "XAX", "S2"), ("pmax", "PMAX", "XCOL", "S2"),
           ("st", "ST", "XPX", "S2"), ("ps", "SNP-M", "XP", "S2"), ("smb", "SMB", "X0", "SP"),
           ("st", "ST", "XT2", "S0"), ("st", "ST", "XBE", "S0"), ("rmi", "RMI", "X0", "SA"),
           ("smb", "SMB", "X0", "SA"), ("st", "ST", "XP", "SP")]
    for m, r, x, s in bad:
        with pytest.raises(ValueError):
            C.variant("XAUUSDm", "4H", m, r, exit=x, stop=s)
    with pytest.raises(ValueError):
        C.variant("XAUUSDm", "4H", "combo", "ST", exit="XAT", signal="st")      # XAT: SMB's and PS's entries
    for tf, f in (("1D", "STH"), ("4H", "E200-4H"), ("1D", "E200-1D"), ("4H", "F2-4H"), ("1D", "F2-1D")):
        with pytest.raises(ValueError):
            C.variant("XAUUSDm", tf, "st", "ST", filt=f)
    assert C.matched_id("BTCUSDm|1D|COMBO|PMAX|LO|AG-PPST|X0|S2") == "BTCUSDm|1D|ST|ST|LO|F0|X0|S2"   # 7.6
    assert C.matched_id(C.variant("XAUUSDm", "4H", "smb", "SMB-X1", exit="XP", stop="SP")) == \
        "XAUUSDm|4H|ST|ST|LS|F0|X0|S2"


# ───────────────────────────── (b) the builders and the counts ─────────────────────────────

# PREREG 5.4, restated: "1H: F0, E200, F1, F2-4H, ADX20, D50, STH (7); 4H: F0, E200, F1, F2-1D, ADX20, D50, STH (7);
# 1D: F0, E200, F1, ADX20, D50 (5)"; C1: "E200-4H, E200-1D and F2-1D on 1H, and E200-1D on 4H"
PLAN_CF = {"1H": {"F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"},
           "4H": {"F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"}, "1D": {"F0", "E200", "F1", "ADX20", "D50"}}
PLAN_C1 = {"1H": {"E200-4H", "E200-1D", "F2-1D"}, "4H": {"E200-1D"}}
PLAN_K = {"st": "E200", "ppst": "E200", "rmi": "ADX20", "ps": "E200", "pmax": "D50", "smb": "ADX20", "vst": "E200",
          "at": "E200"}                                                    # each section's "K ="
PLAN_XTL = {"st", "ppst", "pmax", "at"}
PLAN_SA = {"st", "ppst", "ps", "pmax", "vst", "at"}


@pytest.mark.parametrize("symbol", C.SYMBOLS)
@pytest.mark.parametrize("module", C.SCRIPTS)
def test_b_the_base_set_is_38_rows_of_cf(symbol, module):
    vs = C.base_set(symbol, module)
    assert len(vs) == 38 == sum(2 * len(PLAN_CF[tf]) for tf in C.TFS)        # 5.4: 19 slots per side
    assert len({v.id for v in vs}) == 38
    assert {(v.tf, v.params["side"], v.params["filter"]) for v in vs} == \
        {(tf, s, f) for tf in C.TFS for s in C.SIDES for f in PLAN_CF[tf]}
    assert all((v.params["exit"], v.params["stop"], v.params["rule"]) == ("X0", "S2", C.MAIN_RULE[module])
               for v in vs)
    want = "VST information" if module == "vst" else "eligible"
    assert {v.params["status"] for v in vs} == {want}
    for tf in C.TFS:
        assert set(F3.CF(tf)) == PLAN_CF[tf] == set(C.CF[tf])               # the filters module agrees
    assert set(F3.c1_extras("1H")) == PLAN_C1["1H"] and set(F3.c1_extras("4H")) == PLAN_C1["4H"]


@pytest.mark.parametrize("module", C.SCRIPTS)
def test_b_c1_exits_sa_and_claim_rows(module):
    sym = "XAUUSDm"
    if module in ("st", "ppst", "pmax"):
        c1 = C.c1_extras(sym, module)
        assert len(c1) == 8 and {(v.tf, v.params["side"], v.params["filter"]) for v in c1} == \
            {(tf, s, f) for tf in ("1H", "4H") for s in C.SIDES for f in PLAN_C1[tf]}
    else:
        with pytest.raises(ValueError):
            C.c1_extras(sym, module)
    ex = C.exit_variants(sym, module)
    exits = {"XT2", "XT3", "XBE"} | ({"XTL"} if module in PLAN_XTL else set())
    assert len(ex) == (16 if module in PLAN_XTL else 12)
    assert {(v.tf, v.params["side"], v.params["filter"], v.params["exit"], v.params["stop"]) for v in ex} == \
        {("4H", s, f, x, "S2") for s in C.SIDES for f in ("F0", PLAN_K[module]) for x in exits}
    if module in PLAN_SA:
        sa = C.sa_rows(sym, module)
        assert [v.id for v in sa] == [vid(sym, "4H", C.FAMILY_OF[module], C.MAIN_RULE[module], s, "F0", "X0", "SA")
                                      for s in C.SIDES]
        assert {v.params["status"] for v in sa} == {"sensitivity"}
    else:
        with pytest.raises(ValueError):
            C.sa_rows(sym, module)
    for cm in C.CLAIM_SYMBOLS:
        if module == "at":
            with pytest.raises(ValueError):
                C.claim_rows(cm, module)
            assert C.shared_rows(cm, module) == []
            continue
        cr = C.claim_rows(cm, module)
        k_side = "LO" if module == "pmax" else "LS"
        assert [v.id for v in cr] == [
            vid(cm, "4H", C.FAMILY_OF[module], C.MAIN_RULE[module], "LS", "F0"),
            vid(cm, "4H", C.FAMILY_OF[module], C.MAIN_RULE[module], k_side, PLAN_K[module])]
        assert {v.params["status"] for v in cr} == {"claim-market information"} and not any(v.eligible for v in cr)
        assert [v.id for v in C.shared_rows(cm, module)] == [v.id for v in cr]
    with pytest.raises(ValueError):
        C.base_set("EURUSDm", module)
    assert C.shared_rows("US30m", module) == []


@pytest.mark.parametrize("symbol", C.SYMBOLS)
@pytest.mark.parametrize("module", C.SCRIPTS)
def test_b_the_video_rows_are_rows_of_the_base_set(module, symbol):
    ids = {v.id for v in C.base_set(symbol, module)}
    v = C.video_ids(symbol, module)
    f, r = C.FAMILY_OF[module], C.MAIN_RULE[module]
    assert list(v) == ["V", "K", "V1H", "VLO"]                                  # all four on gold and BTC (6, 8.1)
    assert v["V"] == vid(symbol, "4H", f, r) and v["V1H"] == vid(symbol, "1H", f, r)
    assert v["VLO"] == vid(symbol, "4H", f, r, "LO")
    assert v["K"] == vid(symbol, "4H", f, r, "LO" if module == "pmax" else "LS", PLAN_K[module])
    assert set(v.values()) <= ids
    assert C.video_ids("XAUUSDm", "st")["K"] == "XAUUSDm|4H|ST|ST|LS|E200|X0|S2"          # K1
    assert C.video_ids("XAUUSDm", "pmax")["K"] == "XAUUSDm|4H|PMAX|PMAX|LO|D50|X0|S2"      # K7


@pytest.mark.parametrize("cm", C.CLAIM_SYMBOLS)
def test_b_the_video_rows_on_a_claim_market_are_its_claim_rows(cm):
    """6.11: a claim market has V(s) and K(s) of ST and the six, and nothing else, so the video's rows there are those
    two (V1H and VLO are rows of gold and BTC only: claims 9, 46, 47 and 68 are graded there); AT has no row there, so
    ``video_ids`` refuses it as ``claim_rows`` does. A transfer market has no grid row at all (7.10)."""
    for module in C.CLAIM_MODULES:
        v = C.video_ids(cm, module)
        assert list(v) == ["V", "K"] and list(v.values()) == [r.id for r in C.claim_rows(cm, module)], module
        assert list(v.values()) == [r.id for r in C.shared_rows(cm, module)], module
    assert set(C.SCRIPTS) - set(C.CLAIM_MODULES) == {"at"}
    with pytest.raises(ValueError, match="6.11"):
        C.video_ids(cm, "at")
    assert C.shared_rows(cm, "at") == []
    for bad in ("XAGUSDm", "US30m"):
        with pytest.raises(ValueError):
            C.video_ids(bad, "st")


def test_b_the_counts_add_up_to_6_12():
    # 6.12: 672 gold rows, 678 BTC; not eligible (sensitivities included) 72 / 78; VST information 80 +
    # 2 per symbol; eligible = 672 - 72 - 82 = 518 on gold, 678 - 78 - 82 = 518 on BTC; 56 claim-market rows
    for sym, total, ne in (("XAUUSDm", 672, 72), ("BTCUSDm", 678, 78)):
        per = {m: C.expected_rows(m, sym) for m in C.MODULES}
        assert sum(sum(x.values()) for x in per.values()) == total
        assert sum(x.get("not eligible", 0) + x.get("sensitivity", 0) for x in per.values()) == ne
        assert sum(x.get("VST information", 0) for x in per.values()) == 82
        assert sum(x.get("eligible", 0) for x in per.values()) == 518
        rows = {m: sum(x.values()) for m, x in per.items()}
        assert rows == ({"st": 76, "ppst": 73, "rmi": 69, "ps": 82, "pmax": 76, "smb": 71, "vst": 90, "at": 76,
                         "combo": 59} if sym == "XAUUSDm" else
                        {"st": 76, "ppst": 73, "rmi": 71, "ps": 82, "pmax": 76, "smb": 71, "vst": 92, "at": 78,
                         "combo": 59})
    assert sum(sum(C.expected_rows(m, s).values()) for m in C.MODULES for s in C.CLAIM_SYMBOLS) == 56   # 6.11
    assert all(C.expected_rows(m, "XAGUSDm") == {} for m in C.MODULES)
    # the shared rows never exceed a module's plan
    for m in C.SCRIPTS:
        for s in C.SYMBOLS:
            got = C.plan_counts(C.shared_rows(s, m))
            want = C.expected_rows(m, s)
            assert all(n <= want.get(st, 0) for (_, st), n in got.items())


def test_b_st_with_its_extras_passes_the_grid_check():
    """6.1: ST's 76 rows = the shared 64 + ST-SAR (S0, F0, X0; 1H 4H 1D; LS LO) + ST-PINE (S2): the pattern every
    module follows (only its extras are its own)."""
    for sym in C.SYMBOLS:
        vs = C.shared_rows(sym, "st")
        vs += [C.variant(sym, tf, "st", "ST-SAR", s, "F0", "X0", "S0") for tf in C.TFS for s in C.SIDES]
        vs += [C.variant(sym, tf, "st", "ST-PINE", s) for tf in C.TFS for s in C.SIDES]
        C.check_counts("st", sym, vs)
        assert len(vs) == 76
        with pytest.raises(ValueError):
            C.check_counts("st", sym, vs[:-1])
        with pytest.raises(ValueError):
            C.check_counts("st", sym, vs + vs[:1])
    for cm in C.CLAIM_SYMBOLS:
        C.check_counts("pmax", cm, C.shared_rows(cm, "pmax"))


# ───────────────────────────── (c) signal_exec: what the harness gets ─────────────────────────────

def test_c_entries_at_events_with_the_s2_stop_and_the_opposite_event_exits(gold):
    n = len(gold.bars("1H"))
    atr = np.asarray(gold.atr("1H", 14))
    buy, sell = events(n, (5, 40, 90, 300), (60, 120, 301))
    ex = C.signal_exec(gold, "1H", buy, sell, label="x")
    assert isinstance(ex, C.SignalExec) and isinstance(ex, M.Exec) and ex.kind == "events" and ex.label == "x"
    E = ex.entries
    # bar 5 has no ATR(14) (it exists from bar 13): dropped before the harness, so the harness never sees it
    assert E.bar.tolist() == [40, 60, 90, 120, 300, 301] and E.side.tolist() == [1, -1, 1, -1, 1, -1]
    assert ex.dropped["no_atr"].tolist() == [5] and len(ex.dropped["no_stop"]) == len(ex.dropped["no_plan"]) == 0
    assert np.array_equal(E.stop_dist, 2.0 * atr[E.bar])                       # S2 = 2 x ATR(14), from the fill
    for k in ("stop_level", "target_level", "target_dist", "target_r", "be_r", "risk"):
        assert np.isnan(getattr(E, k)).all(), k                                 # no target, no own risk
    assert (E.exit_bar == -1).all() and not E.close_gap.any()
    assert E.tag.tolist() == [1, 2, 3, 4, 5, 6]                                 # the events' ordinals from bar 0
    assert np.array_equal(ex.exit_long, sell) and np.array_equal(ex.exit_short, buy)   # unfiltered
    assert ex.tighten_long is None and ex.tighten_short is None and ex.tighten_be is None
    assert ex.legs == M.ONE_LEG
    assert ex.event_bars.tolist() == [5, 40, 60, 90, 120, 300, 301]
    assert np.array_equal(ex.atr14, atr, equal_nan=True)
    assert ex.tokens == {"side": "LS", "filter": "F0", "exit": "X0", "stop": "S2"}
    for a in (ex.exit_long, ex.exit_short, ex.buy, ex.sell, ex.atr14):
        assert not a.flags.writeable
    # LO: the sells only exit
    lo = C.signal_exec(gold, "1H", buy, sell, side="LO")
    assert lo.entries.bar.tolist() == [40, 90, 300] and (lo.entries.side == 1).all()
    assert np.array_equal(lo.exit_long, sell) and lo.exit_short is None
    with pytest.raises(ValueError):                                             # 4.2 step 1 (reading 1)
        C.signal_exec(gold, "1H", *events(n, (50,), (50,)))


def test_c_the_filter_gates_entries_only_and_is_tradeiq3_filters(gold):
    n = len(gold.bars("4H"))
    rng = np.random.default_rng(4)
    buy = np.zeros(n, bool)
    sell = np.zeros(n, bool)
    ev = rng.choice(np.arange(20, n), 60, replace=False)
    buy[ev[:30]], sell[ev[30:]] = True, True
    ex0 = C.signal_exec(gold, "4H", buy, sell)
    for filt in ("E200", "F1", "ADX20", "D50", "STH", "AG-ST", "HF200", "VOL", "O50"):
        al, ash = F3.allow(gold, "4H", filt)
        ex = C.signal_exec(gold, "4H", buy, sell, filt=filt)
        want = F3.gate_entries(ex0.entries, al, ash)                            # 5.5: tradeiq2_filters' gate
        assert np.array_equal(ex.entries.bar, want.bar) and np.array_equal(ex.entries.side, want.side), filt
        assert np.array_equal(ex.exit_long, sell) and np.array_equal(ex.exit_short, buy)   # never filtered
    # explicit masks and an extra gate (claim 56's skips gate the entry only)
    al, ash = np.ones(n, bool), np.zeros(n, bool)
    ex = C.signal_exec(gold, "4H", buy, sell, allow=(al, ash))
    assert (ex.entries.side == 1).all() and len(ex.entries) == len(ex0.entries.bar[ex0.entries.side == 1])
    skip = np.zeros(n, bool)
    skip[ev[:10]] = True
    ex = C.signal_exec(gold, "4H", buy, sell, gate=(~skip, np.ones(n, bool)))
    assert set(ex.entries.bar.tolist()) == set(ex0.entries.bar.tolist()) - set(ev[:10].tolist())
    assert np.array_equal(ex.exit_short, buy)
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1D", buy[:len(gold.bars("1D"))], sell[:len(gold.bars("1D"))], filt="STH")


def test_c_the_stop_tokens_s0_sa_sp_and_the_targets(gold):
    n = len(gold.bars("1H"))
    atr = np.asarray(gold.atr("1H", 14))
    buy, sell = events(n, (30, 70, 110), (50, 90, 130))
    s0 = C.signal_exec(gold, "1H", buy, sell, stop="S0")
    assert np.isnan(s0.entries.stop_dist).all() and np.array_equal(s0.entries.risk, 2.0 * atr[s0.entries.bar])
    sa = np.full(n, 1.5)
    sa[70] = NAN
    sa[90] = 0.0
    x = C.signal_exec(gold, "1H", buy, sell, stop="SA", sa_atr=sa)
    assert x.entries.bar.tolist() == [30, 50, 110, 130] and np.allclose(x.entries.stop_dist, 3.0)
    assert x.dropped["no_stop"].tolist() == [70, 90]
    for exit, r in (("XT2", 2.0), ("XT3", 3.0)):
        assert (C.signal_exec(gold, "1H", buy, sell, exit=exit).entries.target_r == r).all()
    assert (C.signal_exec(gold, "1H", buy, sell, exit="XBE").entries.be_r == 1.0).all()
    # SP / XP: the plan's absolute levels per decision bar; NaN levels drop the candidate
    stop = np.full(n, NAN)
    tgt = np.full(n, NAN)
    stop[[30, 50, 70, 90, 110]] = (90.0, 2100.0, 1900.0, 2100.0, 1900.0)
    tgt[[30, 50, 70, 110, 130]] = (3000.0, 1000.0, 3000.0, 3000.0, 1000.0)
    tl = np.full(n, NAN)
    tl[[40, 75]] = (1950.0, 1960.0)
    tbe = np.zeros(n, bool)
    tbe[40] = True
    p = C.signal_exec(gold, "1H", buy, sell, exit="XP", stop="SP",
                      plan=C.Plan(stop=stop, target=tgt, tighten_long=tl, tighten_be=tbe))
    assert p.entries.bar.tolist() == [30, 50, 70, 110]
    assert p.dropped["no_stop"].tolist() == [130] and p.dropped["no_plan"].tolist() == [90]
    assert np.array_equal(p.entries.stop_level, stop[[30, 50, 70, 110]])
    assert np.array_equal(p.entries.target_level, tgt[[30, 50, 70, 110]]) and np.isnan(p.entries.stop_dist).all()
    assert np.array_equal(p.tighten_long, tl, equal_nan=True) and np.array_equal(p.tighten_be, tbe)
    assert p.tighten_short is None
    # SMB-X3: three legs of one third, each its own target per entry, aligned after the drops
    t1, t2, t3 = (np.where(np.isfinite(tgt), tgt + k, NAN) for k in (1.0, 2.0, 3.0))
    t2[110] = NAN
    legs = C.signal_exec(gold, "1H", buy, sell, exit="XP", stop="SP",
                         plan=C.Plan(stop=stop, legs=((1 / 3, t1), (1 / 3, t2), (1 / 3, t3))))
    assert legs.entries.bar.tolist() == [30, 50, 70] and np.isnan(legs.entries.target_level).all()
    assert [g.weight for g in legs.legs] == [1 / 3] * 3
    for g, lv in zip(legs.legs, (t1, t2, t3)):
        assert np.array_equal(g.target_level, lv[[30, 50, 70]])
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1H", buy, sell, exit="XP", stop="SP", plan=C.Plan(stop=stop))   # no target
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1H", buy, sell, exit="XP", stop="SP",
                      plan=C.Plan(stop=stop, target=tgt, legs=((1.0, tgt),)))


def test_c_the_line_exits_xtl_xat_xax_xcol_xpx(gold):
    b = gold.bars("4H")
    n = len(b)
    o = ST.st(b.o, b.h, b.l, b.c)
    buy, sell = o["buy"], o["sell"]
    xtl = C.signal_exec(gold, "4H", buy, sell, exit="XTL", lines=(o["up"], o["dn"]))
    assert np.array_equal(xtl.tighten_long, o["up"], equal_nan=True)
    assert np.array_equal(xtl.tighten_short, o["dn"], equal_nan=True) and xtl.tighten_be is None
    assert o["up"].flags.writeable                                            # the caller's arrays untouched
    lo = C.signal_exec(gold, "4H", buy, sell, side="LO", exit="XTL", lines=(o["up"], o["dn"]))
    assert lo.tighten_short is None and np.array_equal(lo.tighten_long, o["up"], equal_nan=True)
    a = AT.at(b.o, b.h, b.l, b.c, b.vol)
    line = a["at"]
    xat = C.signal_exec(gold, "4H", a["BUY"], a["SELL"], exit="XAT", at_line=line)
    with np.errstate(invalid="ignore"):
        assert np.array_equal(xat.tighten_long, np.where(line < b.c, line, NAN), equal_nan=True)
        assert np.array_equal(xat.tighten_short, np.where(line > b.c, line, NAN), equal_nan=True)
        assert np.array_equal(xat.wrong_side_long, np.isfinite(line) & (line >= b.c))
        assert np.array_equal(xat.wrong_side_short, np.isfinite(line) & (line <= b.c))
    assert xat.wrong_side_long.any() and xat.wrong_side_short.any()
    xax = C.signal_exec(gold, "4H", a["BUY"], a["SELL"], exit="XAX", at_line=line)
    with np.errstate(invalid="ignore"):
        assert np.array_equal(xax.exit_long, a["SELL"] | (b.c < line))
        assert np.array_equal(xax.exit_short, a["BUY"] | (b.c > line))
    assert xax.tighten_long is None
    el, es = C.xax_exits(b.c, line)                                              # the flags given instead
    xf = C.signal_exec(gold, "4H", a["BUY"], a["SELL"], exit="XAX", exit_long=el, exit_short=es)
    assert np.array_equal(xf.exit_long, xax.exit_long) and np.array_equal(xf.exit_short, xax.exit_short)
    with pytest.raises(ValueError):
        C.signal_exec(gold, "4H", a["BUY"], a["SELL"], exit="XAX", at_line=line, exit_long=el, exit_short=es)
    state = np.zeros(n, np.int8)
    state[::3], state[1::3] = 1, -1
    xl, xs = C.xcol_exits(state)
    col = C.signal_exec(gold, "4H", buy, sell, exit="XCOL", exit_long=xl, exit_short=xs)
    assert np.array_equal(col.exit_long, sell | (state != 1)) and np.array_equal(col.exit_short, buy | (state != -1))
    pm = PM.pmax(b.o, b.h, b.l, b.c)
    hl2 = (b.h + b.l) / 2.0
    dn, up = C.xpx_exits(hl2, pm["pmax"])
    assert np.array_equal(dn, pm["sell_price"]) and np.array_equal(up, pm["buy_price"])   # the port's crosses
    px = C.signal_exec(gold, "4H", pm["buy"], pm["sell"], exit="XPX", exit_long=dn, exit_short=up)
    assert np.array_equal(px.exit_long, pm["sell"] | dn) and np.array_equal(px.exit_short, pm["buy"] | up)


def test_c_xm2_is_study_2s_m2_overlay(gold):
    b = gold.bars("4H")
    o = ST.st(b.o, b.h, b.l, b.c)
    ex = C.signal_exec(gold, "4H", o["buy"], o["sell"], exit="XM2")
    ov = H.overlay_arrays(gold, "4H", "M2")
    assert np.array_equal(ex.tighten_long, ov["tighten_long"], equal_nan=True)
    assert np.array_equal(ex.tighten_short, ov["tighten_short"], equal_nan=True)
    assert np.array_equal(ex.tighten_be, ov["tighten_be"]) and ov["tighten_be"].any()
    assert ov["exit_long"] is None and np.array_equal(ex.exit_long, o["sell"])     # M2 adds no exit


def test_c_inputs_are_exactly_the_tokens(gold):
    n = len(gold.bars("1H"))
    buy, sell = events(n, (30,), (50,))
    z = np.zeros(n)
    for kw in (dict(exit="XTL"), dict(exit="XAT"), dict(exit="XAX"), dict(exit="XCOL"), dict(exit="XPX"),
               dict(exit="XP", stop="SP"), dict(stop="SA"), dict(exit="XP"), dict(stop="SP", plan=C.Plan(stop=z)),
               dict(lines=(z, z)), dict(at_line=z), dict(exit_long=np.zeros(n, bool)), dict(sa_atr=z),
               dict(plan=C.Plan(stop=z)), dict(m2={}), dict(exit="XT2", stop="S0"), dict(exit="XTL", lines=(z,)),
               dict(exit="XCOL", exit_long=np.zeros(n, bool))):
        with pytest.raises(ValueError):
            C.signal_exec(gold, "1H", buy, sell, **kw)
    for bad in (dict(tag=np.zeros(n)), dict(allow=(np.ones(n, bool),)), dict(gate=(np.ones(n - 1, bool),) * 2)):
        with pytest.raises(ValueError):
            C.signal_exec(gold, "1H", buy, sell, **bad)
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1H", buy[:-1], sell[:-1])
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1H", buy.astype(float) * 2, sell)
    with pytest.raises(ValueError):
        C.signal_exec(gold, "1H", buy, sell, exit="XTL", lines=(np.full(n, np.inf), z))
    tg = np.arange(n, dtype=np.int64) * 10
    assert C.signal_exec(gold, "1H", buy, sell, tag=tg).entries.tag.tolist() == [300, 500]


def test_c_exec_of_reads_the_rows_tokens(gold):
    v = C.variant("XAUUSDm", "4H", "st", "ST", "LO", "E200", "XTL")
    b = gold.bars("4H")
    o = ST.st(b.o, b.h, b.l, b.c)
    ex = C.exec_of(gold, v, o["buy"], o["sell"], lines=(o["up"], o["dn"]))
    ref = C.signal_exec(gold, "4H", o["buy"], o["sell"], side="LO", filt="E200", exit="XTL",
                        lines=(o["up"], o["dn"]))
    assert ex.label == v.id and ex.tokens == {"side": "LO", "filter": "E200", "exit": "XTL", "stop": "S2"}
    assert np.array_equal(ex.entries.bar, ref.entries.bar) and ex.exit_short is None
    with pytest.raises(ValueError):
        C.exec_of(gold, C.variant("BTCUSDm", "4H", "st", "ST"), o["buy"], o["sell"])
    C.warm_row(gold, v)
    C.warm_row(gold, C.variant("XAUUSDm", "4H", "combo", "ST", exit="XM2", signal="st"))


def test_c_r14_events_and_wrong_side_bars_by_hand(flat_ctx):
    """What the shim reads, on a run built by hand (the harness's trades columns): R14 = P/L / (k x 2 x ATR(14) at the
    decision bar); the events in (start, end]; XAT's wrong-side bars while a position is open."""
    import pandas as pd
    b = flat_ctx.bars("1H")
    n = len(b)
    buy, sell = events(n, (20, 50), (30,))
    line = np.full(n, NAN)                           # a NaN level is neither used nor counted
    line[[21, 23, 25]] = 100.5                       # wrong side for a long (at or above the close of 100)
    line[22] = 99.9                                  # the right side for a long
    line[24] = 100.0                                 # exactly the close: wrong side for both
    line[[31, 33]] = 99.0                            # wrong side for a short (at or below the close)
    line[32] = 100.6                                 # the right side for a short
    ex = C.signal_exec(flat_ctx, "1H", buy, sell, exit="XAT", at_line=line)
    assert np.flatnonzero(ex.wrong_side_long).tolist() == [21, 23, 24, 25, 32]
    assert np.flatnonzero(ex.wrong_side_short).tolist() == [22, 24, 31, 33]
    k = flat_ctx.mk.k
    # a long from bar 20 closed by the sell at bar 30 (at the open of bar 31: bars 21 .. 29 count), a short from
    # bar 30 stopped inside the M1 bar bars.ex[33] (bars 31 .. 33 count)
    trades = pd.DataFrame({"side": [1, -1], "bar": [20, 30], "exit_ix": [int(b.ex[30]), int(b.ex[33])],
                           "reason": ["signal", "stop"], "pnl": [0.5, -0.08]})

    class Run:                                     # the two columns of a run that r14 and wrong_side_bars read
        pass
    r = Run()
    r.trades = trades
    r.m = flat_ctx.mk
    assert C.wrong_side_bars(r, ex, b) == 4 + 2                     # long: 21, 23, 24, 25; short: 31, 33
    r.trades = trades.assign(reason=["signal", "gap stop"])         # a gap stop at the open of bars.ex[33]
    assert C.wrong_side_bars(r, ex, b) == 4 + 1
    atr = np.asarray(flat_ctx.atr("1H", 14))
    assert np.allclose(C.r14(r, ex), trades.pnl / (k * 2.0 * atr[[20, 30]]))
    # the events at the window's candidate bars (4.1): closing after its start, filling before its end
    assert C.events_in(ex, b, b.tc[19], b.tc[30]) == 1               # bar 20; bar 30 fills at the end, 50 after it
    assert C.events_in(ex, b, b.tc[19], b.tc[30] + 60) == 2          # bar 30 fills inside
    assert C.events_in(ex, b, b.tc[20], b.tc[60]) == 2               # bar 20 closes at the start: not inside
    # the shim's single wrong-side mask: the side of the latest event before each bar, False on an opposite event
    m = C.wrong_side_mask(ex)
    assert np.flatnonzero(m).tolist() == [21, 23, 24, 25, 31, 33]    # 22: right side; 30, 50: opposite events
    assert C.wrong_side_mask(C.signal_exec(flat_ctx, "1H", buy, sell)) is None
    with pytest.raises(TypeError):
        C.r14(r, M.event_exec("1H", entries=ex.entries))
    assert C.wrong_side_bars(r, C.signal_exec(flat_ctx, "1H", buy, sell), b) == 0


# ───────────────────────────── (d) execution through the shim (4.1, 4.2) ─────────────────────────────

def _shim():
    try:
        return importlib.import_module("backtesting.research.tradeiq3_market")
    except ModuleNotFoundError:
        pytest.skip("the shim tradeiq3_market.py does not exist yet (written in parallel)")


@pytest.fixture(scope="module")
def ctx3():
    """The flat market as the shim's TMarket3 in its Context3 (its guard: 2021 lies inside study 4's open span)."""
    S = _shim()
    mk = flat(80)
    m1 = {"t": mk.t, "o": mk.o, "h": mk.h, "l": mk.l, "c": mk.c, "spread_mean": mk.sp, "n": mk.n}
    return S.Context3(S.TMarket3("XAUUSDm", m1))


def _run(mk, ex, cost=1.0):
    S = _shim()
    return S.run_exec3(mk, ex, int(mk.t[0]), int(mk.t[-1]) + 60, cost)


def _trades(r):
    tr = r.trades
    return [(int(s), int(e), int(x), str(w)) for s, e, x, w in zip(tr.side, tr.entry_ix, tr.exit_ix, tr.reason)]


def test_d_reversal_busy_lo_and_the_filter(ctx3):
    flat_ctx = ctx3
    mk = flat_ctx.mk
    n = len(flat_ctx.bars("1H"))
    buy, sell = events(n, (20, 23, 40), (30,))
    r = _run(mk, C.signal_exec(flat_ctx, "1H", buy, sell))
    end = len(mk.t) - 1
    # the long from bar 20 (fill at minute 60 * 21), the buy of bar 23 busy, the sell of bar 30 exits and reverses
    # at the same open, the buy of bar 40 exits the short and reverses again; the last long ends at the data's end
    assert _trades(r) == [(1, 60 * 21, 60 * 31, "signal"), (-1, 60 * 31, 60 * 41, "signal"),
                          (1, 60 * 41, end, "end")]
    assert r.counts["busy"] == 1 and r.counts["taken"] == 3
    # the filter refuses the short of bar 30: the long still exits there, and the row is flat until bar 40
    al, ash = np.ones(n, bool), np.zeros(n, bool)
    r = _run(mk, C.signal_exec(flat_ctx, "1H", buy, sell, allow=(al, ash)))
    assert _trades(r) == [(1, 60 * 21, 60 * 31, "signal"), (1, 60 * 41, end, "end")]
    r = _run(mk, C.signal_exec(flat_ctx, "1H", buy, sell, side="LO"))
    assert _trades(r) == [(1, 60 * 21, 60 * 31, "signal"), (1, 60 * 41, end, "end")]


def test_d_a_candidate_without_atr_opens_nothing_and_makes_nothing_busy(ctx3):
    flat_ctx = ctx3
    mk = flat_ctx.mk
    n = len(flat_ctx.bars("1H"))
    buy, sell = events(n, (5, 20))                    # ATR(14) does not exist at bar 5
    ex = C.signal_exec(flat_ctx, "1H", buy, sell, stop="S0")
    assert ex.dropped["no_atr"].tolist() == [5]
    r = _run(mk, ex)
    assert _trades(r) == [(1, 60 * 21, len(mk.t) - 1, "end")] and r.counts["busy"] == 0


def test_d_a_candidate_with_a_zero_atr_opens_nothing_and_makes_nothing_busy():
    """4.2 step 3's other half: ATR(14) exists but is 0 (no range on bars 0-29) on bars 13-29. The candidates of bars
    20 and 25 (and bar 5's, whose ATR does not exist) open nothing under S2, S0's risk, SA and SP (every row's R14),
    on either side, so the same-side event of bar 40 is not busy; its R14 is finite."""
    S = _shim()
    k = 60 * 80
    o = np.full(k, 100.0)
    h, l = o.copy(), o.copy()
    h[60 * 30:] += 0.02
    l[60 * 30:] -= 0.02
    ctx = S.Context3(S.TMarket3("XAUUSDm", {"t": T0 + 60 * np.arange(k, dtype=np.int64), "o": o, "h": h, "l": l,
                                            "c": o.copy(), "spread_mean": np.full(k, 0.02), "n": np.ones(k)}))
    mk, n = ctx.mk, len(ctx.bars("1H"))
    atr = np.asarray(ctx.atr("1H", 14))
    assert np.isnan(atr[12]) and (atr[13:30] == 0.0).all() and atr[40] > 0
    for d in (1, -1):
        ev = (5, 20, 25, 40)
        buy, sell = events(n, ev, ()) if d == 1 else events(n, (), ev)
        plan = C.Plan(stop=np.full(n, 100.0 - 10.0 * d), target=np.full(n, 100.0 + 50.0 * d))
        for kw in ({}, {"stop": "S0"}, {"stop": "SA", "sa_atr": np.full(n, 0.5)},
                   {"exit": "XP", "stop": "SP", "plan": plan}):
            ex = C.signal_exec(ctx, "1H", buy, sell, **kw)
            assert ex.dropped["no_atr"].tolist() == [5, 20, 25] and ex.entries.bar.tolist() == [40], (d, kw)
            r = _run(mk, ex)
            assert _trades(r) == [(d, 60 * 41, len(mk.t) - 1, "end")] and r.counts["busy"] == 0, (d, kw)
            assert np.isfinite(r.trades.r14).all(), (d, kw)


def test_d_xtl_starts_at_bar_e_plus_1_and_a_crossed_level_exits(ctx3):
    flat_ctx = ctx3
    mk = flat_ctx.mk
    n = len(flat_ctx.bars("1H"))
    buy, sell = events(n, (20,), (40,))
    lv = np.full(n, NAN)
    lv[20] = 100.01                     # the decision bar's own line: never used (it would exit at once)
    lv[21] = 99.95                      # applied at the open of bar 22 (tighter than the S2 stop, below the bid)
    lv[23] = 100.5                      # above the bid at the open of bar 24: a market exit there
    r = _run(mk, C.signal_exec(flat_ctx, "1H", buy, sell, exit="XTL", lines=(lv, np.full(n, NAN))))
    assert _trades(r)[0] == (1, 60 * 21, 60 * 24, "signal") and r.counts["tighten_exits"] == 1
    lv[23] = NAN
    r = _run(mk, C.signal_exec(flat_ctx, "1H", buy, sell, exit="XTL", lines=(lv, np.full(n, NAN))))
    assert _trades(r)[0] == (1, 60 * 21, 60 * 41, "signal") and r.counts["tighten_rows"] >= 1


def test_d_xat_wrong_side_bars_and_r14_on_a_run(ctx3):
    S = _shim()
    flat_ctx = ctx3
    mk = flat_ctx.mk
    b = flat_ctx.bars("1H")
    n = len(b)
    buy, sell = events(n, (20,), (30,))
    line = np.full(n, 99.9)
    line[[21, 24, 29, 30]] = 100.5
    ex = C.signal_exec(flat_ctx, "1H", buy, sell, side="LO", exit="XAT", at_line=line)
    r = _run(mk, ex)
    assert _trades(r) == [(1, 60 * 21, 60 * 31, "signal")]
    assert C.wrong_side_bars(r, ex, b) == 3                # bars 21, 24, 29 (bar 30's level executes at the exit)
    assert np.allclose(C.r14(r, ex), r.trades.r.to_numpy())    # S2: R14 is R
    assert np.array_equal(C.r14(r, ex), r.trades.r14.to_numpy())    # the shim's own R14, bit for bit
    s = S.scores3(r, inputs=C.score_inputs(ex))
    assert s["wrong_side_bars"] == 3 and s["events"] == C.events_in(ex, b, int(mk.t[0]), int(mk.t[-1]) + 60) == 2


def test_d_every_token_runs_through_the_shim():
    """One row of every exit and stop token, executed by run_exec3 and scored by scores3 at x1.0, x1.5 and x2.0 on a
    synthetic TMarket3: entries, exits, tightenings, legs and plan levels all reach the engine as it expects."""
    S = _shim()
    src = walk(40, 31)
    mk = S.TMarket3("XAUUSDm", {"t": src.t, "o": src.o, "h": src.h, "l": src.l, "c": src.c,
                                "spread_mean": src.sp, "n": src.n})
    ctx = S.Context3(mk)
    b = ctx.bars("4H")
    n = len(b)
    o = ST.st(b.o, b.h, b.l, b.c)
    a = AT.at(b.o, b.h, b.l, b.c, b.vol)
    pm = PM.pmax(b.o, b.h, b.l, b.c)
    buy, sell = o["buy"], o["sell"]
    atr = np.asarray(ctx.atr("4H", 14))
    # a plan: the stop 3 ATR(14) and the target 4 ATR(14) from the close, the step stop at the bar after the event
    stop = np.where(buy, b.c - 3 * atr, np.where(sell, b.c + 3 * atr, NAN))
    tgt = np.where(buy, b.c + 4 * atr, np.where(sell, b.c - 4 * atr, NAN))
    step = np.full(n, NAN)
    ev = np.flatnonzero(buy)
    step[np.minimum(ev + 1, n - 1)] = b.c[ev] - 3 * atr[ev]
    state = np.where(np.arange(n) % 5 == 0, 0, np.where(o["trend"] == 1, 1, -1)).astype(np.int8)
    jitter = a["at"] + 3.0 * np.nan_to_num(atr) * np.sin(np.arange(n))      # a line that often lies on either side
    rows = [dict(), dict(exit="XT2"), dict(exit="XT3"), dict(exit="XBE"), dict(stop="S0"),
            dict(stop="SA", sa_atr=o["atr"]), dict(exit="XTL", lines=(o["up"], o["dn"])),
            dict(exit="XAT", at_line=a["at"]), dict(exit="XAT", at_line=jitter), dict(exit="XAX", at_line=a["at"]),
            dict(exit="XCOL", **dict(zip(("exit_long", "exit_short"), C.xcol_exits(state)))),
            dict(exit="XPX", exit_long=pm["sell_price"], exit_short=pm["buy_price"]), dict(exit="XM2"),
            dict(exit="XP", stop="SP", plan=C.Plan(stop=stop, target=tgt, tighten_long=step,
                                                   tighten_be=np.isfinite(step))),
            dict(exit="XP", stop="SP", plan=C.Plan(stop=stop, legs=((1 / 3, tgt), (1 / 3, tgt), (1 / 3, tgt)))),
            dict(side="LO", exit="XAT", at_line=a["at"]), dict(filt="E200"), dict(filt="STH")]
    a_s, z_s = int(mk.t[0]), int(mk.t[-1]) + 60
    wrong = 0
    for kw in rows:
        ex = C.signal_exec(ctx, "4H", buy, sell, **kw)
        x1 = None
        for cost in (1.0, 1.5, 2.0):
            r = S.run_exec3(mk, ex, a_s, z_s, cost)
            s = S.scores3(r, x1=x1 if cost == 2.0 else None, inputs=C.score_inputs(ex))
            x1 = r if cost == 1.0 else x1
            assert s["trades"] == len(r.trades) and np.isfinite(r.trades.r14).all(), kw
            assert np.array_equal(C.r14(r, ex), r.trades.r14.to_numpy()), kw
            assert s["events"] == C.events_in(ex, b, a_s, z_s), kw
            if kw.get("exit") == "XAT":
                # the shim's single mask and its tighten_rows rule give this module's count on every trade
                assert s["wrong_side_bars"] == C.wrong_side_bars(r, ex, b), kw
                wrong += C.wrong_side_bars(r, ex, b)
            else:
                assert np.isnan(s["wrong_side_bars"]), kw
        assert len(r.trades) > 0, kw
    assert wrong > 0                                   # the XAT rows met wrong-side levels while open


def test_d_ls_xat_on_the_shim_counts_both_sides(ctx3):
    """An LS XAT row: the long's and the short's wrong-side bars through the shim's single mask."""
    S = _shim()
    mk = ctx3.mk
    b = ctx3.bars("1H")
    n = len(b)
    buy, sell = events(n, (20, 50), (30,))
    line = np.full(n, NAN)
    line[[21, 23, 25]] = 100.5                     # wrong for the long (bars 21 .. 29 are its own)
    line[[31, 33, 40]] = 99.0                      # wrong for the short (31 .. 49)
    line[[34, 35]] = 100.6                         # right for the short (above the close)
    line[30] = 99.0                                # the sell's own bar: its level would act at the long's exit open
    ex = C.signal_exec(ctx3, "1H", buy, sell, exit="XAT", at_line=line)
    r = _run(mk, ex)
    assert [t[:3] for t in _trades(r)] == [(1, 60 * 21, 60 * 31), (-1, 60 * 31, 60 * 51), (1, 60 * 51, len(mk.t) - 1)]
    assert C.wrong_side_bars(r, ex, b) == 3 + 3
    assert S.scores3(r, inputs=C.score_inputs(ex))["wrong_side_bars"] == 6
    s = S.scores3(r, inputs=C.score_inputs(C.signal_exec(ctx3, "1H", buy, sell)))
    assert np.isnan(s["wrong_side_bars"]) and s["events"] == 3


def test_d_a_gap_exit_counts_the_wrong_side_bars_as_the_harness_tightens():
    """A long gapped through its stop at the open of bar 25: bar 24's level was due at that same open, so neither the
    harness (``tighten_rows``) nor the count takes it; the shim's count with ``wrong_side_mask`` is this module's."""
    S = _shim()
    src = flat(80)
    o, h, l, c = src.o.copy(), src.h.copy(), src.l.copy(), src.c.copy()
    gap = 60 * 25                                         # the open of bar 25: far below the S2 stop (fill - 0.08)
    o[gap], h[gap], l[gap], c[gap] = 99.0, 99.02, 98.98, 99.0
    mk = S.TMarket3("XAUUSDm", {"t": src.t, "o": o, "h": h, "l": l, "c": c, "spread_mean": src.sp, "n": src.n})
    ctx = S.Context3(mk)
    b = ctx.bars("1H")
    n = len(b)
    buy, sell = events(n, (20,), (40,))
    line = np.full(n, NAN)
    line[[21, 23, 24]] = 100.5                            # at or above the close: the wrong side for a long
    ex = C.signal_exec(ctx, "1H", buy, sell, exit="XAT", at_line=line)
    r = _run(mk, ex)
    assert _trades(r)[0] == (1, 60 * 21, gap, "gap stop")
    assert C.wrong_side_bars(r, ex, b) == 2                # bars 21 and 23; bar 24's level is due at the gap's open
    assert S.scores3(r, inputs=C.score_inputs(ex))["wrong_side_bars"] == 2


# ───────────────────────────── (e) the series registry (3.5) ─────────────────────────────

# PREREG 3.5's table, restated: key -> (W, merge check); PS and SNP-X by timeframe; FS's W is F (DATA.md)
PLAN_W = {"ATR(14)": (76, False), "ST (10, 3)": (53, True), "ST-PINE": (53, True), "PPST": (53, True),
          "PMAX": (53, True), "RMI": (77, True), "RMI-R": (77, True),
          "PS labels": ({"1H": 165, "4H": 267, "1D": 267}, True), "SNP-X": ({"1H": 49, "4H": 79, "1D": 79}, False),
          "SMB": (50, True), "SMB-CH": (51, False), "VST": (117, True), "VS-H": (117, True), "AT": (17, True),
          "AT-C": (18, True), "AT-R": (77, True), "HMA(200)": (212, False), "EMA(200)": (461, False),
          "SMA(200)": (199, False), "ADX(14, 14)": (90, False), "EMA(50) of 1D": (116, False),
          "the slope of that EMA(50)": (117, False), "RSI(14)": (77, False), "SMA(20) of volume": (20, False),
          "study 2's ribbon": (76, True), "study 2's dashboard": (None, True), "study 2's Heikin Ashi": (7, True)}
PLAN_VOLUME = {"RMI": 14, "PS labels": 20, "VST": 10, "AT": 14, "AT-C": 14, "SMA(20) of volume": 20}   # Part 3


def test_e_the_registry_is_3_5s_table():
    keys = [s.key for s in C.all_series()]
    assert set(PLAN_W) <= set(keys) and not any("HMA(55)" in k or "HULL" in k for k in keys)   # Hull: not tested
    for key, (w, merge) in PLAN_W.items():
        s = C.get(key)
        assert s.merge is merge, key
        for tf in s.tfs:
            assert s.w[tf] == (w[tf] if isinstance(w, dict) else w), (key, tf)
            assert C.warmup(C.Read(key, tf, "")) == s.w[tf]
        assert s.tfs == (("1D",) if "1D" in key or "EMA(50)" in key else C.TFS), key
        assert s.zero_run == PLAN_VOLUME.get(key, 0) and s.volume is (key in PLAN_VOLUME), key
    assert C.get("PS labels").day_first == ("1H", "4H")                  # the VWAP on intraday charts only
    assert C.get("AT").exact == ("at",) and C.get("SMB").exact == ("tp", "tp1", "tp2", "sl")   # 3.5 Part 2
    with pytest.raises(KeyError):
        C.get("HULL")
    with pytest.raises(ValueError):
        C.warmup(C.Read("EMA(50) of 1D", "4H", ""))


def test_e_register_derive_attach_and_their_checks():
    try:
        s = C.derive("PS labels", "TEST PS labels (A+ Only)", compute=lambda o, h, l, c, v, t, **_: {"x": c > 0})
        assert s.w == C.get("PS labels").w and s.merge and s.volume and s.day_first == ("1H", "4H")
        assert C.register(s) is s                                    # the same table fields again: allowed
        with pytest.raises(ValueError):
            C.register(C.SeriesSpec("TEST PS labels (A+ Only)", C.TFS, {t: 1 for t in C.TFS}, True))
        t = C.attach("TEST PS labels (A+ Only)", lambda o, h, l, c, v, t, **_: {"y": c > 0})
        assert t.table() == s.table() and t.compute is not s.compute and t.compute_ctx is None
        u = C.attach("TEST PS labels (A+ Only)", compute_ctx=lambda ctx, tf: {})    # the other kind replaces it
        assert u.compute is None and u.compute_ctx is not None and u.table() == s.table()
        for bad in (dict(), dict(compute=t.compute, compute_ctx=u.compute_ctx)):
            with pytest.raises(ValueError):
                C.attach("TEST PS labels (A+ Only)", **bad)          # one of the two, exactly
        d = C.derive("study 2's dashboard", "TEST dashboard")         # a derived series has its own computation
        assert d.compute is None and d.compute_ctx is None and d.w == C.get("study 2's dashboard").w
    finally:
        C.unregister("TEST PS labels (A+ Only)")
        C.unregister("TEST dashboard")
    with pytest.raises(KeyError):
        C.get("TEST PS labels (A+ Only)")
    for bad in (dict(tfs=("2H",), w={"2H": 1}), dict(w={"1H": 1}), dict(w={t: -1 for t in C.TFS}),
                dict(w={t: 1.5 for t in C.TFS}), dict(volume=True), dict(zero_run=3),
                dict(volume=True, zero_run=3, day_first=("2H",)),
                dict(compute=lambda *a, **k: {}, compute_ctx=lambda ctx, tf: {})):
        kw = dict(key="TEST", tfs=C.TFS, w={t: 1 for t in C.TFS}, merge=False)
        kw.update(bad)
        with pytest.raises(ValueError):
            C.SeriesSpec(**kw)


def test_e_reads_of_composes_atr_the_signal_the_filter_and_the_exit():
    R = C.Read
    v = C.variant("XAUUSDm", "1H", "smb", "SMB", filt="D50")
    assert C.reads_of(v) == (R("ATR(14)", "1H", ""), R("SMB", "1H", ""), R("EMA(50) of 1D", "1D", ""))
    v = C.variant("BTCUSDm", "4H", "ppst", "PP", filt="STH")
    assert C.reads_of(v) == (R("ATR(14)", "4H", ""), R("PPST", "4H", ""), R("ST (10, 3)", "1D", ""))
    v = C.variant("BTCUSDm", "1H", "st", "ST", filt="STH")                # ST read on 1H and on 4H
    assert C.reads_of(v)[1:] == (R("ST (10, 3)", "1H", ""), R("ST (10, 3)", "4H", ""))
    v = C.variant("BTCUSDm", "4H", "smb", "SMB", filt="VOL")
    assert C.reads_of(v)[-1] == R("SMA(20) of volume", "4H", "auto")
    v = C.variant("BTCUSDm", "4H", "at", "AT-TICK", status="sensitivity", volume="tick")
    assert C.reads_of(v) == (R("ATR(14)", "4H", ""), R("AT", "4H", "tick"))
    v = C.variant("BTCUSDm", "4H", "combo", "SNP", exit="XAT", signal="ps")
    assert C.reads_of(v) == (R("ATR(14)", "4H", ""), R("PS labels", "4H", "auto"), R("AT", "4H", "auto"))
    v = C.variant("XAUUSDm", "4H", "combo", "SMB", exit="XM2", signal="smb")
    assert C.reads_of(v)[-1] == R("study 2's Heikin Ashi", "4H", "")
    v = C.variant("XAUUSDm", "1H", "combo", "PP", filt="FR", signal="ppst")
    assert C.reads_of(v)[-1] == R("study 2's ribbon", "4H", "")           # FR on 1H reads the 4H ribbon
    v = C.variant("XAUUSDm", "4H", "combo", "PMAX", filt="AG-PPST", signal="pmax")
    assert C.reads_of(v)[1:] == (R("PMAX", "4H", ""), R("PPST", "4H", ""))
    v = C.variant("XAUUSDm", "4H", "pmax", "PMAX", "LO", "D50", "XPX", status="sensitivity")
    assert C.reads_of(v) == (R("ATR(14)", "4H", ""), R("PMAX", "4H", ""), R("EMA(50) of 1D", "1D", ""))
    v = C.variant("XAUUSDm", "4H", "ps", "SNP-A", series="NOT REGISTERED")
    with pytest.raises(KeyError):
        C.reads_of(v)


@pytest.mark.parametrize("tf", C.TFS)
def test_e_every_filter_series_is_registered_on_its_timeframe(tf):
    for filt in C.FILTERS:
        if filt in C.HIGHER_ONLY and tf not in C.HIGHER_ONLY[filt]:
            continue
        pairs = C.filter_reads(filt, tf)
        assert pairs == tuple(tuple(p) for p in F3.series_of(filt, tf))
        for key, rtf in pairs:
            assert rtf in C.get(key).tfs, (filt, key, rtf)


def test_e_compute_is_causal_and_equals_the_filters(gold):
    """Every compute this module gives: one array per bar, a prefix of the bars gives a prefix of the values (bars
    0 .. t only), run B (``start=``) is the compute on the bars from that bar on, and the filter series give the
    filters' own masks on their timeframe."""
    for spec in C.all_series():
        if spec.compute is None:
            continue
        for tf in [t for t in spec.tfs if t in ("4H", "1D")]:
            read = C.Read(spec.key, tf, "auto" if spec.volume else "")
            out = C.series_values(gold, read)
            b = gold.bars(tf)
            k = len(b) * 2 // 3
            v = None if not spec.volume else np.asarray(gold.volume(tf), np.float64)
            kw = dict(tf=tf, symbol="XAUUSDm", tick=0.001)
            cut = spec.compute(b.o[:k], b.h[:k], b.l[:k], b.c[:k], None if v is None else v[:k], b.t[:k],
                               tc=b.tc[:k], **kw)
            for name, a in out.items():
                assert np.array_equal(np.asarray(cut[name]), np.asarray(a)[:k], equal_nan=True), (spec.key, name)
            s = len(b) // 4                                                # run B from bar s (3.5 Part 2)
            late = C.series_values(gold, read, start=s)
            want = spec.compute(b.o[s:], b.h[s:], b.l[s:], b.c[s:], None if v is None else v[s:], b.t[s:],
                                tc=b.tc[s:], **kw)
            assert set(late) == set(out), spec.key
            for name, a in late.items():
                assert len(a) == len(b) - s and np.array_equal(np.asarray(want[name]), a, equal_nan=True), spec.key
    pairs = {"EMA(200)": ("E200", "above", "below"), "SMA(200)": ("F1", "above", "below"),
             "RSI(14)": ("O50", "above", "below"), "HMA(200)": ("HF200", "above", "below"),
             "SMA(20) of volume": ("VOL", "above", "above"), "ADX(14, 14)": ("ADX20", "above_20", "above_20"),
             "study 2's ribbon": ("FR", "up", "down")}
    for key, (filt, up, dn) in pairs.items():
        tf = "1D"
        out = C.series_values(gold, C.Read(key, tf, "auto" if C.get(key).volume else ""))
        al, ash = F3.allow(gold, tf, filt)
        assert np.array_equal(out[up], al) and np.array_equal(out[dn], ash), key
    out = C.series_values(gold, C.Read("ST (10, 3)", "4H", ""))
    al, ash = F3.allow(gold, "4H", "AG-ST")
    assert np.array_equal(out["direction"] == 1, al) and np.array_equal(out["direction"] == -1, ash)
    out = C.series_values(gold, C.Read("EMA(50) of 1D", "1D", ""))
    al, ash = F3.allow(gold, "1D", "D50B")
    assert np.array_equal(out["above"], al) and np.array_equal(out["below"], ash)
    out = C.series_values(gold, C.Read("study 2's Heikin Ashi", "4H", ""))
    ov = H.overlay_arrays(gold, "4H", "M2")
    assert np.array_equal(out["tighten_long"], np.isfinite(ov["tighten_long"]))
    rmi = C.get("RMI")                 # the RMI module attaches its compute, not this layer: none, or the RMI module's
    assert rmi.compute_ctx is None and (rmi.compute is None
                                        or rmi.compute.__module__ == "backtesting.research.tradeiq3_rules_rmi")
    C.register(C.SeriesSpec("TEST unattached", ("4H",), {"4H": 1}, False))      # a series no module attaches
    try:                                                    # refused in any session, whatever else is imported
        with pytest.raises(ValueError, match="no compute attached yet"):
            C.series_values(gold, C.Read("TEST unattached", "4H", ""))
    finally:
        C.unregister("TEST unattached")
    n = len(gold.bars("4H"))
    for bad in (-1, n, 2.0, True):
        with pytest.raises(ValueError):
            C.series_values(gold, C.Read("ST (10, 3)", "4H", ""), start=bad)


def test_e_the_compute_protocol_passes_the_close_times_timeframe_symbol_and_tick(gold):
    """3.5's compute(o, h, l, c, v, t, *, tc, tf, symbol, tick): the keywords that PS needs (6.4: the preset by chart
    seconds, the plan's rounding and thresholds by the tick) reach every compute, with the market's own tick."""
    S = _shim()
    seen = []

    def probe(o, h, l, c, v, t, *, tc, tf, symbol, tick):
        seen.append({"tf": tf, "symbol": symbol, "tick": tick, "n": len(c), "v": None if v is None else len(v),
                     "v_writeable": None if v is None else bool(np.asarray(v).flags.writeable)})
        return {"tc_after_t": np.asarray(tc) > np.asarray(t), "x": np.asarray(c) > 0}
    try:
        C.register(C.SeriesSpec("TEST probe", ("1H", "4H"), {"1H": 1, "4H": 1}, True, compute=probe))
        C.register(C.SeriesSpec("TEST probe volume", ("4H",), {"4H": 1}, True, compute=probe, volume=True,
                                zero_run=3))
        b = gold.bars("4H")
        out = C.series_values(gold, C.Read("TEST probe", "4H", ""))
        assert out["tc_after_t"].all() and seen[-1] == {"tf": "4H", "symbol": "XAUUSDm", "tick": 0.001,
                                                        "n": len(b), "v": None, "v_writeable": None}
        C.series_values(gold, C.Read("TEST probe", "1H", ""), start=7)
        assert seen[-1]["tf"] == "1H" and seen[-1]["n"] == len(gold.bars("1H")) - 7
        for src in ("auto", "tick"):
            C.series_values(gold, C.Read("TEST probe volume", "4H", src), start=5)
            assert seen[-1]["n"] == seen[-1]["v"] == len(b) - 5 and seen[-1]["v_writeable"] is False
        assert np.asarray(gold.volume("4H")).flags.writeable                       # the bars' own volume untouched
        src = walk(10, 7, symbol="BTCUSDm", sp=5.0)
        btc = S.Context3(S.TMarket3("BTCUSDm", {"t": src.t, "o": src.o, "h": src.h, "l": src.l, "c": src.c,
                                                "spread_mean": src.sp, "n": src.n}))
        C.series_values(btc, C.Read("TEST probe", "4H", ""))
        assert (seen[-1]["symbol"], seen[-1]["tick"]) == ("BTCUSDm", 0.01)       # the tick of each market (6.4)
        C.series_values(btc, C.Read("TEST probe volume", "4H", "tick"))
        with pytest.raises(ValueError):                                          # Context3: no klines were set
            C.series_values(btc, C.Read("TEST probe volume", "4H", "auto"))
        with pytest.raises(TypeError):                                           # study 2's Context: not that path
            C.series_values(M.Context(src), C.Read("TEST probe volume", "4H", "auto"))
        with pytest.raises(ValueError):
            C.series_values(gold, C.Read("TEST probe volume", "4H", "binance"))
    finally:
        C.unregister("TEST probe")
        C.unregister("TEST probe volume")


def test_e_the_ps_pattern_attaches_one_compute_for_every_preset_and_tick(gold):
    """The PS module's pattern (the module docstring): ``tf`` gives the preset by chart seconds and ``tick`` the
    market's tick, so ``series_values`` equals the port called with them directly, on every timeframe."""
    from backtesting.research import tradeiq3_ind_ps as PS

    def labels(o, h, l, c, v, t, *, tc, tf, tick, **_):
        out = PS.ps(o, h, l, c, v, t=t, tc=tc, tf_seconds=tf, mintick=tick)
        return {"long": out["signal"] == 1, "short": out["signal"] == -1, "reentry": out["signal_reentry"]}
    try:
        C.derive("PS labels", "TEST PS labels", labels)
        hits = 0
        for tf in C.TFS:
            b = gold.bars(tf)
            got = C.series_values(gold, C.Read("TEST PS labels", tf, "auto"))
            want = PS.ps(b.o, b.h, b.l, b.c, gold.volume(tf), t=b.t, tc=b.tc, tf_seconds=tf, mintick=0.001)
            assert np.array_equal(got["long"], want["signal"] == 1) and np.array_equal(got["short"],
                                                                                         want["signal"] == -1), tf
            hits += int(got["long"].sum() + got["short"].sum())
        assert hits > 0                                                    # labels printed: the pattern is exercised
    finally:
        C.unregister("TEST PS labels")


def test_e_fs_is_computed_on_the_context_with_its_first_ready_bar(gold400):
    """FS (3.5: W = F, merge check yes) reads study 2's dashboard rows of several timeframes, so it has a
    ``compute_ctx``: its allow flags and ``ready`` (reading 19), monotone, whose first True bar is F. Its run B is a
    late-start market (``cut_market(..., start=)``), not a slice."""
    mk = gold400
    ctx = M.Context(mk)
    spec = C.get("study 2's dashboard")
    assert spec.compute is None and spec.compute_ctx is not None and set(spec.w.values()) == {None}
    first = {}
    for tf in C.TFS:
        out = C.series_values(ctx, C.Read("study 2's dashboard", tf, ""))
        al, ash = F3.allow(ctx, tf, "FS")
        assert np.array_equal(out["long"], al) and np.array_equal(out["short"], ash), tf
        r = out["ready"]
        assert r.dtype == bool and not r[0] and r[-1] and (np.diff(r.astype(np.int8)) >= 0).all(), tf
        first[tf] = int(ctx.bars(tf).tc[int(np.argmax(r))])              # F's close time
    # every chart waits for the same slowest row (the weekly one here): its F lies a weekend at most from the others'
    assert max(first.values()) - min(first.values()) <= 3 * DAY
    with pytest.raises(ValueError):
        C.series_values(ctx, C.Read("study 2's dashboard", "4H", ""), start=5)
    b = ctx.bars("4H")
    k = int(np.searchsorted(b.t, int(mk.t[0]) + 7 * 86400))               # run B: 7 days after the data start
    late = M.Context(C.cut_market(mk, mk.end_s, start=int(b.t[k])))
    assert np.array_equal(late.bars("4H").t, b.t[k:]) and np.array_equal(late.bars("4H").c, b.c[k:])
    out_b = C.series_values(late, C.Read("study 2's dashboard", "4H", ""))
    assert len(out_b["ready"]) == len(b) - k
    assert int(np.argmax(out_b["ready"])) + k >= int(np.argmax(C.series_values(ctx, C.Read(
        "study 2's dashboard", "4H", ""))["ready"]))                      # a later start is ready no earlier


# ───────────────────────────── (f) the truncation test (7.5 item 2) ─────────────────────────────

def _st_rule(ctx, tf="4H", filt="E200", exit="XTL"):
    b = ctx.bars(tf)
    o = ST.st(b.o, b.h, b.l, b.c)
    kw = {"lines": (o["up"], o["dn"])} if exit == "XTL" else {}
    return C.signal_exec(ctx, tf, o["buy"], o["sell"], filt=filt, exit=exit, **kw)


def _peek_rule(ctx, tf="1H"):
    """A planted one-bar peek: a buy at bar t when the NEXT bar closes higher, a sell when it closes lower."""
    b = ctx.bars(tf)
    nxt = np.append(b.c[1:], NAN)
    with np.errstate(invalid="ignore"):
        up, dn = nxt > b.c + 3.0, nxt < b.c - 3.0
    return C.signal_exec(ctx, tf, up, dn)


def test_f_causal_rules_pass_on_synthetic_markets():
    mk = walk(60, 21)
    full = _st_rule(M.Context(mk))
    assert len(full.entries) >= 10 and len(full.event_bars) >= 20                    # enough decisions to test
    assert C.truncation_check(mk, _st_rule) == []
    assert C.truncation_check(mk, _st_rule, at=full.entries.bar.tolist()) == []      # at every entry
    assert C.truncation_check(mk, lambda c: _st_rule(c, "1H", "STH", "X0"), samples=6) == []
    gold_like = walk(120, 22, weekends=True)                    # gold's sessions: Sunday stubs merge into Monday
    C.assert_causal(gold_like, lambda c: _st_rule(c, "4H", "D50", "XM2"), samples=6)
    C.assert_causal(gold_like, lambda c: _st_rule(c, "1H", "E200-1D", "X0"), samples=6)
    d1 = _st_rule(M.Context(gold_like), "1D", "F0", "XT2")
    assert len(d1.entries) >= 5
    C.assert_causal(gold_like, lambda c: _st_rule(c, "1D", "F0", "XT2"), at=d1.entries.bar.tolist())

    def at_rule(c):
        b = c.bars("4H")
        a = AT.at(b.o, b.h, b.l, b.c, b.vol)
        return C.signal_exec(c, "4H", a["BUY"], a["SELL"], exit="XAT", at_line=a["at"])
    C.assert_causal(gold_like, at_rule, samples=6)


def test_f_the_planted_one_bar_peek_is_caught():
    mk = walk(30, 23)
    bad = C.truncation_check(mk, _peek_rule)
    assert bad and {m.what for m in bad} & {"buy", "sell", "entries.bar"}
    with pytest.raises(AssertionError):
        C.assert_causal(mk, _peek_rule)
    # caught at the decision bars themselves: the cut at t removes the bar t + 1 the rule read
    full = _peek_rule(M.Context(mk))
    t = int(full.entries.bar[len(full.entries) // 2])
    hit = C.truncation_check(mk, _peek_rule, at=[t])
    assert hit and {m.bar for m in hit} == {t} and "entries.bar" in {m.what for m in hit}
    # a causal rule on the same market passes at that bar
    assert C.truncation_check(mk, lambda c: _st_rule(c, "1H", "F0", "X0"), at=[t]) == []


def test_f_without_values_a_failure_says_only_that_it_failed():
    """7.5 item 2 also runs on the real markets, whose bars outside dv a test may not print (3.4; 11 item 9): with
    ``values=False`` a mismatch keeps only its field, and ``assert_causal`` prints no bar, value or count."""
    mk = walk(30, 23)
    full = C.truncation_check(mk, _peek_rule)
    bare = C.truncation_check(mk, _peek_rule, values=False)
    assert full and bare == [C.Mismatch(-1, w, "") for w in sorted({m.what for m in full})]
    assert len(bare) < len(full)                                     # one per field, not per bar: no count of bars
    with pytest.raises(AssertionError) as caught:
        C.assert_causal(mk, _peek_rule, values=False)
    msg = str(caught.value)
    assert msg == ("decisions change when later bars are removed (PREREG 7.5 item 2); with values=False nothing "
                   "more is printed (PREREG 3.4, 11 item 9)")
    assert C.truncation_check(mk, lambda c: _st_rule(c, "1H", "F0", "X0"), values=False, samples=4) == []
    C.assert_causal(mk, lambda c: _st_rule(c, "1H", "F0", "X0"), values=False, samples=4)


def test_f_fs_takes_golds_trading_schedule_as_known_and_the_check_skips_those_bars(gold400):
    """Reading 17: FS's weekly row closes with the week's last 1D bar (gold: Saturday 00:00), but a market cut there
    builds that week as forming until Monday 00:00 (study 2's DEVIATIONS 1). ``fs_calendar_bars`` gives exactly the
    bars where the cut reads the week before: the week-closing bars and, in a week with a short Friday, the bars after
    its Thursday close. An FS row passes the truncation test with ``skip=`` those bars; BTC has none."""
    fri = T0 + 32 * DAY                                     # Friday 2021-04-02: three hours of bars, merged on
    mk = walk(70, 26, weekends=True, drop=((fri + 3 * 3600, fri + DAY),))
    ctx = M.Context(mk)
    week_tc = ctx.bars("1W").tc
    for tf in C.TFS:
        b = ctx.bars(tf)
        cal = C.fs_calendar_bars(ctx, tf)
        assert not cal.flags.writeable and cal.dtype == bool
        closing = np.isin(b.tc, week_tc)
        extra = np.flatnonzero(cal & ~closing)
        assert (cal | ~closing).all()                       # every week-closing bar (gold's Saturday 00:00) ...
        # ... and on the short Friday the bars that close after Thursday's week close, before the weekend
        assert ((b.tc[extra] > fri) & (b.tc[extra] < fri + 3 * 3600 + 3600 * 4)).all()
        assert len(extra) == {"1H": 3, "4H": 1, "1D": 0}[tf], tf
        week = F3.fs_week(ctx, tf)
        rng = np.random.default_rng(3)
        ts = np.concatenate([np.flatnonzero(cal)[:6], rng.choice(np.flatnonzero(~cal)[:-1], 6, replace=False)])
        for t in ts:
            cw = F3.fs_week(M.Context(C.cut_market(mk, int(b.tc[t]))), tf)[t]
            assert cw == (week[t] - 1 if cal[t] else week[t]), (tf, int(t))
    assert not C.fs_calendar_bars(M.Context(walk(30, 27, symbol="BTCUSDm", sp=5.0)), "4H").any()   # 24/7 weeks

    # an FS row with an event at every week-closing 4H bar: the cut may read FS otherwise there, and only there
    gold = gold400

    def fs_row(c):                                                                # a rule of bar times: causal
        bb = c.bars("4H")
        sat = ((bb.tc // DAY + 3) % 7 == 5) & (bb.tc % DAY == 0)                 # closes on Saturday 00:00
        j = np.flatnonzero(sat) + 3
        sell = np.zeros(len(bb), bool)
        sell[j[j < len(bb)]] = True
        return C.signal_exec(c, "4H", sat, sell, filt="FS")
    gctx = M.Context(gold)
    cal4 = C.fs_calendar_bars(gctx, "4H")
    full = fs_row(gctx)
    al, _ = F3.allow(gctx, "4H", "FS")
    changed = [int(t) for t in np.flatnonzero(cal4)[:-1]
               if F3.allow(M.Context(C.cut_market(gold, int(gctx.bars("4H").tc[t]))), "4H", "FS")[0][t] != al[t]]
    assert changed                                                   # the schedule matters at some of them
    bad = C.truncation_check(gold, fs_row, at=changed)
    assert bad and {m.bar for m in bad} == set(changed) and "entries.bar" in {m.what for m in bad}
    assert C.truncation_check(gold, fs_row, at=changed, skip=cal4) == []           # skipped: nothing to compare
    C.assert_causal(gold, fs_row, skip=cal4, samples=6)
    C.assert_causal(gold, fs_row, skip=cal4, at=full.entries.bar[full.entries.bar < len(cal4) - 1][::4])


def test_f_decisions_cut_own_exits_and_compare_mappings():
    mk = flat(60)
    ctx = M.Context(mk)
    E = M.entries([20, 30], [1, -1], stop_dist=1.0, exit_bar=[25, 45])
    ex = M.event_exec("1H", entries=E)
    d = C.decisions(ex, 28)
    assert d["entries.bar"].tolist() == [20] and d["entries.exit_bar"].tolist() == [25]
    d = C.decisions(ex, 40)
    assert d["entries.bar"].tolist() == [20, 30] and d["entries.exit_bar"].tolist() == [25, -1]   # 45: not yet
    arrays = {"x": np.arange(len(ctx.bars("1H"))) % 7 == 0}
    assert C.truncation_check(mk, lambda c: {"x": np.arange(len(c.bars("1H"))) % 7 == 0}, "1H") == []
    assert C.decisions(arrays, 3)["x"].tolist() == [True, False, False, False]
    with pytest.raises(ValueError):
        C.truncation_check(mk, lambda c: arrays)                   # arrays need the timeframe


def test_f_cut_market_keeps_the_bars_and_the_klines():
    mk = walk(10, 24, symbol="BTCUSDm", sp=5.0)
    hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange(240, dtype=np.int64)
    mk._binance = {"t": hours, "volume": np.arange(240, dtype=np.float64), "off_hour": np.zeros(240, bool)}
    b = mk.tbars("4H")
    cut = C.cut_market(mk, int(b.tc[20]))
    cb = cut.tbars("4H")
    assert len(cb) == 21 and np.array_equal(cb.c, b.c[:21]) and np.array_equal(cb.tc, b.tc[:21])
    assert cut.end_s == int(b.tc[20]) and cut._binance["t"][-1] + 3600 <= cut.end_s
    assert np.array_equal(cut._binance["volume"], mk._binance["volume"][:len(cut._binance["t"])])
    with pytest.raises(TypeError):
        C.cut_market(mk.costed(1.5), int(b.tc[20]))
    # a late start (3.5 Part 2's run B of a series of several timeframes): the M1 bars and klines from that open on
    late = C.cut_market(mk, mk.end_s, start=int(b.t[6]))
    lb = late.tbars("4H")
    assert type(late) is type(mk) and late.end_s == mk.end_s and int(late.t[0]) == int(b.t[6])
    assert np.array_equal(lb.t, b.t[6:]) and np.array_equal(lb.c, b.c[6:]) and np.array_equal(lb.vol, b.vol[6:])
    keep = (mk._binance["t"] >= b.t[6]) & (mk._binance["t"] + 3600 <= mk.end_s)
    assert np.array_equal(late._binance["t"], mk._binance["t"][keep])
    assert np.array_equal(late._binance["volume"], mk._binance["volume"][keep])
    both = C.cut_market(mk, int(b.tc[20]), start=int(b.t[6]))
    assert np.array_equal(both.tbars("4H").c, b.c[6:21])
    for bad in (dict(end=int(b.tc[5]), start=int(b.t[6])), dict(end=mk.end_s, start=int(b.t[6]) + 60)):
        with pytest.raises(ValueError):                    # nothing left; a late start inside an hour with klines
            C.cut_market(mk, **bad)
    gold = walk(5, 24)
    assert int(C.cut_market(gold, gold.end_s, start=int(gold.t[0]) + 90).t[0]) == int(gold.t[0]) + 120   # no klines


def test_f_on_the_shims_markets_the_cut_keeps_the_class_the_klines_and_context3():
    S = _shim()
    src = walk(12, 25, symbol="BTCUSDm", sp=5.0)
    m1 = {"t": src.t, "o": src.o, "h": src.h, "l": src.l, "c": src.c, "spread_mean": src.sp, "n": src.n}
    mk = S.TMarket3("BTCUSDm", m1)
    hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange(12 * 24, dtype=np.int64)
    mk._binance = {"t": hours, "volume": 1.0 + (np.arange(len(hours)) % 17).astype(np.float64),
                   "off_hour": np.zeros(len(hours), bool)}          # synthetic klines, as set_klines3 sets them
    mk.klines = {"root": "synthetic", "last_day": "2021-03-12"}
    full = S.Context3(mk)
    b = full.bars("4H")
    cut = C.cut_market(mk, int(b.tc[30]))
    assert isinstance(cut, S.TMarket3) and cut.klines == mk.klines
    cv = S.Context3(cut).volume("4H")
    assert np.array_equal(cv[:31], np.asarray(full.volume("4H"))[:31])     # Binance volume of the bars kept

    def vol_rule(c):                                                       # reads the Binance volume (VOL)
        bb = c.bars("4H")
        o = ST.st(bb.o, bb.h, bb.l, bb.c)
        return C.signal_exec(c, "4H", o["buy"], o["sell"], filt="VOL")
    C.assert_causal(mk, vol_rule, samples=5)                               # default context: Context3


# ───────────────────────────── (g) words, (h) hygiene ─────────────────────────────

def test_g_every_token_has_words_and_rows_read_in_words():
    for kind, tokens_ in (("side", C.SIDES), ("exit", C.EXITS), ("stop", C.STOPS), ("filter", C.FILTERS),
                          ("status", C.STATUSES)):
        for t in tokens_:
            assert len(C.words(kind, t)) > 8, (kind, t)
    with pytest.raises(ValueError):
        C.words("exit", "X9")
    with pytest.raises(ValueError):
        C.words("colour", "X0")
    v = C.variant("XAUUSDm", "4H", "pmax", "PMAX", "LO", "D50", "XTL")
    s = C.describe_row(v, "Profit Maximizer's flips (EMA(10) of hl2 against its ATR bands)")
    for part in (C.SIDE_WORDS["LO"], C.EXIT_WORDS["XTL"], C.STOP_WORDS["S2"], C.FILTER_WORDS["D50"], "4H bars"):
        assert part in s
    assert "never closes a trade" in s
    s2 = C.describe_row(C.variant("XAUUSDm", "4H", "st", "ST"), "x")
    assert "never closes" not in s2
    # an S0 row has no stop (4.5): its exit words say so, and nothing about a stop or a target ending a trade
    s0 = C.describe_row(C.variant("XAUUSDm", "4H", "st", "ST-SAR", "LS", "F0", "X0", "S0"), "x")
    assert C.STOP_WORDS["S0"] in s0 and C.exit_words("X0", "S0") in s0 and "out only at the opposite event" in s0
    assert "out at the stop" not in s0 and "after a stop or a target" not in s0
    assert C.EXIT_WORDS["X0"] in s2 and "after a stop or a target" in s2 and "out only" not in s2
    for x in C.EXITS:
        for st in C.STOPS:
            if st != "S0":
                assert C.exit_words(x, st) == C.EXIT_WORDS[x], (x, st)
            elif x != "X0":
                with pytest.raises(ValueError):                           # S0 pairs with X0 only in the plan
                    C.exit_words(x, st)
    for bad in (("X9", "S0"), ("X9", "S2"), ("X0", "S9")):
        with pytest.raises(ValueError):
            C.exit_words(*bad)


FORBIDDEN = {"load", "load_market", "load_m1", "load_binance", "binance_volume", "run", "run_exec", "run_variant",
             "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "run_path", "account"}


@pytest.mark.parametrize("path", ["backtesting/research/tradeiq3_rules_common.py",
                                  "tests/test_tradeiq3_rules_common.py"])
def test_h_no_loader_or_scorer_of_studies_1_2_is_called(path):
    """PREREG 3.3: study 4's code calls no loader or scorer of tradeiq_market, tradeiq2_market, external or store, and
    assigns to no module attribute of theirs (the shim's static test is the study's; this is the module's own)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    mods = {"M", "TM", "X", "store", "M2", "F2", "external", "tradeiq_market", "tradeiq2_market"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in mods:
                assert node.func.attr not in FORBIDDEN, f"{path}:{node.lineno}: {node.func.value.id}.{node.func.attr}"
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "monkeypatch":
                raise AssertionError(f"{path}:{node.lineno}: monkeypatch")
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id in mods:
                    raise AssertionError(f"{path}:{node.lineno}: assigns {tgt.value.id}.{tgt.attr}")
