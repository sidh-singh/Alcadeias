"""Row-count arithmetic of study 4's PREREG and round 2's PREREG, as used for the freeze of 29 Nov 2026 (no market data).

The plans' tables govern; this script only shows how their totals were derived. Run: python3 prereg_counts.py"""

# Row-count arithmetic for study 4's PREREG and round 2's PREREG (scratch; no market data).
# Revised 29 Nov 2026 for the freeze: the Hull Suite is not tested (owner, 29 Nov 2026, about 01:05 IST), so there is
# no HULL family, no HULL row and no HULL HF200 row. Round 2 has no HMA filter (it was the Hull Suite's colour rule).
#
# Study 4 status: E = eligible (selectable unless not examinable), V = VST information, N = not eligible.
import collections

# ------------------------------------------------------------------------------------------------ study 4
CF = {"1H": ["F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"],
      "4H": ["F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"],
      "1D": ["F0", "E200", "F1", "ADX20", "D50"]}
SIDES = ["LS", "LO"]
FAMILIES = ["ST", "PPST", "RMI", "PS", "PMAX", "SMB", "VST", "AT"]          # PREREG 6.1-6.8, module keys of 1.1
MAIN = {"ST": "ST", "PPST": "PP", "RMI": "RMI", "PS": "SNP", "PMAX": "PMAX", "SMB": "SMB", "VST": "VS-T", "AT": "AT"}
K = {"ST": "E200", "PPST": "E200", "RMI": "ADX20", "PS": "E200", "PMAX": "D50", "SMB": "ADX20", "VST": "E200",
     "AT": "E200"}
XTL = {"ST", "PPST", "PMAX", "AT"}
rows = []


def add(sym, fam, rule, side, tf, flt, ex, stop, status):
    rows.append(dict(sym=sym, fam=fam, rule=rule, side=side, tf=tf, flt=flt, ex=ex, stop=stop, status=status))


def script_rows(sym, fam):
    main = MAIN[fam]
    st = "V" if fam == "VST" else "E"
    for tf, fl in CF.items():                                                  # the base set: 38 rows
        for f in fl:
            for s in SIDES:
                add(sym, fam, main, s, tf, f, "X0", "S2", st)
    if fam in ("ST", "PPST", "PMAX"):                                          # the C1 extras: 8 rows
        for tf, fl in (("1H", ["E200-4H", "E200-1D", "F2-1D"]), ("4H", ["E200-1D"])):
            for f in fl:
                for s in SIDES:
                    add(sym, fam, main, s, tf, f, "X0", "S2", st)
    exits = ["XT2", "XT3", "XBE"] + (["XTL"] if fam in XTL else [])           # the exits, 4H
    for ex in exits:
        for f in ("F0", K[fam]):
            for s in SIDES:
                add(sym, fam, main, s, "4H", f, ex, "S2", st)

    def three(rule, stop="S2", ex="X0", f="F0", status=st):                    # 1H, 4H, 1D x LS, LO
        for tf in CF:
            for s in SIDES:
                add(sym, fam, rule, s, tf, f, ex, stop, status)

    def one(rule, sides=SIDES, f="F0", ex="X0", stop="S2", status="N"):       # 4H sensitivities
        for s in sides:
            add(sym, fam, rule, s, "4H", f, ex, stop, status)

    if fam == "ST":
        three("ST-SAR", stop="S0"); three("ST-PINE"); one("ST", stop="SA")
    if fam == "PPST":
        three("PP-SAR", stop="S0")
        for t in ("PP-TIE-L", "PP-TIE-R", "PP-TIE-B"):
            one(t, sides=["LS"])
        one("PP", stop="SA")
    if fam == "RMI":
        three("RMI-ST", stop="S0"); three("RMI-R"); three("RMI", f="O50")
        one("RMI", sides=["LS"], f="ADX20GE")
        if sym == "BTCUSDm":
            one("RMI-TICK")
    if fam == "PS":
        for r in ("SNP-M", "SNP-A", "SNP-AA", "SNP-X"):
            three(r, ex=("XP" if r == "SNP-M" else "X0"), stop=("SP" if r == "SNP-M" else "S2"))
        one("SNP", stop="SA"); one("SNP-V1"); one("SNP-2020")
        one("SNP-NY" if sym == "XAUUSDm" else "SNP-TICK")
    if fam == "PMAX":
        three("PMAX-SAR", stop="S0"); one("PMAX", stop="SA")
        for f in ("D50B", "D50C"):
            one("PMAX", f=f)
        one("PMAX", ex="XPX")
    if fam == "SMB":
        three("SMB-X1", ex="XP", stop="SP"); three("SMB-CH"); three("SMB", f="VOL")
        one("SMB-X3", ex="XP", stop="SP"); one("SMB", sides=["LS"], f="ADX20GE")
    if fam == "VST":
        three("VS-C"); three("VS-F"); three("VS-F", f="E200")                 # VS-E is VS-F with E200
        three("VS-G"); three("VS-H"); three("VS-P", status="N")
        one("VS-T", stop="SA"); one("VS-T", ex="XCOL")
        if sym == "BTCUSDm":
            one("VS-T-TICK")
    if fam == "AT":
        three("AT-C"); three("AT", ex="XAX"); three("AT-R")
        one("AT", stop="SA"); one("AT-ALT")
        if sym == "BTCUSDm":
            one("AT-TICK")


def combo(sym):                                                                # PREREG 6.10
    for sig, ag in (("PMAX", "AG-PPST"), ("PPST", "AG-PMAX"), ("ST", "AG-PMAX"), ("PMAX", "AG-ST")):
        for s in SIDES:
            add(sym, "COMBO", sig, s, "4H", ag, "X0", "S2", "E")
    for sc in FAMILIES:                                                        # HF200: VST's two are VST information
        for s in SIDES:
            add(sym, "COMBO", sc, s, "4H", "HF200", "X0", "S2", "V" if sc == "VST" else "E")
    for sc in ("SMB", "PS"):
        for s in SIDES:
            add(sym, "COMBO", sc, s, "4H", "F0", "XAT", "S2", "E")
    six = ["PPST", "RMI", "PS", "PMAX", "SMB", "VST"]
    for sc in six:                                                             # C7: not eligible
        for f in ("FS", "FR"):
            for s in SIDES:
                add(sym, "COMBO", sc, s, "4H", f, "X0", "S2", "N")
    for sc in ["ST"] + six:
        add(sym, "COMBO", sc, "LS", "4H", "F0", "XM2", "S2", "N")


def not_examinable(r):
    """Not examinable on a required window (gold e1 and e2, BTC e1), as PREREG 3.5 expects. Counts only E and V rows."""
    if r["status"] == "N":
        return False
    if r["tf"] == "1D" and r["flt"] == "E200":                                 # EMA(200) of 1D: W 461 > ~246 / ~316
        return True
    if r["flt"] == "E200-1D":
        return True
    if r["sym"] == "XAUUSDm" and r["fam"] == "PS" and r["tf"] == "1D" and r["rule"] in ("SNP", "SNP-M", "SNP-A", "SNP-AA"):
        return True                                                            # PS on 1D: W 267 > ~246 (gold e2)
    if (r["sym"] == "BTCUSDm" and r["fam"] == "VST" and r["tf"] == "1H"
            and r["rule"] in ("VS-T", "VS-C", "VS-F", "VS-G")):               # VST's line on Binance volume: the
        return True                                                            # 10-hour zero-volume run in e1 (3.5)
    return False


rows = []
for sym in ("XAUUSDm", "BTCUSDm"):
    for fam in FAMILIES:
        script_rows(sym, fam)
    combo(sym)

ids = collections.Counter((r["sym"], r["tf"], r["fam"], r["rule"], r["side"], r["flt"], r["ex"], r["stop"]) for r in rows)
assert not [k for k, v in ids.items() if v > 1], "duplicate row ids"

print("=== Study 4, per symbol and family (PREREG 6.12)")
print("family | rows | selectable | not examinable | VST info rows (examinable) | not eligible")
grand = 0
for sym in ("XAUUSDm", "BTCUSDm"):
    tot = collections.Counter()
    for fam in FAMILIES + ["COMBO"]:
        t = collections.Counter()
        for r in rows:
            if r["sym"] == sym and r["fam"] == fam:
                t["rows"] += 1
                t[r["status"]] += 1
                if not_examinable(r):
                    t["nx_" + r["status"]] += 1
        sel = t["E"] - t["nx_E"]
        vex = t["V"] - t["nx_V"]
        assert t["rows"] == sel + t["nx_E"] + t["V"] + t["N"]
        print(f"{sym} {fam:6s} | {t['rows']:3d} | {sel:3d} | {t['nx_E']:2d} | {t['V']:2d} ({vex:2d}) | {t['N']:2d}")
        tot.update(t)
        tot["sel"] += sel
        tot["vex"] += vex
    print(f"{sym} TOTAL  | {tot['rows']} | {tot['sel']} | {tot['nx_E']} | {tot['V']} ({tot['vex']}) | {tot['N']}")
    grand += tot["rows"]

claim_rows = 4 * (1 + 6) * 2                    # EURUSDm, GBPUSDm, USDJPYm, USTECm x (ST and the six) x (V, K): 6.11
print(f"two symbols: {grand} rows; claim-market rows: {claim_rows}; in all: {grand + claim_rows}")

# ------------------------------------------------------------------------------------------------ round 2
# Round 2's PREREG 3.2-3.5 and 4.5. No HMA filter: HMA(55) above its value two bars back is the Hull Suite's colour.
SCRIPT_FILTERS = ["ST", "PMAX", "PPST", "AT", "RMI", "VST", "PSX", "SMB", "E200", "ADX20"]
TFS = ["H1", "H4", "D1"]
singles = [f"{f}-{tf}" for f in SCRIPT_FILTERS for tf in TFS] + ["DE50-D1"]
BASES = ["xau_v3lite", "xau_top1", "xau_top2", "btc_top2", "btc_turtle", "xau_top2_s100", "xau_top2_msd"]
TURTLE_EXITS = ["X-ST-H4", "X-ST-D1", "X-PMAX-H4", "X-PMAX-D1", "X-PPST-H4", "X-PPST-D1", "X-AT-D1"]
PAIRS_PER_BASE = 3                              # every pair among a base's three best eligible singles
n_single, n_pairs = len(singles) * len(BASES), PAIRS_PER_BASE * len(BASES)
print()
print("=== Round 2")
print(f"single filters per base: {len(singles)}; bases: {len(BASES)}; single variants: {n_single}; pairs: at most "
      f"{n_pairs}; Turtle exits: {len(TURTLE_EXITS)}; variants: at most {n_single + n_pairs + len(TURTLE_EXITS)}")

# W (bars of the filter's timeframe) as round 2's 4.5 table gives it; MERGE_DECIDES: the plan leaves T0 to the merge check.
W = {**{f"{f}-H1": 0 for f in SCRIPT_FILTERS}, "E200-H1": 461,
     **{f"{f}-H4": 205 for f in SCRIPT_FILTERS}, "E200-H4": 461,
     "ST-D1": 53, "PMAX-D1": 53, "PPST-D1": 53, "AT-D1": 17, "RMI-D1": 77, "VST-D1": 117, "PSX-D1": 205,
     "SMB-D1": 50, "E200-D1": 461, "ADX20-D1": 90, "DE50-D1": 116}
MERGE_DECIDES = {"SMB-D1"}
BARS_T0 = {"XAUUSDm": {"H1": (1280, 2750, 4250), "H4": (340, 710, 1090), "D1": (55, 117, 183)},
           "BTCUSDm": {"H1": (2160, 4340, 6550), "H4": (540, 1090, 1640), "D1": (90, 181, 273)}}
ZERO_VOLUME_T0 = {("BTCUSDm", "VST-H1"): (False, False, True)}   # 4.4: the 2018-06-26 run voids 2018Q2 and 2018Q3
TOL = 3                                          # within 3 bars of W: "borderline" in the 4.5 table


def t0_periods(sym, flt):
    """(certain, uncertain) T0 periods at whose start the filter is warm."""
    tf = flt.split("-")[-1]
    certain = uncertain = 0
    for k, bars in enumerate(BARS_T0[sym][tf]):
        if not ZERO_VOLUME_T0.get((sym, flt), (True, True, True))[k]:
            continue
        if flt in MERGE_DECIDES:
            uncertain += 1 if bars >= W[flt] - TOL else 0
        elif bars >= W[flt] + TOL:
            certain += 1
        elif bars >= W[flt] - TOL:
            uncertain += 1
    return certain, uncertain


for sym in ("XAUUSDm", "BTCUSDm"):
    elig, maybe, never = [], [], []
    for f in singles:
        c, u = t0_periods(sym, f)                # T1 and T2 are examinable for every filter (at least half their periods)
        if f.startswith("VST-") or c + u < 2:
            never.append(f)
        elif c >= 2:
            elig.append(f)
        else:
            maybe.append(f)
    print(f"{sym}: eligible {len(elig)} of {len(singles)}; possible {len(maybe)} {maybe}; never {len(never)} {never}")
    ctx = [f for f in elig + maybe if f.split("-")[0] in ("E200", "ADX20", "DE50")]
    print(f"    the video's context filters that can be candidates: {ctx}")
print(f"Turtle exits eligible: {len(TURTLE_EXITS)} (W 53 or 17 D1 / H4 bars; BTC has 90 D1 bars at 2018-04-01)")
