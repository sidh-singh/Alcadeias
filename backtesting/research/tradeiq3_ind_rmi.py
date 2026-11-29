"""
RMI Trend Sniper (TZack88, Pine v5), port A: the average of the RSI and the MFI, the EMA's direction, the
positive / negative state with its BUY / SELL signals, and the display band (the range-weighted average and its ATR
band), for every chart bar.

    from backtesting.research import tradeiq3_market as T3, tradeiq3_ind_rmi as RMI
    mk = T3.load3("BTCUSDm")                              # the shim: to 2026-11-13 (exclusive) before both freezes
    ctx = T3.Context3(mk)
    b = ctx.bars("4H")                                    # 1H, 4H and 1D
    out = RMI.rmi(b.o, b.h, b.l, b.c, ctx.volume("4H"))   # gold: tick volume; BTC: Binance BTCUSDT volume
    out["BUY"], out["SELL"]   # bool per bar: the state turns positive / negative (the alerts, L100-L101)
    out["positive"]           # bool: the state (green candles, L88), False before the first event
    out["rsi_mfi"]            # float64: (RSI(14) + MFI(14)) / 2, the line the two thresholds read
    rr = RMI.rmi(b.o, b.h, b.l, b.c, ctx.volume("4H"), osc="rsi")   # RMI-R (PREREG 6.3): RSI(14) alone as the line

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4; this port does not depend on it: it ports the
script as written and exposes every reading of the specification as a keyword whose default is the script's literal
behaviour). The specification is ``backtest_results/tradeiq_supertrend/survey/spec_rmi.md`` (its trap numbers are
cited below). The script is "RMI Trend Sniper" (L5; Pine v5, 101 lines, MPL-2.0, (c) TZack88), the owner's copy
``RMI Trend Sniper Indicator.rtf``. Line numbers (L) are those of its plain-text conversion (``textutil -convert txt
-stdout``). The source itself is not in this repository. Port A (this module, the production port) and port B
(``tests/tradeiq3_oracle_rmi.py``) are written independently from the source and the specification. Nine statements
drive the signals (L8-L9, L21-L25, L31-L46, L100-L101) and about ten more compute the display band (L19, L51-L55,
L58-L66, L70, L81-L82, L90-L93); the rest are inputs, plots, fills, colours and labels.

Status: reconciled with port B, bit for bit, on synthetic bars and on the study's real bars (gold and BTC, 1H / 4H /
1D, to 2026-11-13, both BTC volume sources; study 2's ``load(symbol, end="2026-11-13")``), under the script's
readings and every reading below but ``osc``: ``tests/test_tradeiq3_ind_rmi.py``; the notes are
``backtest_results/tradeiq_supertrend/porting/rmi.md``. The reconciliation changed this port in four places (the
notes' section 5): the inputs became keyword-only; under ``mfi_div0="na"`` every division of the script follows the
na rule, not the MFI's alone; ``range_ma="simple"`` takes L59's weight as the bar's range itself;
``band_delay="close"`` delays the close term inside ``m``. The keyword ``osc`` (PREREG 6.3's RMI-R line, "RMI's
RSI-only reading" of PREREG 5.6) was added after that reconciliation, on 29 Nov 2026, with this port's own synthetic
tests only. It is reconciled with port B in the reconciliation of record, on the shim's ``load3`` bars (PREREG 3.3,
5.6).

The contract (both ports)
-------------------------
``rmi(o, h, l, c, v=None, *, length=14, pmom=66, nmom=30, **readings)`` returns a dict with exactly the keys
``KEYS``, each an array of ``len(c)`` values, one per bar, oldest first, each the value at that bar's close. ``v``
(the volume) is required although the shared signature gives it a default: the MFI half of the line reads it
(``v=None`` raises ``ValueError``). "First" is the first bar with a value under the defaults (bar 0 = the first bar
given; for a bool, the first bar where it can be True); "known" is the close at which the value is final. Under a
reading, every key is the value of its script expression as the script read that way computes it.

============ ======= ===== ======= ==============================================================================
key          dtype   first known   value (the script's names; defaults shown)
============ ======= ===== ======= ==============================================================================
``dc``       float64 1     close t the 1-bar change of the close (``ta.change``): close[t] - close[t-1] (L21-L22)
``up``       float64 14    close t Wilder's average (``ta.rma``, 14 bars) of the gains max(dc, 0) (L21), seeded with
                                   the ``ta.sma`` of the gains of bars 1-14
``down``     float64 14    close t the same average of the losses -min(dc, 0) (L22)
``rsi``      float64 14    close t 100 if down = 0, else 0 if up = 0, else 100 - 100 / (1 + RS), RS = up / down (L23),
                                   in [0, 100]
``tp``       float64 0     close t ``hlc3`` = ``(high + low + close) / 3`` (L24, the MFI's source)
``upper``    float64 13    close t ``math.sum(volume * (ta.change(hlc3) <= 0 ? 0 : hlc3), 14)``: the money flow of the
                                   bars whose hlc3 rose (``pine_mfi``); on bar 0 the change is na and the term counts
``lower``    float64 13    close t ``math.sum(volume * (ta.change(hlc3) >= 0 ? 0 : hlc3), 14)``: the bars whose hlc3
                                   fell; a zero change adds to neither sum
``mf``       float64 13    close t the MFI of hlc3 over 14 bars (``ta.mfi``, L24) = 100 - 100 / (1 + upper / lower),
                                   IEEE division: 100 where lower = 0 < upper, NaN where both are 0
``rsi_mfi``  float64 14    close t the line the BUY and SELL tests read (L31-L36): the mean of rsi and mf (``math.avg``,
                                   L25) = ``(rsi + mf) / 2``; with ``osc="rsi"`` the RSI itself, a copy of ``rsi``
``e``        float64 0     close t the 5-bar EMA of the close (``ta.ema``, L34, L37; the two calls are the same series),
                                   seeded with the first close
``de``       float64 1     close t the 1-bar change of that EMA (``ta.change``, L34, L37): e[t] - e[t-1]
``p_mom``    bool    15    close t rsi_mfi[t-1] < 66 < rsi_mfi[t], rsi_mfi[t] > 30 and de[t] > 0 (L31-L34), all strict
``n_mom``    bool    14    close t rsi_mfi[t] < 30 and de[t] < 0 (L36-L37): a level test, not a cross
``positive`` bool    15    close t the flag positive (``var``, L8) after L40-L46: True from a ``p_mom`` bar to the next
                                   ``n_mom`` bar; False before the first event
``negative`` bool    14    close t the flag negative (``var``, L9): True from an ``n_mom`` bar to the next ``p_mom`` bar
``BUY``      bool    15    close t positive at t but not at t - 1 (L92-L93 label, L100 alert): the state turns positive
``SELL``     bool    14    close t negative at t but not at t - 1 (L90-L91 label, L101 alert): it turns negative
``ATR30``    float64 29    close t ``ta.atr(30)`` (L52, L55): Wilder's RMA of ``ta.tr(true)`` (bar 0: high - low)
``m``        float64 29    close t min(ATR30 x 0.3, close x 0.003) (L52's ``math.min``; the script writes the factor as
                                   0.3 / 100, the same double), before the delay (a -0.0 operand is below +0.0, as
                                   numpy's ``minimum``)
``Band``     float64 49    close t m[t-20] / 2 * 8 (L52, L55), which is 4 m[t-20] exactly; display
``S``        float64 19    close t the 20-bar ``math.sum`` of BarRange, the bar's high - low (L19, L59); display
``weight``   float64 19    close t ``BarRange / S`` (L59): each bar's range over ITS OWN 20-bar range sum; display
``num``      float64 38    close t the 20-bar sum of close x weight (L60, the method's local ``sum``); display
``tw``       float64 38    close t the 20-bar sum of the weights (L61); display
``rwma``     float64 38    close t ``num / tw`` (L62, L66): the range-weighted average; display
``RWMA``     float64 49+   close t rwma - Band while positive, rwma + Band while negative, NaN otherwise (L70): the
                                   plotted line; NaN before the first event; display
``max``      float64 49+   close t RWMA plus Band (L81): the band's top edge; display
``min``      float64 49+   close t RWMA minus Band (L82): the bottom edge; display
============ ======= ===== ======= ==============================================================================

``KEYS`` are the series of the specification's shared contract (``spec_rmi.md`` section 10), under its names. The
float keys are NaN before their first value and finite from it on, with three exceptions that only the bars decide:
``mf`` (and ``rsi_mfi`` with it) is NaN on a bar where upper = lower = 0 (each of its 14 bars has zero volume or an
unchanged hlc3); ``weight`` is NaN on a bar whose 20-bar range sum is 0 (20 bars with high == low), and then
``num``, ``tw``, ``rwma`` and the display keys after it are NaN for the 20 bars whose windows hold that bar (trap 12);
``RWMA``, ``max`` and ``min`` are NaN until the first event (and until bar 49). In general (L = ``length``, M =
``momentum``): ``dc`` from bar M; ``up``, ``down`` and ``rsi`` from M + L - 1 (M with ``rma_seed="first"``);
``upper``, ``lower`` and ``mf`` from L - 1; ``rsi_mfi`` from the later of the two (from the RSI's own first value
with ``osc="rsi"``); ``e`` from 0 and ``de`` from 1 (4
and 5 with ``ema_seed="sma"``); ``n_mom`` possible from the later of the first values of ``rsi_mfi`` and ``de``,
``p_mom`` one bar after ``rsi_mfi``'s first value (and not before ``de``'s); ``Band`` from 49 (29 with
``band_delay`` "close" or "none"), ``rwma`` from 38 (with ``range_ma="simple"``: ``weight`` from 0, ``num``, ``tw``
and ``rwma`` from 19). No event is possible on bar 0
under any reading (``de`` is na there), so ``BUY`` and ``SELL`` are False on bar 0. ``o`` is checked (same length,
finite) but not read: the script reads the open only to draw candles (L95).

What the script computes on each bar, in its order
--------------------------------------------------
Pine rules (``spec_rmi.md`` section 3; study 1's ``tradeiq_ind`` conventions): ``x[k]`` is the value k bars back, na
on the first k bars; arithmetic with na is na; every comparison with na is false; ``math.max`` / ``math.min`` /
``math.avg`` of na are na. Division is IEEE (x / 0 = +-inf for x != 0, 0 / 0 = na). The arithmetic order is that of
TradingView's "same on pine" reference code, as in the house helpers: ``ta.sma`` adds ``x[i] / length`` from this bar
back, ``math.sum`` adds from this bar back, ``ta.rma`` / ``ta.ema`` update as ``alpha * x + (1 - alpha) * previous``.

0. The two state flags (positive, negative; L8-L9) are ``var`` booleans that start false: set once before bar 0,
   kept from bar to bar.
1. BarRange is the bar's high minus its low (L19).
2. up and down (L21-L22) are Wilder's averages (``ta.rma`` over ``Length`` bars) of the gains max(dc, 0) and of the
   losses -min(dc, 0), dc being the 1-bar change of the close (``ta.change``). That change is na on bar 0, so both
   averages are na until bar 14, where ``pine_rma`` seeds them with the ``pine_sma`` of bars 1-14 (``x[t]/14 +
   x[t-1]/14 + ...`` added from bar 14 back), then ``(1/14) * x + (1 - 1/14) * previous``. The loss -min(dc, 0) is
   -0.0 on a rising bar (trap 2): the averages come out +0.0 and down = 0 holds either way. (Under
   ``rma_seed="first"`` the first loss value is the seed, so a start of rising closes keeps ``down`` at -0.0 until
   the first fall; ``max(-dc, 0)`` would give +0.0 there.)
3. rsi (L23) is 100 if down = 0, else 0 if up = 0, else 100 - 100 / (1 + RS) with RS = up / down: the guard tests
   ``down`` first, so 14 unchanged closes (up = down = 0) give 100. Equal, bit for bit, to study 1's
   ``tradeiq_ind.rsi(close, 14)``.
4. mf (L24) is the MFI of hlc3 over ``Length`` bars (``ta.mfi``), as TradingView's reference ``pine_mfi``: ``upper =
   math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)``, ``lower = math.sum(volume * (ta.change(src) >=
   0.0 ? 0.0 : src), length)``, ``mfi = 100.0 - (100.0 / (1.0 + upper / lower))``. On bar 0 the change is na, both
   comparisons are false and both terms are ``volume * hlc3`` (it reaches only ``mf[13]``: ``rsi`` is na until bar
   14). ``hlc3`` is ``(high + low + close) / 3``, added left to right.
5. rsi_mfi (L25) is the mean of rsi and mf (``math.avg``), ``(rsi + mf) / 2``. Halving is exact, so
   ``rsi / 2 + mf / 2`` is the same double. It is read by L31-L33 and L36 only. (With ``osc="rsi"``, PREREG 6.3's
   RMI-R line, the RSI takes its place there: see the readings.)
6. p_mom (L31-L34) holds where rsi_mfi[t-1] < pmom < rsi_mfi[t], rsi_mfi[t] > nmom and the 5-bar EMA of the close
   rises (de[t] > 0), the four joined by ``and``. Pine v5 evaluates every operand of ``and`` on every bar (lazy
   ``and`` arrives only in v6, trap 9), so the EMA runs on every bar: the script's 5-bar ``ta.ema`` of the close is
   study 1's ``tradeiq_ind.ema`` (alpha 2/6, seeded with the first close; trap 8) and de[t] = e[t] - e[t-1]. The int
   thresholds are compared as floats (66.0, 30.0; trap 14).
7. n_mom (L36-L37) holds where rsi_mfi[t] < nmom and that EMA falls (de[t] < 0): the second EMA call is the same
   series.
8. L40-L46: a ``p_mom`` bar sets positive and clears negative; then an ``n_mom`` bar clears positive and sets
   negative. ``p_mom`` needs rsi_mfi above nmom and ``n_mom`` needs it below nmom, so they never hold together, for
   any inputs or readings, and the order never matters. Computed here in closed form: the state of bar t is the
   side of the latest event at or before t (neither before the first); an ``n_mom`` would win a tie, as the second
   ``if`` does.
9. The signals (L90-L93, L100-L101): BUY where positive holds at t but not at t - 1, SELL the same for negative.
   Both states are False on bar 0 (no event is possible there), so the previous state being na on bar 0 decides
   nothing. After the first signal BUY and SELL strictly alternate; the first one can be of either side. A ``p_mom``
   while the state is already positive, or an ``n_mom`` while it is negative, changes nothing.
10. Display only (nothing above reads it): Band (L51-L55) is the method ``_Band`` called with a length of 30: the
    smaller (``math.min``) of the ATR of that length times 0.3 and the close times the factor 0.3 / 100, taken 20
    bars back, then halved and multiplied by 8. The history operator binds to the ``math.min`` call (trap 11), so
    Band is m[t-20] / 2 * 8; ``ta.atr(30)`` is study 1's ``tradeiq_ind.atr`` (``pine_atr``); 0.3 / 100 is the
    double 0.003.
11. rwma (L58-L66) is the method ``rangeMA`` applied to BarRange with a period of 20: each bar's weight is its range
    over the sum of the ranges in the period (``math.sum``, L59), the method's local ``sum`` adds close x weight over
    the period (L60), ``tw`` adds the weights (L61), and the method returns their ratio, sum over tw (L62). It is
    called once per bar at global scope, so its ``math.sum`` calls run on every bar. Each bar is weighted by its own
    window's range sum (trap 10): this is not ``sum(close * range) / sum(range)``.
12. RWMA (L70) is rwma - Band while positive, rwma + Band while negative, and na otherwise; max and min (L81-L82) are
    RWMA plus and minus Band. The plots (L73-L79, L84-L87, gated by ``filleshow``, L16), the colours (L17-L18, L69,
    L71, L88), the candles (L95-L96) and the labels (L90-L93, drawn at ``max + Band / 2`` and ``min - Band / 2`` on
    the signal bar, at most 500 kept, L5) are not ported.

How it is computed here: every step is a numpy operation over all bars at once, one Pine operation at a time in the
script's order (one rounding per operation, no fused multiply-add). The recursions (the RSI's two Wilder averages, the
EMA and the ATR) are study 1's verified helpers (``tradeiq_ind.rma`` / ``ema`` / ``atr``, ``pine_rma`` / ``pine_ema``
/ ``pine_atr`` order, Python-float loops); the 14- and 20-bar sums are this module's ``_sum`` (numpy, added from this
bar back as ``tradeiq_ind.math_sum`` does, but an na inside a window gives na instead of an error: trap 12). The state
is a closed form (a running index of the latest event). No numba: nothing pays for it, the four recursions are the
only loops (about 60 ms for 77,000 bars, BTC 1H since 2018) and reusing the verified helpers keeps their arithmetic.

Readings (``spec_rmi.md`` section 9): keywords, the default being the script as written
--------------------------------------------------------------------------------------
* ``momentum`` (trap 1, L21-L22): ``1``: the 1-bar change of the close (``ta.change`` at its default length), the
  RSI of 1-bar changes, which is what the script computes despite its name. An integer M > 1 gives the M-bar change
  close[t] - close[t-M] (``ta.change`` with length M), the changes of the classic Relative Momentum Index (another
  indicator); ``dc`` and the RSI then start at bars M and M + L - 1. The MFI is unchanged.
* ``rma_seed`` (trap 3, L21-L22): ``"sma"``: ``pine_rma``, seeded with the SMA of the first L changes (first value
  M + L - 1). ``"first"``: seeded with the first change (first value M): other values in the warm-up and
  start-dependent last bits that fade as ``(1 - 1/L)^k``. Only the RSI's two averages; ``ta.atr(30)`` keeps
  ``pine_rma``.
* ``rsi_formula`` (trap 4, L23): ``"script"``: the guard as written (down = 0 gives 100 before up = 0 gives 0).
  ``"pine_rsi"``: TradingView's reference 100 - 100 / (1 + RS) with RS = up / down, in IEEE: the same but where
  up = down = 0, which gives NaN instead of 100. That needs unchanged closes from the data start: after any nonzero
  change Wilder's averages decay but do not return to 0 (short of underflow, some 10,000 bars without a gain or a
  loss), except with ``length=1``.
* ``mfi_div0`` (trap 5, L24): ``"ieee"``: ``upper / lower`` with lower = 0 < upper is +inf and the MFI is 100.
  ``"na"``: a division by zero gives na (the reading that Pine turns x / 0 into na), so the MFI and ``rsi_mfi`` are
  NaN on such bars (14 bars without a falling hlc3): no event there, and no BUY on the next bar (the previous
  rsi_mfi is na). 0 / 0 is NaN under both. The rule is the platform's, so it holds for every division of the script;
  only the MFI's can meet a zero on real bars (L23's guard never divides by zero, and L59 / L62 divide by zero only
  where the dividend is 0 too), and, composed with ``rsi_formula="pine_rsi"``, L23's ``up / down`` where
  down = 0 < up.
* ``buy_prev_strict`` (trap 6, L31): ``True``: the previous rsi_mfi strictly below pmom. ``False``: at most pmom
  (``<=``), which makes L31-L32 ``ta.crossover(rsi_mfi, pmom)``: a BUY also after a previous value of exactly 66.0.
  The current bar's test stays strict.
* ``sell_test`` (trap 7, L36): ``"level"``: rsi_mfi below nmom, true on every bar below 30 (only the bar where the
  state turns negative is a SELL). ``"cross"``: ``ta.crossunder(rsi_mfi, nmom)`` (the previous rsi_mfi at or above
  nmom and the current one below it) and the falling EMA: a SELL only on a crossing bar whose EMA falls, so later or
  missing SELLs.
* ``ema_seed`` (trap 8, L34, L37): ``"first"``: the house reading (study 1 PREREG 5, ``pine_ema``): ``e`` from bar 0,
  ``de`` from bar 1. ``"sma"``: what TradingView's runtime appears to do: ``e`` na for 4 bars and seeded with the SMA
  of the first 5 closes, ``de`` from bar 5. Both are before the first possible event; the gap between the two shrinks
  by 2/3 a bar.
* ``range_ma`` (trap 10, L58-L62): ``"script"``: the weights of L59. ``"simple"``: L59's weight read as the range
  itself (not over its own window's sum), so that L60-L62 give the 20-bar sum of close x BarRange over the 20-bar
  sum of BarRange: ``weight`` is BarRange, ``num`` and ``tw`` its sums (``tw`` equals ``S``), ``rwma`` their ratio,
  from bar 19. Display only.
* ``band_delay`` (trap 11, L52): ``"min"``: the 20-bar delay applies to the ``math.min`` result. ``"close"``: the
  delay on the close term only, m = min(ATR30 x 0.3, close[t-20] x 0.003) and Band = m / 2 * 8. ``"none"``: no
  delay, Band = m / 2 * 8 with the script's ``m``. Display only.
* ``osc`` (not a trap of the specification: the line of PREREG 6.3's RMI-R rows, "RSI(14) alone in place of x", the
  "RSI-only reading" of PREREG 5.6; does volume help?): ``"rsi_mfi"``: the script's line, L25's mean of the RSI and
  the MFI. ``"rsi"``: the RSI in place of that mean wherever the script reads it, and only there: the BUY test
  (L31-L33: the previous and the current value against pmom, the current one against nmom) and the SELL test (L36:
  below nmom). The levels, the strictness of both tests (traps 6 and 7, with their readings), the EMA's direction
  (L34, L37) and the state (L40-L46) are unchanged. The key ``rsi_mfi`` is then that line, a copy of ``rsi`` (bit for
  bit), so that the events are ``events(rsi_mfi, de)`` under every reading. Everything else is the script's: L24's
  MFI is still computed (``tp``, ``upper``, ``lower`` and ``mf`` do not change) and read by nothing, and ``v`` is
  still required. The RSI is L21-L23's (study 1's ``tradeiq_ind.rsi(close, 14)`` bit for bit, the RSI of the O50
  filter), under whatever ``momentum``, ``rma_seed`` and ``rsi_formula`` say. So no event reads volume: a
  zero-volume stretch, a window with both money flows 0 and the volume source change no event, and ``mfi_div0``
  reaches the line only through L23's division under ``rsi_formula="pine_rsi"``. The line exists from the RSI's first
  value: bar M + L - 1 (14), the same bar as the mean's, and bar M (1) instead of L - 1 (13) with
  ``rma_seed="first"``. Composed with ``momentum`` = M > 1 it is the classic Relative Momentum Index (no row uses
  that).

The readings compose: each keyword changes only its own step, except ``mfi_div0``, whose division rule holds
wherever the script divides. ``osc`` changes which line L31-L36 read: the key ``rsi_mfi``, the events and the
state, and through the state the plotted line (L70, L81-L82).

Not readings (the script is unambiguous; each is guarded by a test, no keyword): the -0.0 of trap 2 (floats are
compared with ``==``); every operand of ``and`` is evaluated on every bar (trap 9: Pine v5; a v6-style lazy EMA would
skip bars); a zero range sum gives na in the windows that hold it (trap 12, IEEE 0 / 0); both states start false, so
before the first event there is no line and the candles are red, and the first signal can be a SELL (trap 13); int
thresholds compared as floats (trap 14); the labels sit on the signal bar (trap 15); no ``ta.supertrend``, pivots,
``request.security`` or higher timeframe (trap 16). A zero hlc3 change adds to neither MFI sum, both terms count on bar
0, and the sums add from this bar back (trap 5, ``pine_mfi`` and the house order).

What is known when (no look-ahead)
----------------------------------
Every value of bar t uses bars 0..t only and is final at the close of bar t: the RSI reads the closes, the MFI the
hlc3 and volumes of bars t-13..t, the EMA the closes, the events ``rsi_mfi`` of t and t-1, the band ``m`` of t-20 (a
lag, not a look-ahead). No ``request.security``, no pivots, no offsets, no ``barstate`` branch: nothing repaints on
closed bars. (On TradingView's realtime bar the ``var`` state is rolled back before each tick, so a BUY or SELL can
appear and vanish inside the live bar; on closed bars it never changes.) Removing the bars after t changes nothing up
to t (tested).

The data start matters only for a while: the state is set by the latest event; the RSI's averages forget their seed
as (13/14)^k (below 1e-16 relative after about 500 bars), the EMA as (2/3)^k (about 90 bars) and ``ta.atr(30)`` (display
only) as (29/30)^k (about 1,100 bars); the sums are exact windows. Run from the data start, with at least 500 bars
before the first scored bar.

Data: ``v`` is the volume of the chart bars: Exness tick volume for gold, Binance BTCUSDT spot volume for BTC
(``Context3.volume``, study 2's ``Context.volume`` on the shim's markets; an hour without a kline has volume 0 and adds
nothing to either sum), Exness BTC tick volume as a sensitivity (``Context3.volume(tf, "tick")``). NaN, infinite or
negative volumes are refused. With ``osc="rsi"`` the volume is still required (L24 still computes the MFI), but no
event reads it.
"""

from __future__ import annotations

import math
import numbers
from typing import Dict, Tuple

import numpy as np

from . import tradeiq_ind as I

__all__ = ["KEYS", "FLOAT_KEYS", "BOOL_KEYS", "DEFAULTS", "READINGS", "CHOICES", "EMA_LEN", "ATR_LEN", "ATR_FACTOR",
           "CLOSE_FRAC", "BAND_DELAY", "RANGE_LEN", "mfi", "range_weighted_ma", "events", "rmi"]

NAN = math.nan

KEYS = ("dc", "up", "down", "rsi", "tp", "upper", "lower", "mf", "rsi_mfi",
        "e", "de", "p_mom", "n_mom", "positive", "negative", "BUY", "SELL",
        "ATR30", "m", "Band", "S", "weight", "num", "tw", "rwma", "RWMA", "max", "min")
BOOL_KEYS = ("p_mom", "n_mom", "positive", "negative", "BUY", "SELL")
FLOAT_KEYS = tuple(k for k in KEYS if k not in BOOL_KEYS)

DEFAULTS = {                       # the script's inputs that compute (line of each input)
    "length": 14,                  # L13 "RMI Length" (the RSI's two averages and the MFI)
    "pmom": 66,                    # L14 "Positive above"
    "nmom": 30,                    # L15 "Negative below"
}
# L16-L18 (filleshow, bull, bear) are display inputs; no input has a minimum or a maximum.

READINGS = {                       # spec_rmi.md section 9; the default is the script as written
    "momentum": 1,                 # trap 1: 1-bar changes of the close (1) or M-bar changes (M), the classic RMI's
    "rma_seed": "sma",             # trap 3: pine_rma's SMA seed ("sma") or the first change ("first")
    "rsi_formula": "script",       # trap 4: L23's guard ("script") or the reference pine_rsi in IEEE ("pine_rsi")
    "mfi_div0": "ieee",            # trap 5: upper / lower with lower = 0 is +inf ("ieee") or na ("na")
    "buy_prev_strict": True,       # trap 6: previous rsi_mfi below pmom (True) or at most pmom (False: ta.crossover)
    "sell_test": "level",          # trap 7: rsi_mfi below nmom ("level") or ta.crossunder(rsi_mfi, nmom) ("cross")
    "ema_seed": "first",           # trap 8: ta.ema seeded with the first close ("first") or its SMA ("sma")
    "range_ma": "script",          # trap 10: L59-L62's weights ("script") or sum(close*range)/sum(range) ("simple")
    "band_delay": "min",           # trap 11: the min 20 bars back ("min"), the close term only ("close"), none ("none")
    "osc": "rsi_mfi",              # PREREG 6.3's RMI-R: the line L31-L36 read, L25's mean ("rsi_mfi") or RSI ("rsi")
}

CHOICES = {
    "rma_seed": ("sma", "first"),
    "rsi_formula": ("script", "pine_rsi"),
    "mfi_div0": ("ieee", "na"),
    "sell_test": ("level", "cross"),
    "ema_seed": ("first", "sma"),
    "range_ma": ("script", "simple"),
    "band_delay": ("min", "close", "none"),
    "osc": ("rsi_mfi", "rsi"),
}

# the constants of the script (not inputs)
EMA_LEN = 5                        # L34, L37: the 5-bar ta.ema of the close
ATR_LEN = 30                       # L55: _Band is called with 30, the length of its ta.atr (L52)
ATR_FACTOR = 0.3                   # L52: the ATR term is the ATR times 0.3
CLOSE_FRAC = 0.3 / 100             # L52: the close term's factor, written 0.3 / 100; the double 0.003
BAND_DELAY = 20                    # L52: the min is read 20 bars back
RANGE_LEN = 20                     # L66: the period of rangeMA on BarRange


# ───────────────────────────── input checks ─────────────────────────────

def _series(x, name: str) -> np.ndarray:
    a = np.array(x, dtype=np.float64)              # a copy: the caller's array is never modified
    if a.ndim != 1:
        raise ValueError(f"{name}: a 1-D series is expected, got shape {a.shape}")
    return a


def _integer(x, name: str, lo=None) -> int:
    """An ``input.int``: an integer (an integral float such as 14.0 is accepted, a bool is not), at least ``lo``."""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, numbers.Real):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    f = float(x)
    if not (math.isfinite(f) and f.is_integer()):
        raise ValueError(f"{name}: an integer is expected, got {x!r}")
    if lo is not None and f < lo:
        raise ValueError(f"{name}: an integer >= {lo} is expected, got {x!r}")
    return int(f)


def _flag(x, name: str) -> bool:
    if not isinstance(x, (bool, np.bool_)):
        raise ValueError(f"{name}: True or False is expected, got {x!r}")
    return bool(x)


def _choice(x, name: str) -> str:
    opts = CHOICES[name]
    if not (isinstance(x, str) and x in opts):
        raise ValueError(f"{name}: one of {opts} is expected, got {x!r}")
    return x


# ───────────────────────────── Pine primitives ─────────────────────────────

def _sum(x: np.ndarray, length: int) -> np.ndarray:
    """``math.sum(x, length)``: the sum of the last ``length`` values, added from this bar back (``x[t] + x[t-1] +
    ...``, starting from 0.0, as ``tradeiq_ind.math_sum``); na until ``length`` values exist, and na for every window
    that holds an na (the arithmetic with na; ``tradeiq_ind.math_sum`` refuses an na inside the series instead)."""
    out = np.full(len(x), NAN)
    k = len(x) - length + 1                        # bars with a full window: length - 1 .. len - 1
    if k > 0:
        acc = np.zeros(k)
        for i in range(length):                    # x[t - i] for every bar t with a full window
            acc = acc + x[length - 1 - i:len(x) - i]
        out[length - 1:] = acc
    return out


def _rma_first(x: np.ndarray, length: int) -> np.ndarray:
    """The reading ``rma_seed="first"``: Wilder's update ``alpha * x + (1 - alpha) * previous`` (alpha = 1 / length,
    the order of ``tradeiq_ind.rma``) seeded with the first non-na value instead of the SMA of the first ``length``
    values; na before it. The series holds leading na only (the changes of complete bars)."""
    out = np.full(len(x), NAN)
    ok = np.flatnonzero(~np.isnan(x))
    if ok.size:
        f = int(ok[0])
        alpha = 1.0 / length
        beta = 1.0 - alpha
        prev = float(x[f])
        res = [prev]
        for v in x[f + 1:].tolist():
            prev = alpha * v + beta * prev
            res.append(prev)
        out[f:] = res
    return out


def _div(a, b, div0: str) -> np.ndarray:
    """``a / b`` elementwise: IEEE (``"ieee"``: x / 0 = +-inf for x != 0, 0 / 0 = na) or, under the reading
    ``mfi_div0="na"``, na wherever the divisor is 0 (Pine turning x / 0 into na, a rule of every division)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        q = np.asarray(a, np.float64) / b
    if div0 == "na":
        q = np.where(b == 0.0, NAN, q)
    return q


def _rsi(up: np.ndarray, down: np.ndarray, formula: str, div0: str = "ieee") -> np.ndarray:
    """L23 (``"script"``): 100 if down = 0, else 0 if up = 0, else 100 - 100 / (1 + RS) with RS = up / down;
    ``"pine_rsi"``: the reference's 100 - 100 / (1 + RS) without the guard, which divides by zero where down = 0
    (+inf and 100 in IEEE, na under ``div0="na"``; the script's guard never divides by zero). A comparison with na is
    false, so na averages give na."""
    r = 100.0 - _div(100.0, 1.0 + _div(up, down, div0), div0)
    if formula == "pine_rsi":
        return r
    return np.where(down == 0.0, 100.0, np.where(up == 0.0, 0.0, r))


def mfi(src, volume, length: int = 14, div0: str = "ieee") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    ``ta.mfi(src, length)`` with the chart's ``volume``, as TradingView's reference ``pine_mfi``:

        upper = math.sum(volume * (ta.change(src) <= 0.0 ? 0.0 : src), length)
        lower = math.sum(volume * (ta.change(src) >= 0.0 ? 0.0 : src), length)
        mfi   = 100.0 - (100.0 / (1.0 + upper / lower))

    Returns ``(upper, lower, mfi)``, float64 arrays of ``len(src)``. A zero change adds to neither sum; where the change
    is na (bar 0, or an na source) both comparisons are false and both terms are ``volume * src``. The sums add from
    this bar back (``_sum``); the first value is at bar ``length - 1``. ``div0="ieee"``: lower = 0 < upper gives
    +inf and 100, 0 / 0 gives NaN; ``div0="na"``: every division by zero gives NaN (the reading of trap 5). The
    volume is taken as given (``rmi`` checks it).
    """
    s = _series(src, "src")
    vol = _series(volume, "volume")
    if len(vol) != len(s):
        raise ValueError(f"volume: {len(vol)} values against {len(s)}")
    n = _integer(length, "length", 1)
    if div0 not in CHOICES["mfi_div0"]:
        raise ValueError(f"div0: one of {CHOICES['mfi_div0']} is expected, got {div0!r}")
    d = s - I.hist(s, 1)                                               # ta.change(src)
    with np.errstate(invalid="ignore"):
        pos = vol * np.where(d <= 0.0, 0.0, s)                         # na <= 0 is false: the term counts
        neg = vol * np.where(d >= 0.0, 0.0, s)
    upper = _sum(pos, n)
    lower = _sum(neg, n)
    mf = 100.0 - _div(100.0, 1.0 + _div(upper, lower, div0), div0)
    return upper, lower, mf


def range_weighted_ma(bar_range, close, length: int = RANGE_LEN, form: str = "script", div0: str = "ieee"):
    """
    The script's method ``rangeMA`` (L58-L62) on every bar, ``bar_range`` and ``length`` being its ``Range`` and
    ``Prd``: ``S`` is the sum of the last ``length`` ranges (``math.sum``), ``weight`` each range over its ``S``
    (L59), ``num`` the window sum of close x weight (L60), ``tw`` the window sum of the weights (L61), and ``rwma =
    num / tw`` (L62). Returns ``(S, weight, num, tw, rwma)``. ``form="simple"`` (the reading of trap 10) takes L59's
    weight as the range itself: L60-L62 then give the simple ratio of the window sums of close x range and of the
    ranges (``tw`` is ``S`` bit for bit, from bar ``length - 1``). A window sum of 0 makes the weight 0 / 0 = NaN
    (trap 12), and every later sum that holds it NaN. ``div0`` is the division reading of ``rmi``'s ``mfi_div0``.
    """
    r = _series(bar_range, "bar_range")
    c = _series(close, "close")
    if len(r) != len(c):
        raise ValueError(f"close: {len(c)} values against {len(r)}")
    n = _integer(length, "length", 1)
    if form not in CHOICES["range_ma"]:
        raise ValueError(f"form: one of {CHOICES['range_ma']} is expected, got {form!r}")
    if div0 not in CHOICES["mfi_div0"]:
        raise ValueError(f"div0: one of {CHOICES['mfi_div0']} is expected, got {div0!r}")
    with np.errstate(divide="ignore", invalid="ignore"):
        S = _sum(r, n)                                                 # L59: the window's range sum
        weight = _div(r, S, div0) if form == "script" else r.copy()   # L59 (trap 10: Range itself)
        num = _sum(c * weight, n)                                      # L60
        tw = _sum(weight, n)                                           # L61
        rw = _div(num, tw, div0)                                       # L62
    return S, weight, num, tw, rw


def events(rsi_mfi, de, pmom: int = 66, nmom: int = 30, buy_prev_strict: bool = True,
           sell_test: str = "level") -> Dict[str, np.ndarray]:
    """
    L31-L46 and the signals (L90-L93, L100-L101) on given series ``rsi_mfi`` and ``de`` (NaN for na), one value per
    bar: a dict of bool arrays ``p_mom``, ``n_mom``, ``positive``, ``negative``, ``BUY``, ``SELL`` (``rmi`` uses it;
    it is public so that the event logic can be tested on exact values). ``pmom`` / ``nmom`` are integers, compared
    as floats; ``buy_prev_strict`` and ``sell_test`` are the readings of traps 6 and 7.
    """
    x = _series(rsi_mfi, "rsi_mfi")
    d = _series(de, "de")
    n = len(x)
    if len(d) != n:
        raise ValueError(f"de: {len(d)} values against {n}")
    pm = float(_integer(pmom, "pmom"))
    nm = float(_integer(nmom, "nmom"))
    strict = _flag(buy_prev_strict, "buy_prev_strict")
    sell_test = _choice(sell_test, "sell_test")
    x1 = I.hist(x, 1)                                                  # rsi_mfi one bar back
    with np.errstate(invalid="ignore"):
        prev = (x1 < pm) if strict else (x1 <= pm)                     # L31
        p_mom = prev & (x > pm) & (x > nm) & (d > 0.0)                 # L31-L34
        n_mom = (x < nm) & (d < 0.0)                                   # L36-L37
        if sell_test == "cross":
            n_mom = n_mom & (x1 >= nm)                                 # ta.crossunder(rsi_mfi, nmom)
    # L40-L46: the state is the side of the latest event (an n_mom wins a tie, as the second `if` would)
    side = np.where(n_mom, -1, np.where(p_mom, 1, 0)).astype(np.int8)
    last = np.maximum.accumulate(np.where(side != 0, np.arange(n), -1))
    state = np.where(last >= 0, side[np.maximum(last, 0)], 0)
    positive = state == 1
    negative = state == -1
    BUY = positive.copy()
    SELL = negative.copy()
    BUY[1:] &= ~positive[:-1]                                          # L92, L100: positive now, not on the bar before
    SELL[1:] &= ~negative[:-1]                                         # L90, L101
    return {"p_mom": p_mom, "n_mom": n_mom, "positive": positive, "negative": negative, "BUY": BUY, "SELL": SELL}


# ───────────────────────────── the indicator ─────────────────────────────

def rmi(o, h, l, c, v=None, *, length=14, pmom=66, nmom=30, momentum=1, rma_seed="sma", rsi_formula="script",
        mfi_div0="ieee", buy_prev_strict=True, sell_test="level", ema_seed="first", range_ma="script",
        band_delay="min", osc="rsi_mfi") -> Dict[str, np.ndarray]:
    """
    The RMI Trend Sniper on one chart's bars (bid OHLC and the volume, oldest first, no na), with the script's
    defaults: a dict with the keys ``KEYS`` (the module docstring has each one's definition, first value, source lines
    and the time it is known). ``length``, ``pmom`` and ``nmom`` are the script's inputs (L13-L15); the other keywords
    are the readings of the module docstring, each defaulting to the script as written; ``osc="rsi"`` is the line of
    PREREG 6.3's RMI-R rows (the RSI in place of L25's mean in L31-L36). All of them are keyword-only. ``v`` is
    required (the MFI reads it, also with ``osc="rsi"``); finite and >= 0. Inputs are copied, never modified; ``o`` is
    not read.
    """
    o, h, l, c = (_series(x, k) for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")))
    n = len(c)
    if not len(o) == len(h) == len(l) == n:
        raise ValueError(f"o, h, l, c: series of equal length are expected, got {len(o)}, {len(h)}, {len(l)}, {n}")
    for x, k in ((o, "o"), (h, "h"), (l, "l"), (c, "c")):
        if not np.isfinite(x).all():
            raise ValueError(f"{k}: na or an infinite value at bar {int(np.argmax(~np.isfinite(x)))}; bars are "
                             "expected to be complete")
    if v is None:
        raise ValueError("v: the volume is required: the MFI (L24, ta.mfi) reads it, half of the line (with "
                         "osc='rsi' no event reads it, but L24 still computes the MFI; gold: tick volume; BTC: "
                         "Binance BTCUSDT volume)")
    vol = _series(v, "v")
    if len(vol) != n:
        raise ValueError(f"v: {len(vol)} values against {n} bars")
    if not np.isfinite(vol).all():
        raise ValueError(f"v: na or an infinite volume at bar {int(np.argmax(~np.isfinite(vol)))}; an hour without "
                         "a kline has volume 0")
    if (vol < 0.0).any():
        raise ValueError(f"v: a negative volume at bar {int(np.argmax(vol < 0.0))}")
    L = _integer(length, "length", 1)
    M = _integer(momentum, "momentum", 1)
    pm = _integer(pmom, "pmom")
    nm = _integer(nmom, "nmom")
    buy_prev_strict = _flag(buy_prev_strict, "buy_prev_strict")
    rma_seed, rsi_formula, mfi_div0, sell_test, ema_seed, range_ma, band_delay, osc = (
        _choice(x, k) for x, k in ((rma_seed, "rma_seed"), (rsi_formula, "rsi_formula"), (mfi_div0, "mfi_div0"),
                                   (sell_test, "sell_test"), (ema_seed, "ema_seed"), (range_ma, "range_ma"),
                                   (band_delay, "band_delay"), (osc, "osc")))

    bar_range = h - l                                                  # L19
    dc = c - I.hist(c, M)                                              # L21-L22: the change of the close
    with np.errstate(invalid="ignore"):
        gain = np.maximum(dc, 0.0)                                     # math.max(na, 0) is na
        loss = -np.minimum(dc, 0.0)                                    # -0.0 on a rising bar (trap 2)
    if rma_seed == "sma":
        up, down = I.rma(gain, L), I.rma(loss, L)                      # L21-L22 (pine_rma)
    else:
        up, down = _rma_first(gain, L), _rma_first(loss, L)
    rsi = _rsi(up, down, rsi_formula, mfi_div0)                        # L23
    tp = (h + l + c) / 3.0                                             # hlc3
    upper, lower, mf = mfi(tp, vol, L, mfi_div0)                       # L24 (also with osc="rsi": read by nothing)
    if osc == "rsi":                                                   # PREREG 6.3's RMI-R: the RSI in place of L25's
        rsi_mfi = rsi.copy()                                           # mean in L31-L36 (a copy: no shared memory)
    else:
        rsi_mfi = (rsi + mf) / 2.0                                     # L25: the mean of rsi and mf (math.avg)
    e = I.ema(c, EMA_LEN, seed=ema_seed)                               # L34, L37: the 5-bar EMA of the close, every bar
    de = e - I.hist(e, 1)                                              # its 1-bar change
    ev = events(rsi_mfi, de, pm, nm, buy_prev_strict, sell_test)       # L31-L46, L90-L93, L100-L101

    atr30 = I.atr(h, l, c, ATR_LEN)                                    # L52: the method's ta.atr, its len 30 (L55)
    a_term = atr30 * ATR_FACTOR
    c_term = c * CLOSE_FRAC
    if band_delay == "close":                                          # trap 11: the 20-bar delay on the close term
        m = np.minimum(a_term, I.hist(c_term, BAND_DELAY))
    else:
        m = np.minimum(a_term, c_term)                                 # L52's math.min: na if either is na
    core = I.hist(m, BAND_DELAY) if band_delay == "min" else m         # the min 20 bars back (L52)
    band = core / 2.0 * 8.0                                            # halved, then times 8, left to right (L52)
    S, weight, num, tw, rw = range_weighted_ma(bar_range, c, RANGE_LEN, range_ma, mfi_div0)   # L58-L62, L66
    positive, negative = ev["positive"], ev["negative"]
    RWMA = np.where(positive, rw - band, np.where(negative, rw + band, NAN))         # L70
    top = RWMA + band                                                  # L81
    bottom = RWMA - band                                               # L82
    return {
        "dc": dc, "up": up, "down": down, "rsi": rsi, "tp": tp, "upper": upper, "lower": lower, "mf": mf,
        "rsi_mfi": rsi_mfi, "e": e, "de": de,
        "p_mom": ev["p_mom"], "n_mom": ev["n_mom"], "positive": positive, "negative": negative,
        "BUY": ev["BUY"], "SELL": ev["SELL"],
        "ATR30": atr30, "m": m, "Band": band, "S": S, "weight": weight, "num": num, "tw": tw, "rwma": rw,
        "RWMA": RWMA, "max": top, "min": bottom,
    }
