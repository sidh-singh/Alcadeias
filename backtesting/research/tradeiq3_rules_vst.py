"""
Volume SuperTrend AI (Zeiierman) as rules (study 4, ``backtest_results/tradeiq_supertrend/PREREG.md`` section 6.7):
the VST rows for the driver (``tradeiq3.py``) with study 2's contract, ``variants(symbol)``, ``build(variant, ctx)``,
``describe``, ``warm`` and ``plan_counts``; ``main_signal(ctx, tf)``, the triangles, which the combo module trades
(VST with HF200, and the C7 rows of 6.10); the two series of the warm-up table of 3.5 that VST's rows read (``VST``
and ``VS-H``, attached to ``tradeiq3_rules_common``'s registry at import); the zero-volume check of 6.7 (3.5 Part 3);
and the extra of claim 58 (8.2), the only claim whose measurement names the VST port.

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_rules_vst as RV
    ctx = S.Context3(S.load3("BTCUSDm"))        # to 2026-11-13; BTC's Binance klines set by load3 (2.3)
    vs = RV.variants("BTCUSDm")                  # 92 rows: 80 VST information, 6 sensitivity, 6 not eligible
    ex = RV.build(vs[0], ctx)                    # a C.SignalExec (a tradeiq2_market Exec of market entries)
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))      # the shim scores it (4.1, 4.6)
    buy, sell = RV.main_signal(ctx, "4H")        # the triangles (the combo module's VST signal)
    RV.check_zero_volume(ctx, expected)          # 6.7's assertion against DATA.md part 2: prints passed / failed only
    RV.check_data_decisions(ctx, table, windows) # the same on part 2's own table and windows (tradeiq3_data.part2)
    rows = RV.claim58(ev)                        # claim 58 for the driver's claims command (after both freezes)

The plan is ``PREREG.md`` (frozen; read with ``DEVIATIONS.md``): 1.4 question 5 (the licence), 2.3 (volume), 3.4 and
11 item 9 (what may be printed about bars outside ``dv``), 3.5 (W = 117 and the merge check of "VST and every VS row";
Part 3, zero volume), 4.1-4.5 (execution, the video's protocol, costs, R, the exit and stop tokens), 5.3-5.5 (the
filters and how they apply), 6 (the shared part), 6.7 (this table), 6.11 (the claim-market rows), 7.1-7.2 (family and
status), 8.1-8.2 (claim 58) and reading 18 of section 10. The specification is ``survey/spec_vstai.md`` and the
porting notes ``porting/vst.md``. The indicator is port A, ``tradeiq3_ind_vst`` (reconciled bit for bit with port B on
the study's bars of both symbols, both BTC volumes, and the hl2 centre of VS-H), with the script's defaults: neighbours
3, data 10, price trend WMA 20, prediction trend WMA 100, length 10, factor 3, centre WMA (6.7). Its rows are built on
``tradeiq3_rules_common`` (``C``): ``C.shared_rows`` for the shared part, ``C.variant`` for the extras and
``C.exec_of`` (the video's protocol, ``signal_exec``) for every Exec. This module loads nothing and scores nothing.

The licence (1.4 question 5; 6.7; 7.2). The script is CC BY-NC-SA 4.0 (Zeiierman), so every VST row is research and
information only: its rows run, qualify and are ranked like the others ("VST information"), and its best examinable
qualifier, the VST information champion, sits the exam; it is never a finalist and never proposed for a bot. The
script is third-party code: cited by its line numbers (``textutil -convert txt``), never copied.

The grid (6.7; per symbol)
--------------------------
Ids: ``symbol|tf|VST|rule|side|filter|exit|stop`` (6). K = E200 (K9): ``XAUUSDm|4H|VST|VS-T|LS|E200|X0|S2``.

=================================================== ====== ========== ======== ============= ==== ==== ===============
rows (rule token)                                   side   tf         filters  exit          stop n    status
=================================================== ====== ========== ======== ============= ==== ==== ===============
VS-T, the base set                                  LS, LO 1H, 4H, 1D CF (5.4) X0            S2   38   VST information
VS-T, the exits                                     LS, LO 4H         F0, E200 XT2, XT3, XBE S2   12   VST information
VS-C: the circles, "not the signal"                 LS, LO 1H, 4H, 1D F0       X0            S2   6    VST information
VS-F: every flip of the line, no gate               LS, LO 1H, 4H, 1D F0       X0            S2   6    VST information
VS-E (VS-F with E200): the EMA200 gate alone        LS, LO 1H, 4H, 1D E200     X0            S2   6    VST information
VS-G: flips gated by the bar's own label alone      LS, LO 1H, 4H, 1D F0       X0            S2   6    VST information
VS-H: the pipeline on ta.supertrend(3, 10) of hl2   LS, LO 1H, 4H, 1D F0       X0            S2   6    VST information
VS-P: a placebo (seeded)                            LS, LO 1H, 4H, 1D F0       X0            S2   6    not eligible
VS-T with its own ATR(10) stop                      LS, LO 4H         F0       X0            SA   2    sensitivity
VS-T with the colour exit                           LS, LO 4H         F0       XCOL          S2   2    sensitivity
VS-T-TICK: BTC on Exness tick volume (BTC only)     LS, LO 4H         F0       X0            S2   2    sensitivity
=================================================== ====== ========== ======== ============= ==== ==== ===============

That is 90 rows on gold and 92 on BTC, 80 of them VST information (6.12: VST's 90 / 92 rows, 0 selectable, "Not
eligible (gold / BTC)" 10 / 12, the sensitivities and VS-P together). On the claim markets (6.11: EURUSDm, GBPUSDm,
USDJPYm, USTECm) VST has V and K only, ``VS-T|4H|LS|F0|X0|S2`` and ``VS-T|4H|LS|E200|X0|S2``, claim-market information.
``C.check_counts("vst", symbol, variants(symbol))`` checks the counts against ``C.expected_rows``. Of the 80 VST
information rows of each symbol, 6.12 expects 76 (gold) and 54 (BTC) examinable on every required window: the 4 that
read E200 on 1D (461 bars of EMA(200)) fail gold's ``e2`` and BTC's ``e1``, and on BTC the 22 1H rows that read VST's
line on Binance volume (VS-T's 14, VS-C's, VS-F's, VS-E's and VS-G's 2 each) meet the zero-volume run inside ``e1``;
the driver decides that from ``C.reads_of`` and ``DATA.md``, not this module.

What the port gives each bar (``tradeiq3_ind_vst.vst``; every value final at the bar's close)
--------------------------------------------------------------------------------------------
* The line (l.56-83): the centre vw = WMA10(close x volume) / WMA10(volume) (each average finished, then divided),
  the bands vw -/+ 3 x ATR(10) with ``ta.supertrend``'s band logic (the fallback 0, the flip tested against this bar's
  bands), ``dir`` -1 = up (the line is the lower band) and +1 = down, the script's own sign (spec trap 1: converted in
  rule code, never in the port).
* The label (l.95): ``lab`` = 1 where WMA20(close) > WMA100(line), else 0.
* The vote (l.90-142): among the last 10 line values, the current one included, the 3 nearest vote with their labels,
  distance-weighted; ties go stably to the more recent bar; the reference WMA (reading 18). ``state`` (l.146): +1 where
  the vote is exactly 1, -1 where exactly 0, 0 otherwise (neutral).
* The signals (l.178-181): the circles ``start_up`` / ``start_dn`` (the colour turning fully bullish / bearish) and
  the triangles ``tri_up`` / ``tri_dn`` (a flip up on a bar whose vote is exactly 1; a flip down with a vote of
  exactly 0); ``atr``, the script's ATR(10) (Wilder, l.63).
* Volume (2.3): gold and the claim and transfer markets their tick volume; BTC Binance BTCUSDT spot volume (an hour
  without a kline has volume 0), through ``tradeiq3_filters.volume``, which serves BTC's klines only through the shim's
  ``Context3``; VS-T-TICK BTC's Exness tick volume. VS-H reads no volume (the port's ``centre="hl2"``, which is
  ``ta.supertrend(3, 10)`` on hl2 with the script's labels, vote and signals unchanged; porting/vst.md section 8, item
  4; PREREG 5.6: the VST port writes the ``ta.supertrend`` of VS-H).

The rules (6.7; reading 18). Every rule is an event rule run by the video's protocol (4.2, ``C.signal_exec``)
---------------------------------------------------------------------------------------------------------
* VS-T, the main rule: buy = ``tri_up``, sell = ``tri_dn``. "Trades are held to the opposite triangle or the stop":
  a long opens at a buy triangle and closes at the next sell triangle or its stop; a flip without a triangle neither
  opens nor closes anything. VS-T-TICK is the same on BTC's tick volume.
* VS-C: buy = ``start_up``, sell = ``start_dn`` (the circles); the opposite circle exits.
* VS-F: every flip of the line, buy = a flip up (``dir`` from +1 to -1), sell = a flip down; flips alternate, so every
  flip reverses an LS row. VS-E is VS-F with the filter E200 (its id is VS-F's with E200): the filter gates the
  entries only, and every opposite flip still exits (5.5, reading 3).
* VS-G: buy = a flip up whose own bar has ``lab`` = 1, sell = a flip down whose bar has ``lab`` = 0, without the vote;
  the opposite VS-G event exits (the gate defines the events, as the vote defines VS-T's).
* VS-H: the triangles of the hl2 pipeline.
* VS-P, the placebo: each flip of the line is kept with probability p = triangles / flips of that symbol, timeframe
  and side on ``dv``, one draw per flip from ``numpy.random.default_rng([20261128, crc32(row id)])``; the kept flips
  are its events (buy = a kept flip up, sell = a kept flip down) and enter and exit as triangles do. Not eligible.
* The shared part (6): the base set (VS-T x X0 x S2 x {LS, LO} x CF), the exit variants on 4H (XT2, XT3, XBE x {F0,
  E200} x {LS, LO}; XTL is not defined for VST, 4.5) and the SA rows (2 x the port's ATR(10), 4.5) come from
  ``C.shared_rows``. XCOL (4.5): X0 plus an exit at the close of the first bar after the entry's decision bar whose AI
  state is not the trade's side (``C.xcol_exits(state)``: a long on 0 or -1, a short on 0 or +1).
* Each rule gives the harness its buy and sell events per bar; ``C.exec_of`` adds the side (LO: a sell only exits),
  the filter at the decision close (5.5), the S2 stop (2 x ATR(14) of the signal timeframe, 4.2 step 3; a candidate
  without a positive ATR(14) opens nothing), the opposite-event exits (unfiltered) and the exit token's extras. No bar
  holds a buy and a sell: a flip is up or down, the state one value.

What is known when (no look-ahead)
----------------------------------
Every event of bar t reads the port's values at t (the line, label, vote and state of bars 0 .. t: the port is
causal, tested in its own files), the ATR(14) of bars 0 .. t and the filter of bar t's close (higher timeframes: the
last bar closed by then). VS-P's draw for a flip reads only how many flips came before it (one stream per row, in bar
order from the data start). Its rate p is a constant of the row, fixed on ``dv`` as 6.7 defines it: it is computed
on a market that holds all of ``dv`` (``run``'s market to 2026-11-13, the exam's to the data end), and a market that
does not (a cut market of the truncation test or of 7.5's look-ahead checks) is given the full market's rates
(``use_placebo_rates``). The truncation test (``C.assert_causal``) passes for every rule on synthetic markets and at
sampled bars of the real ones (``values=False``; tests).

The zero-volume check (6.7; 3.5 Part 3; reading 18)
---------------------------------------------------
A zero-volume run is a maximal run of at least 10 consecutive bars of volume 0 (10 bars: VST's centre, the shortest
volume window the series reads), which is the union of the 10-bar windows of zero total volume
(``tradeiq3_ind_vst.zero_volume_bars``). The span of a series on a window runs from the W = 117 bars that close at or
before the start of the window's first run (3.7's runs, ``S.kept_runs3`` with DATA.md's deficient quarters) to the
last bar that closes at or before the end of its last run, the last loaded bar at most. A run with a bar inside the
span makes that series "not examinable (data)" on that window only; a run that ends before the span is a warm-up
event, settled by the merge check whose run B starts at the first bar after the latest such run (``merge_from``, its
open time). The check covers every series of VST's line a row of the module reads on the symbol (the timeframe and
volume source of each, ``zero_volume_series``; VS-H reads none) and every window of 3.1 the symbol has that holds
loaded bars (``tr`` excepted), so together the spans reach the last loaded bar. ``zero_volume_decisions`` gives the
decisions; ``check_zero_volume`` compares them with DATA.md part 2's and prints one line, passed or failed, and
nothing else (3.4: about bars outside ``dv`` the module's assertion prints only whether it passed). DATA.md part 2
runs it itself (``tradeiq3_data.part2`` calls ``check_data_decisions`` on the market it loaded, with its own table
and the runs part 1 kept, and stops when the two differ): 6.7's "Each decision is DATA.md's (part 2, 2.4) and is made
before any result. The rule module asserts that its own check gives the same decisions". It compares the windows
part 2 decides before both freezes (the run windows and the exam windows); ``full``, ``8y``, ``5y``, ``new`` and
``1y`` are the accounts' (after both freezes) and are not compared there. Both kinds of decision are compared: part
2's word per series and window ('inside the span', 'before the span' or 'none'; ``data_expected``) gives whether the
series is examinable and, where it is, whether it has a warm-up event (``merge_from`` not None). Where a run lies
inside the span, the word does not say whether another ends before it, so only ``examinable`` is compared there. The
word is per window: a window whose warm-up events part 2 all missed, or all invented, fails the assertion, but one
missed run while another also ends before that span does not. On the expected data that is enough: the two runs that
3.5 Part 3 places inside ``e0``'s and ``e1``'s spans are the only counted runs in the range of 6.7's check (missing
either changes an ``examinable``), and the third ends before that range. The runs themselves are compared with
DATA.md part 1's list by the port's real-bar tests (``tests/test_tradeiq3_ind_vst.py``). Expected (2.3, 3.5
Part 3): BTC's 1H Binance volume holds the three outage runs of 2.3; 1H is then not examinable (data) on ``e0`` and
``e1`` (and on ``full``, ``8y`` and ``new``, which hold ``e1``'s run), and every other window has warm-up events only;
gold, BTC 4H and 1D, BTC's tick volume and the claim markets have no run.

Claim 58 (8.2; graded as 8.1 says)
----------------------------------
"On BTC 4H the line flipped 246 times, and only 49 flips printed a triangle": the VST port, BTC 4H, ``cw``, Binance
volume (Exness tick volume as information). Three F parts (8.1): flips (246), triangles (49) and triangles / flips
(0.20), counted at the window's decision bars (closing after its start, filling before its end: 4.1's candidates, as
``events_per_year`` counts them), both sides. A part holds when ours is within 25% of the video's figure; one that
does not is "consistent (within noise)" when its 95% interval holds the video's figure: the exact Poisson interval of
a count, the exact (Clopper-Pearson) binomial interval of the share. ``claim58(ev)`` gives the driver one row per part
and window and volume (``ev.context(symbol)``; ``ev.windows`` or ``ev.window``, default ``("cw",)``, after both
freezes ``e1`` too, as information; optionally ``ev.span(window, symbol)``), each window through the shim's
``score_guard``, and none when ``ev.symbols`` leaves out BTCUSDm; the claim's word over its parts is ``claim_word``
(8.1).

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
------------------------------------------------------------------------------
V1. VS-T's events are the triangles alone; a flip without a triangle neither enters nor exits ("held to the opposite
    triangle or the stop"). VS-T-TICK is VS-T with the volume source "tick" (the registry key stays "VST").
V2. VS-C's events are the circles (``start_up`` / ``start_dn``), entering and exiting as VS-T's triangles do.
V3. VS-F's flips are the changes of the port's ``dir`` (+1 to -1 a flip up, -1 to +1 a flip down; bar 0 has none),
    so they alternate. VS-E is VS-F with E200 (6.7 gives its id).
V4. VS-G's events are the gated flips (a flip up with ``lab`` 1, a flip down with ``lab`` 0) and its exits the
    opposite gated flip, not an ungated one: the gate makes the events, as the vote makes VS-T's.
V5. VS-H is the VST port with ``centre="hl2"``, its triangles (porting/vst.md section 8, item 4): the same labels,
    vote and signals on ``ta.supertrend(3, 10)``'s line; it reads no volume.
V6. VS-P: (a) "side" in "of that symbol, timeframe and side" is the flip's direction (buy triangles / up flips for a
    flip up, sell triangles / down flips for a flip down), not the row's LS / LO token; (b) "on dv" is dv's decision
    bars (closing after 2021-01-01, filling before 2026-11-13), on the row's own series (BTC: Binance volume); (c)
    one uniform per flip, in bar order from the series' first bar (the data start), ``default_rng([20261128,
    crc32(row id)]).random(number of flips)``, a flip kept when its uniform is below its side's p; (d) the kept flips
    are the events, a dropped flip does nothing (as a flip without a triangle does nothing to VS-T); (e) the LS and
    LO rows have their own ids and so their own draws, as the seed says; (f) p is computed only on a market that
    holds all of dv and is given to any other (``use_placebo_rates``); a side without a flip on dv has no p, and the
    row then refuses to build.
V7. SA's ATR is the port's ``atr`` (the script's ATR(10), Wilder, l.63; ``tradeiq_ind.atr``); XCOL's state the port's
    ``state``.
V8. The zero-volume check: the run, the span and the windows as stated above (the span's start counts the 117 bars
    closing at or before the first run's start; its end the last bar closing at or before the last run's end, clipped
    to the last loaded bar; a window without loaded bars, such as ``fwd`` before both freezes, gets no decision; a
    warm-up event's run B starts at the first bar after the latest run that ends before the span). 6.7's assertion
    on part 2's table compares, per series and window, ``examinable`` and, where the series is examinable, whether
    it has a warm-up event (part 2's 'before the span'). Where a run lies inside the span, part 2's word does not say
    whether another ends before it, so that is not compared.
V9. Claim 58: (a) both sides counted at the decision bars of the window; (b) the share's interval is the exact
    binomial (Clopper-Pearson) interval, the exact analogue for a share of events of the count's Poisson interval
    (8.1 gives the bootstrap of the trades for figures computed from trades, and no trade enters this claim); (c)
    the tick-volume rows (8.2: "Exness tick volume as information") and every ``e1`` row (8.1) are information, with
    their words; (d) the claim's word on a market combines
    the three parts as 8.1 says.
V10. ``main_signal`` is VS-T's triangles on the row volume "auto" (2.3's source of the market).
V11. Transfer rows (7.10): ``build`` runs a ``C.transfer_variant`` of one of this module's rows unchanged; "auto" is
    the transfer market's tick volume there (2.3).
"""

from __future__ import annotations

import math
import zlib
from typing import Callable, Dict, List, Mapping, NamedTuple, Optional, Sequence, Tuple

import numpy as np

from . import tradeiq2_market as M
from . import tradeiq3_ind_vst as VST
from . import tradeiq3_market as S
from . import tradeiq3_rules_common as C

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "RULES", "TFS", "SIDES", "SERIES", "SERIES_HL2", "W", "ZERO_RUN",
    "VIDEO_FILTER", "PLACEBO_SEED", "PLACEBO_WINDOW", "VOLUMES", "NOTES", "DISCRETE_KEYS", "CLAIM58",
    "CLAIM58_SYMBOL", "CLAIM58_TF", "CLAIM58_WINDOWS", "F_TOLERANCE", "CONFIDENCE",
    "variants", "build", "describe", "warm", "plan_counts", "main_signal", "signal_words",
    "vst_out", "use_vst", "flips", "rule_events", "discrete", "placebo_rates", "rates_on", "use_placebo_rates",
    "placebo_keep", "placebo_seed",
    "ZeroVolume", "zero_volume_runs", "zero_volume_series", "window_runs", "span_of", "zero_volume_decisions",
    "check_zero_volume", "assert_zero_volume", "INSIDE", "BEFORE", "data_expected", "check_data_decisions",
    "decided", "claim58_counts", "claim58", "poisson_interval", "share_interval", "f_holds", "part_word",
    "claim_word",
]

MODULE = "tradeiq3_rules_vst"           # the Context cache's module key
KEY = "vst"                             # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]               # "VST" (7.1)
MAIN = C.MAIN_RULE[KEY]                 # "VS-T": 6, "The main rule tokens are ..."
RULES = C.RULES[KEY]                    # 6.7's rules: VS-T, VS-C, VS-F, VS-G, VS-H, VS-P, VS-T-TICK
TFS, SIDES = C.TFS, C.SIDES             # 5.1; 5.3 (LS, LO)
SERIES = "VST"                          # 3.5: "VST and every VS row" (W 117, merge check yes)
SERIES_HL2 = "VS-H"                     # 3.5's same row, VS-H's own key (it reads hl2, no volume)
W = 117                                 # 3.5: "VST and every VS row | 117"
ZERO_RUN = 10                           # 3.5 Part 3, 6.7: every 10-bar window of zero total volume (VST's centre)
VIDEO_FILTER = C.VIDEO_FILTER[KEY]      # "E200": 6.7, "K = E200 (K9)"
PLACEBO_SEED = 20261128                 # 6.7 VS-P: numpy.random.default_rng([20261128, crc32(row id)])
PLACEBO_WINDOW = "dv"                   # 6.7 VS-P: "p = triangles / flips of that symbol, timeframe and side on dv"
VOLUMES = C.VOLUMES                     # "auto" (2.3: gold tick, BTC Binance) or "tick" (VS-T-TICK)
CLAIM58 = {"flips": 246.0, "triangles": 49.0, "triangles per flip": 0.20}     # 8.2 claim 58: F (246), F (49), F (0.20)
CLAIM58_SYMBOL, CLAIM58_TF = C.BTC, "4H"                                      # 8.2 claim 58: "BTC 4H"
CLAIM58_WINDOWS = ("cw", "e1")          # 8.1: the claims on cw; after both freezes the same table on e1, information
F_TOLERANCE = 0.25                      # 8.1 class F: |ours / the video's - 1| <= 0.25
CONFIDENCE = 0.95                       # 8.1: the 95% interval of a figure

# the rows' notes (each 6.7 table row's own words; Variant.info = the status; the note)
NOTES: Dict[str, str] = {
    "VS-C": "VS-C: the circles (fully bullish or bearish colour starts), 'not the signal'",
    "VS-F": "VS-F: every flip of the line, no gate",
    "VS-E": "VS-E: every flip with the EMA200 gate alone",
    "VS-G": "VS-G: flips gated by the bar's own label alone, without the vote",
    "VS-H": "VS-H: the same pipeline on ta.supertrend(3, 10) of hl2 (does volume weighting help?)",
    "VS-P": "VS-P: a placebo, each flip kept with p = triangles / flips of its side on dv, seeded",
    "XCOL": "VS-T with the colour exit",
    "VS-T-TICK": "VS-T-TICK: BTC on Exness tick volume",
}
# what the merge check of 3.5 Part 2 compares for "VST" and "VS-H": every discrete value a VS row reads
DISCRETE_KEYS = ("tri_up", "tri_dn", "start_up", "start_dn", "flip_up", "flip_dn", "vsg_buy", "vsg_sell", "lab",
                 "state", "direction")
NAN = math.nan


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_tf(tf: str) -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: the VST rules run on {', '.join(TFS)} (PREREG 5.1)")


def _check_volume(volume: str) -> None:
    if volume not in VOLUMES:
        raise ValueError(f"volume source {volume!r}: one of {', '.join(VOLUMES)} (PREREG 2.3)")


# ───────────────────────────── the grid (6, 6.7, 6.11) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY 6.7's rows of ``symbol``: on XAUUSDm the 90 rows of the table, on BTCUSDm 92 (the two VS-T-TICK rows);
    on a claim market V(VST) and K(VST) (6.11); none on a transfer market (7.10 moves frozen rows there,
    ``C.transfer_variant``). The shared part (``C.shared_rows``: the base set, the exits, SA), then the extras in the
    table's order: VS-C, VS-F, VS-E, VS-G, VS-H, VS-P (timeframe, side), XCOL, VS-T-TICK. Raises for a symbol that is
    not the study's.
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    every = [(tf, side) for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, "VS-C", side, note=NOTES["VS-C"]) for tf, side in every]
    out += [C.variant(symbol, tf, KEY, "VS-F", side, note=NOTES["VS-F"]) for tf, side in every]
    out += [C.variant(symbol, tf, KEY, "VS-F", side, VIDEO_FILTER, note=NOTES["VS-E"]) for tf, side in every]
    out += [C.variant(symbol, tf, KEY, "VS-G", side, note=NOTES["VS-G"]) for tf, side in every]
    out += [C.variant(symbol, tf, KEY, "VS-H", side, note=NOTES["VS-H"]) for tf, side in every]
    out += [C.variant(symbol, tf, KEY, "VS-P", side, status="not eligible", note=NOTES["VS-P"]) for tf, side in every]
    out += [C.variant(symbol, "4H", KEY, MAIN, side, "F0", "XCOL", "S2", status="sensitivity", note=NOTES["XCOL"])
            for side in SIDES]
    if symbol == C.BTC:
        out += [C.variant(symbol, "4H", KEY, "VS-T-TICK", side, status="sensitivity", volume="tick",
                          note=NOTES["VS-T-TICK"]) for side in SIDES]
    return out


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        _CANON[symbol] = {v.id: v for v in variants(symbol)}
    return _CANON[symbol]


def _row(v: M.Variant) -> M.Variant:
    """The grid row ``v`` stands for: itself when it is one of ``variants(v.symbol)`` (id, fields and params equal);
    for a transfer row (7.10, ``C.transfer_variant``) the frozen row its ``from_id`` names, with the same tokens and
    params. Raises for anything else."""
    p = dict(v.params)
    if v.symbol in C.TRANSFER_SYMBOLS:
        frm = str(p.get("from_id", ""))
        try:
            origin = C.parse_id(frm)
        except ValueError:
            origin = None
        base = _canonical(origin.symbol).get(frm) if origin is not None and origin.symbol in C.SYMBOLS else None
        same = (base is not None and C.tokens(v)[1:] == C.tokens(base)[1:]
                and {k: x for k, x in p.items() if k not in ("status", "from_id")}
                == {k: x for k, x in base.params.items() if k != "status"})
    else:
        base = _canonical(v.symbol).get(v.id) if v.symbol in C.GRID_SYMBOLS else None
        same = base is not None and (v.tf, v.script, v.family) == (base.tf, base.script, base.family) \
            and p == dict(base.params)
    if not same:
        raise ValueError(f"{v.id}: not a row of PREREG 6.7 (tradeiq3_rules_vst.variants)")
    return base


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12)."""
    return C.plan_counts(variants(symbol))


# ───────────────────────────── the port's outputs (cached in the Context) ─────────────────────────────

def _volume(ctx: M.Context, tf: str, volume: str) -> np.ndarray:
    """2.3's volume of ``ctx.bars(tf)``: "auto" through ``tradeiq3_filters.volume`` (tick volume, BTC Binance through
    the shim's ``Context3`` only), "tick" the bars' Exness tick volume; a float copy."""
    _check_volume(volume)
    if volume == "auto":
        from . import tradeiq3_filters as F3
        return np.array(F3.volume(ctx, tf), dtype=np.float64)
    return np.array(ctx.volume(tf, "tick"), dtype=np.float64)


def _params(volume: str, centre: str) -> Dict[str, str]:
    if centre not in ("ratio", "hl2"):
        raise ValueError(f"centre {centre!r}: 'ratio' (the script's) or 'hl2' (VS-H)")
    if centre == "ratio":
        _check_volume(volume)
    return {"series": "vst", "volume": "" if centre == "hl2" else volume, "centre": centre}


def vst_out(ctx: M.Context, tf: str, volume: str = "auto", centre: str = "ratio") -> Dict[str, np.ndarray]:
    """
    ``tradeiq3_ind_vst.vst`` of ``ctx.bars(tf)`` with the script's defaults (6.7), read-only, cached as (MODULE,
    symbol, tf, {'series': 'vst', 'volume', 'centre'}): the bid OHLC from the market's first bar and 2.3's volume
    (``volume`` "auto" or "tick"); ``centre="hl2"`` is VS-H's pipeline, which reads no volume. Keys: the port's
    ``KEYS``.
    """
    _check_tf(tf)
    par = _params(volume, centre)

    def make():
        b = ctx.bars(tf)
        v = None if centre == "hl2" else _volume(ctx, tf, volume)
        out = VST.vst(b.o, b.h, b.l, b.c, v, centre=centre)
        return {k: _ro(np.asarray(out[k])) for k in VST.KEYS}
    return ctx.get(MODULE, tf, par, make)


def use_vst(ctx: M.Context, tf: str, out: Mapping[str, object], volume: str = "auto", centre: str = "ratio") -> None:
    """Put ``out`` (exactly the port's ``KEYS``, one value per bar of ``ctx.bars(tf)``, cast to the port's dtypes) in
    the Context's cache as ``vst_out(ctx, tf, volume, centre)`` (hand-made tests and diagnostics only, as study 2's
    ``use_profile``). Refuses when that output is already computed."""
    _check_tf(tf)
    par = _params(volume, centre)
    if tuple(out) != VST.KEYS:
        raise ValueError(f"a VST output has exactly the port's keys {VST.KEYS}")
    n = len(ctx.bars(tf))
    mine = {}
    for k in VST.KEYS:
        a = np.array(out[k], dtype=VST.DTYPES[k])
        if a.shape != (n,):
            raise ValueError(f"{k}: one value per bar ({n}) is expected, got shape {a.shape}")
        mine[k] = _ro(a)
    if ctx.get(MODULE, tf, par, lambda: mine) is not mine:
        raise ValueError(f"the {tf} VST output of this Context is already computed (use a fresh Context)")


def flips(direction) -> Tuple[np.ndarray, np.ndarray]:
    """(flip_up, flip_down) per bar from the port's ``dir`` (-1 up, +1 down; spec trap 1): a flip up where it turns
    from +1 to -1, a flip down where it turns from -1 to +1 (l.180-181 without the vote). Bar 0 has none."""
    d = np.asarray(direction)
    up, dn = np.zeros(len(d), bool), np.zeros(len(d), bool)
    if len(d) > 1:
        up[1:] = (d[1:] == -1) & (d[:-1] == 1)
        dn[1:] = (d[1:] == 1) & (d[:-1] == -1)
    return up, dn


def discrete(out: Mapping[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """Every discrete value a VS row reads, per bar (3.5 Part 2: the events, the state and the side): the triangles
    (VS-T, VS-H, VS-T-TICK), the circles (VS-C), the flips (VS-F, VS-E, VS-P), VS-G's gated flips, the label, the AI
    state (XCOL) and the line's side (``direction``, +1 up and -1 down: the study's sign)."""
    up, dn = flips(out["dir"])
    lab1 = np.asarray(out["lab"]) == 1
    return {"tri_up": np.array(out["tri_up"], bool), "tri_dn": np.array(out["tri_dn"], bool),
            "start_up": np.array(out["start_up"], bool), "start_dn": np.array(out["start_dn"], bool),
            "flip_up": up, "flip_dn": dn, "vsg_buy": up & lab1, "vsg_sell": dn & ~lab1,
            "lab": np.array(out["lab"], np.int8), "state": np.array(out["state"], np.int8),
            "direction": (-np.asarray(out["dir"], np.int16)).astype(np.int8)}


# ───────────────────────────── the placebo VS-P (6.7) ─────────────────────────────

def decided(bars, start, end) -> np.ndarray:
    """The decision bars of the window [start, end) (4.1's candidates): closing after its start, with a fill (the first
    M1 bar at or after the close) before its end; the rule of the shim's ``events`` and of ``C.events_in``."""
    a_s, z_s = S.s_of(start), S.s_of(end)
    iz = int(np.searchsorted(np.asarray(bars.m1_t, np.int64), z_s, side="left"))
    return (np.asarray(bars.tc, np.int64) > a_s) & (np.asarray(bars.ex, np.int64) < iz)


def rates_on(ctx: M.Context, tf: str, start, end, volume: str = "auto") -> Tuple[float, float]:
    """(buy triangles / up flips, sell triangles / down flips) at the decision bars of [start, end) (``decided``), on
    the row's series (``volume``). A side without a flip there has no rate (NaN)."""
    out = vst_out(ctx, tf, volume)
    up, dn = flips(out["dir"])
    m = decided(ctx.bars(tf), start, end)
    n_up, n_dn = int((up & m).sum()), int((dn & m).sum())
    t_up, t_dn = int((np.asarray(out["tri_up"]) & m).sum()), int((np.asarray(out["tri_dn"]) & m).sum())
    return (t_up / n_up if n_up else NAN), (t_dn / n_dn if n_dn else NAN)


def _rate_params(volume: str) -> Dict[str, str]:
    _check_volume(volume)
    return {"series": "placebo rates", "volume": volume, "window": PLACEBO_WINDOW}


def _check_rates(rates) -> Tuple[float, float]:
    r = tuple(float(x) for x in rates)
    if len(r) != 2 or not all(math.isfinite(x) and 0.0 <= x <= 1.0 for x in r):
        raise ValueError(f"VS-P's rates: (p_up, p_down), each in [0, 1] (PREREG 6.7), got {rates!r}")
    return r


def placebo_rates(ctx: M.Context, tf: str, volume: str = "auto") -> Tuple[float, float]:
    """
    VS-P's p per side (6.7; reading V6): (buy triangles / up flips, sell triangles / down flips) of ``ctx``'s symbol
    and ``tf`` at the decision bars of ``dv``, on the row's series; cached. It is computed only on a market that holds
    all of ``dv`` (its first M1 bar at or before 2021-01-01, its end at or after 2026-11-13: ``run``'s market and the
    exam's); a cut market, or a synthetic one, is given the rates with ``use_placebo_rates``. Raises when ``dv`` has
    no flip of a side.
    """
    _check_tf(tf)
    par = _rate_params(volume)

    def make():
        a, z = S.window_span3(PLACEBO_WINDOW, ctx.symbol)
        mk = ctx.mk
        if not (int(mk.t[0]) <= S.s_of(a) and int(mk.end_s) >= S.s_of(z)):
            raise ValueError(f"{ctx.symbol}: VS-P's rates are dv's ({a} .. {z}, PREREG 6.7) and this market does not "
                             "hold all of dv; give it the full market's rates (use_placebo_rates)")
        r = rates_on(ctx, tf, a, z, volume)
        if not all(math.isfinite(x) for x in r):
            raise ValueError(f"{ctx.symbol} {tf}: dv has no flip of a side, so VS-P has no rate there (PREREG 6.7)")
        return r
    return ctx.get(MODULE, tf, par, make)


def use_placebo_rates(ctx: M.Context, tf: str, rates, volume: str = "auto") -> None:
    """Give a Context VS-P's rates (p_up, p_down) of ``tf`` (reading V6 (f)): the full market's ``placebo_rates`` on a
    market that does not hold all of dv (the truncation test, 7.5's cut markets), or a test's own. Refuses when the
    Context already holds other rates."""
    _check_tf(tf)
    mine = _check_rates(rates)
    got = ctx.get(MODULE, tf, _rate_params(volume), lambda: mine)
    if tuple(got) != mine:
        raise ValueError(f"this Context already holds other VS-P rates of {tf}")


def placebo_seed(vid: str) -> List[int]:
    """6.7: the seed of VS-P's draw, ``[20261128, crc32(row id)]`` with ``zlib.crc32`` of the id's UTF-8 bytes."""
    return [PLACEBO_SEED, zlib.crc32(str(vid).encode("utf-8"))]


def placebo_keep(ctx: M.Context, tf: str, vid: str, volume: str = "auto") -> np.ndarray:
    """VS-P's kept flips per bar (6.7; reading V6): one uniform per flip of the line, in bar order from the first bar,
    from ``numpy.random.default_rng(placebo_seed(vid))``; a flip is kept when its uniform is below its side's p
    (``placebo_rates``). Read-only, cached per row."""
    _check_tf(tf)
    par = {"series": "placebo keep", "volume": volume, "id": str(vid)}

    def make():
        up, dn = flips(vst_out(ctx, tf, volume)["dir"])
        p_up, p_dn = placebo_rates(ctx, tf, volume)
        fb = np.flatnonzero(up | dn)
        u = np.random.default_rng(placebo_seed(vid)).random(len(fb))
        keep = np.zeros(len(up), bool)
        keep[fb[u < np.where(up[fb], p_up, p_dn)]] = True
        return _ro(keep)
    return ctx.get(MODULE, tf, par, make)


# ───────────────────────────── the rules' events (6.7) ─────────────────────────────

def rule_events(ctx: M.Context, tf: str, rule: str = MAIN, volume: str = "auto",
                vid: Optional[str] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    (buy, sell) per bar of ``ctx.bars(tf)`` for a rule of 6.7, each known at the bar's close (read-only, cached):
    VS-T and VS-T-TICK the triangles (VS-T-TICK on "tick" volume only), VS-C the circles, VS-F every flip, VS-G the
    flips whose bar's label agrees, VS-H the triangles of the hl2 pipeline, VS-P the kept flips of row ``vid``.
    """
    _check_tf(tf)
    if rule not in RULES:
        raise ValueError(f"{rule}: not a rule of PREREG 6.7 ({', '.join(RULES)})")
    if rule == "VS-T-TICK" and volume != "tick":
        raise ValueError("VS-T-TICK reads BTC's Exness tick volume (PREREG 6.7): volume='tick'")
    if rule == "VS-P" and not vid:
        raise ValueError("VS-P's draw is seeded with its row id (PREREG 6.7): vid=")
    _check_volume(volume)
    par = {"series": "events", "rule": rule, "volume": "" if rule == "VS-H" else volume}
    if rule == "VS-P":
        par["id"] = str(vid)

    def make():
        if rule == "VS-H":
            o = vst_out(ctx, tf, centre="hl2")
            return _ro(o["tri_up"]), _ro(o["tri_dn"])
        o = vst_out(ctx, tf, volume)
        if rule in ("VS-T", "VS-T-TICK"):
            return _ro(o["tri_up"]), _ro(o["tri_dn"])
        if rule == "VS-C":
            return _ro(o["start_up"]), _ro(o["start_dn"])
        up, dn = flips(o["dir"])
        if rule == "VS-F":
            return _ro(up), _ro(dn)
        if rule == "VS-G":
            lab1 = np.asarray(o["lab"]) == 1
            return _ro(up & lab1), _ro(dn & ~lab1)
        keep = placebo_keep(ctx, tf, str(vid), volume)
        return _ro(up & keep), _ro(dn & keep)
    return ctx.get(MODULE, tf, par, make)


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """VST's main rule events (6: VS-T) on ``ctx.bars(tf)``: (buy triangles, sell triangles), each known at its bar's
    close, on 2.3's volume ("auto"). The combo module trades them (6.10: VST with HF200; the C7 rows)."""
    return rule_events(ctx, tf, MAIN, "auto")


# ───────────────────────────── build, warm, words ─────────────────────────────

def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """The Exec of one row of ``variants`` (or of a transfer row made from one, 7.10): its rule's events
    (``rule_events``) through the video's protocol with the row's side, filter, exit and stop (``C.exec_of``); SA
    reads the port's ATR(10), XCOL the port's AI state (``C.xcol_exits``). Labelled with the row id."""
    _row(variant)
    if variant.symbol != ctx.symbol:
        raise ValueError(f"{variant.id}: not a row of {ctx.symbol}")
    p = variant.params
    tf = variant.tf
    buy, sell = rule_events(ctx, tf, p["rule"], p["volume"], variant.id)
    kw: Dict[str, object] = {}
    if p["stop"] == "SA":
        kw["sa_atr"] = vst_out(ctx, tf, p["volume"])["atr"]
    if p["exit"] == "XCOL":
        kw["exit_long"], kw["exit_short"] = C.xcol_exits(vst_out(ctx, tf, p["volume"])["state"])
    return C.exec_of(ctx, variant, buy, sell, **kw)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows of ``ctx.symbol`` read:
    the port's outputs, the rules' events (VS-P's draw and rates included), ATR(14), the filters (``C.warm_row``)."""
    for v in variants_:
        if v.symbol != ctx.symbol:
            continue
        _row(v)
        C.warm_row(ctx, v)
        p = v.params
        rule_events(ctx, v.tf, p["rule"], p["volume"], v.id)
        if p["stop"] == "SA" or p["exit"] == "XCOL":
            vst_out(ctx, v.tf, p["volume"])


SCRIPT_WORDS = ("Volume SuperTrend AI (Zeiierman; neighbours 3, data 10, price trend WMA 20, prediction trend WMA 100, "
                "length 10, factor 3, centre WMA)")
LINE_WORDS = ("its line (a Supertrend whose centre is WMA10(close x volume) / WMA10(volume), with bands 3 x ATR(10) "
              "under ta.supertrend's band logic)")
VOTE_WORDS = ("the distance-weighted vote of the 3 nearest of the last 10 line values, each with its bar's label "
              "(1 where WMA20(close) > WMA100(line))")
_RULE_WORDS: Dict[str, str] = {
    "VS-T": ("the triangles of {script} on {volume}: a buy where {line} flips up on a bar whose vote ({vote}) is "
             "exactly 1, a sell where it flips down on a bar whose vote is exactly 0; a flip without a triangle does "
             "nothing"),
    "VS-C": ("the circles of {script} on {volume} ('not the signal' in the video): a buy where the AI colour turns "
             "fully bullish (its vote ({vote}) becomes exactly 1), a sell where it turns fully bearish (exactly 0)"),
    "VS-F": "every flip of {line}, {script} on {volume}, with no gate: a buy at a flip up, a sell at a flip down",
    "VS-G": ("the flips of {line}, {script} on {volume}, gated by the flip bar's own label alone (1 where WMA20(close) "
             "> WMA100(line)), without the vote: a buy at a flip up whose bar's label is 1, a sell at a flip down "
             "whose bar's label is 0"),
    "VS-H": ("the triangles of the same pipeline on ta.supertrend(3, 10) of hl2, which reads no volume ({script}'s "
             "labels, vote and triangles on that line)"),
    "VS-P": ("a placebo of the triangles: each flip of {line}, {script} on {volume}, kept with probability p (the "
             "triangles per flip of its side on dv, 2021-01-01 to 2026-11-13), one draw per flip in bar order from "
             "numpy.random.default_rng([20261128, crc32(row id)]); the kept flips are the events"),
}


def _volume_words(symbol: str, volume: str) -> str:
    if volume == "tick":
        return "Exness tick volume (PREREG 2.3's sensitivity)"
    return "Binance BTCUSDT spot volume" if symbol == C.BTC else "its tick volume"


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (for ``describe``)."""
    p = variant.params
    rule = "VS-T" if p["rule"] == "VS-T-TICK" else p["rule"]
    text = _RULE_WORDS[rule].format(script=SCRIPT_WORDS, line=LINE_WORDS, vote=VOTE_WORDS,
                                    volume=_volume_words(variant.symbol, p["volume"]))
    if p["stop"] == "SA":
        text += "; the stop is 2 x the script's own ATR(10)"
    return text


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): its events, then the side, execution, stop, exit and filter
    (``C.describe_row``), then its status (VST information: the licence, 1.4 question 5)."""
    _row(variant)
    status = str(variant.params["status"])
    text = C.describe_row(variant, signal_words(variant))
    words = C.words("status", status)
    if status == "VST information":
        words += "; the script is CC BY-NC-SA 4.0, research and information only (PREREG 1.4, question 5)"
    return f"{text}. Status: {words}"


# ───────────────────────────── the series of the warm-up rule (3.5) ─────────────────────────────

def _c_vst(o, h, l, c, v, t, **_) -> Dict[str, np.ndarray]:
    """3.5's "VST and every VS row" (W 117, merge check yes): the discrete values on the volume the read gives."""
    return discrete(VST.vst(o, h, l, c, v))


def _c_vsh(o, h, l, c, v, t, **_) -> Dict[str, np.ndarray]:
    """VS-H's series (3.5's same row; it reads hl2, no volume): the discrete values of the hl2 pipeline."""
    return discrete(VST.vst(o, h, l, c, None, centre="hl2"))


C.attach(SERIES, _c_vst)
C.attach(SERIES_HL2, _c_vsh)


# ───────────────────────────── the zero-volume check (6.7; 3.5 Part 3) ─────────────────────────────

class ZeroVolume(NamedTuple):
    """One decision of 3.5 Part 3 for a series and a window: ``examinable`` (no zero-volume run has a bar inside the
    window's span) and ``merge_from`` (the open time, UTC s, of the first bar after the latest run that ends before
    the span: where the merge check of that warm-up event starts its run B; None when no run ends before it)."""
    examinable: bool
    merge_from: Optional[int]


def zero_volume_runs(v, length: int = ZERO_RUN) -> np.ndarray:
    """The zero-volume runs of a volume series (3.5 Part 3): each maximal run of at least ``length`` consecutive bars
    of volume 0, as rows (first bar, last bar), inclusive, in time order; the union of its bars is the union of the
    ``length``-bar windows of zero total volume (``tradeiq3_ind_vst.zero_volume_bars``)."""
    z = np.asarray(v, np.float64) == 0.0
    d = np.diff(np.concatenate(([0], z.astype(np.int8), [0])))
    first, last = np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1
    keep = (last - first + 1) >= int(length)
    return np.stack([first[keep], last[keep]], axis=1).astype(np.int64) if keep.any() else np.zeros((0, 2), np.int64)


def zero_volume_series(symbol: str) -> Tuple[Tuple[str, str], ...]:
    """(timeframe, volume source) of every series of VST's line that a row of ``variants(symbol)`` reads (3.5's
    "VST", ``C.reads_of``): the ones 6.7's check covers. VS-H reads no volume and is not among them."""
    out: List[Tuple[str, str]] = []
    for v in variants(symbol):
        for r in C.reads_of(v):
            if r.key == SERIES and (r.tf, r.volume) not in out:
                out.append((r.tf, r.volume))
    return tuple(sorted(out, key=lambda x: (TFS.index(x[0]), VOLUMES.index(x[1]))))


def window_runs(symbol: str, deficient: Sequence[str] = (), end_s: Optional[int] = None
                ) -> Dict[str, List[Tuple[int, int]]]:
    """Every window of 3.1 that ``symbol`` has (``tr`` is the transfer markets'), as its runs (3.7: ``S.kept_runs3``
    with DATA.md's deficient quarters), each (start, end) in UTC s. With ``end_s`` (the last loaded instant) a window
    that starts at or after it is left out and the others end at it at most."""
    out: Dict[str, List[Tuple[int, int]]] = {}
    for w, per in S.WINDOWS.items():
        if symbol not in per or w == "tr":
            continue
        a, z = S.window_span3(w, symbol)
        runs = [(S.s_of(x), S.s_of(y)) for x, y in S.kept_runs3(a, z, deficient)]
        if end_s is not None:
            runs = [(x, min(y, int(end_s))) for x, y in runs if x < int(end_s)]
        if runs:
            out[w] = runs
    return out


def span_of(bars, runs: Sequence[Tuple[int, int]], w: int = W) -> Tuple[int, int]:
    """3.5 Part 3's span of a window (its ``runs``) on ``bars``: (first bar, last bar), inclusive. The first is W bars
    before the bars that close after the first run's start (the 117 bars that close at or before it); the last is the
    last bar that closes at or before the last run's end. Bars after the window cannot change its values."""
    tc = np.asarray(bars.tc, np.int64)
    j = int(np.searchsorted(tc, int(runs[0][0]), side="right"))
    return max(0, j - int(w)), int(np.searchsorted(tc, int(runs[-1][1]), side="right")) - 1


def zero_volume_decisions(ctx: M.Context, *, series: Optional[Sequence[Tuple[str, str]]] = None,
                          windows: Optional[Mapping[str, Sequence[Tuple[object, object]]]] = None,
                          deficient: Sequence[str] = ()) -> Dict[Tuple[str, str, str], ZeroVolume]:
    """
    6.7's zero-volume check on ``ctx``: per (timeframe, volume source, window), the decision of 3.5 Part 3
    (``ZeroVolume``). ``series`` default ``zero_volume_series(ctx.symbol)``; ``windows`` (name -> runs, each (start,
    end)) default ``window_runs(ctx.symbol, deficient, ctx.mk.end_s)``. A window whose span holds no bar gets no
    decision. Nothing is printed: about bars outside ``dv`` only ``check_zero_volume``'s pass or fail is (3.4).
    """
    if series is None:
        series = zero_volume_series(ctx.symbol)
    if windows is None:
        wins = window_runs(ctx.symbol, deficient, int(ctx.mk.end_s))
    else:
        wins = {str(k): [(S.s_of(a), S.s_of(z)) for a, z in rr] for k, rr in windows.items()}
    out: Dict[Tuple[str, str, str], ZeroVolume] = {}
    for tf, src in series:
        _check_tf(tf)
        b = ctx.bars(tf)
        runs = zero_volume_runs(_volume(ctx, tf, src))
        for w, rr in wins.items():
            if not rr:
                continue
            first, last = span_of(b, rr)
            if last < first:
                continue
            inside = bool(((runs[:, 1] >= first) & (runs[:, 0] <= last)).any())     # a bar of a run in the span
            before = runs[runs[:, 1] < first, 1]                                       # runs that end before it
            k = int(before.max()) + 1 if len(before) else None
            merge_from = int(b.t[k]) if k is not None and k < len(b) else None
            out[(tf, src, w)] = ZeroVolume(not inside, merge_from)
    return out


def _decision_of(x) -> Tuple[bool, Optional[int], bool]:
    """(examinable, merge_from, whether merge_from is to be compared) of an expected decision: a ZeroVolume or a pair
    (examinable, merge_from), or a bool (examinable alone). Part 2's mapping form is read before this (``_agrees``)."""
    if isinstance(x, (bool, np.bool_)):
        return bool(x), None, False
    ex, mf = x
    return bool(ex), (None if mf is None else int(mf)), True


def _agrees(got: ZeroVolume, x) -> bool:
    """Whether this module's decision ``got`` is the expected one ``x``. A mapping is DATA.md part 2's form
    (``data_expected``): ``examinable``, and, where the series is examinable, ``warm_up`` (whether a run ends before
    the span, so whether ``merge_from`` is not None); where it is not examinable, part 2's word says nothing of the
    runs before the span. The mapping is read first because a two-key mapping would unpack into its keys. Every
    other form is read by ``_decision_of``."""
    if isinstance(x, Mapping):
        ex = bool(x["examinable"])
        return got.examinable == ex and (not ex or (got.merge_from is not None) == bool(x["warm_up"]))
    ex, mf, both = _decision_of(x)
    return got.examinable == ex and (not both or got.merge_from == mf)


def check_zero_volume(ctx: M.Context, expected: Mapping[Tuple[str, str, str], object], *,
                      series: Optional[Sequence[Tuple[str, str]]] = None,
                      windows: Optional[Mapping[str, Sequence[Tuple[object, object]]]] = None,
                      deficient: Sequence[str] = (), echo: Optional[Callable[[str], None]] = print) -> bool:
    """
    6.7's assertion: True when this module's zero-volume decisions (``zero_volume_decisions``) are DATA.md part 2's,
    ``expected``. The keys (timeframe, volume source, window) must be the same, and so must each decision, which is
    given in one of three forms. A ZeroVolume or a pair (examinable, merge_from) must match ``examinable`` and
    ``merge_from``. A bool must match ``examinable`` alone. A mapping {"examinable", "warm_up"} is part 2's form
    (``data_expected``): it must match ``examinable``, and where the series is examinable, it must have a warm-up
    event (``merge_from`` not None) exactly where ``warm_up`` is True. It prints one line, whether it passed, and
    nothing else (3.4; 11 item 9); ``echo=None`` prints nothing.
    """
    got = zero_volume_decisions(ctx, series=series, windows=windows, deficient=deficient)
    ok = set(got) == set(expected) and all(_agrees(got[k], x) for k, x in expected.items())
    if echo is not None:
        echo(f"VST zero-volume assertion (PREREG 6.7), {ctx.symbol}: {'passed' if ok else 'failed'}")
    return bool(ok)


def assert_zero_volume(ctx: M.Context, expected: Mapping[Tuple[str, str, str], object], **kw) -> None:
    """``check_zero_volume`` that raises AssertionError when it fails, saying only that it failed (3.4)."""
    if not check_zero_volume(ctx, expected, **kw):
        raise AssertionError("the VST zero-volume decisions differ from DATA.md's (PREREG 6.7); nothing more is "
                             "printed (PREREG 3.4, 11 item 9)")


INSIDE = "inside the span"              # DATA.md part 2's word for a counted run with a bar inside a window's span
BEFORE = "before the span"              # its word where none is inside and one ends before the span (a warm-up event)


def data_expected(table, symbol: Optional[str] = None) -> Dict[Tuple[str, str, str], Dict[str, bool]]:
    """
    DATA.md part 2's zero-volume decisions of VST's line as ``check_zero_volume``'s ``expected``: per (timeframe,
    volume source, window), part 2's word (its ``zero_volume``: 'inside the span', 'before the span' or 'none'; 3.5
    Part 3) as the mapping {"examinable": the word is not 'inside the span', i.e. no counted run has a bar inside the
    window's span; "warm_up": the word is 'before the span', i.e. none has and one ends before the span, a warm-up
    event settled by the merge check after it}. Both kinds of decision of 6.7 are kept: the word has three values,
    and a bool would keep only the first. ``table`` is part 2's examinable table
    (``tradeiq3_data.series_checks(...)["examinable"]``, ``data_examinable.csv``) or
    ``tradeiq3_data.zero_volume_decisions(symbol)``: columns window, series, tf, volume, zero_volume, and symbol when
    it holds several (``symbol`` then picks one). Only the rows of VST's line read with a volume (``SERIES``) that
    carry a decision count: a window of which the data rule keeps no quarter has none.
    """
    cols = list(getattr(table, "columns", ()))
    syms = table["symbol"] if "symbol" in cols else [None] * len(table)
    out: Dict[Tuple[str, str, str], Dict[str, bool]] = {}
    for sym, w, key, tf, vol, z in zip(syms, table["window"], table["series"], table["tf"], table["volume"],
                                       table["zero_volume"]):
        if str(key) != SERIES or str(vol) in ("", "nan", "None") or str(z) in ("", "nan", "None"):
            continue
        if symbol is not None and sym is not None and str(sym) != str(symbol):
            continue
        out[(str(tf), str(vol), str(w))] = {"examinable": str(z) != INSIDE, "warm_up": str(z) == BEFORE}
    return out


def check_data_decisions(ctx: M.Context, table, windows: Mapping[str, Sequence[Tuple[object, object]]], *,
                         echo: Optional[Callable[[str], None]] = print) -> bool:
    """
    6.7's assertion as DATA.md part 2 runs it (``tradeiq3_data.part2``, on the market it loaded): ``check_zero_volume``
    with part 2's decisions (``data_expected(table, ctx.symbol)``) on the series and windows part 2 decided: the
    (timeframe, volume source) pairs of its table (on the study's grid, every row is read, so these are all of
    ``zero_volume_series``) and its windows, each with the runs part 1 kept for it (``windows``: name -> [(start, end),
    ...], part 2's ``window_plan``). Before both freezes part 2 decides the run windows and the exam windows (its
    reading 12), so the windows this module's own default adds (``full``, ``8y``, ``5y``, ``new``, ``1y``: the
    accounts', after both freezes) are not compared here. Both kinds of decision of 3.5 Part 3 are compared: per
    series and window ``examinable`` and, where it is True, whether a warm-up event exists (part 2's 'before the
    span'). Part 2's word is per window, so a window whose warm-up events part 2 all missed or all invented fails.
    One missed run while another also ends before that span does not fail (the module's zero-volume section). True
    when the key sets and every decision agree; prints one line, passed or failed, and nothing else (3.4).
    """
    expected = data_expected(table, str(ctx.symbol))
    names = {k[2] for k in expected}
    series = sorted({(k[0], k[1]) for k in expected}, key=lambda x: (TFS.index(x[0]), VOLUMES.index(x[1])))
    wins = {str(w): list(rr) for w, rr in windows.items() if str(w) in names}
    return check_zero_volume(ctx, expected, series=series, windows=wins, echo=echo)


# ───────────────────────────── claim 58 (8.1, 8.2) ─────────────────────────────

def _solve(f: Callable[[float], float], lo: float, hi: float, target: float, iters: int = 200) -> float:
    """The root of f(x) = target on [lo, hi] for f decreasing, by bisection."""
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _sum_exp(logs: Sequence[float]) -> float:
    m = max(logs)
    return min(1.0, math.exp(m) * math.fsum(math.exp(x - m) for x in logs))


def _pois_cdf(k: int, mu: float) -> float:
    """P(X <= k) for X ~ Poisson(mu)."""
    if k < 0:
        return 0.0
    if mu <= 0.0:
        return 1.0
    lm = math.log(mu)
    return _sum_exp([i * lm - mu - math.lgamma(i + 1) for i in range(k + 1)])


def _binom_cdf(x: int, n: int, p: float) -> float:
    """P(X <= x) for X ~ Binomial(n, p)."""
    if x < 0:
        return 0.0
    if x >= n or p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    lp, lq, c = math.log(p), math.log1p(-p), math.lgamma(n + 1)
    return _sum_exp([c - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq for i in range(x + 1)])


def poisson_interval(k: int, level: float = CONFIDENCE) -> Tuple[float, float]:
    """8.1: the exact Poisson ``level`` interval of a count ``k`` (Garwood): the means at which P(X >= k) and
    P(X <= k) are (1 - level) / 2."""
    k = int(k)
    if k < 0:
        raise ValueError("a count is at least 0")
    a = (1.0 - level) / 2.0
    lo = 0.0 if k == 0 else _solve(lambda mu: _pois_cdf(k - 1, mu), 0.0, float(k), 1.0 - a)
    hi = _solve(lambda mu: _pois_cdf(k, mu), float(k), k + 10.0 * math.sqrt(k + 1.0) + 10.0, a)
    return lo, hi


def share_interval(x: int, n: int, level: float = CONFIDENCE) -> Tuple[float, float]:
    """The exact (Clopper-Pearson) binomial ``level`` interval of the share x / n (reading V9 (b))."""
    x, n = int(x), int(n)
    if not 0 <= x <= n or n < 1:
        raise ValueError("a share x / n with 0 <= x <= n and n >= 1")
    a = (1.0 - level) / 2.0
    lo = 0.0 if x == 0 else _solve(lambda p: _binom_cdf(x - 1, n, p), 0.0, x / n, 1.0 - a)
    hi = 1.0 if x == n else _solve(lambda p: _binom_cdf(x, n, p), x / n, 1.0, a)
    return lo, hi


def f_holds(ours: float, video: float) -> bool:
    """8.1 class F without a boundary (counts and this share have none): |ours / the video's - 1| <= 0.25."""
    return bool(abs(float(ours) / float(video) - 1.0) <= F_TOLERANCE)


def part_word(holds: bool, lo: float, hi: float, video: float) -> str:
    """8.1's word of a part: "holds"; else "consistent (within noise)" when its 95% interval holds the video's
    figure; else "does not hold"."""
    if holds:
        return "holds"
    return "consistent (within noise)" if lo <= float(video) <= hi else "does not hold"


def claim_word(words: Sequence[str]) -> str:
    """8.1's word of a claim on a market from its parts' words: "holds" when every testable part holds; "holds or is
    consistent (within noise)" when every testable part holds or is consistent and one at least only is consistent;
    "does not hold" when none holds or is consistent; "holds in part" otherwise; "cannot be tested here" when no
    part is testable."""
    t = [w for w in words if not w.startswith("cannot be tested")]
    if not t:
        return "cannot be tested here"
    if all(w == "holds" for w in t):
        return "holds"
    if all(w in ("holds", "consistent (within noise)") for w in t):
        return "holds or is consistent (within noise)"
    if not any(w in ("holds", "consistent (within noise)") for w in t):
        return "does not hold"
    return "holds in part"


def _span(window, symbol: str, span=None) -> Tuple[str, str]:
    """(start, end) of a claim window: ``span`` when given (the evidence's ``span``), else the shim's 3.1 window."""
    return (str(span[0]), str(span[1])) if span is not None else S.window_span3(window, symbol)


def claim58_counts(ctx: M.Context, window: str = "cw", volume: str = "auto", span=None) -> Dict[str, object]:
    """
    Claim 58's counts on ``ctx``'s 4H bars (8.2: "the VST port, BTC 4H, cw"): the flips and the triangles of each
    side at the window's decision bars (``decided``), on 2.3's volume ("auto": BTC Binance) or "tick" (information),
    with the first open and the last close of the bars counted. The window (``span``, default the shim's 3.1 window)
    goes through the shim's ``score_guard`` (a sealed window is refused before both freezes, 3.3), and the market must
    hold it.
    """
    a, z = _span(window, ctx.symbol, span)
    S.score_guard(ctx.symbol, a, z, f"claim 58 ({ctx.symbol} {CLAIM58_TF}, {window})")
    a_s, z_s = S.s_of(a), S.s_of(z)
    if int(ctx.mk.t[0]) > a_s or int(ctx.mk.end_s) < z_s:
        raise ValueError(f"claim 58: the market does not hold {window} ({a} .. {z})")
    b = ctx.bars(CLAIM58_TF)
    out = vst_out(ctx, CLAIM58_TF, volume)
    up, dn = flips(out["dir"])
    m = decided(b, a_s, z_s)
    idx = np.flatnonzero(m)
    return {"symbol": ctx.symbol, "window": window, "volume": volume, "bars": int(m.sum()),
            "flips_up": int((up & m).sum()), "flips_down": int((dn & m).sum()),
            "triangles_up": int((np.asarray(out["tri_up"]) & m).sum()),
            "triangles_down": int((np.asarray(out["tri_dn"]) & m).sum()),
            "start": str(S.utc(int(b.t[idx[0]]))) if len(idx) else "",
            "end": str(S.utc(int(b.tc[idx[-1]]))) if len(idx) else ""}


_CLAIM58_TESTS = {"flips": "flips: F (246), the line's flips up and down", "triangles": "triangles: F (49), buy and "
                  "sell", "triangles per flip": "triangles / flips: F (0.20)"}


def _claim58_parts(cnt: Mapping[str, object]) -> List[Dict[str, object]]:
    """The three F parts of claim 58 from its counts (8.1): ours, the video's figure, the 95% interval (a count: the
    exact Poisson interval; the share: the exact binomial interval, reading V9), whether ours is within 25% of the
    video's (``holds``; None where the part cannot be tested), "consistent (within noise)" and the part's word."""
    fl = int(cnt["flips_up"]) + int(cnt["flips_down"])
    tr = int(cnt["triangles_up"]) + int(cnt["triangles_down"])
    rows = []
    for part, ours, count, of in (("flips", float(fl), fl, None), ("triangles", float(tr), tr, None),
                                  ("triangles per flip", (tr / fl) if fl else NAN, tr, fl)):
        video = CLAIM58[part]
        if of == 0:
            rows.append({"part": part, "ours": ours, "video": video, "count": count, "of": of, "lo": NAN,
                         "hi": NAN, "holds": None, "consistent": None,
                         "verdict": "cannot be tested here (denominator not above 0)", "how": "no flip"})
            continue
        lo, hi = poisson_interval(count) if of is None else share_interval(count, of)
        holds = f_holds(ours, video)
        word = part_word(holds, lo, hi, video)
        how = ("a count: the exact Poisson 95% interval" if of is None else
               "a share of the flips: the exact binomial 95% interval (Clopper-Pearson)")
        rows.append({"part": part, "ours": ours, "video": video, "count": count, "of": of, "lo": lo, "hi": hi,
                     "holds": holds, "consistent": word == "consistent (within noise)", "verdict": word,
                     "how": how})
    return rows


def _claim_windows(ev) -> Tuple[str, ...]:
    """The evidence's claim windows: ``ev.windows`` (or ``ev.claim_windows``), or ``ev.window``; default ("cw",)."""
    for name in ("windows", "claim_windows"):
        w = getattr(ev, name, None)
        if w:
            return (w,) if isinstance(w, str) else tuple(w)
    w = getattr(ev, "window", None)
    return (str(w),) if w else ("cw",)


def claim58(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-58 extra (8.2, graded as 8.1 says): "On BTC 4H the line flipped 246 times, and only 49 flips
    printed a triangle", on the VST port, BTC 4H, per claim window of the evidence (``ev.windows``, or ``ev.window``;
    default ``("cw",)``; after both freezes ``e1`` as information, 8.1) and per volume: Binance (graded) and Exness
    tick volume (information, 8.2). ``ev`` gives ``context(symbol)`` (a Context3 of BTCUSDm that holds the window),
    optionally ``symbols`` (the markets of the pass, default gold and BTC: without BTCUSDm there is no row, [], and no
    context is read, as the other modules' one-market extras give) and optionally ``span(window, symbol)`` (default
    the shim's 3.1 window). One row per part (flips F (246), triangles F (49), triangles per flip F (0.20)) with the
    keys claim, part, symbol, window, rows, test, class, holds (True / False; None when the part cannot be tested),
    verdict, note, start, end (the first open and the last close of the bars counted), and the figures volume, ours,
    video, count, of, lo, hi (the 95% interval), consistent and information. The claim's word on the market over its
    parts is ``claim_word`` of their verdicts (8.1).
    """
    windows = _claim_windows(ev)
    bad = [w for w in windows if w not in CLAIM58_WINDOWS]
    if bad:
        raise ValueError(f"claim 58 is graded on cw, and after both freezes shown on e1 (PREREG 8.1); not {bad}")
    if CLAIM58_SYMBOL not in getattr(ev, "symbols", C.SYMBOLS):
        return []                                    # BTC's claim: no row, and no market read, in another pass
    ctx = ev.context(CLAIM58_SYMBOL)
    out: List[Dict[str, object]] = []
    for w in windows:
        span = ev.span(w, CLAIM58_SYMBOL) if callable(getattr(ev, "span", None)) else None
        for volume, label in (("auto", "Binance BTCUSDT volume"), ("tick", "Exness tick volume")):
            cnt = claim58_counts(ctx, w, volume, span)
            info = volume == "tick" or w != "cw"
            note = ("information (8.2: Exness tick volume)" if volume == "tick" else
                    "information (8.1: the claims on e1)" if w != "cw" else "graded (8.1)")
            for r in _claim58_parts(cnt):
                out.append({"claim": 58, "part": r["part"], "symbol": CLAIM58_SYMBOL, "window": w,
                            "rows": f"the VST port, {CLAIM58_SYMBOL} {CLAIM58_TF}, {label}",
                            "test": _CLAIM58_TESTS[r["part"]], "class": "F", "holds": r["holds"],
                            "verdict": r["verdict"], "note": f"{note}; {r['how']}", "start": cnt["start"],
                            "end": cnt["end"], "volume": label, "ours": r["ours"], "video": r["video"],
                            "count": r["count"], "of": r["of"], "lo": r["lo"], "hi": r["hi"],
                            "consistent": r["consistent"], "information": info})
    return out
