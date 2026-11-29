"""
AlphaTrend (KivancOzbilgic) as rules (study 4, PREREG 6.8): the at module of the driver (``tradeiq3.py``), with
``variants(symbol)``, ``build(variant, ctx)``, ``describe(variant)``, ``warm(ctx, variants)`` and
``plan_counts(symbol)``, what the combo module reads of AlphaTrend: ``main_signal(ctx, tf)``, ``at_line(ctx, tf)``
(XAT) and ``lines(ctx, tf)``, and 7.12's pair that only this script has: ``pairs(symbol)`` (AT-R against AT).

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_at as A, tradeiq3_rules_common as C
    ctx = S.Context3(S.load3("BTCUSDm"))        # the shim's guarded market (BTC: its Binance klines set, PREREG 2.3)
    vs = A.variants("BTCUSDm")                  # 78 rows on BTC, 76 on gold, none on the claim markets (6.8, 6.11)
    ex = A.build(vs[0], ctx)                    # a tradeiq3_rules_common.SignalExec (a tradeiq2_market Exec)
    res = S.run_variant3(ctx, vs[0], ex, inputs=C.score_inputs(ex))     # the driver scores it (4.1, 4.6)
    buy, sell = A.main_signal(ctx, "4H")        # AT's labels, for the combo module's AT row with HF200 (6.10)
    line = A.at_line(ctx, "4H")                 # the AlphaTrend line, for XAT on SMB's and PS's entries (4.5, 6.10)

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (frozen; read with ``DEVIATIONS.md``): 6.8 (the AT rows,
their tokens, statuses and counts), 6's shared part (the base set, the exit variants, the video's rows, the SA rows,
the ids), 2.3 (volume), 3.5 (the series AT, AT-C and AT-R of the warm-up table, and AT-ALT's derived from AT's row),
4.1-4.5 (execution, the video's protocol X0 with stop S2, costs, R, the exit and stop tokens XT2, XT3, XBE, XTL, XAX
and SA), 5.3-5.5 (the filters and how they apply), 6.10-6.12 (the combinations that read AT, the counts; C5), 7.1-7.2
(family AT, the statuses), 7.12 (the pairs), reading 2 (same-side labels) and reading 20 (AT) of section 10. 8.2 has
no claim whose measurement names AlphaTrend (it is not in the video), so this module has no claim extra. The indicator
is the reconciled port A ``tradeiq3_ind_at`` (equal bit for bit to port B on the study's bars; ``porting/at.md``),
every input the script's default: multiplier 1, common period 14, the MFI switch (6.8). The video's protocol, the
ids, the statuses and the series registry are ``tradeiq3_rules_common`` (C); the filters ``tradeiq3_filters``; the
execution study 2's engine through the shim ``tradeiq3_market``. This module loads nothing and scores nothing.
Nothing is tuned: every number is the plan's, with its section.

The rows (6.8; per symbol: gold 76, BTC 78; the claim markets none, since 6.11 runs ST and the six only)
--------------------------------------------------------------------------------------------------------
============================================== ======= ========== ============ ========== ===== ===== ===========
rows                                           side    TF         filters      exit       stop  count status
============================================== ======= ========== ============ ========== ===== ===== ===========
AT, the base set (C.base_set)                  LS, LO  1H 4H 1D   CF (5.4)     X0         S2    38    eligible
AT, the exits (C.exit_variants; K = E200)      LS, LO  4H         F0, E200     XT2 XT3    S2    16    eligible
                                                                               XBE XTL
AT-C: the Confirmed alarms                     LS, LO  1H 4H 1D   F0           X0         S2    6     eligible
AT-X: AT with XAX (rule AT, exit XAX)          LS, LO  1H 4H 1D   F0           XAX        S2    6     eligible
AT-R: the RSI switch (no volume)               LS, LO  1H 4H 1D   F0           X0         S2    6     eligible
AT with its own SMA(14) ATR stop (C.sa_rows)   LS, LO  4H         F0           X0         SA    2     sensitivity
AT-ALT: a repeated same-side label dropped     LS, LO  4H         F0           X0         S2    2     sensitivity
AT-TICK: BTC on Exness tick volume (BTC only)  LS, LO  4H         F0           X0         S2    2     sensitivity
============================================== ======= ========== ============ ========== ===== ===== ===========

72 eligible on each symbol; 4 sensitivity rows on gold, 6 on BTC (``C.expected_rows('at', symbol)``). The ids are
``symbol|tf|AT|rule|side|filter|exit|stop`` (6): ``XAUUSDm|4H|AT|AT|LS|E200|X0|S2`` is AT's K row (6.8: "K = E200.
This is ours"), ``XAUUSDm|1H|AT|AT|LO|F0|XAX|S2`` an AT-X row, ``BTCUSDm|4H|AT|AT-TICK|LS|F0|X0|S2`` an AT-TICK row.
6.12 expects 2 of the 72 eligible rows not examinable on a required window on each symbol, the two 1D rows with E200
(EMA(200) of 1D needs 461 bars, 3.5): 70 selectable. ``DATA.md``'s counts decide that, not this module.

What a row does (6.8, 4.2, 4.5, 5.5)
------------------------------------
* THE SIGNAL (6.8; spec section 4; reading 20): port A on the bid bars of the row's timeframe from the data start.
  The true range is na on bar 0 and the script's ATR is its SMA(14); up mode while MFI(14) of hlc3 is at least 50 (na
  is down mode); the line is max(low - ATR, p) in up mode and min(high + ATR, p) in down mode, p the previous line or
  0 where that is na; a raw buy is crossover(line, line[2]), a raw sell crossunder(line, line[2]); the BUY and SELL
  labels keep a raw buy at t when the latest raw sell w <= t and the latest earlier raw buy v exist and w >= v + 2
  (the barssince filter's closed form, spec step 9), SELL the mirror. Labels can repeat a side; each label is a signal
  and a same-side label is ignored while a position is open (reading 2). The rules by their rule token:
  - AT (the base set, the exits, AT-X, SA): the BUY / SELL labels, the MFI on the volume of 2.3;
  - AT-C: the Confirmed BUY / SELL alarms (L40-L41 in their closed form, spec step 10: a raw buy on t - 1 confirmed at
    t's close when the latest raw sell up to t came at least three bars after the latest raw buy before t - 1), as
    the entries and as the exits ("as both entries and exits", 6.8), one bar after the labels they mostly are;
  - AT-R: the labels of the script's no-volume switch (RSI(14) of the close in place of the MFI; no volume is read);
  - AT-ALT: AT's labels without the repeated ones ("a repeated same-side label is not a signal", 6.8): a label whose
    side is the side of the label before it (of either side, from the data start) is dropped, so the first label of
    each run of one side is kept (``alternate``). A dropped label neither enters nor exits;
  - AT-TICK (BTC only): AT's labels with the MFI on Exness BTC tick volume.
* VOLUME (2.3): "auto" is gold's tick volume and BTC's Binance BTCUSDT spot volume (an hour without a kline has
  volume 0; only the shim's ``Context3`` serves it, ``tradeiq3_filters.volume``), and on any other market its tick
  volume (a transfer row of 7.10: "A BTC champion that reads Binance volume reads tick volume on a transfer market");
  "tick" is the bars' tick volume (the sum of the M1 tick counts), AT-TICK's source.
* THE PROTOCOL (4.2, ``tradeiq3_rules_common.signal_exec`` through ``exec_of``): a long candidate at every buy event,
  on LS rows a short one at every sell event, decided at the bar's close and filled at the next M1 open; the filter
  allows the side at that close (5.5) or there is no candidate; stop S2 = 2 x ATR(14) of the signal timeframe at the
  decision bar from the fill (a candidate without a positive ATR(14) opens nothing); no target; the opposite event
  exits at the next M1 open whatever the filter says (reading 3) and reverses when its own candidate is allowed; LO
  rows take no short. The exit and stop tokens add (4.5):
  - XT2, XT3: a target at 2 x / 3 x the initial risk from the fill; XBE: the stop to the fill after 1 x the risk in
    favour;
  - XTL: the AlphaTrend line as the trailing stop of both sides (``lines``: the same line for longs and shorts, 4.5's
    "AT the AlphaTrend line AT(b) for both sides"), from the close of bar e + 1 (the harness's ``_rows_after``), a
    level already crossed at the next open a market exit there;
  - XAX (AT-X): also out at the close of the first bar after the decision bar whose close lies below the line (a
    long) or above it (a short), strictly, at the next M1 open (the flags ``C.xax_exits`` gives from ``at_line``; a
    NaN line exits nothing);
  - SA: the stop 2 x the script's own ATR, the SMA(14) of the true range (port A's ``atr``, na on bars 0-13: a
    candidate there opens nothing).

The series of the warm-up rule (3.5), registered at import
----------------------------------------------------------
``tradeiq3_rules_common`` registers 3.5's table; this module attaches the computations of its rows, each on port A,
giving the discrete values a row reads plus the exact levels (Part 2's merge check compares them):

    "AT"      (W 17, merge, the line exact; MFI zero run 14)   C's own compute: BUY, SELL, the line, XAX's flags
    "AT-C"    (W 18, merge; MFI zero run 14)                   attached here: confirmed_buy, confirmed_sell
    "AT-R"    (W 77, merge; no volume)                         attached here: BUY, SELL (the RSI switch)
    "AT-ALT"  (derived from "AT" on 4H: W 17, merge, exact line) registered here: BUY, SELL (alternated) and the line

A row's reads are ``C.reads_of(v)``: ATR(14) of its timeframe, its ``params['series']`` (AT, AT-C, AT-R or AT-ALT;
AT-TICK keeps "AT" with ``params['volume'] = 'tick'``), its filter's series and nothing more (XTL, XAX and SA read the
"AT" series' own line and ATR).

What is known when (no look-ahead)
----------------------------------
Every value of bar t that a row hands the harness is final at t's close: port A's labels, alarms, line and ATR use
bars 0 .. t only (its docstring; the Confirmed alarm of t confirms the raw signal of t - 1 at t's close), AT-ALT's
filter the labels up to t, ATR(14) and the filters bars closed by then (5.2). The harness fills each decision at the
next M1 open and acts on exits and tightenings from bar e + 1. So the rows are causal; the tests check it with
``C.assert_causal`` on synthetic markets and, through the memory lock with ``values=False``, on the real ones.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-----------------------------------------------------------------------------------
1. AT-ALT drops a label whose side is the side of the label before it, the labels counted from the data start, like
   every series (a run B of the merge check starts its own count, and the "AT-ALT" series' merge check compares the
   two). The first label is kept. A dropped label is no event at all: it neither opens nor closes a trade (a label of
   the open trade's side closes nothing under 4.2 anyway). So AT-ALT differs from AT only where the row is flat at a
   repeated label, after a stop or at a window's start (a window starts flat, 4.1): there AT enters and AT-ALT waits
   for the next label of the other side. On LO rows only a repeated BUY can matter.
2. AT-ALT's series is C.derive("AT", "AT-ALT", ...) with AT's table fields (3.5's row "AT: labels, line": W 17, the
   merge check, the line exact, the MFI's zero-volume window 14) on the timeframe of its rows only, 4H (as the PS
   module derives its labels' series); its compute gives the alternated labels and the line.
3. AT-C's series gives the Confirmed alarms only and AT-R's the RSI switch's labels only (their rows read no line:
   F0, X0, S2), as C registered them (no exact level). AT-R reads no volume.
4. XTL hands the harness the line as both ``tighten_long`` and ``tighten_short`` (4.5: "AT the AlphaTrend line AT(b)
   for both sides"); a NaN line (bars 0-13) adds no level. XAX passes ``at_line`` and lets ``signal_exec`` compute
   the strict flags, which equal the "AT" series' xax_long / xax_short. SA passes port A's ``atr``; 2 x is the
   protocol's.
5. The volume: "auto" through ``tradeiq3_filters.volume`` (the function ``C.series_values`` reads), so a BTC row's
   MFI reads the Binance volume only through the shim's ``Context3`` and a study 2 Context is refused; "tick" is a
   read-only float copy of the bars' tick volume.
6. ``main_signal``, ``at_line`` and ``lines`` give AT's default computation (the MFI switch, "auto" volume) on the
   timeframe asked: the combo module's AT row with HF200 trades ``main_signal``, and XAT on SMB's and PS's entries
   reads ``at_line`` of the same timeframe (on BTC the Binance-volume line).
7. ``build`` builds only the rows of ``variants`` (looked up by id, the canonical row's settings used, as study 2's
   modules did) and their transfer copies (7.10: ``C.transfer_variant`` of a gold or BTC row, found by its
   ``from_id``); anything else raises.
8. No claim extra: no measurement of 8.2 names AlphaTrend's port or rows. Claim 66 reads "the base set's 4H STH rows"
   with the AG rows as its two-trend-line set; if the driver reads that literally for every script, AT's 4H STH rows
   join it, and the claim reads only their PF from the results, which needs nothing of this module.
9. XAX is 4.5's level test (the close strictly below the line for a long, above it for a short, at the close of a
   bar from e + 1), not the script's "Price Cross Alert" (L45's ``ta.cross``) that ``porting/at.md`` names for the
   AT-X exit. The two give the same exit whenever the decision bar's close lies on the trade's side of the line: at a
   BUY label the line has just risen to low - ATR (or, one bar after such a rise, kept it), so only a gap of more
   than 2 ATR followed by a fall of more than an ATR below the previous low can put the close on the other side
   (and a SELL label the mirror). Where they could differ the plan's text governs (5.6).
10. 7.12's pairs that only this script has (``pairs``): "the controls against their script's main rule with the same
    tokens: ... AT-R against AT ... (does volume help?)", which 6.10's C5 repeats ("RMI-R, AT-R and VS-H against their
    volume versions"): each AT-R row (1H, 4H, 1D; LS, LO; F0, X0, S2) against the AT row of the same timeframe, side
    and tokens, 6 pairs on gold and on BTC, none elsewhere (6.11: AT has no row there). 7.12 names no other AT rule
    among its controls (AT-C, AT-X, AT-ALT and AT-TICK are not paired by rule); every other pair of 7.12 that holds an
    AT row swaps one shared token (the filter, the exit, the side) and needs no module code. As every pair, it is
    information: no comparison feeds a selection (7.12).
"""

from __future__ import annotations

from typing import Dict, List, Mapping, Sequence, Tuple

import numpy as np

from . import tradeiq2_market as M
from . import tradeiq3_filters as F3
from . import tradeiq3_ind_at as AT
from . import tradeiq3_rules_common as C

__all__ = ["MODULE", "KEY", "FAMILY", "TFS", "SIDES", "VOLUMES", "SWITCHES", "RULES", "ALT_SERIES", "SIGNAL_KEYS",
           "variants", "build", "describe", "warm", "plan_counts", "row_of", "events_of", "signal_words",
           "main_signal", "at_line", "lines", "at_of", "port_params", "volume_of", "alternate", "alt_labels",
           "pairs"]

MODULE = "tradeiq3_rules_at"                 # the Context cache's module key
KEY = "at"                                   # 1.1's module key
FAMILY = C.FAMILY_OF[KEY]                    # 7.1: AT
TFS = C.TFS                                  # 5.1: 1H, 4H, 1D
SIDES = C.SIDES                              # LS, LO
VOLUMES = C.VOLUMES                          # 2.3: "auto" (gold tick, BTC Binance), "tick" (AT-TICK)
SWITCHES = ("mfi", "rsi")                    # L11's switch: the MFI (the default) or the RSI (AT-R)
RULES = C.RULES[KEY]                         # 6.8: AT, AT-C, AT-R, AT-ALT, AT-TICK
ALT_SERIES = "AT-ALT"                        # 3.5: AT-ALT's labels, derived from the row "AT: labels, line"
EXTRA_TFS = ("4H",)                          # 6.8: AT-ALT and AT-TICK run on 4H only
# per rule: the port output's keys of its buy and sell events (6.8) and the switch it runs
SIGNAL_KEYS: Dict[str, Tuple[str, str]] = {"AT": ("BUY", "SELL"), "AT-TICK": ("BUY", "SELL"),
                                           "AT-C": ("confirmed_buy", "confirmed_sell"), "AT-R": ("BUY", "SELL"),
                                           "AT-ALT": ("BUY", "SELL")}
SWITCH_OF: Dict[str, str] = {"AT": "mfi", "AT-TICK": "mfi", "AT-C": "mfi", "AT-R": "rsi", "AT-ALT": "mfi"}


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _check_source(volume: str = "auto", switch: str = "mfi") -> None:
    if volume not in VOLUMES:
        raise ValueError(f"volume {volume!r}: one of {', '.join(VOLUMES)} (PREREG 2.3)")
    if switch not in SWITCHES:
        raise ValueError(f"switch {switch!r}: one of {', '.join(SWITCHES)} (the script's L11)")


def _check(tf: str, volume: str = "auto", switch: str = "mfi") -> None:
    if tf not in TFS:
        raise ValueError(f"{tf}: AlphaTrend's rows run on {', '.join(TFS)} (PREREG 5.1)")
    _check_source(volume, switch)


# ───────────────────────────── the indicator, cached in the Context ─────────────────────────────

def port_params(volume: str = "auto", switch: str = "mfi") -> Dict[str, str]:
    """The cache key of port A's output in the Context (with ``MODULE`` and the timeframe): the switch and, for the MFI
    switch, the volume source (the RSI switch reads none, so its key has no source)."""
    _check_source(volume, switch)
    return {"series": "AT", "switch": switch, "volume": volume if switch == "mfi" else ""}


def volume_of(ctx: M.Context, tf: str, volume: str = "auto") -> np.ndarray:
    """The volume the MFI reads on ``ctx.bars(tf)``, read-only (2.3): "auto" through ``tradeiq3_filters.volume``
    (gold's and every other market's tick volume, BTC's Binance BTCUSDT volume served only by the shim's ``Context3``,
    which refuses any other path to the klines); "tick" a float copy of the bars' tick volume."""
    _check(tf, volume)
    if volume == "auto":
        return F3.volume(ctx, tf)
    return ctx.get(MODULE, tf, {"series": "tick volume"},
                   lambda: _ro(np.array(ctx.volume(tf, "tick"), dtype=np.float64)))


def at_of(ctx: M.Context, tf: str, volume: str = "auto", switch: str = "mfi") -> Mapping[str, np.ndarray]:
    """
    Port A (``tradeiq3_ind_at.at``) on the bid bars ``ctx.bars(tf)`` with the script's defaults (multiplier 1, common
    period 14), every key of ``tradeiq3_ind_at.KEYS`` read-only, cached under (MODULE, tf, ``port_params``): the MFI
    switch on ``volume_of(ctx, tf, volume)``, or the RSI switch (``switch='rsi'``, AT-R: ``novolumedata=True``, no
    volume read). Every value of bar t is known at its close (the port's docstring).
    """
    _check(tf, volume, switch)

    def make():
        b = ctx.bars(tf)
        if switch == "rsi":
            out = AT.at(b.o, b.h, b.l, b.c, novolumedata=True)
        else:
            out = AT.at(b.o, b.h, b.l, b.c, volume_of(ctx, tf, volume))
        if tuple(out) != AT.KEYS or any(len(x) != len(b) for x in out.values()):
            raise AssertionError("AlphaTrend port A's contract changed (tradeiq3_ind_at.KEYS)")
        return {k: _ro(x) for k, x in out.items()}
    return ctx.get(MODULE, tf, port_params(volume, switch), make)


def alternate(buy, sell) -> Tuple[np.ndarray, np.ndarray]:
    """
    AT-ALT's events (6.8: "a repeated same-side label is not a signal"): of the labels ``buy`` / ``sell`` (bool per bar,
    never both on one bar), those whose side differs from the side of the label before them, the first label kept.
    So the first label of each run of one side remains. Bar t reads the labels up to t only. Read-only bool arrays.
    """
    b, s = np.asarray(buy, bool), np.asarray(sell, bool)
    if b.ndim != 1 or b.shape != s.shape:
        raise ValueError("buy and sell: two 1-D series of one length")
    if (b & s).any():
        raise ValueError(f"bar {int(np.flatnonzero(b & s)[0])}: a BUY and a SELL label on one bar")
    lab = np.flatnonzero(b | s)
    side = np.where(b[lab], 1, -1)
    keep = np.ones(len(lab), bool)
    keep[1:] = side[1:] != side[:-1]
    kb, ks = np.zeros(len(b), bool), np.zeros(len(s), bool)
    kb[lab[keep & (side == 1)]] = True
    ks[lab[keep & (side == -1)]] = True
    return _ro(kb), _ro(ks)


def alt_labels(ctx: M.Context, tf: str, volume: str = "auto") -> Tuple[np.ndarray, np.ndarray]:
    """AT-ALT's buy and sell events on ``ctx.bars(tf)``: ``alternate`` of AT's labels (``at_of`` with the MFI switch on
    ``volume``), read-only, cached."""
    _check(tf, volume)
    o = at_of(ctx, tf, volume)
    return ctx.get(MODULE, tf, {"series": ALT_SERIES, "volume": volume}, lambda: alternate(o["BUY"], o["SELL"]))


def main_signal(ctx: M.Context, tf: str, volume: str = "auto") -> Tuple[np.ndarray, np.ndarray]:
    """AT's main rule events (6: the main signal): the BUY and SELL labels per bar of ``ctx.bars(tf)``, known at each
    bar's close, with the MFI switch on 2.3's volume ("auto"). The combo module's AT row with HF200 trades these."""
    o = at_of(ctx, tf, volume)
    return o["BUY"], o["SELL"]


def at_line(ctx: M.Context, tf: str, volume: str = "auto") -> np.ndarray:
    """The AlphaTrend line per bar of ``ctx.bars(tf)`` (NaN on bars 0-13, possibly 0.0 from bar 14 while the start is
    in down mode), the MFI switch on 2.3's volume: XAT's trail on SMB's and PS's entries (4.5, 6.10) and XAX's line."""
    return at_of(ctx, tf, volume)["at"]


def lines(ctx: M.Context, tf: str, volume: str = "auto") -> Tuple[np.ndarray, np.ndarray]:
    """XTL's levels (4.5): (the line for longs, the line for shorts), the same AlphaTrend line for both sides."""
    line = at_line(ctx, tf, volume)
    return line, line


# ───────────────────────────── the series of the warm-up rule (3.5) ─────────────────────────────

def _c_at_c(o, h, l, c, v, t, **_):
    out = AT.at(o, h, l, c, v)
    return {"confirmed_buy": out["confirmed_buy"], "confirmed_sell": out["confirmed_sell"]}


def _c_at_r(o, h, l, c, v, t, **_):
    out = AT.at(o, h, l, c, novolumedata=True)
    return {"BUY": out["BUY"], "SELL": out["SELL"]}


def _c_at_alt(o, h, l, c, v, t, **_):
    out = AT.at(o, h, l, c, v)
    kb, ks = alternate(out["BUY"], out["SELL"])
    return {"BUY": np.array(kb), "SELL": np.array(ks), "at": out["at"]}


def _register() -> None:
    """3.5's series of this script: the computes of "AT-C" and "AT-R" (registered by the shared layer; "AT"'s is the
    shared layer's own), and AT-ALT's series derived from the row "AT: labels, line" (its W, merge flag, exact line and
    zero-volume rule) on the timeframe of its rows, 4H (reading 11 of ``tradeiq3_rules_common``)."""
    C.attach("AT-C", _c_at_c)
    C.attach("AT-R", _c_at_r)
    base = C.get("AT")
    C.derive("AT", ALT_SERIES, _c_at_alt, tfs=EXTRA_TFS, w={t: base.w[t] for t in EXTRA_TFS},
             how=f"{base.how}; AT-ALT's labels: a repeated same-side label dropped")


_register()


# ───────────────────────────── the rows (6.8) ─────────────────────────────

def variants(symbol: str) -> List[M.Variant]:
    """
    EXACTLY the rows of PREREG 6.8 for ``symbol`` (the module docstring's table): on gold and BTC the rows every script
    shares (``C.shared_rows``: the base set, the exit variants with XTL, the SA rows) and then AT-C, AT-X, AT-R, AT-ALT
    and, on BTC, AT-TICK; none on the claim markets (6.11 runs ST and the six) nor on a transfer market (7.10 moves
    the frozen champions there with ``C.transfer_variant``). Raises for a symbol that is not the study's.
    """
    out = C.shared_rows(symbol, KEY)
    if symbol not in C.SYMBOLS:
        return out
    out += [C.variant(symbol, tf, KEY, "AT-C", side) for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, "AT", side, "F0", "XAX", "S2") for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, "AT-R", side) for tf in TFS for side in SIDES]
    out += [C.variant(symbol, tf, KEY, "AT-ALT", side, status="sensitivity", series=(ALT_SERIES,))
            for tf in EXTRA_TFS for side in SIDES]
    if symbol == C.BTC:
        out += [C.variant(symbol, tf, KEY, "AT-TICK", side, status="sensitivity", volume="tick")
                for tf in EXTRA_TFS for side in SIDES]
    return out


_CANON: Dict[str, Dict[str, M.Variant]] = {}


def _canonical(symbol: str) -> Dict[str, M.Variant]:
    if symbol not in _CANON:
        _CANON[symbol] = {v.id: v for v in variants(symbol)}
    return _CANON[symbol]


def row_of(variant: M.Variant) -> M.Variant:
    """
    The canonical row of ``variant``: the row of ``variants(symbol)`` with its id (its settings, not the caller's), or
    for a transfer row (7.10) ``C.transfer_variant`` of the gold or BTC row its ``params['from_id']`` names. Raises
    ValueError for anything that is not a row of PREREG 6.8.
    """
    if not isinstance(variant, M.Variant):
        raise TypeError("a tradeiq2_market.Variant (tradeiq3_rules_at.variants)")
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
            raise ValueError(f"{variant.id}: not a transfer copy of a row of PREREG 6.8 (from_id {src!r})")
        return tv
    v = _canonical(variant.symbol).get(variant.id) if variant.symbol in C.GRID_SYMBOLS else None
    if v is None or (v.tf, v.family) != (variant.tf, variant.family):
        raise ValueError(f"{variant.id}: not a row of PREREG 6.8 (tradeiq3_rules_at.variants)")
    return v


def events_of(ctx: M.Context, variant: M.Variant) -> Tuple[Mapping[str, np.ndarray], np.ndarray, np.ndarray]:
    """(port A's output, buy, sell) of a row on ``ctx.bars(v.tf)``: AT and AT-TICK the labels on the row's volume, AT-C
    the Confirmed alarms, AT-R the RSI switch's labels, AT-ALT the alternated labels (6.8)."""
    v = row_of(variant)
    p = v.params
    rule, vol = p["rule"], p["volume"]
    o = at_of(ctx, v.tf, vol, SWITCH_OF[rule])
    if rule == "AT-ALT":
        buy, sell = alt_labels(ctx, v.tf, vol)
    else:
        kb, ks = SIGNAL_KEYS[rule]
        buy, sell = o[kb], o[ks]
    return o, buy, sell


def build(variant: M.Variant, ctx: M.Context) -> C.SignalExec:
    """
    The Exec of one row of ``variants`` (or its transfer copy): its events (``events_of``) under the video's protocol
    with the row's side, filter, exit and stop (``C.exec_of``), handing the exit and stop tokens exactly what they
    read (4.5): XTL the line for both sides (``lines``), XAX the line (``at_line``), SA the script's ATR (port A's
    ``atr``, the SMA(14) of the true range). The Exec's label is the row's id.
    """
    v = row_of(variant)
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    o, buy, sell = events_of(ctx, v)
    kw: Dict[str, object] = {}
    if p["exit"] == "XTL":
        kw["lines"] = (o["at"], o["at"])
    elif p["exit"] == "XAX":
        kw["at_line"] = o["at"]
    if p["stop"] == "SA":
        kw["sa_atr"] = o["atr"]
    return C.exec_of(ctx, v, buy, sell, **kw)


# ───────────────────────────── words, warm-up, counts ─────────────────────────────

def _volume_words(symbol: str, volume: str) -> str:
    if volume == "tick":
        return ("Exness BTC tick volume, a sensitivity (PREREG 2.3)" if symbol == C.BTC
                else "the market's tick volume")
    if symbol == C.BTC:
        return "Binance BTCUSDT spot volume (PREREG 2.3)"
    return "gold's tick volume" if symbol == C.GOLD else "the market's tick volume"


def signal_words(variant: M.Variant) -> str:
    """The row's events in words (the signal part of ``describe``)."""
    v = row_of(variant)
    p = v.params
    rule = p["rule"]
    line = ("the AlphaTrend line (KivancOzbilgic; multiplier 1, common period 14) is max(low - ATR, its previous "
            "value) in up mode and min(high + ATR, its previous value) in down mode, the ATR the 14-bar simple average "
            "of the true range")
    if rule == "AT-R":
        mode = "up mode while RSI(14) of the close is at least 50 (the script's no-volume switch; no volume is read)"
    else:
        mode = ("up mode while the 14-bar money flow index of hlc3 is at least 50, on "
                f"{_volume_words(v.symbol, p['volume'])}")
    labels = ("a raw buy (sell) is the line crossing over (under) its value two bars back, and a BUY (SELL) label is a "
              "raw buy (sell) whose latest raw sell (buy) came at least two bars after the raw buy (sell) before it "
              "(the script's barssince filter)")
    if rule == "AT-C":
        what = ("AlphaTrend's Confirmed BUY and SELL alarms, as the entries and as the exits: a raw buy (sell) of the "
                "bar before, confirmed at this bar's close when the latest raw sell (buy) up to this bar came at least "
                "three bars after the latest raw buy (sell) before it (the script's alarm in its closed form)")
    elif rule == "AT-ALT":
        what = ("AlphaTrend's BUY and SELL labels without the repeated ones: a label of the same side as the label "
                "before it is not a signal (it neither opens nor closes a trade)")
    else:
        what = "AlphaTrend's BUY and SELL labels, each a signal; labels can repeat a side"
    return f"{what} ({line}; {mode}; {labels})"


def describe(variant: M.Variant) -> str:
    """The row in words (FINALISTS.md): ``C.describe_row`` with the row's events in words."""
    v = row_of(variant)
    return C.describe_row(v, signal_words(v))


def warm(ctx: M.Context, variants_: Sequence[M.Variant]) -> None:
    """Compute in the parent, before the driver forks its workers, every array the given rows read: port A's output on
    each row's timeframe, switch and volume, AT-ALT's labels, and what ``signal_exec`` reads (``C.warm_row``: ATR(14),
    the filter)."""
    for v in variants_:
        v = row_of(v)
        if v.symbol != ctx.symbol:
            raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
        events_of(ctx, v)
        C.warm_row(ctx, v)


def plan_counts(symbol: str) -> Dict[Tuple[str, str], int]:
    """The rows ``variants(symbol)`` gives per (family, status), for the grid's check (6.12): gold {(AT, eligible): 72,
    (AT, sensitivity): 4}, BTC the same with 6 sensitivity rows, a claim market none."""
    return C.plan_counts(variants(symbol))


# ───────────────────────────── 7.12's pairs ─────────────────────────────

def pairs(symbol: str) -> List[Tuple[str, str, str]]:
    """7.12's pairs that only this script has, on gold or BTC (reading 10): (the row, the row it is paired with, what is
    compared): AT-R against AT with the same tokens (timeframe, side, F0, X0, S2): does volume help? (the RSI switch in
    place of the MFI; C5). Every other pair of 7.12 that holds an AT row swaps one shared token (the filter, the exit,
    the side) and needs no module code. None on another market (6.11: AT has no row there)."""
    if symbol not in C.SYMBOLS:
        return []
    out = []
    for tf in TFS:
        for side in SIDES:
            out.append((C.make_id(symbol, tf, FAMILY, "AT-R", side, "F0", "X0", "S2"),
                        C.make_id(symbol, tf, FAMILY, "AT", side, "F0", "X0", "S2"),
                        "AT-R against AT: does volume help? (the RSI switch in place of the MFI; C5)"))
    ids = set(_canonical(symbol))
    if not all(a in ids and b in ids for a, b, _ in out):
        raise AssertionError("7.12's AT pairs are rows of the grid")
    return out
