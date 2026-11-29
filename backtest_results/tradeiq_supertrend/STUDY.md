# The TradeIQ video 3, studied: the Supertrend family, what each script does and how we tested it

29 Nov 2026. These are the study notes of study 4 (`backtest_results/tradeiq_supertrend/`), written after the exam,
as the plan asks (`PREREG.md` 9.1: what each script computes, what the video says about it, and the porting notes in
brief). For each script they say how it is calculated, what TradeIQ says and claims about it, how we turned it into
rules for Exness gold (XAUUSDm) and BTC (BTCUSDm), and what rebuilding its code found. The answer to your questions is
in `RESULTS.md`. Each script's section ends with a one-line pointer to its best row and its exam word, taken from
`RESULTS_TABLES.md` sections 12 and 13. A family's best row is its champion or, if it has none, its examinable eligible
row with the highest P/DD over `dv` (for VST, its examinable VST information row), marked "not qualifying": it failed
at least one of the six qualification rules on `d`, `v` or `dv` (`PREREG.md` 7.11). Both come from the selection, in
sample; only the champions sat the exam, which is out of sample.

> **In brief**
>
> - **The video.** TradeIQ traded every signal of the classic Supertrend, and of 51 other indicators, the same way:
>   4H, 11 markets, January 2021 to October 2026, a stop 2 ATR away, no target, out on the opposite signal. Six
>   passed his five checks. Per trade they beat Supertrend 2.2 to 12.9 times; per year, by his own figures, only
>   about 1.5 times.
> - **What we did.** Supertrend, the six and AlphaTrend (an extra script you sent) were each rebuilt twice in Python,
>   independently, and the two versions agree bit for bit. We traded them on gold and BTC as the video does, with its
>   filters, your MA200, our own combinations and the scripts' own trade plans: 1,350 rules on the two markets.
> - **In sample and out of sample.** The rules were chosen on 2021-01-01 to 2026-11-13, the video's own years (in
>   sample). They were examined on years the video did not use: 2018-11-13 to 2021-01-01 on both markets, and
>   2017-01-01 to 2018-11-13 on gold. Those years are out of sample for the video and for our selection, but not
>   unseen: earlier studies scored other rules there, and the classic Supertrend's 4H direction on the first of them,
>   so every champion's word on that window carries "not a clean test" or "matched row not clean" (`PREREG.md` 3.2;
>   `RESULTS_TABLES.md` 12). The only fully clean test is the forward data, which only time adds.
> - **The result in one line.** Seven champions sat that exam, five on gold and two on BTC, and each of them gets
>   "fails the exam" (`RESULTS_TABLES.md` 12), so nothing from this study goes to a bot and the bots stay as they are
>   (`RESULTS.md` 1, items 1 and 9). `RESULTS.md` has the full answer.
> - **What the exam can and cannot say** (out of sample). What was chosen on 2021-2026 did not carry over to
>   2018-2020: none of the 8 gold and 6 BTC selectable qualifiers passed it, against 22% and 47% of the selectable rows
>   that did not qualify. Among the required windows only gold's 2017-2018 went the other way (75%, 6 of 8, against
>   18%); so did BTC's short April-November 2018 window, which is information-weighted (2 of 4, against 14%)
>   (`RESULTS_TABLES.md` 15; `RESULTS.md` 1, item 2). One window decides little either way: with no edge at all a
>   window passes about one time in four, and with the video's own edge a gold champion passes both of gold's windows
>   only about 15-26% of the time (`PREREG.md` 7.8).
> - **Your bots' designs, and the graphs.** Round 2 tried these indicators as entry filters on V3-lite, Top 1, Top 2
>   and the BTC bots: "no filter of this round improved an old strategy in the test that counts"
>   (`backtest_results/bot_filters_trend/RESULTS.md` 1). That test is its sealed exam, T0 (out of sample); in
>   Development (in sample) four bases had "better" filters, and the Turtle's two finalists read "passes the exam"
>   ("pass" on the comparison page), but T0 did not test them ("passes (loses less)" with nothing blocked), so that
>   pass cannot support a live change. Our own combinations (a second trend line, the Hull filter,
>   the AlphaTrend trail) did not beat the scripts alone, in sample (`RESULTS.md` 1, item 5). Every row's equity curve
>   is on this folder's `index.html`; `backtest_results/compare/index.html` puts the champions beside the bots'
>   designs, buy-and-hold and the earlier studies.
> - **Hull Suite was not tested.** Your copy stops after the Hull average, and you dropped it; a 200-bar Hull average
>   is used only as one of our own filters.

**The source.** On 28 Nov 2026 you sent the transcript of TradeIQ's third video ("Supertrend", 25:58) and nine Pine
scripts (`PREREG.md` 1.1). Seven are the video's: the classic Supertrend, its baseline, and the six it ranks. Two,
AlphaTrend and Hull Suite, are never named in it. None of the nine is TradeIQ's own. The files stay in your private
folder: this repository is public, so it holds only our descriptions in words (`survey/spec_<script>.md`), our own
ports and the sha256 of each file (`PREREG.md` 1.1). No line of Pine source is copied here.

**The video's test, the same for every script** (`PREREG.md` 1.2; `survey/transcript.md` 3):
- default settings and no confirmation, "just the signals";
- a signal on a closed candle, entry at the next candle's open, long and short;
- a stop 2 ATR from the entry, which is 1R; no target; out on the opposite signal or at the stop;
- costs: fees and slippage on crypto, the spread elsewhere, and financing while a trade is held; a stress run doubles
  every cost;
- 11 markets (Bitcoin, Ethereum, Solana, BNB, XRP; EURUSD, GBPUSD, USDJPY; gold; the S&P 500 and the NASDAQ), the 4H
  chart, January 2021 to October 2026 (about 5.8 years);
- **his five checks:** at least 200 trades; a profit in the older half and in the newer half; a profit on most
  markets; a profit without the five best trades; a profit with the costs doubled. Six of the 51 passed, and he ranks
  them by R per trade as a multiple of Supertrend's.

**The video's numbers**, pooled over his 11 markets on 4H. They are his in-sample figures: he chose the six, and each
one's filter, on these same data.

| Video rank | Script | R per trade against Supertrend | Trades | Win % | PF | R a year per market | The same with costs ×2 | His filter, and the PF it gives |
|---|---|---|---|---|---|---|---|---|
| baseline | Supertrend (ST) | 1× (about 0.1R) | 3,022 | about 30 | 1.17 | 5 | 2.3 | EMA200 → 1.33 |
| 6 | Pivot Point SuperTrend (PPST) | 2.2× | 1,935 | 27 | 1.34 | 7 | 4.9 | EMA200 → 1.47 in both halves |
| 5 | RMI Trend Sniper (RMI) | 2.5× | 1,822 | 26 | 1.37 | 7.5 | 5.3 | ADX > 20 → 1.43 |
| 4 | Precision Sniper (PS) | 2.7× | 1,987 | 26 | 1.42 | 9 | 6.5 | EMA200 → 1.59 |
| 3 | Profit Maximizer (PMAX) | 3.4× | 1,369 | 26 | 1.49 | almost 8 | 5.9 | daily EMA50 → 1.63; long only |
| 2 | Smart Money Breakout Signals (SMB) | 4.4× | 965 | 20 | 1.58 | 7 | 5.3 | ADX > 20 → 1.65 |
| 1 | Volume SuperTrend AI (VST) | 12.9× (7.5× without one trade) | 339 | 19 | 2.56 | about 7 | not given | EMA200 → 2.79 |

Sources: `PREREG.md` 1.2, from `survey/transcript.md` 2.1. "R a year per market" is his pooled R spread evenly over 11
markets and about 5.8 years, not a median of markets (`survey/transcript.md` 3.4).

**His own fine print** (`survey/transcript.md` 0 and 2.2, chapters 5, 13 and 14). Per year the six make only about 1.5
times Supertrend's R. The "10×" is VST, per trade only, and 42% of VST's profit is one Solana trade. The money came
from longs on coins and gold, in years when they rose; forex was flat except for VST (PF 2.27), and the stock indexes
lost for all but PS, which stayed just above water; 2025 was flat or negative for most of the six. **His recipe** (K10,
chapter 15): one script plus one filter from another family (the EMA200, ADX, or the daily chart), never two trend
lines ("they'll just agree"); the 4H chart; enter at the next open; a stop 2 ATR away, no target, out on the opposite
signal, "not before"; risk 1% a trade or less, and expect ten losses in a row.

**Our test in brief** (details under "How the test works").
- **What runs:** 1,406 rules ("rows"): 672 on gold, 678 on BTC and 56 on four claim markets (EURUSDm, GBPUSDm,
  USDJPYm and USTECm), which are information only. 466 rows on each of gold and BTC could be chosen
  (`RESULTS_TABLES.md` 1; `DEVIATIONS.md` entry 8). Every main rule uses the script's default inputs, except Precision
  Sniper's start date, a declared change for every PS row (section 4). Some other rows change one input or reading on
  purpose, as each script's section lists: PS's grade filters (SNP-A, SNP-AA), evidence v1 (SNP-V1) and VWAP day
  (SNP-NY), PPST's pivot ties (PP-TIE), the RSI alone in place of the money-flow reading (RMI-R, AT-R), VST's hl2
  centre (VS-H) and BTC's tick volume (the TICK rows) (`PREREG.md` 5.6).
- **The charts:** 1H, 4H and 1D. The video tested 4H.
- **The periods:** chosen on 2021-01-01 to 2026-11-13 (in sample); examined on the windows before 2021 (out of sample,
  but not unseen: "How the test works"); re-scored, as information-weighted checks, on the new data from 2026-11-13:
  to 13 Feb 2027 (`fwd-1`) and to 13 May 2027 (`fwd-2`), the end day left out, each at the first store refresh that
  reaches that date. The two weeks so far (`fwd`) are information only (`PREREG.md` 3.1).
- **Results** are per 0.01 lot after Exness spreads, with no swap. The plan (`PREREG.md`) was frozen by its sha256
  before any rule ran; every later reading of it is in `DEVIATIONS.md`.

## The scripts at a glance

| Video rank | Script (author; Pine version) | What it draws | What the video claims (claim numbers of `PREREG.md` 8.2) | What we tested (rows per symbol) | Family |
|---|---|---|---|---|---|
| baseline | **Supertrend** (no author line; the video says KivancOzbilgic; v4) | a line 3 ATR(10) from the middle of each candle that only tightens; a close through it flips the trend | it made money, barely (about 0.1R a trade, PF 1.17, 5R a year); it loses on 1H; the EMA200 lifts it to PF 1.33 (1-12) | the video's protocol with 19 filter slots, both sides and long only, on 1H, 4H and 1D; four exits; the script's always-in model; TradingView's built-in Supertrend as a control (76) | ST |
| 6 | **Pivot Point SuperTrend** (LonesomeTheBlue; v4) | the same kind of band, hung on a running centre line of 2-bar swing pivots | 2.2× ST per trade; a third fewer trades; "one trade instead of seven"; EMA200 → PF 1.47 in both halves (23-27) | the same set, the MA200 grid and four exits; its always-in model; the other pivot-tie readings (73) | PPST |
| 5 | **RMI Trend Sniper** (TZack88; v5) | a long / short state from the average of RSI(14) and MFI(14): long on a cross above 66 with a rising EMA(5), short below 30 with a falling one | 2.5×; it sells late, so winners run; ADX above 20 → PF 1.43; add trend strength, "not another oscillator" (28-35) | the same set and three exits; the state with no stop; RSI alone (does volume help?); an RSI filter as the other oscillator (69 gold, 71 BTC) | RMI |
| 4 | **Precision Sniper** v2.3.0 (WillyAlgoTrader; v6) | an EMA cross kept only if a checklist passes; the script's own model trade decides which labels print | 2.7×; the most R a year (9); doubled costs take only 27% of its profit; EMA200 → PF 1.59 (36-42) | the same set and three exits; its own stop, targets and step stops; its grade filters; the plain EMA cross as a control; sensitivities (82) | PS |
| 3 | **Profit Maximizer (PMax)** (KivancOzbilgic; v4) | a Supertrend whose bands hang on EMA(10) of the candle's middle; that EMA, not price, must cross the band | 3.4×; less than half of ST's trades; trade the buys; daily EMA50 → PF 1.63 (43-49) | the same set, the MA200 grid and four exits; its always-in model; two more readings of the daily EMA50; an earlier price-cross exit (76) | PMAX |
| 2 | **Smart Money Breakout Signals** (AlgoAlpha; v6) | breaks of the last swing high or low (25 bars on each side), with three targets and a stop | 4.4×; silent in ranges, about four days late; 20% winners, winners more than six times losers; ADX above 20 → PF 1.65 (50-57) | the same set and three exits; its own levels as stop and target; a plain 50-bar channel break as a control; a volume filter (71) | SMB |
| 1 | **Volume SuperTrend AI** (Zeiierman; v6; licence CC BY-NC-SA 4.0) | a Supertrend around a volume-weighted price; a triangle only when a nearest-neighbours vote fully agrees with a flip | 12.9× per trade (7.5× without one trade); 49 triangles in 246 flips on BTC 4H; EMA200 → PF 2.79 (58-65) | the same set and three exits; six controls of the "AI" part; research and information only (90 gold, 92 BTC) | VST |
| not in the video | **AlphaTrend** (KivancOzbilgic; v5) | a trailing line one ATR beyond the lows or the highs, switched by MFI(14) at 50; it signals when the line crosses its value of two bars back | no claim | the same set and four exits; the Confirmed alarm; an exit on a close across the line; RSI in place of the MFI (76 gold, 78 BTC) | AT |
| not in the video | **Hull Suite** (InSilico; v4) | Hull averages; your copy stops right after the average | — | not tested (your decision); only our filter HF200 uses a Hull average | — |
| — | **Our combinations** | two trend lines, a 200-bar Hull filter, the AlphaTrend trail, study 2's tools as partners | his advice (66 and 67) | 59 rows, 31 of them never eligible (section 10) | COMBO |

Sources: `PREREG.md` 1.1, 1.2, 6.1-6.10 and 8.2; `survey/SURVEY.md` 2. Claims 13-22 are about the six together and 68
is "trade it on 4H": both are listed in section 10.

**Words used below.**
- **ATR** (average true range) is the typical size of one bar. Unless a script names another, it is Wilder's ATR(14)
  of the rule's own chart.
- **R** is the risk of one trade. Under the video's protocol 1R is the stop distance, 2 × ATR(14) from the fill: a
  trade that makes +3R made three times what it risked. **R14** is the profit divided by 2 × ATR(14) at the decision
  bar, whatever the row's stop: the unit in which R is compared across rows with different stops.
- **PF** (profit factor) is gross profit ÷ gross loss. **P/DD** is net profit ÷ the worst drawdown.
- **An event** is a script's buy or sell, known at a bar's close. The scripts call them flips, labels, signals or
  triangles.
- **LS** rows trade both sides; **LO** rows are long only (a sell event only closes the long).
- **A row** is one complete rule, named symbol|chart|family|rule|side|filter|exit|stop. For example,
  `XAUUSDm|4H|ST|ST|LS|E200|X0|S2` is gold, 4H, Supertrend, both sides, the video's EMA200 filter, the video's exit (X0)
  and stop (S2): the video's own advice for Supertrend, called K1. Section 10 lists the filters and the exits.
- **A family** is the group of rows that gives at most one champion: one per script, plus COMBO for our combinations.
- **`d`, `v`, `dv`, `cw`, `e1`, `e2`, `e0` and `fwd`** are the windows of "How the test works". **The six** are PPST,
  RMI, PS, PMAX, SMB and VST.
- **Information** means figures (and words, where given) that bear on no selection and no verdict.
  **Information-weighted** means that a window or check gets the exam's words, shown beside the required ones, but
  never turns a pass into a fail or the reverse (`PREREG.md` 3.1).

**How often each script signals on our bars.** Events a year on `dv` (2021-01-01 to 2026-11-13, in sample), from the
two ports, which agree. These are the scripts' events, not trades: a row trades fewer, because a same-side event is
ignored while a trade is open and a filter cuts entries. BTC's scripts that read volume use Binance volume here.

| Script: the event counted | Gold 1H | Gold 4H | Gold 1D | BTC 1H | BTC 4H | BTC 1D | The video: trades a year per market, 4H |
|---|---|---|---|---|---|---|---|
| ST: flips | 146.5 | 40.8 | 6.7 | 195.9 | 50.3 | 9.4 | 47 |
| PPST: flips | 96.0 | 25.4 | 3.4 | 135.2 | 33.9 | 6.0 | 30 |
| RMI: BUY and SELL | 81.3 | 23.0 | 2.7 | 124.0 | 35.0 | 4.1 | 28 |
| PS: labels, "RE" included | 177.7 | 13.3 | 2.0 | 247.3 | 27.3 | 3.6 | 31 |
| PMAX: labels (the flips) | 68.7 | 20.3 | 2.4 | 95.7 | 24.4 | 4.3 | 21 |
| SMB: signals | 65.5 | 17.6 | 3.1 | 97.2 | 26.6 | 4.3 | 15 |
| VST: triangles | 20.6 | 6.0 | 0.9 | 26.9 | 8.7 | 1.4 | 5 |
| AT: labels | 143.7 | 41.1 | 5.3 | 184.0 | 52.0 | 9.0 | — |

Sources: `porting/st.md` 7, `porting/ppst.md` 6, `porting/rmi.md` 6, `porting/ps.md` 6, `porting/pmax.md` 7,
`porting/smb.md` 6, `porting/vst.md` 6 and `porting/at.md` 7; the video's column is `PREREG.md` 7.8 (his trades ÷ 64.15
market-years). 1D is thin everywhere: fewer than ten events a year.

## 1. Supertrend (KivancOzbilgic): the video's baseline

**In one line:** a line three ATRs from the middle of each candle. It only tightens while price stays on its side, and a
close through it flips the trend.

**How it is calculated** (all defaults: ATR period 10, Wilder's ATR, source hl2 = (high + low) / 2, multiplier 3)
1. The lower band is hl2 − 3 × ATR(10) and the upper band hl2 + 3 × ATR(10).
2. **The ratchet.** While the previous close stays above the previous bar's lower band, the lower band can only rise;
   after a close at or below it, it resets to its raw value. The upper band is the mirror. Both bands run on every
   bar, whatever the trend.
3. **The flip.** The trend starts up. It turns down when the close is below the previous bar's lower band, and up when
   the close is above the previous bar's upper band. Both tests are strict.
4. **The signals.** Buy on the bar the trend turns up, Sell on the bar it turns down. They alternate, so the script is
   always in the market. The line shown is the lower band in an up trend and the upper band in a down trend.
5. The level a close is tested against is the previous bar's band, so it is known one bar ahead. A stop resting on the
   line is therefore a different, intrabar rule: our exit XTL.

**What the video says:** It is one of the most used indicators on TradingView, and the baseline of the test. Traded on
11 markets on 4H for almost six years, 3,022 trades, it "made money, barely": about 0.1R a trade, seven trades in ten
lost, PF 1.17, 5R a year per market. In a clean trend it is all you need (BTC, January 2023: one buy at $16,860, sold
26 days later near $22,800, almost 30R). In a sideways market every push through the line is a new signal (XRP, August
to November 2022: 16 losers in a row, almost 15R in all). Four trades in ten are losers closed within two days. It
trades about once a week, so costs hurt it: doubling them took 55% of its profit. Without its five best trades it made
48R of about 320R. On 1H the same signals lost (more than 11,000 trades, PF 0.98). The EMA200 (buys only above it,
sells only below) almost halved the trades, lifted PF to 1.33 and almost doubled the profit per trade: then it is "a
fair tool", but no better than the first three of the six with no filter at all. It made nothing in 2025. **Claims
tested:** 1-12: the figures, 1H against 4H, the EMA200, 2025, and three of his episodes (BTC January 2023, gold March
2023, BTC June 2022), with USDJPY September 2021 as information. On gold, claim 11 was broadly known in advance, and
claims 1 and 3 largely so: an earlier report (`backtest_results/improve/external_strategies.md`) had run Supertrend
(10, 3) alone on 4H over 2021-2026 (`PREREG.md` 11, item 12).

**Our rules** (76 rows per symbol, 74 eligible; `PREREG.md` 6.1)
- **The base set (38):** every flip under the video's protocol (X0, S2), both sides and long only, on 1H, 4H and 1D,
  each with every filter of its chart's common set (section 10). Among them are the video's rows: V(ST) (4H, both
  sides, no filter), K1 (V(ST) with the EMA200) and K2 (V(ST) on 1H).
- **The MA200 grid (8):** the EMA200 and your SMA200 of the higher charts (E200-4H, E200-1D and F2-1D on 1H; E200-1D on
  4H).
- **The exits (16, on 4H, with no filter and with the EMA200):** a 2R or 3R target (XT2, XT3), the stop to break-even
  after 1R (XBE), and the line itself as a trailing stop (XTL).
- **ST-SAR (6):** the script's own model: always in the market (long only: long or flat), with no stop.
- **ST-PINE (6, a control):** TradingView's built-in `ta.supertrend(3, 10)`, a different algorithm that tests the flip
  against the current bar's band. **SA (2, a sensitivity):** the stop on the script's own ATR(10).
- **The matched Supertrend row.** The exam's relative leg compares every row with ST|chart|side|F0|X0|S2: this script
  under the video's protocol, with no filter, on the same chart and sides.

**Readings that matter** (porting notes)
- It is **not** TradingView's `ta.supertrend`: the script tests the flip against the previous bar's band (the built-in,
  against this bar's), resets a band on a close exactly on it, and falls back to the raw band in its warm-up
  (`survey/spec_st.md`, trap 4). Yet on gold's and BTC's bars no close sits on a band or between the two levels, and
  the built-in gives the same flip bars on every `dv` bar of all ten series checked (gold and BTC on three charts, and
  the four claim markets on 4H). The ST-PINE rows are therefore duplicates of ST's, scored but not ranked
  (`porting/st.md` 4, 6 and 10; `DEVIATIONS.md` entries 3 and 5).
- On `dv` (in sample) it flips 40.8 times a year on gold 4H and 50.3 on BTC 4H: 0.78 and 0.96 flips a week, the
  video's "about once a week" (`porting/st.md` 7).
- The classic Supertrend (10, 3) on 4H was scored before on the exam window `e1`, as FINAL10's hybrids and as the ladder
  study's gate (`PREREG.md` 11, item 1). So on `e1` "not a clean test" stands beside the words of every 4H row of the
  ST family, every 4H COMBO row that trades Supertrend's signal (with AG-PMAX, HF200 or XM2), every 1H row with STH
  and the AG-ST rows. Every other 4H row carries "matched row not clean" there, because the Supertrend row it is
  compared with is itself not clean (`PREREG.md` 7.6; `DEVIATIONS.md` entry 10, item 14; `RESULTS_TABLES.md` 12).
- The classic Supertrend of `backtesting/research/external.py` (`external._supertrend`), which FINAL10 and the ladder
  study used, gives the same flip bars as both ports from bar 10 on (`porting/st.md` 6).

**Result** (exam words: out of sample; best row and "not qualifying": in sample, from `d`, `v` and `dv`;
`RESULTS_TABLES.md` 12-13): gold's finalist `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2` (4H, long only, EMA200, 3R target)
"fails" on `e1` and on `e2`, so it "fails the exam"; BTC has no ST champion (its best row,
`BTCUSDm|4H|ST|ST|LS|D50|X0|S2`, is "not qualifying"). More in `RESULTS.md`.

Sources: `survey/spec_st.md`; `survey/transcript.md` 2.2 (chapters 1, 4 and 9) and 4.1; `PREREG.md` 6.1, 7.6, 8.2 and
11; `porting/st.md` 6, 7 and 10; `DEVIATIONS.md` entry 10; `RESULTS_TABLES.md` 12-13.

## 2. Pivot Point SuperTrend (LonesomeTheBlue): the video's number 6

**In one line:** Supertrend's band, hung on a running centre line of swing points instead of on every candle.

**How it is calculated** (all defaults: pivot period 2, ATR factor 3, ATR period 10)
1. **Pivots.** A pivot high is a bar whose high is strictly above the highs of the 2 bars before it and the 2 bars after
   it; a pivot low is the mirror. A pivot is known only at the close of the second bar after it.
2. **The centre.** The first pivot starts it. At each later pivot the centre becomes (2 × centre + pivot) / 3, so each
   new pivot weighs one third. On a bar that confirms a pivot high and a pivot low at once, only the high counts.
   Between pivots the centre does not move.
3. **The bands** are the centre ± 3 × ATR(10). They ratchet as Supertrend's do: the lower band only rises while the
   previous close holds above it, and the upper band only falls.
4. **The trend** is up when the close is above the previous bar's upper band, down when it is below the previous bar's
   lower band, and unchanged otherwise. Unlike Supertrend's, the test does not depend on the current trend. Buy and
   Sell are the trend changes, and they alternate.
5. The script draws its pivot marks and support and resistance circles two bars back, on the pivot bar. That is a
   look-ahead of the drawing only: the line and its signals use a pivot only from its confirmation bar.

**What the video says:** From 2020; 2.2× Supertrend per trade. Supertrend hangs its line on every candle; this one
hangs it on structure, so one fast candle does not move it. Gold 4H, March 2023: Supertrend caught the breakout
(+6.8R), then took six trades in the range, none profitable, leaving 1.6R after five weeks; PPST bought once at $1,863
and sold near $1,995 35 days later, +6.3R: "one trade instead of seven". In all: 1,935 trades (a third fewer than
Supertrend), 27% winners, PF 1.34, 7R a year (4.9 with costs doubled), and a mean winner of 3.4R against Supertrend's
2.5R. Best on Solana (2.6) and BNB (2); it lost on both stock indexes, EURUSD and GBPUSD. It still gets chopped (BTC,
October 2026: a buy stopped within a day). Use it on 4H with the defaults and the EMA200: PF 1.47 in both halves, 9 of
11 markets profitable. **Claims tested:** 23-27 (claim 24 on the claim markets, as information). Claim 26, "the line
moves only when the swings move", is true of the centre but not of the line, which carries an ATR term that changes on
every bar (`PREREG.md` 8.4).

**Our rules** (73 rows per symbol, 68 eligible; `PREREG.md` 6.2): the base set (38), the MA200 grid (8) and the four
exits on 4H (16), as for Supertrend; PP-SAR (6), the always-in model; PP-TIE-L, -R and -B (3 sensitivities: 4H,
both sides, no filter), the other readings of a pivot tie; SA (2). K3 is the video's row: PPST with the EMA200 on 4H.
Every PPST row is paired with the Supertrend row of the same tokens: do the pivots help? (`PREREG.md` 7.12).

**Readings that matter**
- **Pivot ties** are not documented by TradingView; we read them strictly (`PREREG.md` reading 14). On `dv` the other
  three readings move 2 flips of gold 1H and nothing else, so the PP-TIE rows are duplicates (`porting/ppst.md` 4 and
  7; `DEVIATIONS.md` entry 3, item 33, and entry 5).
- A pivot stored on its own bar would read two bars of the future: on `dv` it would change 168 / 46 / 2 flips on gold
  (1H / 4H / 1D) and 214 / 58 / 12 on BTC. The tests catch that misreading on every market (`porting/ppst.md` 4 and 9).
- On `dv` it flips 25.4 times a year on gold 4H and 33.9 on BTC 4H, against Supertrend's 40.8 and 50.3 on the same bars
  (`porting/ppst.md` 6).
- It forgets where its history starts: a chart that begins on 2019-01-01 gives the same values on every `dv` bar
  (`porting/ppst.md` 4).

**Result** (out of sample; `RESULTS_TABLES.md` 12): gold's champion `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2` (4H, both
sides, EMA200, 3R target) "fails" on `e1` and "passes" on `e2`, so it "fails the exam"; BTC's finalist
`BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2` "makes money, but no better than Supertrend" on `e1`, so it "fails the exam" too.

Sources: `survey/spec_ppst.md`; `survey/transcript.md` 2.2 (chapter 6) and 4.3; `PREREG.md` 6.2, 8.2 and 8.4;
`porting/ppst.md` 4, 6, 7 and 9; `RESULTS_TABLES.md` 12.

## 3. RMI Trend Sniper (TZack88): the video's number 5

**In one line:** a momentum switch: long when the average of RSI and money flow crosses above 66 while a fast EMA rises,
short when that average is below 30 while the EMA falls.

**How it is calculated** (defaults: length 14, levels 66 and 30; a 5-bar EMA is written into the script)
1. x = (RSI(14) of the close + MFI(14) of the typical price) / 2. Despite its name, the script computes no Relative
   Momentum Index: the RSI is the ordinary one. The MFI (money flow index) weighs each bar's typical price,
   (high + low + close) / 3, by its volume, so RMI reads volume.
2. **Positive** (long): x was strictly below 66 on the bar before and is strictly above 66 now, and the EMA(5) of the
   close rose on this bar.
3. **Negative** (short): x is below 30 and the EMA(5) fell on this bar. This is a level, not a cross: a long stay below
   30 keeps confirming it.
4. **BUY** is the bar on which the state turns positive, **SELL** the bar on which it turns negative; after the first,
   they alternate. The band drawn around price and the candle colours are display only.

**What the video says:** Published October 2023; 2.5× per trade. It uses momentum, not a trailing line: "RSI with
volume inside". The sell needs "a real fall", so sells come late and winners have room to run; green candles mean
long. 1,822 trades, 26% winners, PF 1.37, 7.5R a year, two or three trades a month per market, 5.3R a year with costs
doubled. It held in both halves (PF 1.48 in the older; the newer figure is garbled in the transcript, but must be below
1.37). Its two best trades were on coins; Solana and BNB above 2, gold 1.45, the S&P 500 0.64, so keep it off stock
indexes; 2022 cost it 72R and 2025 another 59R across the 11 markets. Use: it already has momentum and volume inside,
so add trend strength, "not another oscillator": ADX above 20 on the signal candle gave PF 1.43, about the same in both
halves; keep 14, 66 and 30. **Claims tested:** 28-34. Claim 33 uses a filter fixed in advance as the "other
oscillator" (RSI(14) on the trade's side of 50). Claim 35 (BNB) cannot be tested.

**Our rules** (69 rows on gold, 71 on BTC, 68 eligible; `PREREG.md` 6.3): the base set (38); XT2, XT3 and XBE on 4H,
with no filter and with ADX20 (12); RMI-ST (6), the state held with no stop, the video's "green candles mean long";
RMI-R (6, a control), RSI(14) alone in place of x: does volume help?; RMI with O50 (6, a control), the other oscillator
of claim 33; sensitivities: ADX at 20 or more (1) and RMI-TICK (2, BTC on Exness tick volume). K4 is RMI with ADX20 on
4H.

**Readings that matter**
- **The volume source decides BTC's signals.** On BTC 1H, `dv` has 727 signals with Binance volume and 563 with Exness
  tick volume, and only 248 of these fall on the same bar and side (`porting/rmi.md` 4 and 6). Exness's BTC tick
  volume is a near-constant heartbeat, so the study reads Binance BTCUSDT volume for BTC (`PREREG.md` 2.3).
- The state is positive on 58-68% of `dv` bars: the sell level (30) lies further from the middle than the buy level
  (66), so the state turns negative late, as the video says (`porting/rmi.md` 6).
- The seeds of the RSI and of the EMA and the strictness of the cross move no signal on `dv`; reading a division by
  zero as missing would move one BTC 1H BUY by 25 bars (`porting/rmi.md` 4).
- RMI-R's line was added to both ports after the drafts and reconciled bit for bit (`DEVIATIONS.md` entry 6). It
  signals 25-35% less often than the script on five of the six series, and 8% less on BTC 1D (`porting/rmi.md` 9).

**Result** (in sample: the selection on `d`, `v` and `dv`; `RESULTS_TABLES.md` 13): RMI has no champion on either
symbol; its best rows, `XAUUSDm|1D|RMI|RMI-ST|LS|F0|X0|S0` and `BTCUSDm|1H|RMI|RMI|LO|F2-4H|X0|S2`, are "not
qualifying", so neither sat the champions' exam.

Sources: `survey/spec_rmi.md`; `survey/transcript.md` 2.2 (chapter 7), 4.4 and 9; `PREREG.md` 6.3 and 8.2;
`porting/rmi.md` 4, 6 and 9; `RESULTS_TABLES.md` 13.

## 4. Precision Sniper (WillyAlgoTrader): the video's number 4

**In one line:** an EMA cross that must pass a checklist. The script also runs its own model trade, and that trade
decides which "Long" and "Short" labels appear.

**How it is calculated** (version 2.3.0; all defaults, preset Auto, except the start date below)
1. **The preset**, by chart: 1H is "Default" (EMAs 9 / 21 / 55, RSI 13, ATR 14, a stop of 1.5 ATR); 4H and 1D are
   "Swing" (EMAs 13 / 34 / 89, RSI 21, ATR 20, a stop of 2.5 ATR).
2. **The candidate:** the fast EMA crossing the slow EMA on a closed bar.
3. **The gate, in order:** the warm-up (165 bars on 1H, 267 on 4H and 1D); the date window; volatility (a candidate is
   skipped when the ATR is above 1.3 times its 42-bar average); momentum (the close beyond both EMAs); the RSI not
   extreme (a long is refused at or above about 75.9 on 1H and 70.4 on 4H and 1D; shorts mirror it); enough evidence;
   a valid trade plan.
4. **The evidence** (model "v2", the default) counts up to seven factors: the close on the trend EMA's side; the trend
   EMA's slope; a close beyond the previous 10-bar high or low; a rising MACD histogram; ADX of 20 or more with the DIs
   on the side; a volume spike (above 1.2 times the previous 20-bar average); the close on the day's VWAP side (not on
   1D). A label needs 4 of 7 factors on 1H, 5 of 7 on 4H and 4 of 6 on 1D.
5. **The plan:** entry at the close, rounded to the tick; a stop of 2.5 ATR on 4H and 1D (1.5 on 1H), widened to the
   low or high of the last 11 bars ± 0.2 ATR and capped at 3.75 ATR (2.25 on 1H); targets at 1R, 2R and 3R. After the
   first target the stop moves to break-even, after the second to the first target; all out at the third.
6. **The labels.** A candidate on the side of a model trade that is still open is dropped, and one "RE" re-entry label
   per crossover cycle may print after that cycle's model trade has closed. So which labels print depends on the
   model's stops and targets, and the whole model had to be ported.

**What the video says:** Published March 2026; 2.7× per trade, and the most profit per year of the six (9R a year per
market). The trigger is a fast EMA crossing a slow one (13 and 34 on 4H), kept only if a checklist passes: the close
beyond both EMAs, the RSI not extreme, volatility not spiking, and most of its evidence (trend, RSI, MACD, ADX, volume)
agreeing. The script draws its own stop and three targets; he did not use them. 1,987 trades, 26% winners, PF 1.42;
6.5R a year with costs doubled (doubling took only 27% of its profit, against Supertrend's 55%); without its five best
trades still almost 300R across the markets, "not one lucky run". The widest spread: 9 of 11 markets profitable (gold
1.6), and the only one of the six above water on the NASDAQ. Longs made nearly all the profit, shorts only broke even,
and its worst run was 20 losses in a row. Use: leave the preset on Auto and add the EMA200 (PF from 1.42 to 1.59, 10
of 11 markets profitable). **Claims tested:** 36-42, with claim 42's gold episode of October 2026 (a long on a Friday,
stopped on the Monday); the ETH example cannot be tested. **The code against the video:** version 2.3.0's default
evidence is not his spoken list. The RSI is only a veto on extremes, the MACD factor is its acceleration, and three
factors he does not name are added (the trend slope, a structure break, the VWAP) (`PREREG.md` 8.4). His list is the
older "v1" model, run as the SNP-V1 rows.

**Our rules** (82 rows per symbol, 74 eligible; `PREREG.md` 6.4): the base set (38) on the chart's labels, "RE" labels
included; XT2, XT3 and XBE on 4H (12); **SNP-M** (6), the script's own model as a plan we can trade: its stop and its
third target as fixed levels, its step stops and an exit at the opposite label, with the entry at the next open;
**SNP-A and SNP-AA** (12), the script's own grade filters ("A+ only", "A+ and A"); **SNP-X** (6, a control), the
preset's fast / slow EMA cross alone: does the checklist help?; sensitivities (8): the preset's ATR stop, evidence v1,
the script's own start date (SNP-2020), the VWAP day starting at 17:00 New York (gold) and BTC on tick volume. K5 is PS
with the EMA200 on 4H.
- **A declared deviation from the script.** By default the script takes entries only from 2020-01-01. Every PS row
  starts at the data start instead, so that PS can sit the exams before 2020; the script's own date is the SNP-2020
  sensitivity (your decision; `PREREG.md` 1.4, question 8, and 6.4).

**Readings that matter**
- **Evidence is the main filter.** On `dv`, 30%, 62% and 66% of gold's candidates (1H, 4H, 1D) and 30%, 54% and 57% of
  BTC's fail on evidence (`porting/ps.md` 6).
- **4H is thin on gold:** 78 labels on `dv`, 13.3 a year; BTC 4H has 27.3 a year. The video reports some 180 trades a
  market on 4H over about the same span (`porting/ps.md` 6).
- **Most 1H stops sit at the cap:** 73% of gold's 1H labels and 70% of BTC's have their stop at 2.25 ATR, because the
  11-bar structure lies further away (`porting/ps.md` 6).
- **The start date changes no label on `dv`**, so SNP-2020 trades SNP's labels on the selection windows; the two
  differ on the exams. On UTC 4H bars the 17:00 New York day starts on the same bars as the UTC day, so SNP-NY on 4H is
  SNP on 4H; and "A+ and A" asks for the same number of factors as the Swing preset, so SNP-AA on 4H and 1D is SNP.
  All three are duplicates (`porting/ps.md` 8; `DEVIATIONS.md` entries 3 and 5).
- Prices are computed in whole ticks (0.001 for gold, 0.01 for BTC), as the script rounds them (`porting/ps.md` 4).
- The "RE" labels and the "already open" drops depend on the model trade's outcomes. Counts of them were seen before
  the plan was frozen, so PS's exam words carry that note (`PREREG.md` 11, item 9; `RESULTS_TABLES.md` 12).

**Result** (exam words: out of sample; best row and "not qualifying": in sample, from `d`, `v` and `dv`;
`RESULTS_TABLES.md` 12-13): gold's champion `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2` (4H, both sides, EMA200, 2R target)
"fails" on `e1` and "passes" on `e2`, so it "fails the exam"; BTC has no PS champion (its best row,
`BTCUSDm|1D|PS|SNP-X|LS|F0|X0|S2`, is "not qualifying").

Sources: `survey/spec_sniper.md`; `survey/transcript.md` 2.2 (chapters 8 and 9) and 4.5; `PREREG.md` 1.4, 6.4, 8.2 and
8.4; `porting/ps.md` 4, 6 and 8; `RESULTS_TABLES.md` 12-13.

## 5. Profit Maximizer (KivancOzbilgic): the video's number 3

**In one line:** Supertrend's bands hung on a 10-bar EMA of the candle's middle; the EMA, not price, has to cross the
band to flip it.

**How it is calculated** (defaults: Wilder's ATR(10), multiplier 3, moving average EMA(10) of hl2)
1. MAvg = EMA(10) of hl2. The long stop is MAvg − 3 × ATR(10); while the current MAvg stays above the previous bar's
   long stop, the long stop can only rise. The short stop, MAvg + 3 × ATR(10), is the mirror.
2. **The direction** starts up. It turns down when MAvg falls below the previous bar's long stop, and up when MAvg rises
   above the previous bar's short stop (strict tests).
3. **The PMax line** is the long stop while the direction is up and the short stop while it is down. Buy and Sell are
   where MAvg crosses PMax; with any ATR above 0 these are exactly the direction's flips, which both ports check on
   every bar. It is always in the market.
4. Hidden by default: labels where hl2 crosses PMax, which our XPX exit reads. The script offers seven other averages;
   only the default EMA is used.

**What the video says:** From 2020; 3.4× per trade; written by Supertrend's author as his own fix for it. Supertrend
flips when price closes through the line; PMax flips when a 10-period EMA crosses it, so one wild candle cannot flip
it. USDJPY 4H, September 2021: Supertrend took six trades in six weeks, five of them losers, −2R; PMax waited a week
longer, bought once at 110.4, had no sell label for 35 days and was out at 113.6, +8.2R. 1,369 trades (less than half
of Supertrend's), 26% winners, PF 1.49, almost 8R a year from about two trades a month, 5.9 with costs doubled; all
five coins and gold made money (Bitcoin 1.8). The shorts lost; it was much stronger in the older half (1.81 against
1.2); 2025 was a losing year. Use: trade the buys (a sell label means close and wait), on coins and gold, on 4H; check
the daily chart first: when the signal agreed with the daily EMA50, PF rose to 1.63, and the newer half improved the
most, to 1.53. **Claims tested:** 43-49 (claim 49's USDJPY episode as information; its Solana half cannot be tested).
**The code against the video:** the EMA is of hl2, not of the close (`PREREG.md` 8.4).

**Our rules** (76 rows per symbol, 68 eligible; `PREREG.md` 6.5): the base set (38), the MA200 grid (8), and XT2, XT3,
XBE and XTL on 4H with no filter and with the daily EMA50 (16); PMAX-SAR (6), the always-in model; sensitivities: SA
(2), the two other readings of "agrees with the daily EMA50" (4: the daily close above its own EMA50; that EMA rising)
and the price-cross exit XPX (2). The video's rows are K6 (4H, long only) and K7 (4H, long only, D50). Every PMAX row
is paired with the Supertrend row of the same tokens: does crossing with an EMA help? (`PREREG.md` 7.12).

**Readings that matter**
- On `dv` it labels 20.3 times a year on gold 4H and 24.4 on BTC 4H, about half the classic Supertrend's rate, and only
  0-4% of its labels reverse within 12 bars, against 13-17% for Supertrend: the video's "one wild candle cannot flip
  it" (`porting/pmax.md` 7).
- No reading that the script leaves open moves a label on `dv`. Only readings the spec calls misreadings do: testing
  the flip against this bar's band removes every label (`porting/pmax.md` 4 and 11).
- The two other readings of the daily EMA50 are near twins: an EMA rises exactly when the close is above it, so they
  differ only where rounding decides. Both stay as sensitivities (`DEVIATIONS.md` entry 4, item 52).
- No Supertrend helper can be reused for it, because its ratchet and flip tests differ from Supertrend's
  (`survey/spec_pmax.md`, trap 14).

**Result** (exam words: out of sample; best row and "not qualifying": in sample, from `d`, `v` and `dv`;
`RESULTS_TABLES.md` 12-13): BTC's finalist `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2` (4H, both sides, no filter, 2R target)
"fails" on `e1`, so it "fails the exam"; gold has no PMAX champion (its best row,
`XAUUSDm|4H|PMAX|PMAX|LS|D50|XT2|S2`, is "not qualifying").

Sources: `survey/spec_pmax.md`; `survey/transcript.md` 2.2 (chapter 10) and 4.6; `PREREG.md` 6.5, 8.2 and 8.4;
`porting/pmax.md` 4, 7 and 11; `DEVIATIONS.md` entry 4; `RESULTS_TABLES.md` 12-13.

## 6. Smart Money Breakout Signals (AlgoAlpha): the video's number 2

**In one line:** a breakout script: it waits for a close beyond the last 25-bar swing high or low, and measures three
targets and a stop from the broken level.

**How it is calculated** (defaults: time horizon 25; a break is confirmed on the candle's close)
1. **Swings.** A swing high is a bar whose high is strictly above the highs of the 25 bars before it and the 25 after
   it; a swing low is the mirror. A swing is known only 25 bars later: about four days on 4H.
2. **The level.** The last confirmed swing high is the bullish level, armed once. A newer swing high replaces it, even
   if the old level was never broken and even if the new one is lower. The swing lows work the same way for the
   bearish side.
3. **The signal.** A bullish signal is the first close strictly above the armed level; the level is then spent. A
   bearish signal is the mirror. Two signals of one side in a row are possible, each needing a new swing. The label
   reads CHoCH when the previous break went the other way, otherwise BOS: the text differs, the signal does not.
4. On a bar that confirms a new swing, the swing replaces the level before the break is tested, so a break of the old
   level on that bar is lost.
5. **The levels.** v is the range from the bar after the swing to the break bar, and dist = v / 3. For a long the far
   target is the level + dist, the inner targets the level + 2/3 of dist and the level + 1/3 of dist, and the stop the
   level − dist. All are measured from the broken level, not from the close.
6. Its statistics table counts target touches on the signal bar itself, before the close that made the signal, so its
   "win rates" are biased upward. They are not trade results, and no rule reads them. But before the plan was frozen,
   the port drafts' scratch runs did compute and print the table (its three target "win rates" and its counters) on
   both symbols and all three charts, over a span that holds `e0`, `e1` and `e2`. That is outcome-adjacent: it counts
   how often price reached the levels that SMB-X1 and SMB-X3 trade. No reading or rule was chosen on it (`PREREG.md`
   11, item 9).

**What the video says:** Published January 2025; 4.4× per trade. It has no trailing line: it marks the swings with 25
candles on each side and waits, and inside a range, where Supertrend flips back and forth, it prints nothing. BTC 4H,
June 2022: Supertrend took five trades, all losers, −3.7R; SMB one short at $27,550, covered 26 days later at $22,130,
+4.5R; the long after it was stopped. 965 trades (less than a third of Supertrend's), PF 1.58, 7R a year from about
one trade a month, 5.3 with costs doubled. Only 20% win, but the mean winner is more than six times the mean loser:
"the whole edge". Solana 3.3, gold 2.8, XRP and BNB above 2; the worst of the six on GBPUSD and both indexes; its
longest losing streak was 26 trades, over a whole year. Its signals come late, about four days on 4H: "the price for
skipping the ranges". Use: coins and gold only, 4H, the default horizon; take every signal, because you cannot know
which will be the big one; ADX above 20 gave PF 1.65. **Claims tested:** 50-57 (claim 56 with 1,000 random-skip draws;
claim 57, the BTC short of June 2022). His "dashed line" to the breaking candle is solid in the code; the target lines
are the dashed ones, a trivial slip (`PREREG.md` 8.4).

**Our rules** (71 rows per symbol, 68 eligible; `PREREG.md` 6.6): the base set (38), on 1H and 1D too, although the
25-bar delay changes the rule's character there; XT2, XT3 and XBE on 4H with no filter and with ADX20 (12); **SMB-X1**
(6), the script's own levels: the stop at its stop level, the target at its far target, and an exit at the opposite
signal; **SMB-CH** (6, a control), a plain channel break, a close above the highest high of the previous 50 bars that
did not hold on the bar before (the mirror for shorts): does "smart money" beat a channel?; **SMB with VOL** (6), the
signal bar's volume above its 20-bar average; sensitivities: SMB-X3 (2, three equal parts at the three targets) and ADX
at 20 or more (1). K8 is SMB with ADX20 on 4H.

**Readings that matter**
- On `dv` a 4H signal comes a median 46 bars (gold) and 49.5 (BTC) after the swing it breaks, and never fewer than 26:
  about eight days, of which the 25-bar confirmation is about four (`porting/smb.md` 6).
- 17.6 signals a year on gold 4H and 26.6 on BTC 4H on `dv` (`porting/smb.md` 6).
- "The update before the test" swallows a break in one `dv` case only, on BTC 1H (`porting/smb.md` 4).
- The 1D state keeps old swing levels for months, so SMB's 1D series do not settle in time for the required exam
  windows: 14 of its 16 1D rows on each symbol (all but the two SMB-CH controls, which do not read SMB's swing levels)
  are "not examinable (warm-up)" there and could not be chosen; the plan expected 2, the E200 rows (`DEVIATIONS.md`
  entry 8; `qualification.csv`; `porting/smb.md` 8).

**Result** (exam words: out of sample; best row and "not qualifying": in sample, from `d`, `v` and `dv`;
`RESULTS_TABLES.md` 12-13): gold's finalist `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2` (4H, long only, ADX above 20, 2R
target) "makes money, but no better than Supertrend" on `e1` and "passes" on `e2` (labelled "thin"), so it "fails the
exam"; BTC has no SMB champion (its best row, `BTCUSDm|4H|SMB|SMB|LO|E200|X0|S2`, is "not qualifying").

Sources: `survey/spec_smb.md`; `survey/transcript.md` 2.2 (chapter 11) and 4.7; `PREREG.md` 6.6, 8.2, 8.4 and 11;
`porting/smb.md` 4, 6 and 8; `DEVIATIONS.md` entry 8; `qualification.csv`; `RESULTS_TABLES.md` 12-13.

## 7. Volume SuperTrend AI (Zeiierman): the video's number 1

**In one line:** a Supertrend around a volume-weighted price, with a nearest-neighbours vote; a buy or sell triangle
prints only when the line flips and the vote fully agrees.

**How it is calculated** (defaults: 3 neighbours, 10 data points, price trend WMA 20, prediction trend WMA 100, length
10, factor 3, centre WMA)
1. **The centre** is the 10-bar weighted average of close × volume divided by the 10-bar weighted average of volume:
   the close, weighted by recency and by volume.
2. **The bands** are the centre ± 3 × ATR(10), with the band logic of TradingView's built-in `ta.supertrend`: the flip
   compares the close with this bar's bands, so no level is known a bar ahead. In the script's own sign −1 means up.
3. **Each bar's label** is 1 when the 20-bar WMA of the close is above the 100-bar WMA of the line, else 0: a slow
   trend filter.
4. **The "AI" vote.** Among the last 10 bars, the current one included, the 3 whose line value is nearest the current
   value vote with their labels, weighted by closeness. The current bar always votes. The vote is exactly 1 only when
   all three labels are 1, and exactly 0 only when all three are 0; otherwise the line is drawn neutral.
5. **A buy triangle** is a flip up on a bar whose vote is exactly 1; **a sell triangle** is a flip down with a vote of
   exactly 0. The circles mark colour changes and are not signals.

**What the video says:** Published August 2023; 12.9× per trade, "the 10x one". Heavy-volume candles pull the line
harder, and a triangle is rare: on BTC the line flipped 246 times and only 49 flips got one, so the whole test had 339
trades. 19% winners, but the mean winner is almost 12R; PF 2.56; 9 of 11 markets profitable; "the one for forex"
(USDJPY 3.3, EURUSD almost 3); its sells made money too. The catch: one Solana trade (February 2021, $9.50 to $185 over
280 days, 196R) is 42% of everything it made. Without it VST is 7.5× Supertrend per trade, and per year, at about 7R
per market, it is no better than the others. The hardest to trade: a trade is held to the opposite triangle, sometimes
for months; on gold it lost 20 times in a row over three years, and 2024 was flat. Use: 4H, triangles only, plus the
EMA200 (PF from 2.56 to 2.79); expect about five signals a year per market, and you cannot skip one. **Claims
tested:** 58-64 (claim 64 on the FX claim markets, as information); claim 65 (BNB) cannot be tested.

**Our rules** (90 rows on gold, 92 on BTC; `PREREG.md` 6.7): the base set (38) on the triangles; XT2, XT3 and XBE on
4H (12); six controls of the "AI" part, each on 1H, 4H and 1D, both sides and long only: **VS-C** (the circles as
entries), **VS-F** (every flip, with no gate), **VS-E** (every flip with the EMA200 alone), **VS-G** (flips gated by
the bar's own label, without the vote), **VS-H** (the same pipeline on `ta.supertrend(3, 10)` of hl2: does the volume
weighting help?) and **VS-P** (a seeded placebo that keeps flips at the triangles' own rate; never eligible);
sensitivities: SA, an exit on the colour (XCOL) and VS-T-TICK (BTC on tick volume). K9 is VST with the EMA200 on 4H.
- **Information only.** Its licence is non-commercial (CC BY-NC-SA 4.0). So, by your decision, VST's rows run, qualify
  and are ranked, and the best examinable qualifier sits the exam as the "VST information champion"; but VST is never
  a finalist and never proposed for a bot (`PREREG.md` 1.4, question 5, and 7.2).

**Readings that matter**
- **The tie order is the reading that matters.** The 3rd and 4th nearest distances tie on 56-58% of bars, because the
  band holds one value for several bars. Breaking ties oldest-first instead of newest-first changes the colour on 1-2%
  of `dv` bars and moves 0-17 triangles per series (`porting/vst.md`, bottom line and 6).
- On BTC 4H over `dv` the line flipped 247 times and 51 flips printed a triangle (`porting/vst.md` 6: 123 + 124 flips,
  26 + 25 triangles). The video's figures, on its own window, are 246 and 49; claim 58 is graded on `cw`
  (`CLAIMS.md`).
- **The vote adds little to the label.** Every triangle is also a VS-G event, since the vote includes the bar's own
  label; on 4H the vote removes only 6 more flips on gold and 4 on BTC over `dv`, and on 1D none, so VS-G's 1D rows
  are duplicates of VS-T's (`porting/vst.md` 6; `CANDIDATES.md`, "Duplicates").
- Triangles come 6.0 times a year on gold 4H and 8.7 on BTC 4H on `dv`, against the video's "about five a year"; 1D
  is thin, at 0.9 and 1.4 (`porting/vst.md` 6).
- **BTC's 1H Binance volume has three runs of ten or more hours with no volume** (from 2018-02-08, 2018-06-26 and
  2019-05-15). The two later ones lie inside the spans of `e0` and `e1`, so BTC's 1H rows that read VST's line are "not
  examinable (data)" there and could not become the VST information champion (`PREREG.md` 2.3, 3.5 and 6.12;
  `DEVIATIONS.md` entry 3, item 21).
- VS-H is the VST port with its centre switched to hl2, which turns the line into `ta.supertrend(3, 10)`
  (`DEVIATIONS.md` entry 3, item 24).

**Result** (in sample: the selection on `d`, `v` and `dv`; `RESULTS_TABLES.md` 1 and 13): there is no VST information
champion on either symbol; the best rows, `XAUUSDm|4H|VST|VS-F|LO|E200|X0|S2` and `BTCUSDm|4H|VST|VS-T|LS|STH|X0|S2`,
are "not qualifying".

Sources: `survey/spec_vstai.md`; `survey/transcript.md` 2.2 (chapters 12 and 13) and 4.8; `PREREG.md` 1.4, 2.3, 3.5,
6.7, 6.12 and 8.2; `porting/vst.md` 6; `DEVIATIONS.md` entry 3; `CANDIDATES.md`; `RESULTS_TABLES.md` 1 and 13.

## 8. AlphaTrend (KivancOzbilgic): not in the video

**In one line:** a trailing line one ATR below the lows ("up" mode) or above the highs ("down" mode), switched by money
flow; it signals when the line crosses its own value of two bars back.

**How it is calculated** (defaults: multiplier 1, common period 14, the volume branch)
1. **Its ATR** is the 14-bar simple average of the true range, not Wilder's average, and the first bar has no true
   range.
2. **The mode** is up when the 14-bar money flow index of the typical price is at least 50, and down otherwise (also
   when it has no value). The script's "no volume data" switch puts RSI(14) of the close in its place.
3. **The line.** In up mode it is the higher of (low − ATR) and its previous value, so it can only rise; in down mode it
   is the lower of (high + ATR) and its previous value, so it can only fall. After a change of mode it keeps its old
   level until price clears it by one ATR. Before the line exists its previous value counts as 0, so a start in down
   mode sits at 0 until the first up-mode bar.
4. **The signals.** A raw buy is the line crossing above its value of two bars back; a raw sell is the mirror. A raw
   buy is labelled BUY only when the latest raw sell came at least two bars after the raw buy before it; SELL is the
   mirror. In principle the labels can repeat a side.
5. "Confirmed" alarms come one bar later, by a slightly different rule.

**What the video says:** nothing; AlphaTrend is never named in it. Your copy is complete and small, so you made it an
eligible script (`PREREG.md` 1.4, question 1). The video gives it no filter, so we use the EMA200, the filter the
video names first (`PREREG.md` 6.8). It has no claim.

**Our rules** (76 rows on gold, 78 on BTC, 72 eligible; `PREREG.md` 6.8): the base set (38); XT2, XT3, XBE and XTL on
4H (16); **AT-C** (6), the Confirmed alarms as entries and exits; **AT-X** (6), an extra exit at the first close across
the line (XAX); **AT-R** (6), the RSI switch: does volume help?; sensitivities: SA, AT-ALT (a repeated same-side label
is not a signal) and AT-TICK (BTC on tick volume). Its line is also the trail of SMB's and PS's entries in our XAT
rows (section 10).

**Readings that matter**
- On `dv` the labels never repeat a side, on any series, so AT-ALT trades AT's signals there and is a duplicate
  (`porting/at.md` 9; `DEVIATIONS.md` entry 5).
- The Confirmed alarm is the label one bar later on every `dv` bar but 0-2 per series: AT-C is AT delayed by one bar,
  almost exactly (`porting/at.md` 9).
- 41.1 labels a year on gold 4H and 52.0 on BTC 4H on `dv`, about one a week. Raw signals come in runs: 3.2 per label on
  gold 1H and 3.6 on BTC 1H (`porting/at.md` 7).
- With BTC's tick volume, 81-89% of the labels fall on the same bar and side as with Binance volume (`porting/at.md` 9).

**Result** (exam words: out of sample; best row and "not qualifying": in sample, from `d`, `v` and `dv`;
`RESULTS_TABLES.md` 12-13): gold's finalist `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2` (4H, long only, EMA200, 2R target)
"fails" on `e1` and "passes" on `e2`, so it "fails the exam"; BTC has no AT champion (its best row,
`BTCUSDm|4H|AT|AT|LS|E200|XT2|S2`, is "not qualifying").

Sources: `survey/spec_alphatrend.md`; `PREREG.md` 1.4 and 6.8; `porting/at.md` 7 and 9; `RESULTS_TABLES.md` 12-13.

## 9. Hull Suite (InSilico): not tested

Your copy (Pine v4) is not in the video, and it stops right after the Hull average is computed: it has no plot, colour
or alert, so it cannot be the script TradingView shows (`survey/spec_hull.md` 0). On 29 Nov 2026 you decided: "hull
suite is incomplete in tradingview only so ignore that indicator" (`PREREG.md` 1.4, question 2). So it has no family,
row, port or claim here (`PREREG.md` 6.9). A Hull moving average serves only as our own filter HF200: the close against
HMA(200) = WMA(2 × WMA(close, 100) − WMA(close, 200), 14), computed by study 1's verified helper (`PREREG.md` 5.3).
Nothing of the Hull Suite script (its modes, alerts or colours) is used.

## 10. Our own combinations, the filters and your MA200 idea

**The filters** (`PREREG.md` 5.3). Each says, at the close of each signal bar, whether a long and whether a short may
open. A higher-timeframe value is always that of the last closed bar. Comparisons are strict, and a value that does not
exist allows neither side. A filter only gates entries: a refused opposite event still closes the open trade.

| Filter | A long is allowed when (a short: the mirror) | Whose idea |
|---|---|---|
| F0 | always | — |
| E200 | the close is above its EMA(200), on the same chart | the video's (Supertrend, PPST, PS, VST) |
| E200-4H, E200-1D | the last closed 4H or 1D bar's close is above its own EMA(200) | ours (C1) |
| F1 | the close is above its SMA(200), on the same chart | your MA200 |
| F2-4H, F2-1D | the last closed 4H or 1D bar's close is above its own SMA(200) | your MA200 on a higher chart (study 2's F2) |
| ADX20 | ADX(14, 14) is above 20; both sides are then allowed, neither otherwise | the video's (RMI, SMB) |
| D50 | the decision close is above the EMA(50) of the last closed daily bar | the video's (PMAX) |
| STH | the Supertrend (10, 3) of the next chart up points up: 4H for 1H rows, 1D for 4H rows | ours (C2) |
| VOL | the signal bar's volume is above its 20-bar average; both sides are then allowed | ours, on SMB (C5) |
| O50 | RSI(14) is above 50 | ours: claim 33's "other oscillator" |
| HF200 | the close is above a 200-bar Hull moving average | ours (C3) |
| AG-PPST, AG-PMAX, AG-ST | that script's direction is up, on the same chart | ours (C3): a second trend line |
| ADX20GE, D50B, D50C | ADX at 20 or more; the daily close above its own EMA(50); that EMA rising | sensitivities |
| FS, FR | study 2's dashboard bias; study 2's ribbon trend | ours (C7), information only |

**The common filter set.** Every script's main rule runs on both sides with each filter of its chart's set: on 1H F0,
E200, F1, F2-4H, ADX20, D50 and STH; on 4H the same with F2-1D in place of F2-4H; on 1D F0, E200, F1, ADX20 and D50
(`PREREG.md` 5.4). That is 19 filter slots per side, 38 rows per script.

**The exits and stops** (`PREREG.md` 4.2 and 4.5).

| Token | What it does |
|---|---|
| X0 | the video's protocol: at each event, enter if the side and the filter allow it; out at the opposite event (reversing at the same open if that side is allowed) or at the stop; no target; a same-side event is ignored while a trade is open; after a stop, wait for the next event of either side |
| XT2, XT3 | X0, plus a target at 2R or 3R from the fill |
| XBE | X0, with the stop moved to the fill once price has gone 1R in favour |
| XTL | X0, with the script's own line as a trailing stop (ST, PPST, PMAX, AT), from the bar after the entry's decision bar |
| XAT | X0, with the AlphaTrend line as the trailing stop of another script's entries (SMB, PS); a level on the wrong side of its bar's close is not used |
| XAX | X0, plus an exit at the first close across the AlphaTrend line (AT-X) |
| XCOL, XPX | VST: X0 plus an exit when the colour is no longer the trade's; PMAX: X0 plus an exit when hl2 crosses PMax against the trade (sensitivities) |
| XM2 | X0, plus study 2's Heikin Ashi M2 tightening (C7) |
| XP | the script's own plan: SNP-M (PS); SMB-X1 and SMB-X3 (SMB) |
| S2 / SA / S0 / SP | a stop 2 × ATR(14) from the fill (the video's, 1R) / 2 × the script's own ATR / no stop / the plan's own stop level |

**Our combinations** (`PREREG.md` 6.10).

| # | Combination | Why |
|---|---|---|
| C1 | **Your MA200 against the video's EMA200:** E200 against F1 on every script; on ST, PPST and PMAX also the higher-chart versions (E200-4H against F2-4H, E200-1D against F2-1D) | your MA200 request; the video's EMA200; study 1's lesson that the MA200 helped BTC |
| C2 | **A higher-timeframe Supertrend (STH)** on every script's 1H and 4H rows | the video's "trade 4H"; study 1's finding that the 4H MA200 helped 1H rules on BTC |
| C3 | **Two trend lines** (claim 66): PMAX with PPST's direction, PPST with PMAX's, ST with PMAX's, PMAX with ST's, and the 4H STH rows, each against the same script with E200, ADX20 or D50. **The Hull filter HF200** on every script, against E200, another 200-bar average | two trend lines: a direct test of "they'll just agree" (claim 66). HF200: another 200-bar average beside the EMA200; it is not a trend line in the video's sense (a Supertrend-type line), so its rows are not in claim 66's set |
| C4 | **The video's filters cross-applied:** ADX20 and D50 on every script | he reports each filter on one or two scripts only |
| C5 | **Volume:** RMI-R, AT-R and VS-H against their volume versions; VOL on SMB's breakouts | does volume add anything, on gold's tick volume and BTC's Binance volume? |
| C6 | **Exits:** XT2, XT3, XBE and XTL on every script's 4H rows (claim 67); the AlphaTrend line as the trail of SMB's and PS's entries (XAT): a slow entry with a fast trail | his "no target, not before" against the alternatives |
| C7 | **Study 2's tools as partners:** the six with the dashboard (FS) and with the ribbon (FR); Supertrend and the six with the Heikin Ashi M2 tightening (XM2) | not clean: these partners were picked knowing earlier exam results, so their rows are never chosen |
| C8 | **Long only everywhere** (every LO row) | "longs carried all six"; the bots' experience on gold |
| C9 | **The video's recipe (K10):** one row per script, its video filter on 4H | "trade it as tested" |

The COMBO rows (59 per symbol): the four two-trend-line pairs on 4H, both sides and long only (8, eligible); every
script with HF200 on 4H (16, eligible; VST's two are information only); SMB and PS with the AlphaTrend trail (4,
eligible); the six with FS and with FR (24) and Supertrend and the six with XM2 (7), never eligible (C7). C1, C2 and C8
were motivated partly by earlier results that cover `e1`, so on `e1` BTC's rows with F1, F2-4H, F2-1D, E200-4H,
E200-1D or STH, and gold's long-only rows, carry "soft leak (idea)" (`PREREG.md` 6.10, 7.6 and 11, item 11).

**His advice, as claims** (`PREREG.md` 8.2). Claim 66: one filter from another family, never a second trend line; 67:
exit on the opposite signal, "not before": no target beats a target; 68: trade it on 4H, below 4H is worse. Claims
13-22 are about the six together: each beats Supertrend per trade, in his order; about 1.5 times its R per year; they
win less often but bigger; each passes his five checks; PF above 1.7 on the coins and 1.4-2.8 on gold; forex flat and
indexes losing, each for five of the six; longs carry them; 2025 flat or negative; they catch the same big moves;
about one trade in four wins, and ten losses in a row will happen. Their verdicts are in `CLAIMS.md`.

**How a combination is judged** (`PREREG.md` 7.12). Each comparison is a set of pairs: two rows of the same symbol and
chart that differ in one token only (a filter against no filter, E200 against F1, a control against its script, an
exit against X0, long only against both sides, PPST or PMAX against Supertrend). A pair is a win when the first row
makes strictly more net profit, and separately when it has a strictly higher P/DD, counted in `d` and in `v` apart.
The token "helps" when it wins more than half of its pairs on both scores in both halves; it "does not help" when it
wins at most half on both scores in both halves; otherwise it is "mixed". For C1, "helps" reads "the EMA does better
than the SMA", and the other two words stay as written (`PREREG.md` 7.12; `DEVIATIONS.md` entry 13). The words are in
sample; the same counts on `e1` and `e2` are information. No comparison feeds a selection. They are in `RESULTS.md`
and `SECONDARY.md`.

**Result** (in sample: the selection on `d`, `v` and `dv`; `RESULTS_TABLES.md` 13): COMBO has no champion; its best
rows, `XAUUSDm|4H|COMBO|ST|LS|HF200|X0|S2` (Supertrend with the Hull filter) and `BTCUSDm|4H|COMBO|SMB|LO|F0|XAT|S2`
(SMB, long only, with the AlphaTrend trail), are "not qualifying".

## How the test works

**The data** (`PREREG.md` 2). Exness ticks (bid and ask), the bots' own source, as stored on 28 Nov 2026. The 1H, 4H
and 1D bars are built on UTC boundaries, as in studies 1 and 2 (a UTC day with fewer than 360 one-minute bars joins the
next day), and every indicator reads the bid. Gold uses its tick volume. Exness's BTC tick volume is a near-constant
heartbeat (about one tick a second), so every BTC rule that reads volume (RMI, PS, VST, AT and VOL) uses Binance
BTCUSDT spot volume; the TICK rows run BTC on Exness tick volume, which is what a TradingView user on BTCUSDm sees.

**Fills and costs** (`PREREG.md` 4.1-4.3). Study 2's engine runs every row, unchanged. A decision at a bar's close fills
at the next one-minute open: a buy at the ask, a sell at the bid. Stops are checked on every one-minute bar; a gap
through a stop fills at the open, and every stop fill pays one extra spread; when one minute touches both the stop and
the target, the stop wins. One position at a time per row. Each window starts flat (a trend already running is not
entered), and a position still open at its end closes at its last price. Every row runs at ×1.0, ×1.5 (the house
stress) and ×2.0 (the video's fifth check) Exness spreads. The ×2.0 copy recomputes every fill, so its trades can
differ, unlike the video's stress run. There is no swap: the Standard account is swap-free (your decision;
`PREREG.md` 1.4, question 4), while the video's costs include financing. Results are per 0.01 lot: gold makes $1 per
$1 of price, BTC $0.01 per $1.

**R and R14** (`PREREG.md` 4.4). R is a trade's profit after costs divided by its initial risk: the stop distance, or
2 × ATR(14) for rows with no stop. R14 divides by 2 × ATR(14) at the decision bar for every row; for rows with the
video's stop it is the same as R. R14 is the unit wherever rows are compared in R: the exam's and the base rate's
relative leg (R14 per year), claim 67, the transfer table's matched-Supertrend column and the placebo, so that "beats
Supertrend" depends on the signal, not on the size of a row's stop. The ranking (P/DD over `dv`) and the pairs of
section 10 (wins in net profit and in P/DD) are in dollars, with R14 per year shown beside the pairs (`PREREG.md` 7.4
and 7.12).

**The windows** (`PREREG.md` 3.1; every end is exclusive).

| Window | Gold | BTC | Use | In or out of sample |
|---|---|---|---|---|
| `d` | 2021-01-01 to 2024-01-01 | the same | choosing (qualification rules 1 and 3); the video's older half | in |
| `v` | 2024-01-01 to 2026-11-13 | the same | choosing (rule 4); the video's newer half | in |
| `dv` | 2021-01-01 to 2026-11-13, one run | the same | choosing (rules 2, 5 and 6) and the ranking | in |
| `cw` (halves `cw-a`, `cw-b`) | 2021-01-01 to 2026-11-01 | the same, and the four claim markets | the claims: a replication on the video's own window, not an exam | in (the video's own data) |
| `e1` | 2018-11-13 to 2021-01-01 | the same | exam 1, required on both | out |
| `e2` | 2017-01-01 to 2018-11-13 | — | exam 2, required on gold | out |
| `e0` | 2016-04-01 to 2017-01-01 | 2018-04-01 to 2018-11-13 | exam 3, information-weighted; never scored by any study. Short (0.75 years on gold, 0.62 on BTC), so P/DD ≥ 0.5 is a much stricter bar there, and its warm-up is checked only by the weaker 7-day merge check (`PREREG.md` 3.5 Part 2 and 7.6; `RESULTS_TABLES.md` 12) | out |
| `fwd` | 2026-11-13 to the data end | the same | about two weeks so far; information | out |
| `fwd-1`, `fwd-2` | 2026-11-13 to 2027-02-13; to 2027-05-13 | the same | re-scores at the first store refresh after each date; information-weighted | out |

On the comparison page and in the accounts, for this study's rows: `5y` (2021-11-13 to 2026-11-13) and `1y`
(2025-11-13 to 2026-11-13) lie inside the selection years, so they are in sample; `new` is `e1`, out of sample; `8y`
(2018-11-13 to 2026-11-13) and `s4-full` (gold from 2017-01-01, BTC from 2018-11-13, to the data end) mix both
(`PREREG.md` 7.11; `backtest_results/compare/README.md`). Other studies' rows on the same page carry their own labels,
in its Sample column.

**Why the exam comes before the selection years** (`PREREG.md` 3.2). The video chose its six, and each one's filter,
on January 2021 to October 2026, with gold and BTC among its markets, so any window inside those years is in sample for
the video, whatever we do. Before 2021 no Supertrend-family rule had been run here under the video's protocol, and
those years lie outside the video's choice. They are not unseen by us: other studies scored other rules there, and the
classic Supertrend's 4H direction was scored there by FINAL10 and the ladder study (hence "not a clean test"). So the
exam has a second leg that compares each rule with Supertrend on the same window. The only fully clean test is the
forward data, which only time adds.

**The seal** (`PREREG.md` 3.3 and 3.6). Until this study's `FINALISTS.md` and round 2's
(`backtest_results/bot_filters_trend/FINALISTS.md`) both existed with matching sha256, the code refused to score any
window outside 2021-01-01 to 2026-11-13 and to load anything after 2026-11-13. Round 2 tests these same indicators as
entry filters on the bots' designs over the same sealed years, so the two studies were sealed together.

**Which rows can sit an exam** (`PREREG.md` 3.5 and 3.7). A row is examinable on a window only if every series it reads
has warmed up by then (enough bars from the data start and, for a series with memory, the same values from two
different starts: the data start, and 182 days and 7 days later, or only 7 days later on `e0`, a weaker check), its
matched Supertrend row is examinable there too, and the data rule keeps the window. That rule leaves out a calendar
quarter with fewer than half of its usual one-minute bars or a hole longer than 24 hours, and scores the window on the
rest; it kept every required window (`RESULTS_TABLES.md` 12). A row that cannot sit a required window can never be
chosen. That is why the rows with the daily EMA200 and most of SMB's and PS's 1D rows, among others, could not be
chosen (the counts are under "Deviations from the plan"), and BTC's 1H rows on VST's line could not be ranked
(sections 6 and 7; `PREREG.md` 3.5; `DEVIATIONS.md` entry 8).

**A row qualifies** (`PREREG.md` 7.3) when all six hold:
1. its net profit on `d` is above 0, at ×1.0 and at ×1.5 costs;
2. it has at least 30 trades on `dv` (15 on 1D), and at least half of that number in `d`;
3. its P/DD on `d` is at least 1.0, with at least half of `d`'s calendar quarters positive;
4. its net profit on `v` is above 0;
5. its net profit on `dv` without its five best trades is above 0 (the video's check 4);
6. its net profit on `dv` at ×2.0 costs is above 0 (the video's check 5).

**Champions and finalists** (`PREREG.md` 7.4 and 7.5). The ranking is P/DD over `dv` at ×1.0. Per symbol and family the
best selectable qualifier is the champion; a family with none answers "none". The finalists are the three best
champions per symbol, at most one per script, never VST. A row whose `dv` trades are identical to an earlier row's is a
duplicate: it is scored but not ranked (`DEVIATIONS.md` entry 5). Before the freeze, other agents re-executed every
would-be champion's trades with their own code and re-derived the selection, and found no difference
(`REDERIVATION.md`); look-ahead checks recomputed the champions on markets cut at each window's end.

**The exam** (`PREREG.md` 7.6). Each champion sits every window it is examinable on, at ×1.0, with two legs:
- **the absolute leg:** net profit above 0 and a P/DD of at least 0.5 (study 2's rule);
- **the relative leg:** R14 per year at least that of its matched Supertrend row (Supertrend under the video's
  protocol, with no filter, on the same symbol, chart and sides) on the same window.

The words: "passes" (both legs); "beats Supertrend, but loses" (the relative leg only); "makes money, but no better than
Supertrend" (the absolute leg only); "fails" (neither). A gold champion passes the exam with "passes" on `e1` and on
`e2`, a BTC champion with "passes" on `e1`. `e0` and the forward re-scores get the same words, but they never turn a
pass into a fail or the reverse. Labels beside the words change nothing, but must be read with them: "not a clean test"
(rows whose signal or filter was scored on `e1` before), "matched row not clean" (every other 4H row on `e1`: the
Supertrend row it is compared with was scored there before), "soft leak (idea)" (rows motivated partly by earlier
results there), "thin" (a pass on fewer trades than the qualification minimum, pro-rated to the window's length),
"short window" (`e0` and the forward windows) and "the weaker merge check (7 days)" (`e0`) (`DEVIATIONS.md` entry 10,
item 14).

**What an exam can show** (`PREREG.md` 7.7 and 7.8). In one exam window the uncertainty of the average R per trade (its
standard error) is as large as the edge itself: the exam can catch a gross failure, but it cannot rank the six, nor
tell 0.1R from 0.3R. With no edge at all a window still "passes" about one time in four, and both of gold's windows
about one time in twenty. The reverse holds too: with the video's own edge one window passes only about 38-52% of the
time, and gold's two windows together about 15-26%. So a single pass or fail is weak evidence. Every verdict is shown
beside buy-and-hold of 0.01 lot on the same window, and the same words are computed for every row (the base rate): the
real test of the selection is whether the qualifiers pass more often than the rows that did not qualify.
- **What it found** (out of sample; `RESULTS_TABLES.md` 15). It went against the selection on `e1` and for it on
  gold's `e2`. In `e1` none of the 8 gold and 6 BTC selectable qualifiers passed, against 22% of the 458 gold and 47%
  of the 460 BTC selectable rows that did not qualify. In gold's `e2` 75% of the qualifiers passed (6 of 8), against
  18%; over both of gold's windows, 0% against 2%. BTC's short `e0` (information-weighted) went the way of gold's
  `e2`: 2 of its 4 selectable qualifiers passed, against 14%.
- The champions passed gold's `e1` 0 times in 5, gold's `e2` 4 times in 5 (one of them thin) and BTC's `e1` 0 times in
  2, against 1.25, 1.25 and 0.5 expected with no edge at all.

**Beside the exam** (`PREREG.md` 4.7, 7.9-7.11 and 8).
- **The claims:** the video's 68 claims, graded per market on `cw`, the video's own window. Each of his pooled figures
  becomes, on gold and on BTC, a check of the same direction and of a similar size (a figure holds within ±25% of his,
  and is "consistent (within noise)" when only its 95% interval holds his). Each part of a claim gets "holds",
  "consistent (within noise)", "does not hold" or "cannot be tested here". A whole claim on a market then gets "holds"
  (every testable part holds), "holds or is consistent (within noise)" (every testable part holds or is consistent,
  and at least one is only consistent), "does not hold" (no testable part holds or is consistent) or "holds in part"
  (otherwise, with the parts listed) (`PREREG.md` 8.1; `CLAIMS.md`).
- **Luck checks** (in sample: the weekly profit and loss of `dv`). Hansen's SPA and White's Reality Check ask whether
  any row truly beats a benchmark (flat; for information, the matched Supertrend row) after allowing for the number of
  rows tried; a p-value of 0.05 or less would be convincing. The deflated Sharpe ratio is, roughly, the chance that a
  row's Sharpe ratio is real after allowing for the tries. Beside them, the count of every rule tried on these two
  markets across the studies, a lower bound. **The result** (`RESULTS_TABLES.md` 18): over every row, each duplicate
  counted once (651 on gold, 659 on BTC), the SPA p-value against flat is 0.278 on gold and 0.381 on BTC, so even in
  sample the best results cannot be told apart from luck. At least 6,973 rules, variants and designs have now been run
  on the two markets (3,695 on gold, 3,278 on BTC).
- **Transfer and placebo** (information-weighted): the champions, unchanged, on silver, four FX pairs and US30, in R;
  and 1,000 sets of random entries matched to each champion's trades.
- **Accounts:** a $2,000 start with the bots' unit rule (one unit, plus one for every full $2,500 of balance, at most
  10), equity marked at the worst price of each minute. They feed the study page and the comparison page.

## What the video says, which we did not test

- **Other markets.** Ethereum, Solana, BNB, XRP and the S&P 500 are not in our store, so his figures and episodes there
  cannot be tested (claims 35 and 65, and parts of 12, 18, 24, 30, 39, 40, 42, 44, 49, 52 and 53). FX and the NASDAQ
  appear only as information, on EURUSDm, GBPUSDm, USDJPYm and USTECm (`PREREG.md` 6.11 and 8.5).
- **Pooled checks.** "9 of 11 markets" and "10 of 11" need his 11 markets. His first and third checks (at least 200
  trades; profitable on most markets) pool markets, and are reported only for claim 16 (`PREREG.md` 7.3 and 8.5).
- **Financing.** His costs include it; ours are Exness spreads with no swap (`PREREG.md` 4.3).
- **His sizing,** "risk 1% a trade or less": our accounts use the bots' unit rule instead (`PREREG.md` 4.7).
- **His other material:** the 86,000 boosts, the 51 other indicators, the publication dates, his five private TradeIQ
  MAX indicators and his paid backtest sheet (`PREREG.md` 8.5).
- **Other settings.** He tested the defaults, and so did we: nothing is tuned (`PREREG.md` 5.6). The scripts' other
  options are not rows: PMAX's seven other averages and its normalised ATR, Supertrend's simple-average ATR, SMB's
  "Wicks" break mode, and PS's higher-timeframe filter, partial closes and session filter.
- **Display:** PPST's pivot marks and support and resistance circles, RMI's band and candle colours, PS's dashboard,
  SMB's statistics table and VST's cloud.
- **His picks by kind of trader** (PMAX or PPST for the Supertrend look, PS for the most profit a year, SMB for
  breakouts, RMI for momentum, VST for forex or the fewest trades) are advice, not claims. "Pick one, not all six" is
  tested only as claim 21, whether the six catch the same big moves.

Sources: `survey/transcript.md` 1.1, 4.11, 5 and 6; `survey/SURVEY.md` 1.3; `PREREG.md` sections cited.

## How the indicators were rebuilt (porting notes)

The full record is `porting/<key>.md`, one per script (keys `st`, `ppst`, `rmi`, `ps`, `pmax`, `smb`, `vst` and `at`).
In short:

- **Two independent ports.** For each script, two ports were written in Python from the script and its spec
  (`survey/spec_<script>.md`), without seeing each other's code (for AlphaTrend, port B read port A's docstring once,
  for the names and types of the outputs). Port A (`backtesting/research/tradeiq3_ind_<key>.py`) is the one the rules
  use; port B (`tests/tradeiq3_oracle_<key>.py`), a bar-by-bar transcription, checks it. Each writes the Pine built-ins
  it needs itself (the money flow index, the VWAP, MACD, the bars-since counters, the nearest-neighbours step,
  `ta.supertrend`); the helpers already verified in studies 1 and 2 are reused (`PREREG.md` 5.6).
- **Bit for bit.** The two agree on every output and every bar, with no tolerance: on gold's and BTC's 1H, 4H and 1D
  bars from each data start (gold 2016-01-03, BTC 2018-01-01) to 2026-11-13, with both BTC volume sources where volume
  is read, under the script's own readings and under every alternative reading the ports carry; on thousands of
  synthetic series; and on each spec's hand tests and traps. The reconciliation of record ran on the bars the study
  itself uses, with the 4H bars of the four claim markets for Supertrend and the six (`DEVIATIONS.md` entry 6).
- **Sharp and causal.** Misreadings planted one at a time must make the comparison fail, and removing later bars must
  change no earlier value.

| Script | Outputs compared | Mismatches found (fixed, unless the row says otherwise) | Planted misreadings caught |
|---|---|---|---|
| ST | 11 | 1: the sign of a zero when `max` or `min` meets +0.0 and −0.0 (it needs a price of exactly 0); at the record, one divergence left unfixed on purpose, because study 1's verified ATR is frozen: an infinite true range in the ATR the ports share, which needs two prices of opposite signs more than about 1.8e308 apart (no effect) | 30 in port B, 26 in port A |
| PPST | 15 | 1: a NaN from an overflow beyond about 1.8e308, in port B | 25 |
| RMI | 28 | 4, in alternative readings or a signed zero; then 1 at the record, in RMI-R's output | 29 |
| PS | 105 | 3, needing settings the study never uses (a 24-hour session not starting at midnight, a tick such as 0.3) or a zero price | 58 of 61 (the other 3 cannot change an output) |
| PMAX | 16 | 2: a signed zero; prices that overflow, now refused by both | 18 |
| SMB | 32 | 2, both in alternative readings | 20 |
| VST | 21 | 1: an overflow inside the averages, in port B | 20 (13 of them already on the real bars) |
| AT | 31 | 7 (5 in port B, 2 in port A), each needing an alternative reading, a price of 0 or beyond 1e307, or a bad input | 38 in port B, 21 in port A |

Sources: the bottom lines and sections 3 and 5 of each `porting/<key>.md`, and their sections "Reconciliation of
record (load3)". None of the mismatches changes a number of the study. All but one needed a reading no row uses (RMI,
SMB, AT), a setting or input the study never gives (PS's session and tick, AT's bad inputs) or prices its bars never
hold (exactly 0, or so large that the arithmetic overflows). The other, at RMI's reconciliation of record, was a
difference of definition in port B's output for RMI-R's line: it moved no event or state, and port A, which the rules
use, was already right (`porting/rmi.md` 9).

- **What it found for the plan.** Several registered rows trade exactly the signals of an earlier row on `dv`:
  ST-PINE (Supertrend), the PP-TIE rows, SNP-NY on 4H (gold only), SNP-AA on 4H and 1D, SNP-2020 on the selection
  windows, and AT-ALT. The duplicate rule, applied to every row, also found VST's VS-G on 1D (both sides and long
  only), whose trades equal VS-T's there. They are kept as duplicates, scored but not ranked, and counted once in the
  luck checks (`DEVIATIONS.md` entries 3 and 5; `CANDIDATES.md`, "Duplicates"): 21 rows on gold and 19 on BTC
  (`RESULTS_TABLES.md` 1). The ports also found BTC's three zero-volume runs on 1H (section 7) and SMB's slow 1D
  warm-up (section 6).
- **Pine details that decide numbers.** Three different Supertrend algorithms are in play (Kivanc's in ST, PPST's own,
  and `ta.supertrend`'s in VST), so no helper is shared between them (`survey/SURVEY.md` 2). Pivots are used only from
  their confirmation bar (PPST 2 bars, SMB 25). Precision Sniper's labels need its whole model trade, with its prices
  in whole ticks. SMB updates its level before testing the break. VST's distance ties go to the newer bar.
  AlphaTrend's ATR is a simple average, with no true range on its first bar, and its line starts at 0. Where Pine is
  silent on signed zeros, the ports of ST, RMI, PMAX and AT follow IEEE 754-2019's rule (section 5 of `porting/st.md`,
  `rmi.md`, `pmax.md` and `at.md`).
- **How close the data come.** On gold's and BTC's `dv` bars no close (or average) ever sits exactly on a level a
  script compares it with, and the nearest approach is far larger than any rounding error, so the order of
  floating-point operations cannot move a signal there (`porting/st.md` 4, `porting/ppst.md` 4, `porting/rmi.md` 6,
  `porting/ps.md` 4, `porting/pmax.md` 7, `porting/smb.md` 4, `porting/vst.md` 4, `porting/at.md` 8).
- **No Pine text in the repository.** A hygiene pass reworded 1,234 verbatim quotes of Pine source lines in the ports,
  their tests and the porting notes into plain words. No computation changed: apart from documentation, only 26
  error-message strings in 7 Python files were reworded (`DEVIATIONS.md` entry 1).
- **What the port work saw early.** The first drafts were made while the plan was being written. Their scratch runs
  printed indicator values and event counts over the whole span, the exam windows included, with SMB's statistics
  table and PS's "RE" and "already open" counts, which are outcome-adjacent (sections 4 and 6); no rule was run and
  no profit, loss or trade list was computed. The plan and `DEVIATIONS.md` entry 2 list what was printed, by kind
  (`PREREG.md` 11, item 9).
- **What may still differ from TradingView.** TradingView's 4H and 1D bars for a broker symbol may follow the broker's
  session, not UTC, so a signal can fall on another bar there, most likely on 4H and 1D. Our BTC volume is Binance's,
  not the feed's tick volume. The scripts start at our data start, not at a chart's first bar (on `dv` every script has
  forgotten its start; on the exam windows the merge checks decide). Live bars repaint until they close. Your Precision
  Sniper and VST files may not be the versions the presenter ran (PS's default evidence is not his spoken list; VST's
  file is a later revision). Where only a TradingView chart could settle a reading (pivot ties; the day a 24-hour
  session belongs to), the notes say so (`PREREG.md` 11, item 7; `porting/ppst.md` 7; `porting/ps.md` 5).

## Deviations from the plan that touch these notes

Every later reading of the plan is in `DEVIATIONS.md`. Those that change a port, a rule or what these notes report:
- **Precision Sniper's start date** is the data start, not the script's 2020-01-01: a deviation from the script,
  declared in the plan itself (`PREREG.md` 1.4, question 8, and 6.4).
- **Duplicate rows** (entry 5): a row whose `dv` trades equal an earlier row's is scored but never ranked, and counted
  once in the luck checks.
- **Two additions to the ports** (entry 6), made before any rule result: TradingView's `ta.supertrend` inside the ST
  port (for ST-PINE) and RMI-R's RSI-only line inside the RMI port, each written twice and reconciled. VS-H reads the
  VST port with an hl2 centre (entry 3, item 24).
- **The rules review** (entry 7) changed words, tests, guards and the first-valid-bar flags of some series, never a
  rule's trades: the row list (`grid.csv`) was byte-identical afterwards.
- **Examinability** (entry 8): 466 rows on each symbol could be chosen, against the 478 (gold) and 492 (BTC) the plan
  expected. 14 of SMB's 16 1D rows on each symbol (all but the two SMB-CH controls), 14 of PS's 18 1D rows on BTC
  (SNP-A and SNP-X stayed selectable) and 4 of RMI's 16 1D rows on BTC (E200 and RMI-R) had not warmed up for the
  required exam. The plan expected 2 of each, so these are 12 (SMB, on each symbol), 12 (PS) and 2 (RMI) rows more:
  gold's gap of 12 (478 − 466) is SMB's, and BTC's 26 (492 − 466) is 12 + 12 + 2. Gold's 16 PS 1D rows that cannot
  sit the exam are as the plan expected (`RESULTS_TABLES.md` 1; `qualification.csv`).
- **Two readings of the filters and the shim** (entry 4): D50's two other readings are near twins (item 52); BTC's
  Binance files are loaded with a later last day than the letter of 2.3, which changes no hour's volume (item 1).
- **The re-derivation** (entry 9) found no difference. Rule 3 counts all of `d`'s calendar quarters, as worded; counting
  only the quarters with a trade open would have let two gold PPST rows qualify and changed gold's PPST champion, but
  not the finalists.
- **The exam's code** (entries 11 and 12) was fixed twice, for the base rate's placebo rows, before any exam result was
  read; the first two attempts were set aside unread, and their champions' files were identical byte for byte.
- **C1's second word** (entry 13) is "does not help", as the plan writes it. It was set after `compare` had first run
  with another wording ("the EMA does not do better than the SMA") and those words had been read, gold's E200 against
  F1 included; the rerun changed only those 24 words, no pair, win or count.
- **Gold's `e2`** keeps both legs of the exam joined: no other rule was chosen before `run` (entry 10, item 13).

## Where to read more

- `RESULTS.md`: the answer, in plain words; `RESULTS_TABLES.md`: its tables.
- `EXAM.md` (the exam, with buy-and-hold and the base rate), `CLAIMS.md` (the 68 claims), `SECONDARY.md` (the
  comparisons, the luck checks, the transfer check and the placebo), `FINALISTS.md` (the frozen champions),
  `CANDIDATES.md` (every qualifier), `REDERIVATION.md` and `DATA.md`.
- `PREREG.md` (the frozen plan) and `DEVIATIONS.md` (every later reading).
- `survey/`: `transcript.md` (the video, chapter by chapter), `SURVEY.md`, `spec_<script>.md` (each script in words
  and formulas) and `infra.md`.
- `porting/<key>.md`: how each script was rebuilt and reconciled.
- The graphs: `img/equity_<symbol>_<window>.png`, `img/drawdown_...`, `img/risk_return_...` and `img/families_...`
  (for example `img/equity_XAUUSDm_8y.png`); the study page `index.html`, with every row's curve; and the comparison
  page in `backtest_results/compare/`, whose `README.md` defines its fields.
- Round 2, the same indicators as filters on the bots' designs: `backtest_results/bot_filters_trend/`.
- The earlier studies: `backtest_results/tradeiq_rsi/` (study 1), `backtest_results/tradeiq_2027/` (study 2),
  `backtest_results/bot_filters/` (study 3, round 1) and `backtest_results/final10/FINAL10.md` (the bots' designs).
- The code: the driver `backtesting/research/tradeiq3.py` and `backtesting/research/tradeiq3_*.py` (the shim, the
  filters, the ports, the rule modules and the post-freeze modules), with the tests `tests/test_tradeiq3_*.py` and the
  second ports `tests/tradeiq3_oracle_*.py`.
