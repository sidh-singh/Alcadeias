"""
The oracle of ``backtesting/research/tradeiq3_ind_pmax.py``: PORT B of "Profit Maximizer" (PMax; KivancOzbilgic,
Pine v4), script #3 of TradeIQ study 4 (video 3, the Supertrend family). The specification is
``backtest_results/tradeiq_supertrend/survey/spec_pmax.md``; the plan is ``backtest_results/tradeiq_supertrend/
PREREG.md`` (section 6.5 and reading 21).

What this is
------------
A literal, bar-by-bar transcription of the script's logic in plain Python (the standard library and ``math``; numpy
only to take the inputs and to return the outputs), written to be obviously correct rather than fast. It was written
from the script and the specification only, without seeing port A's code. Line numbers ``L..`` are those of the
plain-text copy ``textutil -convert txt -stdout "Profit Maximizer Strategy.rtf"`` of the owner's folder (content on
L1-L105; sha256 of the RTF 34460a3e...3c13, of the text 5ef56134...c9be; third-party code, MPL-2.0: it is cited,
never copied). Despite the file name the script is a ``study`` (an indicator): no orders, no strategy properties.
The lines that compute are L19-L84 and the signals L87-L99; L8-L14 are the inputs that feed them; L15-L18 (display
switches), L85-L86 (plots), L94, L96, L98, L100 (label placement) and L101-L105 (fills) draw only.

How the transcription works. Pine runs the script once per bar, oldest bar first. The script declares no ``var``:
the declarations of VAR and WWMA as 0.0 (L27, L30) and of dir as 1 (L81) run anew on every bar, and state crosses
bars only through ``x[1]``, the value ``x`` ENDED the previous bar with, after every ``:=`` of that bar. Here each
such history is one Python variable, set at the end of the bar (``long_stop_1`` holds the previous bar's longStop,
``dir_1`` its dir, ``mavg_1`` its MAvg, and so on). The Pine call sites that keep state are objects, called once per
EXECUTION of that call site, where the script executes it:

* ``Sma`` for L19's SMA of the variable ``tr`` over Periods bars, at the top level, so on every bar.
* ``Atr`` for L20's call of the built-in ATR over Periods bars, in the true branch of a ternary whose test is the
  input ``changeATR``: an input is constant, so the call runs on every bar (``change_atr`` true, the default) or on
  none (false: the script's ``atr`` is then ``atr2`` and nothing reads the call). Inside it, ``Rma`` and the ``Sma``
  of ``Rma``'s na branch, which runs only on the executions where the RMA's previous value is na: exactly the values
  its seed needs.
* ``MovingAverage`` for ``getMA`` (L39-L74, called once, at L74). Its built-ins (``sma`` L42, ``ema`` L46, ``wma``
  L50, the two ``sma`` of L54) sit inside one block per value of ``mav``. ``mav`` is an input, so the chosen block
  runs on every bar and the others never: each call keeps consistent memory (the spec's trap 12). The global lines
  L21-L38 (VAR, WWMA, ZLEMA, TSF and their ``sum``, ``ema`` and ``linreg`` call sites) run on every bar in Pine
  whatever ``mav`` is, but nothing reads them except ``getMA``; so only the chosen type's lines are computed here,
  which changes no output.
* ``Bands`` for L75-L84 (the bands, the direction, the line) and the crosses of L87-L99, which read the previous bar's
  values of their arguments (``crossover``, ``crossunder`` and ``cross`` keep a one-bar memory).

The arithmetic of each built-in follows TradingView's published reference code (``pine_sma``, ``pine_ema``,
``pine_rma``, ``pine_atr``, ``pine_wma``) in its order of operations, in IEEE double: Python floats, every operation
rounded once, no fused multiply-add. ``sum`` and ``linreg`` have no published reference code; the orders used are
stated at ``Sum`` and ``Linreg`` (study 1's ``tradeiq_ind.math_sum`` adds in the same order as ``Sum``). The script's
own expressions are evaluated in its left-to-right order: L75 / L78's normalised offset is the product of the
multiplier and the ATR, then divided by the close; L28's first term multiplies valpha by |vCMO| first, then by src.

Pine value rules used throughout (the spec's section 2): na is NaN, and ``None`` for the previous dir before bar 0;
arithmetic with na gives na; v4's ``max`` / ``min`` with an na argument give na (``pine_max``, ``pine_min``), else one
of the two operands exactly: the greater (smaller), and of two zeros +0.0 (-0.0) whatever the order, IEEE 754-2019
``maximum`` / ``minimum`` as JavaScript's and Java's ``Math.max`` / ``Math.min``; a comparison with na is false, so a
ternary on such a test takes its else branch (Python's float comparisons with NaN are false as well); ``nz(x, y)`` is
y when x is na; ``nz(x)`` is 0 when x is na.

The contract (identical in both ports, compared key by key)
-----------------------------------------------------------
``pmax(o, h, l, c, v=None, *, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True,
normalize=False, **readings)`` returns a dict with exactly the keys ``KEYS``, in that order, each an array of len(c)
values, one per bar, bar 0 = the first bar given, each the value at that bar's close. The names, order and dtypes of
``KEYS`` were aligned with the contract in port A's module docstring (its code was not read):

===============  =======  ==============================================================================================
key              dtype    value at bar t (the script's names; first value with the defaults, bars counted from 0)
===============  =======  ==============================================================================================
atr2             float64  the script's ``atr2`` (L19): the SMA over 10 bars of v4's variable ``tr``, which is
                          ``tr(false)``, na on bar 0. Computed on every bar, whatever ``change_atr``. NaN before bar 10
atr              float64  the script's ``atr`` (L20), the ATR the bands use. With ``change_atr`` true: ``atr(10)``,
                          Wilder's RMA of the true range ``tr(true)`` (high - low on bar 0) seeded with the SMA of its
                          first 10 values; NaN before bar 9. With ``change_atr`` false it is ``atr2`` (NaN before 10)
mavg             float64  ``MAvg`` (L74), the script's getMA of src over length bars: at the defaults the EMA(10) of
                          hl2, alpha = 2 / 11, seeded with its first value, so a value from bar 0
long_stop        float64  ``longStop`` after L77's ratchet: L75's raw band MAvg - (M * atr), M the multiplier (with
                          ``normalize``: MAvg - (M * atr) / close), replaced by max(raw, long_stop_prev) when MAvg >
                          long_stop_prev (strict; the CURRENT average). NaN before bar 9
short_stop       float64  ``shortStop`` after L80's ratchet: the mirror (MAvg + ..., min, MAvg < short_stop_prev). NaN
                          before bar 9
long_stop_prev   float64  ``longStopPrev`` (L76): the previous bar's longStop, the lower band that bar ENDED with, or
                          this bar's raw band when that is na (the first band bar). An average below it turns an up
                          direction down (L83). NaN before bar 9; from bar 10 on known at the close of bar t - 1
short_stop_prev  float64  ``shortStopPrev`` (L79): the mirror; an average above it turns a down direction up
dir              int8     ``dir`` after L83: +1 = up (the line under the average), -1 = down. +1 from bar 0 (L81-L82);
                          never na. It cannot change before bar 10 (on the first band bar the tests compare the average
                          with its own raw bands)
pmax             float64  ``PMax`` (L84), the plotted line (L86): ``long_stop`` where ``dir`` is +1, else
                          ``short_stop``. NaN before bar 9
buy              bool     ``buySignalk`` (L93), MAvg crossing over PMax: MAvg > PMax on this bar and MAvg <= PMax on
                          the bar before, false if any of the four is na. The "Buy" label (L94) and the alert on that
                          crossover (L88). False before bar 10
sell             bool     ``sellSignallk`` (L95), MAvg crossing under PMax: the mirror. The "Sell" label (L96) and the
                          alert on that crossunder (L89)
cross            bool     the alert on either cross of MAvg and PMax (L87): a crossover or a crossunder of the two (the
                          spec's section 2), i.e. ``buy or sell``
buy_price        bool     ``buySignalc`` (L97), src crossing over PMax, with src = hl2 (not the close): the hidden
                          price "Buy" (L98; off by default, L17) and the alert on that price crossover (L91)
sell_price       bool     ``sellSignallc`` (L99), src crossing under PMax (L100, L92)
cross_price      bool     the alert on either cross of src and PMax (L90): ``buy_price or sell_price``
flip             int8     not a script variable: +1 where ``dir`` turns from -1 to +1, -1 where it turns from +1 to -1,
                          else 0 (0 on bar 0, where the previous dir is na). The signal the spec recommends (trap 5);
                          equal to the labels wherever invariant I1 holds (``buy == (flip == 1)``,
                          ``sell == (flip == -1)``)
===============  =======  ==============================================================================================

In general: ``atr`` from bar P - 1 (``change_atr`` true; from bar P under ``atr_tr="var"``) or P (false; P - 1 under
``sma_tr="true"``), where P = ``periods``, and ``atr2`` from bar P (P - 1 under ``sma_tr="true"``); ``mavg`` from bar
0 (EMA with the first-value seed, VAR, WWMA), length - 1 (SMA, WMA, TMA, TSF, the EMA under ``ema_seed="sma"``; TMA
under ``int_div`` with an odd length: length - 2), floor(length / 2) (ZLEMA; plus length - 1 under the SMA seed); the
four bands and ``pmax`` from F, the later of the ATR's and the average's first bars; the events from F + 1 at the
earliest (with a positive multiplier). The bands are computed on every bar whatever the direction, and nothing resets
at a flip: a flip only switches which band is the line.

The inputs are the chart's bars, oldest first, the bid OHLC. ``o`` is read only by the sources "open" and "ohlc4";
``v`` (volume) is accepted so that every port of the study shares one signature, and never read (the script reads no
volume). Prices must be finite (Pine's handling of an na bar is not ported); with ``normalize`` every close must be
non-zero (what Pine gives for x / 0 is not ported). Finite prices whose source, true range or ZLEMA input overflows a
double (magnitudes beyond about 9e307) are refused too (``_refuse_overflow``), as port A refuses them. The script's
inputs (L8-L14): ``src`` (L8, one of ``SOURCES``; "hl2" = (high + low) / 2), ``periods`` (L9, an integer >= 1),
``multiplier`` (L10, any finite number), ``mav`` (L11, one of ``MA_TYPES``), ``length`` (L12, an integer >= 1; TSF
needs 2, see ``Linreg``), ``change_atr`` (L13, a bool: true = the RMA ATR, false = the SMA of L19; the label reads
the other way round), ``normalize`` (L14, a bool). The display inputs (L15-L18) and ``study()``'s ``format`` /
``precision`` (L7) are not accepted; the empty ``resolution`` (L7) is the chart's own timeframe: the bars given.

What is known when (no look-ahead)
----------------------------------
Every value at bar t is computed from bars 0 .. t only, so it is known at bar t's close and never changes afterwards:
no ``security`` call (``resolution`` is empty), no ``lookahead``, no pivots, no offsets, no ``barstate``, no ``var`` /
``varip``. The inputs of bar t's values are hl2(t) and the earlier hl2 values inside the average, close(t - 1) inside
the true range, and the previous bar's bands and direction. On TradingView's live bar the script runs on every tick
and a label can appear and vanish before the close; on closed bars, all this study uses, it is final. The levels the
average of bar t + 1 is tested against (``long_stop_prev`` / ``short_stop_prev`` of bar t + 1) are ``long_stop`` /
``short_stop`` of bar t once bar t has a band: known one bar ahead (PREREG's XTL reads them). ``tests/
test_tradeiq3_ind_pmax_b.py`` checks the absence of look-ahead by truncation.

The bar loop, in the script's order (the default readings)
----------------------------------------------------------
1. L8: s(t) = (H(t) + L(t)) / 2 with the default source.
2. L19: atr2(t) = the reference SMA of v4's variable ``tr`` = ``tr(false)``: TR(t) = max(max(H - L, |H - C(t-1)|),
   |L - C(t-1)|), na on bar 0 (C(-1) is na, and v4's max of na is na). The SMA adds TR(t - i) / P for i = 0 (this
   bar) .. P - 1, so its first full window is bars 1 .. P.
3. L20: atr(t) = the ATR call when ``change_atr``, else atr2(t). The call's true range is ``tr(true)``: H(0) - L(0) on
   bar 0 (high[1] is na there), the formula of step 2 afterwards; its RMA has alpha = 1 / P, the update alpha * TR +
   (1 - alpha) * A(t-1), and the seed on bar P - 1: the reference SMA of TR(0 .. P - 1), newest first.
4. L21-L74: MAvg(t) = the script's getMA of s over length bars. At the defaults the EMA(10) of s: E(t) = s(t) while
   E(t-1) is na (bar 0), else alpha * s(t) + (1 - alpha) * E(t-1), alpha = 2 / 11 (``pine_ema``). The other types
   are at ``MovingAverage``.
5. L75: raw = MAvg - (M * atr), the product rounded first. L76: long_stop_prev = long_stop(t-1), the previous bar's
   FINAL band, or raw when that is na. L77: long_stop = max(raw, long_stop_prev) when MAvg(t) > long_stop_prev
   (strict; the CURRENT average, not the previous close), else raw.
6. L78-L80, the mirror: raw = MAvg + (M * atr); short_stop_prev = short_stop(t-1) or raw; short_stop = min(raw,
   short_stop_prev) when MAvg(t) < short_stop_prev, else raw.
7. L81-L83, the direction: d starts each bar at dir(t-1), at 1 on bar 0 (``nz`` of the na history gives L81's
   value); then it turns up when it was -1 and MAvg(t) > short_stop_prev, turns down when it was 1 and MAvg(t) <
   long_stop_prev, else stays. Both tests are strict and read the PREVIOUS bar's final bands, not this bar's ratcheted
   ones.
8. L84: PMax = long_stop where d = 1, else short_stop.
9. L87-L99: buy = MAvg crossing over PMax, sell = MAvg crossing under it, cross = either; buy_price and sell_price
   the same crosses of s and PMax, cross_price = either. flip from the direction's change.

Invariant I1 (the spec's section 3; PREREG reading 21), asserted on every bar
------------------------------------------------------------------------------
On a bar with a line and raw long band < MAvg < raw short band (an ATR above 0 and a positive multiplier, and an
offset not lost in rounding): d = 1 implies PMax < MAvg, and d = -1 implies PMax > MAvg (the raw long band is below
the average, and the ratchet takes long_stop_prev only when the average is above it; the mirror for the short band).
On two consecutive such bars, ``buy`` holds exactly when d went from -1 to 1 and ``sell`` exactly when it went from 1
to -1: the labels are the direction flips. The first bar with a line has no label (PMax(t-1) is na) and the direction
has not moved there. ``Bands`` raises ``AssertionError`` if any of this fails. It is asserted whenever the readings it
rests on are the script's (``ratchet_ref="mavg"``, ``ratchet_strict=True``; the label part also ``cross_na=False``);
the other readings are allowed to break it.

The Pine readings (each a keyword argument; the default is the script as written)
---------------------------------------------------------------------------------
``READINGS`` lists them with their values, the script's first. Numbers in brackets are the spec's traps (section 8).
The alternatives exist to measure what a misreading would change, and to check that the reconciliation catches a
misread port; none is a reading the study may choose. Port A's docstring names some of them differently; for the
reconciliation, ``ratchet_ref`` "mavg1" / "close1" correspond to its ``ratchet_test`` "mavg_prev" / "close_prev",
``flip_band`` "prev" to "previous", ``dir_start`` to ``dir0`` (the same values), ``cross_na`` False / True to "pine"
/ "ieee", ``atr_tr`` "true" / "var" to ``atr_tr0`` "hl" / "na", ``sma_tr`` "var" / "true" to ``sma_tr0`` "na" /
"hl", ``int_div`` to ``int_division`` and ``ma_start`` to ``var_wwma_start``; ``prev_band``, ``ratchet_strict``,
``flip_strict`` and ``ema_seed`` share their names and values. Readings 8, 12, 15 and 16 exist here only.

1. ``prev_band="final"`` [1]. The previous longStop / shortStop (L76, L79) is the band the previous bar ENDED with,
   after its ratchet (Pine's history of a variable is its final value). "raw": the previous bar's raw band of L75 /
   L78.
2. ``ratchet_ref="mavg"`` [2]. L77 / L80 test the CURRENT MAvg against the previous band. "mavg1": MAvg(t-1); "close1":
   close(t-1), the classic SuperTrend's test.
3. ``ratchet_strict=True`` [2]. L77 / L80's tests are strict: an average exactly on the previous band resets the band.
   False: >= / <=.
4. ``flip_band="prev"`` [3]. L83 compares MAvg with long_stop_prev / short_stop_prev, the previous bar's final bands.
   "current": with this bar's long_stop / short_stop, already ratcheted. With a positive offset that test can never
   pass (the ratcheted long band is below the average whatever the ratchet did, the short band above it), so the
   direction never leaves its start and there is no label at all.
5. ``flip_strict=True`` [3]. L83's tests are strict: an average exactly on the band does not flip. False: >= / <=.
6. ``dir_start=1`` [4]. L81-L82: the direction is 1 on bar 0. 0: the spec's "starting at 0 or na": neither test of
   L83 can then pass, the direction stays 0 (or na) for ever and the line is the short band on every bar. -1: it
   starts down.
7. ``cross_na=False`` [4, 5]. A cross is false when any of its four values is na (Pine's ``crossover`` /
   ``crossunder``). True: the previous bar's half passes when a value is na (``not (a[1] > b[1])`` instead of ``a[1]
   <= b[1]``), which puts a label on the first bar with a line: the misreading the spec names.
8. ``price_src="src"`` [6]. L97 / L99 cross the script's ``src`` (hl2) with the line. "close": the close, as a port that
   read "Price" as the close would.
9. ``ema_seed="first"`` [7]. Every ``ema`` call (L46 and ZLEMA's L34) is ``pine_ema``, seeded with its first non-na
   value (study 1's PREREG 5; PREREG 5.2 and reading 15 here). "sma": na until ``length`` values, then their reference
   SMA, then the same update (what TradingView's runtime appears to do).
10. ``atr_tr="true"`` [8]. L20's built-in ATR call averages ``tr(true)``, high - low on bar 0. "var": v4's variable
    ``tr``, na on bar 0, which moves the ATR's seed to bar P (the true ranges of bars 1 .. P).
11. ``sma_tr="var"`` [8]. L19's SMA averages the variable ``tr``, na on bar 0. "true": ``tr(true)``,
    so atr2 starts on bar P - 1 with bar 0's range in it. The bands see it only with ``change_atr`` false.
12. ``normalize_fix=False`` [9]. With ``normalize`` the band offset is (M * atr) / close (L75, L78): a dimensionless
    number of a few thousandths subtracted from a price, so the bands sit almost on the average. True: the "fixed"
    reading, ((M * atr) / close) * MAvg, the normalized ATR applied as a fraction of the average's level. No effect
    unless ``normalize`` is true.
13. ``int_div=False`` [10]. v4 divides an input integer as a float (only two literal integers truncate): 2 / (length +
    1) (L21), 1 / length (L29), length / 2 (L32, L54) are fractions. True: every one of these divisions truncates, so
    VAR and WWMA collapse to 0 for length >= 2 (alpha 0, start 0) and an odd TMA length moves the inner SMA (9: 4 and
    5 instead of 5 and 5). ZLEMA's lag is floor(length / 2) under either reading. No effect on the EMA.
14. ``ma_start="zero"`` [11]. VAR and WWMA (L28, L31) start from 0: their previous value, na on bar 0, is read as 0
    there. "price": as the bar's source instead. No effect on the other types.
15. ``precision=None`` [13]. The declared precision of 2 in ``study()`` (L7) only formats the status line: nothing is
    rounded. An integer k rounds MAvg (L74) and the raw bands (L75, L78) to k decimals (Python's ``round``: the exact
    binary value to the nearest, ties to even), so every plotted value is at k decimals, as a port that took the
    display setting for a calculation would.
16. ``dir_up=1`` [14]. The sign of an uptrend in the outputs ``dir`` and ``flip``: +1, the script's (L83-L84; the line
    is under the average). -1 is ``ta.supertrend``'s convention: both are negated, nothing else changes.

Trap 15 (the MTF resolution) leaves no choice: ``resolution`` is empty. Trap 12 (the conditional built-ins of
``getMA``) is handled by construction (``MovingAverage`` runs only the chosen block, on every bar). ``cross`` is the
spec's "either cross"; study 1's ``tradeiq_ind.cross`` (``a > b`` differs from the bar before's) differs from it only
on a bar where the two series are exactly equal on this bar or the one before.

What the readings change on our bars
------------------------------------
Measured on 29 Nov 2026 with this file on the study's 1H, 4H and 1D bars of both symbols, from
``tradeiq2_market.load(symbol, end="2026-11-13")`` and ``Context(mk).bars(tf)``: gold from 2016-01-03 and BTC from
2018-01-01, both to 2026-11-13 00:00 UTC. These are indicator values and event counts only; no rule was run. A "flip"
is a buy or sell bar. A flip "moves" when the other reading does not have it on the same bar and side.

* The script's flips (buys / sells): gold 1H 763 (381 / 382), 4H 217 (108 / 109), 1D 29 (14 / 15); BTC 1H 825
  (412 / 413), 4H 219 (109 / 110), 1D 39 (19 / 20). The first one is a sell on every series, 32-191 bars in.
  - Per year from 2021-01-01: gold 68.7 (1H), 20.3 (4H) and 2.4 (1D); BTC 95.7, 24.4 and 4.3. The median gap
    between two flips is 61-82 bars, and 0-4.2 % of flips reverse within 12 bars.
  - The hidden price crosses are 2.0-3.2 times as frequent: per year from 2021 gold 183.7, 49.3 and 4.8, BTC 269.9,
    62.6 and 13.8 (``cross_price`` bars).
* Invariant I1 held on every bar of every series (the loop asserts it).
* No average is ever exactly on a level it is tested against (L77, L80, L83), so readings 3 and 5 change nothing.
  - The closest is 3.4e-5 USD (gold 1H), or 9.8e-6 ATR; on BTC at least 3.7e-3 USD and 1.8e-5 ATR. That is millions
    of times the rounding any order of operations can produce.
  - hl2 is never exactly on the line either (the closest is 1.1e-4 USD, gold 1H), so ``cross`` and ``cross_price``
    equal study 1's ``tradeiq_ind.cross`` on every bar.
* Three readings remove every flip on every series:
  - reading 1's "raw": a flip then needs the average to move more than 3 ATR in one bar (hl2 more than 16.5 ATR
    away from it), which never happens on our bars;
  - reading 4's "current" and reading 6's start at 0: by construction (see the readings).
* Reading 2: "mavg1" moves 0-4 flips per series (gold 1H 2 and 1D 2, BTC 1H 4, none on the other three) and changes the
  bands on 52-64 % of the bars. "close1" leaves 0-29 flips per series: the band resets as soon as a close falls below
  it, before the lagging average can cross it.
* Reading 6's start down (-1) adds one buy in the warm-up (BTC 1D: it removes the first sell, at bar 32, instead); every
  key is the same from bar 44 on.
* Reading 7 ("na passes") adds exactly one buy on every series, on bar 9, and a price buy there.
* Reading 8 (the close for the price crosses) changes the price crosses on 74-2,704 bars per series and nothing else.
* Reading 9 (the SMA seed) moves no flip. The gap of the averages falls by 9/11 a bar and is below 1e-8 of its bar-9
  size from bar 101 on; the average is the same bit for bit from bar 151-172 on, every key from bar 152-192 on. On BTC
  1D it also changes the price crosses on two bars (29-30).
* Reading 10 ("var") moves no flip but on BTC 1D, where the first sell moves from 2018-02-02 to 2018-02-04; every key is
  the same from bar 374 on at the latest.
* Reading 11 ("true") shows only with ``change_atr`` false: no flip moves but on BTC 1D (two, February 2018); every key
  is the same from bar 72 on at the latest.
* Reading 12, with ``normalize`` on: under the literal offset the long band is never more than 0.09 USD (gold 1H) to
  0.59 USD (BTC 1D) below the average, and the line flips 12-16 times as often as at the defaults (gold 9,475 /
  2,515 / 427 flips on 1H / 4H / 1D; BTC 12,837 / 3,007 / 497). The "fixed" reading flips about as often as the
  defaults (767 / 217 / 31; 825 / 221 / 39).
* Reading 13 (integer division): VAR and WWMA are 0 on every bar and never flip; TMA at length 9 moves 56-1,260 flips
  per series; nothing changes with the default EMA, an even TMA length, or ZLEMA.
* Reading 14 ("price"): VAR and WWMA move no flip on gold, nor on BTC 1H, and 2 per series on BTC 4H and 1D.
* Reading 15 (2 decimals) moves 18 flips on gold 1H (2016-2026) and 6 on gold 4H, none on the other four series.
* Reading 16 changes ``dir`` and ``flip`` only, by construction.
* The script's other inputs, for information: ``change_atr`` false gives 875 / 239 / 33 flips on gold and 911 / 245 /
  43 on BTC (1H / 4H / 1D); on gold 1H the other averages give from 541 (VAR) to 1,883 (TSF) flips.

Reconciliation with port A (29 Nov 2026)
----------------------------------------
``tests/test_tradeiq3_ind_pmax.py`` runs both ports on the study's 1H / 4H / 1D bars of both symbols (gold from
2016-01-03, BTC from 2018-01-01, to 2026-11-13), on synthetic bars and on every call of both ports' own tests. Every
key is identical bit for bit, with the defaults and under each of the 12 readings both ports have (14 alternative
values; the names are mapped as listed above). Readings 8, 12, 15 and 16 exist here only. The arithmetic needed no
change. Two mismatches were found, neither reachable on a chart's prices. (1) The sign of a zero when ``pine_max`` /
``pine_min`` met +0.0 and -0.0 (L77, L80): this file returned the first operand, port A the second; both now follow
the order-free rule above. (2) Finite prices whose source, true range or ZLEMA input overflows a double: this file
carried on, and its ``Rma`` / ``Ema`` re-seeded after the na that 0 * inf or inf - inf makes (the reference code's
na branch), where port A refused the source and its helpers carried the na; both now refuse such bars. Notes:
``backtest_results/tradeiq_supertrend/porting/pmax.md``.

Outside the contract
--------------------
``bands(mavg, atr, close=None, src=None, ...)`` runs ``Bands`` (L75-L99) on given MAvg and ATR series and returns
``BAND_KEYS``: the contract's keys but ``atr2``, plus the raw bands ``long_raw`` / ``short_raw`` (L75 / L78 before
the ratchet); the spec's hand test H1 feeds it directly. ``flips(r)`` is the event table: (bar, side, level) per buy
(+1) or sell (-1) bar, the level being ``pmax``. ``READINGS``, ``SOURCES`` and ``MA_TYPES`` list the accepted
values. ``Sma``, ``Wma``, ``Ema``, ``Rma``, ``Atr``, ``Sum``, ``Linreg``, ``MovingAverage`` and ``Bands`` are the call
sites, usable on their own (the tests do).
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np

__all__ = [
    "KEYS", "BAND_KEYS", "NAN", "SOURCES", "MA_TYPES", "READINGS",
    "is_na", "nz", "pine_max", "pine_min", "pine_round",
    "Sma", "Wma", "Ema", "Rma", "Atr", "Sum", "Linreg", "MovingAverage", "Bands",
    "pmax", "bands", "flips",
]

NAN = float("nan")

KEYS = ("atr2", "atr", "mavg", "long_stop", "short_stop", "long_stop_prev", "short_stop_prev", "dir", "pmax",
        "buy", "sell", "cross", "buy_price", "sell_price", "cross_price", "flip")

# what ``bands`` returns: the contract's keys but atr2, plus the raw bands
BAND_KEYS = ("atr", "mavg", "long_raw", "long_stop", "short_raw", "short_stop", "long_stop_prev", "short_stop_prev",
             "dir", "pmax", "buy", "sell", "cross", "buy_price", "sell_price", "cross_price", "flip")

_FLOAT_KEYS = ("atr2", "atr", "mavg", "long_raw", "long_stop", "short_raw", "short_stop", "long_stop_prev",
               "short_stop_prev", "pmax")
_INT_KEYS = ("dir", "flip")
_BOOL_KEYS = ("buy", "sell", "cross", "buy_price", "sell_price", "cross_price")

# the order of the values one ``Bands`` call returns
ROW = ("mavg", "long_raw", "long_stop_prev", "long_stop", "short_raw", "short_stop_prev", "short_stop", "dir", "pmax",
       "buy", "sell", "cross", "buy_price", "sell_price", "cross_price", "flip")

# L8's source input: the built-in sources of Pine v4 (hl2 is the script's default)
SOURCES = ("hl2", "open", "high", "low", "close", "hlc3", "ohlc4")

# L11's options, in the script's order (EMA is the default)
MA_TYPES = ("SMA", "EMA", "WMA", "TMA", "VAR", "WWMA", "ZLEMA", "TSF")

# keyword -> its values, the script's reading first (``precision`` takes None or any integer >= 0)
READINGS: Dict[str, tuple] = {
    "prev_band": ("final", "raw"),
    "ratchet_ref": ("mavg", "mavg1", "close1"),
    "ratchet_strict": (True, False),
    "flip_band": ("prev", "current"),
    "flip_strict": (True, False),
    "dir_start": (1, 0, -1),
    "cross_na": (False, True),
    "price_src": ("src", "close"),
    "ema_seed": ("first", "sma"),
    "atr_tr": ("true", "var"),
    "sma_tr": ("var", "true"),
    "normalize_fix": (False, True),
    "int_div": (False, True),
    "ma_start": ("zero", "price"),
    "precision": (None, 2),
    "dir_up": (1, -1),
}

# the readings ``Bands`` (and ``bands``) take; ``dir_up`` is applied when the outputs are stored; the others belong to
# the ATR and the average
_BAND_READINGS = ("prev_band", "ratchet_ref", "ratchet_strict", "flip_band", "flip_strict", "dir_start", "cross_na",
                  "price_src", "normalize_fix", "precision")


# ───────────────────────────── Pine values ─────────────────────────────

def is_na(x) -> bool:
    """``na(x)``: NaN (or None, the previous dir before bar 0) is Pine's na."""
    return x is None or x != x


def nz(x, y=0.0):
    """``nz(x, y)``: y when x is na (``nz(x)`` is 0)."""
    return y if is_na(x) else x


def pine_max(a, b):
    """v4's ``max(a, b)``: na when either is na, else the greater of the two operands, exactly. Of two zeros +0.0 is
    the greater, whatever the order (IEEE 754-2019 ``maximum``; JavaScript's and Java's ``Math.max``): "the greatest
    of" does not depend on the order of the operands (the reconciliation; before it this returned the first operand
    on a tie)."""
    if is_na(a) or is_na(b):
        return NAN
    if a > b:
        return a
    if b > a:
        return b
    return b if math.copysign(1.0, a) < 0.0 else a


def pine_min(a, b):
    """v4's ``min(a, b)``: na when either is na, else the smaller of the two operands, exactly. Of two zeros -0.0 is
    the smaller, whatever the order."""
    if is_na(a) or is_na(b):
        return NAN
    if a < b:
        return a
    if b < a:
        return b
    return b if math.copysign(1.0, a) > 0.0 else a


def pine_round(x) -> int:
    """v4's ``round(x)``: the nearest integer, ties rounding up (only ever applied to length / 2, a whole or a half)."""
    return math.floor(x + 0.5)


def _div(a: float, b: float) -> float:
    """``a / b`` where only 0 / 0 can occur (L26, a 9-bar window without a move): na, which ``nz`` then makes 0."""
    if b == 0:
        return NAN
    return a / b


def _refuse_overflow(x: float, what: str, t: int) -> None:
    """Finite prices whose source, true range or ZLEMA input overflows a double (magnitudes beyond about 9e307) are
    refused, by both ports alike (the reconciliation). Pine's handling of an infinity is not ported: the na that
    0 * inf or inf - inf then makes inside ``atr`` or ``ema`` would send this file down the reference code's na branch
    (a new seed), which TradingView's native built-ins are not documented to take, and port A's helpers carry it."""
    if not math.isfinite(x):
        raise ValueError(f"{what}: not finite at bar {t}: the prices overflow a double; Pine's handling of an "
                         "infinity is not ported")


def _back(values: List[float], i: int) -> float:
    """``x[i]`` of a call site's argument whose values (oldest first) end with the current execution's: na before the
    call site's first execution and for i beyond its history."""
    j = len(values) - 1 - i
    return values[j] if j >= 0 else NAN


# ───────────────────────────── argument checks ─────────────────────────────

def _is_number(x) -> bool:
    """A Python or numpy int or float; not a bool, not a string."""
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_))


def _length(n, name: str) -> int:
    """An integer >= 1 (an integral float is accepted, a bool or a string is not)."""
    if not (_is_number(n) and math.isfinite(float(n)) and float(n) >= 1.0 and float(n).is_integer()):
        raise ValueError(f"{name}: an integer >= 1 is expected, got {n!r}")
    return int(n)


def _real(x, name: str) -> float:
    """A finite number (a bool or a string is not)."""
    if not _is_number(x) or not math.isfinite(float(x)):
        raise ValueError(f"{name}: a finite number is expected, got {x!r}")
    return float(x)


def _flag(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _reading(name: str, value):
    """One of READINGS[name], matched by kind as well as by value (True does not pass for 1, nor 1 for True)."""
    allowed = READINGS[name]
    is_bool = isinstance(value, (bool, np.bool_))
    for a in allowed:
        if isinstance(a, bool):
            ok = is_bool and bool(value) == a
        elif isinstance(a, str):
            ok = isinstance(value, str) and value == a
        elif a is None:
            ok = value is None
        else:
            ok = isinstance(value, (int, np.integer)) and not is_bool and int(value) == a
        if ok:
            return a
    raise ValueError(f"{name}: one of {allowed!r} is expected, got {value!r}")


def _precision(x) -> Optional[int]:
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, np.integer)) or int(x) < 0:
        raise ValueError(f"precision: None or an integer >= 0 is expected, got {x!r}")
    return int(x)


def _ma_type(x) -> str:
    if not isinstance(x, str) or x not in MA_TYPES:
        raise ValueError(f"mav: one of {MA_TYPES} is expected, got {x!r}")
    return x


def _prices(o, h, l, c, v):
    arrs = []
    for name, x in (("o", o), ("h", h), ("l", l), ("c", c)):
        a = np.asarray(x, dtype=np.float64)
        if a.ndim != 1:
            raise ValueError(f"{name}: a 1-D array is expected, got shape {a.shape}")
        if not np.all(np.isfinite(a)):
            raise ValueError(f"{name}: every price must be finite (Pine's handling of an na bar is not ported)")
        arrs.append(a)
    if len({a.size for a in arrs}) != 1:
        raise ValueError("o, h, l, c: equal lengths are expected")
    if v is not None:
        vv = np.asarray(v, dtype=np.float64)
        if vv.ndim != 1 or vv.size != arrs[0].size:
            raise ValueError("v: None or a 1-D array as long as the prices is expected (it is not read)")
    return arrs


def _source(name):
    """L8: the source input, as a function of one bar's (open, high, low, close)."""
    if not isinstance(name, str) or name not in SOURCES:
        raise ValueError(f"src: one of {SOURCES} is expected, got {name!r}")
    return {
        "hl2": lambda o, h, l, c: (h + l) / 2,
        "open": lambda o, h, l, c: o,
        "high": lambda o, h, l, c: h,
        "low": lambda o, h, l, c: l,
        "close": lambda o, h, l, c: c,
        "hlc3": lambda o, h, l, c: (h + l + c) / 3,
        "ohlc4": lambda o, h, l, c: (o + h + l + c) / 4,
    }[name]


# ───────────────────────────── Pine call sites ─────────────────────────────
# One object per call site; each call is one execution of that call site and passes the argument's current value.

class Sma:
    """``sma(x, length)`` at one call site, the reference ``pine_sma``: a sum that starts at 0.0 and adds x[i] / length
    for i = 0 (the newest value) .. length - 1. It is na until the call site has seen ``length`` values, and na while
    any of its last ``length`` values is na."""

    def __init__(self, length):
        self.n = _length(length, "sma length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i) / self.n
        return total


class Wma:
    """``wma(x, length)`` at one call site, the reference ``pine_wma``: for i = 0 (the newest value) .. length - 1,
    weight = (length - i) * length, norm += weight, sum += x[i] * weight; then sum / norm. na until ``length``
    values."""

    def __init__(self, length):
        self.n = _length(length, "wma length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        norm = 0.0
        total = 0.0
        for i in range(self.n):
            weight = (self.n - i) * self.n
            norm = norm + weight
            total = total + _back(self.x, i) * weight
        return total / norm


class Ema:
    """``ema(x, length)`` at one call site, alpha = 2 / (length + 1). ``seed="first"`` is the reference ``pine_ema``:
    the value is x while the previous value is na (so the first non-na value starts it), else alpha * x + (1 - alpha)
    * nz(previous). ``seed="sma"`` (reading 9's alternative): na until ``length`` non-na values, then their reference
    SMA (newest first), then the same update."""

    def __init__(self, length, seed: str = "first"):
        self.n = _length(length, "ema length")
        if seed not in ("first", "sma"):
            raise ValueError(f"ema seed: 'first' or 'sma', got {seed!r}")
        self.seed = seed
        self.alpha = 2 / (self.n + 1)
        self.prev = NAN                              # the call's own value on its previous execution
        self.seen: List[float] = []                  # its non-na arguments so far (the SMA seed only)

    def __call__(self, x: float) -> float:
        if not is_na(self.prev):
            v = self.alpha * x + (1 - self.alpha) * nz(self.prev)
        elif self.seed == "first":
            v = x
        else:
            if not is_na(x):
                self.seen.append(x)
            if len(self.seen) < self.n:
                v = NAN
            else:
                v = 0.0
                for i in range(self.n):
                    v = v + _back(self.seen, i) / self.n
        self.prev = v
        return v


class Rma:
    """``rma(x, length)`` at one call site, the reference ``pine_rma``: alpha = 1 / length; the value is the call
    site's ``sma`` of x while its own previous value is na, else alpha * x + (1 - alpha) * nz(previous). The ``sma``
    is a call site in that na branch, so it runs only on those executions."""

    def __init__(self, length):
        n = _length(length, "rma length")
        self.alpha = 1 / n
        self.prev = NAN
        self.sma = Sma(n)

    def __call__(self, x: float) -> float:
        if is_na(self.prev):
            v = self.sma(x)
        else:
            v = self.alpha * x + (1 - self.alpha) * nz(self.prev)
        self.prev = v
        return v


class Atr:
    """L20's built-in ATR at its call site, the reference ``pine_atr``: the true range is high - low when high[1]
    is na (bar 0), else max(max(high - low, |high - close[1]|), |low - close[1]|) (that is ``tr(true)``), and the
    result is its ``rma`` over ``length``. ``high[1]`` and ``close[1]`` are the chart's built-in series (the previous
    chart bar), handed in by the bar loop. ``tr="var"`` (reading 10's alternative) uses v4's variable ``tr`` instead,
    na on bar 0."""

    def __init__(self, length, tr: str = "true"):
        if tr not in ("true", "var"):
            raise ValueError(f"atr tr: 'true' or 'var', got {tr!r}")
        self.kind = tr
        self.rma = Rma(length)
        self.tr = NAN                                # the last true range (for the tests)

    def __call__(self, high: float, low: float, high_1: float, close_1: float) -> float:
        if self.kind == "true" and is_na(high_1):
            tr = high - low
        else:
            tr = pine_max(pine_max(high - low, abs(high - close_1)), abs(low - close_1))
        self.tr = tr
        return self.rma(tr)


class Sum:
    """v4's ``sum(x, length)`` at one call site (L24, L25): the sum of the last ``length`` values, na until the call
    site has seen that many. No reference code is published; the order used is study 1's ``math_sum``: 0.0, then
    x[0] (this bar), x[1], ... x[length - 1] added one by one."""

    def __init__(self, length):
        self.n = _length(length, "sum length")
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        total = 0.0
        for i in range(self.n):
            total = total + _back(self.x, i)
        return total


class Linreg:
    """``linreg(x, length, offset)`` at one call site (L35, L36, L38): intercept + slope * (length - 1 - offset) of the
    least-squares line through the last ``length`` values, na until there are that many. No reference code is
    published; the order used: the window's values y_j = x[length - 1 - j], j = 0 (the oldest) .. length - 1 (this
    bar), accumulated oldest first into sx = sum j, sy = sum y_j, sxy = sum j * y_j, sxx = sum j * j; slope = (length *
    sxy - sx * sy) / (length * sxx - sx * sx); intercept = (sy - slope * sx) / length. A one-value line is undefined
    (0 / 0), so a length of 1 is refused."""

    def __init__(self, length, offset: int):
        self.n = _length(length, "linreg length")
        if self.n < 2:
            raise ValueError("linreg: a length of at least 2 is expected (a one-value least-squares line is "
                             "undefined, and what TradingView returns for it is not documented)")
        self.off = int(offset)
        self.x: List[float] = []

    def __call__(self, x: float) -> float:
        self.x.append(x)
        n = self.n
        sx = 0.0
        sy = 0.0
        sxy = 0.0
        sxx = 0.0
        for j in range(n):
            y = _back(self.x, n - 1 - j)
            sx = sx + j
            sy = sy + y
            sxy = sxy + j * y
            sxx = sxx + j * j
        slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        intercept = (sy - slope * sx) / n
        return intercept + slope * (n - 1 - self.off)


class MovingAverage:
    """
    The script's ``getMA`` (L39-L74, called at L74) with the global lines L21-L38 the chosen type reads. ``mav`` is an
    input, so exactly one of its type blocks runs, on every bar; its call sites are built here once.

    * "SMA" (L42): the SMA of src over length bars. "EMA" (L46, the default): the EMA. "WMA" (L50): the WMA.
    * "TMA" (L54): an SMA of an SMA of src, the inner one over half the length rounded up, the outer one over half the
      length rounded down plus 1: 5 and 6 at length 10.
    * "VAR" (L21-L28): the smoothing factor is 2 / (length + 1); vud1(t) = src(t) - src(t-1) when src(t) > src(t-1), else 0 (0 on
      bar 0: a comparison with na is false); vdd1 the mirror; vUD, vDD = their ``sum`` over 9 bars (a fixed 9); vCMO =
      (U - D) / (U + D) for U = vUD and D = vDD, read as 0 where na; with k = that factor * |vCMO|, VAR(t) = k * src(t) +
      (1 - k) * VAR(t-1), the product read as 0 where na and VAR(t-1) as 0 where na (bar 0).
    * "WWMA" (L29-L31): WWMA(t) = (1 / length) * src(t) + (1 - 1 / length) * WWMA(t-1), WWMA(t-1) read as 0 where na.
    * "ZLEMA" (L32-L34): lag = half the length when that equals its Pine rounding, else half of one less than the
      length: the length halved and rounded down either way, and the history operator floors a float offset; ZLEMA =
      the EMA over length bars of src(t) + (src(t) - src(t-lag)).
    * "TSF" (L35-L38): with r0, r1 the least-squares line over the last length values of src at offsets 0 and 1,
      TSF = r0 + (r0 - r1), from three call sites (the offset-0 line is called twice).

    ``ema_seed``, ``int_div`` and ``ma_start`` are readings 9, 13 and 14.
    """

    def __init__(self, mav: str = "EMA", length=10, ema_seed: str = "first", int_div: bool = False,
                 ma_start: str = "zero"):
        self.mav = _ma_type(mav)
        n = _length(length, "length")
        self.n = n
        self.ma_start = ma_start
        if mav == "SMA":
            self.sma = Sma(n)                                            # L42
        elif mav == "EMA":
            self.ema = Ema(n, ema_seed)                                  # L46
        elif mav == "WMA":
            self.wma = Wma(n)                                            # L50
        elif mav == "TMA":
            half = n // 2 if int_div else n / 2                          # L54: half the length
            n_inner = math.ceil(half)
            n_outer = math.floor(half) + 1
            if n_inner < 1:
                raise ValueError(f"TMA with integer division: the inner sma length ceil({n} / 2) is 0")
            self.inner = Sma(n_inner)                                    # L54: inner, half the length rounded up
            self.outer = Sma(n_outer)                                    # L54: outer, half the length rounded down, + 1
        elif mav == "VAR":
            self.valpha = 2 // (n + 1) if int_div else 2 / (n + 1)       # L21
            self.sum_ud = Sum(9)                                         # L24
            self.sum_dd = Sum(9)                                         # L25
            self.src_1 = NAN                                             # the previous src
            self.var_1 = NAN                                             # the previous VAR
        elif mav == "WWMA":
            self.wwalpha = 1 // n if int_div else 1 / n                  # L29
            self.wwma_1 = NAN                                            # the previous WWMA
        elif mav == "ZLEMA":
            half = n // 2 if int_div else n / 2                          # L32
            lag = half if half == pine_round(half) else ((n - 1) // 2 if int_div else (n - 1) / 2)
            self.lag = math.floor(lag)                                   # L33's lag: a float offset is floored
            self.src_hist: List[float] = []
            self.ema = Ema(n, ema_seed)                                  # L34
        else:                                                            # "TSF"
            self.lrc = Linreg(n, 0)                                      # L35
            self.lrc1 = Linreg(n, 1)                                     # L36
            self.lrc_again = Linreg(n, 0)                                # L38's own offset-0 linreg call

    def __call__(self, s: float) -> float:
        mav = self.mav
        if mav == "SMA":
            return self.sma(s)
        if mav == "EMA":
            return self.ema(s)
        if mav == "WMA":
            return self.wma(s)
        if mav == "TMA":
            return self.outer(self.inner(s))
        if mav == "VAR":
            vud1 = s - self.src_1 if s > self.src_1 else 0.0             # L22
            vdd1 = self.src_1 - s if s < self.src_1 else 0.0             # L23
            v_ud = self.sum_ud(vud1)                                     # L24
            v_dd = self.sum_dd(vdd1)                                     # L25
            v_cmo = nz(_div(v_ud - v_dd, v_ud + v_dd))                   # L26
            prev = nz(self.var_1, 0.0 if self.ma_start == "zero" else s)  # the previous VAR, or 0 (reading 14: src)
            var = nz(self.valpha * abs(v_cmo) * s) + (1 - self.valpha * abs(v_cmo)) * prev   # L27-L28
            self.src_1 = s
            self.var_1 = var
            return var
        if mav == "WWMA":
            prev = nz(self.wwma_1, 0.0 if self.ma_start == "zero" else s)  # the previous WWMA, or 0 (reading 14: src)
            wwma = self.wwalpha * s + (1 - self.wwalpha) * prev          # L30-L31
            self.wwma_1 = wwma
            return wwma
        if mav == "ZLEMA":
            self.src_hist.append(s)
            data = s + (s - _back(self.src_hist, self.lag))              # L33  zxEMAData
            if not is_na(data):
                _refuse_overflow(data, "ZLEMA's input (src plus its change over the lag)", len(self.src_hist) - 1)
            return self.ema(data)                                        # L34
        lrc = self.lrc(s)                                                # L35
        lrc1 = self.lrc1(s)                                              # L36
        lrs = lrc - lrc1                                                 # L37
        return self.lrc_again(s) + lrs                                   # L38


class Bands:
    """
    L75-L84 and L87-L99 at their place in the bar loop: one call per bar with that bar's MAvg, ATR, close and source
    value; it returns the values named by ``ROW`` (``dir`` and ``flip`` with +1 = up: ``pmax`` applies reading 16 when
    it stores them). It keeps the histories these lines read (the previous bar's longStop, shortStop and dir, and its
    MAvg, PMax and source for the crosses) and asserts invariant I1 (module docstring). The keywords are
    ``multiplier`` (L10), ``normalize`` (L14) and readings 1-8, 12 and 15.
    """

    def __init__(self, multiplier=3.0, normalize=False, *, prev_band="final", ratchet_ref="mavg", ratchet_strict=True,
                 flip_band="prev", flip_strict=True, dir_start=1, cross_na=False, price_src="src",
                 normalize_fix=False, precision=None):
        self.m = _real(multiplier, "multiplier")
        self.normalize = _flag(normalize, "normalize")
        self.prev_band = _reading("prev_band", prev_band)
        self.ratchet_ref = _reading("ratchet_ref", ratchet_ref)
        self.ratchet_strict = _reading("ratchet_strict", ratchet_strict)
        self.flip_band = _reading("flip_band", flip_band)
        self.flip_strict = _reading("flip_strict", flip_strict)
        self.dir_start = _reading("dir_start", dir_start)
        self.cross_na = _reading("cross_na", cross_na)
        self.price_src = _reading("price_src", price_src)
        self.normalize_fix = _reading("normalize_fix", normalize_fix)
        self.precision = _precision(precision)
        # invariant I1 rests on these readings (module docstring)
        self.check_dir = self.ratchet_ref == "mavg" and self.ratchet_strict
        self.check_labels = self.check_dir and not self.cross_na
        # the histories x[1]: na before bar 0
        self.long_stop_1 = NAN                       # the previous longStop: the lower band the previous bar ENDED with
        self.short_stop_1 = NAN                      # the previous shortStop
        self.long_raw_1 = NAN                        # the previous bar's L75 value (prev_band="raw" only)
        self.short_raw_1 = NAN                       # the previous bar's L78 value
        self.dir_1: Optional[int] = None             # the previous dir
        self.mavg_1 = NAN                            # MAvg[1]  (the crosses of L87-L95; ratchet_ref="mavg1")
        self.pmax_1 = NAN                            # PMax[1]  (every cross)
        self.price_1 = NAN                           # the previous src (L90-L92, L97-L99) or close (price_src="close")
        self.close_1 = NAN                           # close[1] (ratchet_ref="close1")
        self.sep_1 = False                           # I1's separation held on the previous bar
        self.t = 0                                   # the bar number (for the assertion messages)

    def _offset(self, mavg: float, atr: float, close: float) -> float:
        """L75 / L78's term after MAvg: M * atr (M the multiplier), or with Normalize (M * atr) / close (reading 12's
        "fixed" alternative multiplies that by MAvg)."""
        if not self.normalize:
            return self.m * atr
        off = self.m * atr / close
        return off * mavg if self.normalize_fix else off

    def _over(self, a: float, b: float, a_1: float, b_1: float) -> bool:
        """``crossover(a, b)``: a > b and a[1] <= b[1], false if any of the four is na (reading 7: the previous
        half passes when a[1] or b[1] is na)."""
        if not a > b:
            return False
        if is_na(a_1) or is_na(b_1):
            return self.cross_na
        return a_1 <= b_1

    def _under(self, a: float, b: float, a_1: float, b_1: float) -> bool:
        """``crossunder(a, b)``: a < b and a[1] >= b[1], false if any of the four is na."""
        if not a < b:
            return False
        if is_na(a_1) or is_na(b_1):
            return self.cross_na
        return a_1 >= b_1

    def __call__(self, mavg: float, atr: float, close: float, src_value: float) -> Tuple:
        k = self.precision
        if k is not None:                                                # reading 15: MAvg rounded at L74
            mavg = round(mavg, k)

        # L75: the raw lower band, MAvg minus M * atr (with Normalize, minus (M * atr) / close)
        long_raw = mavg - self._offset(mavg, atr, close)
        if k is not None:
            long_raw = round(long_raw, k)
        # L76: longStopPrev is the previous bar's final band (reading 1: or its raw band), or, where that is na, this
        #      bar's raw band
        long_prev = nz(self.long_stop_1 if self.prev_band == "final" else self.long_raw_1, long_raw)
        # L77: the final lower band is the max of the raw band and longStopPrev while the average is strictly above
        #      longStopPrev, else the raw band
        ref = mavg if self.ratchet_ref == "mavg" else (self.mavg_1 if self.ratchet_ref == "mavg1" else self.close_1)
        hold = ref > long_prev if self.ratchet_strict else ref >= long_prev
        long_stop = pine_max(long_raw, long_prev) if hold else long_raw

        # L78: the raw upper band, MAvg plus M * atr (with Normalize, plus (M * atr) / close)
        short_raw = mavg + self._offset(mavg, atr, close)
        if k is not None:
            short_raw = round(short_raw, k)
        # L79: shortStopPrev, the mirror of L76
        short_prev = nz(self.short_stop_1 if self.prev_band == "final" else self.short_raw_1, short_raw)
        # L80: the final upper band is the min of the raw band and shortStopPrev while the average is strictly below
        #      shortStopPrev, else the raw band
        hold = ref < short_prev if self.ratchet_strict else ref <= short_prev
        short_stop = pine_min(short_raw, short_prev) if hold else short_raw

        # L81: dir is declared as 1 on every bar (reading 6: 0 or -1)
        d = self.dir_start
        # L82: dir takes its previous value where that is not na (else it keeps the declared one)
        d = d if self.dir_1 is None else self.dir_1
        d_before = d
        # L83: a down direction turns up when the average is strictly above shortStopPrev, else an up direction turns
        #      down when the average is strictly below longStopPrev, else the direction stays
        ref_short = short_prev if self.flip_band == "prev" else short_stop
        ref_long = long_prev if self.flip_band == "prev" else long_stop
        turn_up = mavg > ref_short if self.flip_strict else mavg >= ref_short
        turn_down = mavg < ref_long if self.flip_strict else mavg <= ref_long
        if d == -1 and turn_up:
            d = 1
        elif d == 1 and turn_down:
            d = -1
        # L84: PMax is the lower band while dir is 1, else the upper band
        line = long_stop if d == 1 else short_stop

        # L93 buySignalk: MAvg crosses over PMax; L95 sellSignallk: MAvg crosses under PMax;
        # L87's cross alert: either
        buy = self._over(mavg, line, self.mavg_1, self.pmax_1)
        sell = self._under(mavg, line, self.mavg_1, self.pmax_1)
        cross = buy or sell
        # L97 / L99 (buySignalc / sellSignallc): src crosses over / under PMax; L90's price cross alert: either
        price = src_value if self.price_src == "src" else close
        buy_price = self._over(price, line, self.price_1, self.pmax_1)
        sell_price = self._under(price, line, self.price_1, self.pmax_1)
        cross_price = buy_price or sell_price
        # the direction's flip (not a script variable): the previous dir -> dir; 0 on bar 0, where that is na
        if self.dir_1 is None:
            flip = 0
        else:
            flip = 1 if (self.dir_1 == -1 and d == 1) else (-1 if (self.dir_1 == 1 and d == -1) else 0)

        # invariant I1
        sep = (not is_na(line)) and long_raw < mavg < short_raw
        if self.check_dir and sep:
            if (d == 1 and not line < mavg) or (d == -1 and not line > mavg):
                raise AssertionError(f"I1 fails at bar {self.t}: dir {d}, PMax {line!r}, MAvg {mavg!r}")
        if self.check_labels:
            if is_na(self.pmax_1):
                if buy or sell or (sep and d != d_before):
                    raise AssertionError(f"I1 fails at bar {self.t}, the first bar with a line: dir {d_before} -> "
                                         f"{d}, buy {buy}, sell {sell}")
            elif sep and self.sep_1:
                if buy != (flip == 1) or sell != (flip == -1):
                    raise AssertionError(f"I1 fails at bar {self.t}: dir {d_before} -> {d}, buy {buy}, sell {sell}")

        # the histories for the next bar
        self.long_stop_1, self.short_stop_1 = long_stop, short_stop
        self.long_raw_1, self.short_raw_1 = long_raw, short_raw
        self.dir_1 = d
        self.mavg_1 = mavg
        self.pmax_1 = line
        self.price_1 = price
        self.close_1 = close
        self.sep_1 = sep
        self.t += 1
        return (mavg, long_raw, long_prev, long_stop, short_raw, short_prev, short_stop, d, line,
                buy, sell, cross, buy_price, sell_price, cross_price, flip)


# ───────────────────────────── the script ─────────────────────────────

def _empty(n: int) -> Dict[str, np.ndarray]:
    out = {k: np.full(n, np.nan) for k in _FLOAT_KEYS}
    for k in _INT_KEYS:
        out[k] = np.zeros(n, dtype=np.int8)
    for k in _BOOL_KEYS:
        out[k] = np.zeros(n, dtype=bool)
    return out


def _store(out: Dict[str, np.ndarray], t: int, row: Tuple, dir_up: int) -> None:
    """One ``Bands`` row into the output arrays; reading 16 negates ``dir`` and ``flip``."""
    for k, x in zip(ROW, row):
        out[k][t] = x
    if dir_up != 1:
        out["dir"][t] = -out["dir"][t]
        out["flip"][t] = -out["flip"][t]


def pmax(o, h, l, c, v=None, *, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10, change_atr=True,
         normalize=False, prev_band="final", ratchet_ref="mavg", ratchet_strict=True, flip_band="prev",
         flip_strict=True, dir_start=1, cross_na=False, price_src="src", ema_seed="first", atr_tr="true",
         sma_tr="var", normalize_fix=False, int_div=False, ma_start="zero", precision=None,
         dir_up=1) -> Dict[str, np.ndarray]:
    """
    KivancOzbilgic's Profit Maximizer on the bars (o, h, l, c), oldest first: the contract of the module docstring, a
    dict with the keys ``KEYS``, every array of len(c). ``src``, ``periods``, ``multiplier``, ``mav``, ``length``,
    ``change_atr`` and ``normalize`` are the script's inputs (L8-L14); the other keywords are the readings of the
    module docstring, every default the script's. Each statement of the bar loop cites the line it transcribes.
    """
    O, H, L, C = _prices(o, h, l, c, v)
    n = C.size
    source = _source(src)                                                # L8
    p = _length(periods, "periods")                                      # L9
    use_atr = _flag(change_atr, "change_atr")                            # L13
    ema_seed = _reading("ema_seed", ema_seed)
    atr_tr = _reading("atr_tr", atr_tr)
    sma_tr = _reading("sma_tr", sma_tr)
    int_div = _reading("int_div", int_div)
    ma_start = _reading("ma_start", ma_start)
    dir_up = _reading("dir_up", dir_up)
    band_site = Bands(multiplier, normalize, prev_band=prev_band, ratchet_ref=ratchet_ref,
                      ratchet_strict=ratchet_strict, flip_band=flip_band, flip_strict=flip_strict,
                      dir_start=dir_start, cross_na=cross_na, price_src=price_src, normalize_fix=normalize_fix,
                      precision=precision)                               # L10, L14, L75-L99
    if band_site.normalize and np.any(C == 0.0):
        raise ValueError("normalize: every close must be non-zero (what Pine gives for x / 0 is not ported)")
    sma_site = Sma(p)                                                    # L19: the SMA of tr over Periods bars
    atr_site = Atr(p, atr_tr)                                            # L20: the built-in ATR, run only if changeATR
    ma_site = MovingAverage(mav, length, ema_seed, int_div, ma_start)    # L11-L12, L21-L74

    out = _empty(n)
    high_1 = NAN                                                         # high[1]
    close_1 = NAN                                                        # close[1]
    for t in range(n):
        open_, high, low, close = float(O[t]), float(H[t]), float(L[t]), float(C[t])
        s = source(open_, high, low, close)                              # L8   src (hl2)
        # finite prices whose source or true range overflows a double are refused (``_refuse_overflow``)
        _refuse_overflow(s, f"src ({src})", t)
        _refuse_overflow(high - low if is_na(high_1) else
                         pine_max(pine_max(high - low, abs(high - close_1)), abs(low - close_1)), "the true range", t)

        # L19: atr2, the SMA over Periods bars of v4's variable tr = tr(false), which is na on bar 0
        # (close[1] is na there, and max of na is na)
        if sma_tr == "var":
            tr_var = pine_max(pine_max(high - low, abs(high - close_1)), abs(low - close_1))
        else:                                                            # reading 11's "true": tr(true)
            tr_var = high - low if is_na(high_1) else pine_max(pine_max(high - low, abs(high - close_1)),
                                                               abs(low - close_1))
        atr2 = sma_site(tr_var)
        # L20: atr is the built-in ATR call when changeATR is on, else atr2 (the call runs only in its branch)
        atr = atr_site(high, low, high_1, close_1) if use_atr else atr2

        # L21-L74: MAvg, the script's getMA of src over length bars
        mavg = ma_site(s)

        # L75-L99  the bands, the direction, the line and the crosses
        row = band_site(mavg, atr, close, s)

        out["atr2"][t] = atr2
        out["atr"][t] = atr
        _store(out, t, row, dir_up)
        high_1, close_1 = high, close
    return {k: out[k] for k in KEYS}


def bands(mavg, atr, close=None, src=None, *, multiplier=3.0, normalize=False, dir_up=1,
          **readings) -> Dict[str, np.ndarray]:
    """
    ``Bands`` (L75-L99) run over given series: ``mavg`` and ``atr`` (NaN where na), ``close`` (read by ``normalize``,
    ``ratchet_ref="close1"`` and ``price_src="close"``; na when None) and ``src`` (the price crosses; na when None,
    so ``buy_price`` / ``sell_price`` are then false). ``readings`` are the band readings of the module docstring
    (1-8, 12, 15); ``dir_up`` is reading 16. The result has the keys ``BAND_KEYS``: ``atr`` is the given one, ``mavg``
    the given one (rounded under ``precision``), ``long_raw`` / ``short_raw`` the raw bands of L75 / L78. The spec's
    hand test H1 feeds the bands this way.
    """
    m = np.asarray(mavg, dtype=np.float64)
    a = np.asarray(atr, dtype=np.float64)
    n = m.size
    if m.ndim != 1 or a.ndim != 1 or a.size != n:
        raise ValueError("mavg, atr: 1-D arrays of equal length are expected")
    cl = np.full(n, np.nan) if close is None else np.asarray(close, dtype=np.float64)
    sv = np.full(n, np.nan) if src is None else np.asarray(src, dtype=np.float64)
    if cl.shape != (n,) or sv.shape != (n,):
        raise ValueError("close, src: None or 1-D arrays as long as mavg are expected")
    unknown = set(readings) - set(_BAND_READINGS)
    if unknown:
        raise ValueError(f"bands: not a band reading: {sorted(unknown)}")
    dir_up = _reading("dir_up", dir_up)
    site = Bands(multiplier, normalize, **readings)
    if site.normalize and (np.any(np.isnan(cl)) or np.any(cl == 0.0)):
        raise ValueError("normalize: a non-zero close is expected on every bar")
    out = _empty(n)
    for t in range(n):
        row = site(float(m[t]), float(a[t]), float(cl[t]), float(sv[t]))
        out["atr"][t] = float(a[t])
        _store(out, t, row, dir_up)
    return {k: out[k] for k in BAND_KEYS}


def flips(r: Dict[str, np.ndarray]) -> List[Tuple[int, int, float]]:
    """The event table: (bar, +1, pmax) for every buy bar and (bar, -1, pmax) for every sell bar, in bar order."""
    out = []
    for t in np.flatnonzero(r["buy"] | r["sell"]).tolist():
        out.append((int(t), 1 if bool(r["buy"][t]) else -1, float(r["pmax"][t])))
    return out
