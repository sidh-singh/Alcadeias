# TradeIQ's Supertrend family on gold and BTC: the results

29 Nov 2026, branch `backtest_hedging`. This is study 4. It tests the scripts of TradeIQ's third video, the Supertrend
family of TradingView indicators, on Exness gold (XAUUSDm) and BTC (BTCUSDm), together with our own combinations of
them. The rules were written down and frozen before any rule was run for profit or loss (`PREREG.md`, its sha256 in
`PREREG.md.sha256`). Before that freeze the port drafts had printed indicator values and event counts over every
window, the sealed ones included, and Smart Money Breakout's own statistics table (PREREG 11, item 9; section 13).
Every later reading of the rules is logged in `DEVIATIONS.md`. The champions and finalists were frozen in
`FINALISTS.md` before any sealed window was computed, after an independent re-derivation of all of them found no
difference (`REDERIVATION.md`). The sister study, round 2 of the entry filters on the bots' designs
(`backtest_results/bot_filters_trend/`), was sealed with this one: neither exam ran before both were frozen.

Every number below comes from a file of the repository named next to it. Most come from `RESULTS_TABLES.md`, the
tables written by the study's `report` command ("Tables §n" below). **The pages** are self-contained: open the file in
any browser, no internet needed. The comparison page (`backtest_results/compare/index.html`) sets this study's
champions, finalists and each family's best row beside the bots' designs, studies 1 and 2, both rounds of study 3,
Balke's strategies and buy-and-hold; the study page (`index.html` in this folder) has every row of this study beside
the bots' designs and buy-and-hold. Pick the symbol and the window at the top; the line under it says who is in or out
of sample there: 5y and 1y are in-sample for this study and the bots, "new" is out-of-sample for this study (section
11). "Bots" and "Finalists" draw lines; the table sorts on any column (`backtest_results/compare/README.md`, "The
page").

**How to read the numbers**

- **Net per 0.01 lot**: the profit in dollars from trading 0.01 lot on every signal, after Exness spreads (no swap). On
  gold 0.01 lot makes $1 for every $1 the price moves; on BTC it makes $1 for every $100.
- **Max drawdown (DD)**: the biggest fall from a peak, measured on the worst price of every minute. **P/DD**: net profit
  divided by max drawdown.
- **R**: the risk of one trade, the distance from the entry to the stop. The video's stop is 2 × ATR(14) (ATR: the
  average range of the last 14 bars), so 1R is that distance. **R14** measures every row's profit in that same unit, so
  rows with other stops can be compared. For rows with the video's stop R14 is R.
- **The video's protocol**: a signal at a bar's close, entry at the next open, long and short, the 2-ATR stop, no profit
  target, out on the opposite signal or at the stop.
- **The words of the comparisons** (PREREG 7.12): "helps" when a script, filter or exit beats its partner row in more
  than half of the pairs on both net and P/DD, in both 2021-2023 (`d`) and 2024-2026 (`v`); "does not help" when it
  wins at most half on both, in both; "mixed" otherwise. A "mixed" window (8y) is another thing: it holds years in and
  out of sample. **Qualifiers**: the selectable rows that met all six selection rules (section 2). **PF**: profit
  factor, gross profit ÷ gross loss.
- **x1.5, x2.0**: the same run with every spread 1.5 or 2 times wider.

**The windows** (`PREREG.md` 3.1; 00:00 UTC, the end left out)

| Window | Gold | BTC | Role |
|---|---|---|---|
| `d`, `v`, `dv` | 2021-01-01 to 2024-01-01; 2024-01-01 to 2026-11-13; the two as one run | the same | the selection: **in-sample** |
| `cw` | 2021-01-01 to 2026-11-01 | the same | the video's own window, for its claims: in-sample for the video, and inside our selection data |
| `e1` | 2018-11-13 to 2021-01-01 | the same | sealed exam, required: **out-of-sample** |
| `e2` | 2017-01-01 to 2018-11-13 | — | sealed exam, required for gold: **out-of-sample** |
| `e0` | 2016-04-01 to 2017-01-01 | 2018-04-01 to 2018-11-13 | sealed; never scored by anyone; information-weighted; a short window with the weaker merge check (section 13) |
| `fwd` | 2026-11-13 to the data end (about two weeks) | the same | information |
| `fwd-1`, `fwd-2` | 2026-11-13 to 2027-02-13, and to 2027-05-13 | the same | the fixed forward re-scores; information-weighted |

"Information-weighted" means that the window gets the verdict words but can never turn a pass into a fail or the
reverse. "Information" means that it bears on no verdict.

## 1. The answer

1. **Nothing passed the exam, so nothing goes to a bot.** Seven champions were frozen before the exam: five on gold and
   two on BTC, five of them finalists. All seven "fail the exam" (`EXAM.md`). In the plan's words, "the exam can catch
   a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R" (PREREG 7.8): even with the video's own edge, the
   plan's simulation (Monte Carlo) passes one window only 38% to 52% of the time, and gold's two windows together 15%
   to 26% (about 25% and 5% with no edge). So "fails the exam" means that nothing chosen here held up out of sample; it
   does not prove that the scripts have no edge.
   - **Gold** had to pass two sealed windows. In `e1` (13 Nov 2018 to 2020) no champion got "passes": four "fail", and
     the Smart Money Breakout finalist "makes money, but no better than Supertrend". In `e2` (2017 to 13 Nov 2018),
     when holding gold made only +$51 per 0.01 lot, four of the five got "passes".
   - **BTC** had one required sealed window, `e1` (its short `e0` is sealed too, but information-weighted). The Profit
     Maximizer finalist "fails" (−$49 per 0.01 lot). The Pivot Point SuperTrend finalist "makes money, but no better
     than Supertrend" (+$18).
   - **In `e1` each champion's yardstick, plain Supertrend (4H, no filter, the video's exit), did better than the
     champion** on net and in R14 a year: +$257 long only on gold and +$120 long and short on BTC (both "passes");
     long and short on gold it lost $70 ("fails"), less than the two long-and-short champions. On gold the long-only
     row then failed `e2` (+$35), and holding 0.01 lot made more in `e1` (+$692), so its pass does not tell Supertrend
     apart from holding gold (`EXAM.md`, "Edge over B&H": no). On BTC its P/DD beat buy-and-hold's (2.42 against 2.28),
     but `e1` is "not a clean test" for the classic 4-hour Supertrend, which FINAL10's hybrids and the ladder's gate
     scored there (PREREG 7.6). Every champion had added a 2R or 3R target, and six of the seven a filter.
2. **What was chosen on 2021-2026 did not carry over to `e1` (13 Nov 2018 to 2020).** In `e1` none of the 8 gold
   qualifiers passed, against 22% of the rows that did not qualify; on BTC none of 6, against 47%. Among the required
   windows only gold's `e2` went the other way (6 of 8, against 18%); so did BTC's short `e0` (information-weighted:
   2 of 4, against 14%). With no edge at all, about one row in four passes a window by chance (PREREG 7.8).
3. **The video's scripts on our two markets**, on its own window (January 2021 to October 2026, which the video chose
   on):
   - On the video's test (4H, long and short, no filter) Supertrend made 0.111R a trade on gold and 0.169R on BTC
     ("about 0.1R", the video says). All six made more per trade than Supertrend on gold, and five of six on BTC (not
     Precision Sniper).
   - But on both markets none of the six stays profitable without its five best trades (claim 16).
   - Of the video's 60 claims on gold, 26 hold, 9 hold or are consistent (within noise), 14 hold in part and 10 do not
     hold. On BTC: 24, 8, 14 and 8 of 59, with claim 62 as information, as the plan and `claims_words.csv` have it
     (Tables §16 counts it and prints 15 in part; section 8). The rest cannot be tested here or are information only.
   - Pair by pair over 2021-2026 (in-sample: `d` and `v`), every script is "mixed" against Supertrend on gold, except
     Volume SuperTrend AI ("does not help"). On BTC, RMI, Profit Maximizer and Smart Money Breakout "help".
4. **The filters** (in-sample: `d` and `v`, 2021-2026). On BTC the video's EMA200 "helps", ADX above 20 "does not
   help" and the daily EMA50 is "mixed". On gold the EMA200, ADX, the daily EMA50 and your MA200s are all "mixed": the
   trend filters lost most pairs in 2021-2023 and won most in 2024-2026, and ADX did the reverse. Your MA200 against the
   video's EMA200: on gold the EMA did no better ("does not help"), on BTC "mixed". The 4-hour MA200 on 1-hour rules
   "helps" on BTC. "Never two trend lines" (claim 66, on the video's window) "holds in part" on gold and "does not
   hold" on BTC.
5. **Our own combinations** (in-sample: `d` and `v`, 2021-2026; a second Supertrend-type line, a 200-bar Hull average,
   the AlphaTrend line as a trailing stop) did not beat the scripts alone: over all scripts every word is "mixed" or
   "does not help", on both markets. Only study 2's Heikin Ashi stop "helps", on BTC, and those rows were never
   eligible and are not a clean test. Long only "helps" on gold.
6. **V3-lite, Top 1 and Top 2 (round 2): no finalist supports a live change**
   (`backtest_results/bot_filters_trend/exam_verdict.csv`). For V3-lite, BTC Top 2 and the stacked base gold Top 2 +
   `MSD-D1`, round 2's answer is "no filter improved it": no eligible Supertrend-family filter was "better" than the
   base in Development (2021 to 13 Nov 2026, in-sample). All five gold finalists got "fails" on T0 (April to December
   2016, data no design or filter had been scored on): Top 1's `ST-H4` "fails the exam (T0, T1)" and `PPST-H1` "fails
   the exam (T0, T2)", Top 2's two "fails the exam (T0)", and Top 2 + `SLOPE100-D1`'s `SMB-D1` "information-weighted:
   T0 fails". T0's merge check is the weaker one (7 days); `PPST-D1&RMI-D1` and the stacked `SMB-D1` were examined on
   July to December 2016 only, and their T0 results rest on a reading of that check (section 13). The Turtle's two
   finalists get "passes the exam", but in T0 they blocked no trade ("passes (loses less)"; BTC's six-week T0 stub
   weighs as much as a full quarter).
7. **The money: every bot design made more than every champion over 8 and 5 years** ($2,000 accounts; 8y mixes
   in-sample and out-of-sample years: section 11). Over 5 years (in-sample for both sides) the bots' designs grew
   $2,000 to $8,880-$12,433 on gold (max DD 15.3%-31.5%) and $3,547-$3,919 on BTC (16.1%-38.4%); this study's
   champions to $2,822-$4,635 (7.0%-20.8%) and $2,495-$2,595 (8.0%-8.7%), with drawdowns marked on other prices than
   the bots'. On "new" (13 Nov 2018 to 2020: out-of-sample for this study, where it is `e1`, and for FINAL10's
   selection rule, but FINAL10 recommended V3-lite and the Turtle with these results known), gold's V3-lite reached
   $2,340 (max DD 8.5%) and Top 1 $2,226 (21.7%), while Top 2 lost $90 ($1,910, 10.7%) and ended below four of the five
   champions ($1,927 to $2,109; the Pivot Point SuperTrend champion ended at $1,736; the five's max DD 2.7% to 18.0%); buy-and-hold of 0.01 lot reached $2,692 (10.8%). On BTC the Turtle
   reached $2,858 (9.4%) and Top 2 $2,081 (2.3%), the champions $1,951 and $2,018 (3.8% and 1.5%).
   - **Against studies 1 and 2** (section 12): their gold finalists passed their hold-out, gold's 2024-2026 rally, and
     study 2's failed 2017-2018; this study's gold champions passed 2017-2018 (`e2`, four of five) and none passed
     `e1`. Over 8 and 5 years study 2's ribbon finalist has the best gold growth / DD of the TradeIQ rows (1.23 and
     1.31), this study's Pivot Point SuperTrend finalist the best on BTC (0.34 and 0.62), the Profit Maximizer finalist
     next (0.32 and 0.57); those years are partly or fully in-sample for
     each of them.
8. **Luck.** The best 2021-2026 results cannot be told apart from luck: Hansen's SPA p-value over all rows is 0.278 on
   gold and 0.381 on BTC (0.05 or less would be convincing). With this study, at least 6,973 rules and designs have
   been tried on these two markets.
9. **Next.** Nothing goes live, and the bots stay as they are. Study 3's one open suggestion stands: if a lower drawdown
   on gold Top 2 matters more to you than 5% to 29% of its profit, try Top 2 + `MSD-D1` on a demo account first (8
   years, mixed: max DD 11.0% against 17.1%; `backtest_results/bot_filters/RESULTS.md`, section 1; round 2 could not
   test it on T0). The forward re-scores of this study and round 2 are fixed for after 13 Feb 2027 (`fwd-1`) and 13
   May 2027 (`fwd-2`). They are information-weighted: they cannot turn these fails into passes.

## 2. What was tested

**The video** (`PREREG.md` 1.2). TradeIQ ran Supertrend and 51 other TradingView indicators through one test: default
settings, a signal on a closed 4-hour candle, entry at the next open, long and short, a stop 2 ATR away, no target, out
on the opposite signal. It used 11 markets (five coins, three FX pairs, gold, the S&P 500 and the NASDAQ) from January
2021 to October 2026, and five checks: at least 200 trades, profitable in both halves, on most markets, without the
five best trades, and with the costs doubled. Six of the 51 passed. Its recipe: one script plus one filter from
another family (the EMA200, ADX above 20 or the daily chart), never two trend lines. Its own fine print: per year the
six make only about 1.5 times Supertrend's R, and the money came from longs on coins and gold in a rising market.

**The scripts**, in words (`PREREG.md` 6.1-6.9; `STUDY.md` has each in more detail; every input at the script's
default):

| Script (author) | What it computes | The video's filter |
|---|---|---|
| Supertrend, ST (10, 3), the baseline | a line 3 × ATR(10) below the bar's midpoint in an uptrend (above it in a downtrend) that only moves with the trend; the trend flips when a close crosses it | EMA200 |
| Pivot Point SuperTrend, PPST (LonesomeTheBlue) | the same kind of line, centred on a running average of recent swing points (2 bars each side) instead of each bar's midpoint | EMA200 |
| RMI Trend Sniper, RMI (TZack88) | the average of RSI(14) and the money flow index MFI(14); a buy when it crosses above 66 while a 5-bar EMA rises, a sell when it is below 30 while that EMA falls; reads volume | ADX above 20 |
| Precision Sniper, PS 2.3.0 (WillyAlgoTrader) | an EMA cross (13 / 34 on 4H) that must pass a checklist (trend side and slope, a structure break, MACD acceleration, ADX, a volume spike, the VWAP side; the RSI only vetoes extremes), with re-entry labels. Its start date was moved to the data start, a declared deviation (PREREG 1.4) | EMA200 |
| Profit Maximizer, PMAX (KivancOzbilgic) | a Supertrend-type line around a 10-bar EMA of the bar's midpoint; a signal when the EMA crosses the line | long only, with the daily EMA50 |
| Smart Money Breakout, SMB (AlgoAlpha) | swing highs and lows with 25 bars on each side; a signal at the first close beyond the last swing | ADX above 20 |
| Volume SuperTrend AI, VST (Zeiierman) | a volume-weighted Supertrend whose flips count only when a nearest-neighbours vote agrees. **Research only**: its licence is non-commercial, so it is never a finalist (PREREG 1.4) | EMA200 |
| AlphaTrend, AT (KivancOzbilgic) | not in the video: a line that trails the lows minus one ATR while the MFI(14) is at least 50, and the highs plus one ATR otherwise; a signal when the line crosses its value of two bars before | EMA200 (our choice) |

The Hull Suite was not tested: the owner's copy is cut off, and the owner dropped it. The Hull average serves only as
our own filter HF200.

**The rows** (`PREREG.md` 6; Tables §1). Each script ran on 1H, 4H and 1D, long and short or long only, with the
filters of its chart, under the video's protocol. On 4H it also ran with a 2R or 3R target, a break-even stop and (for
the line scripts) its own line as a trailing stop. Each script's own trade model and controls were added, and our
combinations (family COMBO). In all: 672 rows on gold, 678 on BTC, and 56 information rows on EURUSD, GBPUSD, USDJPY and
the Nasdaq for the claims.

| Family | Gold: rows / selectable / qualifiers / champion | BTC: rows / selectable / qualifiers / champion |
|---|---|---|
| ST | 76 / 68 / 1 / finalist 1 | 76 / 68 / 0 / none |
| PPST | 73 / 62 / 2 / champion | 73 / 62 / 2 / finalist 2 |
| RMI | 69 / 66 / 0 / none | 71 / 64 / 0 / none |
| PS | 82 / 58 / 1 / champion | 82 / 60 / 0 / none |
| PMAX | 76 / 62 / 0 / none | 76 / 62 / 4 / finalist 1 |
| SMB | 71 / 54 / 1 / finalist 2 | 71 / 54 / 0 / none |
| VST (research only) | 90 / 0 / 0 / none | 92 / 0 / 0 / none |
| AT | 76 / 70 / 3 / finalist 3 | 78 / 70 / 0 / none |
| COMBO (ours) | 59 / 26 / 0 / none | 59 / 26 / 0 / none |
| **All** | **672 / 466 / 8 / 5** | **678 / 466 / 6 / 2** |

- **Selectable** rows are eligible and can sit every required exam of their symbol, gold `e1` and `e2`, BTC `e1` (the
  warm-up and data rules of PREREG 3.5 and 3.7, decided from bar counts before any result; PREREG 7.2; `DATA.md`). The
  others are scored and reported but never chosen: sensitivities, controls marked so, VST's rows, study 2's tools (C7)
  and the rows that cannot sit an exam. 466 rows per symbol are selectable, not the 478 and 492 the plan expected
  (DEVIATIONS entry 8).
- **Qualifiers** here are the selectable ones. Counting every status, BTC has 8: one more Profit Maximizer row, not
  examinable on `e1`, and one COMBO row, not eligible (`CANDIDATES.md`).
- **Costs and fills** (study 2's engine, unchanged, PREREG 4.1): a decision at a bar's close fills at the next minute's
  open, a buy at the ask and a sell at the bid; stops are checked every minute and cost one extra spread; no swap.
  Every row ran at x1.0, x1.5 and x2.0.
- **Volume**: gold uses tick volume; BTC uses Binance spot volume (Exness BTC tick volume as a sensitivity row).
- **Row ids** read `symbol|chart|family|rule|side|filter|exit|stop`:
  - sides: LS long and short; LO long only;
  - filters: F0 none; E200 the close above (for longs) or below (for shorts) its 200-bar EMA, the video's filter; F1
    the same with the 200-bar simple average, your MA200; F2-4H, F2-1D, E200-4H and E200-1D the same on the last closed
    4-hour or daily bar; ADX20 the ADX(14) above 20; D50 the close against the daily EMA(50); STH the Supertrend of the
    next higher chart; HF200 a 200-bar Hull average (ours);
  - exits: X0 the video's; XT2 and XT3 X0 plus a target at 2R or 3R; XBE the stop to break-even at 1R; XTL the script's
    own line as a trailing stop;
  - stop S2: 2 × ATR(14).

**The selection** (PREREG 7.3-7.4). A row qualifies when, in one continuous run of each window:
1. it made money in `d` at x1.0 and at x1.5;
2. it had at least 30 trades in `dv` (15 on 1D), and half of that in `d`;
3. its P/DD in `d` was at least 1.0, with at least half of `d`'s quarters positive;
4. it made money in `v`;
5. it made money in `dv` without its five best trades (the video's check 4);
6. it made money in `dv` with the spreads doubled (the video's check 5).

Of 466 selectable rows, rules 1 to 6 left (in turn) 245, 226, 46, 31, 8 and 8 on gold, and 198, 185, 62, 56, 6 and 6
on BTC (`CANDIDATES.md`). A family's **champion** is its qualifier with the best P/DD over `dv`. The **finalists** are
the three best champions per symbol, at most one per script. 21 gold and 19 BTC rows copy another row's trades exactly;
they were scored but not ranked (DEVIATIONS entry 5).

**The exam** (PREREG 7.6). Each window has two legs, at x1.0:
- the **absolute leg**: net above 0 and P/DD at least 0.5;
- the **relative leg**: R14 a year at least that of the **matched Supertrend row**, the Supertrend row on the same
  chart with the same sides, no filter and the video's exit.

The words: "passes" (both legs), "beats Supertrend, but loses" (the relative leg only), "makes money, but no better than
Supertrend" (the absolute leg only), "fails" (neither). A gold champion passes the exam with "passes" on `e1` and on
`e2`; a BTC champion with "passes" on `e1`.

## 3. The exam: the seven champions (five finalists)

**Out-of-sample.** Per 0.01 lot after costs at x1.0, one continuous run per window (`EXAM.md`; Tables §12). "R14 a
year" is the relative leg, the champion's against its matched Supertrend row's.

**Gold (XAUUSDm): `e1` (13 Nov 2018 to 1 Jan 2021) and `e2` (1 Jan 2017 to 13 Nov 2018), both required**

| # | Champion | `e1`: net, P/DD, trades | `e1`: R14 a year (Supertrend's) | `e1` word | `e2`: net, P/DD, trades | `e2`: R14 a year (Supertrend's) | `e2` word | Exam verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | Supertrend 4H, long only, EMA200, 3R target (**finalist 1**) | −$1, −0.01, 36 | 2.99 (9.27) | **fails** | −$3, −0.03, 21 | −0.32 (2.15) | **fails** | fails the exam |
| 2 | Smart Money Breakout 4H, long only, ADX above 20, 2R target (**finalist 2**) | +$109, 1.87, 18 | 5.69 (9.27) | **makes money, but no better than Supertrend** | +$57, 1.82, 6 | 3.18 (2.15) | **passes** (thin) | fails the exam |
| 3 | AlphaTrend 4H, long only, EMA200, 2R target (**finalist 3**) | −$59, −0.32, 36 | −1.27 (9.27) | **fails** | +$53, 0.89, 20 | 2.57 (2.15) | **passes** | fails the exam |
| 4 | Precision Sniper 4H, long and short, EMA200, 2R target (champion) | −$73, −0.46, 31 | −0.79 (0.16) | **fails** | +$59, 1.47, 15 | 3.10 (1.99) | **passes** | fails the exam |
| 5 | Pivot Point SuperTrend 4H, long and short, EMA200, 3R target (champion) | −$264, −0.69, 43 | −2.04 (0.16) | **fails** | +$82, 1.36, 28 | 4.66 (1.99) | **passes** | fails the exam |
| | *Supertrend 4H, long only, no filter, the video's exit (matched row of 1-3)* | *+$257, 1.17, 47* | | *passes* (not a clean test) | *+$35, 0.35, 36* | | *fails* | |
| | *Supertrend 4H, long and short, no filter, the video's exit (matched row of 4-5)* | *−$70, −0.18, 93* | | *fails* | *+$39, 0.23, 73* | | *fails* | |
| | *Buy-and-hold 0.01 lot (max DD)* | *+$692, 2.24 ($309)* | | *absolute leg holds* | *+$51, 0.25 ($206)* | | *absolute leg fails* | |

The ids, in the table's order: `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2`, `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2`,
`XAUUSDm|4H|AT|AT|LO|E200|XT2|S2`, `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2`, `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2`; the matched
rows `XAUUSDm|4H|ST|ST|LO|F0|X0|S2` and `XAUUSDm|4H|ST|ST|LS|F0|X0|S2`. The exposure-matched buy-and-hold (the
champion's time in the market × buy-and-hold's net, PREREG 7.7) was, in the table's order, $141, $61, $104, $71 and
$177 in `e1`, and $6, $3, $6, $5 and $10 in `e2` (Tables §12). By my comparison, in `e1` only the Smart Money Breakout
finalist made more than its own ($109 against $61); in `e2` the four that passed did.

**BTC (BTCUSDm): `e1`, required**

| # | Champion | `e1`: net, P/DD, trades | R14 a year (Supertrend's) | `e1` word | Exam verdict |
|---|---|---|---|---|---|
| 1 | Profit Maximizer 4H, long and short, no filter, 2R target (**finalist 1**) | −$49, −0.64, 53 | −4.93 (34.82) | **fails** | fails the exam |
| 2 | Pivot Point SuperTrend 4H, long and short, EMA200, 3R target (**finalist 2**) | +$18, 0.56, 41 | 3.63 (34.82) | **makes money, but no better than Supertrend** | fails the exam |
| | *Supertrend 4H, long and short, no filter, the video's exit (matched row)* | *+$120, 2.42, 101* | | *passes* (not a clean test) | |
| | *Buy-and-hold 0.01 lot (max DD)* | *+$226, 2.28 ($99)* | | *absolute leg holds* | |

The ids: `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2` and `BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2`; the matched row
`BTCUSDm|4H|ST|ST|LS|F0|X0|S2`. Gold's Pivot Point SuperTrend champion and BTC's finalist are the same rule. Neither
symbol has a VST information champion: no VST row qualified (`FINALISTS.md`). The exposure-matched buy-and-hold was
$56 and $50 (Tables §12); neither finalist made more (−$49 and +$18).

**The short windows** (`e0` information-weighted, `fwd` information; `EXAM.md`). Every `e0` word carries the labels
"short window" and "the weaker merge check (7 days)", every `fwd` word "short window" (section 13 says what they mean).
- Gold `e0` (April to December 2016, 0.75 years): finalist 2 "fails" (−$96 on 5 trades). The other four are "not
  examinable (warm-up)": a 4-hour EMA(200) needs more history than gold had before April 2016 (PREREG 3.5).
- BTC `e0` (April to 13 Nov 2018, 0.62 years): finalist 1 "passes" (+$24, P/DD 2.61, 16 trades); finalist 2 "beats
  Supertrend, but loses" (−$2).
- `fwd` (13 Nov 2026 to the data end, 0.04 years): only gold's Precision Sniper champion traded, once (+$176:
  "passes"). The others took no trade. Their word is "beats Supertrend, but loses", because the matched Supertrend rows
  lost money and a row without trades scores 0 on the relative leg.

**The labels beside the words** (PREREG 7.6; none changes a word)
- **"not a clean test"**, finalist 1 and the three matched Supertrend rows on `e1`: the classic 4-hour Supertrend was
  scored on these years before, as FINAL10's hybrids and the ladder's gate (PREREG 11, item 1).
- **"matched row not clean"**, every other champion on `e1`: their yardstick, Supertrend's own 4-hour row, was partly
  known there.
- **"soft leak (idea)"**, the three gold finalists and their long-only matched row on `e1`: they are long only, and
  that idea (C8) cites the bots' experience on gold, on windows that hold `e1` (PREREG 11, item 11).
- **"thin"**, finalist 2's `e2` pass: 6 trades, below the 9.5 the rule asks for that window.
- **The Precision Sniper champion**: "outcome-adjacent counts were seen before the freeze (11, item 9)". The port work
  printed PS's re-entry labels and "already open" drops over every window before the plan was frozen; those depend on
  whether the script's own model trade reached its stop or targets. No rule was chosen on them.
- BTC has no ST-family champion (Supertrend's own rows: ST, ST-SAR, ST-PINE), so the plan's warning that a BTC pass by
  an ST-family row rests on an unclean window touches no champion. It does touch BTC's matched Supertrend row: its `e1`
  "passes" (+$120) rests on an unclean window.

**Information beside the words**
- **Costs.** Gross of spread (x0), every `e1` word stays the same (`EXAM.md`, "Word x0"): the `e1` failures were not
  caused by the spreads. The sealed windows were costlier per unit of risk: the median 4H spread was 2.3% of the 2-ATR
  stop on gold in `e1`, 2.8% in `e2` and 5.0% on BTC in `e1` (`EXAM.md` prints 0.0234, 0.0277 and 0.0500), against
  0.97% on gold and 1.99% on BTC in `dv` (`DATA.md`).
- **Holes in the data.** Without the trades that span a hole of more than an hour, finalist 2's `e1` word would be
  "passes", and the four gold `e1` "fails" would be "beats Supertrend, but loses". The matched rows lose their hole
  trades too: without them gold's long-only Supertrend row would fail `e1`. This is information. No champion's trade
  held a flagged price.
- **The targets.** All seven champions use a 2R or 3R target. On gold in 2021-2026 a target raised the P/DD in most
  pairs (2R: 25 and 22 of 32 in `d` and `v`), and P/DD is what the selection ranked on. In `e1` (information) it was
  the other way: against the video's exit, rows with a 2R target made more in 6 of 32 gold pairs and in 0 of 32 BTC
  pairs; with a 3R target in 7 and 0 of 32 (Tables §7). In gold's `e2` (information) the targets won most pairs again:
  with a 2R target 17 of 32 on net and 20 of 32 on P/DD, with a 3R target 21 and 19 of 32. So the targets were not bad
  everywhere out of sample: they lost most pairs in `e1` and won most in `e2`.
- **What one window can show.** The `e1` R14 per trade, with its standard error (the typical size of luck in that
  figure: a figure within about two standard errors of 0 cannot be told from 0): gold 0.177 (0.283), 0.675 (0.370),
  −0.075 (0.235), −0.054 (0.259) and −0.101 (0.250); BTC −0.198 (0.186) and 0.189 (0.281) (`EXAM.md`). In the plan's
  words: "The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R" (PREREG 7.8).

## 4. Buy-and-hold, the base rate and the null rate

**Buy-and-hold beside each pass** (PREREG 7.7). A pass counts as evidence of an edge over holding the market only when
the champion's P/DD is also above buy-and-hold's. The four gold `e2` passes all are (1.82, 0.89, 1.47 and 1.36 against
0.25), and so are BTC finalist 1's `e0` pass (2.61 against −0.14) and the PS champion's one-trade `fwd` pass (4.35
against −0.61) (`EXAM.md`, "Edge over B&H"). That condition is needed, not enough: each of these is a single pass,
which the plan calls weak evidence (7.8). The Smart Money Breakout `e2` pass is thin (6 trades, below 9.5), the BTC
`e0` pass is on a 0.62-year information-weighted window with the weaker merge check, and the PS `fwd` pass is one
trade in about two weeks, information only. None of these champions passed its exam as a whole. In the selection
years buy-and-hold of 0.01 lot made +$1,971 on gold (P/DD 1.13) and +$424 on BTC (0.62) over `dv`, against champion
P/DDs of 3.89 to 5.59 and 3.88 to 4.06 (Tables §14; `FINALISTS.md`).

**The base rate** (information). The same two legs for every row on every exam window it could sit (`base_rate.csv`;
`EXAM.md`; Tables §15). The two qualifier columns are the plan's test of the selection (PREREG 7.7): do the qualifiers
pass more often than the selectable rows that did not qualify? Like `EXAM.md`, they count the selectable qualifiers
(DEVIATIONS entry 10, item 193); the plan's line counts every qualifier, which differs only on BTC: `e0` 3 of 5 (60%),
`fwd` 0 of 8.

| Symbol, window | All rows that pass | Champions that pass (expected with no edge) | Selectable qualifiers that pass | Selectable rows that do not qualify, and pass | Buy-and-hold's absolute leg |
|---|---|---|---|---|---|
| Gold `e1` | 20% | 0 of 5 (1.25) | 0% (0 of 8) | 22% (101 of 458) | holds |
| Gold `e2` | 21% | 4 of 5, one thin (1.25) | 75% (6 of 8) | 18% (84 of 458) | fails |
| Gold `e1` and `e2` | 1% | 0 of 5 (0.25) | 0% (0 of 8) | 2% (8 of 458) | fails |
| Gold `e0` | 19% | 0 of 1 (0.25) | 0% (0 of 1) | 19% (56 of 295) | fails |
| Gold `fwd` | 7% | 1 of 5 (1.25) | 12% (1 of 8) | 8% (38 of 458) | fails |
| BTC `e1` | 46% | 0 of 2 (0.50) | 0% (0 of 6) | 47% (215 of 460) | holds |
| BTC `e0` | 15% | 1 of 2 (0.50) | 50% (2 of 4) | 14% (49 of 354) | fails |
| BTC `fwd` | 6% | 0 of 2 (0.50) | 0% (0 of 6) | 8% (36 of 460) | fails |

The `e0` rows are short, information-weighted windows with the weaker merge check (7 days); the `fwd` rows are
information (0.04 years).

How to read it (PREREG 7.8: "A single pass is weak evidence. A pass rate of the qualifiers well above that of the
non-qualifiers is the test this exam can make.")
- **The null rate.** With no edge at all, a window "passes" about one time in four, and gold's two windows together
  about one time in twenty (the plan's Monte Carlo of `e1` and `e2`). For `e0` and `fwd` the files print the same one
  in four, which that Monte Carlo does not cover (DEVIATIONS entry 10, item 193).
- **`e1`, both markets:** fewer champion passes than chance would give (0 against 1.25 on gold, 0 against 0.50 on BTC),
  and the qualifiers did worse than the rows that did not qualify. On BTC almost half of all rows passed `e1`, plain
  Supertrend among them; none of the six qualifiers did.
- **Gold `e2`:** the one required window where the plan's test came out in the selection's favour: 75% of the
  qualifiers passed (6 of 8) against 18% of the others, in years when buy-and-hold failed the absolute leg (P/DD 0.25).
  Two windows that bear on no required verdict went the same way: BTC's short `e0` (information-weighted, 0.62 years:
  2 of 4 against 14%) and, barely, gold's `fwd` (information, 0.04 years: 1 of 8 against 8%).
- **Both gold windows:** no qualifier passed both, against 2% of the others. With `e1` against the selection, `e2`
  alone does not show that the selection found rules that work; it found none that worked across both of gold's
  sealed windows.

## 5. Each script against Supertrend

**In-sample** (`d`, `v`); the `e1` and `e2` counts are out-of-sample **information**. Each row of a script is paired
with the Supertrend row of the same symbol, chart, sides, filter, exit and stop (PREREG 7.12). A win is strictly more
net, and separately a higher P/DD; the words are those defined at the top. Sources: Tables §2 (`comparisons.csv`,
`comparisons_words.csv`).

| Symbol | Script | Pairs | `d` wins: net / P/DD | `v` wins: net / P/DD | Word | `e1` wins: net / P/DD (information) | `e2` wins (information) |
|---|---|---|---|---|---|---|---|
| Gold | PPST | 73 | 60 / 59 | 32 / 22 | **mixed** | 6 / 11 of 73 | 33 / 33 of 67 |
| Gold | RMI | 56 | 32 / 31 | 6 / 7 | **mixed** | 16 of 56 / 14 of 48 | 27 / 28 of 54 |
| Gold | PS | 76 | 64 / 62 | 14 / 17 | **mixed** | 14 of 74 / 13 of 70 | 29 / 29 of 60 |
| Gold | PMAX | 62 | 51 / 49 | 32 / 24 | **mixed** | 10 / 9 of 62 | 38 / 33 of 56 |
| Gold | SMB | 50 | 33 / 31 | 33 / 16 | **mixed** | 22 / 22 of 50 | 16 / 18 of 40 |
| Gold | VST | 88 | 40 / 35 | 29 / 25 | **does not help** | 37 of 88 / 40 of 87 | 39 / 34 of 84 |
| Gold | AT | 70 | 57 / 55 | 22 / 26 | **mixed** | 33 / 28 of 70 | 32 / 28 of 68 |
| BTC | PPST | 73 | 41 / 42 | 26 / 27 | **mixed** | 59 / 55 of 67 | — |
| BTC | RMI | 58 | 32 / 32 | 31 / 32 | **helps** | 33 / 31 of 54 | — |
| BTC | PS | 76 | 17 / 19 | 44 / 43 | **mixed** | 59 / 57 of 62 | — |
| BTC | PMAX | 62 | 48 / 47 | 34 / 36 | **helps** | 31 / 28 of 56 | — |
| BTC | SMB | 50 | 36 / 36 | 27 / 26 | **helps** | 37 / 35 of 40 | — |
| BTC | VST | 90 | 48 / 43 | 38 / 37 | **mixed** | 13 of 62 / 12 of 57 | — |
| BTC | AT | 72 | 19 / 20 | 44 / 42 | **mixed** | 45 / 40 of 70 | — |

(A few `v` P/DD counts are out of one pair fewer, where a P/DD does not exist: gold RMI of 55, PS of 75, VST of 87. The
`e1` and `e2` counts are out of the pairs that could sit those windows.)

By chart (Tables §2):

| Script | Gold 1H | Gold 4H | Gold 1D | BTC 1H | BTC 4H | BTC 1D |
|---|---|---|---|---|---|---|
| PPST | helps | mixed | mixed | mixed | mixed | mixed |
| RMI | mixed | mixed | does not help | helps | does not help | helps |
| PS | mixed | mixed | mixed | helps | does not help | mixed |
| PMAX | helps | mixed | mixed | mixed | helps | helps |
| SMB | mixed | mixed | mixed | helps | mixed | mixed |
| VST | helps | does not help | mixed | mixed | does not help | helps |
| AT | helps | mixed | mixed | does not help | mixed | helps |

- **On gold most scripts beat Supertrend in the choppy years (`d`, 2021-2023) and lost to it in the rally (`v`,
  2024-2026).** All seven won fewer than half of their `v` pairs on P/DD, but on net Smart Money Breakout (33 of 50)
  and Profit Maximizer (32 of 62) still won more than half there, and VST won fewer than half of its `d` pairs (40 of
  88 on net, 35 on P/DD). On the video's 4H chart, PPST won all 39 pairs on net in `d` and 3 in `v`; PMAX 28 of 28,
  then 1.
- **Before 2021 (information):** on gold every script won fewer than half of its `e1` pairs on net against Supertrend.
  On BTC most won most of them, except VST.
- The plan's two direct questions: "do pivots help?" (PPST against ST) is "mixed" on both markets; "does the EMA cross
  help?" (PMAX against ST) is "mixed" on gold and "helps" on BTC.

## 6. The filters

**In-sample** (`d`, `v`), the words of 7.12 as in section 5; the `e1` counts are **information**. Each filtered row is
paired with the same row without a filter. Sources: Tables §3, §4 and §9.

**A filter against no filter, over all scripts and charts**

| Filter | Gold pairs | Gold `d` / `v` wins (net, P/DD) | Gold word | BTC pairs | BTC `d` / `v` wins (net, P/DD) | BTC word | BTC `e1` wins (information) |
|---|---|---|---|---|---|---|---|
| E200, the video's | 90 | 28, 35 / 56, 61 | **mixed** | 90 | 57, 55 / 61, 64 | **helps** | 37, 36 of 68 |
| F1, your MA200 (same chart) | 48 | 18, 18 / 34, 34 | **mixed** | 48 | 31, 30 / 24, 23 | **mixed** | 18 of 42, 27 of 41 |
| F2-4H, the 4-hour MA200 (on 1H rows) | 16 | 7, 6 / 16, 16 | **mixed** | 16 | 14, 13 / 14, 14 | **helps** | 11, 12 of 14 |
| F2-1D, the daily MA200 | 22 | 4, 4 / 13, 16 | **mixed** | 22 | 7, 5 / 14, 15 | **mixed** | 2, 3 of 22 |
| E200-4H (on 1H rows) | 6 | 2, 1 / 5, 6 | **mixed** | 6 | 6, 6 / 6, 5 | **helps** | 4, 5 of 6 |
| E200-1D | 12 | 1, 1 / 10, 11 | **mixed** | 12 | 9, 11 / 10, 9 | **helps** | — |
| ADX20, the video's | 60 | 40, 40 / 5, 5 | **mixed** | 60 | 29, 28 / 24, 23 | **does not help** | 14 of 54, 19 of 53 |
| D50, the video's (daily EMA50) | 56 | 16, 15 / 35, 37 | **mixed** | 56 | 36, 37 / 24, 28 | **mixed** | 26 of 50, 31 of 49 |
| STH, the higher chart's Supertrend (ours) | 32 | 12, 10 / 19, 23 | **mixed** | 32 | 22, 21 / 22, 23 | **helps** | 10, 12 of 30 |
| O50, RSI above 50 (claim 33's oscillator) | 6 | 2, 2 / 0, 0 | **does not help** | 6 | 0, 0 / 2, 2 | **does not help** | 2, 2 of 6 |
| VOL, volume above average (SMB only) | 6 | 2, 2 / 2, 2 | **does not help** | 6 | 4, 5 / 4, 4 | **helps** | 2, 2 of 4 |

P/DD counts can be out of fewer pairs where a P/DD does not exist. The sensitivities: ADX at or above 20 "does not
help" on both markets; the two other readings of the daily EMA50 are "mixed" on gold and "does not help" on BTC. Tables
§3 has every filter per chart and per script. On BTC the `e1` rows with F1, F2, E200-4H, E200-1D or STH carry the label
"soft leak (idea)": the idea of those rows cites study 1's 2019-2022 BTC results (PREREG 11, item 11).

**Each script with the video's own filter for it**, against no filter (Tables §3, the script lines)

| Script and its filter | Gold | BTC |
|---|---|---|
| ST with E200 | mixed | helps |
| PPST with E200 | mixed | helps |
| RMI with ADX20 | does not help | does not help |
| PS with E200 | mixed | helps |
| PMAX with D50 | mixed | mixed |
| SMB with ADX20 | mixed | mixed |
| VST with E200 | does not help | mixed |
| AT with E200 (ours) | mixed | helps |

**The video's EMA200 against your MA200 (C1)** (Tables §4). Here "helps" reads "the EMA does better than the SMA".

| Pair | Gold pairs | Gold `d` / `v` wins (net, P/DD) | Gold word | BTC pairs | BTC `d` / `v` wins | BTC word |
|---|---|---|---|---|---|---|
| E200 against F1 (same chart) | 48 | 17, 17 / 15, 14 | **does not help** | 48 | 23, 21 / 26, 26 | **mixed** |
| E200-4H against F2-4H | 6 | 3, 3 / 0, 0 | **does not help** | 6 | 3, 3 / 2, 2 | **does not help** |
| E200-1D against F2-1D | 12 | 8, 8 / 7, 6 | **mixed** | 12 | 10, 10 / 9, 9 | **the EMA does better than the SMA** |

So on gold the video's EMA200 was no better than your simple MA200. On BTC the word is "mixed" on the same chart and
"does not help" on the 4-hour bar; only the daily bar's EMA200 beat the daily SMA200.

**The two-trend-line test (claim 66)** (Tables §9; `CLAIMS.md`). The video says: pair a script with one filter from
another family; a second trend line "adds nothing". The second trend lines are the higher chart's Supertrend (STH, on
4H rows) and one script's direction on another's signal (AG-PPST, AG-PMAX, AG-ST, ours).

| Second trend line | Against | Gold | BTC |
|---|---|---|---|
| STH (16 pairs) | no filter | mixed | mixed |
| STH | E200 / ADX20 / D50 | does not help / mixed / does not help | mixed / mixed / mixed |
| AG-PPST on PMAX (2) | no filter | does not help | does not help |
| AG-PPST on PMAX | E200 / ADX20 / D50 | mixed / mixed / mixed | does not help / mixed / mixed |
| AG-PMAX on PPST and ST (4) | no filter, E200, ADX20, D50 | does not help (all four) | does not help (all four) |
| AG-ST on PMAX (2) | no filter | mixed | mixed |
| AG-ST on PMAX | E200 / ADX20 / D50 | mixed / mixed / mixed | does not help / mixed / mixed |

Claim 66, graded on the video's window: on gold it **holds in part**. Part (a), "adds nothing", does not hold: a second
trend line raised the profit factor over no filter in 18 of 24 rows (6 of 24 hold). Part (b), "another family is
better", holds: the other family's filter had the higher profit factor in 45 of 72 pairs. On BTC it **does not hold**:
(a) 9 of 24 rows hold, so a second trend line raised the profit factor in 15 of 24 (24 − 9); (b) the other family's
filter had the higher profit factor in 36 of 72 pairs, not more than half.

## 7. The controls, the exits and our own combinations

**In-sample** (`d`, `v`) with the words of 7.12; `e1` and `e2` counts **information**. Sources: Tables §5 to §8, §10
and §11.

**The controls** (each against its script's main rule). The word belongs to the first row of each pair, the control
(PREREG 7.12): "helps" means that the control did better than the script, so the question below is asked from the
control's side. In the last line the first row is SMB with the volume filter.

| Control | The word answers | Gold | BTC |
|---|---|---|---|
| SNP-X: the preset's EMA cross alone (13 / 34; 9 / 21 on 1H), against PS | does the bare EMA cross beat PS's checklist? | **helps**: yes (4, 4 / 5, 5 of 6) | **mixed** |
| SMB-CH: a plain 50-bar channel break, against SMB | does a plain channel beat "smart money"? | **helps**: yes (4, 4 / 4, 4 of 6) | **mixed** |
| RMI-R: RSI(14) alone, against RMI | does RMI do better without volume? | **mixed** | **mixed** |
| AT-R: AT with the RSI in place of the MFI | does AT do better without volume? | **mixed** | **mixed** |
| VS-H: VST's pipeline on a plain Supertrend | does the plain line beat VST's volume weighting? | **mixed** | **does not help**: no |
| SMB with VOL, against SMB without (C5) | does a volume filter help SMB's breakouts? | **does not help**: no | **helps**: yes |

On gold the plain controls beat two of the scripts: the bare EMA cross did better than Precision Sniper's full
checklist, and a plain channel break did better than Smart Money Breakout, in most pairs of both halves. On BTC the
plain line in VST's pipeline did not beat VST's volume weighting (it won at most half of its pairs).

**The exits** (each against the video's exit X0, same filter; claim 67's question)

| Exit | Gold word | Gold `e1` wins: net / P/DD (information) | Gold `e2` wins: net / P/DD (information) | BTC word | BTC `e1` wins (information) |
|---|---|---|---|---|---|
| XT2, a 2R target | **mixed** (d 18, 25; v 2, 22 of 32) | 6 / 4 of 32 | 17 / 20 of 32 | **mixed** (d 2, 3; v 16, 21) | 0 / 0 of 32 |
| XT3, a 3R target | **mixed** (d 21, 23; v 7, 20) | 7 / 6 of 32 | 21 / 19 of 32 | **does not help** (d 6, 4; v 7, 10) | 0 / 0 of 32 |
| XBE, break-even at 1R | **does not help** | 12 / 12 of 32 | 7 / 7 of 32 | **mixed** | 18 / 21 of 32 |
| XTL, the script's line as a trailing stop | **mixed** | 5 / 3 of 16 | 2 / 1 of 16 | **mixed** | 0 / 4 of 16 |
| SNP-M, Precision Sniper's own trade plan | **mixed** | 2 / 2 of 6 | 2 / 2 of 4 | **mixed** | 0 / 0 of 4 |
| SMB-X1, Smart Money Breakout's own levels | **does not help** | 1 / 2 of 6 | 4 / 4 of 4 | **does not help** | 0 / 0 of 4 |

Claim 67, "exit on the opposite signal, not before", **holds** on both markets in R14 a year (27 of 32 pairs on gold, 29
of 32 on BTC) and in `e1` too (information; `CLAIMS.md`). On gold in 2021-2026 the targets won most pairs on P/DD but
few on net in `v`; the selection ranked on P/DD, and all seven champions carry a target.

**Our own combinations against the scripts alone** (C3, C6, C7; over all scripts)

| Combination | Against | Gold | BTC |
|---|---|---|---|
| A second line: AG-PPST on PMAX | no filter / the video's filter K | does not help / mixed | does not help / mixed |
| A second line: AG-PMAX on PPST and ST | no filter / K | does not help / does not help | does not help / does not help |
| A second line: AG-ST on PMAX | no filter / K | mixed / mixed | mixed / mixed |
| The 200-bar Hull average, HF200 (16 pairs) | no filter / K / E200 | mixed / mixed / mixed | mixed / mixed / mixed |
| The AlphaTrend line as the trail of SMB and PS, XAT | the video's exit | mixed | mixed |
| Study 2's dashboard bias, FS (not eligible, not clean) | no filter | does not help | does not help |
| Study 2's ribbon trend, FR (not eligible, not clean) | no filter | does not help | does not help |
| Study 2's Heikin Ashi stop, XM2 (not eligible, not clean) | the video's exit | mixed | **helps** (4, 5 / 4, 6 of 7) |

- Per script there are a few "helps": on gold HF200 against the video's filter for RMI and PS, and against E200 for PS;
  on BTC HF200 against no filter for AT, and among study 2's tools (not eligible, not clean) FS against no filter for
  PS and XM2 against the video's exit for PPST and PS (Tables §10).
- Study 2's tools (C7) were chosen knowing their results on `e1` and `e2`, so their rows were never selectable and were
  not examined on those windows (PREREG 6.10). BTC's row with the best weekly Sharpe in 2021-2026 is one of them,
  `BTCUSDm|4H|COMBO|PMAX|LS|F0|XM2|S2`.

**Long only against long and short (C8)** (Tables §11): **helps** on gold (211, 233 / 185, 207 of 330 pairs); **mixed**
on BTC (121, 123 / 179, 189 of 333). By chart, long only "helps" on gold 1H and 4H and on BTC 1H, and "does not help" on
BTC 1D. In `e1` (information) long only won most pairs on both markets (gold 267 of 317 on net, BTC 222 of 280); on gold
those rows carry "soft leak (idea)".

## 8. The video's claims

The claims are a replication on the video's own window (`cw`, January 2021 to October 2026), per market; they are not
an exam, because the video chose on those data (PREREG 8.1). A figure "holds" within ±25% of the video's; "consistent
(within noise)" means that it misses that band but its 95% interval holds the video's figure. Sources: `CLAIMS.md`;
Tables §16.

**The video's test on our two markets** (4H, long and short, the 2-ATR stop, the video's exit; our rows V(s) and K(s) on
`cw`, `CLAIMS.md` "The claim rows per market"; the video's figures from `PREREG.md` 1.2, pooled over 11 markets)

| Script (its filter) | The video: PF; PF with the filter; R a year per market | Gold, no filter: trades, PF, R per trade, R a year | Gold with the filter: PF, R a year | BTC, no filter: trades, PF, R per trade, R a year | BTC with the filter: PF, R a year |
|---|---|---|---|---|---|
| ST (EMA200) | 1.17; 1.33; 5 | 237, 1.19, 0.11, 4.51 | 1.38, 4.76 | 293, 1.27, 0.17, 8.49 | 1.45, 7.13 |
| PPST (EMA200) | 1.34; 1.47; 7 | 147, 1.54, 0.34, 8.47 | 1.88, 8.35 | 197, 1.39, 0.27, 8.95 | 1.47, 5.67 |
| RMI (ADX20) | 1.37; 1.43; 7.5 | 133, 1.35, 0.23, 5.15 | 0.85, −1.61 | 204, 1.59, 0.39, 13.78 | 1.56, 8.56 |
| PS (EMA200) | 1.42; 1.59; 9 | 53, 1.67, 0.47, 4.26 | 1.89, 4.36 | 126, 0.95, −0.04, −0.78 | 0.98, −0.25 |
| PMAX (long only, D50) | 1.49; 1.63; almost 8 | 117, 1.70, 0.50, 9.96 | 3.34, 10.48 | 141, 1.65, 0.46, 11.07 | 2.60, 7.95 |
| SMB (ADX20) | 1.58; 1.65; 7 | 66, 2.76, 1.36, 15.37 | 3.15, 14.68 | 110, 1.82, 0.65, 12.29 | 1.27, 3.34 |
| VST (EMA200) | 2.56; 2.79; about 7 | 28, 2.42, 1.24, 5.95 | 2.42, 5.95 | 36, 2.19, 1.02, 6.26 | 2.34, 6.61 |

On its own window, the video's test mostly made money on our two markets too; the exceptions are Precision Sniper on
BTC, with or without its filter, and RMI with its ADX filter on gold. The filtered rows are the video's recipe (one
script, one filter).

On gold that profit depends on the trades that span a data hole of more than an hour (7 to 37 of them per row, of 28
to 237 trades). Without them all fourteen gold rows of the table have a profit factor below 1 on `cw`; without a
filter ST 0.84, PPST 0.75, RMI 0.86, PS 0.32, PMAX 0.61, SMB 0.27 and VST 0.30. On BTC, without a filter, only PS
(0.87) and VST (0.09) fall below 1 (`CLAIMS.md`, "without the trades across a hole"; information, PREREG 3.7).
Long-held trades are the most likely to span a hole, and a trend rule's big winners are held long, so this check is
harsh on trend rules; it is information, not a corrected result.

**Every claim** (on `cw`; the claim markets are information)

| # | The video says | Gold | BTC | Claim markets (information) |
|---|---|---|---|---|
| 1 | Supertrend makes money, barely: about 0.1R a trade | holds | holds or is consistent (within noise) | |
| 2 | Seven trades in ten lose | holds | holds | |
| 3 | PF 1.17, and 5R a year per market | holds | holds or is consistent (within noise) | |
| 4 | Its mean winner is 2.5R | holds | holds | |
| 5 | Four in ten trades are losers closed within two days | holds | holds | |
| 6 | About one trade a week | holds | holds | |
| 7 | Doubling the costs removes more than half its profit | holds or is consistent (within noise) | holds or is consistent (within noise) | |
| 8 | Without its five best trades it made 48R of about 320R | holds in part | holds in part | |
| 9 | On 1H the same signals lose (PF 0.98) | holds | holds or is consistent (within noise) | |
| 10 | The EMA200 almost halves the trades and lifts PF to 1.33; the six do better still | holds | holds in part | |
| 11 | Supertrend made nothing in 2025 | does not hold | does not hold | |
| 12 | The example episodes | does not hold | holds in part | USDJPY: does not hold |
| 13 | Each of the six makes more R per trade than ST, in the video's order | holds or is consistent (within noise) | holds in part | |
| 14 | Per year about 1.5 times ST's R; with costs doubled, more than 2 times | holds in part | holds in part | |
| 15 | Each wins less often than ST, but has a bigger mean winner | holds | holds | |
| 16 | Each passes the video's five checks | holds in part | does not hold | gold and BTC pooled: holds in part |
| 17 | Coins: PF above 1.7; gold: PFs between 1.4 and 2.8 | does not hold | does not hold | |
| 18 | Forex is flat; the indexes lose | — | — | FX pooled: holds in part; Nasdaq: holds in part |
| 19 | Longs carry all six; shorts about break-even or worse on five | holds in part | holds in part | |
| 20 | 2025 was flat or negative for most of the six | does not hold | holds | |
| 21 | They mostly catch the same big moves | holds | holds | |
| 22 | They win about one trade in four; ten losses in a row will happen | holds | holds in part | |
| 23 | PPST: a third fewer trades than ST, 27% winners, PF 1.34, 7R a year | holds or is consistent (within noise) | holds or is consistent (within noise) | |
| 24 | PPST loses on the indexes and on EURUSD and GBPUSD | — | — | EURUSD: holds; GBPUSD: holds; Nasdaq: does not hold |
| 25 | PPST with the EMA200: PF 1.47 in both halves | holds or is consistent (within noise) | holds | |
| 26 | PPST: one fast candle does not move the line | does not hold | does not hold | |
| 27 | PPST's episodes (gold March 2023; BTC October 2026) | holds | holds | |
| 28 | RMI: 26% winners, PF 1.37, 7.5R a year, two or three trades a month | holds in part | holds or is consistent (within noise) | |
| 29 | RMI held in both halves | holds in part | holds | |
| 30 | RMI: gold PF 1.45; keep it off stock indexes | holds | — | Nasdaq: holds |
| 31 | RMI lost in 2022 and in 2025 | does not hold | holds | |
| 32 | RMI with ADX above 20: PF 1.43, both halves about the same | holds in part | holds | |
| 33 | "Don't add another oscillator": ADX helps more than an oscillator | does not hold | does not hold | |
| 34 | RMI sells late, so its winners run | holds | holds | |
| 35 | BNB episodes | — | — | no market: cannot be tested here (no BNB) |
| 36 | PS: 9R a year, the best of the six; PF 1.42 | holds in part | holds in part | |
| 37 | PS: doubling the costs takes only 27% of its profit | holds or is consistent (within noise) | cannot be tested here | |
| 38 | PS: still almost 300R without its five best trades | does not hold | does not hold | |
| 39 | PS: the widest; gold PF 1.6; above water on the NASDAQ | holds | information (no verdict) | Nasdaq: cannot be tested here |
| 40 | PS: longs made nearly all its profit; shorts broke even | holds in part | cannot be tested here | |
| 41 | PS with the EMA200: PF from 1.42 to 1.59 | holds | holds or is consistent (within noise) | |
| 42 | PS's gold episode (October 2026) | does not hold | — | |
| 43 | PMAX: less than half ST's trades, PF 1.49, almost 8R a year | holds or is consistent (within noise) | holds or is consistent (within noise) | |
| 44 | PMAX: gold made money; Bitcoin PF 1.8 | holds | holds | |
| 45 | PMAX: the shorts lost; older half 1.81 against 1.2; 2025 lost | holds in part | holds in part | |
| 46 | PMAX: trade only the buys | holds | holds in part | |
| 47 | PMAX with the daily EMA50: PF 1.63; the newer half improves most | holds or is consistent (within noise) | holds in part | |
| 48 | PMAX flips less often than ST | holds | holds | |
| 49 | PMAX's USDJPY episode (September 2021) | — | — | USDJPY: holds |
| 50 | SMB: less than a third of ST's trades, PF 1.58, 7R a year | holds or is consistent (within noise) | holds in part | |
| 51 | SMB: 20% winners, the mean winner more than 6 times the mean loser | holds | holds | |
| 52 | SMB: gold PF 2.8; the worst of the six on GBPUSD and the indexes | holds | — | GBPUSD: holds; Nasdaq: cannot be tested here |
| 53 | SMB: its longest losing streak was 26 trades | information (no verdict) | information (no verdict) | |
| 54 | SMB with ADX above 20: PF from 1.58 to 1.65 | holds or is consistent (within noise) | holds in part | |
| 55 | SMB prints nothing in a range; its signals come about four days late | holds | holds | |
| 56 | SMB: take every signal | holds | holds | |
| 57 | SMB's BTC episode (June 2022) | — | does not hold | |
| 58 | VST on BTC 4H: 246 flips, 49 triangles | — | holds | |
| 59 | VST: 19% winners, mean winner almost 12R, PF 2.56 | holds | holds | |
| 60 | VST: its sells made money too | does not hold | holds | |
| 61 | VST: one trade is 42% of its profit | holds in part | holds in part | |
| 62 | VST: on gold 20 losses in a row over three years; 2024 flat | holds in part | holds in part (information) | |
| 63 | VST with the EMA200: PF from 2.56 to 2.79 | holds in part | holds | |
| 64 | VST is the one for forex | — | — | EURUSD: holds; USDJPY: holds; FX pooled: holds |
| 65 | BNB episode | — | — | no market: cannot be tested here (no BNB) |
| 66 | One filter from another family; never two trend lines | holds in part | does not hold | |
| 67 | Exit on the opposite signal; no target beats a target | holds | holds | |
| 68 | Trade it on 4H; below 4H is worse | holds | holds | |

The count (Tables §16): gold 60 claims: 26 hold, 9 hold or are consistent (within noise), 14 hold in part, 10 do not
hold, 1 other (claim 53, information). BTC 59 claims: 24 hold, 8 hold or are consistent, 15 hold in part, 8 do not
hold, 2 cannot be tested here, 2 other (claims 39 and 53). That BTC tally counts claim 62 among the graded words,
although the plan makes it information on BTC (PREREG 8.2; DEVIATIONS entry 10, item 197). Counted as
`claims_words.csv` marks it, BTC has 14 that hold in part and 3 information claims (39, 53 and 62).

In plain words:
- **How the tools behave mostly holds.** Supertrend loses about seven trades in ten and makes about 0.1R a trade on
  gold; 4H beats 1H (all six on gold, five on BTC); each of the six wins less often than Supertrend but with bigger
  winners; they catch the same big moves; PMAX flips less than Supertrend; SMB stays quiet in ranges and comes late;
  exiting on the opposite signal beats a target.
- **The claims about robust profit mostly do not.** None of the six survives without its five best trades on either
  market (claim 16; Precision Sniper's "almost 300R without the five best", claim 38, does not hold). The profit factors
  on BTC were not all above 1.7 (claim 17). Supertrend did not "make nothing in 2025" on either market (claim 11).
  "Don't add another oscillator" does not hold (claim 33). PPST's line also moves on bars without a new swing point
  (claim 26), as the plan expected, because it carries an ATR term.
- **Before 2021 (`e1`, information)**: on gold 15 claims hold, 13 hold or are consistent (within noise), 14 hold in
  part, 9 do not hold and 8 cannot be tested there; on BTC 16, 14, 13, 6 and 8 (Tables §16), or 5 that do not hold
  with claim 62 counted as information, as above. One change stands out: on gold in `e1` the 4-hour chart did not beat
  the 1-hour (claim 68 does not hold).
- **Known in advance** (PREREG 11, item 12): an earlier report ran Supertrend (10, 3) on 4H over 2021-2026, so claims
  1, 3 and 11 were broadly known on gold before this study.
- **Costs**: the video's costs include financing; ours are Exness spreads with no swap (claims 7 and 37).
- **Holes**: without the trades that span a data hole of more than an hour, 7 of the 53 gold claims recomputed hold
  (against 26 of 60 on all trades) and 20 do not hold (Tables §16, information). The seven gold claims that run their
  own trades (12, 26, 27, 42, 48, 55 and 56) are not recomputed (DEVIATIONS entry 10, item 77). On gold `cw` holds 62
  holes longer than an hour, 60 of them six hours or shorter (my count, from `holes.csv`), and a 4-hour trade often
  spans one.

## 9. The transfer check and the placebo entries

Both are information-weighted (PREREG 7.10). Sources: Tables §17; `transfer_verdicts.csv`; `placebo.csv`;
`SECONDARY.md`.

**The transfer check.** Every champion ran unchanged on silver, AUDUSD, NZDUSD, USDCAD, USDCHF and the Dow over 2021 to
13 Nov 2026 (`tr`; the data rule left out the first quarter of 2021 on all six, and also the first quarter of 2026 on
USDCAD: `DATA.md`). A champion "generalises" when its total R is above 0 at x1.0 and at x2.0 on at least 4 of the 6
markets. These years are out-of-sample only for this study's selection: how trend rules did on these markets was
already known from other studies (PREREG 11, item 12).

| Champion | Markets with R above 0 at both costs | Which | Verdict |
|---|---|---|---|
| Gold finalist 1, Supertrend | 2 of 6 | silver ("not a clean test"), the Dow | does not generalise |
| Gold finalist 2, Smart Money Breakout | 2 of 6 | silver, USDCAD | does not generalise |
| Gold finalist 3, AlphaTrend | 0 of 6 | — | does not generalise |
| Gold champion, Precision Sniper | 2 of 6 | NZDUSD, USDCHF | does not generalise |
| Pivot Point SuperTrend (gold champion and BTC finalist 2, the same rule) | 1 of 6 | the Dow | does not generalise |
| BTC finalist 1, Profit Maximizer | 0 of 6 | — | does not generalise |

Without the trades that hold a flagged bar, no champion generalises either (Tables §17). Tables §17 also shows, beside
each champion, the matched Supertrend row's R14 a year on each market (PREREG 7.10), for example 6.69 on silver for
the gold long-only rows and 5.57 for the long-and-short rows. On silver, USDCAD and the Dow, where that plain
Supertrend row's R14 a year was positive (3.06 to 6.69), every champion's was lower (my reading of Tables §17).

**The placebo entries.** For every champion, 1,000 sets of random entries: one per real trade, with the real trade's
side, the same stop rule and the same holding time, at bars drawn at random. p is (1 + the number of sets that did at
least as well in total R14) / 1,001: a small p means that the real entries' timing beat random timing.

| Champion | `dv` (in-sample): trades, p | `e1`: trades, p | `e2`: trades, p | `e0` (short; the weaker merge check): trades, p |
|---|---|---|---|---|
| Gold finalist 1, ST | 73, 0.039 | 36, 0.581 | 21, 0.436 | not examinable |
| Gold finalist 2, SMB | 46, 0.030 | 18, 0.096 | 6, 0.080 | 5, 1.000 |
| Gold finalist 3, AT | 72, 0.032 | 36, 0.874 | 20, 0.148 | not examinable |
| Gold champion, PS | 59, 0.019 | 31, 0.727 | 15, 0.103 | not examinable |
| Gold champion, PPST | 90, 0.009 | 43, 0.687 | 28, 0.064 | not examinable |
| BTC finalist 1, PMAX | 143, 0.030 | 53, 0.818 | — | 16, 0.106 |
| BTC finalist 2, PPST | 113, 0.054 | 41, 0.243 | — | 12, 0.382 |

On `dv`, the years they were chosen on (in-sample), six of the seven champions had a p below 0.05. That is what one
expects of rows picked as the best of 466 on those same years, so it is not evidence of good timing. On the sealed
windows none was below 0.05: every exam-window p is 0.064 or higher.

## 10. Multiple testing and the cumulative count

On the weekly profit and loss of `dv` at x1.0 (in-sample), over every row run on the symbol, each duplicate counted once
(PREREG 7.9; `multiple_testing.csv`; `SECONDARY.md`; Tables §18).

| Symbol | Rows tested | SPA p (against flat) | Reality Check p | SPA p against Supertrend (information) | Deflated Sharpe of the best row (null variance) | Deflated Sharpe of the finalists |
|---|---|---|---|---|---|---|
| Gold | 651 (672 rows, 21 duplicates) | 0.278 | 0.090 | 0.262 | 0.778 (0.604) | 0.685, 0.449, 0.406 |
| BTC | 659 (678 rows, 19 duplicates) | 0.381 | 0.588 | 0.165 | 0.257 (0.122) | 0.231, 0.217 |

- **Hansen's SPA** asks whether any row truly makes money after allowing for the number tried; a p of 0.05 or less
  would be convincing. Over the selectable rows alone it is 0.236 on gold and 0.324 on BTC. White's **Reality Check**
  is an older test of the same question, computed from the same resamples.
- **The deflated Sharpe ratio** is, roughly, the chance that a Sharpe ratio is real after allowing for the tries; 0.95
  would be convincing. The figure in brackets uses the "null variance", the spread of weekly Sharpe ratios that luck
  alone would give over these weeks, in place of the spread across the rows tried. The best rows are
  `XAUUSDm|4H|ST|ST|LS|E200|XT3|S2` (it did not qualify) and `BTCUSDm|4H|COMBO|PMAX|LS|F0|XM2|S2` (not eligible).

**The cumulative count** (`cumulative_count.csv`): the rules and designs run on these two markets so far, each read from
its study's own files.

| Study | Gold | BTC |
|---|---|---|
| Study 1, TradeIQ video 1 (rows) | 336 | 414 |
| Study 2, TradeIQ video 2 (rows) | 775 | 762 |
| Study 3, round 1 (variants) | 186 | 125 |
| The ladder study (designs) | 1,493 | 1,168 |
| FINAL10 (designs) | 87 | 78 |
| Round 2 (variants) | 167 | 72 |
| Study 4, this study (rows counted once) | 651 | 659 |
| **Total, a lower bound** | **3,695** | **3,278** |

That is 6,973 on both symbols. It is a lower bound: the searches in `backtest_results/improve/`, `balke/`, `optimise/`,
`sweeps/`, `levers/`, `robustness/` and `candidates/` are not counted row by row. At those totals the deflated Sharpe of
this study's best row, with the null variance, is 0.383 on gold and 0.047 on BTC. This is the fourth study of its kind
on the same two markets.

## 11. The money: $2,000 accounts

The champions on one $2,000 account with the bots' size rule (0.01 lot, plus 0.01 lot for every full $2,500 of
balance, at most 0.10 lot), at x1.0, next to the bots' current designs (FINAL10) and two buy-and-hold lines: 0.01 lot
held throughout, and the $2,000 fully invested with no leverage. **CAGR** is the growth a year; **max DD** here is the
largest fall in % below the account's running peak; **growth / DD** is CAGR % divided by max DD % (my computation from
the files' unrounded CAGR and max DD).

Sources: Tables §19, which reads the comparison page's files (`backtest_results/compare/data/`:
`tradeiq_supertrend__metrics.csv`, whose figures equal those of this folder's `accounts.csv`, a larger file with the
accounts of all 1,350 rows; `final10__metrics.csv`; `benchmarks__metrics.csv`). This study's drawdowns are on the
worst price of every minute; the bots' tick designs are marked every second (8y, 5y, new) or every tick (1y, the
median of eight timing runs), the Turtle every minute.

**Who chose on which years.** These windows mix in-sample and out-of-sample data, and not in the same way for every row
(`backtest_results/compare/README.md`, the `sample` field; the Sample column of Tables §19).

| Window | Dates | This study's rows | The bots' designs (FINAL10) | Studies 1 and 2 | Rounds 1 and 2 (filters on the bots) |
|---|---|---|---|---|---|
| 8y | 13 Nov 2018 to 13 Nov 2026 | mixed | mixed | mixed | mixed |
| 5y | 13 Nov 2021 to 13 Nov 2026 | in-sample | in-sample | mixed | in-sample |
| new | 13 Nov 2018 to 1 Jan 2021 | out-of-sample (it is `e1`) | out-of-sample for FINAL10's selection rule (its fair test), but seen (below) | mixed | round 1's exam window (T1); round 2's T1, a "second use", and information for its stacked rows (below) |
| 1y | 13 Nov 2025 to 13 Nov 2026 | in-sample | in-sample | out-of-sample | in-sample |

"New" is not unseen for the bots' designs: FINAL10 reported the designs' results there (its "fair test") and
recommended V3-lite and the Turtle System 2 + bot votes partly on them (FINAL10.md §8 and §10), and rounds 1 and 2
used it as their T1. For round 2's stacked rows (Top 2 + `MSD-D1`, Top 2 + `SLOPE100-D1` and its `SMB-D1` finalist) it
is the window their bases were chosen on, so it is information for them (round 2's PREREG 7.3 and 10).

**Gold, 8 years** (mixed for every row)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Supertrend 4H, long only, EMA200, 3R | $4,775 | +$2,775 | 11.5% | 17.5% | 0.66 | 109 |
| Finalist 2: Smart Money Breakout 4H, long only, ADX20, 2R | $3,301 | +$1,301 | 6.5% | 10.6% | 0.61 | 64 |
| Finalist 3: AlphaTrend 4H, long only, EMA200, 2R | $3,665 | +$1,665 | 7.9% | 12.5% | 0.63 | 108 |
| Champion: Precision Sniper 4H, EMA200, 2R | $3,737 | +$1,737 | 8.1% | 10.8% | 0.75 | 90 |
| Champion: Pivot Point SuperTrend 4H, EMA200, 3R | $3,590 | +$1,590 | 7.6% | 22.5% | 0.34 | 133 |
| **Bot: V3-lite** | $11,957 | +$9,957 | 25.0% | 33.0% | 0.76 | 809 |
| **Bot: Top 1** | $15,168 | +$13,168 | 28.8% | 32.5% | 0.89 | 1,240 |
| **Bot: Top 2** | $8,545 | +$6,545 | 19.9% | 17.1% | 1.16 | 1,316 |
| *Buy-and-hold 0.01 lot* | $4,678 | +$2,678 | 11.2% | 27.2% | 0.41 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $6,454 | +$4,454 | 15.8% | 31.1% | 0.51 | 1 |

**Gold, 5 years** (in-sample for this study and for the bots)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Supertrend | $4,635 | +$2,635 | 18.3% | 18.3% | 1.00 | 64 |
| Finalist 2: Smart Money Breakout | $2,822 | +$822 | 7.1% | 7.0% | 1.02 | 39 |
| Finalist 3: AlphaTrend | $3,809 | +$1,809 | 13.8% | 12.0% | 1.15 | 63 |
| Champion: Precision Sniper | $3,502 | +$1,502 | 11.9% | 10.7% | 1.11 | 47 |
| Champion: Pivot Point SuperTrend | $4,490 | +$2,490 | 17.6% | 20.8% | 0.84 | 77 |
| **Bot: V3-lite** | $10,748 | +$8,748 | 40.0% | 30.6% | 1.31 | 517 |
| **Bot: Top 1** | $12,433 | +$10,433 | 44.1% | 31.5% | 1.40 | 783 |
| **Bot: Top 2** | $8,880 | +$6,880 | 34.7% | 15.3% | 2.27 | 814 |
| *Buy-and-hold 0.01 lot* | $4,014 | +$2,014 | 15.0% | 30.4% | 0.49 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $4,157 | +$2,157 | 15.8% | 31.1% | 0.51 | 1 |

**Gold, "new"** (out-of-sample for this study; for the bots' designs, see above)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Supertrend | $1,999 | −$1 | −0.0% | 7.8% | −0.00 | 36 |
| Finalist 2: Smart Money Breakout | $2,109 | +$109 | 2.5% | 2.7% | 0.92 | 18 |
| Finalist 3: AlphaTrend | $1,941 | −$59 | −1.4% | 8.7% | −0.16 | 36 |
| Champion: Precision Sniper | $1,927 | −$73 | −1.7% | 7.7% | −0.23 | 31 |
| Champion: Pivot Point SuperTrend | $1,736 | −$264 | −6.4% | 18.0% | −0.36 | 43 |
| **Bot: V3-lite** | $2,340 | +$340 | 7.6% | 8.5% | 0.89 | 201 |
| **Bot: Top 1** | $2,226 | +$226 | 5.1% | 21.7% | 0.24 | 325 |
| **Bot: Top 2** | $1,910 | −$90 | −2.1% | 10.7% | −0.20 | 358 |
| *Buy-and-hold 0.01 lot* | $2,692 | +$692 | 14.9% | 10.8% | 1.39 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $3,151 | +$1,151 | 23.7% | 14.9% | 1.59 | 1 |

**Gold, the last year** (in-sample for this study and for the bots)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Supertrend | $2,428 | +$428 | 21.4% | 15.8% | 1.36 | 5 |
| Finalist 2: Smart Money Breakout | $2,357 | +$357 | 17.9% | 6.9% | 2.59 | 6 |
| Finalist 3: AlphaTrend | $2,294 | +$294 | 14.7% | 10.0% | 1.47 | 7 |
| Champion: Precision Sniper | $3,363 | +$1,363 | 68.2% | 8.2% | 8.27 | 8 |
| Champion: Pivot Point SuperTrend | $3,496 | +$1,496 | 74.9% | 8.9% | 8.38 | 13 |
| **Bot: V3-lite** | $3,656 | +$1,656 | 82.9% | 45.3% | 1.83 | 99 |
| **Bot: Top 1** | $4,165 | +$2,165 | 108.4% | 41.9% | 2.59 | 158 |
| **Bot: Top 2** | $4,018 | +$2,018 | 101.0% | 17.3% | 5.83 | 157 |
| *Buy-and-hold 0.01 lot* | $1,689 | −$311 | −15.5% | 51.2% | −0.30 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $1,852 | −$148 | −7.4% | 31.1% | −0.24 | 1 |

**BTC, 8 years** (mixed for every row)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Profit Maximizer 4H, no filter, 2R | $2,505 | +$505 | 2.9% | 8.8% | 0.32 | 196 |
| Finalist 2: Pivot Point SuperTrend 4H, EMA200, 3R | $2,696 | +$696 | 3.8% | 11.0% | 0.34 | 154 |
| **Bot: Top 2** | $4,149 | +$2,149 | 9.5% | 16.6% | 0.57 | 1,110 |
| **Bot: Turtle System 2 + bot votes** | $7,815 | +$5,815 | 18.6% | 32.5% | 0.57 | 60 |
| *Buy-and-hold 0.01 lot* | $2,650 | +$650 | 3.6% | 21.4% | 0.17 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $22,392 | +$20,392 | 35.2% | 77.6% | 0.45 | 1 |

**BTC, 5 years** (in-sample for this study and for the bots)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Profit Maximizer | $2,495 | +$495 | 4.5% | 8.0% | 0.57 | 123 |
| Finalist 2: Pivot Point SuperTrend | $2,595 | +$595 | 5.3% | 8.7% | 0.62 | 95 |
| **Bot: Top 2** | $3,919 | +$1,919 | 14.4% | 16.1% | 0.90 | 675 |
| **Bot: Turtle System 2 + bot votes** | $3,547 | +$1,547 | 12.1% | 38.4% | 0.32 | 41 |
| *Buy-and-hold 0.01 lot* | $2,072 | +$72 | 0.7% | 26.1% | 0.03 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $2,223 | +$223 | 2.1% | 76.6% | 0.03 | 1 |

**BTC, "new"** (out-of-sample for this study; for the bots' designs, see above)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Profit Maximizer | $1,951 | −$49 | −1.2% | 3.8% | −0.30 | 53 |
| Finalist 2: Pivot Point SuperTrend | $2,018 | +$18 | 0.4% | 1.5% | 0.27 | 41 |
| **Bot: Top 2** | $2,081 | +$81 | 1.9% | 2.3% | 0.84 | 322 |
| **Bot: Turtle System 2 + bot votes** | $2,858 | +$858 | 18.2% | 9.4% | 1.93 | 14 |
| *Buy-and-hold 0.01 lot* | $2,226 | +$226 | 5.1% | 4.8% | 1.08 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $9,085 | +$7,085 | 103.1% | 71.7% | 1.44 | 1 |

**BTC, the last year** (in-sample for this study and for the bots)

| | Final equity | Net | CAGR | Max DD | Growth / DD | Trades |
|---|---|---|---|---|---|---|
| Finalist 1: Profit Maximizer | $2,093 | +$93 | 4.7% | 6.4% | 0.72 | 22 |
| Finalist 2: Pivot Point SuperTrend | $2,126 | +$126 | 6.3% | 7.4% | 0.85 | 19 |
| **Bot: Top 2** | $2,119 | +$119 | 5.9% | 13.1% | 0.45 | 138 |
| **Bot: Turtle System 2 + bot votes** | $3,039 | +$1,039 | 52.0% | 22.4% | 2.32 | 7 |
| *Buy-and-hold 0.01 lot* | $1,697 | −$303 | −15.2% | 22.9% | −0.66 | 1 |
| *Buy-and-hold, $2,000 fully invested* | $1,404 | −$596 | −29.8% | 44.5% | −0.67 | 1 |

What the tables say:
- **Gold, 8 and 5 years:** the bots' designs made several times more money. Over 5 years the champions mostly had
  smaller drawdowns (7.0% to 20.8%, against 15.3% to 31.5%; Top 2's 15.3% is below the Supertrend finalist's 18.3% and
  the PPST champion's 20.8%, and the two sides' drawdowns are marked on different prices, as said above) but grew far
  more slowly (7.1% to 18.3% a year, against 34.7% to 44.1%); Top 2 has the best growth / DD on both windows (1.16 and
  2.27).
- **Gold, the last year:** the Pivot Point SuperTrend and Precision Sniper champions show the best growth / DD of the
  table (8.38 and 8.27), on 13 and 8 trades. These are years they were chosen on, and both failed `e1`.
- **Gold, "new"** (out-of-sample for this study and for FINAL10's selection rule): only finalist 2 made money among
  this study's rows (+$109); V3-lite made +$340 and Top 1 +$226; Top 2 lost $90, ending below four of the five
  champions. On growth / DD finalist 2 (0.92) was level with V3-lite (0.89). Holding gold beat every rule of the table.
- **BTC:** Top 2 leads over 5 years (0.90 against 0.57 and 0.62); Top 2 and the Turtle tie over 8 years (0.57 each,
  against 0.32 and 0.34); the Turtle leads on "new" (1.93) and in the last year (2.32).
- **The accounts compound.** The rules add size as the account grows, while buy-and-hold of 0.01 lot does not.

### The equity graphs

Drawn from the same files (`img/graphs.csv` lists every graph, its series and its source files). The 8y, 5y, new and 1y
graphs draw this study's rows (on gold four of the five champions, on BTC the two finalists), the bots' designs and both
buy-and-hold lines. The gold equity graphs leave one champion out (`img/graphs.csv`: "1 featured not drawn"): the
Pivot Point SuperTrend champion on every window shown here except the last year (it is the worst in `e1`, −$264, and
the best in `e2`, +$82), and the Precision Sniper champion on the last year. The study page draws every row. The
exam-window graphs draw this study's rows only, each from a fresh $2,000: neither the bots nor buy-and-hold have an
account on those windows.

![Gold, 8 years: three finalists and the Precision Sniper champion against the bots' designs and buy-and-hold](img/equity_XAUUSDm_8y.png)

![Gold, 5 years](img/equity_XAUUSDm_5y.png)

![Gold, "new" (13 Nov 2018 to 2020), out-of-sample for this study](img/equity_XAUUSDm_new.png)

![Gold, the last year](img/equity_XAUUSDm_1y.png)

![BTC, 8 years (log scale)](img/equity_BTCUSDm_8y.png)

![BTC, 5 years](img/equity_BTCUSDm_5y.png)

![BTC, "new"](img/equity_BTCUSDm_new.png)

![BTC, the last year](img/equity_BTCUSDm_1y.png)

The sealed exams alone, from a fresh $2,000:

![Gold, e1](img/equity_XAUUSDm_e1.png)

![Gold, e2](img/equity_XAUUSDm_e2.png)

![BTC, e1](img/equity_BTCUSDm_e1.png)

The drawdowns of the five gold champions over 8 years, beside the bots' designs and both buy-and-hold lines; then each
gold family on the two exam windows: the five picks as bars and, for the four families without one, their best row of
PREREG 7.11 (ranked on `dv`) as a tick. Only these nine focus rows have accounts there, so the ticks the graphs call
"in hindsight" were not picked on those windows; `img/families_XAUUSDm_new.png`, on `e1`'s span, sets each pick
against its family's best row there, picked in hindsight from all of the family's rows:

![Gold, 8 years: drawdowns](img/drawdown_XAUUSDm_8y.png)

![Gold, e1: each family's pick](img/families_XAUUSDm_e1.png)

![Gold, e2: each family's pick](img/families_XAUUSDm_e2.png)

The folder holds 67 graphs (`img/<kind>_<symbol>_<window>.png`: equity, drawdown, risk / return and families, per
symbol, on the page windows, the exam windows, `fwd` and the study's full span `s4-full`), listed in `img/graphs.csv`.

## 12. Compared with round 2, studies 1-3 and the bots' designs

### Improving V3-lite, Top 1 and Top 2 (round 2, and round 1 beside it)

Round 2 (`backtest_results/bot_filters_trend/`) tried this study's indicators as entry filters on the five designs the
bots run, plus gold Top 2 with each of round 1's two exam passes. A filter only blocks new entries. It is "better" when
it raises FINAL10's score (profit per quarter / worst quarterly drawdown) with no fewer profitable periods and at least
90% of the base's profit (its PREREG 5). Its exam compares each finalist with its base on T0 (April to December 2016
on gold, April to 13 Nov 2018 on BTC: data no design or filter had been scored on, the clean test), on T1 (`e1`'s
span) and, on gold, on T2 (`e2`'s span). T1 and T2 are a "second use": the bases' and round 1's results there were
known (its PREREG 7.2). Every T0 word is labelled "T0's merge check is the weaker one (7 days)" (section 13); BTC's
also say that the six-week T0 stub (1 Oct to 13 Nov 2018) weighs as much as a full quarter in the exam's mean per
period, and two gold words "examined on two T0 periods only" (round 2's PREREG 4.2 and 4.4; `exam_verdict.csv`).

The accounts below: final equity (growth / DD) of $2,000 at x1.0, from
`backtest_results/compare/data/bot_filters_trend__metrics.csv` (exported after `RESULTS_TABLES.md` was written) and,
for round 1, `bot_filters__metrics.csv`. The exam words are from `backtest_results/bot_filters_trend/exam_verdict.csv`
and `backtest_results/bot_filters/RESULTS.md`. 8y is mixed; 5y and 1y are in-sample; T0 is out-of-sample (one
continuous account over the whole of T0, where the stacked rows' own filters are not all warm: round 2's PREREG 7.3;
round 1 ran no T0). "New" is T1: round 1's exam window, a "second use" for round 2's finalists, and for the stacked
rows (Top 2 + `MSD-D1`, Top 2 + `SLOPE100-D1` and its `SMB-D1` finalist) the window their bases were chosen on, so
information only (round 2's PREREG 7.3).

| Design and filter | Round: exam | 8y | 5y | new | 1y | T0 |
|---|---|---|---|---|---|---|
| **Gold V3-lite** (base) | round 2: "no filter improved it"; round 1: no finalist | $11,957 (0.76) | $10,748 (1.31) | $2,340 (0.89) | $3,656 (1.83) | $2,132 (2.21) |
| **Gold Top 1** (base) | | $15,168 (0.89) | $12,433 (1.40) | $2,226 (0.24) | $4,165 (2.59) | $2,175 (1.62) |
| + 4H Supertrend direction (`ST-H4`) | round 2: fails the exam (T0, T1; its T1 is "not a clean test") | $15,078 (0.89) | $14,930 (1.59) | $2,170 (0.33) | $7,500 (8.37) | $2,134 (1.53) |
| + 1H Pivot Point SuperTrend trend (`PPST-H1`) | round 2: fails the exam (T0, T2) | $15,714 (0.98) | $12,568 (1.43) | $2,360 (0.56) | $6,730 (7.31) | $1,948 (−0.38) |
| + 1H longs only above the MA200 | round 1: failed T1 and T2 | $21,124 (1.16) | $18,330 (1.79) | $2,041 (0.05) | $8,979 (8.89) | |
| **Gold Top 2** (base) | | $8,545 (1.16) | $8,880 (2.27) | $1,910 (−0.20) | $4,018 (5.83) | $2,062 (0.70) |
| + daily Smart Money Breakout last break (`SMB-D1`) | round 2: fails the exam (T0) | $8,599 (0.99) | $7,463 (1.46) | $2,186 (0.91) | $3,302 (2.76) | $1,898 (−0.85) |
| + daily PPST trend and daily RMI state (`PPST-D1&RMI-D1`) | round 2: fails the exam (T0); its T0 word labelled "examined on two T0 periods only" (July to December 2016) | $7,572 (1.37) | $7,566 (2.31) | $2,120 (0.43) | $3,539 (5.30) | $1,892 (−1.10) |
| + daily Market Structure Dashboard (`MSD-D1`) | round 1: passed T1 and T2 (T2 while losing less than Top 2, −$1.13 against −$5.87 a quarter: "passes (loses less)" by round 2's PREREG 7.1); round 2, as a stacked base: "no filter improved it" | $8,209 (1.76) | $7,586 (2.50) | $2,213 (1.06) | $3,430 (5.72) | $1,895 (−0.86), filter not warm |
| + daily MA100 slope (`SLOPE100-D1`) | round 1: passed T1 and T2 | $8,314 (0.92) | $7,490 (1.56) | $2,182 (0.89) | $3,429 (3.16) | $1,980 (−0.21), not warm in 2016Q2 |
| + `SLOPE100-D1` and `SMB-D1` (stacked base) | round 2: information-weighted: T0 fails; its T0 word labelled "examined on two T0 periods only" (July to December 2016) | $8,593 (0.99) | $7,541 (1.53) | $2,165 (0.82) | $3,302 (2.76) | $1,950 (−0.52), not warm in 2016Q2 |
| **BTC Top 2** (base) | round 2: "no filter improved it"; round 1's 4H QQE MOD failed T1 | $4,149 (0.57) | $3,919 (0.90) | $2,081 (0.84) | $2,119 (0.45) | $1,995 (−0.48) |
| **BTC Turtle System 2 + bot votes** (base) | | $7,815 (0.57) | $3,547 (0.32) | $2,858 (1.93) | $3,039 (2.32) | $1,982 (−0.51) |
| + 1H Precision Sniper trend and 4H SMB last break | round 2: passes the exam (T0 "passes (loses less)") | $8,091 (0.62) | $4,239 (0.46) | $2,858 (1.93) | $3,039 (2.32) | $1,982 (−0.51) |
| + 4H SMB last break and 4H ADX above 20 | round 2: passes the exam (T0 "passes (loses less)") | $7,369 (0.51) | $3,395 (0.28) | $2,858 (1.93) | $2,635 (1.36) | $1,982 (−0.51) |
| + daily shorts only below the MA200 | round 1: failed T1 | $9,030 (0.76) | $4,650 (0.61) | $2,824 (1.62) | $2,946 (2.11) | |

- **Top 1 with the 4-hour Supertrend looks strong on the years it was chosen on** ($7,500 against $4,165 in the last
  year; $14,930 against $12,433 over 5 years). On T0 and on "new" (T1) it did worse than Top 1 itself (T0 $2,134
  against $2,175; "new" $2,170 against $2,226) and failed both; on T2 (2017 to 13 Nov 2018) it did better ($2,149
  against $2,126) and passed. T1 and T2 are a second use, and its T1 is "not a clean test" (round 2's PREREG 4.6).
  Round 1's 1H MA200 gate on Top 1 showed the same pattern and failed too.
- **Top 2's round-2 filters** cost profit over 5 years and lost money in T0, where Top 2 itself made $62.
- **The Turtle's two finalists** blocked no basket in T0 (share blocked 0) and ended "new" at exactly the base's
  $2,857.89 (`exam_verdict.csv`). Their T0 word is "passes (loses less)", which cannot support a live proposal (round
  2's PREREG 7.1-7.2); `supports_live` is false for every round-2 finalist.
- **Luck.** Over rounds 1 and 2 together, the SPA p-value that some filter beats its base is 0.846 (V3-lite), 0.364
  (Top 1), 1.000 (Top 2), 0.819 (BTC Top 2) and 0.690 (the Turtle), on the five-year accounts' daily profit and loss
  (13 Nov 2021 to 13 Nov 2026, in-sample; `backtest_results/bot_filters_trend/multiple_testing.csv`).
- **So round 2 adds nothing for the live bots.** Round 1's verdict stands (`backtest_results/bot_filters/RESULTS.md`):
  only gold Top 2 with `MSD-D1` or `SLOPE100-D1` passed its exam, and neither made more money than Top 2 over 8 years,
  5 years or the last year.

### Against studies 1 and 2

Final equity (growth / DD) on the page windows, from the same files (Tables §19; `tradeiq_rsi__metrics.csv` and
`tradeiq_2027__metrics.csv` for studies 1 and 2). Each study's own exam words: study 1's and 2's from their
`RESULTS.md`, this study's from `EXAM.md` (its exam can catch a gross failure, but it cannot rank the rows: PREREG
7.8). Study 2 has no BTC row on 8y and "new".

**Gold**

| Study: row | Its exam | 8y | 5y | new | 1y |
|---|---|---|---|---|---|
| 1: QQE MOD 1H, long only, 4H MA200 | PASS (hold-out) | $5,430 (0.47) | $4,780 (0.71) | $2,360 (1.26) | $2,284 (0.45) |
| 1: Laguerre RSI 1H, long only, 1H MA200 | PASS (hold-out) | $6,982 (0.51) | $6,217 (0.71) | $2,354 (1.24) | $2,577 (0.69) |
| 1: RSI 4H, long only, 4H MA200 | PASS (hold-out) | $5,467 (0.31) | $4,754 (0.43) | $2,279 (0.86) | $1,859 (−0.15) |
| 2: Trend Target Ribbon 1H, long only, 4H MA200 | passes the hold-out only | $9,368 (1.23) | $7,105 (1.31) | $2,375 (1.77) | $3,772 (3.16) |
| 2: Coil breakout 1H (ours) | passes the hold-out only | $3,393 (0.25) | $2,448 (0.14) | $2,230 (1.57) | $2,149 (0.34) |
| 2: 2027 setup 1H (ours) | passes the hold-out only | $8,177 (0.70) | $6,951 (0.98) | $2,407 (1.33) | $3,372 (2.02) |
| 4: Supertrend 4H (finalist 1) | fails the exam | $4,775 (0.66) | $4,635 (1.00) | $1,999 (−0.00) | $2,428 (1.36) |
| 4: Smart Money Breakout 4H (finalist 2) | fails the exam | $3,301 (0.61) | $2,822 (1.02) | $2,109 (0.92) | $2,357 (2.59) |
| 4: AlphaTrend 4H (finalist 3) | fails the exam | $3,665 (0.63) | $3,809 (1.15) | $1,941 (−0.16) | $2,294 (1.47) |
| 4: Precision Sniper 4H (champion) | fails the exam | $3,737 (0.75) | $3,502 (1.11) | $1,927 (−0.23) | $3,363 (8.27) |
| 4: Pivot Point SuperTrend 4H (champion) | fails the exam | $3,590 (0.34) | $4,490 (0.84) | $1,736 (−0.36) | $3,496 (8.38) |

**BTC**

| Study: row | Its exam | 8y | 5y | new | 1y |
|---|---|---|---|---|---|
| 1: Laguerre RSI 1D, long only, TSI above 0 | FAIL | $3,035 (0.24) | $2,254 (0.15) | $2,235 (1.61) | $2,013 (0.09) |
| 1: Volume Weighted RSI 1D | FAIL | $2,234 (0.09) | $2,223 (0.16) | $2,106 (1.20) | $1,787 (−0.68) |
| 1: TSI 4H, long only, 4H MA200 | PASS | $2,873 (0.29) | $2,419 (0.38) | $2,201 (1.90) | $1,992 (−0.06) |
| 2: Laguerre RSI 1D + Heikin Ashi candle | FAIL | | $2,275 (0.17) | | $2,013 (0.09) |
| 2: Laguerre RSI 1D + the dashboard's veto | PASS | | $2,406 (0.18) | | $2,209 (0.96) |
| 2: Coil breakout 1D (ours) | PASS | | $2,279 (0.18) | | $2,008 (0.03) |
| 4: Profit Maximizer 4H (finalist 1) | fails the exam | $2,505 (0.32) | $2,495 (0.57) | $1,951 (−0.30) | $2,093 (0.72) |
| 4: Pivot Point SuperTrend 4H (finalist 2) | fails the exam | $2,696 (0.34) | $2,595 (0.62) | $2,018 (0.27) | $2,126 (0.85) |

Read the windows with section 11's table: "new" lies mostly in the years studies 1 and 2 chose on and outside this
study's, and the last year is the reverse.

- **The exams.** Studies 1 and 2 chose on 2019 to June 2024 and were examined on gold's 2024-2026 rally (their
  hold-out), which most gold rows passed: study 1's three gold finalists passed it, as did 90% of its gold variants.
  Study 2's gold finalists passed the same hold-out and failed its Early window, 2017-2018, almost the same span as
  this study's `e2` (`backtest_results/tradeiq_2027/RESULTS.md`). This study chose on 2021-2026, which holds that
  rally; its gold champions passed `e2` (four of five) and failed 2018-2020 (`e1`).
- **Growth / DD.** Study 2's ribbon finalist has the best gold growth / DD of the TradeIQ rows over 8 and 5 years (1.23
  and 1.31), windows that mix its chosen years with others. On BTC this study's Pivot Point SuperTrend finalist has the
  best TradeIQ growth / DD over 8 and 5 years (0.34 and 0.62) and the Profit Maximizer finalist the next (0.32 and
  0.57), years that are partly or fully in-sample for them, and both failed `e1`.

### Against the bots' designs (FINAL10)

FINAL10 (`backtest_results/final10/FINAL10.md`) found V3-lite the most dependable gold design, and on BTC that only
trend following, through the Turtle breakout, made real money. Nothing here changes that, because no champion passed
its exam. On the money:
- every bot design made more money than every champion of this study over 8 and 5 years, on both markets (section 11;
  windows that mix in-sample and out-of-sample, or are in-sample, for both sides);
- on "new" (out-of-sample for this study, where it is `e1`, and for FINAL10's selection rule, but seen for the
  designs: section 11), V3-lite (+$340), Top 1 (+$226), BTC Top 2 (+$81) and the Turtle (+$858) made more money than
  every champion (at most +$109 on gold and +$18 on BTC); gold Top 2 lost $90 and ended below four of the five gold
  champions. On growth / DD the Smart Money Breakout finalist (0.92) was level with V3-lite (0.89) there;
- FINAL10 had already scored the classic 4-hour Supertrend in two hybrids: as an entry filter on V3-lite on gold
  ("V3-lite + H4 Supertrend filter") and on BTC as the trading signal itself ("Supertrend + bot votes": the Supertrend
  strategy of FINAL10's pool, §1.1, with the bot's votes added). On FINAL10's "new" window "Supertrend + bot votes"
  made +$142 on BTC, and "V3-lite + H4 Supertrend filter" lost 13.0% on gold on its M1-bar model (+13.2% on ticks)
  (PREREG 11, item 1). Round 2's Top 1 with the 4-hour Supertrend failed its exam.

## 13. Caveats

- **Power** (PREREG 7.8). One exam window holds too few trades to tell a good rule from a lucky one: "The exam can catch
  a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R." The standard error of the `e1` R14 per trade was
  0.19 to 0.37 for every champion (section 3). Even with the video's own edge, the plan's Monte Carlo passes one
  window only 38% to 52% of the time, and gold's two windows together 15% to 26%. A single pass is weak evidence; the
  comparison of qualifiers with non-qualifiers (section 4) is the test this exam can make, and it went against the
  selection on `e1`.
- **The windows before 2021 are not unseen** (PREREG 11, items 1-4):
  - the classic 4-hour Supertrend was scored from 13 Nov 2018 on gold and BTC (FINAL10's hybrids, the ladder's gate)
    and on silver, so `e1` is "not a clean test" for the 4H ST-family rows (Supertrend's own: ST, ST-SAR, ST-PINE), the
    other 4H rows that trade its signal, the 1H rows with STH and the AG-ST rows, and the matched Supertrend row, the
    relative leg's yardstick, was partly known there;
  - studies 1-3 scored other rules on `e1` and `e2`, and FINAL10 its designs on `e1`; the market path was known;
  - the plan's survey read studies 2 and 3's exam results; the relative leg was designed knowing study 2's base rates;
  - only the short `e0` slivers had never been scored by anyone.
- **Soft leaks of the idea** (PREREG 11, item 11): the MA200 rows (F1, F2, the higher-chart EMA200) and the
  higher-chart Supertrend rows cite study 1's 2019-2022 BTC results; the long-only rows cite the bots' experience on
  gold. Their `e1` words carry "soft leak (idea)".
- **What the port work saw before the freeze** (PREREG 11, item 9): it printed indicator values and event counts over
  every window, including Smart Money Breakout's own statistics table and Precision Sniper's re-entry counts, which are
  outcome-adjacent. No trade, profit or loss of a rule was computed, and no reading was chosen on them.
- **What else was read before the freezes** (PREREG 11, items 6 and 10). While the plan was written: the store's
  folders and one `meta.json` of an information market (USDJPYm, November 2017), the open times of BTC's Binance
  1-hour klines (no price, no volume), FINAL10's rows of its two Supertrend hybrids and the port drafts' scratch logs.
  Before both freezes, `DATA.md`'s data-rule counts, zero-volume runs and bar counts read the sealed windows' bars, and
  the merge checks read their events; none of them is a profit, a loss or a value of a rule.
- **Known in advance** (PREREG 11, item 12): an earlier report had run Supertrend (10, 3) on 4H over 2021-2026 (claims
  1, 3 and 11 on gold); the transfer markets' path, and how trend systems did there, were known from other studies; the
  Balke study had scored gold and BTC on 8y and on "new".
- **Study 2's tools as partners (C7)** were chosen knowing results on `e1` and `e2`; their rows were never selectable.
- **Costs.** Exness spreads with one extra spread on every stop; no swap, no commission, no other slippage. The video's
  costs include financing. The sealed windows had wider spreads relative to the stop than 2021-2026 (section 3); gross
  of spread the `e1` words do not change.
- **Bars and volume.** Our 4H and 1D bars use UTC boundaries; TradingView's gold may follow the New York session. BTC's
  volume is Binance's, not the feed's. The Precision Sniper and VST files may not be the versions the presenter ran, and
  Precision Sniper's start date was moved to the data start (PREREG 11, item 7).
- **The `e0` and `fwd` words** come from short windows (0.62 to 0.75 years and 0.04 years), on which P/DD ≥ 0.5 is a
  much stricter bar. `e0` also has the weaker merge check. The merge check computes an indicator a second time from a
  later start and asks that both runs give the same signals in the window; before `e1` and `e2` that later start is
  182 days after the data start, but before `e0` only 7 days fits, a weaker test (PREREG 3.5, Part 2). Round 2's T0
  has the same weaker check, by a reading also on gold's 2016Q4, where 182 days would fit (round 2's DEVIATIONS entry
  2, item 6). With a 182-day check there, `PPST-D1&RMI-D1` would not have been a finalist and the stacked `SMB-D1`'s
  T0 would very likely have been "not examinable", not "fails" (round 2's `RESULTS.md`, section 13).
- **The accounts** compound, while buy-and-hold of 0.01 lot does not, and the bots' tick designs mark their drawdown on
  other prices than this study's minute bars.

**The deviations that touch what is reported here** (`DEVIATIONS.md`; each entry was written before the result it
could move, except where said)
- Entries 1-4, 6 and 7, before any result: Pine quotes reworded in plain words (1); the port work's late outputs listed
  (2); the readings the ports and drafts settled (3, 4); the port-finishing work (6); the rules review, with 36 fixes
  before `run` (7).
- **Entry 5:** a row whose trades copy an earlier row's exactly is scored but not ranked, and multiple testing counts
  it once (21 gold and 19 BTC rows).
- **Entry 8:** the warm-up and data rules made 52 rows per symbol not examinable on a required window, not 40 and 26 as
  the plan expected. The extra rows are Smart Money Breakout's 1D rows on both symbols, Precision Sniper's 1D rows on
  BTC and two more of RMI's 1D rows on BTC. They were decided from bar counts and merge checks before any result, and
  could not be champions.
- **Entry 9:** the re-derivation found no difference. One reading was noted: counting only the quarters with an open
  position in rule 3 would have replaced gold's Pivot Point SuperTrend champion with its long-only 3R twin; the
  finalists would not change. The plan's wording governs.
- **Entry 10:** the post-freeze modules' readings and fixes, before the exam. Three of its open notes bear on section
  4: the base rate sets the selectable qualifiers, not all of them, against the others; the one-in-four null rate is
  also printed for `e0` and `fwd`, which the plan's Monte Carlo does not cover; and a duplicate and the row it copies
  count as two rows in the base rate (item 193). It also logs the claims module's departures from the plan: intervals
  for counts and count ratios, and no interval for claim 62's span (items 64 and 65, from 8.1); the seven gold and
  eight BTC claims that run their own trades not recomputed without the hole or flagged trades (item 77, from 3.7).
  Its open notes can move claims 19 (b) and 32, claims 33 and 58 on `e1`, and the intervals behind claims 7 and 37's
  "holds or is consistent (within noise)", whose x1.0 and x2.0 draws are not paired when their trade counts differ
  (items 63 and 195); also the two-trend-line words, which are per token with no pooled word, and silver's "not a
  clean test" label, which marks only ST-family champions (item 196). The report's tally counts claim 62, information on
  BTC, among the graded words (item 197; section 8 moves it).
- **Entries 11 and 12:** the exam stopped twice in the base rate's look-ahead check (the VST placebo rows' rates on cut
  markets) and was fixed in the exam module only. The first two attempts' files were set aside unread; the second's
  champion files equal the first's byte for byte.
- **Entry 13, after results:** C1's second word was set to the plan's ("does not help") after `compare` had written
  its words and they had been read, gold's E200 against F1 included. Only the wording of 24 lines changed; no pair,
  win or count.

## 14. What goes live, and what happens next

- **Nothing goes live from this study.** No champion passed its exam (`EXAM.md`; one window can catch a gross failure,
  but it cannot rank the rules: PREREG 7.8), and VST is research only. Live changes are the owner's decision, and a
  demo account comes first (PREREG 1.3); with no pass, there is nothing to propose.
- **Nothing goes live from round 2:** no finalist supports a live change (`exam_verdict.csv`).
- **The bots stay as they are.** No champion passed its exam, so nothing here is a reason to change them. On the money,
  the designs made more over 8 and 5 years (mixed and in-sample windows); on "new", V3-lite and Top 1 made more than
  any gold champion, while gold Top 2 lost $90 (section 12). Study 3's one open suggestion stands: if a lower drawdown
  on gold Top 2 matters more than 5% to 29% of its profit, try Top 2 with `MSD-D1` on a demo account first
  (`backtest_results/bot_filters/RESULTS.md`).
- **The forward re-scores.** `fwd-1` (13 Nov 2026 to 13 Feb 2027) and `fwd-2` (to 13 May 2027) are scored at the first
  store refresh whose data reaches their end, each logged in `DEVIATIONS.md` before it runs, with fresh Binance klines
  and their check (PREREG 3.1, 9.2). They are the only fully clean test, but they are information-weighted: they
  cannot turn these fails into passes. So far (`fwd`, about two weeks) only one champion has traded.

## 15. Files

- **The plan and its log:** `PREREG.md` (and its sha256), `DEVIATIONS.md`.
- **The study notes:** `STUDY.md` (what each script computes, what the video says about it, and how it was ported).
- **Data and ports:** `DATA.md` (`data_*.csv`, `holes.csv`), `porting/<key>.md`, `survey/`.
- **The selection:** `CANDIDATES.md`, `FINALISTS.draft.md`, `FINALISTS.md` (frozen, with its sha256), `REDERIVATION.md`
  (`rederivation/`), `qualification.csv`, `champions.csv`, `freeze_checks.csv`, `grid.csv`, `results_run.csv`,
  `trades_<window>.csv.gz`, `quarters_run.csv`, `weekly_run.csv.gz`, `buy_and_hold.csv`, `run_info.csv`.
- **The exam:** `EXAM.md`, `exam.csv`, `exam_trades.csv.gz`, `exam_buy_and_hold.csv`, `exam_checks.csv`,
  `exam_info.csv`, `exam_runs.csv`, `exam_spread.csv`, `base_rate.csv`, `results_exam.csv`, `results_e0.csv`,
  `results_e1.csv`, `results_e2.csv`, `results_fwd.csv`, `trades_exam_<window>.csv.gz`, `results_recheck_*.csv`.
- **The claims:** `CLAIMS.md`, `claims.csv`, `claims_e1.csv`, `claims_words.csv`, `claims_tables.csv`,
  `claims_flagged.csv`.
- **The comparisons, multiple testing, transfer and placebo:** `SECONDARY.md`, `comparisons.csv`,
  `comparisons_words.csv`, `comparisons_unmatched.csv`, `multiple_testing.csv`, `cumulative_count.csv`,
  `transfer.csv`, `transfer_verdicts.csv`, `transfer_examinable.csv`, `results_tr.csv`, `placebo.csv`,
  `placebo_sets.csv.gz`.
- **The report's tables:** `RESULTS_TABLES.md`, `report_*.csv`.
- **Accounts and pages:** `accounts.csv`, `accounts_beside.csv`, `accounts_curves.csv.gz`, `accounts_info.csv`,
  `page_data/`, `index.html`, and the comparison page's files `backtest_results/compare/data/tradeiq_supertrend__*`.
- **Graphs:** `img/` (listed in `img/graphs.csv`).
- **Code:** `backtesting/research/tradeiq3.py` (the driver), `tradeiq3_market.py` (the shim and guard),
  `tradeiq3_filters.py`, `tradeiq3_ind_<key>.py` (the ports), `tradeiq3_rules_<key>.py` (the rules), the second ports
  `tests/tradeiq3_oracle_<key>.py`, and the tests `tests/test_tradeiq3*.py`.
