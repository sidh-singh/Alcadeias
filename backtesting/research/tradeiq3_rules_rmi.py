"""
RMI Trend Sniper (TZack88) as rules (study 4, PREREG 6.3): the rmi module of the driver (``tradeiq3.py``), with
``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx, variants)`` and
``plan_counts(symbol)``, what the combo module reads of RMI (``main_signal(ctx, tf)``), the two series of the warm-up
rule it owns (3.5, registered at import), and the extras of PREREG 8.2's claim 33, claim 67's and 7.12's RMI pairs
and 8.4's statement.

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_rmi as R
    ctx = S.Context3(S.load3("BTCUSDm"))        # the shim's guarded market (BTC: its Binance klines set, PREREG 2.3)
    vs = R.variants("BTCUSDm")                  # 71 rows on BTC, 69 on gold, V and K on each claim market (6.3, 6.11)
    ex = R.build(vs[0], ctx)                    # a C.SignalExec (a tradeiq2_market.Exec) of BTCUSDm|1H|RMI|RMI|LS|...
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))     # the shim scores it (4.1, 4.6)
    buy, sell = R.main_signal(ctx, "4H")        # RMI's BUY / SELL, for the combo module's RMI rows (6.10)
    rows = R.claim33(ev)                        # claim 33 for the driver's claims command (after both freezes)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): 6.3 (the RMI
rows, their tokens, statuses and counts), 6's shared part (the base set, the exit variants, the video's rows V, K, V1H
and VLO, the ids, eligibility), 6.11 (the claim-market rows), 6.12 (the counts), 2.3 (volume), 3.5 (the series "RMI:
events, state; RMI-R" of the warm-up table, W 77, the merge check, the MFI's zero-volume window of 14), 4.1-4.5
(execution, the video's protocol X0 with the stop S2, costs, R and R14, the exit and stop tokens XT2, XT3, XBE and
S0), 5.3-5.5 (the filters, CF, O50 and ADX20GE, and how a filter applies), 7.1-7.2 (family RMI, the statuses), 7.12
(the pairs), 8.1-8.2 (claim 33; claims 28-35) and 8.4 (the RMI statement), reading 19 of section 10. The
specification is ``survey/spec_rmi.md``; the indicator is the reconciled port A ``tradeiq3_ind_rmi`` (equal bit for
bit to port B on the study's bars, ``porting/rmi.md``), every input the script's default: length 14, levels 66 and 30,
the hard-coded EMA(5) seeded with the first close (6.3). The video's protocol, the ids, the statuses and the series
registry are ``tradeiq3_rules_common`` (C); the filters ``tradeiq3_filters``; the execution study 2's engine through
the shim ``tradeiq3_market``. This module loads nothing; it builds Execs, ids and words, and its claim extra executes
through the shim's ``run_exec3`` and ``metrics3`` only. Nothing is tuned: every number is the plan's, with its section.
The script is "RMI Trend Sniper" (Pine v5, MPL-2.0, (c) TZack88), third-party code, restated in words and never
copied.

The rows (6.3; per symbol: gold 69, BTC 71; 6.11: V and K on each claim market)
-------------------------------------------------------------------------------
======================================================= ======= ========== ========== ======= ===== ===== ===========
rows                                                    side    TF         filters    exit    stop  count status
======================================================= ======= ========== ========== ======= ===== ===== ===========
RMI, the base set (C.base_set)                          LS, LO  1H 4H 1D   CF (5.4)   X0      S2    38    eligible
RMI, the exits (C.exit_variants; K = ADX20, K4)         LS, LO  4H         F0, ADX20  XT2     S2    12    eligible
                                                                                      XT3 XBE
RMI-ST: the state with no stop ("green candles")        LS, LO  1H 4H 1D   F0         X0      S0    6     eligible
RMI-R: RSI(14) alone in place of x (a control)          LS, LO  1H 4H 1D   F0         X0      S2    6     eligible
RMI with O50: another oscillator as the filter          LS, LO  1H 4H 1D   O50        X0      S2    6     eligible
RMI with ADX >= 20                                      LS      4H         ADX20GE    X0      S2    1     sensitivity
RMI-TICK: BTC on Exness tick volume (BTC only)          LS, LO  4H         F0         X0      S2    2     sensitivity
======================================================= ======= ========== ========== ======= ===== ===== ===========

68 eligible on each symbol; 1 sensitivity row on gold, 3 on BTC (``C.expected_rows('rmi', symbol)``). The ids are
``symbol|tf|RMI|rule|side|filter|exit|stop`` (6), the rule tokens RMI, RMI-ST, RMI-R and RMI-TICK (the O50 and ADX20GE
rows are the main rule RMI with that filter): ``XAUUSDm|4H|RMI|RMI|LS|ADX20|X0|S2`` is K4 = K(RMI),
``XAUUSDm|1H|RMI|RMI-ST|LO|F0|X0|S0`` an RMI-ST row, ``BTCUSDm|4H|RMI|RMI-TICK|LS|F0|X0|S2`` an RMI-TICK row. The
video's rows are base-set rows: V(RMI) = ``RMI|4H|LS|F0|X0|S2``, K(RMI) = ``RMI|4H|LS|ADX20|X0|S2``, V1H(RMI) =
``RMI|1H|LS|F0|X0|S2``, VLO(RMI) = ``RMI|4H|LO|F0|X0|S2``. RMI has no ATR of its own (its ATR(30) draws the display
band only), so no SA rows (4.5), no XTL (4.5: ST, PPST, PMAX and AT only) and no C1 extras (5.4). On EURUSDm, GBPUSDm,
USDJPYm and USTECm (6.11) the rows are V(RMI) and K(RMI), status "claim-market information", on each market's own tick
volume (2.3). 6.12's RMI line: 69 rows on gold and 71 on BTC, 66 selectable, 2 not examinable (the two 1D rows with
E200: EMA(200) of 1D needs 461 bars, 3.5), 1 / 3 not eligible (the sensitivities); ``DATA.md``'s counts decide which
rows are examinable, not this module. None is COMBO: RMI's HF200, FS, FR and XM2 rows are the combo module's, on
``main_signal``.

What a row does (6.3, 4.2, 4.5, 5.5)
------------------------------------
* THE SIGNAL (6.3; spec section 4; reading 19): port A on the bid bars of the row's timeframe from the data start. x =
  (RSI(14) of the close + MFI(14) of hlc3) / 2, the MFI on the row's volume (2.3). The state turns positive on a bar
  where x[t - 1] < 66, x[t] > 66, x[t] > 30 and the EMA(5) of the close rose (EMA5[t] - EMA5[t - 1] above 0): all
  strict, the BUY a strict cross. It turns negative on any bar where x[t] < 30 and the EMA(5) fell: the SELL is a
  level test. The EMA(5) is seeded with the first close. A BUY event is the state turning positive, a SELL event the
  state turning negative; they alternate after the first, which can be of either side (the state is neither before
  it). The rules by their rule token:
  - RMI (the base set, the exits, the O50 and ADX20GE rows, the claim-market rows): the BUY / SELL events on 2.3's
    volume;
  - RMI-ST: the same events with no stop (S0), so the row trades the state: on LS a SELL closes the long and opens the
    short at the same open, and the row is long while the state is positive and short while it is negative, from its
    first event inside the window on; on LO it is long while positive and flat while negative (reading 1);
  - RMI-R: the events of RSI(14) of the close alone in place of x (port A's ``osc="rsi"``: the levels, both tests'
    strictness, the EMA(5) and the state unchanged); no event reads volume (reading 2);
  - RMI-TICK (BTC only): the RMI events with the MFI on Exness BTC tick volume.
* VOLUME (2.3): "auto" is gold's tick volume and BTC's Binance BTCUSDT spot volume (an hour without a kline has volume
  0 and adds to neither money flow; only the shim's ``Context3`` serves it, ``tradeiq3_filters.volume``), and on a
  claim or transfer market its own tick volume (7.10: "A BTC champion that reads Binance volume reads tick volume on
  a transfer market"); "tick" is the bars' tick volume (the sum of the M1 tick counts), RMI-TICK's source.
* THE PROTOCOL (4.2, ``tradeiq3_rules_common.signal_exec`` through ``exec_of``): a long candidate at every BUY, on LS
  rows a short one at every SELL, decided at the bar's close and filled at the next M1 open; the filter allows the side
  at that close (5.5: O50 a long while RSI(14) is above 50 and a short while below; ADX20 and ADX20GE both sides while
  ADX(14, 14) is above 20, at or above it) or there is no candidate; stop S2 = 2 x ATR(14) of the signal timeframe at
  the decision bar from the fill (a candidate without a positive ATR(14) opens nothing); no target; the opposite event
  exits at the next M1 open whatever the filter says (reading 3) and reverses where its own entry is allowed; after a
  stop the row is flat until the next event, which for RMI is always of the other side (4.2 step 6); LO rows take no
  short. The exit and stop tokens add (4.5): XT2 / XT3 a target at 2 x / 3 x the initial risk from the fill; XBE the
  stop to the fill after 1 x the risk in favour; S0 (RMI-ST) no stop, R measured on 2 x ATR(14) at the decision bar.

The series of the warm-up rule (3.5), registered at import
----------------------------------------------------------
``tradeiq3_rules_common`` registers 3.5's table; this module attaches the computations of its rows on port A, giving
the discrete values a row reads (Part 2's merge check compares them; RMI has no level a rule reads, so no exact one):

    "RMI"     (W 77, merge; MFI zero run 14)   buy, sell and state (+1 positive, -1 negative, 0 neither)
    "RMI-R"   (W 77, merge; no volume)         the same of the RSI-only line

A row's reads are ``C.reads_of(v)``: ATR(14) of its timeframe, its ``params['series']`` ("RMI" for RMI, RMI-ST and
RMI-TICK, the last with ``params['volume'] = 'tick'``; "RMI-R" for RMI-R) and its filter's series (O50: "RSI(14)";
ADX20 and ADX20GE: "ADX(14, 14)").

What is known when (no look-ahead)
----------------------------------
Every value of bar t that a row hands the harness is final at t's close: port A's events and state use bars 0 .. t
only (the RSI the closes, the MFI the hlc3 and volumes of bars t - 13 .. t, the EMA the closes, the events x of t and
t - 1; its docstring), ATR(14) and the filters bars closed by then (5.2). The harness fills each decision at the next
M1 open and acts on exits from bar e + 1. So the rows are causal; the tests check it with ``C.assert_causal`` on
synthetic markets and, through the memory lock with ``values=False``, on the real ones.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-----------------------------------------------------------------------------------
1. RMI-ST, "the state with no stop", trades the events of the state's changes with X0 and S0 under 4.2, as ST-SAR
   does ("always in on LS; long or flat on LO", 6.1): on LS the row is long while the state is positive and short
   while it is negative from its first event inside the window on (4.1: a state already running at the window's start
   is not entered, as a trend is not); on LO it is long or flat. Its series is "RMI" (3.5: "RMI: events, state").
2. RMI-R's line is port A's ``osc="rsi"``: RSI(14) of the close (L21-L23, study 1's ``tradeiq_ind.rsi(close, 14)`` bit
   for bit, the RSI of the O50 filter) in place of L25's mean wherever L31-L36 read it. Port A still computes L24's MFI
   under ``osc="rsi"`` and so requires a volume, which no event reads; this module hands it a constant volume of
   ``RSI_ONLY_VOLUME`` (1) a bar, so RMI-R reads no volume of the market: 3.5's "RMI-R" has no zero-volume rule and
   BTC's RMI-R rows need no klines. The tests show its events equal under any volume.
3. The merge-check outputs of "RMI" and "RMI-R" are buy, sell and state (+1 / -1 / 0; "events, state", 3.5, Part 2's
   "the side or state (+1, -1, 0)"). The display band (the range-weighted average, the ATR(30) band) is read by no
   rule and is not compared; ``exact`` stays empty, as registered. Each also gives ``valid``, F's flag for DATA.md
   part 2 (2.4: "Each series' first valid bar F on the real bars"; the data module's reading 7, which reads it and
   leaves it out of the merge check): True where the line both tests read, ``rsi_mfi`` (the mean of RSI(14) and
   MFI(14), RMI-R's RSI(14)), exists, from bar 14 (3.5's "RSI(14) from bar 14"; port A's first possible event).
4. Volume "auto" is ``tradeiq3_filters.volume`` (the function ``C.series_values`` reads), so a BTC row's MFI reads the
   Binance volume only through the shim's ``Context3`` and a study 2 Context is refused; "tick" is a read-only float
   copy of the bars' tick volume.
5. ``main_signal`` gives the main rule's events (the BUY / SELL of x on 2.3's volume) on the timeframe asked: the
   combo module's RMI rows (HF200; FS, FR and XM2, C7) trade them.
6. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used, as study 2's
   modules did) and their transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its
   ``from_id``); anything else raises.
7. Claim 33 (``claim33``): per market of gold and BTC and per claim window (``cw``, graded; after both freezes ``e1``,
   information, 8.1), on 4H (graded, D) and on 1H and 1D (8.2: "The same on 1H and 1D as information"): PF(ADX20) >
   PF(O50), PF being 8.1's ``pf_r`` (gross R won / gross R lost) of RMI|tf|LS|ADX20|X0|S2 and RMI|tf|LS|O50|X0|S2 at
   x1.0. The extra executes the two rows itself through the shim (``build``, ``run_exec3``, ``metrics3``: the same
   run as the results' row). A PF that does not exist (no trade with a finite R) makes the part "cannot be tested
   here"; an infinite PF (no losing trade) is compared as a number (above any finite PF; not above another infinite
   one).
8. 7.12's pairs that only this script has (``pairs``): RMI-R against RMI with the same tokens (timeframe, side, F0,
   X0, S2): does volume help? (C5). RMI-TICK, RMI-ST and the sensitivity are not among 7.12's pairs (their filter or
   side swaps are 7.12's generic pairs, which need no module code). Claim 67's RMI pairs (``claim67_pairs``): X0
   against XT2 and XT3 on 4H with F0, LS and LO; RMI has no plan of its own (no SNP-M or SMB-X1 counterpart).

The claims (8.2, 8.4; the extras the driver looks up by name)
------------------------------------------------------------
* ``claim33(ev)`` (claim 33: "Don't add another oscillator": trend strength helps more than an oscillator): reading
  7. ``ev`` provides ``ev.symbols`` (the markets graded: gold and BTC), ``ev.context(symbol)`` (the shim's
  ``Context3`` from the data start) and optionally ``ev.windows`` (default ``("cw",)``) and ``ev.span(window,
  symbol)`` (default ``tradeiq3_market.window_span3``), as the other rule modules' extras read it. A row's keys are
  ``CLAIM_KEYS`` (claim, part, symbol, window, rows, test, class, holds: True / False / None when it cannot be tested,
  verdict, note, start and end of the window) and the figures ``tf``, ``pf_adx20``, ``pf_o50``, ``trades_adx20``,
  ``trades_o50`` and ``information``. It is computed with the exam, after both freezes (3.4); before them it runs only
  on synthetic markets (the tests). ``claim33_pairs(symbol)`` gives its pairs and ``claim33_part`` grades one.
* ``claim67_pairs(symbol)``, ``pairs(symbol)``: reading 8.
* ``code_facts()``: 8.4's RMI statement, settled by the code: the line is the average of RSI and MFI; the buy is a
  strict cross above 66 while the fast EMA rises; the sell is a level below 30, and it also needs the EMA to fall; the
  fast EMA is EMA(5). Each row: the statement, what the port gives, and whether it holds there.
* No claim of 8.2 measures RMI's port itself (claims 26, 48, 55 and 58 name other ports), and claims 28-32 and 34 read
  only the rows' results, so they are the driver's, with no module code: 28 reads V(RMI)'s ``trades`` per
  market-year and per month, ``win_rate_r``, ``pf_r``, ``r_per_year`` and ``r_per_year_x2`` on ``cw``; 29 ``pf_r`` on
  ``cw-a``, ``cw-b`` and ``cw``; 30 ``pf_r`` on gold and (information) on USTECm; 31 the R of the trades that exit in
  2022 and in 2025; 32 K(RMI)'s ``pf_r`` on ``cw`` and on its halves; 34 the median holding time (``hold_h``) and the
  mean winner in R of V(RMI) against V(ST). The parts of claims 10, 13-22, 66 and 68 that name V(RMI), K(RMI),
  V1H(RMI) or RMI's 4H STH rows read the rows' results as well. Claim 35 cannot be tested here (no BNB, 8.5).
"""

from __future__ import annotations

import math
from typing import Dict, List, Mapping, Sequence, Tuple

import numpy as np

from . import tradeiq_ind as I
from . import tradeiq2_market as M
from . import tradeiq3_filters as F3
from . import tradeiq3_ind_rmi as RMI
from . import tradeiq3_rules_common as C

__all__ = ["MODULE", "KEY", "FAMILY", "MAIN", "TFS", "SIDES", "VOLUMES", "OSCS", "RULES", "OSC_OF", "SERIES",
           "RSI_ONLY_VOLUME", "SIGNAL_WORDS", "CLAIM_KEYS", "CLAIM_WINDOWS", "CLAIM33",
           "variants", "row_of", "build", "describe", "warm", "plan_counts", "events_of", "signal_words",
           "main_signal", "rmi_of", "port_params", "volume_of", "rsi_only", "discrete",
           "claim33", "claim33_pairs", "claim33_part", "claim67_pairs", "pairs", "code_facts"]

MODULE = "tradeiq3_rules_rmi"                # the Context cache's module key
KEY = "rmi"                                  # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]                    # 7.1: RMI
MAIN = C.MAIN_RULE[KEY]                      # 6: the main rule token, "RMI"
TFS = C.TFS                                  # 5.1: 1H, 4H, 1D
SIDES = C.SIDES                              # LS, LO
VOLUMES = C.VOLUMES                          # 2.3: "auto" (gold tick, BTC Binance), "tick" (RMI-TICK)
OSCS = ("rsi_mfi", "rsi")                    # the line L31-L36 read: L25's mean (the script) or RSI(14) alone (RMI-R)
RULES = C.RULES[KEY]                         # 6.3: RMI, RMI-ST, RMI-R, RMI-TICK
EXTRA_TFS = ("4H",)                          # 6.3: the ADX20GE row and RMI-TICK run on 4H only
OSC_OF: Dict[str, str] = {"RMI": "rsi_mfi", "RMI-ST": "rsi_mfi", "RMI-TICK": "rsi_mfi", "RMI-R": "rsi"}
SERIES: Dict[str, str] = {"RMI": C.MAIN_SERIES[KEY], "RMI-R": C.RULE_SERIES["RMI-R"]}    # 3.5: "RMI", "RMI-R"
RSI_ONLY_VOLUME = 1.0                        # reading 2: the volume port A's L24 computes with under osc="rsi"
VIDEO_FILTER = C.VIDEO_FILTER[KEY]           # 6.3: K = ADX20 (K4)
NAN = math.nan


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_source(volume: str = "auto", osc: str = "rsi_mfi") -> None:
    if volume not in VOLUMES:
        raise ValueError(f"volume {volume!r}: one of {', '.join(VOLUMES)} (PREREG 2.3)")
    if osc not in OSCS:
        raise ValueError(f"osc {osc!r}: one of {', '.join(OSCS)} (the script's line, or RMI-R's RSI alone, 6.3)")


def _check(tf: str, volume: str = "auto", osc: str = "rsi_mfi") -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: RMI's rows run on {', '.join(TFS)} (PREREG 5.1)")
    _check_source(volume, osc)


# ───────────────────────────── the indicator, cached in the Context ─────────────────────────────

def port_params(volume: str = "auto", osc: str = "rsi_mfi") -> Dict[str, str]:
    """The cache key of port A's output in the Context (with ``MODULE`` and the timeframe): the line and, for the
    script's line, the volume source (the RSI-only line reads none, so its key has no source)."""
    _check_source(volume, osc)
    return {"series": "RMI", "osc": osc, "volume": volume if osc == "rsi_mfi" else ""}


def volume_of(ctx: M.Context, tf: str, volume: str = "auto") -> np.ndarray:
    """The volume the MFI reads on ``ctx.bars(tf)``, read-only (2.3): "auto" through ``tradeiq3_filters.volume``
    (gold's and every other market's tick volume, BTC's Binance BTCUSDT volume served only by the shim's ``Context3``,
    which refuses any other path to the klines); "tick" a float copy of the bars' tick volume."""
    _check(tf, volume)
    if volume == "auto":
        return F3.volume(ctx, tf)
    return ctx.get(MODULE, tf, {"series": "tick volume"},
                   lambda: _ro(np.array(ctx.volume(tf, "tick"), dtype=np.float64)))


def rsi_only(o, h, l, c) -> Dict[str, np.ndarray]:
    """RMI-R's computation (6.3: "RSI(14) alone in place of x"; reading 2): port A with ``osc="rsi"`` on one chart's
    bars, with the constant volume ``RSI_ONLY_VOLUME`` a bar that its L24 needs and no event reads. Every key of
    ``tradeiq3_ind_rmi.KEYS``."""
    n = len(np.asarray(c))
    return RMI.rmi(o, h, l, c, np.full(n, RSI_ONLY_VOLUME), osc="rsi")


def rmi_of(ctx: M.Context, tf: str, volume: str = "auto", osc: str = "rsi_mfi") -> Mapping[str, np.ndarray]:
    """
    Port A (``tradeiq3_ind_rmi.rmi``) on the bid bars ``ctx.bars(tf)`` with the script's defaults (length 14, levels
    66 and 30), every key of ``tradeiq3_ind_rmi.KEYS`` read-only, cached under (MODULE, tf, ``port_params``): the
    script's line on ``volume_of(ctx, tf, volume)``, or RMI-R's RSI-only line (``osc='rsi'``: ``rsi_only``, no volume
    of the market read). Every value of bar t is known at its close (the port's docstring).
    """
    _check(tf, volume, osc)

    def make():
        b = ctx.bars(tf)
        out = rsi_only(b.o, b.h, b.l, b.c) if osc == "rsi" else RMI.rmi(b.o, b.h, b.l, b.c, volume_of(ctx, tf, volume))
        if tuple(out) != RMI.KEYS or any(len(x) != len(b) for x in out.values()):
            raise AssertionError("RMI port A's contract changed (tradeiq3_ind_rmi.KEYS)")
        return {k: _ro(x) for k, x in out.items()}
    return ctx.get(MODULE, tf, port_params(volume, osc), make)


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """RMI's main rule events (6: the main signal): the BUY and SELL events per bar of ``ctx.bars(tf)``, known at each
    bar's close, the script's line on 2.3's volume ("auto"). The combo module's RMI rows (HF200; FS, FR, XM2) trade
    these."""
    o = rmi_of(ctx, tf)
    return o["BUY"], o["SELL"]


def discrete(out: Mapping[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """What 3.5's merge check compares of a port output (reading 3): ``buy`` and ``sell`` (the BUY / SELL events) and
    ``state`` (int8: +1 positive, -1 negative, 0 neither, before the first event); and ``valid``, F's flag (reading
    3: the bars on which the line ``rsi_mfi`` exists), which the merge check leaves out."""
    pos, neg = np.asarray(out["positive"], bool), np.asarray(out["negative"], bool)
    if (pos & neg).any():
        raise AssertionError("RMI's state is positive and negative on one bar")
    with np.errstate(invalid="ignore"):
        valid = np.isfinite(np.asarray(out["rsi_mfi"], np.float64))
    return {"buy": np.array(out["BUY"], bool), "sell": np.array(out["SELL"], bool),
            "state": np.where(pos, 1, np.where(neg, -1, 0)).astype(np.int8), "valid": valid}


# ───────────────────────────── the series of the warm-up rule (3.5) ─────────────────────────────

def _c_rmi(o, h, l, c, v, t, **_):
    return discrete(RMI.rmi(o, h, l, c, v))


def _c_rmi_r(o, h, l, c, v, t, **_):
    return discrete(rsi_only(o, h, l, c))


def _register() -> None:
    """3.5's series of this script: the computes of "RMI" (the MFI on the read's volume) and "RMI-R" (no volume),
    registered with their table fields by the shared layer (W 77, the merge check, no exact level; "RMI" with the
    MFI's zero-volume window of 14)."""
    C.attach(SERIES["RMI"], _c_rmi)
    C.attach(SERIES["RMI-R"], _c_rmi_r)


_register()


# ───────────────────────────── the rows (6.3, 6.11) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY the rows of PREREG 6.3 for ``symbol`` (the module docstring's table): on gold and BTC the rows every script
    shares (``C.shared_rows``: the base set and the exit variants on 4H with F0 and ADX20) and then RMI-ST, RMI-R, the
    O50 rows, the ADX20GE row and, on BTC, RMI-TICK; on a claim market V(RMI) and K(RMI) (6.11, claim-market
    information); none on a transfer market (7.10 moves the frozen champions there with ``C.transfer_variant``).
    Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    out += [C.variant(symbol, tf, KEY, "RMI-ST", side, "F0", "X0", "S0") for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, "RMI-R", side) for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, MAIN, side, "O50") for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, MAIN, "LS", "ADX20GE", status="sensitivity") for tf in EXTRA_TFS]
    if symbol == C.BTC:
        out += [C.variant(symbol, tf, KEY, "RMI-TICK", side, status="sensitivity", volume="tick")
                for tf in EXTRA_TFS for side in SIDES]
    return out


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        vs = variants(symbol)
        table = {v.id: v for v in vs}
        if len(table) != len(vs):
            raise AssertionError("duplicate ids in the RMI grid")
        _CANON[symbol] = table
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's), or
    for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row its ``params['from_id']`` names. Raises
    ValueError for anything that is not a row of PREREG 6.3 or 6.11 (reading 6).
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_rmi.variants)")
    if variant.symbol in C.TRANSFER_SYMBOLS:
        src = str((variant.params or {}).get("from_id", ""))
        frozen = None
        try:
            origin = C.parse_id(src)
        except ValueError:
            origin = None
        if origin is not None and origin.symbol in C.SYMBOLS:
            frozen = _canonical(origin.symbol).get(src)
        tv = None if frozen is None else C.transfer_variant(frozen, variant.symbol)
        if tv is None or tv.id != variant.id or (tv.tf, tv.family) != (variant.tf, variant.family):
            raise ValueError(f"{variant.id}: not a transfer copy of a row of PREREG 6.3 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family, v.script) != (variant.tf, variant.family, variant.script):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.3 / 6.11 (tradeiq3_rules_rmi.variants)")
    return v


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12): gold {(RMI, eligible):
    68, (RMI, sensitivity): 1}, BTC the same with 3 sensitivity rows, a claim market {(RMI, claim-market information):
    2}."""
    return C.plan_counts(variants(symbol))


# ───────────────────────────── the rows' Execs (4.2, 4.5, 6.3) ─────────────────────────────

def events_of(ctx: M.Context, variant: M.Variant) -> Tuple[Mapping[str, np.ndarray], np.ndarray, np.ndarray]:
    """(port A's output, buy, sell) of a row on ``ctx.bars(v.tf)``: RMI, RMI-ST and RMI-TICK the BUY / SELL events of
    the script's line on the row's volume, RMI-R those of the RSI-only line (6.3)."""
    v = row_of(variant)
    p = v.params
    o = rmi_of(ctx, v.tf, str(p["volume"]), OSC_OF[p["rule"]])
    return o, o["BUY"], o["SELL"]


def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The Exec of one row of ``variants`` (or its transfer copy): its events (``events_of``) under the video's protocol
    with the row's side, filter, exit and stop (``C.exec_of``). No token of RMI's rows reads anything beyond the events:
    XT2, XT3 and XBE are measured in the initial risk, and S0 (RMI-ST) measures R on 2 x ATR(14), both from the
    protocol. The Exec's label is the row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    _, buy, sell = events_of(ctx, v)
    return C.exec_of(ctx, v, buy, sell)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: port A's output on
    each row's timeframe, line and volume, and what ``signal_exec`` reads (``C.warm_row``: ATR(14), the filter)."""
    for variant in variants_:
        v = row_of(variant)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        events_of(ctx, v)
        C.warm_row(ctx, v)


# ───────────────────────────── the rows in words (FINALISTS.md) ─────────────────────────────

def _volume_words(symbol: str, volume: str) -> str:
    if volume == "tick":
        return ("Exness BTC tick volume, a sensitivity (PREREG 2.3)" if symbol == C.BTC
                else "the market's tick volume")
    if symbol == C.BTC:
        return "Binance BTCUSDT spot volume (PREREG 2.3)"
    return "gold's tick volume" if symbol == C.GOLD else "the market's tick volume"


SIGNAL_WORDS: Dict[str, str] = {
    "RMI": "",
    "RMI-ST": ("traded as the state, the video's \"green candles mean long\": with no stop the row is long while the "
               "state is positive and, on LS rows, short while it is negative (on LO rows flat), from its first event "
               "inside the window on"),
    "RMI-R": "a control: does volume help?",
    "RMI-TICK": "on BTC's Exness tick volume in place of Binance BTCUSDT volume (a sensitivity)",
}


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``)."""
    v = row_of(variant)
    p = v.params
    rule = p["rule"]
    if rule == "RMI-R":
        line = ("RSI(14) of the close alone in place of the script's line (the mean of RSI(14) and MFI(14); no volume "
                "is read)")
    else:
        line = ("the script's line x = (RSI(14) of the close + MFI(14) of hlc3) / 2, the MFI on "
                f"{_volume_words(v.symbol, str(p['volume']))}")
    sig = ("RMI Trend Sniper's (TZack88; length 14, levels 66 and 30) BUY and SELL events on "
           f"{line}: the state turns positive on a bar where the line crosses above 66 (the bar before strictly below "
           "66, this bar strictly above 66 and above 30) while the EMA(5) of the close rises (this bar's value "
           "strictly above the previous bar's; the EMA seeded with the first close), and negative on any bar where the "
           "line is below 30 while the EMA(5) falls (a level test, not a cross); a BUY is the state turning positive, "
           "a SELL the state turning negative, and they alternate after the first, which can be of either side")
    extra = SIGNAL_WORDS[rule]
    return f"{sig}; {extra}" if extra else sig


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): ``C.describe_row`` with the row's events in words."""
    v = row_of(variant)
    return C.describe_row(v, signal_words(v))


# ───────────────────────────── the claims (8.2: 33, 67; 7.12; 8.4) ─────────────────────────────

CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end")
CLAIM_WINDOWS = ("cw", "e1")          # 8.1: the claims on cw; after both freezes the same table on e1, information
# 8.2 claim 33: "RMI with ADX20 and with O50, 4H, LS: PF(ADX20) > PF(O50): D. The same on 1H and 1D as information"
CLAIM33 = {"tf": "4H", "info_tfs": ("1H", "1D"), "side": "LS", "trend": "ADX20", "oscillator": "O50",
           "text": "PF (gross R won / gross R lost) of RMI with ADX20 strictly above that of RMI with O50, at x1.0"}


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    if callable(fn):
        return tuple(fn(window, symbol))
    from . import tradeiq3_market as S
    return S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    w = getattr(ev, "windows", None)
    out = ((w,) if isinstance(w, str) else tuple(w)) if w else ("cw",)
    bad = [x for x in out if x not in CLAIM_WINDOWS]
    if bad:
        raise ValueError(f"claim 33 is graded on cw, and after both freezes shown on e1 (PREREG 8.1); not {bad}")
    return out


def _symbols(ev) -> List[str]:
    return [s for s in getattr(ev, "symbols", C.SYMBOLS) if s in C.SYMBOLS]


def claim33_pairs(symbol: str) -> List[Tuple[str, str, str, str]]:
    """Claim 33's pairs on gold or BTC (8.2): (timeframe, the ADX20 row's id, the O50 row's id, its role), LS, F0's
    tokens otherwise (X0, S2): 4H graded ("D"), 1H and 1D "information". None on another market (8.2: G, B)."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for tf in (CLAIM33["tf"],) + tuple(CLAIM33["info_tfs"]):
        a = C.make_id(symbol, tf, FAMILY, MAIN, CLAIM33["side"], CLAIM33["trend"], "X0", "S2")
        o = C.make_id(symbol, tf, FAMILY, MAIN, CLAIM33["side"], CLAIM33["oscillator"], "X0", "S2")
        out.append((tf, a, o, "D" if tf == CLAIM33["tf"] else "information"))
    ids = set(_canonical(symbol))
    if not all(a in ids and o in ids for _, a, o, _ in out):
        raise AssertionError("claim 33's pairs are rows of the grid")
    return out


def claim33_part(symbol: str, window: str, tf: str, role: str, adx_id: str, o50_id: str, pf_adx: float,
                 pf_o50: float, n_adx: int, n_o50: int, start: str, end: str) -> Dict[str, object]:
    """One part of claim 33 (reading 7): D, PF(ADX20) > PF(O50) strictly; None (cannot be tested here) when either PF
    does not exist (NaN: no trade with a finite R); an infinite PF compares as a number. Graded on 4H and ``cw``; the
    1H and 1D parts and every ``e1`` part are information."""
    pa, po = float(pf_adx), float(pf_o50)
    testable = not (math.isnan(pa) or math.isnan(po))
    holds = bool(pa > po) if testable else None
    info = role != "D" or window != "cw"
    verdict = ("holds" if holds else "does not hold") if testable else \
        "cannot be tested here (a PF that does not exist: no trade with a finite R)"
    note = ("graded (8.1)" if not info else
            "information (8.2: the same on 1H and 1D)" if role != "D" else "information (8.1: the claims on e1)")
    return {"claim": 33, "part": f"PF(ADX20) > PF(O50) on {tf}", "symbol": symbol, "window": window,
            "rows": f"{adx_id} against {o50_id}", "test": CLAIM33["text"], "class": "D", "holds": holds,
            "verdict": verdict, "note": f"{note}; PF {pa:.4g} (ADX20, {int(n_adx)} trades) against {po:.4g} (O50, "
                                        f"{int(n_o50)} trades)",
            "start": str(start), "end": str(end), "tf": tf, "pf_adx20": pa, "pf_o50": po, "trades_adx20": int(n_adx),
            "trades_o50": int(n_o50), "information": info}


def claim33(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-33 extra (8.2 claim 33: "Don't add another oscillator": trend strength helps more than an
    oscillator): per market of ``ev.symbols`` (gold, BTC) and claim window of ``ev.windows`` (``cw`` graded; ``e1``
    information, after both freezes), for each pair of ``claim33_pairs``, the two rows executed at x1.0 on the window
    through the shim (``build``, ``run_exec3``, ``metrics3``'s ``pf_r``: the same run as the results' row), graded by
    ``claim33_part`` (reading 7).
    """
    from . import tradeiq3_market as S
    out: List[Dict[str, object]] = []
    windows = _windows(ev)
    for s in _symbols(ev):
        ctx = ev.context(s)
        canon = _canonical(s)
        for w in windows:
            a, z = _span(ev, w, s)
            for tf, ia, io, role in claim33_pairs(s):
                got = {}
                for vid in (ia, io):
                    m = S.metrics3(S.run_exec3(ctx.mk, build(canon[vid], ctx), a, z, 1.0))
                    got[vid] = (float(m["pf_r"]), int(m["r_trades"]))
                out.append(claim33_part(s, w, tf, role, ia, io, got[ia][0], got[io][0], got[ia][1], got[io][1], a, z))
    return out


def claim67_pairs(symbol: str) -> List[Tuple[str, str]]:
    """Claim 67's RMI pairs on a symbol (8.2: 4H, F0, LS and LO; X0 against XT2 and XT3): (the X0 row's id, the other
    row's id). X0 wins a pair when its R14 per year is strictly higher (4.4). None off gold and BTC."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for side in SIDES:
        x0 = C.make_id(symbol, "4H", FAMILY, MAIN, side, "F0", "X0", "S2")
        for x in ("XT2", "XT3"):
            out.append((x0, C.make_id(symbol, "4H", FAMILY, MAIN, side, "F0", x, "S2")))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b in out):
        raise AssertionError("claim 67's RMI pairs are rows of the grid")
    return out


def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pairs that only this script has, on a symbol (reading 8): (the row, the row it is paired with, what is
    compared): RMI-R against RMI with the same tokens (timeframe, side, F0, X0, S2): does volume help? Every other pair
    of 7.12 that holds an RMI row swaps one shared token (the filter, the exit, the side) and needs no module code."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for tf in TFS:
        for side in SIDES:
            out.append((C.make_id(symbol, tf, FAMILY, "RMI-R", side, "F0", "X0", "S2"),
                        C.make_id(symbol, tf, FAMILY, MAIN, side, "F0", "X0", "S2"),
                        "RMI-R against RMI: does volume help? (RSI(14) alone in place of the mean of RSI and MFI)"))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b, _ in out):
        raise AssertionError("7.12's RMI pairs are rows of the grid")
    return out


def _fact(statement: str, code: str, holds: bool) -> Dict[str, object]:
    return {"statement": statement, "code": code, "holds": bool(holds)}


def code_facts() -> List[Dict[str, object]]:
    """
    8.4's RMI statement, settled by the code (``porting/rmi.md`` section 1 confirms each part): "The average of RSI
    and MFI; a buy on a cross above 66 while a fast EMA rises; a sell below 30: true. The sell also needs the EMA to
    fall, and the fast EMA is EMA(5)." Each row: the statement, what the port gives, and whether it holds there: the
    line on a short synthetic series (port A's x against (RSI(14) + MFI(14)) / 2, its RSI against study 1's
    ``tradeiq_ind.rsi``), the levels and the EMA's length from the port's constants, and the two tests on exact
    values through the port's own event function. No market data is read.
    """
    d = RMI.DEFAULTS
    rng = np.random.default_rng(20261129)
    c = 100.0 + np.cumsum(rng.normal(0.0, 1.0, 120))
    h, lo = c + np.abs(rng.normal(0.0, 0.5, 120)), c - np.abs(rng.normal(0.0, 0.5, 120))
    out = RMI.rmi(c, h, lo, c, rng.uniform(1.0, 10.0, 120))
    mean_ok = (np.array_equal((out["rsi"] + out["mf"]) / 2.0, out["rsi_mfi"], equal_nan=True)
               and np.array_equal(out["rsi"], I.rsi(c, int(d["length"])), equal_nan=True)
               and np.isfinite(out["rsi_mfi"][int(d["length"]):]).all())

    def ev(x, de):
        return RMI.events(np.asarray(x, np.float64), np.asarray(de, np.float64), int(d["pmom"]), int(d["nmom"]))
    up, dn = [NAN, 1.0], [NAN, -1.0]
    buy_ok = (bool(ev([60.0, 70.0], up)["p_mom"][1]) and not ev([60.0, 70.0], dn)["p_mom"][1]
              and not ev([66.0, 70.0], up)["p_mom"][1] and not ev([60.0, 66.0], up)["p_mom"][1])
    sell_ok = (bool(ev([40.0, 29.0], dn)["n_mom"][1]) and bool(ev([29.0, 28.0], dn)["n_mom"][1])
               and not ev([40.0, 30.0], dn)["n_mom"][1])
    sell_ema = not ev([40.0, 29.0], up)["n_mom"][1] and not ev([40.0, 29.0], [NAN, 0.0])["n_mom"][1]
    return [
        _fact("the line is the average of RSI and MFI",
              f"x = (RSI({d['length']}) of the close + MFI({d['length']}) of hlc3) / 2 (L25; the RSI is study 1's "
              "house RSI bit for bit)", mean_ok),
        _fact("a buy on a cross above 66 while a fast EMA rises",
              f"x[t-1] < {d['pmom']} < x[t], x[t] > {d['nmom']} and EMA({RMI.EMA_LEN})[t] - EMA({RMI.EMA_LEN})[t-1] "
              "> 0, all strict (L31-L34)", int(d["pmom"]) == 66 and buy_ok),
        _fact("a sell below 30", f"x[t] < {d['nmom']}: a level, not a cross (L36)", int(d["nmom"]) == 30 and sell_ok),
        _fact("the sell also needs the EMA to fall",
              f"and EMA({RMI.EMA_LEN})[t] - EMA({RMI.EMA_LEN})[t-1] < 0, strict (L37)", sell_ema),
        _fact("the fast EMA is EMA(5)", f"ta.ema(close, {RMI.EMA_LEN}), hard-coded (L34, L37), seeded with the first "
              "close", int(RMI.EMA_LEN) == 5),
    ]
