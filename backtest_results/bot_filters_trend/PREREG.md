# Entry filters on the bots' designs, round 2 (the Supertrend family): pre-registration

Written 28-29 Nov 2026 on `backtest_hedging`, before any filter below was run on these designs. The sha256 of this
file is in `PREREG.md.sha256`. Every later change of a rule is a deviation, logged in `DEVIATIONS.md` with its reason
and written before the result it could affect exists.

- **Round 1** is study 3 (`backtest_results/bot_filters/`). Its plan, results and code are not edited.
- **This round** is the sister of study 4 (`backtest_results/tradeiq_supertrend/PREREG.md`, TradeIQ's video 3,
  "study 4" below). It uses study 4's ports and study 4's warm-up rule, and the two are sealed jointly (section 8).

**What was already looked at (disclosure; the full list is section 12).** Study 4's survey (committed in dc69dcb)
proposed this round (`backtest_results/tradeiq_supertrend/survey/SURVEY.md` 4.5 and 5.4). It read round 1's plan,
`FINALISTS.md`, exam and `RESULTS.md`. Study 4's port drafts printed counts of the same indicator series over the whole
span, T0, T1 and T2 included, and that work ended at about 02:55 IST on 29 Nov 2026, before this plan was frozen
(section 12, item 6). Drafts of `bot_filters2.py`, its tests and a `BUILD.md` template were written before this plan's
freeze (section 12, item 7). No filter of this round has been run on any design.

## 1. The question

The owner asked (28 Nov 2026) to improve the bots' designs further with study 4's tools. Round 1 tested 59 filters
(the MA200 family, study 1's oscillators, study 2's tools, sessions). This round tests, as entry filters:
- the states of the Supertrend family (TradeIQ video 3's scripts) on H1, H4 and D1;
- the video's context filters: the EMA200, ADX above 20 and the daily EMA50.

It also tests the family's flips as exits of the Turtle.

| Base (key) | Symbol | Engine | What it is | Role |
|---|---|---|---|---|
| `xau_v3lite` | XAUUSDm | tick engine | V3-lite, as FINAL10 published it | primary |
| `xau_top1` | XAUUSDm | tick engine | Top 1 | primary |
| `xau_top2` | XAUUSDm | tick engine | Top 2 | primary |
| `btc_top2` | BTCUSDm | tick engine | Top 2 | primary |
| `btc_turtle` | BTCUSDm | M1-bar model | Turtle System 2 + bot votes | primary |
| `xau_top2_s100` | XAUUSDm | tick engine | Top 2 with round 1's `SLOPE100-D1` | stacked: information-weighted |
| `xau_top2_msd` | XAUUSDm | tick engine | Top 2 with round 1's `MSD-D1` | stacked: information-weighted |

The seven bases, the two stacked ones included, are the owner's decision (study 4's PREREG 1.4, question 7). The owner
confirmed the nine answers of that section on 29 Nov 2026 at about 00:50 IST ("freeze the answers you pasted and
contine" [sic]) and dropped the Hull Suite at about 01:05 IST ("hull suite is incomplete in tradingview only so ignore
that indicator, continue with your remaining other indicator study"). Round 1's exam found that only the two stacked
bases pass its T1 and T2. That is knowledge of T1 and T2, so the stacked bases are information-weighted and are judged
on T0 and the forward window only; their T1 and T2 are computed as information (7.3).

1. Does any filter raise a base's score without costing more than 10% of its profit ("better", section 5)?
2. Does it hold on T0, the data that no design and no filter has ever been scored on? As a second use, does it hold on
   T1 and T2?
3. Does a Supertrend-family exit improve the Turtle?
4. Which filter, if any, should be proposed for the live bots? Live changes are the owner's decision, and a demo
   account comes first. A VST filter is never proposed, because of its licence (3.2).

## 2. How the bases are run (no engine change)

Round 1's mechanics are used unchanged (its PREREG 2). The new code is `backtesting/research/bot_filters2.py`. It
imports `bot_filters` (blob c764f39) as a library and never edits it.

**The tick designs.**
- They run on the tick engine exactly as FINAL10 runs them: `E.live_config(symbol, start, end)` with
  `F.own_designs(symbol)[name]`, prepared with `["M1", "M5", "M15", "H1", "H4"]`.
- Nothing under `backtesting/engine/`, `config.py` or the live files is edited.
- A filter enters through `fast.run(cfg, prep, regime=(times_ms, values))`. It gates new baskets only: Top 1's add and
  every exit are untouched, and a blocked poll leaves the pause and agreement state alone.
- The regime is composed as round 1 composed it:

      regime(T) = trend_H1(T) if every filter of the variant allows that side at T, else 0

  "Every filter" means the variant's one or two filters, plus the stacked base's round-1 filter on a stacked base.

**The Turtle.**
- It runs on `external.py`'s M1-bar model as FINAL10 runs it, from 2018-01-01.
- Its filters are one-sided gates on the plan (round 1's `turtle_gate`). Only first fills are gated; pyramid adds are
  not.
- Its exits (3.4) go through `bot_filters.turtle_exit_plan` (`PathPlan` rows), with no edit of `external.py`.

**Identity checks, before any variant runs on a base:**
1. The always-allow filter reproduces each tick design fill for fill, on all 24 Development accounts (round 1's
   check).
2. Each stacked base reproduces round 1's Development rows of its filter on gold Top 2 (`dev_xau_top2.csv`:
   `SLOPE100-D1`, `MSD-D1`) on all 24 accounts. The round-1 filter is computed by `bot_filters.FilterBook` exactly as
   round 1 computed it.
3. The Turtle's no-op gate reproduces its five-year account of $3,546.56 (round 1's DEVIATIONS 10).

**Accounts** (round 1's): $2,000, nothing withdrawn, the unit rule (floor(balance / 2,500) + 1, at most 10), Exness
bid and ask on every fill, no swap, stop-out at equity 0.

## 3. The filters

### 3.1 Bars, timing and the ports

- **Closed bars only** (round 1's PREREG 3):
  - H1 and H4 are the bid bars on UTC boundaries;
  - D1 is UTC days, with a day of fewer than 360 M1 bars merged into the next (`external.day_bars`).
- **When a value takes effect.** At the first tick at or after the bar's close on the tick engine (round 1's
  `bar_steps`). At the first M1 bar opening at or after the close on the Turtle's model.
- **History.** Indicators are computed over the full history from the symbol's first M1 bar in the store (gold
  2016-01-03, BTC 2018-01-01), with Pine semantics.
- **Before a value exists, nothing is allowed.** A side is allowed only where every value the filter compares exists
  (round 1's DEVIATIONS 2).
- **The ports** are study 4's reconciled ports (`backtesting/research/tradeiq3_ind_<key>.py`, with the keys of study
  4's PREREG 1.1), run on these very bars. Their values therefore equal study 4's on the same timeframe; a test checks
  this. The EMAs come from study 1's `tradeiq_ind`, and ADX from study 2's DMI port (`tradeiq2_ind_coil`). Every
  study-4 definition (signals, defaults, readings) is that study's PREREG 5-6.
- **Volume.** Gold tick volume; BTC Binance BTCUSDT for RMI, AT and VST (study 4's PREREG 2.3).

### 3.2 The single filters

| Id | A long is allowed when | A short is allowed when | Timeframes | Count |
|---|---|---|---|---|
| `ST-{tf}` | the Supertrend (10, 3) trend is +1 (study 4's 6.1) | it is −1 | H1, H4, D1 | 3 |
| `PMAX-{tf}` | the PMax direction is +1 (study 4's 6.5) | it is −1 | H1, H4, D1 | 3 |
| `PPST-{tf}` | the PPST trend is +1 (study 4's 6.2) | it is −1 | H1, H4, D1 | 3 |
| `AT-{tf}` | the AlphaTrend colour is green: AT > AT two bars back, or, on a tie, AT one bar back > AT three bars back (study 4's 6.8) | the colour is red: otherwise | H1, H4, D1 | 3 |
| `RMI-{tf}` | the RMI state is positive (study 4's 6.3) | it is negative | H1, H4, D1 | 3 |
| `VST-{tf}` | the VST direction is up (−1 in its own sign; study 4's 6.7) | it is down (+1) | H1, H4, D1 | 3 |
| `PSX-{tf}` | PS's trend state: its fast EMA is above its slow EMA and the close is above its trend EMA, with that timeframe's Auto preset (H1: 9 / 21 / 55; H4 and D1: 13 / 34 / 89). It needs no internal model | the fast EMA is below the slow one and the close is below the trend EMA | H1, H4, D1 | 3 |
| `SMB-{tf}` | the last break (BOS or CHoCH) was bullish (study 4's 6.6) | it was bearish | H1, H4, D1 | 3 |
| `E200-{tf}` | the close is above EMA(200) of the close (first-value seed) | the close is below it | H1, H4, D1 | 3 |
| `ADX20-{tf}` | ADX(14, 14) is strictly above 20 | the same: both sides are allowed then, and neither otherwise | H1, H4, D1 | 3 |
| `DE50-D1` | the last closed D1 bar's close is above its own EMA(50) | it is below | D1 | 1 |

- **Every comparison is strict.** A tie allows neither side, except for AT's documented tie rule.
- **31 single filters per base.** They come from the video and its scripts only (`survey/SURVEY.md` 4.5), never by
  analogy with round 1's winners (`SURVEY.md` 5.4, point 3).
- **No HMA filter.** The survey's HMA filter (HMA(55) above its value two bars back; `SURVEY.md` 4.5) is the Hull
  Suite's colour rule. The owner dropped that script for good on 29 Nov 2026 (study 4's PREREG 1.4, question 2, and
  6.9), so nothing of it is run here. A later change by the owner takes effect here only if it is made before this
  round's first Development run of a variant (study 4's PREREG 1.4, question 2). Made later, it is logged as "made
  after seeing results" and can add only disclosed information rows, never candidates.
- **The VST filters are information only**, because of the script's non-commercial licence: the owner's decision of
  29 Nov 2026, one decision for both studies (study 4's PREREG 1.4, question 5). They are run in Development and
  counted in multiple testing, but they are never candidates. A later change by the owner takes effect only if it is
  made before the earlier of study 4's `grid` and this round's first Development run of a variant, before any VST
  result exists in either study. A change made later is logged as "made after seeing results": it can add disclosed
  information rows, never candidates, and a VST filter can then be proposed only through a new pre-registration.
- **The daily EMA50 is reading (b) here**, the daily bar's own close against its EMA(50), as `SURVEY.md` 4.5 names it.
  Study 4's rules use reading (a), the decision close (its 5.3). The two readings are used on purpose: a bot polls
  between closes, so it reads the closed daily bar's own state.
- **The order of the runs.** Rows that read a study-4 port (ST, PMAX, PPST, AT, RMI, VST, SMB) run only after that port
  is reconciled (study 4's PREREG 5.6) and after its merge checks are printed in `BUILD.md`. E200, ADX20, DE50 and PSX
  need no study-4 port and no merge check, so they may run first. Each filter's eligibility is fixed in `BUILD.md`
  before that filter's first Development run (4.5), and every single's before stage 2.
- **A study-4 port that changes after this round used it** (study 4's PREREG 3.6). Study 4's rules review can still
  fix a port after this round's rows have read it.
  - Any change to a study-4 port before this round's freeze reruns every round 2 row that reads that port, and
    everything chosen from those rows (pairs, candidates, confirmation). The rerun is logged in `DEVIATIONS.md`.
  - After this round's freeze, a change to a port is a deviation of both studies, logged in both. This round's exam
    then runs on the port blob its `FINALISTS.md` records (git keeps it), never on the changed port.

### 3.3 Stage 2: pairs (round 1's rule)

- For each base, the AND of every pair among its three best **eligible** single filters (4.5) by Development score.
- Only filters whose score is strictly above the base's are used. Ties go to the higher mean profit per quarter, then
  to the id (round 1's DEVIATIONS 8).
- With fewer than two such filters there are no pairs. That is at most 3 pairs per base.
- A pair's id is `A&B`, with A and B in this plan's table order. Round 1's `pair_vid` orders by round 1's ids, so it is
  not reused.

### 3.4 Turtle exits (candidates)

Seven exits:
- `X-ST-H4`, `X-ST-D1`, `X-PMAX-H4`, `X-PMAX-D1`, `X-PPST-H4`, `X-PPST-D1`: exit at the close of the bar of that
  timeframe on which the script's event goes against the position (a sell event for a long, a buy event for a short);
- `X-AT-D1`: the same with AlphaTrend's SELL or BUY label.

Each fills at the next M1 open, through `bot_filters.turtle_exit_plan`. After an H4 exit the Turtle's orders stay
cancelled until its next D1 decision. After a D1 exit, that decision row re-arms at once (round 1's DEVIATIONS 7). If
an exit needs an edit of `external.py`, it is dropped, and that is logged.

### 3.5 Size

31 × 7 bases = 217 single variants, up to 21 pairs, and 7 Turtle exits: **at most 245 variants.** Every variant
counts in multiple testing (section 9).

## 4. Windows, the guard and the warm-up rule

### 4.1 Development (round 1's, unchanged)

FINAL10's 23 evidence quarters, each a fresh $2,000 account:

| Period | Quarters |
|---|---|
| 2021 | H1-H4: 2021-01-01, 04-01, 07-01, 10-01 to 2022-01-01 |
| 2022 | H5-H8: 2022-01-01 to 2023-01-01 by quarters |
| 2023 | F1 2023-02-01 to 05-01; F2 to 08-01; F3 to 11-01; F4 2023-11-01 to 2024-01-01 |
| 2024-25 | C1-C6: 2024-01-01 to 2025-07-01 by quarters |
| 2025-26 | HO1 2025-08-13 to 11-13; HO2 to 2026-02-13; OOS2 to 05-13; OOS1 to 08-13; IS 2026-08-13 to 11-13 |

- Plus one continuous five-year account, 2021-11-13 to 2026-11-13, for multiple testing and information.
- The tick designs run per second with one loop timing. The 24 accounts are cut from one per-second prepare of
  2021-01-01 to 2026-11-13 per symbol, which is exact in per-second mode.
- These quarters are in-sample for the designs, and round 1's filters were chosen on them. No filter of this round has
  been chosen on them.

### 4.2 The sealed windows

| Window | Gold | BTC | Periods (each a fresh $2,000 account), plus one continuous account | Role |
|---|---|---|---|---|
| **T0** | 2016-04-01 → 2017-01-01 | 2018-04-01 → 2018-11-13 | gold: 2016Q2 (04-01 → 07-01), 2016Q3 (→ 10-01), 2016Q4 (→ 2017-01-01). BTC: 2018Q2 (04-01 → 07-01), 2018Q3 (→ 10-01), T0-stub (10-01 → 11-13) | **the primary exam: never scored by any study** |
| T1 | 2018-11-13 → 2021-01-01 | the same | round 1's: a stub 2018-11-13 → 2019-01-01 and the eight quarters of 2019-2020 | second use |
| T2 | 2017-01-03 → 2018-11-13 | — | round 1's: the quarters of 2017, and of 2018 to 2018-10-01, plus a stub to 2018-11-13 | second use (gold) |
| Forward | 2026-11-13 → the data end | the same | one continuous account | information |
| Forward re-scores | 2026-11-13 → 2027-02-13; 2026-11-13 → 2027-05-13 | the same | one continuous account each, run at the first store refresh whose data end is at or after its end | information-weighted |

- **T2 and study 4's `e2`.** T2 starts on 2017-01-03 (round 1's start), two days after study 4's `e2`. The sealed
  windows of the two studies cover the same spans, and the joint seal is defined by span (section 8).
- **The T0 accounts.**
  - The tick designs get one per-second prepare of T0's span per symbol, with its own 600-H1-bar warm-up. That fits:
    gold has about 1,280 H1 bars from 2016-01-03, and BTC about 2,160 from 2018-01-01. The raw-tick runs of the exam
    are made per period.
  - The Turtle runs on its M1-bar model, with the market from 2018-01-01.
  - **The bases' own warm-up.** Base and variant share FINAL10's warm-up on T0: the tick designs' 600-H1-bar prepare
    gives them about 150 H4 bars, and the Turtle's 55-day channel and its N start from 2018-01-01, about 90 D1 bars
    before T0. The warm-up rule of 4.4 tests the filters, not this.
- **Data checks, before any Development variant runs** (in `BUILD.md`):
  - the data rule of study 4's PREREG 3.7, per T0 period: its M1 bars against its expected M1 bars, the longest hole
    and every hole longer than an hour. The expected M1 bars of a period are the mean of the symbol's M1 counts in the
    same calendar quarter of 2019 and 2020, pro-rated by calendar days for the stub. Gold's 27-29 June 2016 hole lies
    inside 2016Q2; BTC's 2018 quality (holes and spreads) is unchecked;
  - that the per-second and the raw-tick prepares build for each T0 period. The store holds `sec.npz` and `ticks.npz`
    for those months. This check only builds the prepares and counts their M1 bars and seconds. Before both freezes it
    calls no `fast.run`, no raw-tick run and no account on a T0 period.
- **The data rule on T0**, fixed now and applied from `BUILD.md`'s counts before any Development variant runs:
  - a T0 period is dropped for the designs it concerns when it is deficient (fewer than half of its expected M1 bars,
    or a hole longer than 24 hours: study 4's PREREG 3.7), or when its per-second prepare does not build;
  - if only its raw-tick prepare fails, the period is scored per second with one loop timing, and labelled so. The
    median of eight timings (7.1) is then impossible for it;
  - T0 is scored on the periods that remain, if at least 2 remain;
  - with fewer than 2, T0 is "not examinable (data)" for that base. Its finalists then cannot "pass the exam"; at most
    they "pass the second-use windows" (7.2);
  - every drop is logged before any result. The deficient periods are the same ones study 4's `e0` leaves out.
  - T1 and T2 follow the same rule, as study 4's `e1` and `e2` do, with "at least half of their periods" in place of
    "at least 2". Round 1 ran every one of their periods, so none is expected to be dropped.
- **The BTC stub.** BTC's T0-stub (2018-10-01 to 2018-11-13) is six weeks long, yet it weighs as much as a full quarter
  in "mean net per period" (round 1's format). This is said wherever T0 is reported.
- **The forward window** has not been read by any design choice. Its re-score dates are study 4's, fixed now.

### 4.3 The guard (`bot_filters2.guard`)

**Before both freezes** (this round's `FINALISTS.md` and study 4's `backtest_results/tradeiq_supertrend/FINALISTS.md`
both exist, each with a matching `.sha256`):
- every scored window must lie inside [2021-01-01, 2026-11-13). This holds for the bases too;
- nothing at or after 2026-11-13 00:00 UTC is loaded.

**Always:**
- indicators may read every bar from the data start;
- nothing is scored before the hard floor: gold 2016-04-01, BTC 2018-04-01.

**Round 1's runners are open, so every call goes through this guard.** This round imports `bot_filters` as a library,
and round 1's own checks pass everything now that round 1 is frozen: `run_sec_stage`, `run_tick_stage`,
`run_bar_stage`, `run_dev`, `run_confirm`, `run_exam` and `run_compare` call `bot_filters.guard`, and `FilterBook`'s
bar loading calls its open `guard_data_end`. So:
- every round 2 call that runs a design, or reads data past the Development end, first calls `bot_filters2.guard` on
  each window and its data-end check (`bot_filters2.guard_data_end`) on each end. That covers this round's stage
  runners (sec, tick and bar) and any round 1 runner they wrap, the raw-tick confirmation, the exam, the comparison and
  the accounts, the Turtle's M1-bar runs (`TurtleRunner2`), and `FilterBook2`'s bar loads;
- round 2 never calls a round 1 runner except through a `bot_filters2` wrapper that checks first;
- tests drive each wrapper with a T0, a T1, a T2 and a forward window, and with an end past 2026-11-13. They show the
  refusal before both freezes and the opening after;
- the T0 data checks of 4.2 build the prepares and count their M1 bars and seconds only.

**And:**
- Every violation raises an error. Tests show the refusals and the opening.
- **Abandonment** (study 4's PREREG 3.3). If either study is abandoned:
  - its reason is logged in its `DEVIATIONS.md` before any sealed result exists;
  - its folder gets `ABANDONED.md`, which names that entry, and `ABANDONED.md.sha256`;
  - the other study's guard then needs only its own freeze, and it checks that the hash matches and that the named
    entry exists;
  - abandonment is final once the other study's exam has run, because that exam scores the abandoned study's sealed
    windows with Supertrend-family rules. The abandoned study is then never resumed, and any later study of its
    question counts as new, with exam windows that are "not clean". Before that exam, it may be resumed only by a logged
    entry that removes `ABANDONED.md`; the joint rule then applies again.

### 4.4 The warm-up rule (study 4's PREREG 3.5), applied per period

A filter is **examinable** on a period only if every series it reads passes the parts of study 4's rule at that
period's start:
- **the formula:** W closed bars of its timeframe exist from the data start to the period's start. W is the first
  valid bar, or the first bar of an exponential or Wilder average plus the bars its start needs to fall below 1% of its
  weight, whichever is larger;
- **the merge check**, for a series with path memory: the values computed from the data start and from a later start
  agree on every bar of the period, on every discrete value a filter or a Turtle exit reads (sides, states, events),
  and on AlphaTrend's line levels. The later start is the data start plus 182 calendar days wherever it falls before
  the window (T1 and T2; both offsets are then run and both must pass), and plus 7 days otherwise (T0). T0's merge
  check is therefore the weaker one, and that is said wherever T0 is reported;
- **zero volume** (study 4's PREREG 3.5, Part 3): on BTC's Binance volume, a zero-volume run (at least as long as the
  series' shortest volume window: 10 bars for VST's centre, 14 for the MFI of RMI and AT) with a bar inside a period's
  span, from W bars before the period's start to the period's end, makes the filter not examinable (data) on that
  period. A run that ends before the span (BTC's outage of 8-9 February 2018, on H1) is settled by a merge check that
  starts after it. This concerns `VST-H1`, `RMI-H1` and `AT-H1` on BTC. The two ten-hour runs (2018-06-26 02:00-11:00
  UTC and 2019-05-15 03:00-12:00 UTC; study 4's PREREG 2.3) are shorter than the MFI's 14 bars, so they concern
  `VST-H1` only. The first lies inside 2018Q2 and within VST's 117 bars before 2018Q3, the second inside T1's 2019Q2.
  So `VST-H1` is expected to be examinable on T0's stub alone, and so not on T0, and on 8 of T1's 9 periods. VST
  filters are never candidates (3.2), so this changes no eligible set.

**Per period.** Each sealed period is its own fresh account, so the rule is applied where each scored run starts, at
each period's start, as 7.3 already does for the stacked bases.
- A window is **examinable** for a filter when, of its periods kept by the data rule (4.2), the filter is examinable
  on at least 2 (T0) or on at least half (T1, T2).
- The filter is then examined on those periods only, and the base is compared with it on the same periods.

`BUILD.md` prints, per symbol, timeframe, period and offset, the bar counts, and the merge checks as pass or fail with
their merge bars. It prints no value. The bases' own warm-up is not tested here (4.2).

### 4.5 The eligible-filter set per window

**One rule for both kinds of filter.** A filter is examined on the periods at whose start it is warm (4.4), and a
stacked base's own round-1 filter is treated the same way (7.3). The other reading, the strict rule (warm at T0's
first bar), would also leave `xau_top2_s100` with no T0, and it would remove much of the video's own context set on
gold: `E200-H4` (it needs 461 4H bars; gold has about 340 at 2016-04-01 and about 710 at 2016-07-01), `ADX20-D1`,
`DE50-D1` and `RMI-D1`, which are all warm from 2016Q3. Question 1 of this round is about exactly these
filters, and each T0 period is a fresh account, so the rule is applied per period.

Expected, from the counts study 4's PREREG 3.5 expects. The table shows W in bars of the filter's timeframe; "M" marks
a merge check. The bars available at each period's start are about:

| Period start | H1 | H4 | D1 |
|---|---|---|---|
| gold 2016Q2 (2016-04-01) / 2016Q3 (07-01) / 2016Q4 (10-01) | 1,280 / 2,750 / 4,250 | 340 / 710 / 1,090 | 55 / 117 / 183 |
| gold T2 (2017-01-03) and T1 (2018-11-13) | 5,700; 16,600 | 1,450; 4,300 | 246; 720 |
| BTC 2018Q2 (2018-04-01) / 2018Q3 (07-01) / stub (10-01) | 2,160 / 4,340 / 6,550 | 540 / 1,090 / 1,640 | 90 / 181 / 273 |
| BTC T1 (2018-11-13) | 7,580 | 1,900 | 316 |

| Filter | W | Gold T0: the periods it is warm on | Gold T1 | Gold T2 | BTC T0: the periods it is warm on | BTC T1 |
|---|---|---|---|---|---|---|
| every H1 filter (ST, PMAX, PPST, AT, RMI, VST, PSX, SMB, E200, ADX20) | at most 461 | all 3 | yes | yes | all 3 (`VST-H1`: the stub only, zero volume, 4.4) | yes (`VST-H1`: 8 of 9 periods) |
| `E200-H4` | 461 | 2016Q3, Q4 | yes | yes | all 3 | yes |
| every other H4 filter | at most 205 | all 3 | yes | yes | all 3 | yes |
| `ST-D1`, `PMAX-D1`, `PPST-D1` | 53, M | 2016Q3, Q4; 2016Q2 borderline (about 55) | yes | yes | all 3 | yes |
| `AT-D1` | 17, M | all 3 | yes | yes | all 3 | yes |
| `RMI-D1` | 77, M | 2016Q3, Q4 | yes | yes | all 3 | yes |
| `VST-D1` | 117, M | 2016Q4; 2016Q3 borderline | yes | yes | 2018Q3, stub | yes |
| `PSX-D1` | 205 | none | yes | yes | the stub only | yes |
| `SMB-D1` | 50, M | 2016Q3, Q4 as expected (the merge checks decide; 2016Q2 likely fails) | yes | yes | the merge checks decide | yes |
| `E200-D1` | 461 | none | yes | from 2018Q1: 4 of 8 periods | none | from 2019Q3: 6 of 9 periods |
| `ADX20-D1` | 90 | 2016Q3, Q4 | yes | yes | 2018Q3, stub; 2018Q2 borderline (exactly 90) | yes |
| `DE50-D1` | 116 | 2016Q4; 2016Q3 borderline (about 117) | yes | yes | 2018Q3, stub | yes |
| Turtle exits: `X-ST-H4`, `X-PMAX-H4`, `X-PPST-H4`; `X-ST-D1`, `X-PMAX-D1`, `X-PPST-D1`; `X-AT-D1` | 53, 53, 53; 53, 53, 53; 17; all M | — | — | — | all 3 | yes |

The rule then gives:
- **A variant is eligible** (it can become a candidate) only when all of these hold:
  - every filter it reads is examinable on T0 (warm on at least 2 of the periods the data rule keeps) and on every
    other window its base must pass (gold T1 and T2; BTC T1: warm on at least half of their periods);
  - none of them is a VST filter.

  A pair is examined on the periods on which both its filters are warm. The stacked base's own filter is left out of
  this test; 7.3 covers it.
- **Expected eligible sets.**
  - Gold: the 9 non-VST H1 filters, the 9 non-VST H4 filters (`E200-H4` on 2016Q3 and Q4), and `ST-D1`, `PMAX-D1`,
    `PPST-D1`, `AT-D1`, `RMI-D1` and `ADX20-D1`. That is **24 of 31**, 25 with `SMB-D1` if its merge checks pass on two
    periods, and 26 with `DE50-D1` if gold has at least 116 D1 bars at 2016-07-01.
  - BTC: the 9 non-VST H1 filters, the 9 non-VST H4 filters, and `ST-D1`, `PMAX-D1`, `PPST-D1`, `AT-D1`, `RMI-D1`,
    `ADX20-D1` and `DE50-D1`. That is **25 of 31**, or 26 with `SMB-D1`.
  - Never eligible: the 3 VST filters, `E200-D1` and `PSX-D1` (no T0 period, or one).
  - The Turtle's 7 exits are all eligible.
- **The video's own context filters** (E200, ADX20 and the daily EMA50) that can be candidates:
  - gold: `E200-H1`, `E200-H4`, `ADX20-H1`, `ADX20-H4`, `ADX20-D1`, and `DE50-D1` if its count at 2016-07-01 reaches
    116. Not `E200-D1`;
  - BTC: `E200-H1`, `E200-H4`, `ADX20-H1`, `ADX20-H4`, `ADX20-D1` and `DE50-D1`. Not `E200-D1`.
- **The set is fixed in `BUILD.md`** from the counts, the data rule and the merge checks, each filter's before that
  filter's first Development run and every single's before stage 2 (3.2). The filters that read no study-4 port need
  no merge check, so theirs is fixed from the counts at once. A difference from this table is logged in
  `DEVIATIONS.md` then.
- **Where the rule departs from the survey's sketch** (`SURVEY.md` 5.4, point 2). The sketch listed `RMI-D1` on gold
  T0 although its RSI(14) needs 77 D1 bars and gold has about 55 at T0's start; per period it is examined on 2016Q3 and
  Q4. It also left out `E200-H4`, `ADX20-D1` and `DE50-D1` on gold, which are warm from 2016Q3. The rule decides.
- **Variants that are not eligible** still run in Development, are reported, and count in multiple testing. They are
  never candidates. A variant that cannot sit its primary exam could never pass it.

### 4.6 Not clean on T1 (disclosed)

These base-filter pairs, or close relatives, were run on T1 before. Their T1 result is reported as "not a clean test":
- V3-lite × `ST-H4`: FINAL10's #10 hybrid "V3-lite + H4 Supertrend filter" is the same filter on the same design,
  scored on FINAL10's "new" window, which is T1.
- Gold Top 1, Top 2 and V3-lite × `ST-H4` and × `ADX20-H4`: the ladder study's Supertrend (10, 3) H4 and ADX(14, H4)
  basket gates were run on its ladders from 2018-11-13. That is the same idea on related designs.
- BTC Top 2 and the Turtle × `ST-H4`, and the Turtle's `X-ST-H4`: FINAL10's "Supertrend + bot votes" on BTC is a
  related design.
- On BTC, study 1 showed MA200 filters helping rules in 2019-2022: a soft leak at the level of the idea, as round 1
  noted.

## 5. The score and "better" (round 1's PREREG 5, unchanged)

**The score** is FINAL10's selection yardstick (`final10.evidence`, `bot_filters.yardstick`):
- each period's value is the mean net profit per quarter of its fresh $2,000 accounts;
- score = (the mean of the five period values) / max(the worst quarter's max drawdown %, 1);
- FINAL10's eligibility (at least 4 of 5 periods up, no account wiped, a worst-quarter drawdown of at most 50%, a mean
  above 0) is reported for every variant.

The bases, stacked ones included, are recomputed in exactly this format on today's store before any variant runs.

**A variant is "better" than its base** in Development when all of these hold (`bot_filters.better`):
1. its score is higher than the base's;
2. it has no fewer periods up than the base;
3. its mean profit per quarter is at least 90% of the base's, or at least the base's when that is 0 or below (round 1's
   DEVIATIONS 1, with its 1e-9 margin);
4. no account is wiped, and its worst-quarter drawdown is at most 50%.

## 6. Candidates, confirmation and finalists (round 1's, restricted to eligible variants)

- **Candidates:** per base, the three "better" eligible variants (single, pair or Turtle exit) with the highest
  Development scores (`bot_filters.candidates`).
- **Confirmation, tick designs only:** the candidates and the base are rerun on the 23 quarters on raw ticks under
  eight loop timings (`live_timing(seed)`, seeds 1-8). The median of each quarter is used (FINAL10's round-4 format). A
  candidate must still be "better" in that format. The Turtle's model has no loop timing, so it needs no confirmation.
- **Finalists:** per base, up to the two confirmed candidates with the highest confirmed score
  (`bot_filters.finalists`). A base with no "better" eligible variant has no finalist; its answer is "no filter
  improved it".
- **An independent audit of the selection** recomputes the yardstick, "better", the candidates, the confirmation's
  medians and the finalists from the result files. It must match before the freeze, as round 1's two audits did.
- **The freeze.** `FINALISTS.md` and its sha256 are written before T0, T1, T2 or the forward window is computed for
  anything. It holds each finalist's rule in words, its Development and confirmed scores, the git blob ids of
  `bot_filters2.py`, `bot_filters.py`, the engine files, study 1's files, `external.py`, `final10.py` and every study-4
  and study-2 port it reads, and the interpreter and library versions (Python, numpy, pandas, numba). The exam runs on
  those blobs (3.2) and refuses other ones.

## 7. The exam

### 7.1 The format (round 1's PREREG 6)

- On each sealed window, a finalist is compared with its base over the same window, on the periods the data rule
  (4.2) and the warm-up rule (4.4) leave for it.
- The tick designs use the median of eight raw-tick timings per period. The Turtle uses its M1-bar model. The
  per-second figures are shown beside them. A T0 period whose raw ticks do not prepare is scored per second, with one
  timing, and labelled so (4.2).
- **A finalist passes a window** (`bot_filters.exam_pass`) when:
  1. its score over the window's periods (mean net per period / max(the worst period's drawdown, 1)) is at least the
     base's; and
  2. its mean profit per period is at least 90% of the base's, or at least the base's when that is 0 or below.
- **When the base loses.** On a window where the base's mean per period is 0 or below, the second condition only asks
  for a mean at least as high as the base's, so any filter that trades less can pass: round 1's `MSD-D1` passed T2
  while losing money. Gold Top 2's base lost in T1 (−$2.70 a quarter) and in T2 (−$5.87), and a base may lose on T0
  too (BTC's 2018 fall, at spreads of 0.215% of price). So, fixed now: on such a window a pass supports a live proposal
  only if the finalist's own mean is above 0. Otherwise its word is "passes (loses less)". Round 1's word stays, with
  this label added.
- **The share blocked.** Per window, the share of the base's baskets that each finalist does not open (the base's
  baskets whose opening time and side the finalist does not reproduce) is reported beside the verdict.
- **The base rate** (information, after both freezes). The exam is also run per second, with one loop timing, for
  every eligible single filter of each base and for an always-block reference variant (a filter that allows neither
  side, so no new basket opens), on T0, T1 and T2. The share of singles that pass each window, and the always-block
  variant's word, are reported beside the finalists' verdicts. The always-block variant is never a candidate and is not
  counted in multiple testing.
- The verdict also reports the continuous accounts (final equity, max drawdown, CAGR / drawdown).

### 7.2 The pass rule for the primary bases

- A finalist of a primary base **passes round 2's exam** when it passes T0 and T1, and, on gold, T2 as well (`SURVEY.md`
  5.4).
- **T0 is the clean test.** T1 and T2 are labelled "second use": the bases' and round 1's results there are known from
  round 1's exam, but the new filters were never scored there.
- **T0 not examinable.** If T0 is "not examinable (data)" for a base (fewer than 2 periods left, 4.2), its finalists
  cannot "pass the exam". At most they "pass the second-use windows". A filter examined on two T0 periods only (4.5)
  has that said beside its T0 word.
- A pair of 4.6 has its T1 result marked "not a clean test". It still has to pass T1.
- The words per window are "passes", "passes (loses less)" or "fails". The overall word is "passes the exam", or
  "fails the exam" with the windows it failed. A finalist whose passes include a "passes (loses less)" cannot support a
  live proposal on that window (7.1).

### 7.3 The stacked bases (information-weighted)

- **Their own round-1 filters are not warm at T0's start.**
  - `SLOPE100-D1` needs 104 D1 bars (SMA(100) from bar 99, compared with its value 5 bars earlier); gold has about 55
    before 2016-04-01.
  - `MSD-D1` reads the dashboard's weekly row, which on gold is first ready on 2017-01-21 (study 2's DEVIATIONS
    MSD-P4).
- **So a stacked base's finalist is examined only on the T0 periods at whose start every filter it reads passes the
  warm-up rule** (4.4), the base's own filter included. This is the per-period rule that 4.4 applies to every filter.
  - A stacked verdict on T0 needs at least 2 such periods, as T0 does for every base (4.2). With fewer, its T0 word is
    "not examinable".
  - `xau_top2_s100`: from 2016Q3, so on T0's last two periods, as expected: just enough.
  - `xau_top2_msd`: on no T0 period, as expected. Its T0 is not examinable.
- **And on the forward window and its re-scores.**
- **T1 and T2 are computed and reported for the stacked finalists, as information, and never counted.** These bases
  were chosen on their T1 and T2 results, so those windows cannot test them. This holds for the accounts of section 10
  too: their `new` window is T1.
- **Its verdict uses the same comparison**, against its stacked base, and is information-weighted. It never counts as
  a pass that could support a live proposal on its own.

### 7.4 Forward and demo

- The forward window is information, and its two re-scores are information-weighted (study 4's PREREG 3.1 defines
  both words). They are reported with the same comparison.
- A finalist proposed for a demo whose forward re-score fails has that reported first in the re-score's report and in
  `RESULTS.md`'s recommendation, which then says that the only clean test went against it.
- A demo account comes before anything goes live, and live changes are the owner's decision.

## 8. Joint sealing with study 4

T0, T1 and T2 cover the same spans as study 4's `e0`, `e1` and `e2`; T2 starts on 2017-01-03, two days after `e2`,
which changes nothing, because the joint seal is defined by span. Seeing how the Supertrend family does as a bot filter
there would leak into study 4's choices, and the other way round. So:
- **neither study's exam runs before both are frozen.** No account, base rate or page export that scores a bar before
  2021-01-01 or after 2026-11-13 runs either (4.3; study 4's PREREG 3.3 and 3.6);
- this round's rows that read study 4's ports run only after those ports are reconciled (3.2). A port that changes
  after this round used it follows 3.2: a rerun before this round's freeze, a deviation of both studies after it;
- nothing of this round feeds a choice of study 4, and nothing of study 4 feeds one of this round. Both selections are
  mechanical (section 6; study 4's PREREG 7.4). This round's filter list is fixed here, before study 4 has any result;
- **heavy runs never overlap.** This round's BTC runs (a per-second prepare of about 5.4 GB; round 1's DEVIATIONS 11
  and 14 found 7-8 GB free with nothing else running) never run at the same time as study 4's `run` or `exam`, which
  load both symbols. A lock that admits one memory-heavy job at a time (the agents' `heavy.sh`) enforces it.

## 9. Multiple testing across rounds 1 and 2

- **SPA, per primary base.** Hansen's SPA p-value for "some variant beats the base", over the variants of that design
  in rounds 1 and 2 together: singles, pairs and Turtle exits, VST and non-eligible variants included.
  - It is computed on the daily P&L differences of their five-year accounts against the base, from round 1's
    `daily5y_<key>.csv` and this round's.
  - The settings are round 1's: a mean block of eight weeks in days, 5,000 resamples, seed 20261128. White's Reality
    Check comes from the same resamples (`bot_filters.multiple_testing`).
  - The same is reported over round 2's variants alone, for information.
- **The deflated Sharpe.** For the variant with the best five-year daily Sharpe and for the one with the best
  Development score, the deflated Sharpe ratio of its daily returns. N is per base: the number of variants run on that
  design in rounds 1 and 2 together, as round 1 counted per design (its `multiple_testing.csv`: 62). The variance of
  their Sharpe ratios is used.
- The base rate's always-block reference variant (7.1) is not a trial of the selection and is not counted.
- **The stacked bases.** SPA over their own variants against the stacked base. The deflated Sharpe uses N = every
  variant run on gold Top 2 in rounds 1 and 2, the stacked bases' included.
- **The cumulative count.** `RESULTS.md` states it together with study 4's (study 4's PREREG 7.9).

## 10. Accounts and the export

- **After the exam, for every finalist and its base:**
  - 8 years (2018-11-13 to 2026-11-13), 5 years and the new window (2018-11-13 to 2021-01-01), per second;
  - T0 as one continuous account, per second;
  - the last year (2025-11-13 to 2026-11-13) on raw ticks under eight timings, as the median and the range;
  - the Turtle on its M1-bar model.

  They are labelled as mixing in-sample and test data. Daily equity curves are kept. For a stacked finalist, the new
  window is T1, which is information for it (7.3), and it is labelled so.
- **The export to the comparison page** (`backtest_results/compare/`) uses contract v2:
  - source `bot_filters_trend`, shown in the `bot_filters` colour group (the page has 7 palette slots);
  - its `sample` column: Development, 5y and 1y "in"; T0, T1, T2 and new "out"; 8y "mixed".
- **The compare gate** refuses to run before this round's freeze and exam, and before study 4's freeze and exam. 8y,
  new and T0 lie inside study 4's sealed span.

## 11. Deliverables and the order of work

**Deliverables:**
- `RESULTS.md`: the answer per base in plain English, with the exam verdicts and what would and would not go live.
- `BUILD.md`: the identity checks, the T0 data checks and the data rule's decisions (4.2), and the warm-up counts and
  merge checks with the fixed eligible set (4.4, 4.5).
- `DEVIATIONS.md`, `FINALISTS.md` (+ `.sha256`).
- CSVs: every variant's quarters, the confirmation runs, the exam, the accounts and the daily equity; PNG graphs; a
  section of the comparison page; `index.html`.
- Code: `backtesting/research/bot_filters2.py`, with its own registry (`single_filters2`, `filter_of2`),
  `FilterBook2(bot_filters.FilterBook)`, runners, guard, export and identity checks; and `tests/test_bot_filters2.py`.
  The tests cover the identity checks, causality (a filter value never precedes its bar's close), the equality of the
  filter values with study 4's ports, the guard and every wrapper in front of round 1's runners (4.3), and the
  delegation of round-1 filters to `FilterBook`.

**The order of work:**
1. Freeze this plan (sha256), commit and push. Study 4's port work ended at about 02:55 IST, before this step; it was
   not stopped. From here until both freezes, no other agent prints anything about bars outside 2021-01-01 to 2026-11-13
   beyond what `BUILD.md` and study 4's `DATA.md` print (4.2, 4.4; study 4's PREREG 2.4) and a test's pass or fail (12,
   item 6).
2. Finish and review the draft of `bot_filters2.py` (12, item 7), with its guard and the wrappers of 4.3 and their
   tests, and run the identity checks: each tick design, the two stacked bases against round 1's rows, and the Turtle.
3. The T0 data checks (prepares built and counted, nothing run on T0) and the data rule's decisions (4.2). Then the
   warm-up counts. Fix in `BUILD.md` the eligibility of the filters that read no study-4 port.
4. The Development singles, after the `DEVIATIONS.md` entry of 12, item 7: first the filters that read no study-4
   port; then, as each study-4 port is reconciled, its merge checks, its filters' eligibility in `BUILD.md`, the
   `DEVIATIONS.md` entry of 12, item 6, for that port, and its rows. One design at a time, and BTC alone, never at the
   same time as study 4's `run` or `exam` (section 8): a gold per-second prepare of 2021-2026 holds about 2.7 GB, BTC's
   about twice that. The owner's VST decision is confirmed; a later change takes effect only if it is made before the
   earlier of study 4's `grid` and the first of these runs (3.2).
5. The pairs, the Turtle exits, the score, the candidates, the raw-tick confirmation and the finalists.
6. The independent audit, then `freeze`.
7. Wait for study 4's freeze (section 8). Then the exam (T0, T1, T2), the base rate (7.1), multiple testing, the
   forward window, the accounts, the export, `RESULTS.md` and the page.
8. The forward re-scores at the fixed dates.

Commit and push at each checkpoint (the owner's rule of 28 Nov 2026).

## 12. Readings and disclosures

**Readings fixed here** (each would otherwise have been a later deviation):
- Warm-up allows neither side (3.1).
- Strict comparisons, and AT's tie rule (3.2).
- Pairs only from eligible singles (3.3).
- The Turtle exits' re-arming (3.4).
- The T0 periods, the data rule and its fallbacks: a period dropped, scored per second, or T0 not examinable (4.2).
- The guard in front of round 1's open runners, and a T0 data check that runs nothing (4.3).
- The warm-up rule per period, the merge check's two offsets, zero volume, and eligibility (4.4, 4.5).
- When the base loses: "passes (loses less)"; the share blocked; the base rate (7.1).
- The stacked bases' T0 periods, their minimum of 2, and their T1 and T2 as information (7.3).
- Joint sealing, a port that changes, heavy runs, and abandonment (3.2, 4.3, 8).
- Multiple testing over both rounds, N per base (9).
- The deadline for a later change of the owner's VST decision (3.2).
- No HMA filter: it was the Hull Suite's colour rule (3.2).
- The deadline for a later change of the owner's Hull decision (3.2).
- Study 4's port work, which ended before the freeze, its hygiene pass, and what may be printed about bars outside
  2021-01-01 to 2026-11-13 until both freezes (12, item 6).

**Disclosures:**
1. **The Supertrend has been run on these designs before, in related forms.**
   - FINAL10's #10 "V3-lite + H4 Supertrend filter" is, in effect, V3-lite × `ST-H4`. FINAL10 scored it on T1.
   - FINAL10's BTC "Supertrend + bot votes" is a related design.
   - The ladder's Supertrend H4 gate is related at the level of the idea.
2. **Round 1's results are known.** Only gold Top 2 with `SLOPE100-D1` or `MSD-D1` passed T1 and T2. The bases lost
   or made little there: gold Top 2 lost $2.70 a quarter in T1 and $5.87 in T2 (round 1's `RESULTS.md`). This is why
   T1 and T2 are a second use here, and why the stacked bases are information-weighted. No filter of this round was
   chosen with these results: the list is the video's and its scripts' (`SURVEY.md` 4.5).
3. **T0 has never been scored.** Its market path is broadly known: gold's 2016 rise and fall, BTC's 2018 fall. BTC's
   2018 spreads were wide (the ladder PREREG: 0.215% of price in 2018 against 0.017% in 2026).
4. **The ladder PREREG states that every year from 2016 to 2026 was "read" by earlier studies.** That is a blanket
   statement. T0 holds no scored result of any study.
5. **The stacked bases' T0 is short or absent** (7.3). Their honest test is the forward window and then a demo.
6. **Study 4's port drafts, and what they printed or wrote outside 2021-01-01 to 2026-11-13** (study 4's PREREG 11,
   item 9, which has the full list).
   - **The work.** While the two plans were written, study 4's ports of ST, PPST, RMI, PS, PMAX, SMB, VST and AT were
     drafted and reconciled with each other (workflow `wf_4426aa80-815`). Its brief allowed indicator values and event
     counts on any bar up to 2026-11-13, T0, T1 and T2 included, and forbade any trade, profit or loss. It loaded gold's
     and BTC's bars from the data start to 2026-11-13, and nothing after. It ended at about 02:55 IST on 29 Nov 2026,
     before this plan was frozen, and it was not stopped.
   - **What it printed or wrote outside 2021-01-01 to 2026-11-13, by kind, as of the freeze.** No value is given here.
     - the bars themselves, cached for scratch runs;
     - counts over the whole span, T0, T1 and T2 included, of the indicator series that this round's filters and
       Turtle exits read (ST's flips, PPST's pivots and flips, RMI's events, PMAX's flips, SMB's swings and events,
       AT's labels and closes across its line, VST's warm-up and zero-volume windows), and of PS's labels, from
       2020-01-01 and from the data start;
     - what each reading alternative changes there, with dates, and for some events the bar's prices;
     - the first event of each series, and the bars from which other starts or seeds merge, some inside T0, T1 or T2;
     - ST's line compared over the whole span with two other lines (`ta.supertrend` and VS-H's line): the flips they
       do not share;
     - exact ties, the closest approaches of a close or an average to a level, degenerate bars (a money flow of 0, an
       MFI of 100 or na, a high equal to the low, a mixed VST vote) and whole-span shares of a state (RMI's band term,
       SMB's armed levels);
     - BTC's zero-volume runs with their dates (4.4);
     - SMB's own statistics table and counters, and PS's RE labels, "already open" drops and count of early 2021 bars
       on which a model trade from before 2021 is still open, which are outcome-adjacent (study 4's PREREG 11, item 9);
     - checks that give no value: port A against port B, and the planted misreadings.
   - **Where.** In the port work's scratch logs and JSON files, in the ports' docstrings and tests (SMB's port B
     docstring and real-bar test hold the rates of its 4H statistics table), in the copies of the port files kept in the
     scratch folders, in the printed output of scratch scripts that saved no file, and in study 4's porting notes
     written by then (`st.md`, `ppst.md`, `rmi.md`, `pmax.md`, `smb.md`, `vst.md`). The notes stay as written, except
     for study 4's hygiene pass, which rewords verbatim quotes of Pine source lines in plain words and keeps every fact
     (study 4's PREREG 11, item 9). Nothing about the sealed windows is removed or hidden.
   - **When.** This list was compiled from the files present at about 02:20 IST on 29 Nov 2026. The port work went on
     until about 02:55 IST; whatever it wrote after 02:20 counts as written after the freeze (below).
   - **After the freeze.** Whatever that work wrote about bars outside 2021-01-01 to 2026-11-13 after about 02:20 IST is
     listed by kind in study 4's `DEVIATIONS.md` (before its `run`) and in this round's, before the first Development
     run of a row that reads the port concerned. No rule, filter, window, threshold or row changes because of it: the
     plan is frozen.
   - **Everyone else.** From this plan's freeze until both freezes, every other agent prints nothing about bars
     outside 2021-01-01 to 2026-11-13: this round's code and runs, beyond what `BUILD.md` prints (its data checks, bar
     counts and merge checks, 4.2 and 4.4), the audit, the reviews, and study 4's other agents, beyond `DATA.md`'s
     counts, spans and checks (its PREREG 2.4 and 11, item 9). A test that reads such bars (the guard's refusals, the
     merge checks) prints only whether it passed.
   - **What it means.** No filter of this round was run on any design, and no filter was chosen on those counts: the
     list is the video's and its scripts'.
7. **Drafts begun before this plan's freeze.**
   - `bot_filters2.py`, its tests (`tests/test_bot_filters2.py`) and a `BUILD.md` template were drafted before this
     plan's freeze, from this plan's text as it then stood. Every table of `BUILD.md` reads "not run yet", and the
     tests use synthetic markets and stub engines only: as their files show, nothing was run on market data.
   - Study 4's drafts of its shim, its filters and its shared rule module were begun then too (study 4's PREREG 11,
     item 6).
   - The drafts are reviewed against the frozen plans (11, step 2; study 4's PREREG 9.2, steps 2, 4 and 7). Anything
     they printed about bars outside 2021-01-01 to 2026-11-13 before the freeze is listed by kind in this round's
     `DEVIATIONS.md` before its first Development run (11, step 4).
