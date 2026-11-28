# TradeIQ video 3 (the Supertrend family) on gold and BTC: the pre-registration

Written 28-29 Nov 2026 on `backtest_hedging`, before any rule of this study was run on our data for profit or loss.
The sha256 of this file is in `PREREG.md.sha256`. Every later change of a rule is a deviation, logged in
`DEVIATIONS.md` with its reason and written before the result it could affect exists. This is the fourth TradeIQ study
("study 4"). Studies 1 (`backtest_results/tradeiq_rsi/`), 2 (`backtest_results/tradeiq_2027/`) and 3
(`backtest_results/bot_filters/`) keep their own plans, results and code. Nothing of them is edited here.

A sister study is registered at the same time: the second round of entry filters on the bots' designs
(`backtest_results/bot_filters_trend/PREREG.md`, "round 2"). The two studies are sealed jointly (section 3.6).

**What was already looked at (disclosure; the full list is section 11).** A survey pass (`survey/`, committed in
dc69dcb) read the transcript and the nine scripts whole, wrote a porting specification for each
(`survey/spec_<script>.md`), mapped the code to reuse (`survey/infra.md`) and condensed everything into
`survey/SURVEY.md`. It listed the data store by month folder and `meta.json` only. It read the plans and results of
studies 1-3, FINAL10 and the earlier Supertrend reports. The survey ran nothing and loaded no bar.

While this plan was written, drafts of eight ports (ST, PPST, RMI, PS, PMAX, SMB, VST and AT, port A and port B each)
were made in the working tree, with their tests. Their scratch runs loaded gold's and BTC's M1 bars from the data start
to 2026-11-13 and printed indicator values and event counts over that whole span, the exam windows included. One of them
also printed SMB's own statistics table, which is outcome-adjacent. That work ended at about 02:55 IST on 29 Nov 2026,
before this plan was frozen; it was not stopped. Section 11, item 9, lists by kind, with no value, what it had printed
or written outside `dv` by about 02:20 IST, and says how what it wrote after that is logged. Drafts of the shim
(`tradeiq3_market.py`), the filters (`tradeiq3_filters.py`) and the shared rule module (`tradeiq3_rules_common.py`),
with their tests, were also begun before the freeze, from this plan's text as it then stood (11, item 6). No rule of
this study has a profit, a loss or a trade list.

## 1. Purpose and the owner's request

### 1.1 The request

On 28 Nov 2026 the owner sent the transcript of TradeIQ's third video ("Supertrend", 25:58) and nine Pine scripts. The
owner asked for the treatment study 2 had:
- test the scripts the way the video uses them, and add our own combinations;
- compare every result with studies 1-3, FINAL10, the bots' designs and buy-and-hold, on one page with equity curves
  and the main metrics;
- improve the bots' designs further (round 2);
- commit and push every step (the owner's rule of 28 Nov 2026).

Source folder: `/Users/sidharthsingh/Desktop/study/trend/`. It is read-only and is not copied into the repository,
which is public.

| File | What it is | Module key | Author; Pine version; licence | sha256 of the file |
|---|---|---|---|---|
| Supertrend Trading Analysis.rtf | the transcript | — | — | `5cff65b8dec6fb26728d22d39a3aba970ca05f5bb69ca1b8e16975f8fd3ba589` |
| Supertrend Indicator.rtf | Supertrend (10, 3), the baseline | `st` | no author line (the video says KivancOzbilgic); v4; none stated | `678895e889a86213267e62ed4a4282674a36cbeca5adadcf2f09c420728af938` |
| Pivot Point SuperTrend Indicator.rtf | the video's #6 | `ppst` | LonesomeTheBlue; v4; MPL 2.0 | `4ec2f84737bcfcafbd3a65a080e9ae3dbe27dc7371ed9e49e3e00a5044123646` |
| RMI Trend Sniper Indicator.rtf | #5 | `rmi` | TZack88; v5; MPL 2.0 | `6080b700bcf7f9c6234e96a88233d1c2c6c59df2468f465fbd3868970a06cc4d` |
| Precision Sniper Indicator.rtf | #4, version 2.3.0 | `ps` | WillyAlgoTrader; v6; none stated | `b20effbd5220044f77591bab54ea9ee1533517a57ed3c9c95c901e3c58ea2f55` |
| Profit Maximizer Strategy.rtf | #3 (an indicator, despite the name) | `pmax` | KivancOzbilgic; v4; MPL 2.0 | `34460a3e8b133f036fb42fe621aef90e0f840946124b418a9b9bff09ae2e3c13` |
| AlgoAlpha Smart Money Breakout Indicator.rtf | #2 | `smb` | AlgoAlpha; v6; MPL 2.0 | `84b4b47f2fa1076dbea6697ce44eacbe4aaee97bf1609f31b65a04d48d96d981` |
| Volume SuperTrend AI Indicator.rtf | #1 (a later revision of the 2023 script) | `vst` | Zeiierman; v6; CC BY-NC-SA 4.0 | `185e1ea6b7be429542c38bd07d15b467bcfc844e13cc38d29554df7a4c449e6c` |
| AlphaTrend Indicator.rtf | not in the video | `at` | KivancOzbilgic; v5; MPL 2.0 | `4f8dc0065b6dcdce6d5a6dccc18adb6e4bd42cc6b8d81ba6fc3c482e87b395de` |
| hull_suite.rtf | not in the video; **truncated** after the Hull average; not tested (6.9) | — | InSilico; v4; none stated | `c5c6c1b158bdf9ea5a624b0d76b58a9f4df77e311061e200267d550f5d1e177b` |

**The module keys** are `st`, `ppst`, `rmi`, `ps`, `pmax`, `smb`, `vst` and `at`, the keys the port drafts use. A key
names every file of its script:
- port A `backtesting/research/tradeiq3_ind_<key>.py` and port B `tests/tradeiq3_oracle_<key>.py`;
- the tests `tests/test_tradeiq3_ind_<key>_a.py` and `_b.py`, and the reconciliation `tests/test_tradeiq3_ind_<key>.py`;
- the porting notes `porting/<key>.md`;
- the rule module `backtesting/research/tradeiq3_rules_<key>.py`.

Two more rule modules belong to no script: `tradeiq3_rules_common.py` (`signal_exec`, the video's protocol for every
script) and `tradeiq3_rules_combo.py` (our own combinations). The driver's modules are the eight keys and `combo`. The
survey proposed other keys; they are not used. The keys enter the code identity (7.5) and the grid's per-module check
(6.12).

Abbreviations used below: ST (Supertrend), PPST, RMI, PS (Precision Sniper), PMAX, SMB, VST (Volume SuperTrend AI) and
AT (AlphaTrend). "The six" are PPST, RMI, PS, PMAX, SMB and VST. R is the risk of one trade (section 4.4). PF is the
profit factor.

### 1.2 The video in brief (`survey/transcript.md`, `survey/SURVEY.md` 1)

- **The video's test, the same for every script.** Default settings. A signal on a closed candle, entry at the next
  open, long and short. A stop 2 ATR from the entry, which is 1R, and no target. Out on the opposite signal or at the
  stop. Costs include financing; a stress run doubles them. 11 markets (five coins, three FX pairs, gold, the S&P 500,
  the NASDAQ), the 4H chart, January 2021 to October 2026.
- **The video's five checks.** At least 200 trades; profitable in the older and in the newer half; profitable on most
  markets; profitable without its five best trades; profitable with the costs doubled. Six of 51 indicators passed.
- **The video's numbers** (pooled over 11 markets, 4H):

| Script | R per trade vs ST | Trades | Win % | PF | R a year per market | Same at costs ×2 | The video's filter and its PF |
|---|---|---|---|---|---|---|---|
| ST (baseline) | 1× (about 0.1R) | 3,022 | about 30 | 1.17 | 5 | 2.3 | EMA200 → 1.33 |
| PPST | 2.2× | 1,935 | 27 | 1.34 | 7 | 4.9 | EMA200 → 1.47 in both halves |
| RMI | 2.5× | 1,822 | 26 | 1.37 | 7.5 | 5.3 | ADX > 20 → 1.43 |
| PS | 2.7× | 1,987 | 26 | 1.42 | 9 | 6.5 | EMA200 → 1.59 |
| PMAX | 3.4× | 1,369 | 26 | 1.49 | almost 8 | 5.9 | daily EMA50 → 1.63; long only |
| SMB | 4.4× | 965 | 20 | 1.58 | 7 | 5.3 | ADX > 20 → 1.65 |
| VST | 12.9× (7.5× without one trade) | 339 | 19 | 2.56 | about 7 | not given | EMA200 → 2.79 |

- **The video's recipe (K10).** One script plus one filter from another family (the EMA200, ADX, or the daily chart);
  never two trend lines ("they'll just agree"); the 4H chart; the next open; a 2 ATR stop; no target; out on the
  opposite signal.
- **The video's own fine print.** Per year the six make only about 1.5 times Supertrend's R. The "10×" is VST per
  trade only, and 42% of VST's profit is one Solana trade. The money came from longs on coins and gold in a rising
  market.

### 1.3 The questions

1. Traded the way the video tests them, do Supertrend and the six make money after Exness costs on XAUUSDm and BTCUSDm,
   and on which timeframes? Do they beat Supertrend on data the video did not use (before 2021)?
2. Do the video's filters (the EMA200, ADX above 20, the daily EMA50) help? Does the owner's MA200 (an SMA) do as well?
   Does "one filter, never two trend lines" hold? (The pairs, the wins and the words are fixed in 7.12; the claim is
   claim 66.)
3. Do AlphaTrend and our own combinations (6.10) do better than the scripts alone? (7.12.)
4. Do the video's 68 claims hold on our two markets (section 8)?
5. How do the answers compare with studies 1-3, buy-and-hold and the bots' designs? Should anything go to a bot? Live
   changes are the owner's decision, and a demo account comes first.

### 1.4 The owner's decisions (confirmed by the owner on 29 Nov 2026)

The survey put nine questions to the owner (`survey/SURVEY.md` 7.1). Nine short answers were pasted to the owner, who
confirmed them on 29 Nov 2026 at about 00:50 IST: "freeze the answers you pasted and contine" [sic]. At about 01:05
IST the owner added, on question 2: "hull suite is incomplete in tradingview only so ignore that indicator, continue
with your remaining other indicator study". These are the owner's decisions, not defaults, and this plan is built on
them. The table gives each one as this plan applies it.

| # | Question | The owner's decision | A later change takes effect only before |
|---|---|---|---|
| 1 | AlphaTrend | an eligible script, although it is not in the video, because its copy is complete (6.8) | `grid` |
| 2 | Hull Suite | not tested. The owner's copy stops right after the Hull average is computed, and the owner's second message drops the script (6.9). The Hull moving average serves only as our own filter HF200 (5.3, 6.10), computed by study 1's verified `tradeiq_ind.hma`; it does not use the Hull Suite script. The owner was told that HF200 stays | `grid`; for round 2's filter list, round 2's first Development run |
| 3 | Markets | gold and BTC are the eligible markets. EURUSDm, GBPUSDm, USDJPYm and USTECm give information rows for the claims (6.11). No new market is downloaded. The frozen champions also run on XAGUSDm, AUDUSDm, NZDUSDm, USDCADm, USDCHFm and US30m, as an information-weighted check that never changes a verdict (3.1, 7.10) | `grid` |
| 4 | Swap | none: the Standard account is swap-free, as in every earlier study | `run` |
| 5 | VST's licence (CC BY-NC-SA) | research and information only (7.2): its rows run and its best row sits the exam, but it is never a finalist and never proposed for a bot. One decision for both studies (round 2's VST filters too) | the earlier of this study's `grid` and round 2's first Development run of a variant: before any VST result exists in either study |
| 6 | The split | the reverse split of section 3: rules are picked on 2021-01-01 to 2026-11-13; they are examined on 2018-11-13 to 2021-01-01 (`e1`), on gold's 2017-01-01 to 2018-11-13 (`e2`) and on the two never-scored slices (`e0`); and they are re-scored on new data after 2027-02-13 and after 2027-05-13 | `grid` |
| 7 | Round 2's bases | the five designs, plus gold Top 2 + MSD-D1 and gold Top 2 + SLOPE100-D1 as stacked bases, information-weighted (judged on T0 and forward only; their T1 and T2 computed as information; round 2's PREREG 7.3) | round 2's first Development run |
| 8 | Precision Sniper's start date | moved from the script's 2020-01-01 to the data start for every PS row, a declared deviation from the script (6.4), so that PS can sit the earlier exams. The script's date is kept as a sensitivity row (SNP-2020) | `grid` |
| 9 | Precision Sniper's cost in time | built in the same wave as the other scripts, and started first, because it is the biggest port | the start of the ports |

- **A later change by the owner** is a deviation like any other. It is logged in `DEVIATIONS.md` before the stage it
  affects, and it takes effect only if the stage in the last column has not yet run. Each of these stages comes before
  the first result the decision could be chosen on. Question 5's comes before any VST row (this study) or VST filter
  (round 2) has a result, since the licence question needs none.
- **A change made after its stage has run** is logged in `DEVIATIONS.md` as "made after seeing results". It can only
  add disclosed information rows; it never changes what is selectable, a finalist or a candidate. For question 5 that
  means: VST rows stay out of this study's finalists and round 2's candidates, and a VST rule can be proposed for a
  bot only through a new pre-registration.
- **Question 10, not among the nine.** The plan's review added one more choice: the exam's two legs on gold's `e2`.
  This plan's rule is that both legs must hold (7.6). Gold's `e2` is known to be hard for trend rules, so its words are
  expected to be decided mainly by the absolute leg. The owner may pick another rule for `e2` before `run`, for
  example the relative leg plus net (×1.0) above the exposure-matched buy-and-hold. That is a later change, logged in
  `DEVIATIONS.md` before `run`. Otherwise the two legs stay joined.

## 2. Data

### 2.1 The store

Exness ticks (bid and ask, UTC ms) are the bots' own source. They come from the store as refreshed on 28 Nov 2026.
No new market is downloaded (1.4, question 3).

| Symbol | Role | First data | Data end now (exclusive) | Contract (per lot); digits |
|---|---|---|---|---|
| XAUUSDm | eligible | 2016-01-03 23:00 UTC (store month 2016-01) | 2026-11-26 00:00 | the engine's config |
| BTCUSDm | eligible | 2018-01-01 00:00 | 2026-11-27 00:00 | the engine's config |
| EURUSDm, GBPUSDm | claims (information) | 2017-11-01 | 2026-11-16 00:00 (their stores' last ticks) | 100,000; 5 |
| USDJPYm | claims (information) | 2017-11-01 | its store's last tick (2026-11-15), pinned in `DATA.md` | 100,000; 3 (JPY) |
| USTECm | claims (information) | 2020-06-01 | 2026-11-13 21:55 | 1; 2 |
| XAGUSDm | transfer (information-weighted, after both freezes) | 2017-11-01 | its store's last tick | 5,000; 3 |
| AUDUSDm, NZDUSDm | transfer | 2017-11-01 | the same | 100,000; 5 |
| USDCADm, USDCHFm | transfer | 2017-11-01 | the same | 100,000; 5 (CAD, CHF) |
| US30m | transfer | 2020-06-01 | 2026-11-13 21:54 | 1; 2 |

- The contracts outside gold and BTC are the ones the repository already uses (`multisymbol` and `balke.INDEX_SPECS`;
  `survey/infra.md` F8). JPY-, CAD- and CHF-quoted results are in their quote currency. R and PF need no conversion,
  and every verdict on those markets is in R (sections 7.10 and 8).
- The code pins each data end as a constant, as study 2 did. The forward re-scores (3.1) move them by a logged entry
  of `DEVIATIONS.md`, written before the re-score runs.
- Before both freezes nothing at or after 2026-11-13 00:00 UTC is loaded (3.3). The data ends above matter only after
  them.

### 2.2 Bars and prices

- **1H, 4H and 1D bars** are built exactly as studies 1 and 2 built them (`tradeiq_market.TMarket.tbars`): UTC
  boundaries; a UTC day with fewer than 360 M1 bars is merged into the next day. No other timeframe is used, except the
  weekly row that study 2's dashboard port builds for itself (FS, 5.3).
- **Price.** The bid OHLC is every indicator's source (TradingView's CFD charts show the bid). The spread is
  tick-weighted, as in study 1.
- **Tick volume** is the sum of the M1 tick counts.

### 2.3 Volume

- **Gold:** tick volume.
- **BTC:** Binance BTCUSDT spot volume for every rule that reads volume (RMI, PS, VST, AT and the VOL filter). Study
  1's 1h klines serve 1H, 4H and 1D (`tradeiq_market.binance_volume`). An hour without a kline has volume 0 (study 1's
  DEVIATIONS 5). The reason is study 2's: Exness BTC tick volume is a heartbeat of about one tick a second (coefficient
  of variation 0.06).
- **BTC on Exness tick volume** is a sensitivity row in every script that reads volume (reading 8; it is what a
  TradingView user on BTCUSDm sees).
- **The claim and transfer markets** use their own tick volume. A BTC champion that reads Binance volume reads tick
  volume on a transfer market.
- **Zero volume.** Our hours without a kline (Binance outages) have volume 0. Some series read a window of zero volume
  as missing: VST's centre, the MFI of RMI and AT, PS's volume mean and daily VWAP, and VOL's mean. Part 3 of the
  warm-up rule (3.5)
  decides where that matters. The longest outage, 2018-02-08 00:25 to 2018-02-09 09:55 UTC (study 2's `DATA.md`), gives
  BTC about 32 consecutive 1H bars of volume 0, seven weeks before `e0`. Two shorter ones give ten consecutive 1H bars
  each: 2018-06-26 02:00-11:00 UTC, inside `e0`, and 2019-05-15 03:00-12:00 UTC, inside `e1`. VST's draft found them,
  and the kline files' open times confirm them (11, items 6 and 9). The other 24 runs of hours without a kline, to
  2026-11-13, are shorter than ten hours, and only the February 2018 run holds a 00:00 UTC hour.
- **The klines past 2026-11-26.** The klines on disk end on 2026-11-26. Study 1's `binance_volume` calls `load_binance`
  without a `last_day`, so it lists files only up to `BINANCE_LAST_DAY` (2026-11-26). Every later hour would then get
  volume 0, the outage convention, instead of an error. So:
  - the shim loads the klines itself, with `tradeiq_market.load_binance(end, start, last_day=<the day of the market's
    last M1 bar>)`, and sets them on the market before any volume is read (4.1). It raises when the file of any day of
    the market's span is missing, because a missing file is not an outage;
  - before each forward re-score, fresh klines are fetched with study 1's `fetch_binance(last_day=...)`, and study 2's
    check is repeated on the whole span (`backtest_results/tradeiq_2027/DATA.md`: bar times, gaps, a correlation of
    closes above 0.999, lag 0 the best for returns). The check also fails if any Exness hour after 2026-11-13 lacks a
    kline. If it fails, the BTC rows that read volume are not re-scored, and that is logged;
  - a test on a synthetic kline folder shows that hours after 2026-11-26 get their klines' volume and that a missing
    file raises. At `fwd-1`, before any BTC volume row is re-scored, the same is shown on the real files: BTC's volume
    after 2026-11-26 is not zero.

### 2.4 `DATA.md`, before any result

`DATA.md` holds spans, counts and checks only. No rule is run for it. It is written in two parts, because the merge
checks need the reconciled ports.

**Part 1, with the shim's loader and the store's metadata, before the ports are reconciled** (9.2, step 3):
- The spans of gold, BTC and the four claim markets (first and last tick, months, M1 bars). The M1 bars are counted
  to 2026-11-13. The last tick time comes from the store's metadata (`store.data_span`); no other field of a month that
  reaches past 2026-11-13 (its bid range, its spreads) is printed before both freezes (study 2's DEVIATIONS 13). The
  transfer markets get only their first and last store month, from the folder names, because no transfer market is
  loaded before both freezes (3.3).
- The data rule's inputs and decisions (3.7), per symbol and per calendar quarter of every exam window: the M1 bars
  against the expected M1 bars, every hole longer than an hour with its dates, the longest hole, and which quarters are
  deficient. The same counts for `tr` and for the forward re-scores are made when their data may be loaded: for `tr`
  after both freezes and before the transfer check, for `fwd-1` and `fwd-2` at each re-score, before it runs. Gold's
  2016 holes are known (study 2's `DATA.md`: 22-27 January, 25 March to 1 April 06:52 UTC, 27-29 June). BTC's 2018
  quality is not (holes, months, median spread). These are counts, never a rule's P/L.
- Every run of 10 or more zero-volume bars, per symbol, timeframe and volume source, with its dates (3.5, Part 3).
- The flagged bars of 3.7 (bad prints) of gold, BTC and the claim markets, with their dates. They are kept as stored.
  The transfer markets' are listed after both freezes, before the transfer check.
- Per symbol and timeframe, the number of closed bars from the data start to the start of each exam window, and to the
  start of each run the data rule leaves. These are the formula's inputs (3.5, Part 1).
- USDJPYm's span and contract.
- The Binance 1h kline check of study 1, over 2018-01-01 to 2026-11-13.
- The median spread as a share of 2 × ATR(14), on 4H, on `d`, `v` and `dv`. This is a cost diagnostic of the bars;
  no rule is involved. On `e0`, `e1` and `e2` it is printed only after both freezes, with the exam, because it is the
  R-cost of the sealed windows.

**Part 2, after the ports are reconciled and before `grid`** (9.2, step 6):
- Each series' first valid bar F on the real bars, and its W (3.5, Part 1).
- The merge checks (3.5, Part 2), with both offsets where both fit, and the zero-volume merge checks (Part 3): pass or
  fail and the merge bars, never a value.
- The examinability of every series, and so of every row, per window, with the counts of 6.12 they give. A difference
  from 6.12 is logged in `DEVIATIONS.md` before `grid`.

## 3. Windows and the guard

### 3.1 The windows

All times are 00:00 UTC. Every end is exclusive. Each window is scored as one continuous run that starts flat, unless
the data rule (3.7) leaves out a deficient quarter of it.

| Window | Gold | BTC | Role |
|---|---|---|---|
| `d` | 2021-01-01 → 2024-01-01 | the same | selection: qualification rules 1 and 3 (7.3); the video's older half |
| `v` | 2024-01-01 → 2026-11-13 | the same | selection: qualification rule 4; the video's newer half |
| `dv` | 2021-01-01 → 2026-11-13, one run | the same | qualification rules 2, 5 and 6; the ranking (7.4) |
| `cw` | 2021-01-01 → 2026-11-01, one run | the same, and the four claim markets | the claims: the video's window (8.1) |
| `cw-a`, `cw-b` | 2021-01-01 → 2024-01-01; 2024-01-01 → 2026-11-01 | the same | the claims' halves |
| `e1` | 2018-11-13 → 2021-01-01 | the same | exam 1: required for both symbols |
| `e2` | 2017-01-01 → 2018-11-13 | — | exam 2: required for gold |
| `e0` | 2016-04-01 → 2017-01-01 | 2018-04-01 → 2018-11-13 | exam 3: information-weighted; never scored by anyone |
| `fwd` | 2026-11-13 → the data end | the same | information |
| `fwd-1` | 2026-11-13 → 2027-02-13 | the same | forward re-score 1, information-weighted |
| `fwd-2` | 2026-11-13 → 2027-05-13 | the same | forward re-score 2, information-weighted |
| `full` | 2017-01-01 → the data end | 2018-11-13 → the data end | accounts |
| `8y` | 2018-11-13 → 2026-11-13 | the same | the comparison page (accounts) |
| `5y` | 2021-11-13 → 2026-11-13 | the same | the comparison page (accounts) |
| `new` | 2018-11-13 → 2021-01-01 (= `e1`) | the same | the comparison page (accounts) |
| `1y` | 2025-11-13 → 2026-11-13 | the same | the comparison page (accounts) |
| `tr` | 2021-01-01 → 2026-11-13 on each transfer market | — | the transfer check (7.10) |

- **The halves.** `d` ends on 2024-01-01; the video splits at about mid-December 2023 (reading 9). `cw-a` has the span
  of `d`; it is kept under its own name for the claims.
- **Gold's `e0`.** The archive's March 2016 hole runs from 2016-03-25 00:00 to 2016-04-01 06:52 UTC, so `e0`'s first
  M1 bar is at 2016-04-01 06:52. Its first candidates are decided on the first bars after a week-long gap that every
  indicator absorbs; the warm-up rule counts bars, not days (3.5).
- **The forward re-scores.** `fwd-1` and `fwd-2` have fixed ends, set now. Each is scored at the first store refresh
  whose data end is at or after its end. Until then `fwd` is information only.
- **`full`** starts at the first required exam (gold `e2`, BTC `e1`). `e0` is left out of it because its warm-up does
  not fit most rows (3.5); `e0` has accounts of its own for the rows it can examine.
- **Two words used throughout.**
  - **Information-weighted** (`e0`, `fwd-1`, `fwd-2`, the transfer check, the placebo): the window or check gets the
    verdict words, reported beside the required ones, but it never turns a pass into a fail or the reverse.
  - **Information** (`fwd` before its re-scores, the claims on `e1`, the claim markets, every "as information" figure):
    figures, and words where they are given, that bear on no selection and no verdict.
  - The forward windows bear on the demo recommendation all the same (7.6).

### 3.2 Why the reverse split

- The video chose its six, and each script's filter, on 2021-01 to 2026-10, on 11 markets with gold and BTC among them.
  Every window inside that span is in-sample for the video, whatever this study does.
- Before 2021 no Supertrend-family rule has been run under the video's protocol in this repository, and that span lies
  outside the video's selection. So the selection is placed on the video's span, split at its halves, and the exams
  before it.
- **The split was chosen because of the video's sample.** It was not chosen because of what is known about how trend
  rules did before 2021. Section 11 discloses what is known.
- The pre-2021 windows are not unseen by us. Other rules were scored there (studies 1-3, FINAL10, the ladder), the
  market path is known, and the classic Supertrend's H4 direction was scored there as FINAL10 hybrids and as the
  ladder's gate (11, item 1). The exam therefore has a relative leg (7.6) beside the absolute one.
- **What the relative leg does, and what it does not.** Both legs must hold (7.6). So the relative leg stops a
  trending window from passing everything: a rule must also beat Supertrend there. It does not stop a ranging window
  from failing everything, because a rule that loses there fails the absolute leg whatever its merit against
  Supertrend. Gold's `e2` is known to be hard for trend rules (study 2's Early window: 13% of its gold rows passed), so
  gold's `e2` is expected to be decided mainly by the absolute leg. The owner may choose another rule for it before
  `run` (1.4, question 10). Otherwise the two legs stay joined, as written here.
- The only fully clean test is the forward window. Its re-scores are fixed now. It is information-weighted, so it
  cannot change the exam's verdict, but it bears on the demo recommendation (7.6).

### 3.3 The guard

A new guard lives in `backtesting/research/tradeiq3_market.py`. The guards of studies 2 and 3 are open now that they
are frozen (`survey/infra.md` F2), so they protect nothing here.

**Before both freezes** (this study's `FINALISTS.md` and round 2's `backtest_results/bot_filters_trend/FINALISTS.md`
both exist, each with a `.sha256` that matches):
- nothing is scored on a window that is not inside [2021-01-01, 2026-11-13). "Scored" means any profit, loss, trade
  list or score of a rule, and any account or buy-and-hold figure;
- nothing at or after 2026-11-13 00:00 UTC is loaded (M1 bars, ticks or Binance klines);
- no transfer market is loaded.

**Always**, frozen or not:
- nothing is scored before the symbol's hard floor:
  - gold 2016-04-01 00:00. That instant lies inside the archive's March 2016 hole, which ends 2016-04-01 06:52 UTC, so
    gold's first scorable M1 bar is at 06:52 (3.1);
  - BTC 2018-04-01;
  - EURUSDm, GBPUSDm, USDJPYm and the five transfer markets that start in 2017-11 (XAGUSDm, AUDUSDm, NZDUSDm, USDCADm,
    USDCHFm): 2018-02-01;
  - USTECm and US30m: 2020-09-01;
- indicators may read every loaded bar from the data start.

**What the code enforces, and what the order of work adds.**
- The code enforces the span. Before both freezes it lets any window inside [2021-01-01, 2026-11-13) be scored and
  refuses every other.
- The order of work (9.2) adds that before both freezes only `run`'s six windows are scored: `d`, `v`, `dv`, `cw`,
  `cw-a` and `cw-b` (3.4). `5y` and `1y` lie inside the span too, but their accounts are computed after the exam, with
  the other accounts (7.11).
- `run` always loads its markets to 2026-11-13, even after both freezes, so the selection's inputs are the same
  whenever it runs (study 2's D11).
- `run` and `select` both refuse once this study's `FINALISTS.md` exists, so neither the selection's inputs nor the
  selection can change after the freeze.

**No way around the guard.** The loaders and scorers of studies 1 and 2 stay importable, and their guards are open.
Study 2's admit gold from 2017-01-01 and BTC from 2019-01-01; study 1's have no score floor at all; and their loaders,
called with no end, return data to 2026-11-26/27. So:
- "Study 4's code" is every `tradeiq3_*.py` module, the driver `tradeiq3.py`, the rule modules, the claim extras, the
  placebo and the study's tests. Apart from the shim, it never calls a loader or a scorer of `tradeiq_market`,
  `tradeiq2_market`, `external` or `store` directly: `load`, `load_market`, `store.load_m1`, `load_binance`,
  `binance_volume`, `run`, `run_exec`, `run_variant`, `Context.run`, `metrics`, `scores`, `account_curve`,
  `unit_curve`, `buy_and_hold`, `external.run_path`, `external.account`. Every load and every trade or P/L goes
  through the shim's guarded functions (4.1);
- only the shim calls these and the unguarded internals, from an allow-list written in its docstring (4.1);
- no study 4 code assigns to a module attribute of studies 1-3 or of `external` (for example
  `tradeiq2_market.SCORE_FROM_S`, `DATA_START`, `DATA_END`, or `tradeiq_market.BINANCE_LAST_DAY`). That would edit their
  guards in-process;
- a static test scans every study 4 module and test (Python's `ast`) for such imports, calls and assignments, against
  the shim's allow-list. The one exception is the shim's equivalence test (4.1), which calls study 2's scorers on
  windows inside [2021-01-01, 2024-01-01) only;
- the port tests drafted before the shim existed load their bars with study 2's `load(symbol, end="2026-11-13")`. They
  switch to `load3` before the reconciliation of record.

**And:**
- Every violation raises an error.
- Tests show that each sealed window and each load past 2026-11-13 is refused while either `FINALISTS.md` is missing
  or does not match, and that both open once both match. They drive every guarded entry point of 4.1, each claim extra
  and the placebo with `e0`, `e1`, `e2` and the forward window.
- **Abandonment.** If one of the two studies is abandoned:
  - its reason is logged in its `DEVIATIONS.md` before any sealed result exists;
  - its folder gets `ABANDONED.md`, which names that `DEVIATIONS.md` entry, and `ABANDONED.md.sha256`, as for
    `FINALISTS.md`;
  - the other study's guard then needs only its own freeze. It checks that the hash matches and that the named entry
    exists;
  - abandonment is final once the other study's exam has run, because that exam scores the abandoned study's sealed
    windows with Supertrend-family rules. The abandoned study is then never resumed. Any later study of its question
    counts as new, and its exam windows are "not clean". Before that exam, the study may be resumed only by a logged
    entry that removes `ABANDONED.md`; the joint rule then applies again.

### 3.4 What may be read before the freeze

| What | Before both freezes | After |
|---|---|---|
| M1 bars and Binance klines of gold, BTC and the four claim markets | loaded from the data start to 2026-11-13 00:00 UTC | to the data end |
| The transfer markets | not loaded | loaded |
| Indicator values | on every loaded bar | — |
| The ports' reconciliation (port A against port B, equality of values only) | on every loaded bar | — |
| Event counts printed in `porting/<key>.md` | from `dv` only, from this plan's freeze on. The port work of 11, item 9, which ended at about 02:55 IST, before this plan's freeze, is the exception: what it printed by about 02:20 IST, and how what it wrote after that is logged, are in that item | — |
| The warm-up rule's bar counts and merge checks, the zero-volume runs, and the data rule's counts and flagged bars (3.5, 3.7, `DATA.md`) | computed; only counts, dates, pass or fail and merge bars are printed, never a value. They read the sealed windows' bars and events (disclosed in 11, item 10) | — |
| The spread diagnostic (2.4) | `d`, `v` and `dv` only | every window |
| Any profit, loss or score of a rule | only `d`, `v`, `dv`, `cw`, `cw-a`, `cw-b` (inside [2021-01-01, 2026-11-13)) | every window from the hard floor on |
| What may be printed about bars outside `dv` | from this plan's freeze until both freezes (the port work of 11, item 9, ended before it): by `DATA.md`, its counts, spans and checks (2.4); by round 2's `BUILD.md`, its data checks, bar counts and merge checks (round 2's PREREG 4.2 and 4.4); by a test, or by the VST rule module's zero-volume assertion (6.7), only whether it passed; by anyone else, nothing | no limit |
| The claim verdicts (section 8) | not computed. The runs they read (`cw` and its halves) are made by `run`, inside `dv`; the verdicts are computed with the exam, as in study 2 | computed |

### 3.5 The warm-up rule

The exams before 2021 start one to three years after the data start, and `e0` only weeks after it, so for some
indicators the history before an exam is short. A series is examinable on a window when it passes the three parts of
this rule there, applied at the start of the window's first run (3.7). A row (or a round 2 filter) is **examinable**
on a window only if:
- every series it reads is examinable there;
- its matched Supertrend row (7.6) is examinable there;
- the data rule (3.7) keeps the window.

The rule depends on bar counts, data counts and the merge checks only, never on a result. **It replaces the specs'
advice of at least 500 bars of warm-up** (`survey/spec_st.md`, `spec_ppst.md`, `spec_vstai.md`; `SURVEY.md` 2). Where
a spec and this plan differ, this plan governs.

**Part 1, the formula.** For each series, W is the number of closed bars of its timeframe that must exist from the
symbol's data start up to the window's start. W is the larger of:
- F, the bar (counted from 0) on which the series first has a valid value, as the porting specification gives it;
- for every exponential or Wilder average inside it, the bar on which that average first exists plus the bars its
  starting value needs to fall below 1% of its weight: ceil(ln 0.01 / ln(1 − α)), with α = 2 / (n + 1) for an EMA and
  α = 1 / n for a Wilder average.

Finite windows (SMA, WMA, pivots, highest and lowest) are exact once full, so they add nothing beyond F.

**Part 2, the merge check**, for a series with path memory (a ratchet, a pivot-fed centre, a line that keeps its last
level, or a state that persists between events). It is computed on the same bars from two starts:
- run A from the symbol's data start;
- run B from the first bar of that timeframe that opens at or after the data start plus an offset. The offset is 182
  calendar days (study 2's convergence check) wherever that bar opens before the window's start, and 7 days otherwise.
  - Where 182 days fits, both offsets are run and both must pass: gold's `e1` and `e2`, BTC's `e1`, the claim markets'
    `e1`, `tr`, and round 2's T1 and T2.
  - Only 7 days fits `e0` and round 2's T0: gold's data start plus 182 days is 2016-07-03, BTC's 2018-07-02. Their merge
    check is the weaker one, and that is said wherever `e0` or T0 is reported.

The series passes on a window when A and B agree on every bar whose close lies in the window's runs. They are compared
on every discrete value a rule reads:
- the buy and sell events, the side or state (+1, −1, 0) and the allow flags;
- the discrete exit flags: XAX's close across the AlphaTrend line, XCOL's colour state, XPX's crossings, XM2's
  tightening bars, and SNP-M's TP1 and TP2 triggers.

Line levels built only from finite windows are compared for equality too, because they agree bit for bit once merged:
AlphaTrend's line (its ATR is an SMA; XTL, XAT and XAX read it) and SMB's levels (SMB-X1 and SMB-X3 read them). Levels
that carry a Wilder or exponential average (ST's, PPST's and PMAX's lines, PS's plan levels) never agree bit for bit
between two starts. Part 1 covers them, and they are not compared. `DATA.md` prints, per symbol, timeframe, series,
window and offset, pass or fail and the merge bar (the first bar from which A and B agree for good). It prints no value.

**Part 3, zero volume.** It concerns every series that reads volume: VST and the VS rows that read volume, the MFI of
RMI and AT, PS's volume factors and VWAP, and VOL. Only BTC's Binance volume has bars of volume 0 (2.3).
- A **zero-volume run** is a run of consecutive bars of volume 0 at least as long as the shortest volume window the
  series reads: 10 bars for VST's centre, 14 for the MFI, 20 for PS's volume mean and VOL's. PS's daily VWAP restarts
  on each day's first bar, so for it a run of any length counts when it holds a day's first bar (the VWAP is then
  0 / 0, na, until the day's first bar with volume, and PS's gate is not ready). Such a run makes the series na, or
  changes its state, for a while. VST's line can turn na, and its S series is then blanked for the next 100 bars
  (`spec_vstai.md`, trap 6). The MFI is na while 14 bars hold no volume; RMI reads that as no event, and AT as down
  mode.
- The **span** of a series on a window runs from W bars before the start of the window's first run to the end of its
  last run. Bars after a window cannot change its values, so a run after the window does not count there. The rule
  module's assertion (6.7) covers the spans of every window the row is scored on, which together reach the last loaded
  bar.
- A zero-volume run with any bar inside a window's span makes the series "not examinable (data)" on that window, and
  only there. If that window is `d`, `v` or `dv`, the rows that read the series are not ranked, and that is logged
  before `run`. None is expected there: no run of 10 or more zero-volume 1H bars is known after 2019-05-15, and no run
  that holds a day's first bar after February 2018 (2.3).
- A zero-volume run that ends before the span is a warm-up event. The series must then give the same values on the
  window whether computed from the data start or from the first bar after the run's last bar. This is a merge check
  (Part 2's comparison, levels included where they are exact) whose run B starts after the run.
- Expected (2.3): BTC's 1H Binance volume holds three such runs, all from Binance outages.
  - About 32 hours from 2018-02-08. It ends before every span (BTC's `e0` starts its VST span on 1H at about
    2018-03-27), so it is a warm-up event for BTC's 1H VST, RMI, AT, PS and VOL series, settled by the merge check that
    starts after it. It also holds 2018-02-09's first 1H and 4H bars, so it is a warm-up event for PS's 4H VWAP too.
  - Ten hours each on 2018-06-26 (inside `e0`) and on 2019-05-15 (inside `e1`). Ten bars are shorter than the MFI's 14
    and the volume means' 20, and neither run holds a day's first bar, so they concern VST's centre only: BTC's 1H VST
    series on Binance volume are expected to be not examinable (data) on `e0` and `e1`, and with them every BTC 1H row
    that reads VST's line (6.12).
  - The 4H and 1D bars hold no other zero-volume run: the outage of 32 hours zeroes seven consecutive 4H bars, and the
    ten-hour ones at most two.

| Series a row or filter reads | W (bars of its timeframe) | How W arises | Merge check |
|---|---|---|---|
| ATR(14): the S2 stop, the R of S0 rows, and every row's R14 (4.4, 7.6) | 76 | Wilder from bar 13, plus 63 | no |
| ST (10, 3): events, direction, bands; also STH, AG-ST, ST-PINE | 53 | ATR(10) from bar 9, plus 44 | yes |
| PPST: events, trend, bands; also AG-PPST | 53 | ATR(10) from bar 9, plus 44 (the centre's memory is left to the merge check) | yes |
| PMAX: events, direction, bands; also AG-PMAX | 53 | ATR(10) from bar 9, plus 44 (EMA(10): 23) | yes |
| RMI: events, state; RMI-R | 77 | RSI(14) from bar 14, plus 63 (EMA(5): 12) | yes |
| PS labels on 1H (Default preset) | 165 | the script's own warm-up (55 × 3); every average fits inside it (EMA(55): 127; ADX: 90) | yes |
| PS labels on 4H and 1D (Swing preset) | 267 | the script's own warm-up (89 × 3); EMA(89): 205; ATR(20): 109; RSI(21): 116 | yes |
| SNP-X on 1H; on 4H and 1D | 49; 79 | EMA(21); EMA(34) from bar 0 | no |
| SMB: events, state, levels | 50 | the first confirmable swing (pivots 25 / 25) | yes |
| SMB-CH | 51 | the previous bar's 50-bar channel | no |
| VST and every VS row | 117 | the spec's first bar free of warm-up artefacts; ATR(10): 53 | yes |
| AT: labels, line (AT-C: 18) | 17 | ATR = SMA(14) of TR from bar 14; labels need AT three bars back | yes |
| AT-R | 77 | RSI(14) from bar 14, plus 63 | yes |
| HMA(200): HF200 | 212 | WMA(200) from bar 199, then WMA(14) | no |
| EMA(200): E200, E200-4H, E200-1D | 461 | from bar 0 (first-value seed), plus 461 | no |
| SMA(200): F1, F2-4H, F2-1D | 199 | the window | no |
| ADX(14, 14): ADX20, ADX20GE | 90 | ADX from bar 27, plus 63 | no |
| EMA(50) of 1D: D50, D50B (round 2's DE50) | 116 | from bar 0, plus 116 | no |
| the slope of that EMA(50): D50C | 117 | one bar more | no |
| RSI(14): O50 | 77 | from bar 14, plus 63 | no |
| SMA(20) of volume: VOL | 20 | the window | no |
| study 2's ribbon: FR | 76 | its ATR(14); ALMA(34) and stdev(34) from bar 33 | yes |
| study 2's dashboard: FS | F | the first bar at which every dashboard row its label reads has a value: on gold the weekly row, first ready on 2017-01-21 (study 2's MSD-P4); on BTC `DATA.md` prints it. So FS is not examinable on gold's `e0`, nor on gold's `e2`, which starts three weeks before that bar | yes |
| study 2's Heikin Ashi: XM2 | 7 | the Heikin Ashi open's memory (α = 1/2). The STRONG and INDECISION classes read only the candle's own range, body and wicks, no average; the streak state is left to the merge check | yes |

The bars available at each exam window's start, as expected (`DATA.md` prints the exact counts, and the rule applies to
those, not to this table):

| Window start | Gold 1H | Gold 4H | Gold 1D | BTC 1H | BTC 4H | BTC 1D |
|---|---|---|---|---|---|---|
| `e0` (gold 2016-04-01; BTC 2018-04-01) | about 1,280 | about 340 | about 55 | about 2,160 | about 540 | about 90 |
| `e2` (gold 2017-01-01) | about 5,700 | about 1,450 | about 246 | — | — | — |
| `e1` (2018-11-13) | about 16,600 | about 4,300 | about 720 | about 7,580 | about 1,900 | about 316 |

**What follows (expected; `DATA.md`'s counts decide):**
- On the required windows (gold `e1` and `e2`, BTC `e1`), every series passes except:
  - EMA(200) of 1D (461 bars): it fails gold `e2` (about 246) and BTC `e1` (about 316). So every row that reads E200
    on a 1D chart, or E200-1D on a 1H or 4H chart, is not examinable on a required window;
  - PS's labels on 1D (267 bars): they fail gold `e2`. SNP-X's 1D rows read only the EMA cross (79 bars) and pass;
  - FS: it fails gold's `e2` (its weekly row is first ready on 2017-01-21); its rows are C7, never selectable;
  - BTC's 1H VST series on Binance volume: the ten-hour zero-volume run of 2019-05-15 lies inside `e1` (Part 3). So
    every BTC 1H row that reads VST's line (VS-T, VS-C, VS-F, VS-E and VS-G; not VS-H, which reads hl2) is not
    examinable on BTC's required window.
- Every row reads ATR(14) for its R14, and every matched Supertrend row reads ATR(14) and ST. Both fit every required
  window, so the matched rows are examinable there wherever ST's merge check passes.
- **A row is selectable only if it is examinable on every window its symbol must pass** (7.2). A row that cannot sit
  its exam could never pass it.
- On `e0` (information-weighted), as expected if it starts on 2016-04-01 and 2018-04-01:
  - gold examines no 1D row (ATR(14) needs 76 D1 bars; there are about 55);
  - gold examines no row that reads EMA(200) on 4H (E200 on 4H rows, E200-4H on 1H rows), nor a 1D series longer than
    about 55 bars (F2-1D, E200-1D and D50 on 1H and 4H rows), nor FS;
  - BTC examines no row that reads EMA(200), SMA(200) or EMA(50) of 1D, none of PS's 1D label rows nor VST's 1D
    rows, and none of the 1H rows that read VST's line (the zero-volume run of 2018-06-26, Part 3). SNP-X's 1D rows
    need 79 D1 bars, and BTC has about 90.
  - If the data rule leaves out gold's 2016Q2 (the 27-29 June hole; 3.7), gold's `e0` is the run from 2016-07-01, with
    about 117 D1 and 710 H4 bars before it, and `DATA.md`'s counts decide anew there.
- A row that is not examinable on a window gets the word "not examinable", with its reason: "(warm-up)", "(matched
  row's warm-up)" or "(data)". It is left out of that window's base rate.

### 3.6 Joint sealing with round 2

Round 2's sealed windows (T0, T1, T2) cover the same spans as this study's `e0`, `e1` and `e2`. Round 2's T2 starts on
2017-01-03, two days after `e2`; the joint seal is defined by span, so that changes nothing. Seeing how the Supertrend
family does as a bot filter there would leak into this study's choices, and the other way round. So:
- neither study's exam, and no account, claim, base rate, transfer row or page export that scores a bar before
  2021-01-01 or after 2026-11-13, runs before both `FINALISTS.md` files are frozen (3.3);
- round 2's rows that read this study's ports run only after those ports are reconciled (round 2's PREREG);
- nothing of round 2 feeds a choice of this study, and nothing of this study feeds one of round 2. Both selections are
  mechanical (7.4; round 2's PREREG 6).
- **A port that changes after round 2 used it.** This study's rules review (9.2) can still fix a port after round 2's
  rows have read it.
  - Any change to a study 4 port before round 2's freeze reruns every round 2 row that reads that port. The rerun is
    logged in round 2's `DEVIATIONS.md`.
  - After round 2's freeze, a change to a port is a deviation of both studies, logged in both. Round 2's exam then runs
    on the port blob its `FINALISTS.md` records (git keeps it), never on the changed port.
- **Heavy runs never overlap.** Round 2's BTC runs (a per-second prepare of about 5.4 GB) never run at the same time as
  this study's `run` or `exam`, which load both symbols. A lock that admits one memory-heavy job at a time (the agents'
  `heavy.sh`) enforces it.

### 3.7 The data rule: holes, short quarters and flagged bars

BTC's 2018 archive is unchecked, and gold's 27-29 June 2016 hole lies inside `e0`. The harness treats a data hole like
a weekend: no stop is checked during it, and the position gaps or fills at the reopen. A trade that spans a hole is
therefore partly an artefact of the archive. This rule is fixed now and applied from `DATA.md`'s counts before `run`,
never from a result. Round 2 uses the same rule for T0 (its PREREG 4.2).
- **A hole** is a stretch of more than a minute with no M1 bar that is not the weekend close, the daily break or a
  market holiday of the symbol. Gold's weekend runs from Friday's close to Sunday's open; BTC trades every minute.
  `DATA.md` lists the holiday calendar it uses. A hole is counted by its part inside the quarter.
- **The expected M1 bars** of a calendar quarter are the mean of the symbol's M1 counts in the same calendar quarter of
  2019 and 2020. A part quarter's expectation is pro-rated by its calendar days.
- **A quarter is deficient** when it holds fewer than half of its expected M1 bars, or a hole longer than 24 hours. A
  part quarter at a window's edge counts as one quarter: BTC's `e0` has 2018Q2, 2018Q3 and the stub to 2018-11-13;
  `e1` has the stub to 2019-01-01 and eight quarters; `e2` has seven quarters and the stub to 2018-11-13.
- **A deficient quarter is left out.** The window is scored on its other quarters. Each maximal stretch of consecutive
  kept quarters is one continuous run that starts flat. The window's figures are those of its runs together: net and R
  summed, the trades pooled, the drawdown on the runs' equity marks placed end to end, and R per year over the runs'
  total length. The matched Supertrend row, buy-and-hold and the placebo use the same runs. The warm-up rule is applied
  at the start of the first run (3.5).
- **"Not examinable (data)".** A window is not examinable (data) for a symbol when fewer than half of its quarters are
  kept. For `e0` that means at least two of its three. A required window that is not examinable (data) cannot be
  passed: the champions of that symbol can at most "pass the windows that remain", and `RESULTS.md` says so.
- The same rule applies to `fwd-1`, `fwd-2` and `tr`, with counts made when their data may be loaded (2.4).
- **Trades across holes.** Per row and window, the trades whose holding spans a hole of more than an hour are counted.
  Each verdict is also shown without them, as information.
- **Flagged bars.** `DATA.md` scans every market used (the transfer markets after both freezes) for M1 bars whose bid
  high or low lies 3% or more from the previous M1 close on the FX pairs, 6% or more on gold, silver and the indices,
  and 10% or more on BTC (the scan of the multisymbol study, extended to every market used). Two are known: a USDJPYm
  bar of 2019-04-15 06:28 UTC with a bid low of 55.920, half the price, inside `e1`; and a USDCHFm spike on 2023-12-25,
  inside `tr`, which the multisymbol study judged a real thin-market print. Flagged bars are kept as stored: the store
  is every study's data of record. The trades whose holding contains a flagged bar are listed, and every verdict of a
  window that holds such a trade is also shown without those trades, as information.

## 4. Execution

### 4.1 Study 2's execution semantics, unchanged; its entry points, not used

Every row is executed by study 2's engine, `backtesting/research/tradeiq2_market.py` (blob 985bdb9), with its
docstring and the harness readings 1-15 of study 2's `DEVIATIONS.md`. It is imported and never edited. The rules this
study takes from it:
- **Fills.** A decision is taken at the close of a bar of its timeframe and fills at the open of the first M1 bar at or
  after that close: a buy at the ask, a sell at the bid, where ask = bid + that M1 bar's mean spread.
- **Stops.** Stops are checked on every M1 bar. A gap through a stop fills at the open; inside a bar the stop fills at
  its level. One extra spread is charged on every stop fill.
- **Targets** are limit levels touched inside an M1 bar: a long's by the bid high, a short's by the ask low. When one
  M1 bar touches the stop and the target, the stop wins.
- **Absolute levels.** An absolute stop or target level L becomes a distance from the actual fill, |fill − L|. An
  entry whose fill is at or beyond its stop, or at or beyond any of its targets, is dropped.
- **Tightened stops.** A tightened level applies at the open of the M1 bar that executes it, if it lies below the bid
  (a long) or above the ask (a short). Otherwise that open is a market exit, booked as a signal exit with no extra
  spread. A level looser than the current stop changes nothing.
- **When exits start.** Per-bar exits and tightenings act from the bar after a market entry's decision bar. The
  harness takes a position's tightening rows from bar e + 1 on, where e is the decision bar (`_rows_after`), so the
  decision bar's own level is never applied (4.5).
- **One position at a time per row.** A candidate that arrives while a position is open is skipped ("busy"). After an
  exit at an M1 open, a new position may fill at that same open.
- **Window edges.** A window starts flat, and its indicators see all the history before it. Candidates are those
  decided at bars that close after the window's start and that fill before its end; a trend already running at the
  start is not entered. A position still open at the window's end closes at its last M1 close.
- **No swap.**
- **Size.** Results are per 0.01 lot: gold makes $1 per $1 of price, BTC $0.01 per $1. The claim and transfer markets
  are in their quote currency.

**Study 2's public load and score functions are never called.** They keep study 2's permanent floors after its freeze
(`survey/infra.md` F3):
- `_score_guard` runs inside `run_exec` (through `_window`), `metrics`, `scores`, `account_curve`, `unit_curve` and
  `buy_and_hold`. It raises for gold windows that start before 2017-01-01, BTC windows before 2019-01-01, EURUSDm and
  GBPUSDm windows before 2019-01-01, and any symbol other than study 2's five;
- `load`, `data_start` and `TMarket2.__init__` refuse USDJPYm and every transfer market, and `load` refuses any end past
  study 2's `DATA_END` (gold 2026-11-26, BTC 2026-11-27);
- `window_span`, `Context.run` and `run_variant` know only study 2's windows.

Called as they are, they would refuse gold's and BTC's `e0`, BTC's `e1` (it starts 2018-11-13), the claim markets'
`e1`, every USDJPYm row, the whole transfer check and both forward re-scores. So the shim,
`backtesting/research/tradeiq3_market.py`, builds guarded equivalents on the unguarded internals of studies 1 and 2.
It changes no execution rule.

| The shim's entry point | What it does | The internals it calls |
|---|---|---|
| `load3(symbol, end)` and `TMarket3` | the M1 bars from the data start to `end` (default 2026-11-13 before both freezes) for every symbol of 2.1, under study 4's guard and data ends. `TMarket3` subclasses `TMarket2`, so `Context` and the engine accept it, but builds its attributes itself from study 4's contract table (`TMarket2.__init__` would refuse the new symbols). For BTC it loads the Binance klines with the right `last_day` and sets them on the market (2.3) | `store.load_m1`, `tradeiq_market.load_binance` |
| `run_exec3(mk, ex, start, end, cost)` | study 4's score guard, then the window's M1 indices, then one run per Exec. The lanes code of `run_exec` is copied verbatim | `TM._window_ix`, `M._run_single`, `M._marks`, `M.Run2`, `M.COUNT_KEYS` |
| `metrics3(r)` and `scores3(r)` | study 2's score columns (study 2's `metrics` and `scores` without their guard) plus the columns of 4.6 | `TM.metrics`, `M.r_stats` |
| `account_curve3(r)` | the $2,000 account of 4.7: one leg and one lane on study 1's account, legs and lanes on `balke`'s kernel, as study 2's `account_curve` does | `TM.account_curve`, `balke._multi_kernel`, `M._flat_trades` |
| `unit_curve3(r)` and `buy_and_hold3(mk, start, end, cost)` | the daily unit curve and buy-and-hold of 0.01 lot | `TM.unit_curve`, `TM.buy_and_hold` |
| `run_variant3(ctx, variant, ex, windows)` and `window_span3` | study 2's `run_variant` logic on study 4's windows (3.1) and costs (4.3) | the shim's own functions |
| `Context3(M.Context)` | `allow` goes to `tradeiq3_filters.allow`; `run` uses `window_span3` and `run_exec3`; `volume` refuses a BTC market whose klines `load3` did not set | `M.Context` |

M is `tradeiq2_market` and TM is `tradeiq_market`.
- The shim's docstring lists every private helper it calls, as its allow-list (3.3). `FINALISTS.md` records that list
  with the blobs of the files they live in (7.5).
- **No monkeypatching.** The shim never assigns to `tradeiq2_market.SCORE_FROM_S`, `DATA_START`, `DATA_END` or any
  other module attribute of studies 1-3; that would edit study 2's guard in-process (3.3).
- **The equivalence test.** On windows that study 2's guard accepts (gold and BTC, 2021-01-01 to 2024-01-01), each
  entry point reproduces the matching study 2 function trade for trade and score for score, at ×1.0, ×1.5 and ×2.0:
  `run_exec3` against `run_exec`, `scores3`'s study-2 columns against `scores`, `account_curve3` against
  `account_curve`, and `unit_curve3` and `buy_and_hold3` against theirs. It covers state, event, legs and lanes Execs.
  It is the one place where study 4's code calls study 2's scorers (3.3). A further test shows that `run_variant3`'s
  rows equal `scores3` of `run_exec3` on each of its windows.

### 4.2 The video's protocol: exit X0 with stop S2

Every main row trades its script's signals this way:
1. **Signals.** The script's buy and sell events on the signal timeframe, known at the bar's close (section 6).
2. **Entries.** At every buy event a long candidate and, on LS rows, at every sell event a short candidate. A
   candidate exists only if the row's filter allows that side at that bar's close (5.5).
3. **Stop S2.** 2 × ATR(14) of the signal timeframe at the signal bar's close, set as a distance from the actual fill.
   That distance is 1R (reading 1). A candidate whose ATR does not exist or is not above 0 opens nothing:
   `signal_exec` drops it before it reaches the harness. (The harness's `entries()` reads a NaN `stop_dist` as "no
   stop" and opens the position anyway, and it raises on 0.) A test shows that such a candidate opens no position and
   so cannot make a later event busy. The same holds for an S0 row's risk and for every row's R14 (4.4).
4. **No target.**
5. **Exit at the opposite event.** A sell event closes an open long, and a buy event closes an open short, at the next
   M1 open, whatever the filter says (reading 3). If that event's own candidate is allowed, it fills at the same open,
   so the position reverses. Otherwise the row is flat and waits.
6. **Same-side events are ignored** while a position is open (reading 2). After a stop the row is flat until the next
   event of either side, and it enters that event if its side and its filter allow it. For the scripts whose events
   alternate (ST, PPST, PMAX, RMI), that next event is always of the other side.
7. **LO rows** take only long candidates; a sell event only exits.

### 4.3 Costs

- Every row is run at ×1.0, ×1.5 (the house stress) and ×2.0 (the video's fifth check) on every window it is scored
  on. Each cost copy multiplies every M1 spread (`TMarket.costed`) and recomputes every fill, distance and comparison
  on its own spreads.
- **So the ×2.0 copy is not "the same trades with doubled costs".** Several things change the trades:
  - a short's stop triggers on the bid high plus 2 spreads;
  - an entry with an absolute level (SNP-M, SMB-X1, SMB-X3) is dropped when the doubled spread puts its fill at or
    beyond a level;
  - a crossed tightening (XTL, XAT, XM2, SNP-M's step stops) becomes an exit at another open;
  - each such change moves the busy state, and with it the later trades.
- **What is reported for it.** Per row and window, the share of the ×1.0 positions reproduced at ×2.0 (the same
  decision bar, side and exit bar). For the claims that read ×2.0 (8.2), beside the ×2.0 run's figure, a fixed-trade ×2
  figure, as information: the ×1.0 trades with every spread they paid doubled (the spread of the fill that crossed it
  and the stop slippage), and the trade list unchanged. That figure is closer to the video's own stress test. The
  verdicts and qualification rule 6 use the ×2.0 run.
- **Gross of spread**, as information: each champion's exam windows are also run at ×0 (`costed(0)`: no spread and no
  stop slippage), so that a fail caused by costs can be seen. BTC's 2018-2019 spreads were about ten times 2026's
  (round 2's PREREG 12, item 3).
- Verdicts are at ×1.0 unless a rule names another cost.
- The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4). This is disclosed
  wherever a claim compares costs (8.2, claims 7 and 37).

### 4.4 R

- R of a trade = its P/L after costs (spread and stop slippage) / (k × its initial risk distance from the fill). This
  is the harness's `r_stats`, the same R as the video's.
- The initial risk is:
  - the stop distance (S2 and SA rows);
  - |fill − the plan's stop| (SP rows);
  - 2 × ATR(14) at the decision bar, given as the entry's `risk`, for S0 rows, which have no stop.
- So every row has an R. Verdict statistics in R count only trades with a finite R.
- **R14, the one comparison unit.** Rows measure R in different units: an SP row on its plan stop (SNP-M's stop on 4H
  and 1D is 2.5 to 3.75 × ATR(20); SMB-X1's risk is (fill − L) + v / 3, unrelated to ATR), an SA row on 2 × the
  script's own ATR. A comparison of R across rows would then depend on the size of a row's stop, not on its signal. So
  every row also gets **R14** = P/L ÷ (k × 2 × ATR(14) of the signal timeframe at the decision bar). For S2 and S0
  rows R14 is R. R14 per year is used wherever rows are compared: the exam's relative leg (7.6), the base rate's
  relative leg (7.7), claim 67, the transfer table's matched-Supertrend column and the placebo statistic (7.10). Each
  row's own R is kept in the per-script tables and in the claims, whose rows are S2 rows.

### 4.5 Exits and stops

| Exit token | Definition |
|---|---|
| X0 | the video's protocol (4.2) |
| XT2, XT3 | X0, plus a target at 2 × or 3 × the initial risk from the fill |
| XBE | X0, with the stop moved to the fill once price has moved 1 × the initial risk in favour. This is the harness's break-even: the bid high for a long, the ask low for a short, inside an M1 bar after its stop and target checks, from the next M1 bar |
| XTL | X0, with the script's own line as a trailing stop: ST U(b) for longs and D(b) for shorts; PPST TUp(b) and TDown(b); PMAX longStop(b) and shortStop(b); AT the AlphaTrend line AT(b) for both sides. The levels start at the close of bar e + 1, where e is the entry's decision bar; the decision bar's own line is not used (4.1's `_rows_after`). Until the open after bar e + 1 only S2 protects the trade. The level at the close of bar b tightens the stop from the next M1 open by 4.1's tightening rule: a level at or beyond the bid (a long) or the ask (a short) at that open is a market exit there. That is the line used as a stop, as the specs proposed: price has traded through the script's own line. XTL is defined for these four only (`survey/SURVEY.md` C6): their line at the close of bar b is a price level known before bar b + 1 |
| XAT | X0, with the AlphaTrend line of the same timeframe as the trailing stop of another script's entries (SMB, PS; COMBO, 6.10), with XTL's timing. One reading differs from XTL: the AT line can sit on the wrong side of price for a long time (in up mode it keeps an old level until low − ATR clears it; `survey/spec_alphatrend.md` 5(c)). Under 4.1's rule alone, that would make XAT an "exit at once unless AT agrees" rule, not C6's "a slow entry with a fast trail". So **a level at or on the wrong side of its own bar's close (at or above the close for a long, at or below it for a short) is not used**: the trail uses only the levels of bars from e + 1 on whose AT lies strictly on the trade's side of that bar's close. A used level that is crossed at the next open (a gap) is still a market exit, by 4.1's rule |
| XAX | X0, plus an exit at the close of the first bar after the entry's decision bar whose close lies below AT(b) (a long) or above AT(b) (a short), filled at the next M1 open (AT-X) |
| XCOL | VST: X0 (the opposite triangle), plus an exit at the close of the first bar whose AI state s(b) is not the trade's side (neutral or opposite) |
| XPX | PMAX: X0, plus an exit at the close of a bar on which hl2 crosses PMax against the trade (crossunder(hl2, PMax) for a long, crossover for a short) |
| XM2 | X0, plus study 2's Heikin Ashi M2 overlay (its PREREG 6.8, with study 2's port on the row's own timeframe). At an INDECISION candle right after 2 or more STRONG candles of the streak, the stop rises to the tighter of break-even (the fill) and that bar's low (a long) or high (a short), through the tightening rule |
| XP | the script's own trade plan (SNP-M in 6.4; SMB-X1 and SMB-X3 in 6.6) |

| Stop token | Definition |
|---|---|
| S2 | 2 × ATR(14) of the signal timeframe at the decision bar, from the fill |
| SA | 2 × the script's own ATR at the decision bar, from the fill (a sensitivity). ST, PPST, PMAX and VST use Wilder ATR(10). AT uses the SMA(14) of the true range, which is na on bar 0. PS uses the preset's Wilder ATR: 20 on 4H and 1D, 14 on 1H |
| S0 | no stop. R is measured on 2 × ATR(14) (4.4) |
| SP | the plan's absolute stop level (SNP-M, SMB-X1, SMB-X3) |

- **Counts for XTL and XAT.** Per row and window, the trades that a crossed level closed are counted (the harness's
  `tighten_exits`), for XTL and for XAT. For XAT, the bars whose level was not used because it lay on the wrong side
  are counted too.
- **Why XTL is eligible.** The specs proposed the line as an intrabar stop as a sensitivity (`survey/SURVEY.md` 4.2).
  This plan makes it an eligible exit variant, like XT2, XT3 and XBE, because C6 asks whether the script's own line
  beats the video's "exit on the opposite signal, not before" (claim 67's question). Its level is known at a bar's
  close, before the next bar opens, so the rule can be traded live as written. Its 16 rows per symbol count in multiple
  testing (7.9).

### 4.6 Scores

Every row, window and cost gets study 2's score columns, computed by the shim's `scores3` as study 2's `scores` computes
them, without its guard (4.1):
- net profit, trades, win rate, PF, max drawdown (on equity marked at M1 extremes), P/DD (net / max drawdown);
- positive calendar quarters, the annualised weekly Sharpe, holding time and time in the market, the longest losing
  streak;
- the R statistics.

It also gets these new columns:
- `r_per_trade` (mean R), `r_total`, and `r_per_year` = `r_total` / (the window's calendar days / 365.25);
- `r14_per_trade`, `r14_total` and `r14_per_year`, the same in R14 (4.4);
- `net_ex5` = net minus the sum of the five largest trade P/Ls, and `r_ex5` = `r_total` minus the five largest R;
- the longest losing streak (consecutive trades with P/L below 0, in the order of their exits), its summed R and its
  span (from the first losing trade's entry fill to the last one's exit fill);
- `early_losers`: the number of trades with R below 0 that were held less than 48 hours (exit fill − entry fill),
  divided by the number of trades (claim 5's meaning: "four in ten trades are losers closed within two days");
- `events_per_year`: the script's buy and sell events on the window's bars, per year (flips a year for the line
  scripts);
- `x2_same` (on the ×2.0 row): the share of the ×1.0 positions reproduced at ×2.0 (4.3);
- `hole_trades` and `flagged_trades`: the trades whose holding spans a hole of more than an hour, or contains a flagged
  bar (3.7);
- `tighten_exits` and, for XAT, `wrong_side_bars` (4.5).

### 4.7 Accounts

- $2,000 start and the bots' unit rule: unit = floor(balance / 2,500) + 1, at most 10, set when a position opens.
- Equity is marked at the worst price of each M1 bar. The account is wiped at equity 0.
- The shim's `account_curve3` does this (4.1); legs go through `balke`'s multi-position kernel with equal weights.
- Section 7.11 says which rows get accounts and over which windows.

## 5. Indicators, timeframes and filters

### 5.1 Timeframes

1H, 4H and 1D for every script. The video tested 4H. 1H and 1D are run as in studies 1 and 2, and 1H is needed for
VST, whose 4H rows are thin (7.8).

### 5.2 Common definitions

- **ATR(14)** = Pine `ta.atr(14)`: a Wilder RMA seeded with the SMA of the first 14 true ranges, where the true range
  on bar 0 is high − low (`tradeiq2_market.atr14`).
- **EMA** = Pine `ta.ema`, seeded with the first value (study 1's PREREG 5; `tradeiq_ind.ema(seed="first")`; reading
  15). The effect of an SMA seed is measured on the ports, as counts only.
- **SMA** = Pine `ta.sma` in TradingView's reference order (`tradeiq_ind.sma`).
- **Higher-timeframe values** are those of the last higher bar closed at or before the signal bar's close
  (`tradeiq_market.htf_at`).
- **Comparisons are strict.** A close exactly on a filter's line allows neither side. A value that does not exist
  allows neither side (study 2's convention).
- **Pine semantics throughout.** The specs' sections 3 give the rules for na, history and arithmetic order.

### 5.3 The filters

Each filter says, at the close of each signal bar, whether a long and whether a short may open.

| Id | A long is allowed when (a short: the mirror) | Notes |
|---|---|---|
| F0 | always | |
| E200 | the close is above EMA(200) of the close, on the signal timeframe | the video's filter (an EMA; reading 4) |
| E200-4H, E200-1D | the last closed 4H / 1D bar's close is above its own EMA(200) | E200-4H on 1H rows; E200-1D on 1H and 4H rows. Built as study 2's F2 (`htf_sides`) |
| F1 | the close is above SMA(200), same timeframe | the owner's MA200 (study 2's F1, `tradeiq2_filters.allow`) |
| F2-4H, F2-1D | the last closed 4H / 1D bar's close is above its own SMA(200) | study 2's F2. F2-4H on 1H rows; F2-1D on 1H and 4H rows |
| ADX20 | ADX(14, 14) is strictly above 20 at the signal bar's close. Both sides are then allowed; neither is otherwise | study 2's reconciled DMI port (`tradeiq2_ind_coil.adx`; reading 5) |
| ADX20GE | the same with ADX ≥ 20 | sensitivity |
| D50 | the decision close is above the EMA(50) of the last closed 1D bar | PMAX's advice, reading (a) (reading 6). On 1D rows that bar is the signal bar itself |
| D50B | the last closed 1D bar's close is above its own EMA(50) | sensitivity, reading (b); round 2's DE50 |
| D50C | the EMA(50) of the last closed 1D bar is above that of the 1D bar before it | sensitivity, reading (c) |
| STH | the Supertrend (10, 3) direction of the last closed higher bar is +1: 4H for 1H rows, 1D for 4H rows | ours (reading 7). Not defined on 1D rows |
| VOL | the signal bar's volume is above the SMA(20) of volume, the bar included. Both sides are then allowed; neither is otherwise | ours; on SMB only (C5). Gold tick volume, BTC Binance volume |
| O50 | RSI(14) of the close is above 50 | ours: the oscillator filter of claim 33, fixed in advance (`tradeiq_ind.rsi`) |
| HF200 | the close is above HMA(200) of the close, same timeframe | ours (C3; 1.4, question 2). The Hull moving average at length 200, WMA(2 × WMA(close, 100) − WMA(close, 200), 14), computed by study 1's verified `tradeiq_ind.hma(close, 200)`. It does not use the Hull Suite script (6.9) |
| AG-PPST, AG-PMAX, AG-ST | that script's direction at the signal bar's close, same timeframe, is +1 | ours (C3): a second trend line |
| FS, FR | study 2's dashboard bias and ribbon trend, unchanged (`tradeiq2_filters.allow`) | C7 only, information |

LO (long only) is a side, not a filter: a row is LS (both sides) or LO.

### 5.4 The common filter set per timeframe (CF)

Every script's main rule runs on both sides with every filter of its timeframe's set:
- **1H:** F0, E200, F1, F2-4H, ADX20, D50, STH (7);
- **4H:** F0, E200, F1, F2-1D, ADX20, D50, STH (7);
- **1D:** F0, E200, F1, ADX20, D50 (5).

That is 19 filter slots per side, so 38 rows per script. ST, PPST and PMAX also run the rest of the MA200 grid (C1):
E200-4H, E200-1D and F2-1D on 1H, and E200-1D on 4H, which adds 8 rows each.

### 5.5 How a filter applies

Every rule of this study is an event rule.
- The filter must allow the entry's side at its decision bar's close (`tradeiq2_filters.gate_entries`).
- It never closes a trade. The exits (the opposite-event masks) are not filtered (reading 3).

### 5.6 The ports

- **Two independent ports per script.** Port A (`backtesting/research/tradeiq3_ind_<key>.py`) is the production port.
  Port B (`tests/tradeiq3_oracle_<key>.py`) is a bar-by-bar plain-Python transcription with one object per Pine call
  site. Both are written from the Pine source and the spec (`survey/spec_<script>.md`). Each has its own tests
  (`tests/test_tradeiq3_ind_<key>_a.py` and `_b.py`); the reconciliation is `tests/test_tradeiq3_ind_<key>.py`. The keys
  are those of 1.1.
- **The drafts.** Eight ports (`st`, `ppst`, `rmi`, `ps`, `pmax`, `smb`, `vst`, `at`) were drafted while this plan was
  written, before the shim existed, and that work ended at about 02:55 IST, before this plan's freeze (11, item 9). They
  are reviewed against this plan as it is frozen, and their reconciliation of record runs after the shim exists, on
  `load3`'s bars (3.3). A difference between a draft and this plan is settled for the plan, and logged.
- **Reconciled bit for bit before any rule runs.** The two ports must agree, floats compared by their bits and na on
  the same bars, on every series a rule reads:
  - on the real 1H, 4H and 1D bars of both symbols, from the data start to 2026-11-13, and on the 4H bars of the claim
    markets;
  - with both BTC volume sources where volume is read;
  - with every input value a row uses: PS's presets, grade filters, evidence models, start dates and VWAP days; PPST's
    tie readings; VST's centre source; AT's volume switch; RMI's RSI-only reading;
  - on synthetic bars and on each spec's hand tests and traps.
- **A sharpness check.** Each spec's deliberate misreadings of port B must be caught.
- **A truncation check.** Removing later bars changes no earlier value.
- **Every port starts at the data start:** gold 2016-01-03, BTC 2018-01-01, the claim markets their first month.
- **Nothing is tuned.** Every input is the script's default unless this plan says otherwise.
- **The missing Pine built-ins.** There is no common module: no `tradeiq3_ind_common.py`. Each port A imports study
  1's verified `tradeiq_ind` and writes any built-in that `tradeiq_ind` lacks inside its own file: `ta.mfi`, `ta.vwma`,
  `ta.vwap` with a daily anchor, `ta.macd`, pivots with unequal lengths, `ta.barssince` / `ta.valuewhen`, session
  membership, the kNN step, and `ta.supertrend` (for ST-PINE in the ST port, for VS-H in the VST port). Each port B
  writes its own, independently. The bit-for-bit reconciliation above covers them. A draft or a porting note that
  names a common module follows this rule instead.
- **Verified helpers are reused:** `tradeiq_ind` (`sma`, `ema`, `rma`, `wma`, `hma` at length 200 for HF200, `rsi`,
  `atr`, the crosses, `math_sum`); study 2's DMI (`tradeiq2_ind_coil`) and strict pivots
  (`tradeiq2_ind_wyckoff.pivots`); and, for C7, study 2's ribbon, dashboard and Heikin Ashi ports. All are imported,
  never edited.
- **Readings.** Pivot ties are strict on both sides (reading 14). Every reading a port makes where the spec or this plan
  is silent is logged in `DEVIATIONS.md` before any rule result exists. From this plan's freeze on, the event counts
  behind each reading come from `dv` only, and no port prints a script's own statistics table (SMB's target "win rates")
  on any window. The one exception is the port work of 11, item 9, which ended before the freeze: that item says how
  what it wrote after about 02:20 IST is logged.
- **Where a spec and this plan differ, this plan governs** (for example the warm-up rule of 3.5 against the specs'
  500 bars).

## 6. The rules

### What every script's section shares

- **The main signal:** each script's buy and sell events, defined in its section.
- **The base set:** the main signal × X0 × S2 × {LS, LO} × CF on 1H, 4H and 1D: 38 rows (5.4).
- **The exit variants, on 4H:** XT2, XT3 and XBE (and XTL for ST, PPST, PMAX and AT) × {F0, K} × {LS, LO}, where K is
  the script's video filter, named in its section.
- **The video's rows:** V(s) = s|4H|LS|F0|X0|S2, K(s) = the video's filter row, and V1H(s) = s|1H|LS|F0|X0|S2. The
  video's recipe K10 is the K row of each script (C9).
- **SA rows** (sensitivity, not eligible): the main rule with the script's own ATR, 4H, F0, LS and LO, where the script
  has an ATR.
- **Row ids:** `symbol|tf|FAMILY|rule|side|filter|exit|stop`. For example, `XAUUSDm|4H|ST|ST|LS|E200|X0|S2` is K1. The
  families are those of 7.1; the rule, filter, exit and stop tokens are those of sections 4.5, 5.3 and below. The main
  rule tokens are ST, PP, RMI, SNP, PMAX, SMB, VS-T and AT. A COMBO row carries its signal script's main rule
  token, for example `XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2`.
- **"Eligible"** below means it can be selected, subject to 7.2. "Not eligible" rows are scored and reported but never
  selected.

### 6.1 Supertrend (ST, family ST)

**Source and defaults.** `Supertrend Indicator.rtf` (v4): ATR period 10 (Wilder: `changeATR` true), source hl2,
multiplier 3. The spec is `survey/spec_st.md`.

**Signal** (spec section 4, steps 1-7):
- The lower band U = hl2 − 3 × ATR(10). It ratchets up (max with the previous final U) while the previous close is
  above the previous final U, and otherwise resets to its raw value. The upper band D is the mirror.
- When the previous final band is na (the warm-up), the fallback is this bar's raw band.
- The trend T starts at +1 on bar 0. It flips to −1 when the close is below the previous bar's final U, and to +1 when
  the close is above the previous bar's final D. Both tests are strict and read the previous bar's bands.
- A buy event is T turning +1; a sell event is T turning −1. Events alternate.

K = E200 (K1). V1H(ST) is K2.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| ST, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| ST, the C1 extras | LS, LO | 1H, 4H | 1H: E200-4H, E200-1D, F2-1D; 4H: E200-1D | X0 | S2 | 8 | eligible |
| ST, the exits | LS, LO | 4H | F0, E200 | XT2, XT3, XBE, XTL | S2 | 16 | eligible |
| ST-SAR, the script's own model (always in on LS; long or flat on LO) | LS, LO | 1H, 4H, 1D | F0 | X0 | S0 | 6 | eligible |
| ST-PINE, a control: TradingView's `ta.supertrend(3, 10)` on hl2. It flips against the current band; it is a different algorithm (spec trap 4) | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| ST with its own ATR(10) stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| **Total** | | | | | | **76** | 74 eligible |

`external._supertrend` serves as a third opinion on the flip bars (its known differences are in spec section 9). Any
other difference is a finding. The classic Supertrend's H4 direction has been scored before (section 11, item 1).

### 6.2 Pivot Point SuperTrend (PPST, family PPST)

**Source and defaults.** `Pivot Point SuperTrend Indicator.rtf` (LonesomeTheBlue, v4): pivot period 2, ATR factor 3,
ATR period 10. The spec is `survey/spec_ppst.md`.

**Signal** (spec section 4):
- Pivots have 2 bars on each side, with strict ties (reading 14). They are known on their confirmation bar, 2 bars
  after the pivot's own bar.
- On the bar that confirms a pivot (2 bars after the pivot's own bar), the centre becomes ((centre × 2) + pivot) / 3,
  or the pivot itself while the centre is na. On a bar that confirms both a pivot high and a pivot low, the high wins.
  The centre never moves on the pivot's own bar: that would be a 2-bar look-ahead (`survey/spec_ppst.md`, trap 2).
- The bands are centre ± 3 × ATR(10). They ratchet against the previous close, with no fallback.
- Trend = +1 if the close is above the previous bar's TDown; −1 if it is below the previous bar's TUp; otherwise
  unchanged. The up test runs first, and the test does not depend on the current trend.
- Buy and sell events are the trend changes, and they alternate.

K = E200 (K3). "Does anchoring on pivots help?" is answered by pairing every PPST row with the ST row of the same
symbol, timeframe, side, filter, exit and stop, with the wins and words of 7.12.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| PP, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| PP, the C1 extras | LS, LO | 1H, 4H | as ST | X0 | S2 | 8 | eligible |
| PP, the exits | LS, LO | 4H | F0, E200 | XT2, XT3, XBE, XTL | S2 | 16 | eligible |
| PP-SAR, the script's own model | LS, LO | 1H, 4H, 1D | F0 | X0 | S0 | 6 | eligible |
| PP-TIE-L, PP-TIE-R, PP-TIE-B: the other pivot-tie readings (an equal value allowed on the older side, the newer side, both) | LS | 4H | F0 | X0 | S2 | 3 | sensitivity |
| PP with its own ATR(10) stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| **Total** | | | | | | **73** | 68 eligible |

### 6.3 RMI Trend Sniper (RMI, family RMI)

**Source and defaults.** `RMI Trend Sniper Indicator.rtf` (TZack88, v5): length 14, levels 66 and 30, and a
hard-coded EMA(5). The spec is `survey/spec_rmi.md`.

**Signal** (spec section 4):
- x = (RSI(14) of the close + MFI(14) of hlc3) / 2. MFI reads volume (2.3).
- The state turns positive on a bar where x[t − 1] < 66, x[t] > 66, x[t] > 30 and EMA(5) rose, that is
  EMA5[t] − EMA5[t − 1] is above 0. All are strict, and the BUY is a strict cross.
- The state turns negative on any bar where x[t] < 30 and EMA(5) fell. The SELL is a level test (reading 19).
- The EMA(5) is seeded with the first value.
- A BUY event is the state turning positive; a SELL event is the state turning negative. They alternate after the
  first, which can be of either side.

K = ADX20 (K4).

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| RMI, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| RMI, the exits | LS, LO | 4H | F0, ADX20 | XT2, XT3, XBE | S2 | 12 | eligible |
| RMI-ST, the state with no stop (the video's "green candles mean long") | LS, LO | 1H, 4H, 1D | F0 | X0 | S0 | 6 | eligible |
| RMI-R, a control: RSI(14) alone in place of x (does volume help?) | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| RMI with O50, a control: another oscillator as the filter (claim 33) | LS, LO | 1H, 4H, 1D | O50 | X0 | S2 | 6 | eligible |
| RMI with ADX ≥ 20 | LS | 4H | ADX20GE | X0 | S2 | 1 | sensitivity |
| RMI-TICK: BTC on Exness tick volume | LS, LO | 4H | F0 | X0 | S2 | 2 (BTC only) | sensitivity |
| **Total** | | | | | | **69 gold, 71 BTC** | 68 eligible |

### 6.4 Precision Sniper (PS, family PS)

**Source and defaults.** `Precision Sniper Indicator.rtf`, version 2.3.0 (WillyAlgoTrader, v6). The spec is
`survey/spec_sniper.md`. Reading 17 applies:
- the Auto preset by chart seconds: 1H is Default (EMAs 9 / 21 / 55, RSI 13, ATR 14, minimum score 5 / 10, stop
  1.5 ATR); 4H and 1D are Swing (EMAs 13 / 34 / 89, RSI 21, ATR 20, minimum score 6 / 10, stop 2.5 ATR);
- evidence model v2; volume on (2.3); the session VWAP on intraday charts only (1H and 4H; not 1D). Its day is the
  calendar UTC day of the bar's open time: the VWAP restarts on each bar whose UTC day differs from the previous bar's.
  Gold's Sunday stub (from about 22:00 or 23:00 UTC) is a day of its own, as port A computes it; it is not merged into
  Monday as for 1D bars (2.2);
- the higher-timeframe filter off; grade filter All with Hide C; volatility mode Skip Signals (threshold 1.3);
  re-entries 1 per crossover cycle; no extra confirmation bars;
- the tick is 10^−digits of each market's contract (the store's digits, 2.1): 0.001 for XAUUSDm, USDJPYm and XAGUSDm;
  0.01 for BTCUSDm, USTECm and US30m; 0.00001 for EURUSDm, GBPUSDm, AUDUSDm, NZDUSDm, USDCADm and USDCHFm. The tick sets
  the plan's rounding, the 2-tick minimum risk and the step-stop threshold, so it changes the labels; the plan's levels
  are computed in integer ticks (spec trap 13);
- **the entry start date is the data start, not 2020-01-01.** This is a declared deviation from the script's default
  (1.4, question 8). Without it PS would have no label in `e2` or `e0`, and only 2020's in `e1`.

**Signal.** The chart's "Long" and "Short" labels, including the "RE" re-entry labels (reading 17). They come from the
script's full gate and its internal model trade (spec sections 5-7). That model decides which labels print, so it is
ported whole: entry at the signal close, the plan's stop, TP1-TP3, the step stops, the reversal and the re-entries. A
same-side label while our position is open is ignored, and RE labels count as signals (reading 2).

K = E200 (K5).

**SNP-M, the script's own model as an executable plan (XP, SP):**
- Entry at each label, at the next M1 open.
- stop_level = the label plan's stop, and target_level = its TP3 (absolute levels, 4.1).
- Step stops follow the plan of the most recent label of either side. From the chart bar after the bar on which TP1 is
  first touched (the chart's bid high ≥ TP1 for a long, bid low ≤ TP1 for a short, counted from the bar after the label
  bar), the stop moves to break-even. Break-even is our fill: the harness's `tighten_be`, with the plan's stop as the
  level. From the chart bar after TP2 is first touched, the stop moves to TP1 (a tightening level).
- Exit also at the opposite label.
- When a same-side label was ignored while busy, the newer label's plan drives the step stops. Such cases are counted
  and reported.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| SNP, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| SNP, the exits | LS, LO | 4H | F0, E200 | XT2, XT3, XBE | S2 | 12 | eligible |
| SNP-M, the script's own model | LS, LO | 1H, 4H, 1D | F0 | XP | SP | 6 | eligible |
| SNP-A (grade filter "A+ Only") and SNP-AA ("A+ and A"): the script's own alert grades, which change its gate and therefore its labels | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 12 | eligible |
| SNP-X, a control: the preset's fast / slow EMA cross alone (9 / 21 on 1H, 13 / 34 on 4H and 1D), every cross a signal (does the checklist help?) | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| SNP with the preset's ATR stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| SNP-V1: evidence model v1 (the presenter's spoken list) | LS, LO | 4H | F0 | X0 | S2 | 2 | sensitivity |
| SNP-2020: the script's default start date | LS, LO | 4H | F0 | X0 | S2 | 2 | sensitivity |
| SNP-NY: the VWAP day at 17:00 New York, TradingView's session day for gold. Gold only: BTC's day is 00:00 UTC on either reading (spec section 10), so the BTC rows would equal SNP's | LS, LO | 4H | F0 | X0 | S2 | 2 (gold only) | sensitivity |
| SNP-TICK: BTC on Exness tick volume | LS, LO | 4H | F0 | X0 | S2 | 2 (BTC only) | sensitivity |
| **Total** | | | | | | **82** | 74 eligible |

The porting notes count, on `dv`, the labels that differ between the data-start and the 2020 start date.

### 6.5 Profit Maximizer (PMAX, family PMAX)

**Source and defaults.** `Profit Maximizer Strategy.rtf` (KivancOzbilgic, v4; an indicator): ATR 10 (Wilder),
multiplier 3, moving average EMA(10) of hl2. The spec is `survey/spec_pmax.md`.

**Signal** (spec section 3):
- MAvg = EMA(hl2, 10). longStop = MAvg − 3 × ATR(10), ratcheted up while the current MAvg is above the previous final
  longStop. shortStop is the mirror. The fallback is this bar's raw band.
- The direction starts at 1. It flips to −1 when MAvg is below the previous longStop, and to +1 when MAvg is above the
  previous shortStop. Both tests are strict and read the previous bar's bands.
- Buy and sell events are the crossover and crossunder of MAvg and PMax. They are exactly the direction flips:
  invariant I1 is asserted on every bar of both ports (reading 21). The source is hl2 (reading 21).

K = D50 with LO: K7 = PMAX|4H|LO|D50; K6 = PMAX|4H|LO|F0.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| PMAX, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| PMAX, the C1 extras | LS, LO | 1H, 4H | as ST | X0 | S2 | 8 | eligible |
| PMAX, the exits | LS, LO | 4H | F0, D50 | XT2, XT3, XBE, XTL | S2 | 16 | eligible |
| PMAX-SAR, the script's own model | LS, LO | 1H, 4H, 1D | F0 | X0 | S0 | 6 | eligible |
| PMAX with its own ATR(10) stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| PMAX with D50 readings (b) and (c) | LS, LO | 4H | D50B, D50C | X0 | S2 | 4 | sensitivity |
| PMAX with the hl2 / PMax price cross as an earlier exit | LS, LO | 4H | F0 | XPX | S2 | 2 | sensitivity |
| **Total** | | | | | | **76** | 68 eligible |

"Does crossing with an EMA help?" is answered by pairing every PMAX row with the ST row of the same tokens, with the
wins and words of 7.12.

### 6.6 Smart Money Breakout Signals (SMB, family SMB)

**Source and defaults.** `AlgoAlpha Smart Money Breakout Indicator.rtf` (v6): time horizon 25, break confirmation
"Candle Close". The spec is `survey/spec_smb.md`.

**Signal** (spec section 3; reading 22):
- Swing highs and lows are pivots with 25 bars on each side, strict ties, known on their confirmation bar 25 bars late.
- The last confirmed swing high becomes the level and is armed. A newer swing replaces an unbroken older one and
  re-arms. On a bar that confirms a new swing, the update runs before the break test.
- A bullish event is the first close strictly above the armed high; the level is then disarmed. A bearish event is
  the mirror.
- BOS and CHoCH count alike, and two events of one side in a row are possible. Same-side events while a position is
  open are ignored; after a stop the next event of either side enters (reading 2).

**The plan's levels (SMB-X).** At an event with level L, the range v is the highest high minus the lowest low over the
bars after the swing bar through the event bar (the swing bar itself is excluded). dist = v / 3. For a long:
- TP = L + dist (the far level);
- TP1 = L + (dist × 2) / 3;
- TP2 = L + (dist × 1) / 3;
- SL = L − dist / 1.

Shorts mirror this. The operations are in this order.

K = ADX20 (K8). The 1H and 1D rows are eligible like every script's. The spec noted that the 25-bar delay changes the
rule's character there; that is reported, not used to exclude them.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| SMB, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| SMB, the exits | LS, LO | 4H | F0, ADX20 | XT2, XT3, XBE | S2 | 12 | eligible |
| SMB-X1, the script's own levels: stop at SL and target at TP (absolute), exit also at the opposite event | LS, LO | 1H, 4H, 1D | F0 | XP | SP | 6 | eligible |
| SMB-CH, a control: a plain channel break (does "smart money" beat a channel?). A bullish event at bar t when close[t] > the highest high of bars t − 50 .. t − 1 and that did not hold at t − 1; a bearish event is the mirror with lows | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| SMB with VOL (C5) | LS, LO | 1H, 4H, 1D | VOL | X0 | S2 | 6 | eligible |
| SMB-X3: three equal legs of one third with targets TP2, TP1 and TP, stop SL, exit also at the opposite event (as SMB-X1). Live it needs 0.03 lot per unit | LS, LO | 4H | F0 | XP | SP | 2 | sensitivity |
| SMB with ADX ≥ 20 | LS | 4H | ADX20GE | X0 | S2 | 1 | sensitivity |
| **Total** | | | | | | **71** | 68 eligible |

### 6.7 Volume SuperTrend AI (VST, family VST)

**Source and defaults.** `Volume SuperTrend AI Indicator.rtf` (Zeiierman, v6): neighbours 3, data 10, price trend
WMA 20, prediction trend WMA 100, length 10, factor 3, centre WMA. The spec is `survey/spec_vstai.md`.

**Signal: the triangles** (spec section 4; reading 18):
- The centre vw = WMA10(close × volume) / WMA10(volume).
- The bands are vw ± 3 × ATR(10). They use `ta.supertrend`'s band logic: the fallback is 0, and the flip is tested
  against this bar's bands. The direction is −1 for up, in the script's own sign.
- The label of a bar is 1 when WMA20(close) > WMA100(line), else 0.
- The kNN vote: among the last 10 line values (the current one included), the 3 nearest vote, distance-weighted.
  Ties go stably to the more recent bar, and the reference WMA weights are used.
- A buy triangle is a flip up on a bar whose vote is exactly 1. A sell triangle is a flip down with a vote of exactly
  0. Trades are held to the opposite triangle or the stop.
- Volume is load-bearing (2.3). The rule module checks every 10-bar window of a series it uses for zero total
  volume, over the spans of 3.5 Part 3 of every window the row is scored on: from W = 117 bars before the start of
  the earliest one (for BTC's `e0` on 1H, from about 2018-03-27) to the last loaded bar. A zero-volume run with a bar
  inside a window's span makes that series' VST rows "not examinable (data)" on that window only; a run that ends
  before the span is a warm-up event, settled by the merge check that starts after it (3.5, Part 3). Each decision is
  `DATA.md`'s (part 2, 2.4) and is made before any result. The rule module asserts that its own check gives the same
  decisions, and prints only whether it does. Expected: BTC's 1H series are not examinable (data) on `e0` and `e1`
  (the ten-hour runs of 2018-06-26 and 2019-05-15, 2.3), so BTC's VST information champion can only be a 4H or 1D
  row, or a 1H VS-H row (which reads no volume).

**Status: information only** (the licence; the owner's decision, 1.4, question 5). Its rows run, qualify and are
ranked like the others, and its best row sits the exam (7.2). It is never a finalist and never proposed for a bot. A
later change by the owner takes effect only if it is made before the earlier of `grid` and round 2's first Development
run of a variant (1.4). K = E200 (K9).

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| VS-T, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | VST information |
| VS-T, the exits | LS, LO | 4H | F0, E200 | XT2, XT3, XBE | S2 | 12 | VST information |
| VS-C: the circles (fully bullish or bearish colour starts), "not the signal" | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | VST information |
| VS-F: every flip of the line, no gate | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | VST information |
| VS-E: every flip with the EMA200 gate alone. Its id is VS-F's with the filter E200 (`symbol\|tf\|VST\|VS-F\|side\|E200\|X0\|S2`) | LS, LO | 1H, 4H, 1D | E200 | X0 | S2 | 6 | VST information |
| VS-G: flips gated by the bar's own label alone (lab(t) = 1 for a flip up, 0 for a flip down), without the vote | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | VST information |
| VS-H: the same pipeline on `ta.supertrend(3, 10)` of hl2 (does volume weighting help?) | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | VST information |
| VS-P: a placebo. Each flip is kept with probability p = triangles ÷ flips of that symbol, timeframe and side on `dv`. The draw is seeded with `numpy.random.default_rng([20261128, crc32(row id)])`, crc32 being `zlib.crc32` of the row id's UTF-8 bytes | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | not eligible |
| VS-T with its own ATR(10) stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| VS-T with the colour exit | LS, LO | 4H | F0 | XCOL | S2 | 2 | sensitivity |
| VS-T-TICK: BTC on Exness tick volume | LS, LO | 4H | F0 | X0 | S2 | 2 (BTC only) | sensitivity |
| **Total** | | | | | | **90 gold, 92 BTC** | 80 VST information |

### 6.8 AlphaTrend (AT, family AT)

**Source and defaults.** `AlphaTrend Indicator.rtf` (KivancOzbilgic, v5); not in the video; eligible (1.4, question
1). Multiplier 1, common period 14, the MFI (volume) branch. The spec is `survey/spec_alphatrend.md`.

**Signal** (spec section 4; reading 20):
- The true range is na on bar 0, and ATR_AT = SMA(14) of it.
- The mode is up when MFI(14) of hlc3 is at least 50 (na counts as down).
- In up mode AT = max(low − ATR_AT, p); in down mode AT = min(high + ATR_AT, p). Here p is the previous AT, or 0 when
  that is na. So the line can sit at 0 at the start.
- A raw buy is crossover(AT, AT[2]); a raw sell is crossunder(AT, AT[2]).
- The BUY and SELL labels apply the script's barssince filter, in its closed form (spec step 9). A BUY at raw buy t
  needs a latest raw sell w ≤ t and a latest earlier raw buy v with w ≥ v + 2. SELL is the mirror.
- Labels can repeat a side. Each label is a signal; same-side labels are ignored while a position is open (reading 2).

K = E200. This is ours: the video gives AT no filter, and the EMA200 is the filter it names first.

| Rows | Side | TF | Filters | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|
| AT, the base set | LS, LO | 1H, 4H, 1D | CF | X0 | S2 | 38 | eligible |
| AT, the exits | LS, LO | 4H | F0, E200 | XT2, XT3, XBE, XTL | S2 | 16 | eligible |
| AT-C: the Confirmed alarms one bar later, in their closed form (spec step 10), as both entries and exits | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| AT-X: AT's labels with an exit at a close across the line. Its id is AT's with the exit XAX (`symbol\|tf\|AT\|AT\|side\|F0\|XAX\|S2`) | LS, LO | 1H, 4H, 1D | F0 | XAX | S2 | 6 | eligible |
| AT-R: the script's no-volume switch (RSI(14) in place of the MFI; does volume help?) | LS, LO | 1H, 4H, 1D | F0 | X0 | S2 | 6 | eligible |
| AT with its own SMA(14) ATR stop | LS, LO | 4H | F0 | X0 | SA | 2 | sensitivity |
| AT-ALT: a repeated same-side label is not a signal | LS, LO | 4H | F0 | X0 | S2 | 2 | sensitivity |
| AT-TICK: BTC on Exness tick volume | LS, LO | 4H | F0 | X0 | S2 | 2 (BTC only) | sensitivity |
| **Total** | | | | | | **76 gold, 78 BTC** | 72 eligible |

The line has path memory. The porting notes report the merge bar of two starts (3.5 Part 2; spec section 6).

### 6.9 Hull Suite: not tested

`hull_suite.rtf` (InSilico, v4) is not in the video, and the owner's copy stops right after the Hull average is
computed (`survey/spec_hull.md`, section 0). On 29 Nov 2026 the owner decided: "hull suite is incomplete in
tradingview only so ignore that indicator, continue with your remaining other indicator study" (1.4, question 2). So
the script is not tested. It has no family, rows, port, porting note, reading or claim here, and it enters no count.
The Hull moving average serves only as our own filter HF200 (5.3, 6.10), computed by study 1's verified
`tradeiq_ind.hma`; nothing of the Hull Suite script (its modes, its alerts, its colours) is used.

### 6.10 Our own combinations (`survey/SURVEY.md` 4.4)

| # | Combination | Where its rows are | Family |
|---|---|---|---|
| C1 | **The MA200 head to head:** the video's EMA200 against the owner's SMA200 on every script (E200 against F1; for ST, PPST and PMAX also E200-4H, E200-1D, F2-4H, F2-1D on 1H and E200-1D, F2-1D on 4H) | the base set's E200, F1 and F2 rows; the C1 extras | the script's |
| C2 | **A higher-timeframe Supertrend** on every script's 1H and 4H rows | the base set's STH rows | the script's |
| C3 | **Two trend lines** (claim 66): a script plus a second trend line (the AG rows; the base set's 4H STH rows), against the same script with E200, ADX20 or D50. **The Hull average as a filter:** each script with HF200 (ours; it does not use the Hull Suite script, 6.9), the side of a 200-bar Hull average, against the same script with E200, another 200-bar average. HF200 is not a trend line in the video's sense (a Supertrend-type line), so its rows are not in claim 66's set | the AG and HF200 rows below | COMBO |
| C4 | **The video's filters cross-applied:** ADX20 and D50 on every script | the base set's ADX20 and D50 rows | the script's |
| C5 | **Volume:** RMI-R, AT-R and VS-H against their volume versions; SMB with VOL | 6.3, 6.6, 6.7, 6.8 | the script's |
| C6 | **Exits:** XT2, XT3, XBE and XTL on every script's 4H rows (claim 67); the AlphaTrend line as the trail of SMB's and PS's entries, a slow entry with a fast trail (XAT's reading, 4.5) | the exit rows; the XAT rows below | the script's; XAT is COMBO |
| C7 | **Study 2's tools as partners:** the six with FS and with FR; ST and the six with XM2 | the C7 rows below | COMBO, **not eligible** |
| C8 | **Long only everywhere** | every LO row | the script's |
| C9 | **The video's recipe (K10)** as one row per script | the K rows | the script's |

**C1, C2 and C8 carry a soft leak at the level of the idea** (11, item 11). C1 and C2 cite study 1's 2019-2022 BTC
results, and C8 the bots' experience on gold. Their rows stay eligible; their `e1` words carry the label of 7.6.

**C7 is not clean.** Study 3's exam found MSD-D1 helping gold Top 2 in T1 and T2. Study 2's only gold champion to pass
both of its exams was a 4H HA-MANAGED M2 row. These partners were therefore picked knowing results on `e1` and `e2`.
Their rows are scored on `d`, `v` and `dv` and are never selected. After both freezes they are given the verdict words
on `e0` and on the forward windows only, as information.

| COMBO rows | Signal | Side | TF | Filter | Exit | Stop | Count | Status |
|---|---|---|---|---|---|---|---|---|
| PMAX with AG-PPST; PPST with AG-PMAX; ST with AG-PMAX; PMAX with AG-ST | the first script's | LS, LO | 4H | AG-x | X0 | S2 | 8 | eligible |
| every script with HF200 (ST, PPST, RMI, PS, PMAX, SMB, VST, AT) | the script's | LS, LO | 4H | HF200 | X0 | S2 | 16 | eligible; VST's two are VST information |
| SMB and PS with the AlphaTrend trail | the script's | LS, LO | 4H | F0 | XAT | S2 | 4 | eligible |
| the six with FS and with FR | the script's | LS, LO | 4H | FS, FR | X0 | S2 | 24 | not eligible (C7) |
| ST and the six with XM2 | the script's | LS | 4H | F0 | XM2 | S2 | 7 | not eligible (C7) |
| **Total** | | | | | | | **59** | 26 eligible, 2 VST information, 31 not eligible |

The two HF200 rows with VST's signal are COMBO rows, but they trade VST's signal, so they share VST's information-only
status (7.2). They are ranked with VST's rows for the VST information champion and never take COMBO's champion slot.
Nothing else is run before the exam. Any addition is a deviation, labelled as found after seeing results.

### 6.11 The claim-market rows (information only)

On EURUSDm, GBPUSDm, USDJPYm and USTECm: ST and the six, each with V(s) (4H, LS, F0, X0, S2) and K(s) (PMAX's K7 is
LO with D50). That is 14 rows per market and 56 in all, eligible False. They are scored on `cw` and its halves, and
after both freezes on `e1` (EURUSDm, GBPUSDm and USDJPYm only), as information. PS's rows there use each market's tick
(6.4). The flagged bars of 3.7 are kept; the trades across them are listed, and each table is also shown without them
(USDJPYm's bad print of 2019-04-15 lies inside `e1`).

### 6.12 The total row count

| Family | Gold rows | Gold selectable | Gold not examinable | BTC rows | BTC selectable | BTC not examinable | VST information (each symbol): rows, and those examinable on every required window (gold / BTC) | Not eligible (gold / BTC) |
|---|---|---|---|---|---|---|---|---|
| ST | 76 | 68 | 6 | 76 | 68 | 6 | — | 2 / 2 |
| PPST | 73 | 62 | 6 | 73 | 62 | 6 | — | 5 / 5 |
| RMI | 69 | 66 | 2 | 71 | 66 | 2 | — | 1 / 3 |
| PS | 82 | 58 | 16 | 82 | 72 | 2 | — | 8 / 8 |
| PMAX | 76 | 62 | 6 | 76 | 62 | 6 | — | 8 / 8 |
| SMB | 71 | 66 | 2 | 71 | 66 | 2 | — | 3 / 3 |
| VST | 90 | 0 | — | 92 | 0 | — | 80 rows; 76 / 54 examinable | 10 / 12 |
| AT | 76 | 70 | 2 | 78 | 70 | 2 | — | 4 / 6 |
| COMBO | 59 | 26 | 0 | 59 | 26 | 0 | 2 rows (VST with HF200); 2 / 2 examinable | 31 / 31 |
| **Total** | **672** | **478** | **40** | **678** | **492** | **26** | 82 rows; 78 / 56 examinable | **72 / 78** |

- "Selectable" means eligible, not VST information, and examinable on every required window (3.5: its series, its
  matched Supertrend row and the data rule). The rows that are not examinable are the E200-on-1D rows, the E200-1D rows
  and, on gold, PS's 1D rows that read its labels (SNP, SNP-M, SNP-A and SNP-AA; not SNP-X, which needs 79 D1 bars,
  3.5). `DATA.md`'s counts can change these numbers. The rule decides, not this table; a change is logged before
  `grid` (2.4, part 2).
- VST information is a status of the licence (7.2). Whether such a row is examinable is shown separately: of the 80
  VST information rows of each symbol's VST family, the 4 that read E200 on 1D are not examinable on a required window,
  and on BTC also the 22 1H rows that read VST's line (VS-T's 14, and VS-C's, VS-F's, VS-E's and VS-G's two each),
  because of the zero-volume run inside `e1` (3.5, Part 3).
- The 56 claim-market rows come on top: 1,350 rows on gold and BTC and **1,406 rows in all.**
- `grid` checks these counts per module, symbol, family and status, and stops when a module gives other numbers.

## 7. Selection, the exam and multiple testing

### 7.1 Families

ST, PPST, RMI, PS, PMAX, SMB, VST, AT and COMBO. A row's family is its script's, unless it reads a second
script's indicator as a filter or an exit (AG, XAT), our own filter HF200 (5.3), or one of study 2's tools (C7);
those are COMBO.

### 7.2 The status of a row

| Status | Meaning |
|---|---|
| selectable | eligible, and examinable on every window its symbol must pass (gold `e1` and `e2`; BTC `e1`) |
| VST information | a VST row, or one of the two COMBO rows that trade VST's signal with HF200, that would be eligible but for the licence. Whether it is examinable is shown separately. It qualifies by the same rules, and the examinable ones are ranked by the same rules. The best examinable qualifier is the **VST information champion**: it is frozen and examined with the champions, but it is never a finalist and never proposed for a bot |
| not examinable | eligible but not examinable on a required window (3.5: its series, its matched row, or the data rule). Scored and reported, never selected |
| not eligible | sensitivities, controls marked so, VS-P, C7 and the claim-market rows. Scored and reported, never selected |

### 7.3 Qualification

A row qualifies when all six hold. Each is computed on one continuous run of the named window; the costs are as stated.
1. net(`d`) > 0 at ×1.0 and at ×1.5;
2. trades(`dv`) ≥ 30 on 1H and 4H, or ≥ 15 on 1D, and trades(`d`) at least half of that (≥ 15, or ≥ 8 on 1D), counted
   at ×1.0. Rule 3 is measured on `d` alone, so a P/DD(`d`) of 1 or more must not rest on a handful of `d` trades;
3. P/DD(`d`) ≥ 1.0, and at least 50% of `d`'s calendar quarters are positive. Both thresholds are inclusive. A P/DD
   that does not exist (no drawdown) fails, as in study 1;
4. net(`v`) > 0 at ×1.0;
5. net_ex5(`dv`) > 0 at ×1.0: profitable without its five best trades (the video's check 4). It is in $ on purpose, as
   rules 1, 4 and 6 are, so that every rule reads the same account. The video's check is in R, and in $ the five best
   trades cluster where gold's price is highest, so `r_ex5` > 0 is reported beside it;
6. net(`dv`) > 0 at ×2.0: profitable with the costs doubled (the video's check 5).

Rules 1-4 are study 2's four, on these windows; rule 2 adds the minimum within `d`, because study 2 measured its
minimum on the same window as its P/DD. Rules 5 and 6 are the video's checks 4 and 5 (reading 11). Its check 2 (both
halves) is rules 1 and 4. Its checks 1 (200 trades) and 3 (most markets) pool many markets; they are reported for the
claims (claim 16), not used here.

### 7.4 Ranking, champions and finalists

- **The ranking metric** is P/DD over `dv` at ×1.0 (reading 12). Ties go to P/DD over `d`, then to the id, ascending
  (Python's `str` comparison, by code point). A missing P/DD sorts last. R per trade and R per year are reported beside
  it.
- **Champions.** Per symbol and family, the selectable qualifier with the highest rank. A family with no selectable
  qualifier has no champion; its answer is "none". The VST information champion is chosen the same way among the VST
  information rows (VST's own and the two VST-signal HF200 rows) that qualify and are examinable.
- **Finalists: three per symbol.** These are the champions with the highest rank, VST's excluded, with at most one per
  signal script. A COMBO row counts as the script whose signal it trades: PMAX with AG-PPST counts as PMAX, and SMB
  with XAT counts as SMB. A champion whose script already has a finalist is skipped for the next one. With fewer than
  three such champions there are fewer finalists. The finalists get the accounts, the page and the "should it go to a
  bot" discussion.
- `select` writes `CANDIDATES.md`: every qualifier, every champion with its role, and the would-be finalists.

### 7.5 The freeze

1. **An independent re-derivation.** Before the freeze, agents that do not use the harness's execution code
   re-execute every would-be champion's decisions with their own fill-and-exit code, as study 2's `REDERIVATION.md`
   did. They compare every trade and every score on `d`, `v` and `dv` at ×1.0, ×1.5 and ×2.0. Another agent
   re-derives the selection from the result files. Any difference stops the freeze until it is explained and fixed in
   `DEVIATIONS.md`.
2. **The look-ahead checks.** Before the freeze, `run`'s markets already end at 2026-11-13, so recomputing `v` or `dv`
   on markets cut there would rerun identical inputs. The checks therefore cut each market at the end of the window
   they check, as study 2's D12 did, and require the same text in every result column:
   - **at `freeze`**, each would-be champion's `d` and `cw-a` rows are recomputed on markets cut at 2024-01-01, and its
     `cw` and `cw-b` rows on markets cut at 2026-11-01. These rows decide qualification rules 1 and 3 and the claims;
   - **at the exam**, before any exam row is used, each champion's exam rows are recomputed on markets cut at that
     window's end (at the end of each of its runs, if the data rule splits it; 3.7): gold's `e0` at 2017-01-01, `e2` at
     2018-11-13 and `e1` at 2021-01-01; BTC's `e0` at 2018-11-13 and `e1` at 2021-01-01. Unless it is switched off
     (`--no-recheck`), the same is done for every row, for the base rate;
   - **also at the exam**, every champion's `d`, `v` and `dv` rows, and (unless switched off) every row's, are
     recomputed on the data to the data end. This covers `v` and `dv`, which end at the cut of `run` itself;
   - a champion that fails any of these is "void (look-ahead)".

   **D12's caveat holds.** A cut at a window's end cannot see a rule that peeks one bar ahead: the decision at the
   window's last bar fills after the window. So the rule modules have a truncation test of their own (each rule's
   entry and exit masks at bar t are unchanged when the bars after t are removed, on synthetic markets and at sampled
   bars of the real ones), besides 5.6's for the ports. The stub tests (9.1) include a one-bar-peek row, which they
   show the window cuts miss and the truncation test catches, and a several-bar-peek row, which the window cuts catch.
3. **Code identity.** `FINALISTS.md` lists every champion and finalist with its exact rule in words and its id. It
   records:
   - the git blob ids of every file a result depends on: `tradeiq2_market.py`, `tradeiq3_market.py`,
     `tradeiq2_filters.py`, `tradeiq3_filters.py`, every `tradeiq3_ind_*.py`, the study-2 ports used, every
     `tradeiq3_rules_*.py`, `tradeiq_market.py`, `tradeiq_ind.py`, `tradeiq.py`, `external.py`, `balke.py`, `config.py`
     and `store.py`. The driver's blob is recorded, not required, as in study 2;
   - the private helpers of studies 1 and 2 that the shim calls (its allow-list, 4.1);
   - the interpreter and library versions: Python, numpy, pandas and numba (study 2's D13), which the bit-for-bit
     reconciliation and the independent re-derivation depend on;
   - the data identity: the store spans and the Binance files' sha256.

   `run_info.csv` records the same. `freeze` refuses when any of them differ from the run's record. `exam` and
   `accounts` refuse other result code, other versions and other inputs, unless `--allow-code-change`; then the
   differences are recorded in `exam_info.csv` and `EXAM.md` (study 2's D13).
4. **The freeze itself.** `FINALISTS.md` and its sha256 are written before any sealed window is computed for anything.
   Round 2 freezes on its own (its PREREG). The sealed windows open only when both are frozen (3.3, 3.6).

### 7.6 The exam

Every champion, the VST information champion included, takes the exam on every window it is examinable on (3.5: its
series, its matched row and the data rule). Each window gets two legs, at ×1.0:
- **The absolute leg:** net > 0 and P/DD ≥ 0.5 over the window (study 2's rule). A P/DD that does not exist (no
  drawdown) fails the leg, as it fails qualification rule 3.
- **The relative leg:** the champion's R14 per year ≥ the R14 per year of its **matched Supertrend row** on the same
  window. The matched row is ST|tf|side|F0|X0|S2: ST under the video's protocol, on the same symbol, timeframe and
  sides, with no filter.
  - R14 (4.4) is used because rows measure their own R in different units: an SP row's R on its plan stop would make
    "beats Supertrend" depend on the size of its stop, not on its signal. For S2 and S0 rows R14 is their R.
  - R per year is used rather than R per trade because R per trade rewards trading less: VST is 12.9× ST per trade but
    about 1.5× per year. R14 per trade is reported beside it.
  - A window with no trades has R14 per year 0.
- **The matched row must be examinable too.** A row's words on a window need the row and its matched Supertrend row to
  be examinable there (3.5). Otherwise the word is "not examinable (matched row's warm-up)", and the row is left out of
  that window's base rate.

**The four verdict words** for each window:
- "passes": both legs hold;
- "beats Supertrend, but loses": the relative leg only;
- "makes money, but no better than Supertrend": the absolute leg only;
- "fails": neither.

When the champion is its own matched row, the relative leg is empty, and its words are "passes" or "fails" by the
absolute leg alone.

**What the legs do.** The relative leg keeps a trending window from passing everything; it does not keep a ranging
window from failing everything (3.2). On gold's `e2`, known to be hard for trend rules, the words are expected to be
decided mainly by the absolute leg. The two legs stay joined unless the owner picks another rule for `e2` before `run`
(1.4, question 10).

**What must pass.** A gold champion **passes the exam** when it gets "passes" on `e1` and on `e2`. A BTC champion
passes when it gets "passes" on `e1`. `e0` and the forward re-scores are information-weighted (reading 13; 3.1). They
get the same words, and they never turn a pass into a fail or the reverse. A required window that the data rule makes
"not examinable (data)" cannot be passed (3.7). The claim tables on `e1` and the transfer check (7.10) are information
or information-weighted, as 3.1 says.

**Labels beside the words.** None of them changes a word or the pass rule; `RESULTS.md` reads each verdict with them.
- **"Not a clean test"** on `e1`, on gold and on BTC, for the rows whose signal or filter was scored there before (11,
  item 1): every 4H row of the ST family (ST, ST-SAR, and ST-PINE as a close relative); every 1H row with STH, which
  reads the 4H Supertrend direction; and the AG-ST COMBO rows. The relative leg of every 4H row on `e1` compares with
  ST's own 4H row, so its baseline is partly known there too. These rows still have to pass `e1`. `RESULTS.md` says
  that a BTC pass by an ST-family row rests on an unclean window, since `e1` is BTC's only required exam.
- **"Soft leak (idea)"** on `e1` (11, item 11): on BTC, the rows with F1, F2-4H, F2-1D, E200-4H, E200-1D or STH (C1 and
  C2 cite study 1's 2019-2022 BTC results); on gold, the LO rows (C8 cites the bots' experience on gold).
- **"Thin"**, for a pass on a window that holds fewer trades than the qualification minimum pro-rated to the window's
  length: 30 (15 on 1D) × the window's years ÷ `dv`'s 5.86 years. The minimum is then 10.9 trades (5.5 on 1D) on
  `e1`, 9.5 (4.8) on `e2`, 3.9 (1.9) on gold's `e0`, 3.2 (1.6) on BTC's, and 1.3 (0.6) on `fwd-1`.
- **The window's length**, beside the words of `e0` (0.62-0.75 years) and of `fwd-1` (0.25 years): P/DD ≥ 0.5 is not
  scaled by length, so it is a much stricter bar on a short window than on `e1` or `e2`.
- **Costs**, as information: each champion's exam result also gross of spread (4.3), so that a fail caused by BTC's wide
  2018-2019 spreads can be seen.
- **The data**, as information: each verdict also without the trades that span a hole of more than an hour or hold a
  flagged bar (3.7).

**The forward windows and the demo.** The forward windows are the only fully clean test, so they bear on the
recommendation even though they cannot change a verdict. A finalist proposed for a demo whose `fwd-1` or `fwd-2` word
is "fails" or "beats Supertrend, but loses" has that word reported first in the re-score's report and in `RESULTS.md`'s
recommendation, which then says that the only clean test went against it.

### 7.7 Buy-and-hold and the base rate

- **Buy-and-hold beside every verdict.** Each verdict shows buy-and-hold of 0.01 lot over the same window (net, max
  drawdown, P/DD) and the exposure-matched buy-and-hold: the champion's time in the market × buy-and-hold's net (study
  1's DEVIATIONS 28). `RESULTS.md` calls a pass evidence of an edge over holding the market only if the champion's P/DD
  is also above buy-and-hold's. Otherwise it says that the pass does not tell the two apart.
- **The base rate** (information). After the verdicts, the same two legs and words, the relative leg in R14, are
  computed for every row on every exam window it is examinable on. For each symbol and window, the shares of each word
  are reported: among all rows, the selectable rows, the VST information rows, the not-eligible rows, the qualifiers,
  the champions and the finalists, and for buy-and-hold (its absolute leg). The shares are computed over the examinable
  rows only.
- **Does the selection carry out of sample?** Per symbol and window, the share of qualifiers that pass is set against
  the share of selectable rows that do not qualify and pass. That comparison, not any single champion's pass, is the
  test of whether the `dv` selection carries out of sample. `RESULTS.md` also reads the champions' passes against the
  rate expected with no edge at all (7.8).

### 7.8 Power: what an exam can show

These are the expected 4H trades per symbol, from the video's pooled rates (its trades ÷ 64.15 market-years, 8.1).
Gold and BTC may differ.

| Script | The video's trades a year | `dv` | `e1` | `e2` (gold) | `e0` gold / BTC | The video's mean R per trade | Standard error of the mean in `e1`, at least |
|---|---|---|---|---|---|---|---|
| ST | 47 | 276 | 101 | 88 | 35 / 29 | 0.11 | 0.15 |
| PPST | 30 | 177 | 64 | 56 | 23 / 19 | 0.23 | 0.24 |
| RMI | 28 | 167 | 61 | 53 | 21 / 18 | 0.26 | 0.27 |
| PS | 31 | 182 | 66 | 58 | 23 / 19 | 0.29 | 0.25 |
| PMAX | 21 | 125 | 46 | 40 | 16 / 13 | 0.37 | 0.34 |
| SMB | 15 | 88 | 32 | 28 | 11 / 9 | 0.47 | 0.52 |
| VST | 5 | 31 | 11 | 10 | 4 / 3 | 1.38 | 1.52 |

- In one exam window the standard error of R per trade is as large as the edge itself. **The exam can catch a gross
  failure. It cannot rank the six, nor tell 0.1R from 0.3R.** `RESULTS.md` says so wherever it reports a verdict.
- VST on 4H has about 31 trades in `dv`, at the minimum of 30, and about 10 per exam window. This is why its 1H rows
  are run. On BTC its 1H rows that read volume cannot sit `e1` (3.5, Part 3), so BTC's VST information champion, if
  any, is a 4H or 1D row or a 1H VS-H row.
- 1D rows trade about a sixth as often as 4H rows. A 1D champion may have only 5-15 trades in `e1`.

**The power of the pass rule.** A reviewer's rough Monte Carlo, under the video's own figures and no market data:
i.i.d. trades with the video's win rates, mean winners and mean R per trade; the matched Supertrend row drawn on its
own at the video's edge; `e1` of 2.13 years and `e2` of 1.87. The share of draws in which one window "passes" (both
legs):

| | ST | PPST | RMI | PS | PMAX | SMB |
|---|---|---|---|---|---|---|
| `e1`, with the video's edge | 0.39 | 0.45 | 0.47 | 0.52 | 0.49 | 0.44 |
| `e1`, with no edge | 0.23 | 0.23 | 0.23 | 0.24 | 0.22 | 0.24 |
| `e2`, with the video's edge | 0.38 | 0.45 | 0.46 | 0.50 | 0.48 | 0.43 |

- Gold's `e1` and `e2` together pass about 15-26% of the time with the video's edge, and about 5% with none.
- About nine BTC champions sit `e1` (eight families and the VST information champion). With no edge at all, about two
  of them are expected to pass it.
- So `RESULTS.md` reads the champions' passes against that null rate (about one window in four; about one gold
  champion in twenty for both of gold's windows), against the base rate's comparison of qualifiers with non-qualifying
  selectable rows (7.7), and with the "thin" label (7.6). A single pass is weak evidence. A pass rate of the
  qualifiers well above that of the non-qualifiers is the test this exam can make.

### 7.9 Multiple testing (reading 24)

Per symbol, on the weekly P/L of the `dv` runs at ×1.0 (weeks from Saturday 00:00 UTC):
- **SPA.** Hansen's SPA p-value over every row run on the symbol (`tradeiq.bootstrap_pvalues`, which reproduces
  `silver.spa_test`): studentised, stationary bootstrap, a mean block of 8 weeks, 5,000 resamples, seed 20261128, the
  benchmark flat. White's Reality Check p-value comes from the same resamples. Both are repeated over the selectable
  rows only, for information.
- **SPA against Supertrend** (information). The flat benchmark asks whether some row makes money; the study's question
  is whether the scripts beat Supertrend. So the same SPA, with the same settings, is also run on each row's weekly
  P/L minus its matched Supertrend row's (the same symbol, timeframe and sides; both 0.01 lot, so the difference is in
  $).
- **The deflated Sharpe ratio** (`silver.dsr`, `silver.expected_max_sr`) for the row with the highest `dv` weekly
  Sharpe and for each finalist. It uses the raw (not annualised) weekly Sharpe, as study 1's DEVIATIONS 26 did, not
  the annualised score column of 4.6. N is every row run on the symbol, and the variance (ddof 1) of their raw weekly
  Sharpe ratios is used. The null variance 1 / (T − 1) is reported too. The row's own skewness and kurtosis are used.
- **The cumulative count.** `RESULTS.md` states how many rules and designs have been run on XAUUSDm and BTCUSDm, each
  count read from its study's own files: studies 1-3 (about 2,600 rows), the ladder study (the ladder alone: 2,661),
  FINAL10, this study (1,350 rows on the two symbols) and round 2 (at most 245 variants). Other searches on the
  same two markets are not counted row by row (`improve/`, `balke/`, `optimise/`, `sweeps/`, `levers/`, `robustness/`,
  `candidates/`), so the total is a lower bound, and `RESULTS.md` says so and lists them. It reports the deflated
  Sharpe of this study's best row at that N with the null variance, for information. This is the fourth study of its
  kind on the same two markets.

### 7.10 Secondary checks (information-weighted)

**The transfer check.**
- After both freezes and the exam, every champion (the VST information champion included) runs unchanged on XAGUSDm,
  AUDUSDm, NZDUSDm, USDCADm, USDCHFm and US30m, over `tr` (2021-01-01 to 2026-11-13), at ×1.0 and ×2.0, in R.
- On a market where the champion's warm-up does not fit by 2021-01-01 (US30m, whose data start in 2020-06), its
  window starts at the first calendar-quarter start at which it fits (3.5). The data rule (3.7) applies to `tr`.
- A champion **generalises** when its total R is above 0 at ×1.0 and at ×2.0 on at least 4 of the 6 markets (4 of 5
  where US30m cannot be examined).
- The matched Supertrend row's R14 per year is shown beside the champion's on each market.
- PS's rows use each market's tick (6.4). The flagged bars of 3.7 are kept: USDCHFm's spike of 2023-12-25 lies inside
  `tr`. Each market's verdict is also shown without the trades that hold a flagged bar, as information.
- **`tr` is out of sample only for this study's selection.** The markets' 2018-2026 path, and how trend-following
  systems did there, are known: the multisymbol study scored both Turtles on XAGUSDm and the FX majors over 2018-11-13
  to 2026-11-13 and the basket designs over 2021-11-13 to 2026-11-13, and the Balke study scored US30m from 2020-07-01
  (11, item 12). Silver is also not a clean test for the classic Supertrend (11, item 1); ST-family champions' silver
  row is marked so.

**Placebo entries.**
- For every champion, on `dv` and on each exam window it sits (on the window's runs, 3.7), 1,000 placebo sets are
  drawn.
- A set has one placebo trade per real trade. Each takes a decision bar drawn uniformly from the bars of the window at
  which the row could have entered (the next M1 open lies inside the window and ATR(14) exists). It keeps the real
  trade's side.
- **Its stop mirrors the row's stop rule**, as study 2's Wyckoff placebo matched the stop distance in ATR:
  - S2 rows: 2 × ATR(14) of the drawn bar;
  - S0 rows (ST-SAR, PP-SAR, PMAX-SAR, RMI-ST): no stop;
  - SP rows (SNP-M, SMB-X1): the real trade's initial risk as a multiple of its decision bar's ATR(14), times the drawn
    bar's ATR(14). The plan's targets and step stops are not mirrored; the time exit stands in for them, so for SP rows
    p tests the timing with the initial risk and the holding time matched.
- It exits after the same number of signal bars as the real trade was held (from its decision bar to the bar in which
  it exited), or at its stop, or at the window's end. The time exit has `close_gap` False (harness reading 15): after a
  weekend or a hole it fills at the reopen, as the real trades' signal exits do.
- Each placebo trade is executed alone by the harness, and overlaps are allowed.
- The statistic is total R14 at ×1.0 (4.4), the same unit for the real trades and the placebo's. p = (1 + the number of
  sets with total R14 ≥ the row's) / 1,001.
- The draws are seeded with `numpy.random.default_rng([20261128, crc32(row id), crc32(window)])`, where crc32 is
  `zlib.crc32` of the UTF-8 bytes of the row id and of the window's name.

### 7.11 Accounts (reading 26)

- **The focus rows:** every champion (the VST information champion included), every finalist, and each family's best
  row: its champion, or else its examinable eligible row with the highest rank, marked "not qualifying". VST has no
  eligible row, so its best row is its VST information champion, or else its examinable VST information row with the
  highest rank, marked "not qualifying".
  - **Windows:** `full`, `e1`, `e2` (gold), `e0` (where examinable), `fwd` (and later `fwd-1` and `fwd-2`), and the
    page's `8y`, `5y`, `new` and `1y`.
  - **Costs:** ×1.0 and ×1.5, with ×2.0 for information.
- **Every other gold and BTC row** gets the page windows' accounts at ×1.0, as study 2 did (its D17): `5y` and `1y`,
  and `8y` and `new` only after both studies' exams. They feed the study page (9.1), which shows every row's curve and
  metrics.
- **Beside them:** buy-and-hold of 0.01 lot, the finalists of studies 1-3, and the bots' designs over the same spans
  where their published runs exist (FINAL10's and the comparison page's data).
- **The claims** get R-based tables per market (`CLAIMS.md`).
- **The comparison page export** uses contract v2 with its `sample` column:
  - "in": `d`, `v`, `dv`, `cw`, `5y` and `1y`;
  - "out": `e1` (= `new`), `e2`, `e0` and the forward windows;
  - "mixed": `full` and `8y`.
- **The page's pre-2021 gate.** No study-4 row with a pre-2021 window is exported before both studies' exams have run
  (3.6). The main page gets the focus rows; the study page gets every row, within the page's 11.6 MB budget (the
  all-row curves only on the study page).

### 7.12 The comparisons behind questions 2 and 3

Questions 2 and 3, and `RESULTS.md`'s tables of the filters, the controls and the combinations, are answered by pairs
of rows. Studies 1 and 2 had to add these readings later (study 1's DEVIATIONS 30, written after its review had counted
the net wins; study 2's D22-D23). Here they are fixed before any result.
- **A pair** is two rows of the same symbol and timeframe with every token the same except the one compared:
  - **a filter against no filter:** each row with a filter against the same row with F0. This covers the video's
    filters, STH (C2), and ADX20 and D50 cross-applied (C4);
  - **the EMA against the SMA (C1):** E200 against F1, E200-4H against F2-4H, E200-1D against F2-1D;
  - **the controls** against their script's main rule with the same tokens: RMI-R against RMI, AT-R against AT and VS-H
    against VS-T (does volume help?); SNP-X against SNP (does the checklist help?); SMB-CH against SMB (does smart
    money beat a channel?); every PPST row against the ST row of the same tokens (do pivots help?); every PMAX row
    against the ST row of the same tokens (does the EMA cross help?);
  - **volume on breakouts (C5):** SMB with VOL against SMB with F0;
  - **the exits (C6):** each XT2, XT3, XBE and XTL row against the X0 row of the same filter; SNP-M and SMB-X1 against
    their script's F0 × X0 × S2 row;
  - **the combinations against the scripts alone:** each AG or HF200 row against its signal script's row with F0, and
    against its row with K (the script's video filter), of the same side; each HF200 row also against the row with E200
    (C3: another 200-bar average); each XAT row against its script's X0 row; the C7 rows against their script's F0 or
    X0 row;
  - **long only (C8):** each LO row against the LS row with the same tokens.
- **A win** is strictly more net at ×1.0, and separately a strictly higher P/DD. A P/DD that does not exist is neither
  a win nor a loss, and such a pair is left out of that score's count. Each is counted in `d` and in `v` separately.
  R14 per year is shown beside them.
- **The words** (study 1's DEVIATIONS 30): the first row's token "helps" when it wins more than half of its pairs on
  both scores in both halves; it "does not help" when it wins at most half on both scores in both halves; otherwise it
  is "mixed". For C1, "helps" reads "the EMA does better than the SMA". The words are given per symbol, per timeframe
  and per script.
- `dv` is shown for information. After both freezes, the same counts on `e1` and on gold's `e2` are information.
- Rows are paired whatever their status: sensitivity and not-eligible rows are paired too. No comparison feeds a
  selection.

## 8. The claims

### 8.1 How a claim is graded (`survey/SURVEY.md` 3.5; reading 10)

- **Window and markets.** The claims are a replication on the video's own window, `cw` (2021-01-01 to 2026-11-01),
  per market. They are not an exam: the video selected on those data. Each of its pooled figures becomes, on gold and
  on BTC, a check of the same direction and of a similar size. The claim markets are information only. After both
  freezes the same table on `e1` is information.
- **Rows.** V(s) is s|4H|LS|F0|X0|S2, the video's row. K(s) is the video's filter row. V1H(s) is s|1H|LS|F0|X0|S2.
  VLO(s) is s|4H|LO|F0|X0|S2. These are S2 rows, so their R is their R14 (4.4). Costs are ×1.0 unless ×2.0 is named.
  Where ×2.0 is named, the verdict uses the ×2.0 run, and the fixed-trade ×2 figure and `x2_same` are shown beside
  it (4.3).
- **Statistics, all in R.**
  - R per trade (mean R) and total R.
  - R per year = total R ÷ the window's length in years (4.6). `cw` has 2,130 days, which is 5.832 years.
  - PF = gross R won ÷ gross R lost (`pf_r`).
  - Win rate = the share of trades with R > 0. Mean winner = the mean R of winners; mean loser = the mean R of losers.
  - The halves are `cw-a` and `cw-b`, each its own run.
  - A trade's calendar year is the year of its exit. Holding time is exit fill − entry fill.
  - **One market-year figure throughout.** The video's pooled counts become counts per market-year: its figure ÷
    64.15 (11 markets × 5.832 years). Ours is the count on `cw` ÷ 5.832.
  - Trades per week = trades on `cw` ÷ (`cw`'s days ÷ 7); trades per month = trades on `cw` ÷ (`cw`'s days ÷ 30.4375).
- **Tolerance classes.**

| Class | A part holds when |
|---|---|
| F, a figure | ours is within ±25% of the video's figure (\|ours ÷ the video's − 1\| ≤ 0.25) and, where the figure has a boundary, on the same side of it as the video's: 1 for a PF or a ratio of two positive quantities, 0 for an amount of R, 0.5 for a share the video states as "more than half" or "less than half". Counts, rates and other shares have no boundary. A part that does not hold, but whose 95% interval (below) contains the video's figure, is **"consistent (within noise)"** |
| B, a bound or a range the video states ("above 1.7", "between 1.4 and 2.8", "two or three a month") | ours lies inside it, not widened |
| D, a direction ("more", "fewer", "loses", "makes money", "beats") | the strict inequality holds; where the row writes ≤ or ≥ ("no better than", claim 10), that inequality |
| Z, flat, nothing, break-even | a period's R is **flat or negative** when it is at most 0.25 × the row's R per year on `cw` (pro-rated to the period) if that is positive, and at most 0 if it is not. It is **flat** when its absolute value is at most 0.25 × the absolute R per year, pro-rated. The shorts are **about break-even or worse** when R(shorts) ≤ 0.25 × R(longs), if R(longs) > 0; otherwise the part cannot be tested. A PF is **about nothing** when it lies in [0.9, 1.1], and **just above water** in (1.0, 1.1]. Two halves are **about the same** when the larger PF ÷ the smaller ≤ 1.25 |
| O, an ordering (claim 13) | Spearman's rank correlation of ours with the video's order is above 0 |
| M, "most" | at least 4 of the 6 (of the six scripts); "all six" is 6 of 6; "most" of any other set is more than half. The count is over all six: a script whose part cannot be tested counts as not holding, and the number of such scripts is reported |
| E, an episode | 8.3 |
| C, a count or a code statement | as stated in the row |

- **Why "consistent (within noise)".** ±25% is much narrower than the sampling error of R-based figures on one market. A
  reviewer's Monte Carlo (i.i.d. trades under the video's own figures) took the video's pooled figure as exactly true
  on our market: ±25% would then say "holds" on `cw` only 17-23% of the time for R per trade and R per year (ST, PPST,
  SMB, VST), and 31-74% of the time for PF. So every F figure is shown with its 95% interval, fixed now, before any
  claim is computed:
  - for a figure computed from the trades' values (R per trade, R per year, PF, win rate, mean winner or loser, a
    share, a ratio of two rows): the percentile interval of 2,000 bootstrap resamples of the trades. Each row's trades
    are resampled on their own, seeded with `numpy.random.default_rng([20261129, crc32(row id), crc32(window)])`
    (crc32 of the UTF-8 bytes, `zlib.crc32`; a seed apart from the placebo's of 7.10);
  - for a count (trades, events or flips a year): the exact Poisson 95% interval of the count.
- **A ratio or a share with no positive denominator.** A part that divides by a quantity that is not above 0 on that
  market, window and cost "cannot be tested here (denominator not above 0)". The signs are known only once the claims
  are computed, so the reading is fixed now. It concerns the cost shares of claims 7 and 37 (R at ×1.0), the shares of
  total R in claims 8, 38, 40, 56(a) and 61, the ratio of R per trade in claim 10 (V's), the ratios to ST's R per trade
  in claims 13 and 61, and claim 14's ratios (ST's R per year, as that row already says). Where a direction survives, it
  is tested as a D part that compares the two quantities directly, and that part stays testable (claims 10, 13 and 61
  in 8.2).
- **Verdict words:** "holds", "consistent (within noise)", "does not hold", "cannot be tested here" (with the reason).
  A claim with several parts gets a word per part and market. On a market, the claim:
  - "holds" when every testable part holds;
  - "holds or is consistent (within noise)" when every testable part holds or is consistent, and at least one is only
    consistent;
  - "does not hold" when no testable part holds or is consistent;
  - "holds in part" otherwise, with the parts listed.

### 8.2 The claims, one by one (`survey/transcript.md` section 4)

**Supertrend, the baseline (claims 1-12)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 1 | It makes money, barely: about 0.1R a trade | V(ST) | R per trade: F (0.1) | G, B |
| 2 | Seven trades in ten lose (about 30% winners) | V(ST) | win rate: F (30%) | G, B |
| 3 | PF 1.17, and 5R a year per market | V(ST) | PF: F (1.17); R per year: F (5) | G, B |
| 4 | Its mean winner is 2.5R | V(ST) | mean winner: F (2.5) | G, B |
| 5 | Four in ten trades are losers closed within two days | V(ST) | `early_losers`: F (40%) | G, B |
| 6 | About one trade a week on every market | V(ST) | trades per week (`cw`'s days ÷ 7): F (0.90, the video's implied rate) | G, B |
| 7 | Doubling the costs removes more than half its profit: 55%, from 5R to 2.3R a year | V(ST) at ×1.0 and ×2.0 | 1 − R(×2.0) ÷ R(×1.0): F (0.55, boundary 0.5); R per year at ×2.0: F (2.3). Our costs carry no financing (4.3) | G, B |
| 8 | Without its five best trades it made 48R of about 320R | V(ST) | the share of total R in the five best trades: F (85%); R without them > 0: D | G, B |
| 9 | On 1H the same signals lose: PF 0.98 (4H: 1.17) | V1H(ST), V(ST) | PF(1H): F (0.98, below 1); PF(1H) < PF(4H): D; R per trade(1H) < R per trade(4H): D | G, B |
| 10 | The EMA200 almost halves the trades, lifts PF from 1.17 to 1.33 and almost doubles R per trade. Filtered, Supertrend is "a fair tool", but its 1.33 is what the first three of the six made with no filter, and the next three are further ahead (chapter 9; `SURVEY.md` 1.3) | K(ST), V(ST); V(PPST), V(RMI), V(PS); V(PMAX), V(SMB), V(VST) | trades(K) ÷ trades(V) in [0.375, 0.625]: B ("about half", study 1's DEVIATIONS 31); PF(K) > PF(V): D; PF(K): F (1.33); R per trade(K) ÷ R per trade(V): F (2.0); R per trade(K) > R per trade(V): D. "No better than the first three": PF(K(ST)) ≤ the median PF of V(PPST), V(RMI) and V(PS): D. "The next three are further ahead": PF(K(ST)) < the PF of each of V(PMAX), V(SMB) and V(VST): D, three parts | G, B |
| 11 | Supertrend made nothing in 2025 | V(ST) | R of 2025: Z (flat or negative) | G, B |
| 12 | The video's example episodes | V(ST) | E (8.3): (a) BTC, January 2023; (b) gold, March 2023; (c) BTC, June 2022; (d) USDJPYm, September 2021, as information. XRP 2022, BNB 2023, ETH 2025 and BNB 2025 cannot be tested here | G, B; info |

**The six together (claims 13-22)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 13 | Each of the six makes more R per trade than ST: PPST 2.2×, RMI 2.5×, PS 2.7×, PMAX 3.4×, SMB 4.4×, VST 12.9×, in that order | V(six), V(ST) | R per trade(s) > R per trade(ST): D, six parts; each ratio: F (the video's figure, boundary 1), six parts, testable only where ST's R per trade is above 0 (8.1); the order: O, Spearman's rank correlation of the six scripts' R per trade themselves (not the ratios) with the video's order | G, B |
| 14 | Per year they make about 1.5 times ST's R; with costs doubled, more than 2 times | V(six), V(ST) at ×1.0 and ×2.0 | the median of the six ratios of R per year at ×1.0: F (1.5); the median at ×2.0 > 2: B. Cannot be tested on a market where ST's R per year at that cost is not above 0 | G, B |
| 15 | Each wins less often than ST, but has a bigger mean winner | V(six), V(ST) | win rate < ST's: D, all six; mean winner > ST's: D, all six | G, B |
| 16 | Each passes the video's five checks | V(six) | per market, for each of the six: R > 0 in `cw-a` and in `cw-b`; R without the five best > 0; R at ×2.0 > 0 (all D). The claim holds on a market when all six pass all three. Pooled over gold and BTC, as information: at least 37 trades (200 × 2 / 11) and R > 0 on both markets | G, B |
| 17 | On the coins each has PF above 1.7; on gold their PFs lie between 1.4 and 2.8 | V(six) | BTC: PF > 1.7, B, all six; gold: PF in [1.4, 2.8], B, all six. The count is reported | G (gold part), B (coins part) |
| 18 | Forex is flat (five of the six make about nothing; VST 2.27), and the indexes lose (five of the six; PS just above water) | V(six) on EURUSDm, GBPUSDm, USDJPYm (pooled: their trades together) and USTECm | FX: the five other than VST about nothing, Z; VST's pooled FX PF: F (2.27). USTECm: the five other than PS PF < 1, D; PS just above water, Z | info |
| 19 | Longs carry all six; on five of them the shorts are about break-even or worse (VST is the exception) | V(six) | R(longs) > R(shorts): D, all six; the five other than VST about break-even or worse: Z | G, B |
| 20 | 2025 was flat or negative for most of the six | V(six) | R of 2025 flat or negative (Z) for at least 4 of 6 (M) | G, B |
| 21 | They mostly catch the same big moves | V(six) | for each script, how many of its five best trades (by R) overlap, for at least half of the shorter holding interval, one of the five best trades of another of the six. The claim holds when that number is at least 3 for at least 4 of the six (M) | G, B |
| 22 | They win about one trade in four, and ten losses in a row will happen | V(six) | the median of the six win rates: F (25%); the longest losing streak ≥ 10: B, all six | G, B |

**PPST (claims 23-27)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 23 | 1,935 trades (a third fewer than ST), 27% winners, PF 1.34, 7R a year (4.9 at ×2), mean winner 3.4R | V(PPST), V(ST) | trades per market-year: F (30.2); trades ÷ ST's: F (0.64); win rate: F (27%); PF: F (1.34); R per year: F (7); at ×2.0: F (4.9); mean winner: F (3.4) | G, B |
| 24 | Its best markets are Solana (2.6) and BNB (2); it loses on the S&P 500, the NASDAQ, EURUSD and GBPUSD | V(PPST) | PF < 1 on USTECm, EURUSDm and GBPUSDm, each: D. Solana, BNB and the S&P 500 cannot be tested here | info |
| 25 | With the EMA200: PF 1.47 in both halves, and 9 of 11 markets profitable | K(PPST) | PF in `cw-a` and in `cw-b`: F (1.47) each. The markets part cannot be tested per market; R > 0 on gold and BTC is reported | G, B |
| 26 | One fast candle does not move the line; it moves only when the swings move | the PPST port, 4H, `cw` | the share of bars on which TSL changes while no pivot is confirmed on that bar and the trend does not flip. The literal claim holds only at 0 (C). It is expected not to hold, because the line carries an ATR term that changes every bar. The practical version is claim 23's trade ratio | G, B |
| 27 | Gold 4H, March 2023: one buy, no flip, +6.3R while ST took seven trades. BTC, October 2026: a buy stopped within a day | V(PPST), V(ST) | E (8.3) | G, B |

**RMI (claims 28-35)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 28 | 1,822 trades, 26% winners, PF 1.37, 7.5R a year, two or three trades a month, 5.3R a year at ×2 | V(RMI) | trades per market-year: F (28.4); win rate: F (26%); PF: F (1.37); R per year: F (7.5); trades per month: B, [2, 3]; R per year at ×2.0: F (5.3) | G, B |
| 29 | It held in both halves: PF 1.48 in the older half; the newer half below 1.37 | V(RMI) | PF(`cw-a`): F (1.48); PF(`cw-b`) < PF(`cw`): D, and PF(`cw-b`) > 1: B | G, B |
| 30 | Two best trades on coins; Solana and BNB above 2; gold 1.45; the S&P 500 at 0.64, so keep it off stock indexes | V(RMI) | gold PF: F (1.45); USTECm PF < 1: D, information. The coins and the S&P 500 cannot be tested here | G; info |
| 31 | 2022 cost it 72R and 2025 another 59R, across the 11 markets | V(RMI) | R of 2022 < 0 and R of 2025 < 0: D (the video's amounts are pooled) | G, B |
| 32 | ADX above 20 on the signal candle: PF 1.43, about the same in both halves | K(RMI) | PF: F (1.43); the halves about the same: Z | G, B |
| 33 | "Don't add another oscillator": trend strength helps more than an oscillator | RMI with ADX20 and with O50, 4H, LS | PF(ADX20) > PF(O50): D. The same on 1H and 1D as information | G, B |
| 34 | Its sell needs a real fall, so it sells late and winners run | V(RMI), V(ST) | median holding time > ST's: D; mean winner > ST's: D | G, B |
| 35 | BNB, October 2023 and October 2026 | — | cannot be tested here (no BNB) | — |

**Precision Sniper (claims 36-42)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 36 | 9R a year, the best of the six; 1,987 trades, 26% winners, PF 1.42, 6.5R a year at ×2 | V(PS), V(six) | R per year: F (9), and the highest of the six: D; trades per market-year: F (31.0); win rate: F (26%); PF: F (1.42); R per year at ×2.0: F (6.5) | G, B |
| 37 | Doubling the costs takes only 27% of its profit (ST: 55%) | V(PS), V(ST) at ×1.0 and ×2.0 | PS's share removed: F (0.27, boundary 0.5); PS's share < ST's: D | G, B |
| 38 | Without its five best trades, still almost 300R across the 11 markets (ST: 48R) | V(PS), V(ST) | R without the five best > 0: D; the share of R kept without the five best, PS's > ST's: D | G, B |
| 39 | The widest: 9 of 11 markets, gold 1.6, and the only one of the six above water on the NASDAQ | V(PS), V(six) | gold PF: F (1.6); USTECm: PS's PF > 1, D, and the highest of the six, D (information) | G; info |
| 40 | Longs made nearly all of its profit; shorts only broke even; its worst run was 20 losses in a row (XRP) | V(PS) | R(longs) ≥ 0.75 × total R: B ("nearly all"); shorts about break-even (\|R(shorts)\| ≤ 0.25 × R(longs)): Z; the longest streak is reported (XRP cannot be tested) | G, B |
| 41 | The EMA200 lifts PF from 1.42 to 1.59, with 10 of 11 markets profitable | K(PS), V(PS) | PF(K) > PF(V): D; PF(K): F (1.59) | G, B |
| 42 | Gold, October 2026: a long on a Friday, stopped on the Monday. ETH, February 2025: one short, +5.1R | V(PS) | the gold episode: E (8.3); ETH cannot be tested here | G |

**PMAX (claims 43-49)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 43 | 1,369 trades (less than half of ST's), 26% winners, PF 1.49, almost 8R a year from about two trades a month, 5.9R at ×2 | V(PMAX), V(ST) | trades per market-year: F (21.3); trades ÷ ST's < 0.5: B, and F (0.45); win rate: F (26%); PF: F (1.49); R per year: F (7.8); trades per month: F (2.0); R per year at ×2.0: F (5.9) | G, B |
| 44 | All five coins and gold made money; Bitcoin 1.8 | V(PMAX) | BTC PF: F (1.8); gold PF > 1: D | G, B |
| 45 | The shorts lost; the older half 1.81 against 1.2; 2025 was a losing year | V(PMAX) | R(shorts) < 0: D; PF(`cw-a`): F (1.81); PF(`cw-b`): F (1.2); PF(`cw-a`) > PF(`cw-b`): D; R of 2025 < 0: D | G, B |
| 46 | Trade only the buys; a sell label means close and wait | VLO(PMAX), V(PMAX) | R per year(LO) > R per year(LS): D; PF(LO) > PF(LS): D | G, B |
| 47 | When the signal agrees with the daily EMA50, PF 1.63, and the newer half improves the most, to 1.53 | K7, VLO(PMAX) | PF(K7): F (1.63); PF(K7, `cw-b`): F (1.53); PF(K7, `cw-b`) − PF(VLO, `cw-b`) > PF(K7, `cw-a`) − PF(VLO, `cw-a`): D | G, B |
| 48 | One wild candle cannot flip it: it flips less than ST | the PMAX and ST ports, 4H, `cw` | events per year: PMAX's < ST's: D | G, B |
| 49 | USDJPY, September 2021: one buy, +8.2R (ST −2R). Solana, September 2026: a buy stopped a day later | V(PMAX) on USDJPYm | the USDJPY episode: E (8.3), information. Solana cannot be tested here | info |

**SMB (claims 50-57)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 50 | 965 trades (less than a third of ST's), PF 1.58, 7R a year from about one trade a month, 5.3R at ×2 | V(SMB), V(ST) | trades per market-year: F (15.0); trades ÷ ST's < 1/3: B, and F (0.32); PF: F (1.58); R per year: F (7); trades per month: F (1.0); R per year at ×2.0: F (5.3) | G, B |
| 51 | 20% winners, but the mean winner is more than six times the mean loser | V(SMB) | win rate: F (20%); mean winner ÷ \|mean loser\| > 6: B | G, B |
| 52 | Solana 3.3, gold 2.8, XRP and BNB above 2; the worst of the six on GBPUSD and both indexes | V(SMB), V(six) | gold PF: F (2.8); on GBPUSDm and on USTECm SMB's PF is the lowest of the six: D, information | G; info |
| 53 | Its longest losing streak was 26 trades, on BNB, across a whole year | V(SMB) | the longest streak and its span are reported, with no verdict (BNB cannot be tested) | G, B (information) |
| 54 | ADX above 20 lifts PF from 1.58 to 1.65 | K(SMB), V(SMB) | PF(K) > PF(V): D; PF(K): F (1.65) | G, B |
| 55 | Inside a range it prints nothing where ST flips; its signals come about four days late | V(SMB); the ST and SMB ports, 4H, `cw` | (a) a whipsaw stretch is a run of 20 consecutive 4H bars that holds 3 or more ST events; overlapping runs are merged into one stretch. SMB prints no event in more than half of the stretches: M. (b) The median number of 4H bars from the broken swing's bar to the event bar ≥ 25: C, settled by the code (a swing is confirmed 25 bars after it and cannot break on its own confirmation bar, so the delay is at least 26); the median is reported | G, B |
| 56 | "Take every signal": you cannot know which one will be the big one | V(SMB) | (a) the five best trades carry more than half of total R: B; (b) in 1,000 random-skip draws (each event kept with probability 0.5, seeded with `numpy.random.default_rng([20261128, crc32(row id), draw])`, crc32 of the row id's UTF-8 bytes; executed by the harness), more than 5% of the draws end with total R ≤ 0: B. A skip gates the entry only: a skipped event still closes an open position of the other side, as a filter does (reading 3) | G, B |
| 57 | BTC 4H, June 2022: one short at $27,550, covered 26 days later at $22,130, +4.5R; the long after it was stopped | V(SMB) | E (8.3) | B |

**VST (claims 58-65)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 58 | On BTC 4H the line flipped 246 times, and only 49 flips printed a triangle | the VST port, BTC 4H, `cw`, Binance volume (Exness tick volume as information) | flips: F (246); triangles: F (49); triangles ÷ flips: F (0.20) | B |
| 59 | 339 trades (about five a year per market), 19% winners, a mean winner of almost 12R, PF 2.56, about 7R a year, 9 of 11 markets | V(VST) | trades per market-year: F (5.3); win rate: F (19%); mean winner: F (11.9); PF: F (2.56); R per year: F (7.27) | G, B |
| 60 | Its sells made money too | V(VST) | R(shorts) > 0: D | G, B |
| 61 | One trade is 42% of all it made; without it, VST is 7.5× ST per trade | V(VST), V(ST) | the best trade's share of total R: F (0.42), testable where total R > 0; R per trade without the best trade ÷ ST's R per trade: F (7.5), testable where ST's R per trade > 0; R per trade without the best trade > ST's R per trade: D | G, B |
| 62 | On gold it lost 20 times in a row over three years, and 2024 was flat | V(VST) | gold: the longest streak: F (20); its span in years: F (3); R of 2024: Z (flat). The same figures on BTC are information | G (BTC: information) |
| 63 | The EMA200 lifts PF from 2.56 to 2.79 | K(VST), V(VST) | PF(K) > PF(V): D; PF(K): F (2.79) | G, B |
| 64 | The one for forex: USDJPY 3.3, EURUSD almost 3; 2.27 across forex | V(VST) on USDJPYm, EURUSDm, GBPUSDm | USDJPYm PF: F (3.3); EURUSDm PF: F (3.0); the three pairs pooled: F (2.27) | info |
| 65 | BNB, May to October 2025: one buy held 176 days, +49R | — | cannot be tested here (no BNB) | — |

**The video's advice (claims 66-68)**

| # | The video's claim | Rows | Test | Markets |
|---|---|---|---|---|
| 66 | Pair one script with one filter from another family; a second trend line adds nothing ("they'll just agree") | 4H, LS and LO. The two-trend-line rows are the AG rows and the base set's 4H STH rows. The HF200 rows are not among them: the side of a 200-bar Hull average is another moving-average filter, like E200, not a Supertrend-type line (C3). Each is paired with its signal script's F0 row and with its E200, ADX20 and D50 rows of the same side | (a) "adds nothing": a two-trend-line row's PF is at most its F0 row's PF, for more than half of the two-trend-line rows; (b) "another family is better": over every pair of a two-trend-line row with one of the same script's E200, ADX20 and D50 rows, the other-family row has the higher PF in more than half of the pairs | G, B |
| 67 | Exit on the opposite signal, "not before": no target beats a target | 4H, F0, LS and LO. X0 against XT2 and XT3 for ST and the six, and against SNP-M (PS) and SMB-X1 (SMB) | X0's R14 per year > the other row's in more than half of the pairs. R14 (4.4), because SNP-M's and SMB-X1's own R is measured on their plan stops | G, B |
| 68 | Trade it on 4H; below 4H is worse | V(six), V1H(six) | PF(4H) > PF(1H) for at least 4 of the six (M) | G, B |

### 8.3 The episodes

The video's prices come from its feed and its 4H session boundaries, not ours. So these check the ports on our feed as
much as the scripts. Prices are matched within ±2% (gold, BTC) or ±0.5% (FX). Holding times within ±25%. R within
±25% or ±1R, whichever is wider. "Entry decision" is the signal bar's close.

| Episode | Row | Holds when |
|---|---|---|
| 12(a) BTC, January 2023 | V(ST) | a long with its entry decision on 2023-01-01 to 2023-01-15, its fill near $16,860, held about 26 days, its exit fill near $22,800, R about 30 |
| 12(b) gold, March 2023 | V(ST) | a long with its entry decision in March 2023 and R about 6.8. The trades whose entry decision falls within the 35 days after that long's entry decision, the long excluded, number 6 ± 1, none with R > 0. The summed R of that long and those trades is about 1.6 |
| 12(c) BTC, June 2022 | V(ST) | the trades with entry decisions in June 2022 number 5 ± 1, all with R < 0, summing to about −3.7R |
| 12(d) USDJPYm, September 2021 (information) | V(ST) on USDJPYm | the trades with entry decisions from 2021-09-01 to 2021-10-13 number 6 ± 1, at least 4 with R < 0, summing to about −2R |
| 27(a) gold, March 2023 | V(PPST), V(ST) | a long with its entry decision in March 2023, its fill near $1,863, held about 35 days, its exit fill near $1,995, R about 6.3. V(ST) has 7 ± 1 trades with entry decisions inside that long's holding interval |
| 27(b) BTC, October 2026 | V(PPST) | a long with its entry decision in October 2026 that ends at its stop less than 24 hours after its fill |
| 42 gold, October 2026 | V(PS) | a long whose entry decision falls on a Friday of October 2026 and that ends at its stop on the following Monday |
| 49 USDJPYm, September 2021 (information) | V(PMAX) on USDJPYm | a long with its entry decision from 2021-09-01 to 2021-10-08, its fill near 110.4, held about 35 days, its exit fill near 113.6, R about 8.2. The next trade is a short that ends at its stop |
| 57 BTC, June 2022 | V(SMB) | a short with its entry decision in June 2022, its fill near $27,550, held about 26 days, its exit fill near $22,130, R about 4.5. The next trade is a long that ends at its stop |

### 8.4 Settled by the code (no data needed; the porting notes confirm each)

- **ST.** A line 3 ATR from the candle middle that only rises in an uptrend and flips on a close through it: true.
- **PPST.** A centre through the pivots with the band 3 ATR from it: true. "One fast candle does not move it" is true
  of the centre, not of the line (claim 26).
- **RMI.** The average of RSI and MFI; a buy on a cross above 66 while a fast EMA rises; a sell below 30: true. The sell
  also needs the EMA to fall, and the fast EMA is EMA(5).
- **PS (version 2.3.0).** A 13/34 cross on 4H under Auto, then a checklist: true. But the RSI is only a veto on
  extremes, the MACD factor is its acceleration, and three factors the video does not name are added (the trend
  slope, a structure break, the VWAP).
- **PMAX.** It flips when an EMA crosses the line: true. The EMA is of hl2, not of the close.
- **SMB.** Swings of 25 bars each side; a signal on a close beyond the last swing; nothing in a range: true. The
  "dashed line" to the breaking candle is solid; the target lines are dashed (a trivial slip).
- **VST.** A volume-weighted Supertrend with a nearest-neighbours label; a triangle only on a flip with full agreement;
  the circles are not the signal: true.

### 8.5 Not testable here

- Claims 35 and 65 (BNB); the Solana half of claim 49.
- The other markets' parts of claims 12 (XRP, BNB ×2, ETH), 24 (Solana, BNB, the S&P 500), 30 (the coins, the
  S&P 500), 39 (Solana, XRP), 40 (XRP), 42 (ETH), 52 (Solana, XRP, BNB) and 53 (BNB).
- The pooled market counts: "9 of 11 markets" in claims 25, 39 and 59, and "10 of 11" in claim 41. They need the
  video's 11 markets; we have two eligible ones. R > 0 on gold and BTC is reported beside them.
- The S&P 500 half of claim 18 (we have no US500; USTECm stands in for the NASDAQ only).
- The other coins of claim 44: Solana's 2.65, Ethereum's 2.1, and "all five coins" (we have BTC only).
- The 86,000 boosts; that 51 other indicators were tested and six passed; the publication dates; the five private
  TradeIQ MAX indicators; the presenter's backtest sheet.

## 9. Deliverables and the order of work

### 9.1 Deliverables

- **`RESULTS.md`:** the answer in plain English. It covers each script against Supertrend, the filters against F0,
  E200 against F1, the controls, the two-trend-line test, our combinations against the scripts alone (all with the
  words of 7.12), the champions and finalists with their exam verdicts and labels (7.6), buy-and-hold and the base rate
  (7.7), the reading of the passes against the null rate (7.8), the claims' verdicts, the transfer check, multiple
  testing with the cumulative count, the comparison with studies 1-3, round 2 and the bots, and the caveats (power,
  7.8; the soft leaks and unclean windows, 11).
- **`STUDY.md`:** what each script computes, what the video says about it, and the porting notes in brief.
- **`DATA.md` (two parts, 2.4), `porting/<key>.md` (one per script, keys of 1.1), `CANDIDATES.md`, `REDERIVATION.md`,
  `FINALISTS.md` (+ `.sha256`), `EXAM.md`, `CLAIMS.md`, `DEVIATIONS.md`.**
- **CSVs** of every row and window, the trades, the quarters and weeks, the account curves; PNG graphs; `index.html`.
- **The comparison page** (`backtest_results/compare/`): this study as source `tradeiq_supertrend`, with its windows,
  its pre-2021 gate (7.11) and the page's palette and budget. The main page gets the champions, finalists and each
  family's best row. The study page gets every row: its metrics on every window it was scored on, and its accounts on
  the page windows (7.11). It is published as a private page.
- **Code.** Every new file uses the `tradeiq3_` prefix: a `tradeiq2_ind_*` file would change study 2's code identity
  and stop its exam and accounts.
  - `backtesting/research/tradeiq3_market.py`: the shim (the guard, the windows, `load3` and `TMarket3`, the guarded
    entry points of 4.1, `scores3`, `Context3`).
  - `backtesting/research/tradeiq3_filters.py`: the filters of 5.3. Study 2's names are handed to
    `tradeiq2_filters.allow` unchanged.
  - `backtesting/research/tradeiq3_ind_<key>.py`, each with the built-ins it needs (5.6), and
    `tests/tradeiq3_oracle_<key>.py`; `tests/test_tradeiq3_ind_<key>_a.py`, `_b.py` and the reconciliation
    `tests/test_tradeiq3_ind_<key>.py`. The keys are those of 1.1.
  - `backtesting/research/tradeiq3_rules_<key>.py`, `tradeiq3_rules_common.py` (`signal_exec`: the video's protocol
    for every script) and `tradeiq3_rules_combo.py`. Each rule module keeps study 2's contract: `variants(symbol)`,
    `build(variant, ctx)`, and optional `describe`, `warm` and the claim extras.
  - `backtesting/research/tradeiq3.py`: the driver, with `grid`, `run`, `select`, `freeze`, `exam`, `accounts`,
    `claims`, `transfer` and `report`. Its modules are the eight keys of 1.1 and `combo`.
  - Tests for the shim (its guard, its equivalence test and the static test of 3.3), the filters, the rule modules and
    the driver, with study 2's stub pattern: synthetic markets, an oracle row that must win, and look-ahead rows the
    checks must leave out (a one-bar peek and a several-bar peek, 7.5).
  - `tradeiq2_market.py` (985bdb9), `tradeiq2_filters.py` (6b148d5), `bot_filters.py` (c764f39) and every other frozen
    file are imported and never edited.

### 9.2 The order of work

1. Freeze this plan (sha256), commit and push. The port work of 11, item 9, ended at about 02:55 IST, before this step;
   it was not stopped. From here until both freezes, no other agent prints anything about bars outside `dv`, except
   `DATA.md`'s counts, spans and checks (2.4; steps 3 and 6), round 2's `BUILD.md` (its data checks, bar counts and
   merge checks; its PREREG 4.2 and 4.4), and whether a test or an assertion passed (3.4; 6.7; 11, item 9).
2. The shim (4.1): its tables, guard, loader and guarded entry points, with its tests, the equivalence test and the
   static test (3.3). A draft exists (11, item 6); it is reviewed against this plan as frozen.
3. `DATA.md`, part 1 (2.4), through the shim's `load3` and the store's metadata: the spans, the data rule's counts and
   decisions (3.7), the zero-volume runs, the flagged bars, the bar counts, the Binance check, and the spread
   diagnostic on `d`, `v` and `dv`.
4. The filters and their tests. A draft exists (11, item 6); it is reviewed against this plan as frozen.
5. **The ports, PS first** (it is the biggest port, 1.4 question 9). Eight drafts exist already (5.6). Each script is
   ported twice, each port with the built-ins it needs (5.6), and reconciled bit for bit on `load3`'s bars, with
   `porting/<key>.md`. If PS slips, the other scripts go on, and PS joins before `grid`.
6. `DATA.md`, part 2 (2.4): the first valid bars, the merge checks with both offsets, the zero-volume merge checks, and
   every row's examinability. A difference from 6.12 is logged before `grid`.
7. The rule modules, `signal_exec`, the combinations and the claim extras, with their tests (the truncation test and
   the look-ahead stubs of 7.5 included). `grid` counts against 6.12. A draft of `tradeiq3_rules_common.py` exists
   (11, item 6); it is reviewed against this plan as frozen.
8. **The rules review.** Reviewers check the rule modules against this plan and the harness, look-ahead first, and a
   skeptic tries to refute each serious finding. Every reading and every fix is logged in `DEVIATIONS.md` before `run`.
   A fix to a port that round 2 has already read follows 3.6.
9. `grid`; then the `DEVIATIONS.md` entries of 11, items 6 and 9: by kind, what the drafts of item 6 printed about bars
   outside `dv` before this plan's freeze, what the port work wrote about them after about 02:20 IST, and the hygiene
   pass (11, item 9); then `run` (every row on `d`, `v`, `dv`, `cw`, `cw-a` and `cw-b` at the three costs; the claim
   markets on `cw`), `select`, and `CANDIDATES.md`.
10. The independent re-derivation (7.5), then `freeze`, with its look-ahead checks on markets cut at 2024-01-01 and
    2026-11-01.
11. Wait until round 2 is frozen too (3.6).
12. `exam` (`e1`, `e2`, `e0`, `fwd`; the cut-market checks first; the base rate; the recheck on data to the data end;
    the spread diagnostic of the sealed windows), then `accounts`, `claims`, `transfer`, the placebo checks and
    `report`: `EXAM.md`, `CLAIMS.md`, `RESULTS.md`, `STUDY.md`.
13. The comparison page, the study page and the PNGs, then the publish.
14. The forward re-scores at the fixed dates (3.1), each logged in `DEVIATIONS.md` before it runs, with fresh klines and
    their check (2.3).

Light compute throughout: one symbol at a time, at most 2 workers, and never at the same time as round 2's BTC runs
(3.6). Commit and push at each checkpoint (the owner's rule of 28 Nov 2026).

## 10. The readings (`survey/SURVEY.md` 7.2), adopted with their proposed defaults

The numbers are those of `SURVEY.md` 7.2. Its reading 23 (Hull Suite) is void, because the script is not tested (6.9).

| # | Reading | The default adopted | Where |
|---|---|---|---|
| 1 | The stop's ATR | 2 × `ta.atr(14)` (Wilder) of the signal timeframe at the signal close, measured from the fill. The script's own ATR is a sensitivity (SA) | 4.2, 4.5 |
| 2 | Same-side signals | ignored while in a trade. After a stop, flat until the next signal of either side. AT's and SMB's repeated labels and PS's RE labels count as signals | 4.2, 6.4, 6.6, 6.8 |
| 3 | A filter and the exit | filters gate entries only; a blocked opposite signal still exits | 4.2, 5.5 |
| 4 | E200 | an EMA(200) of the close, seeded with the first value. F1 and F2 (SMA200) run beside it | 5.3 |
| 5 | ADX20 | study 2's DMI port at the signal bar's close, ADX strictly above 20; ≥ 20 is a sensitivity | 5.3 |
| 6 | D50 | the decision close against the EMA(50) of the last closed 1D bar; readings (b) and (c) are sensitivities | 5.3, 6.5 |
| 7 | STH | the Supertrend (10, 3) direction of the last closed higher bar (`htf_at`) | 5.3 |
| 8 | Volume | gold tick volume; BTC Binance BTCUSDT; Exness tick volume for BTC as a sensitivity row in every script that reads volume | 2.3 |
| 9 | The halves | `d` to 2024-01-01, then `v` | 3.1 |
| 10 | The claims | the video's window, 2021-01-01 to 2026-11-01, per market, with the tolerances of 8.1 | 8 |
| 11 | Qualification | study 2's four rules, plus net above 0 without the five best trades (in $; `r_ex5` reported), plus net above 0 at ×2 costs. Minimum trades over `dv`: 30 on 1H and 4H, 15 on 1D, and at least half of that within `d` | 7.3 |
| 12 | The selection metric | P/DD over `dv`; R per trade and R per year reported | 7.4 |
| 13 | The exam | the absolute and relative legs, the relative one in R14 per year against the matched Supertrend row. Gold: `e1` and `e2`. BTC: `e1`. `e0` and the forward window are information-weighted | 7.6 |
| 14 | Pivot ties | strict on both sides; the porting notes give counts under the three alternatives | 5.6, 6.2, 6.6 |
| 15 | EMA seeds | the first value; the effect of an SMA seed is measured | 5.2 |
| 16 | Bars | UTC 4H and 1D boundaries. TradingView's gold session is a disclosed difference | 2.2, 11 |
| 17 | PS | the Auto preset (4H Swing, 1H Default, 1D Swing without the VWAP); evidence v2; volume as reading 8; the VWAP on the calendar UTC day of the bar's open, gold's Sunday stub a day of its own; the start date at the data start (1.4, question 8); RE labels are signals; the tick of each market, 10^−digits (0.001 gold, 0.01 BTC; the others in 6.4) | 6.4 |
| 18 | VST | triangles only, held to the opposite triangle or the stop; ties go stably to the more recent bar; the reference WMA; check every 10-bar window for zero volume over the spans of the windows a row is scored on, with "not examinable (data)" only on a window whose span holds a bar of such a run (3.5, Part 3) | 6.7 |
| 19 | RMI | the EMA(5) seeded with the first value; the BUY is a strict cross; the SELL is a level test | 6.3 |
| 20 | AT | the true range is na on bar 0; the ATR is an SMA; the closed forms of the labels and of the Confirmed alarm (spec steps 9-10) | 6.8 |
| 21 | PMAX | assert invariant I1 (the labels are the flips); the source is hl2 | 6.5 |
| 22 | SMB | the pivot update runs before the break test; a newer swing replaces the old level; the range window leaves out the swing bar | 6.6 |
| 24 | Multiple testing | SPA and the deflated Sharpe (on the raw weekly Sharpe) over every row of study 4, per symbol; SPA against the matched Supertrend row, as information; the cumulative count across studies 1-4, FINAL10 and the ladder in `RESULTS.md`, as a lower bound; round 2 counts rounds 1 and 2 together, per base | 7.9 |
| 25 | Disclosures | the list in section 11 | 11 |
| 26 | Accounts | the $2,000 unit-rule accounts for the champions, finalists and each family's best row over `full`, the exam windows and the comparison page's windows; every other row over the page windows at ×1.0; R-based per-market tables for the claims | 7.11 |

Further readings are fixed here because studies 2 and 3 had to add them later, or because the plan's review found
them open:
- the window edges, when exits start, tightening, one position and the reversal at the same M1 open (4.1, 4.2);
- the shim's guarded entry points instead of study 2's, and their equivalence test (4.1);
- no way around the guard: the static test and the runtime tests (3.3);
- a candidate with no ATR opens nothing (4.2);
- what the ×2.0 copy changes, and the fixed-trade ×2 figure (4.3);
- R for rows without a stop, and R14, the one comparison unit (4.4);
- XTL's and XAT's first level, and XAT's wrong-side level (4.5);
- `early_losers` and the other score columns (4.6);
- the data rule: holes, short quarters, trades across holes, flagged bars (3.7);
- the zero-volume span, and the merge check with two offsets and the exit flags (3.5);
- the matched row's examinability (3.5, 7.6);
- the exam's labels: not clean, soft leak, thin, the window's length, gross of spread (7.6);
- the base rate's test of the selection, and the null rate (7.7, 7.8);
- the comparisons, their pairs, wins and words (7.12);
- the accounts of every row and VST's best row (7.11);
- a value that does not exist allows neither side, and comparisons are strict (5.2);
- the warm-up rule and examinability (3.5);
- the joint sealing and the abandonment rule (3.3, 3.6);
- the qualification's inclusive thresholds and ties (7.3, 7.4);
- every champion takes the exam (7.6);
- the claims' counting rules: one market-year figure, trades per month, a ratio with no positive denominator, the M
  class over all six, the bootstrap intervals and "consistent (within noise)" (8.1);
- the code identity with the interpreter and library versions, and the look-ahead checks on markets cut at each
  window's end (7.5);
- the page's `sample` column (7.11);
- multiple testing's block, resamples and seed (7.9);
- the transfer and placebo checks, the placebo's stop mirroring the row's, and the seeds' encoding (7.10);
- the deadlines for a later change of the owner's decisions: question 5's before any VST result, and question 2's,
  for round 2's filter list, before round 2's first Development run (1.4);
- no common module of built-ins: each port writes its own (5.6);
- the port work, which ended before the freeze, its hygiene pass, and what may be printed about bars outside `dv` until
  both freezes (3.4; 11, item 9).

## 11. Disclosures (`survey/SURVEY.md` 5.6)

1. **The classic Supertrend has been scored before** (`survey/infra.md` F6). Its H4 (10, 3) direction was scored from
   2018-11-13 as FINAL10's hybrids on gold ("V3-lite + H4 Supertrend filter") and BTC ("Supertrend + bot votes"), as
   the ladder study's basket gate, and standalone on silver (the silver study, H4 (10, 3.0) and (10, 4.0)). So it is
   not a clean test anywhere from 2018-11-13 on, on gold, BTC or silver. The video's standalone protocol has never been
   run on any of them.
   - On FINAL10's "new" window, which is `e1`, "Supertrend + bot votes" made +$142 on BTC (PF 1.59, return / drawdown
     0.93), and "V3-lite + H4 Supertrend filter" lost 13.0% on gold on FINAL10's M1-bar model (it made 13.2% on ticks,
     as the bot runs it). So the matched Supertrend row, the relative leg's own baseline, is partly known on `e1`.
   - The rows this touches, and their label "not a clean test" on `e1`, are listed in 7.6. They still have to pass.
     Since `e1` is BTC's only required exam, a BTC pass by an ST-family row rests on an unclean window.
2. **Studies 1-3 scored other rules on `e1` and `e2`, and FINAL10 scored its designs on `e1`.** The market path there
   is known: gold flat, then rallying; BTC's 2019 rebound, its 2020 crash and its rally. Gold's 2016 and BTC's
   2018-01-01 to 2018-11-13 were warm-up only in every earlier study, so `e0` has never been scored by any study. Its
   market path is broadly known: gold's 2016 rise and fall, BTC's 2018 fall.
3. **The survey read the exam results and base rates of studies 2 and 3.**
   - Study 2: on gold, 63% of all rows passed its hold-out and 13% its Early window; only a 4H HA-MANAGED M2 row passed
     both.
   - Study 3: only gold Top 2 with SLOPE100-D1 or MSD-D1 passed its T1 and T2.
   - These were used only to disclose, and to keep C7's partners and round 2's stacked bases out of the clean exams.
   - The relative leg (7.6) was designed knowing study 2's base rates. It keeps a trending window from passing
     everything, not a ranging one from failing everything (3.2).
   - No rule or filter of this plan was chosen because of studies 2 and 3's exam results. Study 1's results did enter
     the reasons for C1 and C2, and the bots' results on gold (FINAL10's windows, which hold `e1`) the reason for C8
     (item 11).
4. **The ladder PREREG states that every year from 2016 to 2026 was "read" by earlier studies.** That is a blanket
   statement. The windows above that no study scored are the slivers of `e0`.
5. **C7's partners and round 2's stacked bases were chosen knowing T1 and T2 results.** They are not eligible here
   (6.10), and they are information-weighted in round 2.
6. **While writing this plan,**
   - the store's folders were listed, and one `meta.json` was printed: USDJPYm 2017-11, a warm-up month of an
     information market, holding that month's bid range and spreads;
   - the sha256 of the ten source files was computed;
   - study 2's `DEVIATIONS.md` and `EXAM.md`, and study 3's `FINALISTS.md`, `RESULTS.md` and `DEVIATIONS.md`, were
     read;
   - the plan's review read FINAL10's `results.csv` rows of the two Supertrend hybrids (item 1),
     `improve/external_strategies.md`, the multisymbol study's report and the Balke study's windows (item 12), and the
     port drafts' scratch logs (item 9), SMB's statistics table included. It ran two Monte Carlo sketches on the video's
     own figures, with no market data (7.8, 8.1);
   - the plan's final check listed the open times of BTC's Binance 1h klines from 2018-01-01 to 2026-11-13, with no
     volume and no price: 120 hours without a kline in 27 runs, three of them ten hours or longer and one holding a
     00:00 UTC hour (2.3);
   - other agents began drafts of steps that come after the freeze (9.2), from this plan's text as it then stood: the
     shim (`tradeiq3_market.py`, with `tests/test_tradeiq3_market.py` and the static test
     `tests/test_tradeiq3_static.py`), the filters (`tradeiq3_filters.py`, with `tests/test_tradeiq3_filters.py` and
     scratch checks) and the shared rule module (`tradeiq3_rules_common.py`, with
     `tests/test_tradeiq3_rules_common.py`). Round 2's `bot_filters2.py` was drafted then too (its PREREG 12, item 7).
     As their files show, their tests and checks have run on synthetic markets only, and no rule of this study was run
     on market data. Their briefs forbid printing anything about real bars before 2021-01-01; their final reports are
     checked for it, and the result is logged in `DEVIATIONS.md` before `run`. The shim's real-bar equivalence test
     waits for this plan's sha256; it then runs on gold's and BTC's bars of 2021-01-01 to 2024-01-01 only and reports
     pass or fail. The drafts are reviewed against this plan as frozen (9.2, steps 2, 4 and 7). Anything they printed
     about bars outside `dv` before the freeze is listed by kind in `DEVIATIONS.md` before `run` (9.2, step 9);
   - the plan's last revisions, for the freeze, read the port work's scratch logs and JSON files, its porting notes and
     the ports' docstrings and tests, to list by kind what they hold (item 9), and the drafts above with their scratch
     checks, to see what they load. They copied no value of a sealed window into this plan.
7. **Differences from TradingView that remain.**
   - Our 4H and 1D bars are on UTC boundaries; TradingView's gold may follow the 17:00 New York session.
   - BTC's volume is Binance's, not the feed's tick volume.
   - The scripts start at our data start, not at TradingView's chart start.
   - The PS and VST files may not be the versions the presenter ran (PS 2.3.0's default evidence is not the
     presenter's spoken list; VST's file is a later revision).
   - The video's costs include financing; ours do not. Its doubled costs leave its trades as they are; our ×2.0 copy
     can change them (4.3).
8. **VST's licence is non-commercial.** Its rows are research and information only (6.7).
9. **The port drafts, and what they printed or wrote about bars outside `dv`** (5.6).
   - **The work.** While this plan was written, port A and port B of ST, PPST, RMI, PS, PMAX, SMB, VST and AT were
     drafted in the working tree with their tests, before the shim existed and under the keys of 1.1, and reconciled
     with each other (workflow `wf_4426aa80-815`). Its brief allowed indicator values and event counts on any bar up to
     2026-11-13, the sealed windows included, and forbade any trade, profit or loss. It ended at about 02:55 IST on 29
     Nov 2026, before this plan was frozen, and it was not stopped.
   - **What it loaded.** Gold's and BTC's M1 bars with study 2's `load(symbol, end="2026-11-13")`, from the data start
     (gold 2016-01-03, BTC 2018-01-01) to 2026-11-13, with BTC's Binance volume and, for the scripts that read volume,
     its Exness tick volume. Nothing at or after 2026-11-13 was loaded, and no claim or transfer market.
   - **What it printed or wrote about bars outside `dv`, by kind, as of the freeze.** No value is given here. Each kind
     is per symbol and timeframe, over the whole span from the data start, unless a narrower span is named:
     - the bars themselves: the 1H, 4H and 1D bid bars with their times and volumes, cached in scratch files for some
       scratch runs; and, per series, the bar count, the first bar's time and the last close;
     - event counts: ST's flips, also split before and after 2021-01-01; PPST's pivots, flips, bars with both pivots
       and bars with crossed bands; RMI's buy and sell events; PMAX's flips and price crosses, and its flips under
       each of the script's other moving averages; SMB's swings, events and CHoCH labels, and the spans from swing to
       event; AT's raw crossings, labels, Confirmed alarms, repeated labels and closes across the line (the flag XAX
       reads), and on BTC the labels that Binance and tick volume share; VST's zero-volume windows and bars, and the
       bars on which its series are na; PS's candidates, labels, RE labels, "already open" drops, cross accepts, gate
       codes and evidence scores from the script's start date 2020-01-01, and its labels and RE labels from the data
       start;
     - what each reading alternative changes: the events it moves, adds or removes, the bars on which a series
       differs, and the first and last bar it changes, with their dates (many in the warm-up, some inside `e0`, `e1`
       and `e2`). For some readings also the bar, side and date of each moved event: ST's rounding and band readings
       on gold 1H; RMI's readings on the RSI seed, the division and the sell test; PMAX's "var" and "true" readings on
       BTC 1D, and the years of the flips that its 2-decimal reading moves on gold 1H; AT's na-division and
       running-sum readings on BTC 1H; SMB's tie and order readings on 1H, with the swing's value, the close and the
       level on those bars; and SMB's "extreme" reading on gold 4H, with the levels of its first events, and the
       swing, the levels and the close on the first bars where it keeps a level the script replaced;
     - start effects: the first flip, label or event of each series, with its bar and date (most lie in the warm-up
       before the hard floors, some 1D ones inside `e0`); the bar from which another start, seed or warm-up reading
       gives the same values as the script's, and the last bar at which it differs, with its date (some inside `e0`,
       `e1` or `e2`); PPST's charts started on 2019-01-01, 2020-07-01 and 2020-12-01; the last bar at which PS's runs
       from the data start and from 2020-01-01 differ; AT's merge bars for starts 7 days, 182 days and one year after
       the data start;
     - other lines against ST's: a scratch transcription of TradingView's `ta.supertrend` (ST-PINE's line) and VS-H's
       line, each compared with ST's line over the whole span: the flips not shared, with their bars, the bar from
       which the directions agree, and VS-H's whole-span flip counts;
     - how close the data come to the tests: exact ties (a close on a band or a level, equal pivots or swings, an MFI
       or a label on its threshold) and the smallest distance from a close or an average to a level, in USD and in
       ATR; the largest change a reading makes to a level;
     - degenerate bars and shares: how many bars have a money flow of 0 in RMI's or AT's MFI (an MFI of 100 or 0, or
       na where both flows are 0, BTC 1H's hours without a kline included), how many have a high equal to their low,
       and how many have a mixed VST vote; and, over the whole span, the share of bars on which RMI's band takes its
       ATR term and, for gold 4H, the share of bars on which SMB's levels are armed, with the median distance from
       the close to them;
     - zero volume: BTC's 1H runs of ten or more hours without volume, with their dates (2.3), and VST's values and
       closes around the February 2018 outage, which lies before every window;
     - SMB's own statistics table on both symbols and all three timeframes: the script's three target "win rates",
       and its counters (signals, and hits of TP1, TP2 and TP3) under the defaults and under each reading
       alternative. The spec calls them biased by look-ahead and not trade results (`survey/spec_smb.md`, trap 9).
       They are still outcome-adjacent: they count how often price reached SMB's target levels after its signals, the
       levels SMB-X1 and SMB-X3 trade, over a span that holds `e0`, `e1` and `e2`. PS's RE labels and "already open"
       drops are outcome-adjacent too: they depend on whether the script's internal model trade reached its stop or
       its targets. So is a count, printed per series for the runs from the data start and from 2020-01-01, of the
       early `dv` bars (before the first `dv` label) on which a model trade opened before 2021 is still open;
     - checks that give no value: whether port A and port B agree bit for bit on every bar under every reading,
       whether they equal the house helpers there, and, for each misreading planted on purpose, whether the real bars
       catch it and on how many bars it changes a value.
   - **Where.**
     - In the port work's scratch logs and JSON files.
     - In the port B docstrings ("What the readings change on our bars"), which repeat the whole-span counts and the
       dated moved events. SMB's also gives a few prices of single bars inside `e1` and `e2`; with SMB's port B
       real-bar test, the rates of its 4H statistics table over the whole span (also read as trade win rates); and two
       of BTC 1D's rates.
     - In the tests. The reconciliation tests record mostly `dv` counts as constants, but also ST's whole-span flips
       and first-flip bars, AT's merge bars, VST's warm-up merge bars and the dates of its zero-volume runs. SMB's
       reconciliation test has a docstring that gives the date of its swing tie. The port B tests
       (`tests/test_tradeiq3_ind_<key>_b.py`) check on the real bars the claims of the port B docstrings, whole-span
       counts included (for example PMAX's flips per symbol and timeframe). They also record more whole-span facts:
       SMB's counts of what each reading changes, the bar times of that tie, the dates of the 1H breaks the script
       swallows, the table's counters under the trade reading and the factor reading's count; AT's count of bars whose
       two money flows are 0, and its merge for a start one year later; VST's zero-volume runs and warm-up merge bars.
     - In the copies of the port files kept in the scratch folders (the originals saved for the reconciliation and the
       planted-misreading copies), which repeat the docstrings. AT's port B docstring, as it stood before it was cut
       back to `dv`, survives only there.
     - In the printed output of scratch scripts that saved no file (PS's counts from 2020-01-01, and dated moved
       events of ST, RMI and SMB, among others). Only the port agents saw it.
     - In the porting notes written by then: `porting/st.md`, `porting/ppst.md`, `porting/rmi.md`, `porting/pmax.md`,
       `porting/smb.md` and `porting/vst.md`. They count events on `dv`, but they also give, outside `dv`: ST's
       whole-span flips; the first flip's or label's bar and date per series (ST, PMAX); the dates of the two gold 1H
       flips that ST's rounding reading moves, and, per series, the bars of the flips that ST's start reading and
       `ta.supertrend` move; the years in which another ATR seed still changes PPST's values, the month in which PPST's
       start reading stops changing them, and the bar and month by which another RSI seed stops changing RMI's; the bars
       from which the warm-up readings merge (ST, PMAX, RMI, VST); the closest approach of a close or an average to a
       level from the data start (ST, PMAX); the month of the exact swing ties on gold 1H (SMB); the dates of BTC's
       zero-volume runs (VST); the comparison of `ta.supertrend` and of VS-H with ST's line (ST, VST); and, in all of
       them, statements about every bar (whether the two ports agree, whether a tie occurs). The notes stay as written,
       with one exception: a hygiene pass (workflow `wf_0f36d45f-300`, from about 02:57 IST) rewords every verbatim
       quote of a Pine source line in the port files, their tests and these notes in plain words, because the owner's
       rule is that Pine source text is never copied into the public repository. It keeps every fact, count and date,
       changes no code (checked on the syntax tree, with copies of the files from before it kept outside the
       repository), and is logged in `DEVIATIONS.md` before `run`. Nothing about the sealed windows is removed or
       hidden.
     - `smb.md` opens by saying that every count in it comes from `dv` and that SMB's statistics table was not
       computed or printed on any window. That holds for the note's own runs only. The port work's scratch measure
       computed the table on every series under every reading (listed above), and the note gives the month of a tie
       before `dv`.
   - **When.** This list was compiled from the files present at about 02:20 IST on 29 Nov 2026. The port work went on
     until about 02:55 IST (`porting/at.md` and `porting/ps.md` were written after 02:20). Whatever it wrote after 02:20
     counts as written after the freeze (below).
   - **After the freeze.** Whatever the port work wrote about bars outside `dv` after about 02:20 IST, `at.md` and
     `ps.md` included, is listed by kind in `DEVIATIONS.md` before `run`, as above (9.2, step 9). No rule, filter,
     window, threshold or row changes because of it: the plan is frozen.
   - **Everyone else.** From this plan's freeze until both freezes, every other agent prints nothing about bars
     outside `dv`: the shim, the filters, any later port work (the reconciliation of record on `load3`'s bars
     included), the rule modules and the claim extras, the driver, the reviews and the re-derivation, and `DATA.md`
     beyond the counts, spans and checks of 2.4. Round 2's `BUILD.md` prints its data checks, bar counts and merge
     checks (its PREREG 4.2 and 4.4), never a value, as `DATA.md` does here. A test that reads such bars (the guard's
     refusals, the merge checks, the truncation tests), and the VST rule module's zero-volume assertion (6.7), print
     only whether they passed.
   - **What it means.** No rule of this study was run, and no profit, loss or trade list of a rule was computed. No
     reading of this plan was chosen on these counts: every reading here is the survey's default (`SURVEY.md` 7.2) or
     was fixed by the plan's review. `RESULTS.md` notes this beside the exam words of SMB-X1, SMB-X3 and PS's rows.
10. **What `DATA.md` and the merge checks read on the sealed windows before both freezes** (3.4). The data rule's counts
    (M1 bars, holes, flagged bars), the zero-volume runs and the bar counts read the sealed windows' data, and the merge
    checks read their events and print merge bars. None of them is a profit, a loss or a value of a rule. The spread
    diagnostic of the sealed windows, their R-cost, is printed only after both freezes (2.4).
11. **A soft leak at the level of the idea on `e1`**, as round 2 discloses for its own rows (its PREREG 4.6).
    - C1's F1 and F2 rows, with the higher-timeframe E200 rows of C1's grid, and C2's STH rows were motivated partly by
      study 1's results: "MA200 helped BTC" and "the 4H MA200 on 1H rules helped BTC" (`SURVEY.md` 4.4). Study 1's
      Development was 2019-2022, which holds most of `e1`, BTC's only required exam.
    - C8's second reason, "the bots' own experience on gold", rests on results the repository holds on FINAL10's
      windows, the 8-year and `new` windows included, which hold `e1`.
    - These rows' `e1` words carry "soft leak (idea)" (7.6). Their definitions come from the video and the owner's
      MA200 request; no row was defined from a result.
12. **Other prior uses that the survey's files name.**
    - `improve/external_strategies.md` ran Supertrend (10, 3) on H4 alone, always in and long only, on gold and BTC by
      period over 2021-2026, which is `dv` and `cw`. On gold it made about $1,340 a quarter in 2025-26 and lost in 2021
      (−$24 a quarter) and 2022 (−$48). So claim 11 ("Supertrend made nothing in 2025") is broadly known on gold in
      advance, and so, largely, are claims 1 and 3 on gold (it made money over 2021-2026).
    - The transfer markets are not fresh (`survey/infra.md` 7.2). The multisymbol study scored both Turtles on XAGUSDm
      and the FX majors (AUDUSDm, NZDUSDm, USDCADm, USDCHFm, EURUSDm, GBPUSDm, USDJPYm) over 2018-11-13 to 2026-11-13,
      and the basket designs over 2021-11-13 to 2026-11-13. The Balke study scored US30m from 2020-07-01. So `tr` is
      out of sample only for this study's selection (7.10).
    - The Balke study also scored gold and BTC on `8y` and on `new`, which is `e1`.
