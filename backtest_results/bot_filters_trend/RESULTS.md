# Entry filters on the bots' designs, round 2 (the Supertrend family): the results

29 Nov 2026, branch `backtest_hedging`. This is round 2 of study 3. It tests as entry filters on the bots' designs the
indicators of TradeIQ's third video (Supertrend, Pivot Point SuperTrend, Profit Maximizer, RMI Trend Sniper, Precision
Sniper, Smart Money Breakout and Volume SuperTrend AI), AlphaTrend (an extra script you sent, which the video does not
name) and the video's context filters (the EMA200, ADX above 20 and the daily EMA50). The ports are study 4's
(`backtest_results/tradeiq_supertrend/`). The Hull Suite was dropped by you on 29 Nov, so no Hull filter was run
(PREREG 1, 3.2).

The bases are the five designs the bots run (`backtest_results/final10/FINAL10.md`): gold V3-lite, Top 1 and Top 2,
BTC Top 2 and the BTC Turtle. Two more bases are gold Top 2 with each of round 1's two exam passes (`SLOPE100-D1`,
`MSD-D1`). Round 1 chose them on Development. They were its only filters to pass its sealed T1 and T2, and this round
took them as bases because of that result (your decision; PREREG 1). So T1 and T2 cannot test them: they are
"information-weighted", judged on T0 and the forward window only, and never enough on their own for a live proposal
(PREREG 7.3).

The rules were frozen before any filter ran (`PREREG.md`, sha256 in `PREREG.md.sha256`). Every later reading is logged
in `DEVIATIONS.md`. `BUILD.md` shows that the code runs every base exactly as FINAL10 and round 1 published it. Two
independent audits recomputed the selection (`AUDIT.md`). The finalists were frozen in `FINALISTS.md` before any sealed
window was computed. This round and study 4 were sealed together: neither exam ran before both were frozen (PREREG 8).

Every number below comes from the round's files, named beside each table. Where I computed a figure from those files
(a period mean, a share, a count, a difference), the text says so. My recomputations reproduce `AUDIT.md`,
`selection.csv` and `exam_verdict.csv` to the rounding shown.

**How to read the numbers**

- **Base**: a design as the bot runs it, with no added filter. On the two stacked bases it is gold Top 2 with round 1's
  filter. Every filter is compared with its own base.
- **Filter**: a rule that says, at every moment, whether a new long and a new short may open. It only blocks new
  entries. Exits, Top 1's add and the Turtle's pyramid adds are not touched. A **pair** (`A&B`) needs both filters to
  agree.
- **Development (in-sample)**: FINAL10's 23 quarters from 1 Jan 2021 to 13 Nov 2026, each a fresh $2,000 account,
  grouped in five periods (2021, 2022, 2023, 2024-25, 2025-26). The designs were tuned on these years and the filters
  were chosen on them.
- **Mean profit per quarter**: the average net profit per quarter in each period, then the average of the five.
  **Worst-quarter DD**: the largest max drawdown of the 23 quarters. **Score** (FINAL10's yardstick): mean profit per
  quarter / worst-quarter DD. **Periods up**: how many of the five periods made money. **Share**: a filter's mean
  profit per quarter as a % of its base's.
- **Better** (PREREG 5): a higher score, no fewer periods up, at least 90% of the base's mean profit per quarter (the
  profit floor), no account wiped and a worst-quarter DD of at most 50%.
- **Eligible**: a filter can only become a candidate if it has enough history to be "warm" at the start of at least 2
  of T0's periods, and of at least half of T1's (and T2's on gold). Warm means that enough bars exist for its formula
  and, for an indicator with memory, that its values computed from the data start equal, on every bar of the period,
  those of a run started later: 7 days later on T0, and both 7 and 182 days later on T1 and T2 (the "merge check",
  PREREG 4.4, 4.5; on T0 a reading, section 13). On T0 this is a weak check. The three Volume SuperTrend AI filters
  are never eligible: you ruled them information only, because of the script's non-commercial licence.
- **Per second, raw ticks, timings.** Development runs the tick designs on per-second prices with one loop timing. The
  confirmation and the exam replay every raw tick eight times, each with another loop timing (the moment the bot polls),
  and take the median of each period. The Turtle runs on M1 bars and has no loop timing.
- **The sealed windows (out of sample)**, computed only after `FINALISTS.md` was frozen (study 4 calls the same spans
  `e0`, `e1` and `e2`; T2 starts two days after `e2`, PREREG 8):
  - **T0**, the primary exam, never scored by any study before this round and study 4: gold 1 Apr 2016 to 1 Jan 2017
    (three quarters), BTC 1 Apr 2018 to 13 Nov 2018 (2018Q2, 2018Q3 and a six-week stub). T0's warm-up check is the
    weaker one (a 7-day merge check, PREREG 4.4), and BTC's stub weighs as much as a full quarter in the mean.
  - **T1**: 13 Nov 2018 to 1 Jan 2021, both symbols, 9 periods. **T2**: 3 Jan 2017 to 13 Nov 2018, gold, 8 periods.
    Both are "second use": round 1 had already examined the bases there. T1 is also FINAL10's fair test ("new"):
    FINAL10 published the five designs' results there and recommended V3-lite and the Turtle partly on them (its §10).
- **The plan's words** (PREREG 7). Per window: "passes", "passes (loses less)", "fails", "not examinable". A finalist
  passes a window when its score there is at least the base's and its mean profit per period at least 90% of the
  base's (at least the base's when the base's mean is 0 or below). Where the base loses on a window and the finalist
  loses too, a pass is worded "passes (loses less)", and it cannot support a live proposal. The overall word is "passes
  the exam" (T0 and T1, and T2 on gold) or "fails the exam (windows failed)". A stacked base's verdict is
  "information-weighted: T0 ...", and it never supports a live proposal by itself (7.3).
- **Share blocked**: the share of the base's baskets that the finalist does not open (same opening time and side), on
  the per-second exam runs (DEVIATIONS 2, item 15).
- **Base rate** (information): the same exam, run per second with one timing, for every eligible single filter of a
  base and for an always-block reference that opens no new trade (PREREG 7.1). The share of singles that pass shows
  how easy a window is to pass.
- **The accounts** (the money tables of sections 3 to 9): $2,000, the unit rule (0.01 lot, plus 0.01 for every full
  $2,500 of balance, at most 0.10), Exness bid and ask on every fill, no swap, stop-out at equity 0. The tick designs
  run per second with one loop timing on 8y, 5y, "new" and T0, and on raw ticks under eight timings on 1y: there the
  final equity and max DD are the median of the eight, the bracket gives the lowest and highest of the eight finals,
  and the trades are the middle timing run's (the page's row notes). The Turtle runs on M1 bars. The T0 account is one
  continuous account over all of T0, so it is a different run from the T0 exam (fresh quarters, raw ticks).
  **8y** = 13 Nov 2018 to 13 Nov 2026 (mixed: in- and out-of-sample), **5y** = 13 Nov 2021 to 13 Nov 2026 (in),
  **new** = T1 (out; information for a stacked base), **T0** (out), **1y** = 13 Nov 2025 to 13 Nov 2026 (in). These
  labels are the page's `sample` column (PREREG 10); "information for a stacked base" is from its row notes. **CAGR**:
  growth a year. **Max DD**: the biggest fall below the running peak. **Growth / DD** = CAGR % / max DD % (my division
  of the page's two columns).
- **The pages**, this folder's `index.html` and `backtest_results/compare/index.html` (every study), open in any
  browser. Pick the symbol and the window at the top; the line under it says who is in or out of sample, and the table
  gives each row's net profit, CAGR, max DD % and growth ÷ DD. Two things the page does not say: its Exam column reads
  "pass" for the Turtle's two finalists, a pass that includes T0's "passes (loses less)" and cannot support a live
  proposal; and the stacked bases' T0 accounts run with their own filter not warm (`MSD-D1` on all of T0,
  `SLOPE100-D1` in 2016Q2).

## 1. The answer

**No filter of this round improved an old strategy in the test that counts, and nothing of this round goes live.**

| Base | Improved? | What goes live |
|---|---|---|
| Gold V3-lite | No. No filter was "better" in Development, so there was no finalist. | Nothing |
| Gold Top 1 | No. Both finalists (4H Supertrend `ST-H4`, 1H Pivot Point SuperTrend `PPST-H1`) looked strong in Development, then `ST-H4` **"fails the exam (T0, T1)"** and `PPST-H1` **"fails the exam (T0, T2)"**. | Nothing |
| Gold Top 2 | No. Both finalists (daily Smart Money Breakout `SMB-D1`; daily Pivot Point SuperTrend and daily RMI Trend Sniper `PPST-D1&RMI-D1`) passed T1 and T2 (second use), but both **"fails the exam (T0)"**: on T0, the clean test, they lost money in every quarter examined (the pair on 2016Q3 and Q4 only), while Top 2 made money on average. | Nothing |
| BTC Top 2 | No. Not one of its 31 filters raised its score in Development. | Nothing |
| BTC Turtle | Not shown: the sealed windows barely tested its two finalists (`PSX-H1&SMB-H4`, `SMB-H4&ADX20-H4`). In Development (in-sample) both made 6% to 7% more a quarter, with the same worst quarter, and both **"passes the exam"**, but their T0 word is "passes (loses less)": there they were identical to the Turtle (two trades, nothing blocked), so T0 did not test them. In T1 they changed one quarter. Such a pass cannot support a live proposal (`exam_verdict.csv`: `supports_live` false). No Supertrend-family exit was "better" either. | Nothing |
| Gold Top 2 + `SLOPE100-D1` (information-weighted) | No. Its finalist (`SMB-D1` added): "information-weighted: T0 fails" (examined on two T0 periods only). | Nothing |
| Gold Top 2 + `MSD-D1` (information-weighted) | No. No filter was "better". Its T0 could not be examined anyway: its own filter is not warm there. | Nothing |

T0's words carry the labels of `exam_verdict.csv` (`t0_labels`): T0's merge check is the weaker one (7 days); BTC's
six-week stub weighs as much as a full quarter; `PPST-D1&RMI-D1` and the stacked base's `SMB-D1` were examined on two
T0 periods only. Two of these T0 results rest on a reading of the warm-up rule, logged before any variant result
(DEVIATIONS 2, item 6): with a 182-day check on gold's 2016Q4, `PPST-D1&RMI-D1` would not have been a finalist, and the
stacked finalist's T0 would very likely have been "not examinable". Gold Top 2's `SMB-D1` would still fail T0 (section
13).

The plan's four questions (PREREG 1):

1. **Does any filter raise a base's score without costing more than 10% of its profit?** In Development, yes, on four
   bases. Eligible "better" variants (singles and pairs): 6 on gold Top 1, 7 on gold Top 2, 10 on the Turtle and 1 on
   Top 2 + `SLOPE100-D1`. None on V3-lite, BTC Top 2 or Top 2 + `MSD-D1`.
2. **Does it hold on T0?** No. Every finalist that T0 could test got the word "fails" there: gold Top 1's two, gold Top
   2's two and Top 2 + `SLOPE100-D1`'s one (`ST-H4`'s fail needs two quarters: without 2016Q2, which holds the June
   2016 data outage, or without 2016Q3, where it made less than Top 1, it would pass; section 4). The Turtle's two were
   identical to the base on T0. As a second use, on T1 and T2: gold Top 2's two passed both. Top 1's `ST-H4` failed
   T1 (not a clean test) and passed T2; `PPST-H1` passed T1 and failed T2. The Turtle's two passed T1 (BTC has no T2).
   Top 2 + `SLOPE100-D1`'s `SMB-D1` failed both (information only).
3. **Does a Supertrend-family exit improve the Turtle?** In Development (in-sample), no. Five of the seven exits made it
   worse on the yardstick (scores 2.05 to 2.85 against 4.06, with 48% to 75% of the profit per quarter), and two
   changed nothing. On the five-year account three of those five ended slightly above the base (section 7). No exit was
   "better", so none was examined.
4. **Which filter should be proposed for the live bots?** None. Live changes are your decision, and a demo account
   comes first (PREREG 1). Next come the forward re-scores to 13 Feb 2027 (`fwd-1`) and 13 May 2027 (`fwd-2`). They are
   information-weighted (PREREG 7.4): reported beside these verdicts, never changing one (section 14).

**Where the money was** (final equity and max DD of the $2,000 accounts; `bot_filters_trend__metrics.csv`). The
pattern is round 1's again. Gold Top 1's `ST-H4` and the Turtle's `PSX-H1&SMB-H4` look best on the years they were
chosen on. Gold Top 2's `SMB-D1` is the opposite case, as round 1's Top 2 filters were (less where chosen, more on
"new"), and it lost on T0.

| Account | 8y (mixed) | 5y (in) | new = T1 (out) | T0 (out) | 1y (in) |
|---|---|---|---|---|---|
| Gold Top 1 | $15,168, 32.5% | $12,433, 31.5% | $2,226, 21.7% | $2,175, 7.2% | $4,165, 41.9% |
| Top 1 + `ST-H4` | $15,078, 32.2% | $14,930, 31.2% | $2,170, 11.9% | $2,134, 5.8% | $7,500, 32.9% |
| Gold Top 2 | $8,545, 17.1% | $8,880, 15.3% | $1,910, 10.7% | $2,062, 5.9% | $4,018, 17.3% |
| Top 2 + `SMB-D1` | $8,599, 20.1% | $7,463, 20.6% | $2,186, 4.7% | $1,898, 7.8% | $3,302, 23.6% |
| BTC Turtle | $7,815, 32.5% | $3,547, 38.4% | $2,858, 9.4% | $1,982, 2.8% | $3,039, 22.4% |
| Turtle + `PSX-H1&SMB-H4` | $8,091, 30.9% | $4,239, 35.2% | $2,858, 9.4% | $1,982, 2.8% | $3,039, 22.4% |

`ST-H4` made far more than Top 1 in-sample (5y, 1y) and ended below it on both out-of-sample windows, though with a
lower max DD. `SMB-D1` made less than Top 2 in-sample, with a higher max DD; on "new" it made more with less than half
the max DD, and on T0 it lost. Over 8 years it ended $54 above Top 2, with a higher max DD. The Turtle's pair made more
over 5 years; on "new", T0 and the last year it equals the Turtle to the cent.

**Round 1's answer is not changed by this round.** Round 1 named gold Top 2 with `MSD-D1` as the one candidate for a
demo account, if a lower drawdown on gold Top 2 (max DD 11.0% against 17.1% over 8 years, mixed) matters more to you
than 5% (8 years) to 29% (the last year) of its net profit (its section 1, point 4). This round could not test
`MSD-D1` on T0, because its dashboard is not warm there (PREREG 7.3). In the two forward weeks both stacked bases equal
Top 2 to the cent. Round 1's other pass, `SLOPE100-D1`, did worse than Top 2 on T0: on the two quarters where it is
warm, Top 2 + `SLOPE100-D1` lost $10.84 a quarter where Top 2 made +$7.54 (information; no plan word; section 12).

## 2. What was tested

**The seven bases**, run exactly as FINAL10 and round 1 run them. Before any filter ran, the always-allow filter
reproduced each tick design fill for fill on all 24 Development accounts. The stacked bases reproduced round 1's rows,
and the Turtle's no-op gate reproduced its five-year account of $3,546.56 (`BUILD.md` section 2). The Development
figures (`BUILD.md` section 6; raw-tick scores from `AUDIT.md`):

| Base | Symbol, engine | Score, per second (Turtle: M1 bars) | Score, raw ticks | Mean profit per quarter | Worst-quarter DD | Periods up | Eligible by FINAL10's rule |
|---|---|---|---|---|---|---|---|
| V3-lite | gold, tick engine | 3.02 | (not needed) | +$136.53 | 45.2% | 5 of 5 | yes |
| Top 1 | gold, tick engine | 4.02 | 3.94 | +$166.87 | 41.6% | 3 of 5 | no |
| Top 2 | gold, tick engine | 6.32 | 6.28 | +$117.03 | 18.5% | 3 of 5 | no |
| Top 2 | BTC, tick engine | 4.63 | (not needed) | +$45.38 | 9.8% | 4 of 5 | yes |
| Turtle System 2 + bot votes | BTC, M1-bar model | 4.056 | (no loop timing) | +$103.07 | 25.4% | 5 of 5 | yes |
| Top 2 + `SLOPE100-D1` | gold, tick engine | 9.42 | 9.61 | +$115.99 | 12.3% | 4 of 5 | yes |
| Top 2 + `MSD-D1` | gold, tick engine | 9.27 | (not needed) | +$114.19 | 12.3% | 4 of 5 | yes |

These equal round 1's bases. "Not needed" means the base had no candidate, so nothing was confirmed on raw ticks.

FINAL10's eligibility for the variants (PREREG 5): no Development account was wiped, and every variant shown in
sections 3 to 9 has a worst-quarter DD below 50% and a mean above 0, so a row there is eligible by FINAL10's rule
exactly when it has at least 4 periods up (my check of `dev_<base>.csv`). Gold Top 1's two finalists (3 of 5) are not,
like Top 1 itself; every other finalist and candidate is.

**The 31 single filters per base** (PREREG 3.2; the readings are study 4's, its PREREG 6). Values come from closed bars
only and take effect at the first tick after the bar closes. A short is the mirror of the long rule, and a tie allows
neither side, with two exceptions: `ADX20` allows both sides or neither, and AlphaTrend is red (a short is allowed)
whenever it is not green, where a tie with its value two bars back is settled by its value one bar back against three
bars back (PREREG 3.2).

| Family | A long is allowed while ... | Charts | Rows |
|---|---|---|---|
| `ST`, Supertrend (10, 3) | its trend is up: the close has not fallen below the trailing line (the bar's midpoint minus 3 × ATR(10), which only ratchets up) since the trend last turned up | 1H, 4H, daily | 3 |
| `PMAX`, Profit Maximizer | its direction is up: a trailing line sits 3 × ATR(10) below a 10-bar EMA of the bar's midpoint and only ratchets up, and the direction flips when that EMA, not the close, crosses it | 1H, 4H, daily | 3 |
| `PPST`, Pivot Point SuperTrend | its trend is up: a Supertrend whose centre line is a running average of confirmed pivot highs and lows | 1H, 4H, daily | 3 |
| `AT`, AlphaTrend | its colour is green: the AlphaTrend line (it ratchets up below the lows while MFI(14) is at least 50, and down above the highs otherwise) is above its value two bars back | 1H, 4H, daily | 3 |
| `RMI`, RMI Trend Sniper | its state is positive: the average of RSI(14) and MFI(14) crossed above 66 with a rising 5-bar EMA, and has not since fallen below 30 with a falling one | 1H, 4H, daily | 3 |
| `PSX`, Precision Sniper's trend state | its fast EMA is above its slow EMA and the close is above its trend EMA (1H: 9 / 21 / 55; 4H and daily: 13 / 34 / 89) | 1H, 4H, daily | 3 |
| `SMB`, Smart Money Breakout | the last break of a confirmed swing level (a pivot with 25 bars on each side) was upward | 1H, 4H, daily | 3 |
| `E200` | the close is above its EMA(200) | 1H, 4H, daily | 3 |
| `ADX20` | ADX(14) is above 20 (both sides are allowed then, neither otherwise) | 1H, 4H, daily | 3 |
| `DE50-D1` | the last daily close is above its own EMA(50) | daily | 1 |
| `VST`, Volume SuperTrend AI | its direction is up. **Information only** (licence): run and counted, never a candidate | 1H, 4H, daily | 3 |

- The tick designs keep their own trend gate (the sign of the 1H MACD signal line). A filter can only block more.
- RMI, AT and VST read volume: gold's tick volume, and Binance BTCUSDT volume for BTC (PREREG 3.1).
- `DE50-D1` reads the daily bar's own close (reading (b) of the daily EMA50). Study 4's D50, the daily EMA50 of its
  report, reads the decision close (reading (a)); its sensitivity D50B is `DE50-D1`'s reading (PREREG 3.2; study 4's
  PREREG 5.3).
- **Eligible:** 26 of the 31 on every base (`eligible.csv`; DEVIATIONS 5 and 7). Never eligible: the three VST filters,
  and `E200-D1` and `PSX-D1`, which do not have enough history before T0. `SMB-D1` (both symbols) and `DE50-D1`
  (gold), which the plan had listed as conditional on their warm-up, qualified.
- **Pairs** ("our own combinations"; PREREG 3.3): per base, every pair of its three best eligible singles that beat the
  base's score. That gave 15 pairs: 3 each on V3-lite, Top 1, Top 2, the Turtle and Top 2 + `MSD-D1`. BTC Top 2 and
  Top 2 + `SLOPE100-D1` got none, because fewer than two of their singles beat the base.
- **Turtle exits** (PREREG 3.4): exit at the close of the bar on which the script's signal turns against the position.
  Supertrend, PMax and PPST each on 4H and daily, and AlphaTrend's labels on daily: 7 variants.
- **In all: 239 variants** (217 singles, 15 pairs, 7 exits): 167 on gold and 72 on BTC (`dev_<base>.csv`). The plan
  allowed at most 245.

**The selection** (PREREG 5 and 6, round 1's rules restricted to eligible variants):
1. Development: every variant is scored on the 23 quarters.
2. Candidates: per base, the three "better" eligible variants with the highest score.
3. Confirmation (tick designs only): the candidates and the base are rerun on raw ticks under eight timings. A candidate
   must still be "better".
4. Finalists: up to two confirmed candidates per base, frozen in `FINALISTS.md` on 29 Nov 2026 at 07:39 UTC.

## 3. Gold V3-lite

**Tried:** 31 singles and 3 pairs (34 variants); 26 singles eligible.

**Development** (in-sample; `dev_xau_v3lite.csv`, my recomputation of the yardstick). "Trades" is the sum over the 23
quarters.

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | the design as it runs | 3.02 | +$136.53 | 100% | 45.2% | 5 of 5 | 584 | |
| `SMB-D1` | daily Smart Money Breakout last break | 3.91 | +$98.48 | 72% | 25.2% | 3 of 5 | 400 | no: 3 periods up, profit below 90% |
| `SMB-H1` | 1H Smart Money Breakout last break | 3.61 | +$88.57 | 65% | 24.5% | 3 of 5 | 491 | no: 3 periods up, profit below 90% |
| `SMB-H4` | 4H Smart Money Breakout last break | 3.14 | +$78.98 | 58% | 25.2% | 4 of 5 | 417 | no: 4 periods up, profit below 90% |
| `E200-D1` | daily close above / below the EMA200 (not eligible) | 3.13 | +$78.76 | 58% | 25.2% | 4 of 5 | 417 | no: 4 periods up, profit below 90% |
| `DE50-D1` | daily close above / below the EMA50 | 3.06 | +$77.04 | 56% | 25.2% | 4 of 5 | 456 | no: 4 periods up, profit below 90% |

- **No variant was "better".** Five raised the score, all by cutting the worst-quarter drawdown from 45.2% (the base's,
  13 Nov 2025 to 13 Feb 2026) to about 25%. All five lost money in 2021, where the base made +$27.98 a quarter, and they
  kept only 56% to 72% of the profit.
- The 4H Supertrend (`ST-H4`), the filter of FINAL10's hybrid #10, scored 1.56 with 44% of the profit.
- The three stage-2 pairs, all Smart Money Breakout pairs, scored 2.38 to 2.71, below the base.

**Confirmation, finalists and exam:** none. With no "better" variant, V3-lite has no candidate. Its answer is "no filter
improved it" (PREREG 6; `FINALISTS.md`).

**Base rate** (information; per second, one timing; my recomputation from `baserate_xau_v3lite.csv` with the rule of
`bot_filters2.baserate_summary`, which writes no file): of its 26 eligible singles, 4 passed T0 (whose merge check is
the weaker one, 7 days), 6 passed T1 and 11 passed T2. The always-block reference (no new trade at all) fails all
three. On V3-lite most filters did worse than the base in every sealed window.

**The money** (the base, for reference; `backtest_results/compare/data/bot_filters_trend__metrics.csv`; 1y range from
`compare_xau_v3lite.csv`):

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $11,957 | +$9,957 | 25.0% | 33.0% | 0.76 | 809 |
| 5y (in) | Base | $10,748 | +$8,748 | 40.0% | 30.6% | 1.31 | 517 |
| new = T1 (out) | Base | $2,340 | +$340 | 7.6% | 8.5% | 0.89 | 201 |
| T0 (out) | Base | $2,132 | +$132 | 8.8% | 4.0% | 2.21 | 81 |
| 1y (in) | Base | $3,656 ($3,508 to $3,794) | +$1,656 | 82.9% | 45.3% | 1.83 | 99 |

**Answer: not improved. Nothing goes live.**

## 4. Gold Top 1

**Tried:** 31 singles and 3 pairs (34 variants); 26 singles eligible.

**Development** (in-sample; `dev_xau_top1.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | the design as it runs | 4.02 | +$166.87 | 100% | 41.6% | 3 of 5 | 878 | |
| `ST-H4` (**finalist**) | 4H Supertrend direction | 8.07 | +$265.46 | 159% | 32.9% | 3 of 5 | 743 | **yes** |
| `PPST-H1` (**finalist**) | 1H Pivot Point SuperTrend trend | 6.91 | +$223.29 | 134% | 32.3% | 3 of 5 | 809 | **yes** |
| `VST-H4` | 4H Volume SuperTrend AI direction | 5.72 | +$222.92 | 134% | 39.0% | 4 of 5 | 713 | yes, but information only |
| `PPST-H4` (candidate) | 4H Pivot Point SuperTrend trend | 5.40 | +$163.85 | 98% | 30.4% | 4 of 5 | 691 | **yes** |
| `VST-H1` | 1H Volume SuperTrend AI direction | 4.96 | +$183.34 | 110% | 36.9% | 4 of 5 | 796 | yes, but information only |

- **The gain sits in one quarter.** `ST-H4` made +$1,261.28 a quarter in 2025-26 against the base's +$707.28, and one
  quarter carries most of it: 13 Nov 2025 to 13 Feb 2026, +$1,922.42 against −$25.69. In 2021 it lost $22.33 a quarter
  where the base made $76.94. `PPST-H1` made +$1,770.88 in that same quarter.
- Eight variants were "better", two of them VST rows (information only). Without the licence rule, `VST-H4` would have
  been the third candidate in place of `PPST-H4` (`AUDIT.md`).
- The pair `ST-H4&PPST-H1` was "better" (4.59, 105%) but ranked below the singles. The other two pairs fell below the
  base.

**Confirmation** (raw ticks, eight timings, median per quarter; `confirm_xau_top1.csv`, my recomputation, equal to
`selection.csv`):

| Variant | Development score | Confirmed score | Mean profit per quarter | Worst-quarter DD | Periods up | Result |
|---|---|---|---|---|---|---|
| Base | 4.02 | 3.94 | +$165.10 | 41.9% | 3 of 5 | |
| `ST-H4` | 8.07 | 7.97 | +$262.20 | 32.9% | 3 of 5 | still better: **finalist** |
| `PPST-H1` | 6.91 | 6.73 | +$218.00 | 32.4% | 3 of 5 | still better: **finalist** |
| `PPST-H4` | 5.40 | 5.41 | +$164.07 | 30.3% | 4 of 5 | still better: third, not a finalist |

- The margin is thin. On raw ticks the base's 2023 period is −$0.67 a quarter. Had it been 0 or above, the base would
  have 4 periods up and both finalists (3 up) would have failed the confirmation (`AUDIT.md`, observations).

**Finalists** (`FINALISTS.md`): `ST-H4`, the 4H Supertrend direction, and `PPST-H1`, the 1H Pivot Point SuperTrend
trend.

**The exam** (out of sample; raw ticks, median of eight timings per period; `exam_verdict.csv`). The per-period
figures, worst-period DD and periods up are my recomputation from `exam_xau_top1.csv`. The per-second scores (one
timing) are `exam_verdict.csv`'s `*_score_sec` columns. T0's merge check is the weaker one (7 days).

| Window (periods) | Finalist | Score: finalist / base | Per-second score: finalist / base | Mean profit per period: finalist / base | Worst-period DD: finalist / base | Periods up: finalist / base | Base's baskets blocked | Word |
|---|---|---|---|---|---|---|---|---|
| T0 (3) | `ST-H4` | 9.18 / 8.00 | 9.18 / 7.99 | +$52.61 / +$61.90 | 5.7% / 7.7% | 2 / 3 of 3 | 29.8% | fails |
| T0 (3) | `PPST-H1` | −0.92 / 8.00 | −1.91 / 7.99 | −$6.49 / +$61.90 | 7.1% / 7.7% | 2 / 3 of 3 | 30.7% | fails |
| T1 (9) | `ST-H4` | 3.37 / 4.45 | 2.91 / 4.22 | +$31.64 / +$49.00 | 9.4% / 11.0% | 5 / 6 of 9 | 45.8% | fails (not a clean test) |
| T1 (9) | `PPST-H1` | 4.80 / 4.45 | 4.48 / 4.22 | +$55.71 / +$49.00 | 11.6% / 11.0% | 8 / 6 of 9 | 27.9% | passes |
| T2 (8) | `ST-H4` | 3.79 / 2.29 | 2.89 / 1.66 | +$16.88 / +$15.36 | 4.5% / 6.7% | 6 / 5 of 8 | 37.9% | passes |
| T2 (8) | `PPST-H1` | −0.56 / 2.29 | −0.71 / 1.66 | −$3.72 / +$15.36 | 6.6% / 6.7% | 3 / 5 of 8 | 31.8% | fails |

- **T0, the clean test.** `ST-H4` had a higher score (9.18 against 8.00, from a smaller worst-quarter drawdown). But
  it kept 85% of the base's profit per quarter, below the 90% floor (my division: $52.61 / $61.90). It lost in 2016Q2
  (−$52.22 against +$20.71) and made less in Q3 (+$88.52 against +$132.56), but made more in Q4 (+$121.52 against
  +$32.44; my figures from `exam_xau_top1.csv`). So the fail needs two quarters: Q2, which holds the 27-29 June 2016
  data outage (section 13), and Q3. Without either one `ST-H4` would pass, on score and on profit (my computation over
  the two other quarters: means of $105.02 against $82.50 without Q2, $34.65 against $26.58 without Q3). The plan
  scores all three quarters, so the word stays "fails". `PPST-H1` lost money on T0 (2016Q2: −$72.78).
- **T1 (second use).** `ST-H4` kept 65% of the base's profit. Its T1 is "not a clean test" anyway: earlier work had run
  the 4H Supertrend on related gold designs there (PREREG 4.6). `PPST-H1` passed, with 8 of 9 quarters up.
- **T2 (second use).** `ST-H4` passed; `PPST-H1` lost money.
- **Verdicts:** `ST-H4` "fails the exam (T0, T1)"; `PPST-H1` "fails the exam (T0, T2)". Both fail T0, and each fails
  one more window. Per second, with one timing, every word is the same (`exam_sec_xau_top1.csv`, my recomputation).
- The continuous T2 accounts (`exam_verdict.csv`): `ST-H4` $2,149 (max DD 5.1%, growth / DD 0.77), `PPST-H1` $1,989
  (6.7%, −0.04), the base $2,126 (6.6%, 0.51).

**Base rate** (information; my recomputation from `baserate_xau_top1.csv`): of 26 eligible singles, 4 passed T0
(`ADX20-H4`, `PMAX-H4`, `AT-H4`, `AT-D1`), 11 passed T1 and 6 passed T2. The always-block reference fails all three.
Neither finalist's filter was among T0's four.

**The money** (`bot_filters_trend__metrics.csv`; 1y ranges from `compare_xau_top1.csv`):

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $15,168 | +$13,168 | 28.8% | 32.5% | 0.89 | 1,240 |
| 8y (mixed) | `ST-H4` | $15,078 | +$13,078 | 28.7% | 32.2% | 0.89 | 1,044 |
| 8y (mixed) | `PPST-H1` | $15,714 | +$13,714 | 29.4% | 29.9% | 0.98 | 1,142 |
| 5y (in) | Base | $12,433 | +$10,433 | 44.1% | 31.5% | 1.40 | 783 |
| 5y (in) | `ST-H4` | $14,930 | +$12,930 | 49.5% | 31.2% | 1.59 | 665 |
| 5y (in) | `PPST-H1` | $12,568 | +$10,568 | 44.4% | 31.0% | 1.43 | 716 |
| new = T1 (out) | Base | $2,226 | +$226 | 5.1% | 21.7% | 0.24 | 325 |
| new = T1 (out) | `ST-H4` | $2,170 | +$170 | 3.9% | 11.9% | 0.33 | 263 |
| new = T1 (out) | `PPST-H1` | $2,360 | +$360 | 8.1% | 14.3% | 0.56 | 298 |
| T0 (out) | Base | $2,175 | +$175 | 11.8% | 7.2% | 1.62 | 114 |
| T0 (out) | `ST-H4` | $2,134 | +$134 | 9.0% | 5.8% | 1.53 | 95 |
| T0 (out) | `PPST-H1` | $1,948 | −$52 | −3.4% | 9.0% | −0.38 | 101 |
| 1y (in) | Base | $4,165 ($3,662 to $4,474) | +$2,165 | 108.4% | 41.9% | 2.59 | 158 |
| 1y (in) | `ST-H4` | $7,500 ($7,385 to $7,993) | +$5,500 | 275.3% | 32.9% | 8.37 | 134 |
| 1y (in) | `PPST-H1` | $6,730 ($6,409 to $7,248) | +$4,730 | 236.8% | 32.4% | 7.31 | 147 |

- In-sample, `ST-H4` looks far better: $14,930 against $12,433 over 5 years, $7,500 against $4,165 in the last year.
- Out of sample it ended below the base on both windows ("new" $2,170, T0 $2,134), though with a lower max DD on both.
  `PPST-H1` ended above on "new" ($2,360) and lost on T0 ($1,948).
- Over 8 years (mixed) the three accounts are within $636 of each other (my difference: $15,714 − $15,078).

**Answer: not improved. Nothing goes live.** This is round 1's Top 1 story again: its 1H MA200 gate was also strong in
2025-26 and failed out of sample.

## 5. Gold Top 2

**Tried:** 31 singles and 3 pairs (34 variants); 26 singles eligible.

**Development** (in-sample; `dev_xau_top2.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | the design as it runs | 6.32 | +$117.03 | 100% | 18.5% | 3 of 5 | 920 | |
| `SMB-D1` (**finalist**) | daily Smart Money Breakout last break | 9.77 | +$120.26 | 103% | 12.3% | 5 of 5 | 594 | **yes** |
| `PPST-D1&RMI-D1` (**finalist**) | daily Pivot Point SuperTrend trend and daily RMI Trend Sniper state | 9.04 | +$111.26 | 95% | 12.3% | 4 of 5 | 537 | **yes** |
| `PPST-D1&SMB-D1` (candidate) | daily Pivot Point SuperTrend trend and daily Smart Money Breakout last break | 8.80 | +$108.38 | 93% | 12.3% | 4 of 5 | 465 | **yes** |
| `RMI-D1` | daily RMI Trend Sniper state | 8.72 | +$107.41 | 92% | 12.3% | 4 of 5 | 602 | **yes** |
| `RMI-D1&SMB-D1` | daily RMI Trend Sniper state and daily Smart Money Breakout last break | 8.69 | +$107.05 | 91.5% | 12.3% | 4 of 5 | 485 | **yes** |

- **`SMB-D1` made money in all five periods**, the base in three: 2021 +$20.24 a quarter against −$11.65, and 2022
  +$1.12 against −$10.08. It cut the worst quarter from 18.5% to 12.3% and traded 594 times against 920.
- The best pair (9.04) did not beat the best single (9.77).
- `E200-D1` and `VST-D1` were "better" but not eligible (not enough history before T0; information only). Without the
  T0 rule, `E200-D1` would have replaced `PPST-D1` in the stage-2 trio, and the two PPST pairs among the candidates
  would not exist (`AUDIT.md`).
- Near miss: `PMAX-D1` missed the profit floor by $0.20 a quarter (+$105.13 against +$105.33; `AUDIT.md`).

**Confirmation** (`confirm_xau_top2.csv`, my recomputation, equal to `selection.csv`):

| Variant | Development score | Confirmed score | Mean profit per quarter | Worst-quarter DD | Periods up | Result |
|---|---|---|---|---|---|---|
| Base | 6.32 | 6.28 | +$115.43 | 18.4% | 3 of 5 | |
| `SMB-D1` | 9.77 | 9.84 | +$123.01 | 12.5% | 4 of 5 | still better: **finalist** |
| `PPST-D1&RMI-D1` | 9.04 | 8.94 | +$111.81 | 12.5% | 4 of 5 | still better: **finalist** |
| `PPST-D1&SMB-D1` | 8.80 | 8.67 | +$108.42 | 12.5% | 4 of 5 | still better: third, not a finalist |

On raw ticks `SMB-D1` has 4 periods up, not 5: its 2022 turns to −$0.96 a quarter.

**Finalists:** `SMB-D1`, and the pair `PPST-D1&RMI-D1`.

**The exam** (raw ticks, median of eight timings; `exam_verdict.csv`; the per-period figures, worst-period DD and
periods up are my recomputation from `exam_xau_top2.csv`; per-second scores from `exam_verdict.csv`). T0's merge check
is the weaker one (7 days).

| Window (periods) | Finalist | Score: finalist / base | Per-second score: finalist / base | Mean profit per period: finalist / base | Worst-period DD: finalist / base | Periods up: finalist / base | Base's baskets blocked | Word |
|---|---|---|---|---|---|---|---|---|
| T0 (3) | `SMB-D1` | −8.47 / 4.09 | −8.46 / 4.18 | −$35.43 / +$18.90 | 4.2% / 4.6% | 0 / 2 of 3 | 59.5% | fails |
| T0 (2) | `PPST-D1&RMI-D1` | −9.91 / 1.63 | −9.89 / 1.76 | −$23.52 / +$7.54 | 2.4% / 4.6% | 0 / 1 of 2 | 67.1% | fails (examined on two T0 periods only) |
| T1 (9) | `SMB-D1` | 3.62 / −0.31 | 3.81 / −1.25 | +$16.56 / −$2.70 | 4.6% / 8.8% | 6 / 5 of 9 | 54.7% | passes |
| T1 (9) | `PPST-D1&RMI-D1` | 2.21 / −0.31 | 2.57 / −1.25 | +$10.78 / −$2.70 | 4.9% / 8.8% | 5 / 5 of 9 | 56.1% | passes |
| T2 (6) | `SMB-D1` | 3.20 / −1.35 | 3.69 / −1.55 | +$9.67 / −$8.05 | 3.0% / 6.0% | 4 / 3 of 6 | 63.7% | passes |
| T2 (8) | `PPST-D1&RMI-D1` | 0.78 / −0.98 | 0.43 / −1.31 | +$1.72 / −$5.87 | 2.2% / 6.0% | 2 / 4 of 8 | 59.9% | passes |

- **T0, the clean test.** Top 2 made +$18.90 a quarter (+$41.62, −$19.62, +$34.69). `SMB-D1` lost in each quarter
  (−$26.43, −$24.72, −$55.14). The pair is examined on 2016Q3 and Q4 only, because `RMI-D1` is not warm at 2016Q2's
  start. It lost in both (−$24.72, −$22.32), where the base made −$19.62 and +$34.69. Both finalists blocked more
  than half of the base's baskets. `RMI-D1` counts as warm at 2016Q4's start by the 7-day merge check only; a 182-day
  check there would have failed, and the pair would not have been a finalist (section 13).
- **T1 and T2 (second use).** Both turned Top 2's loss into a profit, as round 1's `SLOPE100-D1` had (round 1's
  `MSD-D1` made a profit in T1 but only lost less in T2: −$1.13 against −$5.87 a quarter, its section 5). In T1 they
  also roughly halved the worst quarter's drawdown. Their word is "passes", not "passes (loses less)": the finalists
  made money. But the bar is low there: on both windows even the always-block reference "passes (loses less)" (base
  rate below).
- **`SMB-D1` is examined on 6 of T2's 8 periods.** Its stronger (182-day) merge check fails at the start of 2017Q1 and
  2017Q2 (`warmup_XAUUSDm.csv`), so the warm-up rule leaves those two out, and the base is compared on the same six.
- **Verdicts:** both "fails the exam (T0)". Per second every word is the same (`exam_sec_xau_top2.csv`).
- The continuous T2 accounts over the whole window (`exam_verdict.csv`): `SMB-D1` $2,077 (max DD 3.0%, growth / DD
  0.68), the pair $2,007 (3.8%, 0.05), Top 2 $1,952 (7.6%, −0.17).

**Base rate** (information; my recomputation from `baserate_xau_top2.csv`): 12 of 26 eligible singles passed T0, among
them all three `ADX20` rows, `E200-H1`, `E200-H4` and `DE50-D1`. The two finalists, picked on Development, failed it.
17 passed T1 (6 of them "loses less") and 20 passed T2 (6 "loses less"). The always-block reference fails T0 and
"passes (loses less)" on T1 and T2. None of T0's passers can become a candidate now: a filter picked on T0 would have no
clean test left.

**The money** (`bot_filters_trend__metrics.csv`; 1y ranges from `compare_xau_top2.csv`):

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $8,545 | +$6,545 | 19.9% | 17.1% | 1.16 | 1,316 |
| 8y (mixed) | `SMB-D1` | $8,599 | +$6,599 | 20.0% | 20.1% | 0.99 | 844 |
| 8y (mixed) | `PPST-D1&RMI-D1` | $7,572 | +$5,572 | 18.1% | 13.2% | 1.37 | 760 |
| 5y (in) | Base | $8,880 | +$6,880 | 34.7% | 15.3% | 2.27 | 814 |
| 5y (in) | `SMB-D1` | $7,463 | +$5,463 | 30.1% | 20.6% | 1.46 | 534 |
| 5y (in) | `PPST-D1&RMI-D1` | $7,566 | +$5,566 | 30.5% | 13.2% | 2.31 | 506 |
| new = T1 (out) | Base | $1,910 | −$90 | −2.1% | 10.7% | −0.20 | 358 |
| new = T1 (out) | `SMB-D1` | $2,186 | +$186 | 4.2% | 4.7% | 0.91 | 223 |
| new = T1 (out) | `PPST-D1&RMI-D1` | $2,120 | +$120 | 2.8% | 6.4% | 0.43 | 195 |
| T0 (out) | Base | $2,062 | +$62 | 4.2% | 5.9% | 0.70 | 116 |
| T0 (out) | `SMB-D1` | $1,898 | −$102 | −6.7% | 7.8% | −0.85 | 62 |
| T0 (out) | `PPST-D1&RMI-D1` | $1,892 | −$108 | −7.1% | 6.5% | −1.10 | 49 |
| 1y (in) | Base | $4,018 ($3,662 to $4,353) | +$2,018 | 101.0% | 17.3% | 5.83 | 157 |
| 1y (in) | `SMB-D1` | $3,302 ($2,460 to $3,460) | +$1,302 | 65.2% | 23.6% | 2.76 | 101 |
| 1y (in) | `PPST-D1&RMI-D1` | $3,539 ($2,845 to $3,561) | +$1,539 | 77.0% | 14.5% | 5.30 | 100 |

- **`SMB-D1`** made less money where it was chosen (5y, 1y), with a higher max DD than the base there. Out of sample it
  made more on "new" and lost on T0. Over 8 years it ended $54 above the base, with a higher max DD.
- **`PPST-D1&RMI-D1`** made less than the base on every window except "new". It had a lower max DD than the base on
  8y, 5y, "new" and 1y, and a loss with a higher max DD on T0.
- As in round 1, the yardstick and the accounts disagree. In Development `SMB-D1` kept 103% of the base's profit per
  quarter, yet its 5-year account made $1,417 less (my difference). It made more than the base in 2021-2023 but less in
  2025-26 (+$387.48 a quarter against +$442.73). The yardstick starts every quarter from a fresh $2,000, while the
  accounts compound, so the late, larger years weigh more.

**Answer: not improved. Nothing goes live.**

## 6. BTC Top 2

**Tried:** 31 singles; no pairs, because no single beat the base; 26 eligible.

**Development** (in-sample; `dev_btc_top2.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | the design as it runs | 4.63 | +$45.38 | 100% | 9.8% | 4 of 5 | 755 | |
| `VST-H4` | 4H Volume SuperTrend AI direction | 3.72 | +$36.54 | 81% | 9.8% | 4 of 5 | 687 | no: lower score, profit below 90% |
| `E200-H1` | 1H close above / below the EMA200 | 3.42 | +$36.27 | 80% | 10.6% | 4 of 5 | 750 | no: lower score, profit below 90% |
| `ST-H4` | 4H Supertrend direction | 3.22 | +$31.83 | 70% | 9.9% | 4 of 5 | 671 | no: lower score, profit below 90% |
| `RMI-H4` | 4H RMI Trend Sniper state | 2.74 | +$29.48 | 65% | 10.8% | 3 of 5 | 677 | no: lower score, 3 periods up, profit below 90% |
| `ST-H1` | 1H Supertrend direction | 2.33 | +$26.68 | 59% | 11.5% | 5 of 5 | 754 | no: lower score, profit below 90% |

- **No filter raised the score.** The best eligible one, the 1H EMA200, kept 80% of the profit.

**Confirmation, finalists and exam:** none ("no filter improved it", `FINALISTS.md`).

**Base rate** (information; my recomputation from `baserate_btc_top2.csv`): 15 of 26 eligible singles passed T0, 6 of
them "loses less", because the base lost there (−$2.48 a quarter per second; BTC's six-week stub weighs as a full
quarter, and T0's merge check is the weaker one, 7 days). 6 of 26 passed T1. The always-block reference "passes
(loses less)" on T0 and fails T1.

**The money** (the base, for reference; `bot_filters_trend__metrics.csv`, `compare_btc_top2.csv`):

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $4,149 | +$2,149 | 9.5% | 16.6% | 0.57 | 1,110 |
| 5y (in) | Base | $3,919 | +$1,919 | 14.4% | 16.1% | 0.90 | 675 |
| new = T1 (out) | Base | $2,081 | +$81 | 1.9% | 2.3% | 0.84 | 322 |
| T0 (out) | Base | $1,995 | −$5 | −0.4% | 0.9% | −0.48 | 85 |
| 1y (in) | Base | $2,119 ($1,998 to $2,197) | +$119 | 5.9% | 13.1% | 0.45 | 138 |

**Answer: not improved. Nothing goes live.**

## 7. BTC Turtle System 2 + bot votes

**Tried:** 31 singles, 3 pairs and 7 exits (41 variants); 26 singles and all 7 exits eligible. Scores have three
decimals here, because the differences are small.

**Development** (in-sample; `dev_btc_turtle.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | the design as it runs | 4.056 | +$103.07 | 100% | 25.4% | 5 of 5 | 53 | |
| `PSX-H1&SMB-H4` (**finalist**) | 1H Precision Sniper trend state and 4H Smart Money Breakout last break | 4.354 | +$110.66 | 107% | 25.4% | 5 of 5 | 50 | **yes** |
| `SMB-H4&ADX20-H4` (**finalist**) | 4H Smart Money Breakout last break and 4H ADX above 20 | 4.284 | +$108.89 | 106% | 25.4% | 5 of 5 | 48 | **yes** |
| `SMB-H4` (candidate) | 4H Smart Money Breakout last break | 4.255 | +$108.14 | 105% | 25.4% | 5 of 5 | 51 | **yes** |
| `PSX-H1&ADX20-H4` | 1H Precision Sniper trend state and 4H ADX above 20 | 4.241 | +$107.80 | 105% | 25.4% | 5 of 5 | 48 | **yes** |
| `PSX-H1` | 1H Precision Sniper trend state | 4.155 | +$105.60 | 102% | 25.4% | 5 of 5 | 52 | **yes** |

The seven exits (all eligible, none "better"):

| Exit | Score | Share | Worst-quarter DD | Periods up | Trades |
|---|---|---|---|---|---|
| on a daily AlphaTrend SELL / BUY label against the trade (`X-AT-D1`) | 2.847 | 75% | 27.0% | 4 of 5 | 54 |
| on a 4H Supertrend flip (`X-ST-H4`) | 2.544 | 48% | 19.6% | 4 of 5 | 74 |
| on a 4H PPST flip (`X-PPST-H4`) | 2.519 | 52% | 21.5% | 4 of 5 | 67 |
| on a daily Supertrend flip (`X-ST-D1`) | 2.492 | 61% | 25.4% | 4 of 5 | 54 |
| on a 4H PMax flip (`X-PMAX-H4`) | 2.048 | 48% | 24.0% | 4 of 5 | 61 |
| on a daily PMax flip (`X-PMAX-D1`) | 4.056 | 100% | 25.4% | 5 of 5 | 53 |
| on a daily PPST flip (`X-PPST-D1`) | 4.056 | 100% | 25.4% | 5 of 5 | 53 |

- **The changes are small.** The Turtle traded 53 times in 23 quarters. `PSX-H1&SMB-H4` changed 5 of the 23 quarters
  and `SMB-H4&ADX20-H4` 8 (my count). The worst quarter (1 Jan to 1 Apr 2021, 25.4%) did not change.
- 12 variants were "better", two of them not eligible (`E200-D1`, `VST-H4`). `PMAX-H4` counts as "better" with a mean
  profit less than a cent a quarter above the base's (score 4.0557 against 4.0556).
- Five variants equal the base on all 24 accounts: `PSX-H4`, `E200-H1`, `E200-H4` and the exits `X-PMAX-D1` and
  `X-PPST-D1` (`AUDIT.md`).
- The other five exits cut the trades short (54 to 74 trades against 53) and kept 48% to 75% of the profit per
  quarter. On the five-year account three of them ended above the base (`X-AT-D1` $3,631, `X-ST-H4` $3,603, `X-ST-D1`
  $3,579 against $3,547; the 5y rows of `dev_btc_turtle.csv`), so the yardstick and the accounts disagree here too.

**Confirmation:** none. The M1-bar model has no loop timing, so the finalists are the top two candidates by Development
score (PREREG 6).

**Finalists:** `PSX-H1&SMB-H4` and `SMB-H4&ADX20-H4`.

**The exam** (M1-bar model; `exam_verdict.csv`; the per-period figures, worst-period DD and periods up are my
recomputation from `exam_btc_turtle.csv`). T0's merge check is the weaker one (7 days), and BTC's six-week stub weighs
as much as a full quarter.

| Window (periods) | Finalist | Score: finalist / base | Mean profit per period: finalist / base | Worst-period DD: finalist / base | Periods up: finalist / base | Base's baskets blocked | Word |
|---|---|---|---|---|---|---|---|
| T0 (3) | `PSX-H1&SMB-H4` | −0.065 / −0.065 | −$0.10 / −$0.10 | 1.6% / 1.6% | 1 / 1 of 3 | 0.0% | passes (loses less) |
| T0 (3) | `SMB-H4&ADX20-H4` | −0.065 / −0.065 | −$0.10 / −$0.10 | 1.6% / 1.6% | 1 / 1 of 3 | 0.0% | passes (loses less) |
| T1 (9) | `PSX-H1&SMB-H4` | 17.865 / 17.555 | +$104.90 / +$103.08 | 5.9% / 5.9% | 6 / 6 of 9 | 6.7% | passes |
| T1 (9) | `SMB-H4&ADX20-H4` | 17.865 / 17.555 | +$104.90 / +$103.08 | 5.9% / 5.9% | 6 / 6 of 9 | 6.7% | passes |

- **T0 did not test them.** The Turtle traded twice in T0 (2018Q2 +$15.23, 2018Q3 −$15.54, nothing in the stub). The
  finalists blocked nothing and equal it to the cent. The base's mean is below 0, so the word is "passes (loses less)".
- **T1 (second use):** they changed one quarter, 2019Q4: one trade fewer and −$19.20 against −$35.55. Their continuous
  T1 account is identical to the base's ($2,857.89).
- The two finalists are identical on both windows.
- **Verdicts:** both "passes the exam". But a pass that includes "passes (loses less)" cannot support a live proposal
  (PREREG 7.1, 7.2), so `supports_live` is false for both (`exam_verdict.csv`).

**Base rate** (information; my recomputation from `baserate_btc_turtle.csv`): on T0, 24 of 26 eligible singles "pass
(loses less)", and so does the always-block reference. With two trades in T0, almost nothing changes the result. On T1,
20 of 26 pass, 13 of them because they are identical to the base in every T1 period. The always-block reference fails
T1.

**The money** (`bot_filters_trend__metrics.csv`, `compare_btc_turtle.csv`; M1 bars, one run, so no 1y range):

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $7,815 | +$5,815 | 18.6% | 32.5% | 0.57 | 60 |
| 8y (mixed) | `PSX-H1&SMB-H4` | $8,091 | +$6,091 | 19.1% | 30.9% | 0.62 | 57 |
| 8y (mixed) | `SMB-H4&ADX20-H4` | $7,369 | +$5,369 | 17.7% | 35.0% | 0.51 | 57 |
| 5y (in) | Base | $3,547 | +$1,547 | 12.1% | 38.4% | 0.32 | 41 |
| 5y (in) | `PSX-H1&SMB-H4` | $4,239 | +$2,239 | 16.2% | 35.2% | 0.46 | 39 |
| 5y (in) | `SMB-H4&ADX20-H4` | $3,395 | +$1,395 | 11.2% | 40.3% | 0.28 | 39 |
| new = T1 (out) | Base, and both finalists | $2,858 | +$858 | 18.2% | 9.4% | 1.93 | 14 |
| T0 (out) | Base, and both finalists | $1,982 | −$18 | −1.4% | 2.8% | −0.51 | 2 |
| 1y (in) | Base | $3,039 | +$1,039 | 52.0% | 22.4% | 2.32 | 7 |
| 1y (in) | `PSX-H1&SMB-H4` | $3,039 | +$1,039 | 52.0% | 22.4% | 2.32 | 7 |
| 1y (in) | `SMB-H4&ADX20-H4` | $2,635 | +$635 | 31.8% | 23.4% | 1.36 | 7 |

- `PSX-H1&SMB-H4` ended above the base over 5 and 8 years with a lower max DD. On "new", T0 and the last year it
  equals the base, so its extra profit was made in the years it was chosen on.
- `SMB-H4&ADX20-H4` ended below the base on 8y, 5y and 1y, with a higher max DD.

**Answer: "passes the exam", but the pass cannot support a live proposal, and the sealed windows barely tested it.
Nothing goes live. No Supertrend-family exit was "better" than the Turtle in Development.**

## 8. Gold Top 2 + `SLOPE100-D1` (stacked; information-weighted)

**What it is.** Top 2 with round 1's daily MA100 slope filter: longs only while the daily MA100 is above its value five
days earlier, shorts only while it is below. Round 1 chose it on Development, and this round took it as a base because
it passed round 1's T1 and T2, so only T0 and the forward window can test it, and its verdict never supports a live
proposal by itself (PREREG 7.3). Its own filter needs 104 daily bars, so it is warm only from 2016Q3: T0 is examined
on 2016Q3 and Q4.

**Tried:** 31 singles (26 eligible); no pairs, because only one single beat its score.

**Development** (in-sample; `dev_xau_top2_s100.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | Top 2 + `SLOPE100-D1` (round 1's finalist) | 9.42 | +$115.99 | 100% | 12.3% | 4 of 5 | 610 | |
| `SMB-D1` (**finalist**) | daily Smart Money Breakout last break | 9.68 | +$119.21 | 103% | 12.3% | 5 of 5 | 555 | **yes** |
| `E200-D1` | daily close above / below the EMA200 (not eligible) | 9.35 | +$115.12 | 99% | 12.3% | 4 of 5 | 542 | no: lower score |
| `PPST-D1` | daily Pivot Point SuperTrend trend | 9.08 | +$111.82 | 96% | 12.3% | 4 of 5 | 463 | no: lower score |
| `RMI-D1` | daily RMI Trend Sniper state | 8.84 | +$108.85 | 94% | 12.3% | 4 of 5 | 497 | no: lower score |
| `PMAX-D1` | daily Profit Maximizer direction | 8.77 | +$107.96 | 93% | 12.3% | 4 of 5 | 483 | no: lower score |

- Only `SMB-D1` raised the score. It changed 7 of the 23 quarters (my count) and turned 2021 positive (+$4.97 a quarter
  against −$18.88).

**Confirmation** (`confirm_xau_top2_s100.csv`): `SMB-D1` 9.80 against the base's 9.61 on raw ticks, 5 periods up against
4: still better, finalist.

**The exam** (raw ticks; `exam_verdict.csv`; the per-period figures, worst-period DD and periods up are my
recomputation from `exam_xau_top2_s100.csv`; per-second scores from `exam_verdict.csv`). T0's merge check is the
weaker one (7 days).

| Window (periods) | Score: finalist / base | Per-second score: finalist / base | Mean profit per period: finalist / base | Worst-period DD: finalist / base | Periods up: finalist / base | Base's baskets blocked | Word |
|---|---|---|---|---|---|---|---|
| T0 (2) | −9.79 / −3.78 | −9.76 / −3.67 | −$25.39 / −$10.84 | 2.6% / 2.9% | 0 / 1 of 2 | 17.0% | fails (examined on two T0 periods only) |
| T1 (9), information | 3.10 / 3.18 | 3.32 / 3.73 | +$14.19 / +$14.53 | 4.6% / 4.6% | 5 / 5 of 9 | 20.6% | fails |
| T2 (6), information | 5.70 / 3.52 | 5.97 / 4.36 | +$8.70 / +$11.90 | 1.5% / 3.4% | 3 / 5 of 6 | 43.2% | fails |

- On T0's two quarters the stacked base lost $10.84 a quarter (−$24.72, +$3.04), and `SMB-D1` lost more (−$24.72,
  −$26.05).
- `SMB-D1` counts as warm at 2016Q4's start by the 7-day merge check only. With a 182-day check there, this T0 would
  very likely have been "not examinable" (section 13).
- **Verdict:** "information-weighted: T0 fails". Per second the words are the same (`exam_sec_xau_top2_s100.csv`).
- The continuous T2 accounts (information; `exam_verdict.csv`): `SMB-D1` $2,074 (max DD 3.4%, growth / DD 0.58), the
  stacked base $2,125 (3.3%, 1.01).

**Base rate** (information; my recomputation from `baserate_xau_top2_s100.csv`): 23 of 26 singles passed T0 (4 "loses
less"), because the stacked base lost there; 13 passed T1 and 2 passed T2. The always-block reference "passes (loses
less)" on T0 and fails T1 and T2. The code compares it with the base on all three T0 quarters (DEVIATIONS 2, item 18),
where the stacked base lost $8.29 a quarter per second.

**The money** (`bot_filters_trend__metrics.csv`; 1y ranges from `compare_xau_top2_s100.csv`). "New" is T1, information
for a stacked base. The T0 account runs over all of T0, including 2016Q2, where its own filter is not warm.

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $8,314 | +$6,314 | 19.5% | 21.1% | 0.92 | 887 |
| 8y (mixed) | `SMB-D1` | $8,593 | +$6,593 | 20.0% | 20.1% | 0.99 | 782 |
| 5y (in) | Base | $7,490 | +$5,490 | 30.2% | 19.4% | 1.56 | 554 |
| 5y (in) | `SMB-D1` | $7,541 | +$5,541 | 30.4% | 19.9% | 1.53 | 525 |
| new = T1 (information) | Base | $2,182 | +$182 | 4.2% | 4.7% | 0.89 | 250 |
| new = T1 (information) | `SMB-D1` | $2,165 | +$165 | 3.8% | 4.6% | 0.82 | 200 |
| T0 (out) | Base | $1,980 | −$20 | −1.4% | 6.4% | −0.21 | 57 |
| T0 (out) | `SMB-D1` | $1,950 | −$50 | −3.3% | 6.3% | −0.52 | 52 |
| 1y (in) | Base | $3,429 ($2,465 to $3,516) | +$1,429 | 71.5% | 22.7% | 3.16 | 104 |
| 1y (in) | `SMB-D1` | $3,302 ($2,460 to $3,460) | +$1,302 | 65.2% | 23.6% | 2.76 | 101 |

**Answer: not improved. Nothing goes live.**

## 9. Gold Top 2 + `MSD-D1` (stacked; information-weighted)

**What it is.** Top 2 with round 1's daily Market Structure Dashboard filter: longs only while its bias is LEAN BULL or
BULLISH, shorts only while it is LEAN BEAR or BEARISH. This is round 1's demo candidate. Its own filter is warm on no
T0 period (the dashboard's weekly row is first ready on 21 Jan 2017; PREREG 7.3), so its T0 is "not examinable". Its
T2 is worded "not examinable (warm-up)" for every variant too (DEVIATIONS 5). Only the forward window can test it.

**Tried:** 31 singles and 3 pairs (34 variants); 26 singles eligible.

**Development** (in-sample; `dev_xau_top2_msd.csv`, my recomputation):

| Variant | Filter in words | Score | Mean profit per quarter | Share | Worst-quarter DD | Periods up | Trades | Better? |
|---|---|---|---|---|---|---|---|---|
| **Base** | Top 2 + `MSD-D1` (round 1's finalist) | 9.27 | +$114.19 | 100% | 12.3% | 4 of 5 | 448 | |
| `VST-H4` | 4H Volume SuperTrend AI direction (information only) | 12.68 | +$94.41 | 83% | 7.4% | 4 of 5 | 317 | no: profit below 90% |
| `ST-H4` | 4H Supertrend direction | 11.19 | +$83.91 | 73% | 7.5% | 3 of 5 | 315 | no: 3 periods up, profit below 90% |
| `PMAX-H4` | 4H Profit Maximizer direction | 10.34 | +$78.57 | 69% | 7.6% | 3 of 5 | 308 | no: 3 periods up, profit below 90% |
| `ST-D1` | daily Supertrend direction | 10.05 | +$90.77 | 79% | 9.0% | 3 of 5 | 322 | no: 3 periods up, profit below 90% |
| `DE50-D1` | daily close above / below the EMA50 | 9.36 | +$115.20 | 101% | 12.3% | 3 of 5 | 387 | no: 3 periods up |

- Five rows raised the score (four of them by cutting the drawdown further), but none was "better": each lost a period
  or too much profit. Its three pairs scored 8.46 to 9.03, below the base.

**Finalists and exam:** none ("no filter improved it", `FINALISTS.md`).

**Base rate** (information): T0 and T2 are not examinable for its singles; on T1, 7 of 26 passed (my recomputation
from `baserate_xau_top2_msd.csv`). The always-block reference, which the code compares on every period the data rule
keeps (DEVIATIONS 2, item 18), "passes (loses less)" on T0 and T2, where the stacked base lost per second (−$36.61 and
−$1.87 a quarter, my computation), and fails T1.

**The money** (the base, for reference; `bot_filters_trend__metrics.csv`, `compare_xau_top2_msd.csv`). On 8y, 5y,
"new" and 1y these are round 1's `MSD-D1` accounts (`bot_filters__metrics.csv`). The T0 account is this round's own
run, with a filter that is not warm there, so it does not test `MSD-D1`.

| Window | Account | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|---|
| 8y (mixed) | Base | $8,209 | +$6,209 | 19.3% | 11.0% | 1.76 | 634 |
| 5y (in) | Base | $7,586 | +$5,586 | 30.6% | 12.2% | 2.50 | 404 |
| new = T1 (information) | Base | $2,213 | +$213 | 4.9% | 4.6% | 1.06 | 174 |
| T0 (out; filter not warm) | Base | $1,895 | −$105 | −6.9% | 8.1% | −0.86 | 47 |
| 1y (in) | Base | $3,430 ($2,730 to $3,447) | +$1,430 | 71.6% | 12.5% | 5.72 | 55 |

**Answer: not improved. Nothing goes live.** This round neither confirms nor contradicts round 1's suggestion of a
demo test for it.

## 10. All bases at a glance

**Each family on each base in Development** (in-sample; my recomputation from `dev_<base>.csv`). Each cell gives the
charts on which the family was "better" (bold), else "none". In brackets: the best row that was "better", or, where
none was, the family's best row (chart, score, share of the base's profit). Not every bold row is eligible: VST is
information only, and `E200-D1` is not examinable on T0.

| Filter | Gold V3-lite | Gold Top 1 | Gold Top 2 | BTC Top 2 | BTC Turtle | Top 2 + SLOPE100-D1 | Top 2 + MSD-D1 |
|---|---|---|---|---|---|---|---|
| Supertrend direction | none (4H: 1.56, 44%) | **4H** (4H: 8.07, 159%) | **1H** (1H: 6.84, 96%) | none (4H: 3.22, 70%) | **4H** (4H: 4.064, 100.2%) | none (daily: 7.51, 74%) | none (4H: 11.19, 73%) |
| Profit Maximizer direction | none (1H: 2.68, 88.6%) | **1H** (1H: 4.67, 111%) | none (daily: 7.28, 89.8%) | none (1H: 1.74, 41%) | **4H** (4H: 4.0557, 100.0%) | none (daily: 8.77, 93%) | none (4H: 10.34, 69%) |
| Pivot Point SuperTrend trend | none (daily: 2.82, 52%) | **1H, 4H** (1H: 6.91, 134%) | **daily** (daily: 8.57, 93%) | none (4H: 1.93, 54%) | none (4H: 3.990, 98%) | none (daily: 9.08, 96%) | none (1H: 8.83, 77%) |
| AlphaTrend colour | none (1H: 2.67, 42%) | **4H** (4H: 4.87, 114%) | none (1H: 5.74, 74%) | none (1H: 1.42, 37%) | none (4H: 1.827, 49%) | none (1H: 6.31, 63%) | none (1H: 8.97, 57%) |
| RMI Trend Sniper state | none (daily: 2.56, 47%) | none (1H: 3.54, 84%) | **daily** (daily: 8.72, 92%) | none (4H: 2.74, 65%) | **1H** (1H: 4.097, 101%) | none (daily: 8.84, 94%) | none (daily: 9.16, 99%) |
| Precision Sniper trend state | none (daily: 2.52, 46%) | none (4H: 2.87, 81%) | none (daily: 7.06, 85%) | none (4H: 1.97, 45%) | **1H** (1H: 4.155, 102%) | none (daily: 8.61, 91%) | none (4H: 9.22, 83%) |
| Smart Money Breakout last break | none (daily: 3.91, 72%) | none (1H: 2.46, 71%) | **daily** (daily: 9.77, 103%) | none (1H: 1.75, 50%) | **1H, 4H** (4H: 4.255, 105%) | **daily** (daily: 9.68, 103%) | none (daily: 8.94, 96%) |
| EMA200 side | none (daily: 3.13, 58%) | none (1H: 2.71, 109%) | **daily**, not eligible (daily: 8.60, 90.5%) | none (1H: 3.42, 80%) | **daily**, not eligible (daily: 4.131, 102%) | none (daily: 9.35, 99%) | none (4H: 8.97, 97%) |
| ADX above 20 | none (1H: 2.35, 80%) | none (1H: 3.80, 89.4%) | none (daily: 5.09, 61%) | none (1H: 2.27, 62%) | **4H** (4H: 4.142, 102%) | none (daily: 6.76, 71%) | none (daily: 7.58, 71%) |
| Daily EMA50 side | none (daily: 3.06, 56%) | none (daily: 1.92, 53%) | none (daily: 5.71, 89.1%) | none (daily: 1.17, 27%) | none (daily: 3.914, 97%) | none (daily: 6.27, 85%) | none (daily: 9.36, 101%) |
| Volume SuperTrend AI (information only) | none (daily: 2.63, 48%) | **1H, 4H** (4H: 5.72, 134%) | **daily** (daily: 7.06, 94%) | none (4H: 3.72, 81%) | **4H** (4H: 4.153, 102%) | none (daily: 8.07, 86%) | none (4H: 12.68, 83%) |

- **No family helped everywhere.** Smart Money Breakout was the eligible family that was "better" most often (four rows
  on three bases: gold Top 2's daily, the stacked base's daily, the Turtle's 1H and 4H). But it cut V3-lite's profit by
  28% or more and kept at most half of BTC Top 2's.
- **The video's context filters** (the EMA200, ADX above 20 and the daily EMA50): only the Turtle's 4H ADX row was
  "better" and eligible. The daily EMA200 row was "better" on gold Top 2 and on the Turtle, but it is not eligible (not
  enough history before T0). None of them was "better" on V3-lite, Top 1 or BTC Top 2.
- **Pairs** (stage 2): of the 15, 7 were "better": one on Top 1, all three on Top 2, all three on the Turtle. Pairs
  became finalists on Top 2 and the Turtle; on gold Top 2 no pair beat the best single.

**The forward period** (13 Nov 2026 to the end of the data: 26 Nov 00:00 UTC for gold, 27 Nov 00:00 UTC for BTC;
information; `forward_<base>.csv`). One continuous $2,000 account each. Every finalist equals its base to the cent:

| Base | Base | Finalists |
|---|---|---|
| Gold V3-lite | +$202.83 | (no finalist) |
| Gold Top 1 | +$78.37 | `ST-H4` +$78.37; `PPST-H1` +$78.37 |
| Gold Top 2 | +$249.87 | `SMB-D1` +$249.87; `PPST-D1&RMI-D1` +$249.87 |
| BTC Top 2 | +$51.63 | (no finalist) |
| BTC Turtle | +$346.37 | `PSX-H1&SMB-H4` +$346.37; `SMB-H4&ADX20-H4` +$346.37 |
| Top 2 + `SLOPE100-D1` | +$249.87 | `SMB-D1` +$249.87 |
| Top 2 + `MSD-D1` | +$249.87 | (no finalist) |

The filters did not change one trade in these two weeks. `exam_verdict.csv` words each finalist's forward window
"passes", which with identical accounts only means "no worse".

**The graphs.** The equity, drawdown, risk/return and family graphs of the accounts are in `img/` (listed in
`img/graphs.csv`), drawn by `backtesting/research/study_graphs.py` from the comparison page's files. On gold, each
equity graph draws four of the five finalists; the one left out is in the drawdown and risk/return graphs (8y and
"new": Top 1 + `ST-H4`; 5y: Top 1 + `PPST-H1`; 1y: Top 2 + `SMB-D1`; T0: Top 2 + `PPST-D1&RMI-D1`). The bases are
lettered in the risk/return graphs. Gold's T0 equity graph draws no base, no FINAL10 design and no buy-and-hold
(FINAL10 and the benchmarks have no T0 row). Its finalists' bases ended at $2,175 (Top 1), $2,062 (Top 2) and $1,980
(Top 2 + `SLOPE100-D1`), and every finalist ended below its base: compare them in `img/risk_return_XAUUSDm_t0.png` and
in the T0 rows of the tables. The family graphs show each family's best row, picked in hindsight (`img/graphs.csv`), so
they flatter every family. The interactive versions are this folder's `index.html` and the comparison page
`backtest_results/compare/index.html` ("The pages", at the top).

![Gold, T0 (1 Apr 2016 to 1 Jan 2017), the clean test: four of the five finalists, no base (each ended below its base)](img/equity_XAUUSDm_t0.png)

![Gold, "new" (T1, 13 Nov 2018 to 1 Jan 2021): the finalists against the bots' designs and buy-and-hold](img/equity_XAUUSDm_new.png)

![Gold, 8 years: the finalists against the bots' designs and buy-and-hold](img/equity_XAUUSDm_8y.png)

![BTC, 8 years: the Turtle's two finalists against the bases, FINAL10's designs and buy-and-hold (log scale)](img/equity_BTCUSDm_8y.png)

The same for 5 years and the last year: `img/equity_<symbol>_5y.png`, `img/equity_<symbol>_1y.png`, and for BTC's T0
`img/equity_BTCUSDm_t0.png`. The drawdown graphs are `img/drawdown_<symbol>_<window>.png`, the risk/return graphs
`img/risk_return_<symbol>_<window>.png`.

## 11. Multiple testing across rounds 1 and 2

The more variants you try, the more likely the best one looks good by luck. PREREG 9 asks for two checks on the
five-year accounts (13 Nov 2021 to 13 Nov 2026, daily profit and loss), over every variant run on the design in rounds 1
and 2 together. The settings are round 1's: a mean block of eight weeks, 5,000 resamples, seed 20261128
(`multiple_testing.csv`).

| Base | Variants, rounds 1 + 2 | SPA p, both rounds (best variant) | Reality Check p | SPA p, round 2 alone (best) | Made more than the base over 5 years (my count) | DSR, best 5-year Sharpe | DSR, best Development score |
|---|---|---|---|---|---|---|---|
| Gold V3-lite | 96 (62 + 34) | 0.85 (`LGATE200-D1`, round 1) | 0.85 | 1.00 (`PMAX-H1`) | 1 (round 1's) | 0.980 (`LGATE200-D1`) | 0.918 (`SGATE200-H4`) |
| Gold Top 1 | 96 (62 + 34) | 0.36 (`LGATE200-H1`, round 1) | 0.46 | 0.83 (`ST-H4`) | 8 (5 + 3) | 0.986 (`LGATE200-H1`) | 0.974 (`ST-H4`) |
| Gold Top 2 | 96 (62 + 34) | 1.00 (`LARSI-H1`, round 1) | 0.997 | 1.00 (`PPST-D1&RMI-D1`) | 0 | 0.9997 (`SIDE50-D1&MSD-D1`) | 0.990 (`SMB-D1`) |
| BTC Top 2 | 90 (59 + 31) | 0.82 (`QQE-H4`, round 1) | 0.91 | 1.00 (`E200-H1`) | 4 (round 1's) | 0.895 (`SLOPE50-H1`) | 0.835 (`QQE-H4`) |
| BTC Turtle | 107 (66 + 41) | 0.69 (`SGATE200-D1&LARSI-H1`, round 1) | 0.49 | 0.81 (`PMAX-H4`) | 43 (31 + 12) | 0.906 (`TREND200-D1`) | 0.834 (`SGATE200-D1&LARSI-H1`) |
| Top 2 + `SLOPE100-D1` | its own 31 | 0.96 (`SMB-D1`) | 0.97 | (the same) | 1 | 0.996 (`PPST-D1`) | 0.984 (`SMB-D1`) |
| Top 2 + `MSD-D1` | its own 34 | 0.73 (`DE50-D1`) | 0.80 | (the same) | 2 | 0.9996 (`DE50-D1`) | 0.9996 (`VST-H4`) |

- The "made more" counts are mine: round 1's from its `RESULTS.md` section 7, round 2's from the five-year rows of
  `dev_<base>.csv`.
- On the Turtle 92 of the 107 variants entered the test (the file's `n_in_bootstrap`). The other 15 equal the base on
  every day, so they add nothing to it: round 1's 10 (its section 7) and this round's 5 (`AUDIT.md`).
- For the stacked bases, the SPA runs over their own variants, and the deflated Sharpe uses N = 161: every variant run on
  gold Top 2 in both rounds, the stacked bases' included (PREREG 9; DEVIATIONS 2, item 19).

**Hansen's SPA test** asks: does any variant earn more per day than its base, after allowing for the number of variants
tried? A p-value of 0.05 or less would be convincing. The lowest here is 0.36, on gold Top 1, and it comes from round
1's 1H MA200 gate. Over round 2's variants alone the lowest is 0.73 (Top 2 + `MSD-D1`), and 0.81 on the five primary
bases. On gold Top 2, none of the 96 variants made more than the base over these five years, so the test has nothing
to find. **White's Reality Check** asks the same question from the same resamples (PREREG 9); its lowest p-value here
is 0.46, also on gold Top 1.

**The deflated Sharpe ratio (DSR)** is, roughly, the chance that the best variant's Sharpe ratio is real (above 0)
after allowing for the number of tries. 0.95 would be convincing. On gold it is 0.92 to 0.9997. But round 1 found that
the gold bases themselves score almost as high (0.94 to 0.98, its section 7). So these high values mostly show the gold
designs' own positive Sharpe in these in-sample years, not a gain from a filter. On BTC no DSR reaches 0.95.

**What it means.** On the five-year accounts no filter of either round beats its base by more than luck could explain.

**The cumulative count** (study 4's `cumulative_count.csv`, its PREREG 7.9). This round ran 167 variants on gold and 72
on BTC. Counting studies 1 to 4, both rounds of study 3, the ladder study and FINAL10, at least 3,695 rules, variants
and designs have been run on gold and 3,278 on BTC: 6,973 in all. That is a lower bound, because other searches on the
same two markets are not counted row by row (`improve/`, `balke/`, `optimise/`, `sweeps/`, `levers/`, `robustness/`,
`candidates/`). Study 4 is the fourth study of its kind on these two markets. With this many tries, a good-looking
backtest is cheap, and the sealed windows and the forward data are the better guide.

## 12. Compared with round 1 and FINAL10

**With round 1** (`backtest_results/bot_filters/RESULTS.md`).
- Round 1 tried 311 variants and this round 239. Round 1's only exam passes were gold Top 2's two daily filters, on T1
  and T2. This round's best gold Top 2 filters repeated that on T1 and T2, but failed T0, the one window no filter had
  been scored on.
- **T0 on round 1's daily filters** (information; no plan defines a word for this comparison). On T0's two quarters
  where `SLOPE100-D1` is warm (2016Q3 and Q4), Top 2 + `SLOPE100-D1` lost $10.84 a quarter, while Top 2 itself made
  +$7.54 (`exam_verdict.csv`: the stacked base of `xau_top2_s100`, and Top 2's base on the same two periods in the
  `PPST-D1&RMI-D1` row). `MSD-D1` is not warm on T0, so T0 says nothing about it. In the forward weeks both equal Top 2.
- **Gold Top 1:** the Top 1 finalists of both rounds owe their Development gain to 2025-26, and all four failed out of
  sample. For this round's `ST-H4` most of it is one quarter, 13 Nov 2025 to 13 Feb 2026: +$1,922.42 against the
  base's −$25.69, about 79% of its gain (`PPST-H1`'s +$1,770.88 there is more than all of its gain). Round 1's 1H MA200
  gate made +$981.83 in that quarter, about 41% of its gain; round 1 says the quarter "carries much of it" (its
  section 3). My computation, from both rounds' `dev_xau_top1.csv`: that quarter is one of the five of the 2025-26
  period, so it weighs 1/25 in the mean profit per quarter; its difference from the base's, divided by 25, is set
  against the variant's gain in mean profit per quarter.
- **BTC Top 2:** round 1 found one filter that raised the score (it failed T1); this round found none.
- **The Turtle:** round 1's daily MA200 gate changed one T1 quarter and failed. This round's pairs changed one T1
  quarter and passed, and T0 did not test them. Exits: none of round 1's four Heikin Ashi exits and none of this
  round's seven Supertrend-family exits was "better" than the Turtle in Development.

**With FINAL10** (`backtest_results/final10/FINAL10.md`; its rows on the page are `final10__*`).
- The five primary bases are FINAL10's designs. On 8y, 5y, "new" and 1y their final equity equals FINAL10's published
  accounts to the cent (`final10__metrics.csv` against `bot_filters_trend__metrics.csv`; the Turtle's row there is
  named "Turtle [alt] + bot votes"). The two stacked bases are not FINAL10 designs: they equal round 1's `SLOPE100-D1`
  and `MSD-D1` accounts (`bot_filters__metrics.csv`).
- **The Supertrend on V3-lite.** FINAL10's hybrid #10, "V3-lite + H4 Supertrend filter", stayed "the weakest hybrid" (its
  §7: as the bot would run it, a 35.5% drawdown over eight years (mixed) and 45% in the last year (in-sample)). Here,
  in Development (in-sample; the yardstick, not FINAL10's accounts), the same filter on V3-lite (`ST-H4`) scored 1.56
  against 3.02, with 44% of the profit. A different measure, the same lesson.
- **Gold Top 2.** FINAL10 put it under "not for gold": it lost in 2021, 2022 and on the fair test (§10; the years are
  calendar years of its 8-year account, §6). With `SMB-D1`, Development (in-sample: the years it was chosen on, fresh
  $2,000 quarters) shows +$20.24 a quarter in 2021 and +$1.12 in 2022 per second, against Top 2's −$11.65 and
  −$10.08, but on raw ticks its 2022 turns to −$0.96 (`dev_xau_top2.csv`, `confirm_xau_top2.csv`). That is not
  FINAL10's measure. On the fair test ("new" = T1, out of sample, second use) it made +$186 where Top 2 lost $90. On
  T0, the clean test, it lost $102 where Top 2 made $62.
- FINAL10's §10 judged V3-lite the most dependable gold design and the Turtle the only BTC design that made meaningful
  money. Nothing in this round changes that.

Study 4 examined the same indicators as stand-alone trading rules; its exam is
`backtest_results/tradeiq_supertrend/EXAM.md`.

## 13. Caveats

- **Development is in-sample.** Its quarters are in-sample for the designs (PREREG 4.1), and every filter here was
  chosen on them. A filter that helps there may fit the same noise. Only the sealed windows are free of that, and only
  the forward data is free of everything.
- **T0 is short and old.** Three quarters: gold in 2016, BTC in 2018 with a six-week stub that weighs as a full quarter.
  Two finalists were examined on two T0 quarters only (`PPST-D1&RMI-D1`; Top 2 + `SLOPE100-D1`'s `SMB-D1`). Gold's
  2016Q2 holds a data outage of 27-29 June 2016. The data rule kept that quarter: it has 97.8% of its expected M1 bars,
  and the outage counts as two holes, 13.5 and 21.9 hours, split by 57 minutes of bars, each under the 24-hour limit
  (`BUILD.md` section 3, `datarule_XAUUSDm.csv`; a hole is measured outside the scheduled closures, DEVIATIONS 2, item
  12). `ST-H4`'s T0 fail on gold Top 1 needs that quarter and 2016Q3: without either it would pass (section 4).
- **What the exam can show.** T0 has two or three quarters per finalist, and the Turtle traded twice there. Such a test
  can catch a gross failure, not a small edge. Depending on the base, between 4 and 24 of the 26 eligible singles pass
  T0 (the base rates of sections 3 to 8), so one pass is weak evidence. A fail says that the finalist did not hold up
  there; on so few quarters it does not prove that the filter does harm.
- **T0's warm-up check is the weaker one** (7 days). `SMB-D1` shows why that matters: on gold's T2 its 182-day check
  failed at the start of the first two periods (`warmup_XAUUSDm.csv`), so its value can depend on where the data starts
  for a long time. On T0 only the 7-day check was run. That includes gold's 2016Q4, although a run started 182 days
  after gold's data start (3 Jan 2016) begins on 3 Jul 2016, before that quarter. This follows the plan's text, which
  gives the 7-day offset to T0 by name (PREREG 4.4), read by window rather than by period; the reading was logged before
  any variant result (DEVIATIONS 2, item 6). It decides results reported here, so here is what a 182-day check would
  have done. The 182-day runs agree with the runs from the data start only from 4 Oct 2016 for `RMI-D1` and from 11 Apr
  2017 for `SMB-D1` (their 182-day merge bars, `warmup_XAUUSDm.csv`, T1 rows), both after 2016Q4 began. So a 182-day
  check on 2016Q4 would have failed for `RMI-D1`, and very likely for `SMB-D1` (my reading of those merge bars; no such
  check was run). Then:
  - `RMI-D1` would have been warm on one T0 quarter (2016Q3) and not eligible. There would have been no
    `PPST-D1&RMI-D1` finalist, and gold Top 2's second finalist would have been a variant this round never examined.
  - Top 2 + `SLOPE100-D1`'s `SMB-D1` would have kept one T0 quarter (2016Q3), so its T0 word would have been "not
    examinable", not "fails".
  - Gold Top 2's `SMB-D1` would have been examined on 2016Q2 and Q3, where it also lost (−$26.43 and −$24.72, against
    the base's +$41.62 and −$19.62), so its T0 word would still be "fails".
  - The base rates (information) would have changed too.

  Every other gold filter with path memory, Top 1's `ST-H4` and `PPST-H1` included, merges before 2016Q4 (my scan of
  the same file; `VST-D1`, information only, also merges on 4 Oct 2016). The same reading gives BTC's T0 stub only the
  7-day check, although a 182-day run from BTC's data start (1 Jan 2018) begins on 2 Jul 2018, before the stub. Every
  BTC filter with path memory merges before the stub except `SMB-D1` (182-day merge bar 14 Nov 2018,
  `warmup_BTCUSDm.csv`, T1 rows), whose stub is therefore undetermined. It is in no finalist and stays warm on 2018Q2
  and Q3, so at most BTC's base-rate rows could change.
- **T1 and T2 are second use.** Round 1 published the bases' results there. `ST-H4`'s T1 on gold Top 1 is "not a clean
  test" (PREREG 4.6). On BTC's T1, study 1 had found MA200 filters helping rules in 2019-2022: a soft leak at the level
  of the idea (PREREG 4.6).
- **A pass against a losing base is a low bar.** On gold Top 2's T1 and T2, on BTC's T0 and on Top 2 +
  `SLOPE100-D1`'s T0, even the always-block reference "passes (loses less)".
- **Few trades on the Turtle:** 53 in the 23 Development quarters, 2 in T0 and 14 or 15 in T1.
- **Two kinds of account.** The yardstick uses fresh $2,000 quarters with no compounding; the accounts compound. They
  can disagree, as on gold Top 2 (section 5).
- **The 1y raw-tick runs are timing-sensitive.** Gold Top 2 with `SMB-D1` ended anywhere from $2,460 to $3,460 in the
  eight timings.
- **Costs and sizing** are round 1's: Exness bid and ask on every fill, no swap, stop-out at equity 0 (PREREG 2). Round
  1 notes that the live branches' 50% account share and their per-symbol steps are not modelled.
- **BTC in 2018.** Its spreads were wide (0.215% of price in 2018 against 0.017% in 2026; PREREG 12, disclosure 3), and
  they were not checked (PREREG 4.2). Its holes were: none of T0's is longer than 5.4 hours (`BUILD.md` section 3).
- **What the sealed windows had seen before** (PREREG 12, disclosures 3, 4 and 6). T0's market path is broadly known
  (gold's 2016 rise and fall, BTC's 2018 fall). The ladder PREREG says every year from 2016 to 2026 was "read" by
  earlier studies; that is a blanket statement, and T0 holds no scored result of any study (disclosure 4). Study 4's
  port work printed, over the whole data (T0, T1 and T2 included), counts of these indicators' events and some
  outcome-adjacent statistics: Smart Money Breakout's own statistics table and counters, and facts about Precision
  Sniper's model trades (disclosure 6). By the plan's rule, what those drafts wrote after about 02:20 IST counts as
  written after this plan's freeze (DEVIATIONS entry 6 (a)). No filter of this round was run on any design by that
  work, and no filter was chosen on those prints: the list is the video's and its scripts'.
- **Many variants:** 239 in this round, and the multiple-testing checks find no filter that beats its base beyond luck
  (section 11).
- **The forward period** is 13 days on gold and 14 on BTC, and every finalist equals its base there.
- **Deviations and readings that touch these results** (`DEVIATIONS.md`):
  - Entry 5: the data rule dropped no period of T0, T1 or T2 on either symbol, so T0 is examinable (data) for every
    base and each window is one continuous stretch. The T0 of Top 2 + `MSD-D1` is still not examinable, because its
    own filter is not warm there (PREREG 7.3), and its T2 is worded "not examinable (warm-up)".
  - Entry 7: 26 of 31 singles eligible on every base. `SMB-D1` and `DE50-D1` met the conditions the plan set for them.
  - Entry 2, item 6: on T0 only the 7-day merge check is run, also on gold's 2016Q4 and BTC's stub (see "T0's warm-up
    check" above). By the 182-day merge bars, this reading decides that `RMI-D1`, and so the finalist
    `PPST-D1&RMI-D1`, was eligible, and very likely that the stacked finalist's T0 could be examined.
  - Entry 2, items 5, 9 and 10: which bars a merge check compares (the stricter of two readings), the stacked bases'
    own filters (`SLOPE100-D1` by its 104 daily bars, with no merge check) and a pair's periods (those on which both
    its filters are warm). They set the T0 periods reported above.
  - Entry 2, items 15, 16, 18 and 19: how the share blocked, "passes (loses less)", the base rate's periods and the
    multiple testing of the stacked bases are computed.
  - Entry 2, item 7: on BTC, some Binance volume bars after an outage before T0 carry volume traded after their hour
    closed: a small look-ahead in the warm-up before BTC's T0. It can move the T0 values of BTC's RMI, AT and VST
    filters (base-rate rows only). The Turtle's finalists read no volume (PSX, SMB and ADX use prices).
  - Entry 2, item 26: the engine's prepare loads up to 7 days of per-second rows after a window's end and keeps only
    the first row's time, as round 1 and FINAL10 did. That departs from the letter of PREREG 4.3 and moves no result.
  - Entries 1, 3, 4 and 6: study 4's rewording of its port files, what the drafts printed before the freeze (entry 3)
    and what the port work printed after it (entry 6 (a)), and which port versions were admitted. No value changed.
  - Study 4's `DEVIATIONS.md` entry 10 (items 175 to 188) concerns how this round is drawn on the comparison page
    (colours, the joint seal, windows), not its numbers. Its entries 11 to 13 concern study 4's own exam and wording.
- **Not tested:** the Hull Suite (dropped by you), other settings of these indicators, Supertrend-family exits on the
  tick designs (only the Turtle's exits were tested), filters of three or more rules, other symbols, and the live
  branches' sizing.

## 14. The forward re-scores

Two forward re-scores are fixed in advance (PREREG 4.2, 7.4): 13 Nov 2026 to 13 Feb 2027 (`fwd-1`) and 13 Nov 2026 to
13 May 2027 (`fwd-2`). Each is one continuous account for every base and finalist, run at the first data refresh whose
end is at or after its end (`rescore`; it will write `rescore_<base>.csv` and `daily_rescore_<base>.csv`, which do not
exist yet). They are information-weighted: they never turn a pass into a fail or the reverse (study 4's PREREG 3.1
defines the word). No finalist is proposed for a demo account, so the plan's rule for a proposed finalist whose
re-score fails (7.4) does not apply. The re-scores will still be reported beside the verdicts (`exam_verdict.csv`,
columns `fwd-1_word` and `fwd-2_word`, empty today).

## 15. Files

All in `backtest_results/bot_filters_trend/` unless named otherwise. `<base>` is `xau_v3lite`, `xau_top1`, `xau_top2`,
`btc_top2`, `btc_turtle`, `xau_top2_s100` or `xau_top2_msd`.

- **The plan and its log:** `PREREG.md` (and its sha256), `DEVIATIONS.md`.
- **The build and its checks:** `BUILD.md` (identity checks, the T0 data checks, the warm-up rule, the eligible sets),
  with `identity_*.csv`, `datarule_<symbol>.csv`, `warmup_<symbol>.csv` and `eligible.csv`.
- **The selection and the freeze:** `selection.csv` (and `selection_draft.csv`), `AUDIT.md`, `FINALISTS.md` (and its
  sha256), written before T0, T1, T2 or the forward window was computed.
- **Development:** `dev_<base>.csv` (every variant's 23 quarters and its five-year account), `daily5y_<base>.csv`.
- **The confirmation:** `confirm_xau_top1.csv`, `confirm_xau_top2.csv`, `confirm_xau_top2_s100.csv` (raw ticks, eight
  timings).
- **The exam:** `exam_verdict.csv` (the words, the share blocked, the continuous accounts, the live flag),
  `exam_<base>.csv` (raw ticks, eight timings; the Turtle on M1 bars), `exam_sec_<base>.csv` (per second; not for the
  Turtle, which runs on M1 bars), `baskets_exam_<base>.csv`, `daily_exam_<base>.csv`, `forward_<base>.csv`,
  `daily_forward_<base>.csv`.
- **The base rate:** `baserate_<base>.csv`. Its summary in this file is my recomputation with the rule of
  `bot_filters2.baserate_summary`.
- **Multiple testing:** `multiple_testing.csv`; the cumulative count is study 4's
  `backtest_results/tradeiq_supertrend/cumulative_count.csv`.
- **The accounts:** `compare_<base>.csv`, `daily_compare_<base>.csv`, `daily_compare_ticks_<base>.csv` (each timing's 1y
  curve; not for the Turtle), and the comparison page's files `backtest_results/compare/data/bot_filters_trend__*`
  (field definitions in `backtest_results/compare/README.md`).
- **Graphs and pages:** `img/` (with `img/graphs.csv`), this folder's `index.html` and the comparison page
  `backtest_results/compare/index.html`.
- **Code:** `backtesting/research/bot_filters2.py` (the filters, runs, guard, exam, base rate, multiple testing and
  export; it imports round 1's `bot_filters.py` unchanged) and its tests `tests/test_bot_filters2.py`. The code's blob
  ids at the freeze are in `FINALISTS.md`.
- **This report:** `RESULTS.md`.
