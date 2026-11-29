# Smart Money Breakout Signals (AlgoAlpha): how it was ported, and how the two ports were reconciled

Written 29 Nov 2026, before any rule of study 4 was run for profit or loss. This is for a reader who trades but does
not read Pine Script, TradingView's language. Everything below is about indicator values and event counts. No SMB
rule has been run and no profit or loss has been computed. Every count here comes from `dv` (2021-01-01 to
2026-11-13) only, as PREREG 3.4 requires. The script's own statistics table (its target "win rates") was not computed
or printed on any window (PREREG 5.6). Its counters were only compared between the two ports for equality.

- **The code:** `backtesting/research/tradeiq3_ind_smb.py` (port A, the production module).
- **The second port:** `tests/tradeiq3_oracle_smb.py` (port B, kept as the oracle).
- **The tests:**
  - `tests/test_tradeiq3_ind_smb.py`: the reconciliation;
  - `tests/test_tradeiq3_ind_smb_a.py` and `tests/test_tradeiq3_ind_smb_b.py`: each port's own tests.
- **The plan:** `PREREG.md` section 6.6 (the SMB rows and the plan's levels SMB-X), 5.6 (the ports), 3.1 and 3.4
  (the windows, and what may be printed here), 3.5 (the warm-up rule), reading 22 (update before the test, a newer
  swing replaces the level, the range window leaves out the swing bar) and reading 14 (strict pivot ties).
- **The spec:** `survey/spec_smb.md` ("trap N" below is a row of its section 8, H1-H6 its hand tests).
- **The script:** "Smart Money Breakout Signals [AlgoAlpha]", Pine v6, MPL-2.0, © AlgoAlpha. It is the owner's copy
  `AlgoAlpha Smart Money Breakout Indicator.rtf` (sha256 `84b4b47f...d981`, as in the spec). Line numbers (L..) are
  those of its plain-text conversion (`textutil -convert txt`, 290 lines). It is third-party code: cited here, never
  copied, and not in this repository.
- **The key** is `smb`.

**The bottom line.**
- Two ports were written from the script and the spec, without seeing each other's code.
- The bars are the 1H, 4H and 1D bars of XAUUSDm and BTCUSDm, from each data start (gold 2016-01-03, BTC 2018-01-01)
  to 2026-11-13. On them the two ports give the same numbers, bit for bit, on all 32 outputs and on every bar.
  - That holds under the script's own readings and under each of the 14 alternative values of the 11 readings
    both ports share. It also holds with 'Wicks', with CHoCH off, in four combinations, and with swing sizes 10 and
    50.
  - No tolerance was needed anywhere.
- With the script's defaults the two drafts already agreed: neither fix touches the code path of the defaults.
- The reconciliation found two mismatches, both in alternative readings (section 5). Neither moves a signal.
  - **Trap 3** ("testing first"): port A was wrong and is fixed. The choice touches one signal on `dv`, and only
    under that non-default reading.
  - **Trap 4** ("keeping the highest", on an exact tie): port B was wrong and is fixed. No such tie occurs on any bar
    of the six series.
- Signals a year on `dv`: gold 65.5 / 17.6 / 3.1 (1H / 4H / 1D), BTC 97.2 / 26.6 / 4.3.
  - On 4H a signal comes a median 46 (gold) and 49.5 (BTC) bars after the swing it breaks, and never fewer than 26.
  - That is about 8 days, of which 25 bars (about 4 days) are the confirmation delay.
- Three readings cannot change anything on these bars, because the data never test them on `dv` (section 4):
  - the inclusive break (trap 6): no close sits exactly on an armed level;
  - the labels' tie rule (trap 14): no swing equals its side's level;
  - the position's end on every signal bar (trap 10): no signal bar follows another.
- The tie readings of the pivots (trap 1) change nothing on `dv` either: the one tie of the six series lies before
  it.
- The house pivot helper (study 2's `tradeiq2_ind_wyckoff.pivots`) gives the same swings on every bar. The test is
  sharp: it catches each of 20 deliberate misreadings of the two ports (section 3).

## 1. What the script computes

All settings are the script's defaults (L6-L8). Nothing is tuned.
- **Market Structure Time-Horizon:** 25 bars.
- **BOS Confirmation Type:** "Candle Close".
- **Show CHoCH:** on.

About 75 statements of the 290 lines compute anything (L13-L55, L58, L60-L61, L67-L68, L73-L74, L76-L87, L92-L106,
L112-L121, L127-L148 and L191-L193). The rest draw lines, labels, target lines, bar colours and the table, or raise alerts.

1. **Swings (L13-L14).** A swing high is a bar whose high is strictly above the highs of the 25 bars before it and of
   the 25 bars after it. A swing low is the mirror image with the lows.
   - The script learns of a swing only at the close of the 25th bar after it (the "confirmation bar") and uses it
     from there on. So a swing is always at least 25 bars old when it is used.
   - There is no swing before bar 50: the test needs 51 bars.
2. **The armed level (L26-L45).** The last confirmed swing high is the bullish level, and the last swing low the
   bearish one.
   - Each new swing replaces the level of its side and arms it. It does so even when the old level was never
     broken, and even when the new swing is lower (for highs).
   - The script also labels each swing high HH or LH against the level it replaces (an equal one counts as HH), and
     each swing low HL or LL. Nothing reads these labels.
3. **The signals (L46-L55).** A **bullish signal** is a close strictly above the armed swing-high level. The level
   is then disarmed, so it breaks only once. The **bearish signal** is the mirror image, a close strictly below the
   armed swing-low level.
   - On a bar that confirms a new swing, the swing replaces the level *before* the test. A close above the old level
     on that bar is then tested against the new, higher level, and the break is lost.
   - The confirmation bar can never break its own swing. Its high is below the swing high by definition, and so is
     its close.
   - Under "Candle Close" no bar can break both sides. Under "Wicks" (the high above, the low below) an outside bar
     can.
4. **The label (L60-L74).** "CHoCH" when the previous signal was of the other side, else "BOS"; the first signal is
   a BOS. The label is text only: both are the same signal.
5. **The span and range (L68, L74, L76-L78).**
   - The span is the number of bars from the broken swing's bar to the signal bar.
   - The range is the highest high minus the lowest low over the bars *after* the swing bar, up to and including the
     signal bar. The swing bar itself is left out.
   - dist = range / 3.
6. **The script's targets and stop (L97-L125).** All are measured from the broken level L, not from the close. For a
   bullish signal:
   - TP = L + dist (the far target);
   - TP1 = L + (dist × 2) / 3;
   - TP2 = L + (dist × 1) / 3;
   - SL = L − dist / 1.

   A bearish signal mirrors this. Note the names: TP is the farthest level, TP2 the nearest. These are exactly the
   plan's SMB-X levels (PREREG 6.6), computed in the same order. They are held until the next signal and are 0.0
   before the first one (the script's starting value, not "missing").
7. **The script's own position and counters (L127-L148).** These feed only the statistics table.
   - The position starts at each signal and ends on a later bar that reaches TP or SL. It is not ended on its own
     signal bar, unless that bar comes right after another signal bar.
   - Counters record how often TP, TP1 and TP2 were reached. They count the signal bar's own high or low, which
     happen before the close that made the signal (trap 9).
   - No rule of the plan reads them. They are ported literally, compared between the ports, and never counted here.

**Timing.**
- A signal is decided at its bar's close, with a level confirmed at least one bar earlier, and never changes
  afterwards.
- On TradingView the BOS line and its label are drawn back in time, from the swing bar to the signal bar, but only
  once the break has happened. The line is solid and the three target lines are dashed (L64, L70, L107-L109,
  L122-L124). This confirms PREREG 8.4's note on the video's "dashed line".
- `alert()` (L66, L72) fires intrabar on the live bar. Closed bars, which are all this study uses, are final.
- Removing later bars changes no earlier value (tested on real and synthetic bars).

## 2. The contract

Both ports: `smb(o, h, l, c, v=None, *, swing_size=25, bos_conf_type="Candle Close", choch=True, **readings)`.
- **The return value.** A dict with exactly the keys below, in this order. Each key is a numpy array with one value
  per bar, the value at that bar's close. It is NaN where Pine has na.
- **Inputs.** `o` and `v` are checked for length (and `o` for being finite) but never read. The inputs and readings
  are keyword-only. A bad value raises `ValueError` and an unknown keyword `TypeError`, alike in both ports.
- **The first values below** are for L = 25.

| Key | dtype | Value at the close of bar t (script lines) | First value |
|---|---|---|---|
| `piv_hi`, `piv_lo` | float64 | the swing high (low) confirmed on this bar, i.e. bar t − 25's high (low) (L13-L14); NaN on other bars | bar 50 at the earliest |
| `hh`, `lh`, `hl`, `ll` | bool | the label of a swing confirmed on this bar (L21-L42); the first swing of each side is LH / LL | — |
| `prev_swing` | int8 | 2 HH, 1 LH, −1 HL, −2 LL: the last label set (L25) | 0 |
| `prev_high`, `prev_low` | float64 | the armed level of each side (L15-L16, L33, L43), kept after its break | NaN until the first swing |
| `prev_high_index`, `prev_low_index` | float64 | the bar index of that swing (an integer; float so it can hold NaN) | NaN until the first swing |
| `high_active`, `low_active` | bool | the level is armed (L19-L20, L34, L44, L52, L55) | false |
| `high_broken`, `low_broken` | bool | **the Bullish / Bearish Signal** (L50-L55; the shapes of L170-L171, the alerts of L289-L290) | bar 51 at the earliest |
| `high_choch`, `low_choch` | bool | the signal's label reads CHoCH (L65, L71) | — |
| `prev_breakout_dir` | int8 | +1 / −1, the side of the last signal (L60, L67, L73) | 0 |
| `length` | int64 | the span on a signal bar (L68, L74), 0 elsewhere | — |
| `range`, `dist` | float64 | the script's `v` (L77) and `dist` (L78): on other bars x = 1, so high − low | bar 0 |
| `tp`, `tp1`, `tp2`, `sl` | float64 | the latest signal's targets and stop (L84-L87, L103-L106, L118-L121) | 0.0 |
| `active`, `active1`, `active2` | int8 | the script's position and its two target trackers (L81-L83, L98-L100, L113-L115, L129-L148) | 0 |
| `total`, `tp1s`, `tp2s`, `tp3s` | int64 | the table's counters (L92-L95, L102, L117, L127-L143), from the first bar | 0 |

**The readings.** Each is a keyword argument whose default is the script as written. The two ports name them
differently; the reconciliation maps one onto the other (`READING_NAMES` in the test):

| Trap | Port A | Port B | Alternative values (port A / port B) |
|---|---|---|---|
| 1 | `ties` | `ties` | "left", "right", "both" |
| 2 | `pivot_bar` | `pivot_at` | "candidate" / "pivot" (look-ahead) |
| 3 | `order` | `order` | "test_first" / "test" |
| 4 | `replace` | `replace` | "extreme"; "when_broken" / "first" |
| 5 | `rearm` | `rearm` | "pullback" / True |
| 6 | `break_cmp` | `break_strict` | "inclusive" / False |
| 7 | `range_window` | `window` | "with_swing" |
| 7 | `range_src` | `range_src` | "close" |
| 8 | `level_arith` | `level_ops` | "fractions" / "factor" |
| 10 | `position_end` | `end_test` | "skip_signal_bar" / "always_skip" |
| 14 | `swing_eq` | `equal_label` | "lower" |

Port B also has `stats` (trap 9): "trade" reads the table as trade win rates. Port A has no counterpart. The
reading is outside the shared contract; its default is the script, and its alternative changes only the trackers
and counters, which no rule reads. Port A also exports `pivots` (the swings, equal to the house helper) and `stats`
(the last bar's table). Port B exports `breaks` (the event table) and `stats_table`.

## 3. What was compared, and how

- **The bars.**
  - `tradeiq2_market.load(symbol, end="2026-11-13")`, whose end is exclusive, then `Context(mk).bars(tf)`. The last
    M1 bar read is 2026-11-12 23:59, so nothing at or after 2026-11-13 00:00 UTC was loaded (PREREG 3.3).
  - Gold from 2016-01-03 23:00 (its 2016 warm-up months), BTC from 2018-01-01 00:00. That is 63,998 / 17,297 / 2,796
    gold and 77,495 / 19,390 / 3,233 BTC bars (1H / 4H / 1D), all complete.
  - The script reads no volume. The tick volume, passed as `v`, changes no bit; neither does BTC's Binance volume
    (`Context.volume`).
- **What had to agree.**
  - All 32 outputs on every bar: floats by their 64 bits (so 0.0 and −0.0 differ) with NaN on the same bars; bools
    and integers exactly.
  - This under the script's readings and again under each of the 14 alternative values. It also covers 'Wicks',
    CHoCH off, four combinations of readings and swing sizes 10 and 50.
  - The event table: bar, open and close time, side, close, level, swing bar, span, label, range and the four levels.
  - The `dv` counts of sections 4 and 6, recorded in the test as constants for both ports.
  - A cut of the bars at 2021-01-01 (no look-ahead), and a start at 2020-01-01 (trap 15, section 4).
- **Synthetic bars** in the test file. In all, about 16,000 comparisons, all bit for bit:
  - the spec's hand tests H1-H6 and seven more hand paths for the traps, each also upside down. Each runs under every
    reading, both break types and three swing sizes;
  - 1,200 random series of five kinds, with random swing sizes, break types and readings, and lengths from 0 to
    1,500 bars. The kinds are walks, trends, flat runs with zero ranges, gaps and outside bars, on fine and coarse
    price grids, where equal highs, lows and closes are common;
  - all 6,144 combinations of the readings' values, on two series;
  - every series of 0 to 4L + 5 bars for L = 1, 2, 3 and 5;
  - 300 series of bars that are not valid (a close outside its bar, a high below the low). Neither port checks
    validity, so this reaches the branches real bars never reach: a level broken on its own confirmation bar, both
    sides broken under "Candle Close", a span of 0;
  - prices through zero with zeros of both signs, prices near 1e-310 and 1e308 (a range that overflows to infinity);
  - an open and a volume (NaN included) that are never read.
- **Every call of both ports' own tests** (in scratch). Each call to `smb` in one port's own tests was also made in
  the other port, with the readings mapped, and compared bit for bit:
  - port A's tests: 1,130 calls; 1,052 equal, 34 refused alike by both, 44 with no counterpart (values the other
    port does not spell);
  - port B's tests: 439 calls; 387 equal, 22 refused alike, 30 with no counterpart (its `stats` reading and bad
    values);
  - no mismatch.
- **In scratch, besides the test file:**
  - 6,400 random runs (every reading alone and a random combination per series), before and after the fixes. They
    showed the two mismatches of section 5 and nothing else;
  - after the fixes, 4,400 harsher runs (bars that are not valid, signed zeros, magnitudes). All agree.
- **Is the test sharp?** The synthetic part of the test file was run against 23 scratch copies of the ports, each
  with one deliberate change.
  - It catches all 20 changes that alter some output, among them:
    - the two drafts' readings of section 5;
    - a strict "extreme" for highs only;
    - an inclusive break test;
    - a swing index off by one;
    - a range window that includes the swing bar;
    - tp1 and tp2 by `dist * (2 / 3)` and `dist * (1 / 3)`;
    - the end test skipped on every signal bar;
    - the counter of TP with `>=`;
    - the bullish block winning a double break;
    - HH only on a strictly higher swing;
    - an equal swing low labelled LL;
    - the trackers reset at the stop;
    - a strict or wick-based pullback re-arm;
    - a range read from the previous bar;
    - CHoCH from the wrong direction;
    - the trigger history set too early;
    - look-ahead pivots one bar short.
  - The other 3 changes alter nothing, so no test can catch them:
    - reading the previous bar's trigger as 0 on bar 0: no signal can occur on bar 0;
    - re-arming before the test: it fires exactly when the test would fail;
    - `dist / 3` for `(dist * 1) / 3`: these are equal in IEEE arithmetic.
- **Speed:** port A takes 6-25 ms for 80,000 bars, port B about 0.6 s. The three test files pass together in about
  90 s (section 9).

## 4. The readings, with what each alternative changes on `dv`

The counts are on `dv`: the harness's decision bars that close after 2021-01-01 00:00 UTC and fill before
2026-11-13 00:00. Gold has 34,626 / 9,368 / 1,512 such bars and BTC 51,235 / 12,815 / 2,136 (1H / 4H / 1D). The script
gives 384 / 103 / 18 signals on gold and 570 / 156 / 25 on BTC there. "Added" and "removed" are signals (bar and
side) that the alternative has and the script does not, or the reverse. "Levels" counts shared signals whose range or
one of the four levels changes. The numbers are gold 1H / 4H / 1D; BTC 1H / 4H / 1D. Both ports give the same counts.

| # | Item (lines) | Reading used | Evidence | The alternative, and what it changes on `dv` |
|---|---|---|---|---|
| 1 | Pivot ties (L13-L14) | Strict on both sides: a swing must beat each of its 50 neighbours | PREREG reading 14; the house helper; TradingView does not document ties | An equal neighbour allowed on the older side ("left"), the newer side ("right") or both: **no change** on any series. The six series hold a single tie (two equal gold 1H lows, January 2020), and it lies before `dv` |
| 2 | The confirmation delay | A swing exists from its confirmation bar on (25 bars late); its index is its own bar | Pine's `ta.pivothigh` on the highs, with 25 bars on each side, returns the value 25 bars back (spec 2) | The swing installed on its own bar, a look-ahead of 25 bars: removes 42 / 15 / 1 and 71 / 17 / 4 signals, adds none, and the shared signals keep their levels. It fails the truncation test, as it should |
| 3 | **Update before the test (L26-L55)** | The new swing replaces the level first. A close beyond the old level on that bar is lost | The statement order of `MS`; PREREG reading 22 | Testing first: **+1 signal on BTC 1H** (2024-03-28 14:00 UTC: a close of 71,497.23 above the old level 71,488.21, on the bar that confirmed the swing 71,656.94), none elsewhere. Its span and levels are those of the new swing (section 5, mismatch 1) |
| 4 | **A newer swing replaces the level (L33, L43)** | Always, even an unbroken one and even a lower one, and it re-arms the side | As written; PREREG reading 22 | "Keeping the highest" (only a swing at or beyond the armed level replaces it): 39 / 18 / 5 and 24 / 14 / 9 signals (+15 / +7 / +2 and +10 / +9 / +3; −360 / −92 / −15 and −556 / −151 / −19); levels 4 / 2 / 0 and 3 / 1 / 0. No swing ever equals its armed level, so the tie rule of section 5 changes nothing. "Keeping the unbroken one": 39 / 18 / 6 and 25 / 14 / 9 (+15 / +7 / +3 and +11 / +9 / +4; −360 / −92 / −15 and −556 / −151 / −20); levels 6 / 2 / 1 and 3 / 1 / 0 |
| 5 | One break per level (L50-L55) | After its break a level stays disarmed until the next swing of its side | As written | Re-armed on any later bar whose close is back at or behind the level: 769 / 184 / 41 and 1,164 / 319 / 41 signals (+385 / +81 / +23 and +594 / +163 / +16), none removed |
| 6 | The strict break (L50, L53) | close > level, close < level | As written | `>=` / `<=`: **no change**. No close sits exactly on an armed level on `dv`. The closest is 0.009 USD on gold 4H (2.8e-6 of the price); on the other series 0.024, 0.395, 0.12, 1.50 and 87.71 USD |
| 7a | The range window (L76-L77) | x = the span, so the window leaves out the swing bar (bars swing + 1 .. t) | PREREG 6.6 and reading 22 | The swing bar included: levels of 6 / 0 / 0 and 12 / 5 / 1 signals change. No signal moves |
| 7b | The range's source (L77) | The one-argument forms of `ta.highest` / `ta.lowest` (the length x alone) read the high and the low | Pine's one-argument forms | The closes: every signal's range and levels change. No signal moves |
| 8 | The levels' arithmetic (L103-L106, L118-L121) | (dist × 2) / 3 and (dist × 1) / 3, then the addition, in IEEE doubles. The stop is dist / 1 (RR = 1, L80), which equals dist exactly | Pine's left-to-right order; PREREG 6.6 | dist × (2 / 3) and dist × (1 / 3): tp1 of 2 BTC 4H signals changes in its last bit, nothing else |
| 9 | The statistics table (L127-L148, L191-L193) | Ported literally: the signal bar's own high and low count, TP can count twice for one signal, and the stop leaves the inner trackers armed | The spec | Read as trade win rates: port B's `stats="trade"`, outside the shared contract. Not counted here (PREREG 3.4) |
| 10 | The position's end (L147) | Not tested on a signal bar that follows a bar without one; tested on a signal bar that follows another | As written (the previous bar's trigger) | Never tested on a signal bar: **no change**. No signal bar follows another on `dv` |
| 11 | Both sides on one bar | Under "Candle Close", impossible with valid bars. Under "Wicks", the bearish block runs second and wins (L112-L125) | As written | — (no bar of `dv` breaks both sides under either type) |
| 12 | CHoCH (L65, L71) | Label text only | As written | CHoCH off: 191 / 38 / 6 and 275 / 81 / 12 labels read BOS instead; the signals are the same |
| 13 | `alert()` (L66, L72) | Intrabar, once per bar, live only | Pine | — |
| 14 | The labels of equal swings (L27, L37) | An equal swing is HH / HL | As written | Equal counts as lower (the Market Structure Dashboard's convention): **no change**. No swing equals its side's level on `dv` |
| 15 | The data start | The study's data start (gold 2016-01-03, BTC 2018-01-01) | PREREG 5.6 | A start at 2019-01-01 or 2020-01-01: the same value of every key on every `dv` bar on all six series. Only the four counters differ, since they count from the first bar (and the swing indexes, which count bars from the first bar given, shift by the offset). On 1H and 4H even a 2020-12-01 start gives the same. On 1D a start from 2020-10-01 on changes levels on `dv`, and on gold from 2020-12-01 on also signals (see section 8) |

The input "Wicks" (an input of the script, not a reading) gives 435 / 112 / 19 and 672 / 178 / 28 signals: bullish
231 / 63 / 11 and 344 / 94 / 16, bearish 204 / 49 / 8 and 328 / 84 / 12. No `dv` bar breaks both sides.

## 5. Mismatches found, and how each was resolved

Both mismatches were found in the first scratch comparison: 400 random series, each under the defaults, each
alternative alone and one random combination (6,400 runs). The defaults and 12 of the 14 alternative values were
already identical. Neither mismatch can occur under the script's defaults.

**Mismatch 1: trap 3's alternative, "testing first" (L26-L58).**
- **What differed.** Take a bar that confirms a new swing high and also closes above the old level. Under "testing
  first" both ports signalled on that bar. Port B then took the signal's span, range and four levels from the new
  swing; port A's draft took them from the old level that broke.
- **Who was right.** Port B, from the script. Testing first means moving the break tests (L46-L55) above the swing
  updates (L26-L45) inside `MS`. Then:
  - the swing update runs after the test, and replaces the level and re-arms it;
  - `MS` returns `prevHigh` and `prevHighIndex` after both blocks (L56);
  - L58 binds them, and the main body reads them for the span (L68) and the levels (L103-L106).

  So the levels are the new swing's, and the span is exactly 25 bars. Port A's reading needs a second change to the
  script: `MS` would have to return the broken level, which L56 does not return.
- **The consequence**, shown by spec H2 in the test. The "long" of such a signal has its levels built on a level the
  close never crossed, and its stop can sit above the breaking close. That is what a port that tested first would
  draw. It is a misreading kept for counts, never a rule.
- **The fix.** Port A's structure loop now reads the level and its swing bar at the end of `MS`, whatever the order,
  as the script's main body does. Port A's own tests (H2 and the adjacent-signal case of H5) and the transcription
  inside them were updated, and port A's docstring states the reading.
- **The effect.** One `dv` signal has its span and levels decided by this choice, and only under the non-default
  reading: BTC 1H, 2024-03-28 14:00 UTC. Its span is 25 bars; port A's draft would have given the old level's span.
  No signal moves.

**Mismatch 2: trap 4's alternative, "keeping the highest", on an equal swing (L33, L43).**
- **What differed.** Take an armed swing-high level and a new swing high exactly equal to it. Port A's draft
  replaced the level with the new swing (its newer bar and index). Port B's draft kept the older one. Lows mirror
  this.
- **Who was right.** Port A, from the script and the spec.
  - The spec describes the script's reading as "a newer swing replaces an unbroken older one ... even if it is
    lower (for highs)". The alternative removes exactly that: a swing that would lower an armed high level (raise an
    armed low one) is refused.
  - Every other swing still replaces the level, as L33-L35 and L43-L45 do in the script. An equal swing does not
    lower the level, so it replaces it. The script itself labels it HH (L27: `>=`).
  - Port B's strict rule changed the script a second time, also on ties.
- **The fix.** Port B's "extreme" now compares with `>=` / `<=`. A tie test was added to both ports' own tests and to
  the reconciliation: a level of 13 at bar 2 and an equal swing at bar 6 give a span of 3, as in the script. The
  draft's rule would have given 7.
- **The effect: none on the study's bars.** No confirmed swing equals its armed level under "extreme" on any bar of
  the six series.

**No other mismatch.** After the two fixes every output is equal bit for bit: on the six real series under every
reading, on every synthetic series, and on every call of both ports' own tests.

**Differences that are not mismatches.**
- **The names of the readings.** The two ports spell them differently (section 2). The test maps one onto the other,
  and each port refuses the other's spelling.
- **Port B's `stats` reading** has no counterpart in port A (section 2).
- **Exports.** Port A exports `pivots` and `stats`; port B exports `breaks`, `stats_table` and its call-site objects.

**A correction to the spec, found by both ports.**
- The spec's H5 says two bullish signals on adjacent bars are "possible after a fresh swing". Under the script's
  order and with valid bars they are not.
  - A side is re-armed only on a bar that confirms a swing, and that bar cannot break its own swing.
  - A swing confirmed on the breaking bar itself would have been the level of that bar's test.
- Two same-side signals in a row (a BOS after a BOS) are common, as PREREG 6.6 says, but never on adjacent bars.
  Adjacent signals are of opposite sides, or they need the "testing first" misreading.
- Both ports test H5 with a bullish signal followed by a bearish one.

## 6. Signal counts per symbol and timeframe on `dv` (2021-01-01 to 2026-11-13)

**The data.**
- The study's bars; values from port A and port B, which are identical.
- The window is the harness's decision bars (section 4), `tradeiq_market.run`'s rule. A signal counts for the UTC
  year of its bar's close (a close at exactly 00:00 on 1 January counts for the year before).
- `dv` spans 5.86 years.
- Counts only: no rule was run and no profit or loss was computed.

| Series | `dv` bars | Swings (high / low) | Signals (bullish / bearish) | A year | CHoCH | Span: min / median / max (bars) | 'Wicks' (bullish / bearish) |
|---|---|---|---|---|---|---|---|
| Gold 1H | 34,626 | 443 / 442 | 206 / 178 | 65.5 | 191 (49.7%) | 26 / 47 / 242 | 231 / 204 |
| Gold 4H | 9,368 | 111 / 112 | 60 / 43 | 17.6 | 38 (36.9%) | 26 / 46 / 176 | 63 / 49 |
| Gold 1D | 1,512 | 21 / 19 | 10 / 8 | 3.1 | 6 (33.3%) | 26 / 43 / 89 | 11 / 8 |
| BTC 1H | 51,235 | 696 / 701 | 293 / 277 | 97.2 | 275 (48.2%) | 26 / 47 / 254 | 344 / 328 |
| BTC 4H | 12,815 | 178 / 174 | 85 / 71 | 26.6 | 81 (51.9%) | 26 / 49.5 / 190 | 94 / 84 |
| BTC 1D | 2,136 | 27 / 28 | 15 / 10 | 4.3 | 12 (48.0%) | 27 / 43 / 121 | 16 / 12 |

**Per year (bullish / bearish; 2026 to 13 November):**

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| Gold 1H | 37 / 32 | 30 / 36 | 35 / 30 | 35 / 24 | 43 / 26 | 26 / 30 |
| Gold 4H | 12 / 7 | 11 / 8 | 10 / 6 | 9 / 7 | 12 / 4 | 6 / 11 |
| Gold 1D | 1 / 2 | 2 / 2 | 2 / 2 | 2 / 0 | 3 / 0 | 0 / 2 |
| BTC 1H | 56 / 50 | 41 / 59 | 54 / 38 | 56 / 40 | 47 / 47 | 39 / 43 |
| BTC 4H | 11 / 13 | 12 / 14 | 15 / 11 | 18 / 9 | 16 / 13 | 13 / 11 |
| BTC 1D | 3 / 0 | 1 / 4 | 3 / 0 | 2 / 1 | 4 / 3 | 2 / 2 |

- **The delay** (PREREG claim 55(b), settled by the code). The span is at least 26 bars on every series, by
  construction: a swing is confirmed 25 bars after it and cannot break on its own confirmation bar. The one minimum
  of 27 (BTC 1D) is a coincidence of that series.
  - On 4H the median is 46 (gold) and 49.5 (BTC) bars, about 7.7 and 8.3 days after the swing.
- **1D is thin.** Gold has 10 bullish and 8 bearish signals in 5.86 years, BTC 15 and 10.
- **What the rules see.** A bullish signal can follow a bullish signal: a newer swing high re-arms the side. Between
  two signals of one side there is always a newer swing of that side. Reading 2 of the plan (same-side signals while
  in a trade are ignored) governs them.

## 7. What may still differ from TradingView

1. **The bars themselves.** The study's bars are built from Exness's tick archive on UTC boundaries, with a short UTC
   day merged into the next. TradingView's 4H and 1D bars for a broker symbol may follow the broker's session, and
   its feed may differ tick by tick. A swing is the extreme of 51 bars, so any bar that differs can move a swing and
   with it every later signal of that side. On 1H the boundaries are the same.
2. **Pivot ties.** `ta.pivothigh` / `ta.pivotlow` do not document ties. The strict reading is the house's. The other
   three change nothing on `dv` (section 4).
3. **A long-unbroken level.** On TradingView the range's window (the one-argument `ta.highest`, with the span as its
   length) can reach far back. Past the automatically sized history buffer the script stops with a runtime error on
   some charts (spec 6). The longest span on `dv` is 254 bars (BTC 1H). The ports have no limit. Signals never depend
   on it; only the levels do.
4. **The chart's first bar** decides the first swings and the counters (trap 15). Any start up to 2020-01-01 gives
   the same `dv` values (section 4).
5. **The live bar.** `alert()` fires intrabar, and an intrabar break can vanish at the close. Closed bars never
   change.
6. **The script's own trade drawing and table** are biased by its use of the signal bar's own high and low (trap 9).
   The plan's SMB-X rows use the levels only, from the fill on (PREREG 4).

## 8. Readings that add to the plan (proposed entries for `DEVIATIONS.md`)

Nothing here changes an eligible row: every default is the script as written and matches PREREG 6.6 and reading 22.
The plan's SMB-X levels are the ports' `tp`, `tp1`, `tp2` and `sl` on the signal bar, computed in the plan's order.

1. **Two non-default readings, settled at the reconciliation (section 5).** "Testing first" takes the span and
   levels from the swing `MS` returns. "Keeping the highest" takes an equal swing. Both are sensitivity counts only
   (section 4) and never a rule. The plan is silent on them, so they are logged for the record.
2. **SMB's warm-up is longer than its first swing (PREREG 3.5).** The plan's warm-up table gives SMB W = 50: the
   first confirmable swing. But the state carries the last swing of each side until a newer one replaces it.
   - On 1D that can be months, so a start 50 bars before a window does not fix the window's levels.
   - A gold 1D start on 2020-10-01 (65 bars before `dv`) still changes `dv` levels, and a start on 2020-12-01 (22
     bars) changes signals. BTC 1D from 2020-10-01 (92 bars) changes levels.
   - 1H and 4H merge within a month.
   - PREREG 3.5 already asks a merge check for SMB ("events, state, levels: yes"). This is what that check has to
     find, and `DATA.md` part 2 should expect SMB's 1D merge bar long after bar 50.
3. **Values before the first signal.** `tp`, `tp1`, `tp2` and `sl` are 0.0 before the first signal (the script's
   starting value, L84-L87), not missing. A rule must read them only on and after a signal bar, as SMB-X does.
   `prev_high_index` and `prev_low_index` are float64 so that they can be missing (NaN) before the first swing.
4. **The counters.** `total`, `tp1s`, `tp2s` and `tp3s` count from the first bar given, so they depend on the start.
   No rule reads them. Under PREREG 3.4 and 5.6 they are compared between ports and never printed.

## 9. Status and open points

- **Tests.** The three test files pass, run together through the lock wrapper (`heavy.sh`).
  - Port A's own tests: 105.
  - Port B's own tests: 55, of which 2 load real bars.
  - The reconciliation: 72, of which 22 load real bars.
- **The reconciliation of record** (PREREG 3.3, 5.6) must run again on the shim's `load3` bars once
  `tradeiq3_market.py` exists. This one used study 2's `load(symbol, end="2026-11-13")`, as the drafts do. The
  claim markets' 4H bars (PREREG 5.6) were not part of this task.
- **Port B's own docstring and real-bar test predate the plan's freeze.** They carry counts over the whole span and
  the 4H table's rates (disclosed in PREREG 11, item 9). The review against the frozen plan (PREREG 5.6) should move
  them to `dv`-only counts and drop the table's rates. This file does neither.

## 10. Reconciliation of record (load3)

Written 29 Nov 2026, once the shim existed (PREREG 3.3, 5.6), before any rule of study 4 was run for profit or loss.
As in sections 4 and 6, every count here comes from `dv`. A check that reads the whole span, the bars before
2021-01-01 included, is reported as passed or failed only (PREREG 3.4; 11, item 9). No value, count or date of those
bars is given here, in the tests or in their output.

**What changed.**
- **The bars come from the shim.** The real-bar fixtures of the reconciliation (`tests/test_tradeiq3_ind_smb.py`) and
  of port B's own test (`tests/test_tradeiq3_ind_smb_b.py`) use `tradeiq3_market.load3(symbol)` and
  `Context3(mk).bars(tf)`. `load3` loads each market from its data start (`DATA_START`, its store's first month;
  PREREG 2.1, 5.6) to 2026-11-13 00:00 UTC.
  - Study 2's `load(symbol, end="2026-11-13")` and `Context` are no longer called. So the static scan
    (`tests/test_tradeiq3_static.py`) gives `smb` no draft exemption, and it finds nothing in the smb files.
  - Port A's own test (`tests/test_tradeiq3_ind_smb_a.py`) reads synthetic bars only and is unchanged.
- **Volume.** The script reads none. Both ports are given the tick volume, as before. The tests also pass no volume,
  and the volume `Context3.volume` serves: for BTC the Binance BTCUSDT volume of the 1h klines that `load3` sets on the
  market (PREREG 2.3), for the other markets their tick volume. The tests check that BTC's klines were set by `load3`,
  with the shim's `last_day`, and that the other markets have none.
- **Four more series:** the 4H bars of EURUSDm, GBPUSDm, USDJPYm and USTECm (PREREG 5.6, 6.11). That makes ten series:
  gold and BTC on 1H, 4H and 1D, and the four claim markets on 4H.
- **The recorded constants are `dv` counts only.**
  - The reconciliation's table of recorded counts no longer holds each series' bar count from the data start, a
    count over bars before 2021. Its `dv` counts are unchanged.
  - Port B's real-bar test recorded counts over the whole span, the dates of a pivot tie and of a swallowed break
    before 2021, and the counters and rates of the script's statistics table on 4H (section 9's open point). All of
    them were removed. In their place it records the same kinds of count on `dv` only, which equal those of sections
    4 and 6.
  - The statistics table is not computed on real bars any more. Its counters are still computed, and compared with
    the closed forms of port B's test, never counted or printed.
- **What a failure prints.**
  - Every real-bar check of the reconciliation reports through `check`: its own message, with no traceback, since a
    traceback's frames would show the arrays of the whole span. The message names `dv` bars only (`why_dv`: the first
    `dv` bars where a key differs, and only whether any bar outside `dv` differs).
  - An error raised on the real bars, an assertion inside a helper included, is reported by its type only
    (`on_real`). The error is not chained to the report, so its message is not printed either.
  - Port B's real-bar test reports only the name of the step that failed and the error's type (`real_step`).
- **Memory.** The reconciliation's fixture keeps port A's outputs (several tests read them) and port B's with the
  defaults only.
- **Nothing else.** No port changed. No `dv` constant recorded for gold or BTC changed.

**What was compared.** Port A against port B, as in section 3: all 32 outputs on every bar, from each market's data
start to 2026-11-13, by their 64 bits, with NaN on the same bars.
- **On all ten series: 23 runs each, 230 in all.** The defaults; each of the 14 alternative values of the 11 shared
  readings; 'Wicks'; CHoCH off; and the four combinations and two swing sizes (10, and 50 with 'Wicks') of section 3.
  Also, on every series:
  - no volume, and BTC's Binance volume;
  - the event tables;
  - the house pivot helper's swings;
  - a cut of the bars at 2021-01-01.
- **On gold and BTC also:**
  - the `dv` counts of section 6 and of section 4 (what each reading changes, 'Wicks', trap 3's swallowed break);
  - section 4's facts on `dv`;
  - a start at 2020-01-01 (trap 15), compared on the `dv` bars.
- **On the claim markets also:** the `dv` counts below, and what section 4's six moot readings change there.
- **Port B's own real-bar test,** on all ten series:
  - on every bar, as pass or fail: it runs, it reads no volume, and its invariants, closed forms, mirror and a cut at
    2021-06-15 12:00 agree;
  - on `dv`: its signal counts on all ten series, and on gold and BTC section 4's facts and what each reading
    changes there.

**The result.** Every check passed.
- **All 230 runs are identical in the two ports**, on every key and every bar of the ten series. So are the runs
  with no volume and with BTC's Binance volume, the event tables, the house pivots and the cut at 2021-01-01.
- **The checks over the whole span pass on all six markets:**
  - each market's data start and load end are the plan's, and nothing at or after 2026-11-13 00:00 UTC is in memory;
  - every bar is complete, with a finite close, and the first bar lies within three days of the data start;
  - BTC's klines were set by `load3` with the shim's `last_day`, and no other market has any;
  - neither port reads the volume;
  - every signal of the event tables is what spec steps 4-7 say (section 3).
- **Gold and BTC: every `dv` count recorded on study 2's loader's bars holds unchanged on `load3`'s bars.** That
  covers:
  - section 6's table: the `dv` bars, the signals, CHoCH, the counts per year and the spans;
  - section 4's counts of what each reading changes, and the 'Wicks' counts;
  - trap 3's one swallowed break (BTC 1H, 2024-03-28 14:00 UTC);
  - section 4's facts on `dv`, the closest close to an armed level (2.8e-6 of the price) included;
  - the start at 2020-01-01, which gives the same value of every key on every `dv` bar (the four counters aside).
- **The claim markets:** the two ports are identical there, and their `dv` counts are below.
- **Port B's own real-bar test passes on `load3`'s bars** on all ten series, with its `dv` counts. Those equal the
  counts of sections 4 and 6.
- **The run.** The three test files pass together through the study's memory lock: 272 tests in 94 s, at a maximum
  resident set of 2.3 GB, none skipped. That is 105 in port A's file, 59 in port B's (6 on the real bars) and 108 in
  the reconciliation (58 on the real bars).

**The claim markets on `dv`.**
- `dv` here is gold's and BTC's span, 2021-01-01 to 2026-11-13, with the same decision bars: a bar counts if it closes
  after 2021-01-01 00:00 UTC and its fill comes before 2026-11-13 00:00 (section 4).
- The claim rows V(SMB) and K(SMB) are scored on `cw` (to 2026-11-01), which lies inside this span (PREREG 6.11).
- The counts are of signals only, from both ports, which are identical. A year is the count over the window's 5.86
  years.

| Series | `dv` bars | Signals (bullish / bearish) | A year | CHoCH | Span: min / median / max (bars) | 'Wicks' (bullish / bearish) |
|---|---|---|---|---|---|---|
| EURUSDm 4H | 9,419 | 54 / 54 | 18.4 | 53 (49.1%) | 26 / 46 / 194 | 66 / 61 |
| GBPUSDm 4H | 9,434 | 53 / 52 | 17.9 | 49 (46.7%) | 26 / 49 / 188 | 58 / 57 |
| USDJPYm 4H | 9,431 | 68 / 40 | 18.4 | 45 (41.7%) | 26 / 48.5 / 167 | 71 / 48 |
| USTECm 4H | 9,191 | 57 / 41 | 16.7 | 53 (54.1%) | 27 / 49.5 / 194 | 65 / 49 |

**Per year (bullish / bearish; 2026 to 13 November):**

| Series | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| EURUSDm 4H | 7 / 10 | 8 / 10 | 12 / 8 | 10 / 9 | 13 / 7 | 4 / 10 |
| GBPUSDm 4H | 8 / 9 | 6 / 8 | 11 / 8 | 9 / 9 | 11 / 7 | 8 / 11 |
| USDJPYm 4H | 16 / 8 | 10 / 6 | 14 / 7 | 8 / 5 | 12 / 8 | 8 / 6 |
| USTECm 4H | 11 / 5 | 4 / 12 | 10 / 5 | 13 / 5 | 12 / 5 | 7 / 9 |

**Notes on the counts.**
- **4H gives 16.7 to 18.4 signals a year here,** close to gold's 17.6 and below BTC's 26.6 (section 6). The span is
  at least 26 bars everywhere, as by construction; its median is 46 to 49.5 bars, about 8 days.
- **Section 4's moot readings are not all moot here.** On gold and BTC the data never test six of the readings on
  `dv`. On the claim markets two of them do:
  - **EURUSDm 4H:** the three pivot-tie readings (trap 1: an equal neighbour allowed on the older side, the newer
    side or both) each add 2 `dv` signals and remove 1.
  - **GBPUSDm 4H:** one `dv` close sits exactly on an armed level, so the inclusive break (trap 6) adds 1 `dv` signal
    and removes 1. The three tie readings change a `dv` swing low there (the low side's swing, label and level), but
    no signal and no signal's range or levels.
  - **USDJPYm and USTECm:** none of the six changes anything on `dv`.
  - On all four, as on gold and BTC, no `dv` bar breaks both sides (under 'Wicks' too) and no signal bar follows a
    signal bar, so trap 10's reading changes nothing; nor does trap 14's, since no `dv` swing equals its side's level.
  - The claim rows read the script's defaults: strict pivot ties (PREREG reading 14) and the strict break as written.
    So none of this changes a row. It only shows that on two of the claim markets these choices of reading would
    move a few signals, where on gold and BTC they move none on `dv`.
- **The test records** every count above: the table's rows in `RECORDED`, the 'Wicks' counts and the exact ties in
  `CLAIM_FACTS_DV`, and what the moot readings change in `CLAIM_READINGS_DV`, for both ports. Port B's own test
  records the `dv` bars and signals.

**Readings made here** (proposed entries for `DEVIATIONS.md`, written before any SMB rule result exists):
1. **The claim markets' `dv`.** The shim's `WINDOWS["dv"]` names gold and BTC only. The counts above use the same span
   and decision bars on the claim markets, as `porting/ps.md` section 10 does. The claim rows' own windows (`cw` and
   its halves) lie inside that span.
2. **The claim markets' inputs.** Their rows read the script's defaults only (PREREG 6.11). Every shared reading,
   'Wicks', CHoCH off, the four combinations and the two swing sizes were also reconciled there bit for bit, since
   that was cheap, though no claim row reads them. Of their counts, the defaults', the 'Wicks' counts and what the six
   moot readings change are recorded; section 4's other counts of what each reading changes are not made there.
3. **The claim markets' start and volume.** Each market starts at its `DATA_START` (5.6: "the claim markets their
   first month"). Their volume is their tick volume (2.3), which SMB does not read. The later-start check of trap 15
   (a start at 2020-01-01) is run on gold and BTC only: USTECm's data begin after that date, and no claim row needs it.
4. **Reporting, not a reading of the plan.**
   - Failures of the real-bar checks print `dv` bars only, and errors print their type only, as above.
   - A missing store or kline folder skips the real-bar tests, as the shim's own real-bar tests do.
   - The variable `ALCADEIAS_STORE_DIR` is removed while loading, so the repository's own store is read.

**Disclosure: what this work printed.**
- A scratch script outside the repository reused the reconciliation's `real_bars` to record the claim markets' counts
  above. Per claim market it printed:
  - whether the two ports agree on every bar, under the defaults and under every case above (they do);
  - the `dv` counts above;
  - for each of section 4's six moot readings, the keys it changes on `dv` bars and the `dv` signals it adds and
    removes;
  - the counts of `dv` bars with a double break, a signal bar after a signal bar, same-side signals on adjacent bars,
    a close exactly on an armed level, or a swing equal to its level;
  - the closest `dv` close to an armed level, as a share of the price: 9.3e-6 (EURUSDm), 0 (GBPUSDm), 7.5e-6
    (USDJPYm), 7.7e-6 (USTECm);
  - `dv`'s length in years from its first to its last decision bar.
- The test runs printed their pass and skip summaries only.
- Nothing about a bar before 2021-01-01 was printed or recorded.
- To remove the whole-span constants, the old test files and this note were read, and one review diff showed the
  removed lines again in this agent's session. They are the committed files' content (PREREG 11, item 9). None of
  it was copied into a file or a report.
- The port drafts' scratch logs and the oracle docstring's section of whole-span counts were not opened.
- No rule was run, no trade list was made, and no profit or loss was computed.

**Open points.**
- **Two docstrings that this work may not edit still date from before the freeze.**
  - The oracle's (`tests/tradeiq3_oracle_smb.py`, "What the readings change on our bars") gives counts over the whole
    span and dated events (PREREG 11, item 9). No test checks them any more.
  - Port A's module docstring still shows study 2's `load` in its usage example. It is a docstring, so the static scan
    does not read it.
- **Section 3's run time and section 9's test counts** are those of the first reconciliation. This section's run
  replaces them.
