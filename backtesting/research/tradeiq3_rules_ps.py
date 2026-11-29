"""
Precision Sniper (WillyAlgoTrader, version 2.3.0) as rules (study 4, PREREG 6.4): the rows of the ps module for the
driver (``tradeiq3.py``), ``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx,
variants)``, ``plan_counts(symbol)`` and ``main_signal(ctx, tf)`` (the combo module's), the series of 3.5 this script
owns (registered at import), and the extras of PREREG 8.2's claims 42 and 67, 7.12's PS pairs and 8.4's statement.

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_ps as RP, tradeiq3_rules_common as C
    ctx = S.Context3(S.load3("XAUUSDm"))       # the shim's guarded market, from the data start to 2026-11-13
    vs = RP.variants("XAUUSDm")                # 82 rows: 74 eligible + 8 sensitivities (6.4); 2 on a claim market
    ex = RP.build(vs[0], ctx)                  # a C.SignalExec (a tradeiq2_market.Exec): XAUUSDm|1H|PS|SNP|LS|F0|X0|S2
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))   # the shim scores it (4.1, 4.6)
    C.reads_of(vs[0])                          # (ATR(14) 1H, PS labels 1H with the row's volume): the warm-up (3.5)
    RP.describe(vs[0])                         # the row in words (FINALISTS.md)
    buy, sell = RP.main_signal(ctx, "4H")      # the main rule's events, for the combo module's PS rows (6.10)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): sections 1.4
(question 8: the start date), 2.3 (volume), 3.5 (the warm-up rule: "PS labels" 165 bars on 1H and 267 on 4H and 1D,
"SNP-X" 49 and 79; the merge check compares the labels and SNP-M's TP1 and TP2 triggers), 4.1-4.5 (execution, the
video's protocol, costs, R and R14, the exit and stop tokens: X0, XT2, XT3, XBE, XP, S2, SA, SP), 5.3-5.5 (the
filters, CF, how a filter applies), 6 (what every script's section shares: the base set, the exit variants, the video's
rows V, K and V1H, the SA rows, the ids, eligibility), 6.4 (this script's rows, its readings and SNP-M), 6.11 (the
claim-market rows), 6.12 (the counts), 7.1-7.2 (family and status), 7.12 (the pairs) and 8.2 (claims 36-42, 67) with
8.1 (how a claim is graded), 8.3 (the episode of claim 42) and 8.4 (settled by the code). The rows are written on the
shared rule layer ``tradeiq3_rules_common`` (C: ``shared_rows``, ``variant``, ``exec_of``, ``Plan``, the registry,
``describe_row``, ``check_counts``); the indicator is the reconciled port A ``tradeiq3_ind_ps`` (PS; equal bit for bit
to port B on the 1H, 4H and 1D bars of both symbols from the data start, with every input row of 6.4;
``porting/ps.md``); the filters are ``tradeiq3_filters`` (5.3); execution and scores are the shim's
(``tradeiq3_market``: ``run_exec3``, ``scores3``, ``run_variant3``), which runs study 2's engine unchanged. This module
loads nothing and scores nothing. Nothing is tuned: every input of the script is its default (the port's
``DEFAULTS``) unless 6.4 says otherwise. Line numbers L... are those of the owner's plain-text copy of the script (Pine
v6, 1,023 lines; third-party code, cited here, never copied; ``survey/spec_sniper.md``).

The grid (PREREG 6.4; family PS, 7.1)
-------------------------------------
Ids are ``symbol|tf|PS|rule|side|filter|exit|stop`` (6). On XAUUSDm and BTCUSDm, 82 rows each:

=============================================================================== ===== ==================================
rows                                                                             n     status (7.2)
=============================================================================== ===== ==================================
SNP, the base set: SNP x LS, LO x CF (5.4) on 1H, 4H, 1D, X0, S2                  38    eligible
SNP, the exits: 4H x LS, LO x F0, E200 (K) x XT2, XT3, XBE, S2                    12    eligible
SNP-M, the script's own model: 1H, 4H, 1D x LS, LO, F0, XP, SP                    6     eligible
SNP-A ("A+ Only") and SNP-AA ("A+ and A"): 1H, 4H, 1D x LS, LO, F0, X0, S2        12    eligible
SNP-X, the preset's fast / slow EMA cross alone: 1H, 4H, 1D x LS, LO, F0, X0, S2  6     eligible
SNP with the preset's ATR stop: 4H x LS, LO, F0, X0, SA                           2     sensitivity
SNP-V1 (evidence model v1): 4H x LS, LO, F0, X0, S2                               2     sensitivity
SNP-2020 (the script's default start date): 4H x LS, LO, F0, X0, S2               2     sensitivity
SNP-NY (the VWAP day at 17:00 New York; gold only): 4H x LS, LO, F0, X0, S2       2     sensitivity
SNP-TICK (BTC on Exness tick volume; BTC only): 4H x LS, LO, F0, X0, S2           2     sensitivity
=============================================================================== ===== ==================================

That is 74 eligible rows and 8 sensitivities on each symbol (6.4's total; ``C.expected_rows('ps', symbol)``). The
video's rows are base-set rows: V(PS) = ``SNP|4H|LS|F0|X0|S2``, K5 = K(PS) = ``SNP|4H|LS|E200|X0|S2`` (the video's
filter is the EMA200), V1H(PS) = ``SNP|1H|LS|F0|X0|S2``, VLO(PS) = ``SNP|4H|LO|F0|X0|S2``. On EURUSDm, GBPUSDm,
USDJPYm and USTECm (6.11) the rows are V(PS) and K(PS), status "claim-market information", each with the market's own
tick. The rows come from ``C.shared_rows`` (the base set, the exits and the SA rows on gold and BTC; V and K on a claim
market) plus this module's extras. None is COMBO: PS's HF200, XAT, FS, FR and XM2 rows are the combo module's, on
``main_signal``.

What a row trades: the script's labels (6.4 "Signal", reading 17)
-----------------------------------------------------------------
Port A runs on the row's bars (``ctx.bars(tf)``, the bid, UTC boundaries; 2.2) with:
* the Auto preset by chart seconds (L130): 1H is Default (EMAs 9 / 21 / 55, RSI 13, ATR 14, minimum score 5 / 10, stop
  1.5 ATR), 4H and 1D are Swing (EMAs 13 / 34 / 89, RSI 21, ATR 20, minimum score 6 / 10, stop 2.5 ATR); the port reads
  the timeframe's name;
* evidence model v2; volume on: gold and the claim and transfer markets their tick volume, BTC Binance BTCUSDT spot
  volume through the shim's ``Context3`` (``tradeiq3_filters.volume``; 2.3), the SNP-TICK rows Exness tick volume; the
  session VWAP on 1H and 4H only (``timeframe.isintraday``), its day the UTC day of the bar's open time (the port's
  default anchor: gold's Sunday stub is a day of its own);
* the higher-timeframe filter off; grade filter All with Hide C; volatility mode Skip Signals (threshold 1.3); one
  re-entry per crossover cycle; no extra confirmation bars (the port's defaults);
* the tick of the market, ``ctx.mk.tick`` = 10^-digits of its contract (6.4: 0.001 gold, USDJPYm and XAGUSDm; 0.01
  BTC, USTECm and US30m; 0.00001 the other FX pairs), which sets the plan's rounding, the 2-tick minimum risk and the
  step-stop threshold, so it changes the labels; the model works in integer ticks (the port's ``tick_math="ticks"``);
* **the entry start date at the data start** (1.4, question 8; a declared deviation from the script's 2020-01-01):
  ``start`` = the open time of the first bar the port is given, so every bar is inside the date window. SNP-2020
  keeps the script's 2020-01-01 00:00 UTC (``SCRIPT_START``).
The labels are the port's ``signal``: +1 a "Long" label, -1 a "Short" label, the "RE" re-entry labels included
(``signal_reentry``). They come from the script's full gate and its internal model trade, ported whole (L507-686), and
are final at their bar's close (the model runs on confirmed bars only, L507). The port prints at most one label a
bar. A rule row turns them into ``C.exec_of`` (the video's protocol, 4.2): at every "Long" label a long candidate and,
on LS rows, at every "Short" label a short one, decided at the label bar's close and filled at the next M1 open; the
filter must allow the side there (5.5); a same-side label while a position is open is ignored, an opposite label exits
whatever the filter says (and reverses where its own entry is allowed); after a stop the next label of either side
enters (reading 2).

The rules (6.4)
---------------
* SNP (the base set, the exits, the SA rows, the claim-market rows): the labels above. Stop S2 = 2 x ATR(14) of the
  row's timeframe at the label bar (4.2); XT2 / XT3 / XBE as 4.5; SA = 2 x the port's ``atr``, the preset's Wilder
  ATR (14 on 1H, 20 on 4H and 1D; the SA rows are 4H).
* SNP-M (XP, SP): the script's own model as an executable plan. Entry at each label at the next M1 open;
  ``stop_level`` = the label's plan stop (the model trade's ``initialStop`` at the label bar) and ``target_level`` = its
  TP3, absolute levels (4.1: |fill - level| from the actual fill; an entry whose fill is at or beyond either is
  dropped). The step stops (``step_stops``) follow the plan of the most recent label of either side: from the chart bar
  after the bar on which TP1 is first touched (the bid high >= TP1 for a long, the bid low <= TP1 for a short, counted
  from the bar after the label bar) the stop moves to break-even, which is our fill (the harness's ``tighten_be`` with
  the plan's stop as the level); from the chart bar after TP2 is first touched, to TP1. Exit also at the opposite
  label. When a same-side label was ignored while busy, the newer label's plan drives the step stops (reading 5).
* SNP-A / SNP-AA: the labels with the grade filter "A+ Only" / "A+ and A" (L47, L279), which raise the required
  evidence and so change the gate and the labels.
* SNP-X (a control: does the checklist help?): the preset's fast / slow EMA cross alone (9 / 21 on 1H, 13 / 34 on 4H
  and 1D), every cross an event: the port's ``bull_cross`` / ``bear_cross`` (L227-228), with no gate, warm-up, model
  trade or date window.
* SNP-V1: evidence model "v1 legacy" (the presenter's spoken list, L52). SNP-2020: the script's start date. SNP-NY:
  the VWAP day starting at 17:00 New York (``tradeiq3_ind_ps.day_anchor(t, "America/New_York", 17)``, daylight saving
  included). SNP-TICK: BTC on Exness tick volume. Each is otherwise SNP|4H|F0|X0|S2.

The series (3.5), registered at import
--------------------------------------
* "PS labels" (registered by ``tradeiq3_rules_common``; W 165 on 1H, 267 on 4H and 1D; merge check yes; volume, zero
  runs of 20, a day's first bar on 1H and 4H): this module attaches its compute, ``labels_compute`` = the port with the
  base inputs on the bars given (the keywords give the timeframe and the market's tick) and the outputs the merge check
  compares: ``buy``, ``sell`` and SNP-M's triggers ``tp1_long``, ``tp1_short``, ``tp2_long``, ``tp2_short`` (the bars
  at which TP1 / TP2 of the most recent label's plan is first touched). The plan's levels carry a Wilder ATR and are
  not compared (3.5 Part 2). SNP, SNP-M, the SA, exit, claim-market and SNP-TICK rows read it (SNP-TICK with volume
  "tick").
* "SNP-X" (registered there; W 49 on 1H, 79 on 4H and 1D; merge check no; no volume): compute = the port's crosses
  computed with no volume (they read none), ``buy`` / ``sell``.
* The rules whose labels have no row of their own in 3.5's table read a series derived from "PS labels" (its W, merge
  flag and zero-volume rule; ``C.derive``), each with its own compute: "PS labels (SNP-A)", "PS labels (SNP-AA)" on 1H,
  4H and 1D; "PS labels (SNP-V1)", "PS labels (SNP-2020)", "PS labels (SNP-NY)" on 4H, the only timeframe of their
  rows (``SERIES``).
``C.reads_of(v)`` gives each row ATR(14), its series (with the row's volume source when the series reads volume) and
its filter's series. So, as 6.12 expects: gold's 1D rows that read the labels (SNP's ten, SNP-M's, SNP-A's and
SNP-AA's two each: 16) need 267 1D bars and do not fit gold's ``e2``; SNP-X's 1D rows need 79; BTC's E200 rows on 1D
(2) need 461 (EMA(200)). ``DATA.md``'s counts decide (3.5).

What is known when (no look-ahead)
----------------------------------
Every array ``build`` hands ``C.exec_of`` is final at its bar's close: the labels and crosses (the port reads bars 0 ..
t; it is causal, tested in its own tests), the port's ATR, the plan's stop and TP3 at the label bar, and the step
stops: the trigger at bar b reads the most recent label at or before b and the bid high / low of the bars from it to
b. The harness takes a position's tightening rows from the bar after its decision bar and applies a row decided at
bar b at the open after b's close (4.1). Removing the bars after t changes no decision up to t: tested with
``C.assert_causal`` on synthetic markets for every rule, and on sampled bars of the real ones through the memory lock
(``values=False``; the test file).

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-------------------------------------------------------------------------------
1. THE DATA START. "The entry start date is the data start" (6.4, 1.4 question 8) is the port's ``start`` = the open
   time of the first bar it is given (the market's first bar; a merge check's run B, its own first bar): every bar
   lies inside the date window, as with no start at all. The end stays the script's 2100-01-01.
2. ONE STREAM OF LABELS. The labels are the port's ``signal`` (+1 / -1), RE labels included; an RE label is a signal
   like any other (reading 2). No bar holds both (the port prints one label a bar), so ``C.signal_exec``'s refusal of a
   bar with both events never acts.
3. SNP-X'S CROSSES. "Every cross a signal" is every bar where the port's fast EMA crosses its slow one (``bull_cross``
   / ``bear_cross``, Pine's ``ta.crossover`` / ``ta.crossunder`` from bar 1), whatever the gate, the warm-up, the date
   window or the model trade. They are computed with no volume: the EMAs read the close only, and 3.5's SNP-X row has
   no volume rule (BTC's SNP-X rows therefore need no klines).
4. SNP-M'S PLAN. The label's plan is the model trade the label opens, read at the label bar: ``trade_initial_stop`` (=
   the side's ``makePlan`` stop, L283-300, the structure-widened and capped ATR stop rounded to the tick) and
   ``trade_tp1`` .. ``trade_tp3``.
5. SNP-M'S STEP STOPS (``step_stops``). For each label L of side d, the bars from L + 1 up to the next label (of either
   side; excluded, since from its bar on that label is the most recent) are L's plan's bars. A touch compares the chart
   bar's bid high (a long) or low (a short) with the level as the script's model compares them, both in whole ticks
   (``round_to_mintick`` of the bar price, spec trap 14; exact for the store's prices, which lie on the tick grid). On
   the first bar touching TP1: a tightening at the plan's stop with ``tighten_be`` (break-even: the harness takes the
   tighter of the level and our fill); on the first bar touching TP2: a tightening at TP1. When one bar is the first to
   touch both, both steps act from the same next bar, so that bar holds one row: TP1 with ``tighten_be`` (the tighter
   of TP1 and our fill). Each step is one row (the stop moves once; a level repeated on later bars would turn a later
   gap through it into a market exit at the open instead of a gap stop). TP3 is the harness's target. A newer label of
   the open trade's side (ignored while busy) starts its own plan's steps from the bar after it, and its break-even
   step's level is its own plan's stop: the stop moves to the tighter of that stop and our fill (6.4: "Break-even is
   our fill: the harness's tighten_be, with the plan's stop as the level"). The initial stop and TP3 stay those of the
   entry's label (the harness fixes them at the fill).
6. THE COUNT OF IGNORED LABELS. 6.4's "Such cases are counted and reported" is the harness's ``busy`` count of each
   SNP-M row (``scores3``'s ``n_busy``): on an F0 row every candidate the harness skips is a same-side label met while
   a position is open, because an opposite label exits at the same open at which its own entry fills (a reversal, not
   busy).
7. SA'S ATR is the port's ``atr`` (L203: the RMA of the true range, high - low on bar 0, of the preset's length),
   2 x it from the fill.
8. SNP-NY'S DAY is ``day_anchor(t, "America/New_York", 17)``: a VWAP period starts on bar 0 and on each 4H bar whose
   17:00-to-17:00 New York day (wall-clock, daylight saving included) differs from the previous bar's. The porting
   notes found that on UTC 4H bars this day starts on exactly the bars where the UTC day starts, so SNP-NY's labels
   equal SNP's on every bar (``porting/ps.md`` section 8, finding 2); its two rows stay, as 6.4 lists them.
9. THE TICK of every row is ``ctx.mk.tick`` (the shim's ``TMarket3``: 10^-digits of the market's contract), read at
   build time, never a constant, so the claim and transfer markets use their own; the step stops' touches use the
   same tick.
10. VOLUME "auto" is ``tradeiq3_filters.volume`` (gold and the other markets tick volume; BTC Binance BTCUSDT, refused
    outside the shim's ``Context3``); "tick" is the bars' tick volume. A transfer row (7.10) keeps "auto", which is the
    transfer market's tick volume (2.3).
11. THE DERIVED SERIES' KEYS are "PS labels (<rule>)" (reading 11 of ``tradeiq3_rules_common``), registered with
    "PS labels"' W, merge flag and zero-volume rule on the timeframes of their rows only. Their merge-check outputs are
    ``buy`` and ``sell``; only "PS labels" carries SNP-M's triggers (only SNP-M reads them). Every label series also
    gives ``valid``, F's flag for DATA.md part 2 (2.4: "Each series' first valid bar F on the real bars"; the data
    module's reading 7 reads it and leaves it out of the merge check): the port's ``ready`` (L222: the script's own
    warm-up, 55 x 3 bars on 1H and 89 x 3 on 4H and 1D, with its ATR, RSI, ADX, volume and VWAP ready) and its
    ``date_allowed`` (L306: the bar opens at or after the series' start date and closes before its end), the gate's
    first two tests (codes 1 and 2), under the series' inputs: the first bar on which a label can print. Every series
    but SNP-2020 starts at the data start (reading 1), so ``date_allowed`` holds from bar 0 and F is the port's warm-up;
    SNP-2020's start date, 2020-01-01, gates its labels, so its F is its first bar opening at or after 2020-01-01 once
    the port is ready, which on the real bars lies after the table's W (the data module then applies the larger of W
    and F, 3.5). SNP-X's is True from bar 1 (a cross needs the previous bar; its EMAs exist from bar 0).
12. ROWS THAT EQUAL OTHERS. By the porting notes (``porting/ps.md`` section 8): SNP-AA's 4H and 1D rows give the same
    labels as SNP's (on Swing, "A+ and A" asks for 5 of 7 factors on 4H and 4 of 6 on 1D, as the preset's minimum
    score already does), and SNP-2020 equals SNP 4H on every selection window (no label differs on ``dv``). The rows
    are kept and run as 6.4 lists them.
13. A TRANSFER ROW (7.10, ``C.transfer_variant``) is built from its frozen row's tokens and settings on the transfer
    market's bars, tick and volume.

The claims (8.2, 8.3, 8.4; the extras the driver looks up by name)
------------------------------------------------------------------
* ``claim42(ev)`` (8.2 claim 42; 8.3's episode "42 gold, October 2026"): V(PS) on gold at x1.0 on each window of
  ``ev.windows`` (default ``("cw",)``, the video's window, 8.1; after both freezes ``("e1",)`` gives the information
  table, where the episode cannot be tested), E: a long whose entry decision falls on a Friday of October 2026 and
  that ends at its stop on the following Monday. ``ev`` provides ``ev.symbols`` (the markets graded: gold and BTC),
  ``ev.context(symbol)`` (the shim's ``Context3`` from the data start) and optionally ``ev.span(window, symbol)``
  (default ``tradeiq3_market.window_span3``), as the other rule modules' extras read it. The extra executes V(PS)
  itself (``build`` and the shim's ``run_exec3``), the same run as the results' row. A row's keys are ``CLAIM_KEYS``
  (claim, part, symbol, window, rows, test, class, holds: True / False / None when it cannot be tested, verdict,
  note, start and end of the trades counted, and information: True on every window but ``cw``, reading C2) and the
  part's figures (``candidates``). It is computed with the exam, after both freezes (3.4); before them it runs only
  on synthetic markets (the tests).
* ``claim67_pairs(symbol)``: claim 67's PS pairs (4H, F0, LS and LO: X0 against XT2, XT3 and SNP-M), as (the X0 row,
  the other row); X0 wins a pair when its R14 per year is strictly higher (R14 because SNP-M's own R is on its plan
  stop, 4.4).
* ``pairs(symbol)``: 7.12's pairs that only this script has: SNP-X against SNP with the same tokens (does the
  checklist help?) and SNP-M against SNP|F0|X0|S2 of the same timeframe and side (C6). 7.12's other pairs that hold a
  PS row swap one shared token (the filter, the exit, the side) and need no module code.
* ``code_facts()``: 8.4's PS statement, settled by the code, with the port's numbers.
* Claims 36-41 and the parts of claims 10, 13-22, 66 and 68 that name V(PS), K(PS) or SNP-M read only the rows'
  results (their scores and trades on ``cw`` at x1.0 and x2.0) and are the driver's, with no module code: 36 reads
  V(PS)'s ``r_per_year``, ``trades`` / ``years``, ``win_rate_r``, ``pf_r`` and ``r_per_year_x2`` and the six V rows'
  ``r_per_year``; 37 ``r_total`` and ``r_total_x2`` of V(PS) and V(ST) (1 - R(x2.0) / R(x1.0), not testable where
  R(x1.0) is not above 0); 38 ``r_ex5`` / ``r_total`` of V(PS) and V(ST); 39 ``pf_r`` of V(PS) on gold and of the six
  on USTECm; 40 the R of V(PS)'s long and short trades and ``loss_streak``; 41 ``pf_r`` of K(PS) and V(PS).

Claims reading (proposed for DEVIATIONS.md):
C1. Claim 42's episode (8.3): a long of V(PS) on gold whose entry decision, the decision bar's close (8.3: "'Entry
    decision' is the signal bar's close"; the bar's nominal end, ``tc``), lies in [Friday 00:00, Saturday 00:00) UTC on
    a Friday of October 2026, read half-open as the ST, PPST, PMAX and SMB modules read 8.3's dates. So the 4H bar
    opening on Thursday 20:00 (closing Friday 00:00) counts, and the one opening on Friday 20:00 does not: it closes on
    Saturday 00:00 and on gold fills at Sunday's reopen, a Saturday decision. Its exit is a stop ("stop" or "gap stop")
    filled inside the study's 1D bar of the following Monday (2.2: gold's Sunday stub belongs to Monday's 1D bar, so a
    gap stop at Sunday's reopen counts). The episode holds when one such long exists; the number of Friday longs of the
    month is reported. A window that does not reach into October 2026 cannot test it; ``cw`` ends on 2026-11-01, so a
    long of Friday 30 October is closed by the window's end, not by a stop.
C2. Every claim row says whether it is information (8.1: "After both freezes the same table on e1 is information";
    3.1 and 7.6 list the claims on e1 as information): ``information`` is True on every window but ``cw`` and False
    on ``cw``, as the ST, PPST, PMAX, RMI, COMBO and VST extras mark theirs, and an e1 row's note starts "information
    (8.1: the claims on e1)". Claim 42 is graded on ``cw`` only.
"""

from __future__ import annotations

import json
import math
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import tradeiq2_market as M
from . import tradeiq3_filters as F3
from . import tradeiq3_ind_ps as PS
from . import tradeiq3_rules_common as C

__all__ = [
    "MODULE", "KEY", "FAMILY", "MAIN", "RULES", "LABELS", "SNP_X", "SERIES", "SETTINGS", "SCRIPT_START", "NY_DAY",
    "STEP_KEYS", "KEEP", "SIGNAL_WORDS", "DERIVED_HOW", "CLAIM_KEYS", "CLAIM_WINDOWS", "EPISODE42",
    "variants", "row_of", "build", "describe", "warm", "plan_counts", "main_signal",
    "port_inputs", "run_port", "port_outputs", "snp_x_events", "label_events", "label_valid", "step_stops", "plan_of",
    "snp_m_plan", "rule_exec", "labels_compute", "derived_compute", "snp_x_compute", "label_table",
    "claim42", "episode42", "claim67_pairs", "pairs", "code_facts", "FACTOR_BITS",
]

MODULE = "tradeiq3_rules_ps"           # the Context cache's module key
KEY = "ps"                             # PREREG 1.1's module key
FAMILY = C.FAMILY_OF[KEY]              # 7.1: "PS"
MAIN = C.MAIN_RULE[KEY]                # 6: the main rule token "SNP"
RULES = C.RULES[KEY]                   # 6.4's rule names
LABELS = C.MAIN_SERIES[KEY]            # 3.5: "PS labels"
SNP_X = C.RULE_SERIES["SNP-X"]         # 3.5: "SNP-X"
SCRIPT_START = int(PS.DEFAULT_START)   # L40: 2020-01-01 00:00 UTC, the script's own start date (SNP-2020)
NY_DAY = ("America/New_York", 17)      # 6.4 SNP-NY: the VWAP day at 17:00 New York
GRADE_ONLY, GRADE_A = "A+ Only", "A+ and A"     # L47: the grade filter's options (SNP-A, SNP-AA)
EVIDENCE_V1 = "v1 legacy"              # L52: evidence model v1 (SNP-V1)

# the series each rule's labels read (3.5; reading 11): the table's keys and the keys derived from "PS labels"
SERIES: Dict[str, str] = {
    "SNP": LABELS, "SNP-M": LABELS, "SNP-TICK": LABELS, "SNP-X": SNP_X,
    "SNP-A": f"{LABELS} (SNP-A)", "SNP-AA": f"{LABELS} (SNP-AA)", "SNP-V1": f"{LABELS} (SNP-V1)",
    "SNP-2020": f"{LABELS} (SNP-2020)", "SNP-NY": f"{LABELS} (SNP-NY)",
}
# the port's inputs of each label series beyond the script's defaults (6.4); "start" and "vwap_day" are resolved on
# the bars given (reading 1, reading 8)
SETTINGS: Dict[str, Mapping[str, object]] = {
    LABELS: {"start": "data start"},
    SERIES["SNP-A"]: {"start": "data start", "grade_filter": GRADE_ONLY},
    SERIES["SNP-AA"]: {"start": "data start", "grade_filter": GRADE_A},
    SERIES["SNP-V1"]: {"start": "data start", "evidence_model": EVIDENCE_V1},
    SERIES["SNP-2020"]: {"start": "script"},
    SERIES["SNP-NY"]: {"start": "data start", "vwap_day": "New York 17:00"},
    SNP_X: {"start": "data start", "volume": "none"},
}
# the timeframes a derived series is read on: those of its rows (6.4)
_DERIVED_TFS: Dict[str, Tuple[str, ...]] = {"SNP-A": C.TFS, "SNP-AA": C.TFS, "SNP-V1": ("4H",), "SNP-2020": ("4H",),
                                            "SNP-NY": ("4H",)}
# what the rule layer reads of the port (the rest of its 105 keys stays in the port); ``ready`` (L222, the gate's
# warm-up) and ``date_allowed`` (L306, the gate's start date) only as the label series' F flag ``valid`` (reading 11)
KEEP = ("signal", "signal_reentry", "bull_cross", "bear_cross", "atr", "trade_initial_stop", "trade_tp1",
        "trade_tp2", "trade_tp3", "trade_grade", "ready", "date_allowed")
STEP_KEYS = ("tighten_long", "tighten_short", "tighten_be", "tp1_long", "tp1_short", "tp2_long", "tp2_short")
NAN = math.nan


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


# ───────────────────────────── the grid (6.4, 6.11, 6.12) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY PREREG 6.4's rows of ``symbol`` (the module docstring's table): on XAUUSDm and BTCUSDm the shared rows of
    section 6 (``C.shared_rows``: the base set, the exits on 4H with F0 and E200, the SA rows) and this script's extras
    (SNP-M, SNP-A, SNP-AA, SNP-X on 1H, 4H and 1D; SNP-V1 and SNP-2020 on 4H; SNP-NY on gold's 4H, SNP-TICK on BTC's):
    82 rows, 74 eligible and 8 sensitivities. On a claim market V(PS) and K(PS) (6.11, claim-market information). On a
    transfer market none: 7.10 runs only the frozen champions there (``C.transfer_variant``).
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    for rule in ("SNP-M", "SNP-A", "SNP-AA", "SNP-X"):
        x, s = ("XP", "SP") if rule == "SNP-M" else ("X0", "S2")
        out += [C.variant(symbol, tf, KEY, rule, side, "F0", x, s, series=(SERIES[rule],))
                for tf in C.TFS for side in C.SIDES]
    extra = ["SNP-V1", "SNP-2020"] + (["SNP-NY"] if symbol == C.GOLD else ["SNP-TICK"])
    for rule in extra:
        vol = "tick" if rule == "SNP-TICK" else "auto"
        out += [C.variant(symbol, "4H", KEY, rule, side, "F0", "X0", "S2", status="sensitivity",
                          series=(SERIES[rule],), volume=vol) for side in C.SIDES]
    return out


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        vs = variants(symbol)
        table = {v.id: v for v in vs}
        if len(table) != len(vs):
            raise AssertionError("duplicate ids in the Precision Sniper grid")
        _CANON[symbol] = table
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """The canonical row of ``variant`` (``variants``, looked up by its id): its settings are the grid's, whatever a
    hand-made Variant carries. A transfer row (7.10) is checked against the frozen row it names (``from_id``) and kept
    as ``C.transfer_variant`` made it (reading 13)."""
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_ps.variants)")
    if variant.symbol in C.TRANSFER_SYMBOLS:
        origin = C.parse_id(str(variant.params.get("from_id", ""))) if variant.params.get("from_id") else None
        frozen = _canonical(origin.symbol).get(variant.params["from_id"]) if origin is not None and \
            origin.symbol in C.SYMBOLS else None
        if frozen is None or C.make_id(variant.symbol, *C.tokens(frozen)[1:]) != variant.id:
            raise ValueError(f"{variant.id}: not a transfer of a PS row of PREREG 6.4 (C.transfer_variant)")
        want = {**frozen.params, "status": "transfer information", "from_id": frozen.id}
        if json.dumps(dict(variant.params), sort_keys=True, default=str) != json.dumps(want, sort_keys=True,
                                                                                        default=str):
            raise ValueError(f"{variant.id}: its settings are not its frozen row's ({frozen.id})")
        return variant
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family, v.script) != (variant.tf, variant.family, variant.script):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.4 (tradeiq3_rules_ps.variants)")
    return v


_row = row_of


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12; ``C.check_counts``)."""
    return C.plan_counts(variants(symbol))


# ───────────────────────────── the port's runs (6.4) ─────────────────────────────

def port_inputs(key: str, t) -> Dict[str, object]:
    """The port's inputs for a label series ``key`` (``SERIES``' values) on bars whose open times are ``t``: the start
    date (reading 1: the data start, ``t[0]``; SNP-2020 the script's ``SCRIPT_START``), the grade filter (SNP-A,
    SNP-AA), the evidence model (SNP-V1) and the VWAP anchor (SNP-NY: the 17:00 New York day, reading 8). Every other
    input is the script's default."""
    if key not in SETTINGS:
        raise ValueError(f"{key!r}: not a series of this script ({', '.join(SETTINGS)})")
    t = np.asarray(t, np.int64)
    s = SETTINGS[key]
    kw: Dict[str, object] = {"start": SCRIPT_START if s["start"] == "script" else
                             (int(t[0]) if len(t) else SCRIPT_START)}
    for k in ("grade_filter", "evidence_model"):
        if k in s:
            kw[k] = s[k]
    if s.get("vwap_day"):
        kw["vwap_anchor"] = PS.day_anchor(t, NY_DAY[0], NY_DAY[1])
    return kw


def run_port(o, h, l, c, v, t, *, tc, tf: str, tick: float, key: str = LABELS) -> Dict[str, np.ndarray]:
    """Port A on one chart's bars with the series' inputs (``port_inputs``): the chart timeframe ``tf`` (the Auto
    preset by chart seconds), the market's ``tick``, the volume ``v`` (None: SNP-X, which reads none). The arrays the
    rule layer reads (``KEEP``), read-only."""
    if SETTINGS.get(key, {}).get("volume") == "none":
        v = None
    out = PS.ps(o, h, l, c, v, t=t, tc=tc, tf_seconds=tf, mintick=float(tick), **port_inputs(key, t))
    return {k: _ro(out[k]) for k in KEEP}


def _volume(ctx: M.Context, tf: str, source: str) -> Optional[np.ndarray]:
    """Reading 10: "auto" is 2.3's volume (``tradeiq3_filters.volume``: tick volume, BTC Binance through the shim's
    Context3), "tick" the bars' tick volume, "none" no volume."""
    if source == "none":
        return None
    if source not in C.VOLUMES:
        raise ValueError(f"volume source {source!r}: one of {', '.join(C.VOLUMES)} (PREREG 2.3)")
    if source == "auto":
        return F3.volume(ctx, tf)
    return _ro(np.array(ctx.volume(tf, "tick"), dtype=np.float64))


def port_outputs(ctx: M.Context, tf: str, key: str = LABELS, volume: str = "auto") -> Dict[str, np.ndarray]:
    """``run_port`` on ``ctx.bars(tf)`` with the market's tick (reading 9) and the volume source (reading 10), cached
    in the context per (timeframe, series, volume). SNP-X's series reads no volume."""
    if tf not in C.TFS:
        raise ValueError(f"{tf}: one of {', '.join(C.TFS)} (PREREG 5.1)")
    if key not in SETTINGS:
        raise ValueError(f"{key!r}: not a series of this script ({', '.join(SETTINGS)})")
    src = "none" if SETTINGS[key].get("volume") == "none" else volume

    def make():
        b = ctx.bars(tf)
        return run_port(b.o, b.h, b.l, b.c, _volume(ctx, tf, src), b.t, tc=b.tc, tf=tf, tick=float(ctx.mk.tick),
                        key=key)
    return ctx.get(MODULE, tf, {"series": key, "volume": src}, make)


def label_events(out: Mapping[str, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
    """(buy, sell): the "Long" and "Short" labels of a port output (reading 2), read-only."""
    s = np.asarray(out["signal"])
    return _ro(s == 1), _ro(s == -1)


def snp_x_events(out: Mapping[str, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
    """(buy, sell) of SNP-X: every cross of the preset's fast EMA over / under its slow one (reading 3), read-only."""
    return _ro(np.asarray(out["bull_cross"], bool)), _ro(np.asarray(out["bear_cross"], bool))


def main_signal(ctx: M.Context, tf: str) -> Tuple[np.ndarray, np.ndarray]:
    """The main rule's events per bar of ``ctx.bars(tf)``, known at each bar's close: SNP's "Long" and "Short" labels
    with 6.4's inputs and 2.3's volume (the combo module's PS rows trade them, 6.10)."""
    return label_events(port_outputs(ctx, tf, LABELS, "auto"))


# ───────────────────────────── SNP-M: the script's plan as an executable plan (6.4) ─────────────────────────────

def step_stops(signal, stop, tp1, tp2, high, low, tick: float) -> Dict[str, np.ndarray]:
    """
    SNP-M's step stops per bar (6.4; reading 5), from the labels (``signal``: +1 / -1 / 0), the plans read at each
    label bar (``stop``, ``tp1``, ``tp2``: the model trade's initial stop and targets) and the chart bars' bid high and
    low, compared in whole ticks of ``tick``. For each label L of side d, over the bars L + 1 .. the next label - 1:

    * at the first bar touching TP1 (high >= TP1 for a long, low <= TP1 for a short): ``tighten_long`` (a long) or
      ``tighten_short`` (a short) = L's plan stop, with ``tighten_be`` True (break-even: the harness takes the tighter
      of the level and the fill);
    * at the first bar touching TP2: the level TP1; on a bar that is the first to touch both, one row: TP1 with
      ``tighten_be``.

    Also the triggers the merge check compares (3.5): ``tp1_long`` / ``tp1_short`` / ``tp2_long`` / ``tp2_short``,
    True at those first-touch bars. Every array has one value per bar, read-only.
    """
    sig = np.asarray(signal)
    n = len(sig)
    stop, tp1, tp2 = (np.asarray(x, np.float64) for x in (stop, tp1, tp2))
    hh = np.asarray(PS.round_to_mintick(np.asarray(high, np.float64), tick), np.float64)
    ll = np.asarray(PS.round_to_mintick(np.asarray(low, np.float64), tick), np.float64)
    if not (stop.shape == tp1.shape == tp2.shape == hh.shape == ll.shape == (n,)):
        raise ValueError("step_stops: one value per bar for the labels, the plans and the bars")
    tl, ts = np.full(n, NAN), np.full(n, NAN)
    be = np.zeros(n, bool)
    trig = {k: np.zeros(n, bool) for k in ("tp1_long", "tp1_short", "tp2_long", "tp2_short")}
    lab = np.flatnonzero(sig != 0)
    ends = np.append(lab[1:], n)
    with np.errstate(invalid="ignore"):
        for L, z in zip(lab.tolist(), ends.tolist()):
            a = L + 1
            if a >= z:
                continue
            d = int(sig[L])
            if d == 1:
                hit1, hit2 = hh[a:z] >= tp1[L], hh[a:z] >= tp2[L]
            else:
                hit1, hit2 = ll[a:z] <= tp1[L], ll[a:z] <= tp2[L]
            i1 = a + int(np.argmax(hit1)) if hit1.any() else -1
            i2 = a + int(np.argmax(hit2)) if hit2.any() else -1
            lev = tl if d == 1 else ts
            side = "long" if d == 1 else "short"
            if i1 >= 0:
                trig[f"tp1_{side}"][i1] = True
                lev[i1] = tp1[L] if i2 == i1 else stop[L]
                be[i1] = True
            if i2 >= 0:
                trig[f"tp2_{side}"][i2] = True
                if i2 != i1:
                    lev[i2] = tp1[L]
    out = {"tighten_long": tl, "tighten_short": ts, "tighten_be": be, **trig}
    return {k: _ro(out[k]) for k in STEP_KEYS}


def plan_of(out: Mapping[str, np.ndarray], high, low, tick: float) -> C.Plan:
    """SNP-M's ``C.Plan`` (XP / SP, 6.4; readings 4 and 5) from a port output and the chart bars' bid high and low:
    at each label bar the stop (the model trade's initial stop) and the target (its TP3), NaN elsewhere; the step stops
    of ``step_stops``."""
    sig = np.asarray(out["signal"])
    lab = sig != 0
    stop = np.where(lab, np.asarray(out["trade_initial_stop"], np.float64), NAN)
    target = np.where(lab, np.asarray(out["trade_tp3"], np.float64), NAN)
    st = step_stops(sig, out["trade_initial_stop"], out["trade_tp1"], out["trade_tp2"], high, low, tick)
    return C.Plan(stop=_ro(stop), target=_ro(target), tighten_long=st["tighten_long"],
                  tighten_short=st["tighten_short"], tighten_be=st["tighten_be"])


def snp_m_plan(ctx: M.Context, tf: str, volume: str = "auto") -> C.Plan:
    """SNP-M's plan on ``ctx.bars(tf)`` (``plan_of`` of the base labels with the volume source), cached."""
    def make():
        b = ctx.bars(tf)
        return plan_of(port_outputs(ctx, tf, LABELS, volume), b.h, b.l, float(ctx.mk.tick))
    return ctx.get(MODULE, tf, {"plan": "SNP-M", "volume": volume}, make)


# ───────────────────────────── the rows' Execs (4.2, 4.5, 6.4) ─────────────────────────────

def rule_exec(ctx: M.Context, variant: M.Variant, out: Mapping[str, np.ndarray],
              plan: Optional[C.Plan] = None) -> C.SignalExec:
    """
    The row's ``C.SignalExec`` from a port output ``out`` on ``ctx.bars(variant.tf)`` (``port_outputs``; a test may
    pass a hand-made one with the keys of ``KEEP``): SNP-X's crosses or the labels as events; SA's ``sa_atr`` = the
    port's ``atr`` (reading 7); SNP-M's ``plan`` = ``plan`` or ``plan_of(out, ...)`` with the market's tick.
    ``C.exec_of`` does the rest (the video's protocol with the row's side, filter, exit and stop).
    """
    v = _row(variant)
    p = v.params
    buy, sell = snp_x_events(out) if p["rule"] == "SNP-X" else label_events(out)
    kw: Dict[str, object] = {}
    if p["stop"] == "SA":
        kw["sa_atr"] = out["atr"]
    if p["exit"] == "XP":
        if plan is None:
            b = ctx.bars(v.tf)
            plan = plan_of(out, b.h, b.l, float(ctx.mk.tick))
        kw["plan"] = plan
    elif plan is not None:
        raise ValueError(f"{v.id}: only SNP-M reads a plan (PREREG 6.4)")
    return C.exec_of(ctx, v, buy, sell, **kw)


def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """The ``C.SignalExec`` of one row of ``variants`` (looked up by its id; the settings are the canonical row's): the
    port on the row's bars with its series' inputs and volume (``port_outputs``), through ``rule_exec``; SNP-M's plan
    is cached (``snp_m_plan``). The Exec's label is the id."""
    v = _row(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    vol = str(p["volume"])
    out = port_outputs(ctx, v.tf, str(p["series"][0]), vol)
    return rule_exec(ctx, v, out, snp_m_plan(ctx, v.tf, vol) if p["exit"] == "XP" else None)


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: what
    ``C.warm_row`` computes (ATR(14), the filter's masks), the port's runs of their series and SNP-M's plans."""
    for variant in variants_:
        v = _row(variant)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        p = v.params
        C.warm_row(ctx, v)
        port_outputs(ctx, v.tf, str(p["series"][0]), str(p["volume"]))
        if p["exit"] == "XP":
            snp_m_plan(ctx, v.tf, str(p["volume"]))


def label_table(ctx: M.Context, tf: str, key: str = LABELS, volume: str = "auto") -> pd.DataFrame:
    """The labels of a series as a table, for reports and checks (no profit or loss): bar, open and close time, side,
    whether it is an "RE" label, its grade (0 A+, 1 A, 2 B, 3 C), and its plan's stop and TP1-TP3."""
    out = port_outputs(ctx, tf, key, volume)
    b = ctx.bars(tf)
    lab = np.flatnonzero(np.asarray(out["signal"]) != 0)
    return pd.DataFrame({"bar": lab, "t": pd.to_datetime(b.t[lab], unit="s", utc=True),
                         "tc": pd.to_datetime(b.tc[lab], unit="s", utc=True),
                         "side": np.asarray(out["signal"])[lab].astype(np.int64),
                         "reentry": np.asarray(out["signal_reentry"])[lab],
                         "grade": np.asarray(out["trade_grade"])[lab].astype(np.int64),
                         "stop": np.asarray(out["trade_initial_stop"])[lab],
                         "tp1": np.asarray(out["trade_tp1"])[lab], "tp2": np.asarray(out["trade_tp2"])[lab],
                         "tp3": np.asarray(out["trade_tp3"])[lab]})


# ───────────────────────────── the rows in words (FINALISTS.md) ─────────────────────────────

def _preset_words(tf: str) -> str:
    p = PS.profile(tf)
    vwap = "the VWAP of the UTC day (of the bar's open time)" if p["vwap_enabled"] else "no VWAP (a daily chart)"
    return (f"the Auto preset on {tf} ({p['preset']}: EMAs {p['fast_len']} / {p['slow_len']} / {p['trend_len']}, RSI "
            f"{p['rsi_len']}, ATR {p['atr_len']}, a minimum score of {p['min_score']} / 10, a stop of "
            f"{p['sl_mult']:g} ATR), {vwap}")


SIGNAL_WORDS: Dict[str, str] = {
    "SNP": "",
    "SNP-M": "",
    "SNP-A": "with the script's grade filter \"A+ Only\" (its own alert grade, which raises the evidence the gate "
             "needs)",
    "SNP-AA": "with the script's grade filter \"A+ and A\" (its own alert grades, which raise the evidence the gate "
              "needs)",
    "SNP-V1": "with evidence model v1 (the presenter's spoken list; a sensitivity)",
    "SNP-2020": "with the script's own entry start date, 2020-01-01 00:00 UTC (a sensitivity)",
    "SNP-NY": "with the VWAP's day starting at 17:00 New York, TradingView's session day for gold (a sensitivity)",
    "SNP-TICK": "on BTC's Exness tick volume in place of Binance BTCUSDT volume (a sensitivity)",
}


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): the script's labels or crosses with this row's inputs, then
    ``C.describe_row``'s side, execution, stop, exit and filter."""
    v = _row(variant)
    p = v.params
    rule = p["rule"]
    vol = ("Exness tick volume" if p["volume"] == "tick" else
           "Binance BTCUSDT spot volume" if v.symbol == C.BTC else "the market's tick volume")
    if rule == "SNP-X":
        pr = PS.profile(v.tf)
        sig = (f"SNP-X, a control: every cross of Precision Sniper 2.3.0's fast EMA({pr['fast_len']}) over or under "
               f"its slow EMA({pr['slow_len']}) of the close (the Auto preset on {v.tf}), with no checklist, gate or "
               "model trade: a cross up is a buy event, a cross down a sell event")
        return C.describe_row(v, sig)
    start = ("the script's 2020-01-01 start date" if rule == "SNP-2020" else
             "entries from the data start (a declared deviation from the script's 2020-01-01, PREREG 1.4 question 8)")
    sig = (f"Precision Sniper 2.3.0's \"Long\" and \"Short\" chart labels, the \"RE\" re-entry labels included (the "
           f"script's full gate and its internal model trade, ported whole), under {_preset_words(v.tf)}, evidence "
           f"model {'v1' if rule == 'SNP-V1' else 'v2'}, volume on ({vol}), the higher-timeframe filter off, grade "
           f"filter {'A+ Only' if rule == 'SNP-A' else 'A+ and A' if rule == 'SNP-AA' else 'All'} with Hide C, "
           "volatility mode Skip Signals (1.3), one re-entry per crossover cycle, the market's tick for the plan's "
           f"rounding, {start}")
    extra = SIGNAL_WORDS.get(rule, "")
    if extra:
        sig += f"; {extra}"
    if rule == "SNP-M":
        sig += ("; traded with the script's own plan (SNP-M): the label's plan stop and its TP3 as absolute levels; "
                "the step stops follow the plan of the most recent label of either side: from the bar after the bar "
                "on which TP1 is first touched (the bid high for a long, the bid low for a short, from the bar after "
                "the label) the stop moves to break-even (the fill), from the bar after TP2 is first touched to TP1")
    if p["stop"] == "SA":
        sig += f"; the script's own ATR is the preset's Wilder ATR({PS.profile(v.tf)['atr_len']})"
    return C.describe_row(v, sig)


# ───────────────────────────── the series of 3.5, registered at import ─────────────────────────────

def label_valid(out: Mapping[str, np.ndarray]) -> np.ndarray:
    """F's flag ``valid`` of a label series (reading 11) from its port output: the port's ``ready`` (L222, the gate's
    warm-up, code 1) and ``date_allowed`` (L306, the series' start date, code 2), a new array."""
    return np.asarray(out["ready"], bool) & np.asarray(out["date_allowed"], bool)


def labels_compute(o, h, l, c, v, t, *, tc, tf, tick, **_) -> Dict[str, np.ndarray]:
    """"PS labels" (3.5): the discrete values the merge check compares on one chart's bars: the labels (``buy``,
    ``sell``) and SNP-M's TP1 / TP2 triggers (``step_stops``). The plan's levels carry a Wilder ATR and are left
    out (3.5 Part 2). ``valid`` is F's flag (reading 11): the port's ``ready`` (L222) and ``date_allowed`` (L306,
    from bar 0 at the data start), which the merge check leaves out."""
    out = run_port(o, h, l, c, v, t, tc=tc, tf=tf, tick=tick, key=LABELS)
    buy, sell = label_events(out)
    st = step_stops(out["signal"], out["trade_initial_stop"], out["trade_tp1"], out["trade_tp2"], h, l, tick)
    return {"buy": np.array(buy), "sell": np.array(sell),
            **{k: np.array(st[k]) for k in ("tp1_long", "tp1_short", "tp2_long", "tp2_short")},
            "valid": label_valid(out)}


def derived_compute(rule: str):
    """The compute of a rule's derived label series (``SERIES[rule]``): its labels, ``buy`` and ``sell``, and F's flag
    ``valid``, the port's ``ready`` and ``date_allowed`` under the series' inputs (reading 11: SNP-2020's start date
    makes its F the first bar opening at or after 2020-01-01 once the port is ready)."""
    key = SERIES[rule]

    def compute(o, h, l, c, v, t, *, tc, tf, tick, **_) -> Dict[str, np.ndarray]:
        out = run_port(o, h, l, c, v, t, tc=tc, tf=tf, tick=tick, key=key)
        buy, sell = label_events(out)
        return {"buy": np.array(buy), "sell": np.array(sell), "valid": label_valid(out)}
    compute.__name__ = f"compute_{rule.replace('-', '_').lower()}"
    return compute


def snp_x_compute(o, h, l, c, v, t, *, tc, tf, tick, **_) -> Dict[str, np.ndarray]:
    """"SNP-X" (3.5): its crosses (``buy``, ``sell``), computed with no volume (reading 3), and F's flag ``valid``
    (reading 11): a cross needs the previous bar, so from bar 1 (the EMAs exist from bar 0, their first-value seed)."""
    buy, sell = snp_x_events(run_port(o, h, l, c, None, t, tc=tc, tf=tf, tick=tick, key=SNP_X))
    return {"buy": np.array(buy), "sell": np.array(sell), "valid": np.arange(len(np.asarray(c))) >= 1}


DERIVED_HOW: Dict[str, str] = {"SNP-A": "the grade filter A+ Only", "SNP-AA": "the grade filter A+ and A",
                               "SNP-V1": "evidence model v1", "SNP-2020": "the script's start date, 2020-01-01",
                               "SNP-NY": "the VWAP day at 17:00 New York"}


def _register() -> None:
    """3.5's series of this script: the computes of "PS labels" and "SNP-X" (registered by the shared layer), and the
    derived series of SNP-A, SNP-AA, SNP-V1, SNP-2020 and SNP-NY ("PS labels"' W, merge flag and zero-volume rule, on
    the timeframes of their rows; reading 11)."""
    C.attach(LABELS, labels_compute)
    C.attach(SNP_X, snp_x_compute)
    base = C.get(LABELS)
    for rule, tfs in _DERIVED_TFS.items():
        C.derive(LABELS, SERIES[rule], derived_compute(rule), tfs=tuple(tfs), w={t: base.w[t] for t in tfs},
                 day_first=tuple(t for t in base.day_first if t in tfs),
                 how=f"{base.how}; {rule}'s labels: {DERIVED_HOW[rule]}")


_register()


# ───────────────────────────── the claims (8.2: 42, 67; 7.12; 8.4) ─────────────────────────────

CLAIM_KEYS = ("claim", "part", "symbol", "window", "rows", "test", "class", "holds", "verdict", "note", "start",
              "end", "information")
CLAIM_WINDOWS = ("cw",)                                     # 8.1: the video's window (after both freezes: "e1")
_E1_NOTE = "information (8.1: the claims on e1)"
EPISODE42 = {"symbol": C.GOLD, "tf": "4H", "side": 1, "month": "2026-10", "weekday": 4,
             "text": "a long of V(PS) whose entry decision falls on a Friday of October 2026 and that ends at its "
                     "stop on the following Monday (8.3)"}
_STOPS = ("stop", "gap stop")


def _span(ev, window: str, symbol: str) -> Tuple[str, str]:
    fn = getattr(ev, "span", None)
    if fn is not None:
        return tuple(fn(window, symbol))
    from . import tradeiq3_market as S
    return S.window_span3(window, symbol)


def _windows(ev) -> Tuple[str, ...]:
    return tuple(getattr(ev, "windows", None) or CLAIM_WINDOWS)


def _symbols(ev) -> List[str]:
    return [s for s in getattr(ev, "symbols", C.SYMBOLS) if s in C.SYMBOLS]


def _claim_row(claim: int, part: str, symbol: str, window: str, rows: str, test: str, cls: str, holds: Optional[bool],
               note: str, start: str, end: str, why: str = "", **figures) -> Dict[str, object]:
    """One claim row (``CLAIM_KEYS``). ``information``: every window but ``cw`` (8.1: "After both freezes the same table
    on e1 is information"; reading C2), and an e1 row's note says so."""
    verdict = ("holds" if holds else "does not hold") if holds is not None else f"cannot be tested here ({why})"
    if window == "e1":
        note = f"{_E1_NOTE}; {note}" if note else _E1_NOTE
    return {"claim": claim, "part": part, "symbol": symbol, "window": window, "rows": rows, "test": test,
            "class": cls, "holds": holds, "verdict": verdict, "note": note, "start": start, "end": end,
            "information": window != "cw", **figures}


def episode42(trades: pd.DataFrame, bars, days) -> Dict[str, object]:
    """
    Claim 42's episode (8.3; reading C1) among V(PS)'s trades on gold (the harness's trades: ``side``, ``bar`` the
    decision bar, ``reason``, ``exit_time``), its 4H ``bars`` and the market's 1D bars ``days``: the longs whose entry
    decision, the decision bar's close (8.3: "'Entry decision' is the signal bar's close"), lies on a Friday of October
    2026 (UTC), in [Friday 00:00, Saturday 00:00) (``candidates``), and whether one of them ends at its stop ("stop" or
    "gap stop") inside the 1D bar of the following Monday (``holds``; ``trade``: the first such trade's position among
    the trades, else None). So the 4H bar opening on Thursday 20:00 (closing Friday 00:00) is a Friday decision, and
    the one opening on Friday 20:00 (closing Saturday 00:00, filled at gold's Sunday reopen) is not.
    """
    out: Dict[str, object] = {"candidates": 0, "holds": False, "trade": None}
    if len(trades) == 0:
        return out
    bt = np.asarray(bars.tc, np.int64)                         # the decision bar's close (8.3), the bar's nominal end
    dt_, dtc = np.asarray(days.t, np.int64), np.asarray(days.tc, np.int64)
    sp = EPISODE42
    for i, (side, bar, why, xt) in enumerate(zip(trades["side"].to_numpy(np.int64),
                                                 trades["bar"].to_numpy(np.int64), trades["reason"].astype(str),
                                                 trades["exit_time"])):
        if side != sp["side"] or not 0 <= bar < len(bt):
            continue
        t_dec = pd.Timestamp(int(bt[bar]), unit="s", tz="UTC")
        if t_dec.strftime("%Y-%m") != sp["month"] or t_dec.dayofweek != sp["weekday"]:
            continue
        out["candidates"] = int(out["candidates"]) + 1
        if why not in _STOPS:
            continue
        monday_close = int((t_dec.normalize() + pd.Timedelta(days=4)).timestamp())       # Tuesday 00:00 UTC
        j = int(np.searchsorted(dtc, monday_close, side="left"))
        x = int(pd.Timestamp(xt).timestamp())
        if j < len(dtc) and dtc[j] == monday_close and dt_[j] <= x < dtc[j] and out["trade"] is None:
            out["holds"], out["trade"] = True, i
    return out


def _holds_month(a, z, month: str) -> bool:
    """Whether [a, z) reaches into the calendar month ``month`` ('YYYY-MM')."""
    m0 = pd.Timestamp(f"{month}-01")
    m1 = m0 + pd.offsets.MonthBegin(1)
    return M.s_of(a) < M.s_of(m1.strftime("%Y-%m-%d")) and M.s_of(z) > M.s_of(m0.strftime("%Y-%m-%d"))


def claim42(ev) -> List[Dict[str, object]]:
    """
    The driver's claim-42 extra (8.2 claim 42, 8.3's episode "42 gold, October 2026"): V(PS) on gold at x1.0 on each
    window of ``ev.windows`` that reaches into October 2026, E: a long decided on a Friday of October 2026 that ends at
    its stop on the following Monday (reading C1). The extra executes V(PS) itself (``build`` and the shim's
    ``run_exec3`` on the window), the same run as the results' row. A window without October 2026 cannot test it;
    ETH's episode cannot be tested here (8.5).
    """
    s = str(EPISODE42["symbol"])
    if s not in _symbols(ev):
        return []
    from . import tradeiq3_market as S
    ctx = ev.context(s)
    v = _canonical(s)[C.video_ids(s, KEY)["V"]]
    out = []
    for w in _windows(ev):
        a, z = _span(ev, w, s)
        if not _holds_month(a, z, str(EPISODE42["month"])):
            out.append(_claim_row(42, "the October 2026 Friday long (8.3)", s, w, v.id, str(EPISODE42["text"]), "E",
                                  None, "", "", "", "the episode lies outside the window"))
            continue
        r = S.run_exec3(ctx.mk, build(v, ctx), a, z, 1.0)
        x = episode42(r.trades, ctx.bars(str(EPISODE42["tf"])), ctx.bars("1D"))
        tr = r.trades
        note = f"{x['candidates']} long(s) decided on a Friday of October 2026"
        if x["trade"] is not None:
            t = tr.iloc[int(x["trade"])]
            note += f"; the episode: out at its stop ({t['reason']}) at {t['exit_time']}"
        out.append(_claim_row(42, "the October 2026 Friday long (8.3)", s, w, v.id, str(EPISODE42["text"]), "E",
                              bool(x["holds"]), note, str(tr.entry_time.min()) if len(tr) else "",
                              str(tr.exit_time.max()) if len(tr) else "", candidates=x["candidates"]))
    return out


def claim67_pairs(symbol: str) -> List[Tuple[str, str]]:
    """Claim 67's PS pairs on a symbol (8.2: 4H, F0, LS and LO; X0 against XT2 and XT3, and against SNP-M): (the X0
    row's id, the other row's id). X0 wins a pair when its R14 per year is strictly higher. Claim 67 is graded on gold
    and BTC (8.2: G, B), so another symbol has no pair ([], as the ST and RMI modules give)."""
    if symbol not in C.SYMBOLS:
        return []
    fam = FAMILY
    out = []
    for side in C.SIDES:
        x0 = C.make_id(symbol, "4H", fam, MAIN, side, "F0", "X0", "S2")
        for x in ("XT2", "XT3"):
            out.append((x0, C.make_id(symbol, "4H", fam, MAIN, side, "F0", x, "S2")))
        out.append((x0, C.make_id(symbol, "4H", fam, "SNP-M", side, "F0", "XP", "SP")))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b in out):
        raise AssertionError("claim 67's PS pairs are rows of the grid")
    return out


def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pairs that only this script has, on a symbol: (the row, the row it is paired with, what is compared):
    SNP-X against SNP with the same tokens (does the checklist help?) and SNP-M against SNP|F0|X0|S2 of the same
    timeframe and side (the exits, C6). Every other pair of 7.12 that holds a PS row swaps one shared token (filter,
    exit, side) and needs no module code."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for tf in C.TFS:
        for side in C.SIDES:
            base = C.make_id(symbol, tf, FAMILY, MAIN, side, "F0", "X0", "S2")
            out.append((C.make_id(symbol, tf, FAMILY, "SNP-X", side, "F0", "X0", "S2"), base,
                        "SNP-X against SNP: does the checklist help?"))
            out.append((C.make_id(symbol, tf, FAMILY, "SNP-M", side, "F0", "XP", "SP"), base,
                        "SNP-M against SNP|F0|X0|S2: the script's own plan against the video's protocol"))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b, _ in out):
        raise AssertionError("7.12's PS pairs are rows of the grid")
    return out


FACTOR_BITS = ("trend side", "trend slope", "structure break", "MACD acceleration", "ADX / DI", "volume spike",
               "VWAP side", "HTF bias")      # evidence v2's factors, bit i of the port's bull_factors (L261-271)


def code_facts() -> List[Dict[str, object]]:
    """8.4's PS statement, settled by the code (version 2.3.0; ``porting/ps.md`` section 1 confirms it): the preset
    on 4H under Auto and its cross, the RSI as a veto on extremes only (the gate's code 6, no factor of evidence v2),
    the MACD factor as its acceleration and the three factors the video does not name. Each row: the statement, what
    the port gives, and whether it holds by the port's profile; the factor bits are checked against the port's
    outputs in the tests (``FACTOR_BITS``)."""
    p4 = PS.profile("4H")
    bits = ", ".join(f"{i} {name}" for i, name in enumerate(FACTOR_BITS))
    return [
        {"statement": "4H under Auto is a 13 / 34 EMA cross (then a checklist)",
         "code": f"preset {p4['preset']}: EMAs {p4['fast_len']} / {p4['slow_len']} / {p4['trend_len']}",
         "holds": (p4["preset"], p4["fast_len"], p4["slow_len"]) == ("Swing", 13, 34)},
        {"statement": "the RSI is only a veto on extremes (the gate's code 6), not a factor of evidence v2",
         "code": f"4H RSI band {p4['rsi_lower']:.2f} / {p4['rsi_upper']:.2f} (non-strict); evidence v2's bits: {bits}",
         "holds": "RSI" not in " ".join(FACTOR_BITS)},
        {"statement": "the MACD factor is its acceleration (the histogram rising for a long), not its side",
         "code": "bit 3: hist(t) - hist(t - 1) on the trade's side (L247)",
         "holds": FACTOR_BITS[3] == "MACD acceleration"},
        {"statement": "three factors the video does not name are added: the trend slope, a structure break, the VWAP",
         "code": "bits 1, 2 and 6 of evidence v2", "holds": tuple(FACTOR_BITS[i] for i in (1, 2, 6)) ==
         ("trend slope", "structure break", "VWAP side")},
    ]
