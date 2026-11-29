# BUILD: the code of round 2 (entry filters on the bots' designs, the Supertrend family), and its checks

Built against the frozen `PREREG.md`. Every command of `bot_filters2.py` that runs, fixes or writes anything (all but
`ports-check`) first checks that `PREREG.md` matches `PREREG.md.sha256` and refuses otherwise (`require_prereg`; PREREG
11, step 1). This file holds the checks of PREREG 2, 4.2, 4.4 and 4.5, each written by the command named in its section
before the first result it governs exists. The tables between the `bot_filters2:` markers are written by
`backtesting/research/bot_filters2.py` and are not edited by hand. They hold counts, dates, pass or fail and merge
bars only, never an indicator value, and no profit or loss of any filter.

Commands are run from the repository root as `python -B -m backtesting.research.bot_filters2 <command>`. Any command
that loads market data runs alone (PREREG 8: one memory-heavy job at a time).

## 1. What was built

`backtesting/research/bot_filters2.py` is all new. It imports round 1 (`bot_filters.py`, blob c764f39) as a library
and edits nothing: not round 1, not study 4's ports, not the engine.

The plan checked (written by the first command that runs):

<!-- bot_filters2:prereg -->
`PREREG.md` has sha256 `cf11fb564cacb03b39de259656297e0dff259548f3ce963573513b99942a5eb7`, the value in `PREREG.md.sha256`. `bot_filters2` checks it before every command that runs, fixes or writes anything and refuses on a mismatch; first checked by `identity` on 2026-11-28 23:28 UTC.
<!-- /bot_filters2:prereg -->

| Part | Functions | Plan |
|---|---|---|
| Bases | `BASES`, `engine_vid` | 1, 2 |
| Windows | `T0_QUARTERS`, `T0_CONT`, `exam_windows2`, `RESCORES`, `compare_windows`, `stretches`, `compare_t0` | 4.1, 4.2, 10 |
| Plan check | `require_prereg`, `prereg_frozen` | 11 (step 1) |
| Guard | `guard`, `guard_data_end`, `guard_windows`, `sealed_open`, `frozen`, `study4_frozen`, `abandoned` (study 4's rule: `abandoned_entry`, `has_entry`) | 4.3, 8 |
| Gates | `require_identity`, `identity_passed`, `require_ready`, `item7_logged`, `item6_logged`, `admitted_ports` | 2, 3.2, 11 (step 4) |
| Registry | `single_filters2`, `filter_of2`, `pair_vid2`, `EXITS2`, `check_vids2`, `stage1_vids2` | 3.2-3.5 |
| Filters | `FilterBook2(bot_filters.FilterBook)`, `port_run`, `port_sides`, `psx_state`, `exit_flags2` | 3.1-3.4 |
| Runners | `run_sec_stage2`, `run_tick_stage2`, `run_bar_stage2`, `TurtleRunner2`, `run_dev2`, `run_confirm2` | 2, 4.1, 6 |
| Data rule | `datacheck`, `data_rule_rows`, `holes`, `scheduled_closures`, `build_prepares` | 4.2 |
| Warm-up | `warmup`, `warmup_rows`, `warm_bars`, `merge_check`, `zero_runs`, `eligibility`, `eligible_vids`, `read_warm`, `stale_warm`, `read_eligible`, `fresh_eligible` | 3.2, 4.4, 4.5 |
| Score | `score_dev2`, `refuse_stale`, `stage2_pairs2`, `run_pairs2`, `dev_selectable2`, `candidates2`, `confirm2`, `score_confirm2`, `choose2`, `selection_frame` | 3.2, 3.3, 5, 6 |
| Freeze | `freeze2`, `read_finalists2`, `check_frozen_code`, `code_identity`, `env_versions` | 6 |
| Exam | `run_exam2`, `exam_missing2`, `exam_periods`, `exam_verdict2`, `run_baserate2`, `baserate_summary`, `rescore2` | 7 |
| Multiple testing | `multiple_testing2`, `run_multiple_testing2` | 9 |
| Accounts, export | `compare_gate2`, `run_compare2`, `compare_accounts2`, `export_compare2` | 10 |
| Identity checks | `identity_ticks2`, `identity_stacked2`, `identity_turtle2`, `check_stacked` | 2 |

Tests: `tests/test_bot_filters2.py` (synthetic markets and stub engines only).

## 2. The identity checks (PREREG 2)

Each check writes its file (`identity_<symbol>.csv`, `identity_stacked.csv`, `identity_turtle.csv`) and its table
below, and then fails loudly if anything differs. `dev` and `pairs` run no variant of a base (anything but the base and
the always-allow filter) until that base's row in its file passes (`require_identity`), and they check the identity
again on the rows they read.

### 2.1 Check 1: the always-allow filter reproduces each tick design (`identity --symbol XAUUSDm`, `--symbol BTCUSDm`)

The five-year account cut from the one per-second prepare of 2021-01-01 to 2026-11-13, without a regime and with the
always-allow filter, against FINAL10's published account (final equity, trades, max DD) and fill for fill; then the
24 Development accounts of the base and the identity filter, pair by pair.

Gold:

<!-- bot_filters2:identity-XAUUSDm -->
| symbol | base | published_final | published_trades | base_final | base_trades | base_dd | allow_final | allow_trades | fills_identical | equals_published | dev_accounts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XAUUSDm | xau_v3lite | 10747.58 | 517 | 10747.58 | 517 | 30.581 | 10747.58 | 517 | True | True | 24 |
| XAUUSDm | xau_top1 | 12433.38 | 783 | 12433.38 | 783 | 31.508 | 12433.38 | 783 | True | True | 24 |
| XAUUSDm | xau_top2 | 8879.85 | 814 | 8879.85 | 814 | 15.302 | 8879.85 | 814 | True | True | 24 |
<!-- /bot_filters2:identity-XAUUSDm -->

BTC:

<!-- bot_filters2:identity-BTCUSDm -->
| symbol | base | published_final | published_trades | base_final | base_trades | base_dd | allow_final | allow_trades | fills_identical | equals_published | dev_accounts |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDm | btc_top2 | 3918.63 | 675 | 3918.63 | 675 | 16.059 | 3918.63 | 675 | True | True | 24 |
<!-- /bot_filters2:identity-BTCUSDm -->

### 2.2 Check 2: the stacked bases reproduce round 1's rows (`identity-stacked`)

Each stacked base on all 24 Development accounts against round 1's `dev_xau_top2.csv` rows of its filter
(`SLOPE100-D1`, `MSD-D1`): final equity, max DD, trades and wiped, as round 1's `check_identity` compares them.

<!-- bot_filters2:identity-stacked -->
| base | stack | accounts | five_year_final | difference |
|---|---|---|---|---|
| xau_top2_s100 | SLOPE100-D1 | 24 | 7489.9 |  |
| xau_top2_msd | MSD-D1 | 24 | 7585.61 |  |
<!-- /bot_filters2:identity-stacked -->

### 2.3 Check 3: the Turtle's no-op gate (`identity-turtle`)

The base and the no-op gate through `TurtleRunner2` against the published five-year account ($3,546.56), the same
trades on all 24 Development windows, and the exit overlay without flags and with inert flags at every H4 close.

<!-- bot_filters2:identity-turtle -->
| vid | final | dd | trades | published_final | published_dd | published_trades | equals_published | windows | gate_identical | empty_overlay_identical | inert_overlay_identical | dev_accounts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BASE | 3546.56 | 38.4036 | 41 | 3546.56 | 38.4036 | 41 | True | 24 | 24 | 24 | 24 | 24 |
| ALLOW | 3546.56 | 38.4036 | 41 | 3546.56 | 38.4036 | 41 | True | 24 | 24 | 24 | 24 | 24 |
<!-- /bot_filters2:identity-turtle -->

## 3. The T0 data checks and the data rule (PREREG 4.2; study 4's PREREG 3.7)

Per sealed period: its M1 bars against its expected M1 bars (the mean of the same calendar quarter of 2019 and 2020,
pro-rated by calendar days for a part quarter), the longest hole and every hole longer than an hour, and on T0 whether
the per-second and the raw-tick prepares build (their rows and M1 bars counted; nothing is run on them). A period is
dropped when it is deficient (fewer than half of its expected M1 bars, or a hole longer than 24 hours) or, on T0, when
its per-second prepare does not build; if only its raw-tick prepare fails, it is kept per second with one loop timing.

The calendar of the holes: gold's weekend (Friday 17:00 to Sunday 18:00, New York time), its daily break (17:00 to
18:00 New York, Monday to Thursday) and its holidays (New Year's Day, Good Friday, Christmas Day; a Saturday holiday on
the Friday before, a Sunday one on the Monday after), each widened by 5 minutes. BTC trades every minute.

Gold (`datacheck --symbol XAUUSDm`):

<!-- bot_filters2:datarule-XAUUSDm -->
| window | period | start | end | m1_bars | expected_m1 | share | longest_hole_h | holes_over_1h | holes | sec_prepare | sec_rows | prep_m1_bars | tick_prepare | tick_rows | decision | reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t0 | 2016Q2 | 2016-04-01 | 2016-07-01 | 85853 | 87786.5 | 0.978 | 21.88 | 6 | 2016-04-01 00:00 to 2016-04-01 06:52 (6.9 h); 2016-05-13 19:06 to 2016-05-15 23:00 (2.7 h); 2016-05-30 17:59 to 2016-05-30 22:00 (2.9 h); 2016-06-17 19:06 to 2016-06-19 23:00 (2.7 h); 2016-06-27 09:20 to 2016-06-28 00:00 (13.5 h); 2016-06-28 00:57 to 2016-06-29 00:00 (21.9 h) | ok | 4090941 | 85853 | ok | 12923965 | kept |  |
| t0 | 2016Q3 | 2016-07-01 | 2016-10-01 | 89983 | 90390.0 | 0.9955 | 3.88 | 3 | 2016-07-04 17:02 to 2016-07-04 22:00 (3.9 h); 2016-07-29 17:06 to 2016-07-31 22:05 (3.8 h); 2016-09-05 18:05 to 2016-09-05 22:00 (2.8 h) | ok | 3555402 | 89983 | ok | 5309043 | kept |  |
| t0 | 2016Q4 | 2016-10-01 | 2017-01-01 | 87720 | 88262.5 | 0.9939 | 3.88 | 2 | 2016-11-24 18:02 to 2016-11-24 23:00 (3.9 h); 2016-11-25 18:45 to 2016-11-27 22:09 (3.2 h) | ok | 3401882 | 87720 | ok | 4880272 | kept |  |
| t1 | T1-stub | 2018-11-13 | 2019-01-01 | 45559 | 47009.4 | 0.9691 | 11.83 | 3 | 2018-11-22 18:01 to 2018-11-22 23:01 (3.9 h); 2018-11-23 18:46 to 2018-11-25 23:05 (3.1 h); 2018-12-24 18:00 to 2018-12-26 07:00 (11.8 h) |  |  |  |  |  | kept |  |
| t1 | 2019Q1 | 2019-01-01 | 2019-04-01 | 86099 | 86845.5 | 0.9914 | 3.93 | 2 | 2019-01-21 17:59 to 2019-01-21 23:01 (3.9 h); 2019-02-18 17:59 to 2019-02-18 23:01 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2019Q2 | 2019-04-01 | 2019-07-01 | 87771 | 87786.5 | 0.9998 | 3.93 | 2 | 2019-04-18 20:59 to 2019-04-22 00:10 (2.1 h); 2019-05-27 16:59 to 2019-05-27 22:01 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2019Q3 | 2019-07-01 | 2019-10-01 | 90407 | 90390.0 | 1.0002 | 3.93 | 2 | 2019-07-04 16:59 to 2019-07-04 22:01 (3.9 h); 2019-09-02 16:59 to 2019-09-02 22:01 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2019Q4 | 2019-10-01 | 2020-01-01 | 88061 | 88262.5 | 0.9977 | 10.85 | 4 | 2019-11-28 18:00 to 2019-11-28 23:01 (3.9 h); 2019-11-29 18:45 to 2019-12-01 23:05 (3.2 h); 2019-12-24 18:00 to 2019-12-26 06:01 (10.8 h); 2019-12-31 18:00 to 2020-01-01 00:00 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q1 | 2020-01-01 | 2020-04-01 | 87592 | 86845.5 | 1.0086 | 3.93 | 3 | 2020-01-01 00:00 to 2020-01-02 01:00 (1.9 h); 2020-01-20 18:00 to 2020-01-20 23:05 (3.9 h); 2020-02-17 17:59 to 2020-02-17 23:01 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q2 | 2020-04-01 | 2020-07-01 | 87802 | 87786.5 | 1.0002 | 3.92 | 1 | 2020-05-25 17:00 to 2020-05-25 22:05 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q3 | 2020-07-01 | 2020-10-01 | 90373 | 90390.0 | 0.9998 | 4.15 | 2 | 2020-07-03 16:46 to 2020-07-05 22:05 (4.2 h); 2020-09-07 17:00 to 2020-09-07 22:01 (3.9 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q4 | 2020-10-01 | 2021-01-01 | 88464 | 88262.5 | 1.0023 | 3.93 | 4 | 2020-11-26 18:00 to 2020-11-26 23:01 (3.9 h); 2020-11-27 18:45 to 2020-11-29 23:05 (3.2 h); 2020-12-24 17:59 to 2020-12-27 23:05 (3.9 h); 2020-12-31 17:59 to 2021-01-01 00:00 (3.9 h) |  |  |  |  |  | kept |  |
| t2 | 2017Q1 | 2017-01-03 | 2017-04-01 | 87756 | 84915.6 | 1.0334 | 4.33 | 2 | 2017-01-16 17:41 to 2017-01-16 23:00 (4.2 h); 2017-02-20 17:35 to 2017-02-20 22:59 (4.3 h) |  |  |  |  |  | kept |  |
| t2 | 2017Q2 | 2017-04-01 | 2017-07-01 | 88092 | 87786.5 | 1.0035 | 1.92 | 2 | 2017-05-29 17:44 to 2017-05-29 18:56 (1.2 h); 2017-05-29 19:00 to 2017-05-29 22:00 (1.9 h) |  |  |  |  |  | kept |  |
| t2 | 2017Q3 | 2017-07-01 | 2017-10-01 | 88838 | 90390.0 | 0.9828 | 6.12 | 3 | 2017-07-04 17:01 to 2017-07-04 22:00 (3.9 h); 2017-09-04 17:04 to 2017-09-04 22:00 (3.9 h); 2017-09-05 15:29 to 2017-09-05 22:46 (6.1 h) |  |  |  |  |  | kept |  |
| t2 | 2017Q4 | 2017-10-01 | 2018-01-01 | 87196 | 88262.5 | 0.9879 | 6.92 | 5 | 2017-11-03 02:25 to 2017-11-03 05:12 (2.8 h); 2017-11-23 18:54 to 2017-11-23 23:00 (3.0 h); 2017-11-24 18:46 to 2017-11-26 23:00 (3.1 h); 2017-12-05 08:59 to 2017-12-05 10:32 (1.6 h); 2017-12-22 21:59 to 2017-12-26 06:00 (6.9 h) |  |  |  |  |  | kept |  |
| t2 | 2018Q1 | 2018-01-01 | 2018-04-01 | 85769 | 86845.5 | 0.9876 | 6.92 | 3 | 2018-01-01 00:00 to 2018-01-02 06:00 (6.9 h); 2018-01-15 18:01 to 2018-01-15 23:01 (3.9 h); 2018-02-19 18:31 to 2018-02-19 23:01 (3.4 h) |  |  |  |  |  | kept |  |
| t2 | 2018Q2 | 2018-04-01 | 2018-07-01 | 88560 | 87786.5 | 1.0088 | 3.9 | 1 | 2018-05-28 17:01 to 2018-05-28 22:01 (3.9 h) |  |  |  |  |  | kept |  |
| t2 | 2018Q3 | 2018-07-01 | 2018-10-01 | 88347 | 90390.0 | 0.9774 | 3.9 | 2 | 2018-07-04 17:01 to 2018-07-04 22:01 (3.9 h); 2018-09-03 17:01 to 2018-09-03 22:01 (3.9 h) |  |  |  |  |  | kept |  |
| t2 | T2-stub | 2018-10-01 | 2018-11-13 | 42390 | 41253.1 | 1.0276 | 1.87 | 1 | 2018-10-26 19:03 to 2018-10-28 22:05 (1.9 h) |  |  |  |  |  | kept |  |
<!-- /bot_filters2:datarule-XAUUSDm -->

BTC (`datacheck --symbol BTCUSDm`):

<!-- bot_filters2:datarule-BTCUSDm -->
| window | period | start | end | m1_bars | expected_m1 | share | longest_hole_h | holes_over_1h | holes | sec_prepare | sec_rows | prep_m1_bars | tick_prepare | tick_rows | decision | reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t0 | 2018Q2 | 2018-04-01 | 2018-07-01 | 130388 | 130802.0 | 0.9968 | 1.98 | 5 | 2018-04-01 07:01 to 2018-04-01 09:00 (2.0 h); 2018-04-07 07:01 to 2018-04-07 09:00 (2.0 h); 2018-04-08 07:01 to 2018-04-08 09:00 (2.0 h); 2018-04-14 07:01 to 2018-04-14 09:00 (2.0 h); 2018-04-15 07:01 to 2018-04-15 09:00 (2.0 h) | ok | 7456821 | 130388 | ok | 7506184 | kept |  |
| t0 | 2018Q3 | 2018-07-01 | 2018-10-01 | 132348 | 132423.0 | 0.9994 | 1.5 | 1 | 2018-09-09 05:11 to 2018-09-09 06:41 (1.5 h) | ok | 7490479 | 132348 | ok | 7557596 | kept |  |
| t0 | T0-stub | 2018-10-01 | 2018-11-13 | 61503 | 61886.6 | 0.9938 | 5.4 | 1 | 2018-10-26 18:36 to 2018-10-27 00:00 (5.4 h) | ok | 3267693 | 61503 | ok | 3292024 | kept |  |
| t1 | T1-stub | 2018-11-13 | 2019-01-01 | 70459 | 70521.9 | 0.9991 | 0.93 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2019Q1 | 2019-01-01 | 2019-04-01 | 129596 | 130276.5 | 0.9948 | 0.0 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2019Q2 | 2019-04-01 | 2019-07-01 | 130987 | 130802.0 | 1.0014 | 0.77 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2019Q3 | 2019-07-01 | 2019-10-01 | 132472 | 132423.0 | 1.0004 | 0.08 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2019Q4 | 2019-10-01 | 2020-01-01 | 132467 | 132408.5 | 1.0004 | 0.05 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2020Q1 | 2020-01-01 | 2020-04-01 | 130957 | 130276.5 | 1.0052 | 1.17 | 1 | 2020-02-24 22:50 to 2020-02-25 00:00 (1.2 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q2 | 2020-04-01 | 2020-07-01 | 130617 | 130802.0 | 0.9986 | 5.77 | 1 | 2020-05-30 10:18 to 2020-05-30 16:04 (5.8 h) |  |  |  |  |  | kept |  |
| t1 | 2020Q3 | 2020-07-01 | 2020-10-01 | 132374 | 132423.0 | 0.9996 | 0.58 | 0 |  |  |  |  |  |  | kept |  |
| t1 | 2020Q4 | 2020-10-01 | 2021-01-01 | 132350 | 132408.5 | 0.9996 | 0.32 | 0 |  |  |  |  |  |  | kept |  |
<!-- /bot_filters2:datarule-BTCUSDm -->

The decisions are logged in `DEVIATIONS.md` before any Development variant runs where they differ from the plan's
expectations.

When the rule drops a period, each maximal stretch of consecutive kept periods is one continuous account that starts
flat, with its own per-second prepare (study 4's PREREG 3.7): the exam's continuous accounts are then named `T0-a`,
`T0-b` and so on and labelled, the base rate prepares per stretch, and the comparison's T0 account is cut to the longest
stretch and labelled. No prepare spans a dropped period.

## 4. The warm-up rule (PREREG 4.4)

Per symbol, timeframe, period and offset: the closed bars at each period's start against W, the merge checks (from the
data start plus 182 days on T1 and T2, both offsets run; plus 7 days on all windows, the weaker check on T0) as pass
or fail with their merge bars, and the zero-volume runs of BTC's Binance volume (VST 10 bars, the MFI of RMI and AT 14)
with their effect. A merge bar is named by its open time, UTC; "-" where run A and run B do not agree to the end of the
data.

- The filters that read no study-4 port (E200, ADX20, DE50, PSX) need no merge check and are written first
  (`warmup --symbol S`).
- Each study-4 port's filters and Turtle exits are added once that port is reconciled (`warmup --symbol S --ports
  st,...`; a port is admitted with its porting notes in `backtest_results/tradeiq_supertrend/porting/`).
- The stacked bases' own filters are on gold's table: `SLOPE100-D1` by its 104 D1 bars; `MSD-D1` by its first ready
  day on gold (2017-01-21, study 2's DEVIATIONS MSD-P4) and a merge check from a second book that starts at the offset.
- Every row records the 12-hex blob of each study-4 port it read (`port_blobs`), on the warm-up rows and the
  eligibility rows as on the results. `MSD-D1`'s warm-up rows record study 2's MSD port, the code its merge check runs
  (a frozen file). If a port changes before this round's freeze (PREREG 3.2), `ports-check` lists
  the stale rows. `warmup` computes the port's items again and fixes their eligibility again, appending the new rows
  after the old ones (the readers take the last row of each key). That rerun is logged in `DEVIATIONS.md`. `dev` and
  `pairs` refuse a filter whose warm-up or eligibility rows read another blob, and the exam and the base rate refuse
  stale warm-up rows.

**The gates before a Development run** (PREREG 11, step 4). Apart from the base and the always-allow filter, no
variant runs until:
1. its base's identity check has passed (section 2);
2. this round's `DEVIATIONS.md` holds the entry of PREREG 12, item 7: what the drafts printed about bars outside
   2021-01-01 to 2026-11-13 before the freeze. It gates every single, pair and Turtle exit;
3. for a variant that reads a study-4 port: the port is admitted (`--ports`, with its porting notes) and
   `DEVIATIONS.md` holds the entry of PREREG 12, item 6 that names the port's file;
4. its filters' warm-up rows and eligibility are fixed on the port blobs of now (section 5).

The code recognises such an entry by its title. It is a heading or a list item of `DEVIATIONS.md` whose title begins
with `PREREG 12, item 7` or `PREREG 12, item 6`. An entry number such as `D3.` and bold marks may come first. Item 6's
title names, on the same line, the file of each port it covers. For example:

    ## D2. PREREG 12, item 7: what the drafts printed about bars outside 2021-01-01 to 2026-11-13 before the freeze
    ## D4. PREREG 12, item 6: tradeiq3_ind_st.py, tradeiq3_ind_pmax.py (what the port work wrote after 02:20 IST)

A mention of an item, or of a port's file, inside another entry's text does not count.

Gold:

<!-- bot_filters2:warmup-XAUUSDm -->
Closed bars at each period's start (per timeframe):

| tf | window | period | start | closed bars at the start |
|---|---|---|---|---|
| H1 | t0 | 2016Q2 | 2016-04-01 | 1324 |
| H1 | t0 | 2016Q3 | 2016-07-01 | 2775 |
| H1 | t0 | 2016Q4 | 2016-10-01 | 4283 |
| H1 | t1 | T1-stub | 2018-11-13 | 16801 |
| H1 | t1 | 2019Q1 | 2019-01-01 | 17564 |
| H1 | t1 | 2019Q2 | 2019-04-01 | 19005 |
| H1 | t1 | 2019Q3 | 2019-07-01 | 20471 |
| H1 | t1 | 2019Q4 | 2019-10-01 | 21981 |
| H1 | t1 | 2020Q1 | 2020-01-01 | 23452 |
| H1 | t1 | 2020Q2 | 2020-04-01 | 24915 |
| H1 | t1 | 2020Q3 | 2020-07-01 | 26383 |
| H1 | t1 | 2020Q4 | 2020-10-01 | 27893 |
| H1 | t2 | 2017Q1 | 2017-01-03 | 5766 |
| H1 | t2 | 2017Q2 | 2017-04-01 | 7273 |
| H1 | t2 | 2017Q3 | 2017-07-01 | 8760 |
| H1 | t2 | 2017Q4 | 2017-10-01 | 10245 |
| H1 | t2 | 2018Q1 | 2018-01-01 | 11702 |
| H1 | t2 | 2018Q2 | 2018-04-01 | 13136 |
| H1 | t2 | 2018Q3 | 2018-07-01 | 14615 |
| H1 | t2 | T2-stub | 2018-10-01 | 16092 |
| H4 | t0 | 2016Q2 | 2016-04-01 | 350 |
| H4 | t0 | 2016Q3 | 2016-07-01 | 742 |
| H4 | t0 | 2016Q4 | 2016-10-01 | 1150 |
| H4 | t1 | T1-stub | 2018-11-13 | 4523 |
| H4 | t1 | 2019Q1 | 2019-01-01 | 4731 |
| H4 | t1 | 2019Q2 | 2019-04-01 | 5122 |
| H4 | t1 | 2019Q3 | 2019-07-01 | 5518 |
| H4 | t1 | 2019Q4 | 2019-10-01 | 5927 |
| H4 | t1 | 2020Q1 | 2020-01-01 | 6326 |
| H4 | t1 | 2020Q2 | 2020-04-01 | 6723 |
| H4 | t1 | 2020Q3 | 2020-07-01 | 7120 |
| H4 | t1 | 2020Q4 | 2020-10-01 | 7528 |
| H4 | t2 | 2017Q1 | 2017-01-03 | 1545 |
| H4 | t2 | 2017Q2 | 2017-04-01 | 1940 |
| H4 | t2 | 2017Q3 | 2017-07-01 | 2339 |
| H4 | t2 | 2017Q4 | 2017-10-01 | 2741 |
| H4 | t2 | 2018Q1 | 2018-01-01 | 3135 |
| H4 | t2 | 2018Q2 | 2018-04-01 | 3525 |
| H4 | t2 | 2018Q3 | 2018-07-01 | 3928 |
| H4 | t2 | T2-stub | 2018-10-01 | 4332 |
| D1 | t0 | 2016Q2 | 2016-04-01 | 57 |
| D1 | t0 | 2016Q3 | 2016-07-01 | 121 |
| D1 | t0 | 2016Q4 | 2016-10-01 | 187 |
| D1 | t1 | T1-stub | 2018-11-13 | 732 |
| D1 | t1 | 2019Q1 | 2019-01-01 | 766 |
| D1 | t1 | 2019Q2 | 2019-04-01 | 829 |
| D1 | t1 | 2019Q3 | 2019-07-01 | 893 |
| D1 | t1 | 2019Q4 | 2019-10-01 | 959 |
| D1 | t1 | 2020Q1 | 2020-01-01 | 1024 |
| D1 | t1 | 2020Q2 | 2020-04-01 | 1088 |
| D1 | t1 | 2020Q3 | 2020-07-01 | 1152 |
| D1 | t1 | 2020Q4 | 2020-10-01 | 1218 |
| D1 | t2 | 2017Q1 | 2017-01-03 | 251 |
| D1 | t2 | 2017Q2 | 2017-04-01 | 315 |
| D1 | t2 | 2017Q3 | 2017-07-01 | 379 |
| D1 | t2 | 2017Q4 | 2017-10-01 | 444 |
| D1 | t2 | 2018Q1 | 2018-01-01 | 508 |
| D1 | t2 | 2018Q2 | 2018-04-01 | 571 |
| D1 | t2 | 2018Q3 | 2018-07-01 | 636 |
| D1 | t2 | T2-stub | 2018-10-01 | 701 |

Merge checks (pass or fail, merge bars; no value):

| item | window | period | merge | merge_bars | zero_volume | zero_runs | port_blobs |
|---|---|---|---|---|---|---|---|
| MSD-D1 | t0 | 2016Q2 | 7d: pass | 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t0 | 2016Q3 | 7d: pass | 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t0 | 2016Q4 | 7d: pass | 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2017Q1 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2017Q2 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2017Q3 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2017Q4 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2018Q1 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2018Q2 | 182d: fail; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| MSD-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: -; 7d: - | none |  | msd=6dc2ce35e979 |
| ST-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 21:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-20 12:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| ST-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | st=c8118961851e |
| PMAX-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-12 10:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-27 12:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | pmax=cf11f7780def |
| PPST-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 08:00; 7d: 2016-01-11 08:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 12:00; 7d: 2016-01-12 16:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-17 00:00; 7d: 2016-01-27 00:00 | none |  | ppst=e56156721043 |
| AT-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-04 15:00; 7d: 2016-01-13 17:00 | none |  | at=7c4db655d08e |
| AT-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-06 20:00; 7d: 2016-01-20 12:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-08-03 00:00; 7d: 2016-02-05 00:00 | none |  | at=7c4db655d08e |
| RMI-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 16:00; 7d: 2016-01-11 18:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-03-16 00:00 | none |  | rmi=a3177ee23a8a |
| VST-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-05 22:00; 7d: 2016-01-11 09:00 | none |  | vst=f68e38651ada |
| VST-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 12:00; 7d: 2016-01-13 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-10-04 00:00; 7d: 2016-02-04 00:00 | none |  | vst=f68e38651ada |
| SMB-H1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-07-12 16:00; 7d: 2016-01-14 17:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | 2016Q2 | 7d: pass | 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | 2016Q3 | 7d: pass | 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | 2016Q4 | 7d: pass | 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2017Q1 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2017Q2 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2016-08-24 12:00; 7d: 2016-03-03 12:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | 2016Q2 | 7d: pass | 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | 2016Q3 | 7d: pass | 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | 2016Q4 | 7d: pass | 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2017Q1 | 182d: fail; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2017Q2 | 182d: fail; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2017Q3 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2017Q4 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2018Q1 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2018Q2 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | 2018Q3 | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t2 | T2-stub | 182d: pass; 7d: pass | 182d: 2017-04-11 00:00; 7d: 2016-01-12 00:00 | none |  | smb=08f41ae7875d |

Examinability per item and period:

| item | W | window | period | bars | formula | examinable | reason |
|---|---|---|---|---|---|---|---|
| PSX-H1 | 127 | t0 | 2016Q2 | 1324 | True | True |  |
| PSX-H1 | 127 | t0 | 2016Q3 | 2775 | True | True |  |
| PSX-H1 | 127 | t0 | 2016Q4 | 4283 | True | True |  |
| PSX-H1 | 127 | t1 | T1-stub | 16801 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q1 | 17564 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q2 | 19005 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q3 | 20471 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q4 | 21981 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q1 | 23452 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q2 | 24915 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q3 | 26383 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q4 | 27893 | True | True |  |
| PSX-H1 | 127 | t2 | 2017Q1 | 5766 | True | True |  |
| PSX-H1 | 127 | t2 | 2017Q2 | 7273 | True | True |  |
| PSX-H1 | 127 | t2 | 2017Q3 | 8760 | True | True |  |
| PSX-H1 | 127 | t2 | 2017Q4 | 10245 | True | True |  |
| PSX-H1 | 127 | t2 | 2018Q1 | 11702 | True | True |  |
| PSX-H1 | 127 | t2 | 2018Q2 | 13136 | True | True |  |
| PSX-H1 | 127 | t2 | 2018Q3 | 14615 | True | True |  |
| PSX-H1 | 127 | t2 | T2-stub | 16092 | True | True |  |
| PSX-H4 | 205 | t0 | 2016Q2 | 350 | True | True |  |
| PSX-H4 | 205 | t0 | 2016Q3 | 742 | True | True |  |
| PSX-H4 | 205 | t0 | 2016Q4 | 1150 | True | True |  |
| PSX-H4 | 205 | t1 | T1-stub | 4523 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q1 | 4731 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q2 | 5122 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q3 | 5518 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q4 | 5927 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q1 | 6326 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q2 | 6723 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q3 | 7120 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q4 | 7528 | True | True |  |
| PSX-H4 | 205 | t2 | 2017Q1 | 1545 | True | True |  |
| PSX-H4 | 205 | t2 | 2017Q2 | 1940 | True | True |  |
| PSX-H4 | 205 | t2 | 2017Q3 | 2339 | True | True |  |
| PSX-H4 | 205 | t2 | 2017Q4 | 2741 | True | True |  |
| PSX-H4 | 205 | t2 | 2018Q1 | 3135 | True | True |  |
| PSX-H4 | 205 | t2 | 2018Q2 | 3525 | True | True |  |
| PSX-H4 | 205 | t2 | 2018Q3 | 3928 | True | True |  |
| PSX-H4 | 205 | t2 | T2-stub | 4332 | True | True |  |
| PSX-D1 | 205 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 205 |
| PSX-D1 | 205 | t0 | 2016Q3 | 121 | False | False | warm-up: 121 closed bars, W = 205 |
| PSX-D1 | 205 | t0 | 2016Q4 | 187 | False | False | warm-up: 187 closed bars, W = 205 |
| PSX-D1 | 205 | t1 | T1-stub | 732 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q1 | 766 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q2 | 829 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q3 | 893 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q4 | 959 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q1 | 1024 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q2 | 1088 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q3 | 1152 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q4 | 1218 | True | True |  |
| PSX-D1 | 205 | t2 | 2017Q1 | 251 | True | True |  |
| PSX-D1 | 205 | t2 | 2017Q2 | 315 | True | True |  |
| PSX-D1 | 205 | t2 | 2017Q3 | 379 | True | True |  |
| PSX-D1 | 205 | t2 | 2017Q4 | 444 | True | True |  |
| PSX-D1 | 205 | t2 | 2018Q1 | 508 | True | True |  |
| PSX-D1 | 205 | t2 | 2018Q2 | 571 | True | True |  |
| PSX-D1 | 205 | t2 | 2018Q3 | 636 | True | True |  |
| PSX-D1 | 205 | t2 | T2-stub | 701 | True | True |  |
| E200-H1 | 461 | t0 | 2016Q2 | 1324 | True | True |  |
| E200-H1 | 461 | t0 | 2016Q3 | 2775 | True | True |  |
| E200-H1 | 461 | t0 | 2016Q4 | 4283 | True | True |  |
| E200-H1 | 461 | t1 | T1-stub | 16801 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q1 | 17564 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q2 | 19005 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q3 | 20471 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q4 | 21981 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q1 | 23452 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q2 | 24915 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q3 | 26383 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q4 | 27893 | True | True |  |
| E200-H1 | 461 | t2 | 2017Q1 | 5766 | True | True |  |
| E200-H1 | 461 | t2 | 2017Q2 | 7273 | True | True |  |
| E200-H1 | 461 | t2 | 2017Q3 | 8760 | True | True |  |
| E200-H1 | 461 | t2 | 2017Q4 | 10245 | True | True |  |
| E200-H1 | 461 | t2 | 2018Q1 | 11702 | True | True |  |
| E200-H1 | 461 | t2 | 2018Q2 | 13136 | True | True |  |
| E200-H1 | 461 | t2 | 2018Q3 | 14615 | True | True |  |
| E200-H1 | 461 | t2 | T2-stub | 16092 | True | True |  |
| E200-H4 | 461 | t0 | 2016Q2 | 350 | False | False | warm-up: 350 closed bars, W = 461 |
| E200-H4 | 461 | t0 | 2016Q3 | 742 | True | True |  |
| E200-H4 | 461 | t0 | 2016Q4 | 1150 | True | True |  |
| E200-H4 | 461 | t1 | T1-stub | 4523 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q1 | 4731 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q2 | 5122 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q3 | 5518 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q4 | 5927 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q1 | 6326 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q2 | 6723 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q3 | 7120 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q4 | 7528 | True | True |  |
| E200-H4 | 461 | t2 | 2017Q1 | 1545 | True | True |  |
| E200-H4 | 461 | t2 | 2017Q2 | 1940 | True | True |  |
| E200-H4 | 461 | t2 | 2017Q3 | 2339 | True | True |  |
| E200-H4 | 461 | t2 | 2017Q4 | 2741 | True | True |  |
| E200-H4 | 461 | t2 | 2018Q1 | 3135 | True | True |  |
| E200-H4 | 461 | t2 | 2018Q2 | 3525 | True | True |  |
| E200-H4 | 461 | t2 | 2018Q3 | 3928 | True | True |  |
| E200-H4 | 461 | t2 | T2-stub | 4332 | True | True |  |
| E200-D1 | 461 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 461 |
| E200-D1 | 461 | t0 | 2016Q3 | 121 | False | False | warm-up: 121 closed bars, W = 461 |
| E200-D1 | 461 | t0 | 2016Q4 | 187 | False | False | warm-up: 187 closed bars, W = 461 |
| E200-D1 | 461 | t1 | T1-stub | 732 | True | True |  |
| E200-D1 | 461 | t1 | 2019Q1 | 766 | True | True |  |
| E200-D1 | 461 | t1 | 2019Q2 | 829 | True | True |  |
| E200-D1 | 461 | t1 | 2019Q3 | 893 | True | True |  |
| E200-D1 | 461 | t1 | 2019Q4 | 959 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q1 | 1024 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q2 | 1088 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q3 | 1152 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q4 | 1218 | True | True |  |
| E200-D1 | 461 | t2 | 2017Q1 | 251 | False | False | warm-up: 251 closed bars, W = 461 |
| E200-D1 | 461 | t2 | 2017Q2 | 315 | False | False | warm-up: 315 closed bars, W = 461 |
| E200-D1 | 461 | t2 | 2017Q3 | 379 | False | False | warm-up: 379 closed bars, W = 461 |
| E200-D1 | 461 | t2 | 2017Q4 | 444 | False | False | warm-up: 444 closed bars, W = 461 |
| E200-D1 | 461 | t2 | 2018Q1 | 508 | True | True |  |
| E200-D1 | 461 | t2 | 2018Q2 | 571 | True | True |  |
| E200-D1 | 461 | t2 | 2018Q3 | 636 | True | True |  |
| E200-D1 | 461 | t2 | T2-stub | 701 | True | True |  |
| ADX20-H1 | 90 | t0 | 2016Q2 | 1324 | True | True |  |
| ADX20-H1 | 90 | t0 | 2016Q3 | 2775 | True | True |  |
| ADX20-H1 | 90 | t0 | 2016Q4 | 4283 | True | True |  |
| ADX20-H1 | 90 | t1 | T1-stub | 16801 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q1 | 17564 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q2 | 19005 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q3 | 20471 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q4 | 21981 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q1 | 23452 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q2 | 24915 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q3 | 26383 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q4 | 27893 | True | True |  |
| ADX20-H1 | 90 | t2 | 2017Q1 | 5766 | True | True |  |
| ADX20-H1 | 90 | t2 | 2017Q2 | 7273 | True | True |  |
| ADX20-H1 | 90 | t2 | 2017Q3 | 8760 | True | True |  |
| ADX20-H1 | 90 | t2 | 2017Q4 | 10245 | True | True |  |
| ADX20-H1 | 90 | t2 | 2018Q1 | 11702 | True | True |  |
| ADX20-H1 | 90 | t2 | 2018Q2 | 13136 | True | True |  |
| ADX20-H1 | 90 | t2 | 2018Q3 | 14615 | True | True |  |
| ADX20-H1 | 90 | t2 | T2-stub | 16092 | True | True |  |
| ADX20-H4 | 90 | t0 | 2016Q2 | 350 | True | True |  |
| ADX20-H4 | 90 | t0 | 2016Q3 | 742 | True | True |  |
| ADX20-H4 | 90 | t0 | 2016Q4 | 1150 | True | True |  |
| ADX20-H4 | 90 | t1 | T1-stub | 4523 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q1 | 4731 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q2 | 5122 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q3 | 5518 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q4 | 5927 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q1 | 6326 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q2 | 6723 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q3 | 7120 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q4 | 7528 | True | True |  |
| ADX20-H4 | 90 | t2 | 2017Q1 | 1545 | True | True |  |
| ADX20-H4 | 90 | t2 | 2017Q2 | 1940 | True | True |  |
| ADX20-H4 | 90 | t2 | 2017Q3 | 2339 | True | True |  |
| ADX20-H4 | 90 | t2 | 2017Q4 | 2741 | True | True |  |
| ADX20-H4 | 90 | t2 | 2018Q1 | 3135 | True | True |  |
| ADX20-H4 | 90 | t2 | 2018Q2 | 3525 | True | True |  |
| ADX20-H4 | 90 | t2 | 2018Q3 | 3928 | True | True |  |
| ADX20-H4 | 90 | t2 | T2-stub | 4332 | True | True |  |
| ADX20-D1 | 90 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 90 |
| ADX20-D1 | 90 | t0 | 2016Q3 | 121 | True | True |  |
| ADX20-D1 | 90 | t0 | 2016Q4 | 187 | True | True |  |
| ADX20-D1 | 90 | t1 | T1-stub | 732 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q1 | 766 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q2 | 829 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q3 | 893 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q4 | 959 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q1 | 1024 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q2 | 1088 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q3 | 1152 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q4 | 1218 | True | True |  |
| ADX20-D1 | 90 | t2 | 2017Q1 | 251 | True | True |  |
| ADX20-D1 | 90 | t2 | 2017Q2 | 315 | True | True |  |
| ADX20-D1 | 90 | t2 | 2017Q3 | 379 | True | True |  |
| ADX20-D1 | 90 | t2 | 2017Q4 | 444 | True | True |  |
| ADX20-D1 | 90 | t2 | 2018Q1 | 508 | True | True |  |
| ADX20-D1 | 90 | t2 | 2018Q2 | 571 | True | True |  |
| ADX20-D1 | 90 | t2 | 2018Q3 | 636 | True | True |  |
| ADX20-D1 | 90 | t2 | T2-stub | 701 | True | True |  |
| DE50-D1 | 116 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 116 |
| DE50-D1 | 116 | t0 | 2016Q3 | 121 | True | True |  |
| DE50-D1 | 116 | t0 | 2016Q4 | 187 | True | True |  |
| DE50-D1 | 116 | t1 | T1-stub | 732 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q1 | 766 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q2 | 829 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q3 | 893 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q4 | 959 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q1 | 1024 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q2 | 1088 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q3 | 1152 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q4 | 1218 | True | True |  |
| DE50-D1 | 116 | t2 | 2017Q1 | 251 | True | True |  |
| DE50-D1 | 116 | t2 | 2017Q2 | 315 | True | True |  |
| DE50-D1 | 116 | t2 | 2017Q3 | 379 | True | True |  |
| DE50-D1 | 116 | t2 | 2017Q4 | 444 | True | True |  |
| DE50-D1 | 116 | t2 | 2018Q1 | 508 | True | True |  |
| DE50-D1 | 116 | t2 | 2018Q2 | 571 | True | True |  |
| DE50-D1 | 116 | t2 | 2018Q3 | 636 | True | True |  |
| DE50-D1 | 116 | t2 | T2-stub | 701 | True | True |  |
| SLOPE100-D1 | 104 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 104 |
| SLOPE100-D1 | 104 | t0 | 2016Q3 | 121 | True | True |  |
| SLOPE100-D1 | 104 | t0 | 2016Q4 | 187 | True | True |  |
| SLOPE100-D1 | 104 | t1 | T1-stub | 732 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2019Q1 | 766 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2019Q2 | 829 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2019Q3 | 893 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2019Q4 | 959 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2020Q1 | 1024 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2020Q2 | 1088 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2020Q3 | 1152 | True | True |  |
| SLOPE100-D1 | 104 | t1 | 2020Q4 | 1218 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2017Q1 | 251 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2017Q2 | 315 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2017Q3 | 379 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2017Q4 | 444 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2018Q1 | 508 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2018Q2 | 571 | True | True |  |
| SLOPE100-D1 | 104 | t2 | 2018Q3 | 636 | True | True |  |
| SLOPE100-D1 | 104 | t2 | T2-stub | 701 | True | True |  |
| MSD-D1 | 0 | t0 | 2016Q2 | 57 | False | False | warm-up: not ready at the period's start |
| MSD-D1 | 0 | t0 | 2016Q3 | 121 | False | False | warm-up: not ready at the period's start |
| MSD-D1 | 0 | t0 | 2016Q4 | 187 | False | False | warm-up: not ready at the period's start |
| MSD-D1 | 0 | t1 | T1-stub | 732 | True | True |  |
| MSD-D1 | 0 | t1 | 2019Q1 | 766 | True | True |  |
| MSD-D1 | 0 | t1 | 2019Q2 | 829 | True | True |  |
| MSD-D1 | 0 | t1 | 2019Q3 | 893 | True | True |  |
| MSD-D1 | 0 | t1 | 2019Q4 | 959 | True | True |  |
| MSD-D1 | 0 | t1 | 2020Q1 | 1024 | True | True |  |
| MSD-D1 | 0 | t1 | 2020Q2 | 1088 | True | True |  |
| MSD-D1 | 0 | t1 | 2020Q3 | 1152 | True | True |  |
| MSD-D1 | 0 | t1 | 2020Q4 | 1218 | True | True |  |
| MSD-D1 | 0 | t2 | 2017Q1 | 251 | False | False | warm-up: not ready at the period's start; warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2017Q2 | 315 | True | False | warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2017Q3 | 379 | True | False | warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2017Q4 | 444 | True | False | warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2018Q1 | 508 | True | False | warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2018Q2 | 571 | True | False | warm-up: a merge check fails |
| MSD-D1 | 0 | t2 | 2018Q3 | 636 | True | True |  |
| MSD-D1 | 0 | t2 | T2-stub | 701 | True | True |  |
| ST-H1 | 53 | t0 | 2016Q2 | 1324 | True | True |  |
| ST-H1 | 53 | t0 | 2016Q3 | 2775 | True | True |  |
| ST-H1 | 53 | t0 | 2016Q4 | 4283 | True | True |  |
| ST-H1 | 53 | t1 | T1-stub | 16801 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q1 | 17564 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q2 | 19005 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q3 | 20471 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q4 | 21981 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q1 | 23452 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q2 | 24915 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q3 | 26383 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q4 | 27893 | True | True |  |
| ST-H1 | 53 | t2 | 2017Q1 | 5766 | True | True |  |
| ST-H1 | 53 | t2 | 2017Q2 | 7273 | True | True |  |
| ST-H1 | 53 | t2 | 2017Q3 | 8760 | True | True |  |
| ST-H1 | 53 | t2 | 2017Q4 | 10245 | True | True |  |
| ST-H1 | 53 | t2 | 2018Q1 | 11702 | True | True |  |
| ST-H1 | 53 | t2 | 2018Q2 | 13136 | True | True |  |
| ST-H1 | 53 | t2 | 2018Q3 | 14615 | True | True |  |
| ST-H1 | 53 | t2 | T2-stub | 16092 | True | True |  |
| ST-H4 | 53 | t0 | 2016Q2 | 350 | True | True |  |
| ST-H4 | 53 | t0 | 2016Q3 | 742 | True | True |  |
| ST-H4 | 53 | t0 | 2016Q4 | 1150 | True | True |  |
| ST-H4 | 53 | t1 | T1-stub | 4523 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q1 | 4731 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q2 | 5122 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q3 | 5518 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q4 | 5927 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q1 | 6326 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q2 | 6723 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q3 | 7120 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q4 | 7528 | True | True |  |
| ST-H4 | 53 | t2 | 2017Q1 | 1545 | True | True |  |
| ST-H4 | 53 | t2 | 2017Q2 | 1940 | True | True |  |
| ST-H4 | 53 | t2 | 2017Q3 | 2339 | True | True |  |
| ST-H4 | 53 | t2 | 2017Q4 | 2741 | True | True |  |
| ST-H4 | 53 | t2 | 2018Q1 | 3135 | True | True |  |
| ST-H4 | 53 | t2 | 2018Q2 | 3525 | True | True |  |
| ST-H4 | 53 | t2 | 2018Q3 | 3928 | True | True |  |
| ST-H4 | 53 | t2 | T2-stub | 4332 | True | True |  |
| ST-D1 | 53 | t0 | 2016Q2 | 57 | True | True |  |
| ST-D1 | 53 | t0 | 2016Q3 | 121 | True | True |  |
| ST-D1 | 53 | t0 | 2016Q4 | 187 | True | True |  |
| ST-D1 | 53 | t1 | T1-stub | 732 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q1 | 766 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q2 | 829 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q3 | 893 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q4 | 959 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q1 | 1024 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q2 | 1088 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q3 | 1152 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q4 | 1218 | True | True |  |
| ST-D1 | 53 | t2 | 2017Q1 | 251 | True | True |  |
| ST-D1 | 53 | t2 | 2017Q2 | 315 | True | True |  |
| ST-D1 | 53 | t2 | 2017Q3 | 379 | True | True |  |
| ST-D1 | 53 | t2 | 2017Q4 | 444 | True | True |  |
| ST-D1 | 53 | t2 | 2018Q1 | 508 | True | True |  |
| ST-D1 | 53 | t2 | 2018Q2 | 571 | True | True |  |
| ST-D1 | 53 | t2 | 2018Q3 | 636 | True | True |  |
| ST-D1 | 53 | t2 | T2-stub | 701 | True | True |  |
| PMAX-H1 | 53 | t0 | 2016Q2 | 1324 | True | True |  |
| PMAX-H1 | 53 | t0 | 2016Q3 | 2775 | True | True |  |
| PMAX-H1 | 53 | t0 | 2016Q4 | 4283 | True | True |  |
| PMAX-H1 | 53 | t1 | T1-stub | 16801 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q1 | 17564 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q2 | 19005 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q3 | 20471 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q4 | 21981 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q1 | 23452 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q2 | 24915 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q3 | 26383 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q4 | 27893 | True | True |  |
| PMAX-H1 | 53 | t2 | 2017Q1 | 5766 | True | True |  |
| PMAX-H1 | 53 | t2 | 2017Q2 | 7273 | True | True |  |
| PMAX-H1 | 53 | t2 | 2017Q3 | 8760 | True | True |  |
| PMAX-H1 | 53 | t2 | 2017Q4 | 10245 | True | True |  |
| PMAX-H1 | 53 | t2 | 2018Q1 | 11702 | True | True |  |
| PMAX-H1 | 53 | t2 | 2018Q2 | 13136 | True | True |  |
| PMAX-H1 | 53 | t2 | 2018Q3 | 14615 | True | True |  |
| PMAX-H1 | 53 | t2 | T2-stub | 16092 | True | True |  |
| PMAX-H4 | 53 | t0 | 2016Q2 | 350 | True | True |  |
| PMAX-H4 | 53 | t0 | 2016Q3 | 742 | True | True |  |
| PMAX-H4 | 53 | t0 | 2016Q4 | 1150 | True | True |  |
| PMAX-H4 | 53 | t1 | T1-stub | 4523 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q1 | 4731 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q2 | 5122 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q3 | 5518 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q4 | 5927 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q1 | 6326 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q2 | 6723 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q3 | 7120 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q4 | 7528 | True | True |  |
| PMAX-H4 | 53 | t2 | 2017Q1 | 1545 | True | True |  |
| PMAX-H4 | 53 | t2 | 2017Q2 | 1940 | True | True |  |
| PMAX-H4 | 53 | t2 | 2017Q3 | 2339 | True | True |  |
| PMAX-H4 | 53 | t2 | 2017Q4 | 2741 | True | True |  |
| PMAX-H4 | 53 | t2 | 2018Q1 | 3135 | True | True |  |
| PMAX-H4 | 53 | t2 | 2018Q2 | 3525 | True | True |  |
| PMAX-H4 | 53 | t2 | 2018Q3 | 3928 | True | True |  |
| PMAX-H4 | 53 | t2 | T2-stub | 4332 | True | True |  |
| PMAX-D1 | 53 | t0 | 2016Q2 | 57 | True | True |  |
| PMAX-D1 | 53 | t0 | 2016Q3 | 121 | True | True |  |
| PMAX-D1 | 53 | t0 | 2016Q4 | 187 | True | True |  |
| PMAX-D1 | 53 | t1 | T1-stub | 732 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q1 | 766 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q2 | 829 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q3 | 893 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q4 | 959 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q1 | 1024 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q2 | 1088 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q3 | 1152 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q4 | 1218 | True | True |  |
| PMAX-D1 | 53 | t2 | 2017Q1 | 251 | True | True |  |
| PMAX-D1 | 53 | t2 | 2017Q2 | 315 | True | True |  |
| PMAX-D1 | 53 | t2 | 2017Q3 | 379 | True | True |  |
| PMAX-D1 | 53 | t2 | 2017Q4 | 444 | True | True |  |
| PMAX-D1 | 53 | t2 | 2018Q1 | 508 | True | True |  |
| PMAX-D1 | 53 | t2 | 2018Q2 | 571 | True | True |  |
| PMAX-D1 | 53 | t2 | 2018Q3 | 636 | True | True |  |
| PMAX-D1 | 53 | t2 | T2-stub | 701 | True | True |  |
| PPST-H1 | 53 | t0 | 2016Q2 | 1324 | True | True |  |
| PPST-H1 | 53 | t0 | 2016Q3 | 2775 | True | True |  |
| PPST-H1 | 53 | t0 | 2016Q4 | 4283 | True | True |  |
| PPST-H1 | 53 | t1 | T1-stub | 16801 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q1 | 17564 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q2 | 19005 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q3 | 20471 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q4 | 21981 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q1 | 23452 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q2 | 24915 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q3 | 26383 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q4 | 27893 | True | True |  |
| PPST-H1 | 53 | t2 | 2017Q1 | 5766 | True | True |  |
| PPST-H1 | 53 | t2 | 2017Q2 | 7273 | True | True |  |
| PPST-H1 | 53 | t2 | 2017Q3 | 8760 | True | True |  |
| PPST-H1 | 53 | t2 | 2017Q4 | 10245 | True | True |  |
| PPST-H1 | 53 | t2 | 2018Q1 | 11702 | True | True |  |
| PPST-H1 | 53 | t2 | 2018Q2 | 13136 | True | True |  |
| PPST-H1 | 53 | t2 | 2018Q3 | 14615 | True | True |  |
| PPST-H1 | 53 | t2 | T2-stub | 16092 | True | True |  |
| PPST-H4 | 53 | t0 | 2016Q2 | 350 | True | True |  |
| PPST-H4 | 53 | t0 | 2016Q3 | 742 | True | True |  |
| PPST-H4 | 53 | t0 | 2016Q4 | 1150 | True | True |  |
| PPST-H4 | 53 | t1 | T1-stub | 4523 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q1 | 4731 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q2 | 5122 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q3 | 5518 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q4 | 5927 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q1 | 6326 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q2 | 6723 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q3 | 7120 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q4 | 7528 | True | True |  |
| PPST-H4 | 53 | t2 | 2017Q1 | 1545 | True | True |  |
| PPST-H4 | 53 | t2 | 2017Q2 | 1940 | True | True |  |
| PPST-H4 | 53 | t2 | 2017Q3 | 2339 | True | True |  |
| PPST-H4 | 53 | t2 | 2017Q4 | 2741 | True | True |  |
| PPST-H4 | 53 | t2 | 2018Q1 | 3135 | True | True |  |
| PPST-H4 | 53 | t2 | 2018Q2 | 3525 | True | True |  |
| PPST-H4 | 53 | t2 | 2018Q3 | 3928 | True | True |  |
| PPST-H4 | 53 | t2 | T2-stub | 4332 | True | True |  |
| PPST-D1 | 53 | t0 | 2016Q2 | 57 | True | True |  |
| PPST-D1 | 53 | t0 | 2016Q3 | 121 | True | True |  |
| PPST-D1 | 53 | t0 | 2016Q4 | 187 | True | True |  |
| PPST-D1 | 53 | t1 | T1-stub | 732 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q1 | 766 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q2 | 829 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q3 | 893 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q4 | 959 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q1 | 1024 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q2 | 1088 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q3 | 1152 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q4 | 1218 | True | True |  |
| PPST-D1 | 53 | t2 | 2017Q1 | 251 | True | True |  |
| PPST-D1 | 53 | t2 | 2017Q2 | 315 | True | True |  |
| PPST-D1 | 53 | t2 | 2017Q3 | 379 | True | True |  |
| PPST-D1 | 53 | t2 | 2017Q4 | 444 | True | True |  |
| PPST-D1 | 53 | t2 | 2018Q1 | 508 | True | True |  |
| PPST-D1 | 53 | t2 | 2018Q2 | 571 | True | True |  |
| PPST-D1 | 53 | t2 | 2018Q3 | 636 | True | True |  |
| PPST-D1 | 53 | t2 | T2-stub | 701 | True | True |  |
| AT-H1 | 17 | t0 | 2016Q2 | 1324 | True | True |  |
| AT-H1 | 17 | t0 | 2016Q3 | 2775 | True | True |  |
| AT-H1 | 17 | t0 | 2016Q4 | 4283 | True | True |  |
| AT-H1 | 17 | t1 | T1-stub | 16801 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q1 | 17564 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q2 | 19005 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q3 | 20471 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q4 | 21981 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q1 | 23452 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q2 | 24915 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q3 | 26383 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q4 | 27893 | True | True |  |
| AT-H1 | 17 | t2 | 2017Q1 | 5766 | True | True |  |
| AT-H1 | 17 | t2 | 2017Q2 | 7273 | True | True |  |
| AT-H1 | 17 | t2 | 2017Q3 | 8760 | True | True |  |
| AT-H1 | 17 | t2 | 2017Q4 | 10245 | True | True |  |
| AT-H1 | 17 | t2 | 2018Q1 | 11702 | True | True |  |
| AT-H1 | 17 | t2 | 2018Q2 | 13136 | True | True |  |
| AT-H1 | 17 | t2 | 2018Q3 | 14615 | True | True |  |
| AT-H1 | 17 | t2 | T2-stub | 16092 | True | True |  |
| AT-H4 | 17 | t0 | 2016Q2 | 350 | True | True |  |
| AT-H4 | 17 | t0 | 2016Q3 | 742 | True | True |  |
| AT-H4 | 17 | t0 | 2016Q4 | 1150 | True | True |  |
| AT-H4 | 17 | t1 | T1-stub | 4523 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q1 | 4731 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q2 | 5122 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q3 | 5518 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q4 | 5927 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q1 | 6326 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q2 | 6723 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q3 | 7120 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q4 | 7528 | True | True |  |
| AT-H4 | 17 | t2 | 2017Q1 | 1545 | True | True |  |
| AT-H4 | 17 | t2 | 2017Q2 | 1940 | True | True |  |
| AT-H4 | 17 | t2 | 2017Q3 | 2339 | True | True |  |
| AT-H4 | 17 | t2 | 2017Q4 | 2741 | True | True |  |
| AT-H4 | 17 | t2 | 2018Q1 | 3135 | True | True |  |
| AT-H4 | 17 | t2 | 2018Q2 | 3525 | True | True |  |
| AT-H4 | 17 | t2 | 2018Q3 | 3928 | True | True |  |
| AT-H4 | 17 | t2 | T2-stub | 4332 | True | True |  |
| AT-D1 | 17 | t0 | 2016Q2 | 57 | True | True |  |
| AT-D1 | 17 | t0 | 2016Q3 | 121 | True | True |  |
| AT-D1 | 17 | t0 | 2016Q4 | 187 | True | True |  |
| AT-D1 | 17 | t1 | T1-stub | 732 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q1 | 766 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q2 | 829 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q3 | 893 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q4 | 959 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q1 | 1024 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q2 | 1088 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q3 | 1152 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q4 | 1218 | True | True |  |
| AT-D1 | 17 | t2 | 2017Q1 | 251 | True | True |  |
| AT-D1 | 17 | t2 | 2017Q2 | 315 | True | True |  |
| AT-D1 | 17 | t2 | 2017Q3 | 379 | True | True |  |
| AT-D1 | 17 | t2 | 2017Q4 | 444 | True | True |  |
| AT-D1 | 17 | t2 | 2018Q1 | 508 | True | True |  |
| AT-D1 | 17 | t2 | 2018Q2 | 571 | True | True |  |
| AT-D1 | 17 | t2 | 2018Q3 | 636 | True | True |  |
| AT-D1 | 17 | t2 | T2-stub | 701 | True | True |  |
| RMI-H1 | 77 | t0 | 2016Q2 | 1324 | True | True |  |
| RMI-H1 | 77 | t0 | 2016Q3 | 2775 | True | True |  |
| RMI-H1 | 77 | t0 | 2016Q4 | 4283 | True | True |  |
| RMI-H1 | 77 | t1 | T1-stub | 16801 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q1 | 17564 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q2 | 19005 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q3 | 20471 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q4 | 21981 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q1 | 23452 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q2 | 24915 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q3 | 26383 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q4 | 27893 | True | True |  |
| RMI-H1 | 77 | t2 | 2017Q1 | 5766 | True | True |  |
| RMI-H1 | 77 | t2 | 2017Q2 | 7273 | True | True |  |
| RMI-H1 | 77 | t2 | 2017Q3 | 8760 | True | True |  |
| RMI-H1 | 77 | t2 | 2017Q4 | 10245 | True | True |  |
| RMI-H1 | 77 | t2 | 2018Q1 | 11702 | True | True |  |
| RMI-H1 | 77 | t2 | 2018Q2 | 13136 | True | True |  |
| RMI-H1 | 77 | t2 | 2018Q3 | 14615 | True | True |  |
| RMI-H1 | 77 | t2 | T2-stub | 16092 | True | True |  |
| RMI-H4 | 77 | t0 | 2016Q2 | 350 | True | True |  |
| RMI-H4 | 77 | t0 | 2016Q3 | 742 | True | True |  |
| RMI-H4 | 77 | t0 | 2016Q4 | 1150 | True | True |  |
| RMI-H4 | 77 | t1 | T1-stub | 4523 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q1 | 4731 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q2 | 5122 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q3 | 5518 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q4 | 5927 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q1 | 6326 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q2 | 6723 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q3 | 7120 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q4 | 7528 | True | True |  |
| RMI-H4 | 77 | t2 | 2017Q1 | 1545 | True | True |  |
| RMI-H4 | 77 | t2 | 2017Q2 | 1940 | True | True |  |
| RMI-H4 | 77 | t2 | 2017Q3 | 2339 | True | True |  |
| RMI-H4 | 77 | t2 | 2017Q4 | 2741 | True | True |  |
| RMI-H4 | 77 | t2 | 2018Q1 | 3135 | True | True |  |
| RMI-H4 | 77 | t2 | 2018Q2 | 3525 | True | True |  |
| RMI-H4 | 77 | t2 | 2018Q3 | 3928 | True | True |  |
| RMI-H4 | 77 | t2 | T2-stub | 4332 | True | True |  |
| RMI-D1 | 77 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 77 |
| RMI-D1 | 77 | t0 | 2016Q3 | 121 | True | True |  |
| RMI-D1 | 77 | t0 | 2016Q4 | 187 | True | True |  |
| RMI-D1 | 77 | t1 | T1-stub | 732 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q1 | 766 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q2 | 829 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q3 | 893 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q4 | 959 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q1 | 1024 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q2 | 1088 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q3 | 1152 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q4 | 1218 | True | True |  |
| RMI-D1 | 77 | t2 | 2017Q1 | 251 | True | True |  |
| RMI-D1 | 77 | t2 | 2017Q2 | 315 | True | True |  |
| RMI-D1 | 77 | t2 | 2017Q3 | 379 | True | True |  |
| RMI-D1 | 77 | t2 | 2017Q4 | 444 | True | True |  |
| RMI-D1 | 77 | t2 | 2018Q1 | 508 | True | True |  |
| RMI-D1 | 77 | t2 | 2018Q2 | 571 | True | True |  |
| RMI-D1 | 77 | t2 | 2018Q3 | 636 | True | True |  |
| RMI-D1 | 77 | t2 | T2-stub | 701 | True | True |  |
| VST-H1 | 117 | t0 | 2016Q2 | 1324 | True | True |  |
| VST-H1 | 117 | t0 | 2016Q3 | 2775 | True | True |  |
| VST-H1 | 117 | t0 | 2016Q4 | 4283 | True | True |  |
| VST-H1 | 117 | t1 | T1-stub | 16801 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q1 | 17564 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q2 | 19005 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q3 | 20471 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q4 | 21981 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q1 | 23452 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q2 | 24915 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q3 | 26383 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q4 | 27893 | True | True |  |
| VST-H1 | 117 | t2 | 2017Q1 | 5766 | True | True |  |
| VST-H1 | 117 | t2 | 2017Q2 | 7273 | True | True |  |
| VST-H1 | 117 | t2 | 2017Q3 | 8760 | True | True |  |
| VST-H1 | 117 | t2 | 2017Q4 | 10245 | True | True |  |
| VST-H1 | 117 | t2 | 2018Q1 | 11702 | True | True |  |
| VST-H1 | 117 | t2 | 2018Q2 | 13136 | True | True |  |
| VST-H1 | 117 | t2 | 2018Q3 | 14615 | True | True |  |
| VST-H1 | 117 | t2 | T2-stub | 16092 | True | True |  |
| VST-H4 | 117 | t0 | 2016Q2 | 350 | True | True |  |
| VST-H4 | 117 | t0 | 2016Q3 | 742 | True | True |  |
| VST-H4 | 117 | t0 | 2016Q4 | 1150 | True | True |  |
| VST-H4 | 117 | t1 | T1-stub | 4523 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q1 | 4731 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q2 | 5122 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q3 | 5518 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q4 | 5927 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q1 | 6326 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q2 | 6723 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q3 | 7120 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q4 | 7528 | True | True |  |
| VST-H4 | 117 | t2 | 2017Q1 | 1545 | True | True |  |
| VST-H4 | 117 | t2 | 2017Q2 | 1940 | True | True |  |
| VST-H4 | 117 | t2 | 2017Q3 | 2339 | True | True |  |
| VST-H4 | 117 | t2 | 2017Q4 | 2741 | True | True |  |
| VST-H4 | 117 | t2 | 2018Q1 | 3135 | True | True |  |
| VST-H4 | 117 | t2 | 2018Q2 | 3525 | True | True |  |
| VST-H4 | 117 | t2 | 2018Q3 | 3928 | True | True |  |
| VST-H4 | 117 | t2 | T2-stub | 4332 | True | True |  |
| VST-D1 | 117 | t0 | 2016Q2 | 57 | False | False | warm-up: 57 closed bars, W = 117 |
| VST-D1 | 117 | t0 | 2016Q3 | 121 | True | True |  |
| VST-D1 | 117 | t0 | 2016Q4 | 187 | True | True |  |
| VST-D1 | 117 | t1 | T1-stub | 732 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q1 | 766 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q2 | 829 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q3 | 893 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q4 | 959 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q1 | 1024 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q2 | 1088 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q3 | 1152 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q4 | 1218 | True | True |  |
| VST-D1 | 117 | t2 | 2017Q1 | 251 | True | True |  |
| VST-D1 | 117 | t2 | 2017Q2 | 315 | True | True |  |
| VST-D1 | 117 | t2 | 2017Q3 | 379 | True | True |  |
| VST-D1 | 117 | t2 | 2017Q4 | 444 | True | True |  |
| VST-D1 | 117 | t2 | 2018Q1 | 508 | True | True |  |
| VST-D1 | 117 | t2 | 2018Q2 | 571 | True | True |  |
| VST-D1 | 117 | t2 | 2018Q3 | 636 | True | True |  |
| VST-D1 | 117 | t2 | T2-stub | 701 | True | True |  |
| SMB-H1 | 50 | t0 | 2016Q2 | 1324 | True | True |  |
| SMB-H1 | 50 | t0 | 2016Q3 | 2775 | True | True |  |
| SMB-H1 | 50 | t0 | 2016Q4 | 4283 | True | True |  |
| SMB-H1 | 50 | t1 | T1-stub | 16801 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q1 | 17564 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q2 | 19005 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q3 | 20471 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q4 | 21981 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q1 | 23452 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q2 | 24915 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q3 | 26383 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q4 | 27893 | True | True |  |
| SMB-H1 | 50 | t2 | 2017Q1 | 5766 | True | True |  |
| SMB-H1 | 50 | t2 | 2017Q2 | 7273 | True | True |  |
| SMB-H1 | 50 | t2 | 2017Q3 | 8760 | True | True |  |
| SMB-H1 | 50 | t2 | 2017Q4 | 10245 | True | True |  |
| SMB-H1 | 50 | t2 | 2018Q1 | 11702 | True | True |  |
| SMB-H1 | 50 | t2 | 2018Q2 | 13136 | True | True |  |
| SMB-H1 | 50 | t2 | 2018Q3 | 14615 | True | True |  |
| SMB-H1 | 50 | t2 | T2-stub | 16092 | True | True |  |
| SMB-H4 | 50 | t0 | 2016Q2 | 350 | True | True |  |
| SMB-H4 | 50 | t0 | 2016Q3 | 742 | True | True |  |
| SMB-H4 | 50 | t0 | 2016Q4 | 1150 | True | True |  |
| SMB-H4 | 50 | t1 | T1-stub | 4523 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q1 | 4731 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q2 | 5122 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q3 | 5518 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q4 | 5927 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q1 | 6326 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q2 | 6723 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q3 | 7120 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q4 | 7528 | True | True |  |
| SMB-H4 | 50 | t2 | 2017Q1 | 1545 | True | True |  |
| SMB-H4 | 50 | t2 | 2017Q2 | 1940 | True | True |  |
| SMB-H4 | 50 | t2 | 2017Q3 | 2339 | True | True |  |
| SMB-H4 | 50 | t2 | 2017Q4 | 2741 | True | True |  |
| SMB-H4 | 50 | t2 | 2018Q1 | 3135 | True | True |  |
| SMB-H4 | 50 | t2 | 2018Q2 | 3525 | True | True |  |
| SMB-H4 | 50 | t2 | 2018Q3 | 3928 | True | True |  |
| SMB-H4 | 50 | t2 | T2-stub | 4332 | True | True |  |
| SMB-D1 | 50 | t0 | 2016Q2 | 57 | True | True |  |
| SMB-D1 | 50 | t0 | 2016Q3 | 121 | True | True |  |
| SMB-D1 | 50 | t0 | 2016Q4 | 187 | True | True |  |
| SMB-D1 | 50 | t1 | T1-stub | 732 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q1 | 766 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q2 | 829 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q3 | 893 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q4 | 959 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q1 | 1024 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q2 | 1088 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q3 | 1152 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q4 | 1218 | True | True |  |
| SMB-D1 | 50 | t2 | 2017Q1 | 251 | True | False | warm-up: a merge check fails |
| SMB-D1 | 50 | t2 | 2017Q2 | 315 | True | False | warm-up: a merge check fails |
| SMB-D1 | 50 | t2 | 2017Q3 | 379 | True | True |  |
| SMB-D1 | 50 | t2 | 2017Q4 | 444 | True | True |  |
| SMB-D1 | 50 | t2 | 2018Q1 | 508 | True | True |  |
| SMB-D1 | 50 | t2 | 2018Q2 | 571 | True | True |  |
| SMB-D1 | 50 | t2 | 2018Q3 | 636 | True | True |  |
| SMB-D1 | 50 | t2 | T2-stub | 701 | True | True |  |
<!-- /bot_filters2:warmup-XAUUSDm -->

BTC:

<!-- bot_filters2:warmup-BTCUSDm -->
Closed bars at each period's start (per timeframe):

| tf | window | period | start | closed bars at the start |
|---|---|---|---|---|
| H1 | t0 | 2018Q2 | 2018-04-01 | 2131 |
| H1 | t0 | 2018Q3 | 2018-07-01 | 4310 |
| H1 | t0 | T0-stub | 2018-10-01 | 6518 |
| H1 | t1 | T1-stub | 2018-11-13 | 7545 |
| H1 | t1 | 2019Q1 | 2019-01-01 | 8721 |
| H1 | t1 | 2019Q2 | 2019-04-01 | 10881 |
| H1 | t1 | 2019Q3 | 2019-07-01 | 13065 |
| H1 | t1 | 2019Q4 | 2019-10-01 | 15273 |
| H1 | t1 | 2020Q1 | 2020-01-01 | 17481 |
| H1 | t1 | 2020Q2 | 2020-04-01 | 19664 |
| H1 | t1 | 2020Q3 | 2020-07-01 | 21843 |
| H1 | t1 | 2020Q4 | 2020-10-01 | 24051 |
| H4 | t0 | 2018Q2 | 2018-04-01 | 540 |
| H4 | t0 | 2018Q3 | 2018-07-01 | 1086 |
| H4 | t0 | T0-stub | 2018-10-01 | 1638 |
| H4 | t1 | T1-stub | 2018-11-13 | 1895 |
| H4 | t1 | 2019Q1 | 2019-01-01 | 2189 |
| H4 | t1 | 2019Q2 | 2019-04-01 | 2729 |
| H4 | t1 | 2019Q3 | 2019-07-01 | 3275 |
| H4 | t1 | 2019Q4 | 2019-10-01 | 3827 |
| H4 | t1 | 2020Q1 | 2020-01-01 | 4379 |
| H4 | t1 | 2020Q2 | 2020-04-01 | 4925 |
| H4 | t1 | 2020Q3 | 2020-07-01 | 5470 |
| H4 | t1 | 2020Q4 | 2020-10-01 | 6022 |
| D1 | t0 | 2018Q2 | 2018-04-01 | 90 |
| D1 | t0 | 2018Q3 | 2018-07-01 | 181 |
| D1 | t0 | T0-stub | 2018-10-01 | 273 |
| D1 | t1 | T1-stub | 2018-11-13 | 316 |
| D1 | t1 | 2019Q1 | 2019-01-01 | 365 |
| D1 | t1 | 2019Q2 | 2019-04-01 | 455 |
| D1 | t1 | 2019Q3 | 2019-07-01 | 546 |
| D1 | t1 | 2019Q4 | 2019-10-01 | 638 |
| D1 | t1 | 2020Q1 | 2020-01-01 | 730 |
| D1 | t1 | 2020Q2 | 2020-04-01 | 821 |
| D1 | t1 | 2020Q3 | 2020-07-01 | 912 |
| D1 | t1 | 2020Q4 | 2020-10-01 | 1004 |

Merge checks (pass or fail, merge bars; no value):

| item | window | period | merge | merge_bars | zero_volume | zero_runs | port_blobs |
|---|---|---|---|---|---|---|---|
| ST-H1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| ST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | st=c8118961851e |
| PMAX-H1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-09 14:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 16:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PMAX-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-23 00:00; 7d: 2018-03-26 00:00 | none |  | pmax=cf11f7780def |
| PPST-H1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 09:00; 7d: 2018-01-08 14:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-03 12:00; 7d: 2018-01-16 04:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| PPST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 00:00; 7d: 2018-02-05 00:00 | none |  | ppst=e56156721043 |
| AT-H1 | t0 | 2018Q2 | 7d: pass; after zero volume: pass | 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t0 | 2018Q3 | 7d: pass; after zero volume: pass | 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t0 | T0-stub | 7d: pass; after zero volume: pass | 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | T1-stub | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 16:00; 7d: 2018-01-09 23:00; after zero volume: 2018-02-10 01:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | at=7c4db655d08e |
| AT-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-04 16:00; 7d: 2018-01-16 04:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| AT-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-01-25 00:00 | none |  | at=7c4db655d08e |
| RMI-H1 | t0 | 2018Q2 | 7d: pass; after zero volume: pass | 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t0 | 2018Q3 | 7d: pass; after zero volume: pass | 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t0 | T0-stub | 7d: pass; after zero volume: pass | 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | T1-stub | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-03 06:00; 7d: 2018-01-08 14:00; after zero volume: 2018-02-12 07:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | rmi=a3177ee23a8a |
| RMI-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-04 12:00; 7d: 2018-01-10 08:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| RMI-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-19 00:00; 7d: 2018-02-05 00:00 | none |  | rmi=a3177ee23a8a |
| VST-H1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-08 10:00 | inside the span | 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | vst=f68e38651ada |
| VST-H1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-08 10:00 | inside the span | 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars) | vst=f68e38651ada |
| VST-H1 | t0 | T0-stub | 7d: pass; after zero volume: pass | 7d: 2018-01-08 10:00; after zero volume: 2018-06-26 23:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | T1-stub | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2018-06-26 23:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2018-06-26 23:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00 | inside the span | 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars); 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass; after zero volume: pass | 182d: 2018-07-02 13:00; 7d: 2018-01-08 10:00; after zero volume: 2019-05-16 10:00 | before the span | 2018-02-08 01:00 to 2018-02-09 09:00 (32 bars); 2018-06-26 02:00 to 2018-06-26 12:00 (10 bars); 2019-05-15 03:00 to 2019-05-15 13:00 (10 bars) | vst=f68e38651ada |
| VST-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-10 08:00; 7d: 2018-01-09 16:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| VST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-12 00:00; 7d: 2018-01-18 00:00 | none |  | vst=f68e38651ada |
| SMB-H1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-10 09:00; 7d: 2018-01-16 01:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-17 16:00; 7d: 2018-01-31 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | T1-stub | 182d: fail; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| SMB-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-11-14 00:00; 7d: 2018-01-08 00:00 | none |  | smb=08f41ae7875d |
| X-ST-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | st=c8118961851e |
| X-ST-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-ST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | st=c8118961851e |
| X-PMAX-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 20:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PMAX-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-24 00:00; 7d: 2018-03-27 00:00 | none |  | pmax=cf11f7780def |
| X-PPST-H4 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t0 | T0-stub | 7d: pass | 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-H4 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-02 00:00; 7d: 2018-01-16 08:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-PPST-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-07-18 00:00; 7d: 2018-02-06 00:00 | none |  | ppst=e56156721043 |
| X-AT-D1 | t0 | 2018Q2 | 7d: pass | 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t0 | 2018Q3 | 7d: pass | 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t0 | T0-stub | 7d: pass | 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | T1-stub | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2019Q1 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2019Q2 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2019Q3 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2019Q4 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2020Q1 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2020Q2 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2020Q3 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |
| X-AT-D1 | t1 | 2020Q4 | 182d: pass; 7d: pass | 182d: 2018-08-06 00:00; 7d: 2018-01-22 00:00 | none |  | at=7c4db655d08e |

Examinability per item and period:

| item | W | window | period | bars | formula | examinable | reason |
|---|---|---|---|---|---|---|---|
| PSX-H1 | 127 | t0 | 2018Q2 | 2131 | True | True |  |
| PSX-H1 | 127 | t0 | 2018Q3 | 4310 | True | True |  |
| PSX-H1 | 127 | t0 | T0-stub | 6518 | True | True |  |
| PSX-H1 | 127 | t1 | T1-stub | 7545 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q1 | 8721 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q2 | 10881 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q3 | 13065 | True | True |  |
| PSX-H1 | 127 | t1 | 2019Q4 | 15273 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q1 | 17481 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q2 | 19664 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q3 | 21843 | True | True |  |
| PSX-H1 | 127 | t1 | 2020Q4 | 24051 | True | True |  |
| PSX-H4 | 205 | t0 | 2018Q2 | 540 | True | True |  |
| PSX-H4 | 205 | t0 | 2018Q3 | 1086 | True | True |  |
| PSX-H4 | 205 | t0 | T0-stub | 1638 | True | True |  |
| PSX-H4 | 205 | t1 | T1-stub | 1895 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q1 | 2189 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q2 | 2729 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q3 | 3275 | True | True |  |
| PSX-H4 | 205 | t1 | 2019Q4 | 3827 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q1 | 4379 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q2 | 4925 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q3 | 5470 | True | True |  |
| PSX-H4 | 205 | t1 | 2020Q4 | 6022 | True | True |  |
| PSX-D1 | 205 | t0 | 2018Q2 | 90 | False | False | warm-up: 90 closed bars, W = 205 |
| PSX-D1 | 205 | t0 | 2018Q3 | 181 | False | False | warm-up: 181 closed bars, W = 205 |
| PSX-D1 | 205 | t0 | T0-stub | 273 | True | True |  |
| PSX-D1 | 205 | t1 | T1-stub | 316 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q1 | 365 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q2 | 455 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q3 | 546 | True | True |  |
| PSX-D1 | 205 | t1 | 2019Q4 | 638 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q1 | 730 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q2 | 821 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q3 | 912 | True | True |  |
| PSX-D1 | 205 | t1 | 2020Q4 | 1004 | True | True |  |
| E200-H1 | 461 | t0 | 2018Q2 | 2131 | True | True |  |
| E200-H1 | 461 | t0 | 2018Q3 | 4310 | True | True |  |
| E200-H1 | 461 | t0 | T0-stub | 6518 | True | True |  |
| E200-H1 | 461 | t1 | T1-stub | 7545 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q1 | 8721 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q2 | 10881 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q3 | 13065 | True | True |  |
| E200-H1 | 461 | t1 | 2019Q4 | 15273 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q1 | 17481 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q2 | 19664 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q3 | 21843 | True | True |  |
| E200-H1 | 461 | t1 | 2020Q4 | 24051 | True | True |  |
| E200-H4 | 461 | t0 | 2018Q2 | 540 | True | True |  |
| E200-H4 | 461 | t0 | 2018Q3 | 1086 | True | True |  |
| E200-H4 | 461 | t0 | T0-stub | 1638 | True | True |  |
| E200-H4 | 461 | t1 | T1-stub | 1895 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q1 | 2189 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q2 | 2729 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q3 | 3275 | True | True |  |
| E200-H4 | 461 | t1 | 2019Q4 | 3827 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q1 | 4379 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q2 | 4925 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q3 | 5470 | True | True |  |
| E200-H4 | 461 | t1 | 2020Q4 | 6022 | True | True |  |
| E200-D1 | 461 | t0 | 2018Q2 | 90 | False | False | warm-up: 90 closed bars, W = 461 |
| E200-D1 | 461 | t0 | 2018Q3 | 181 | False | False | warm-up: 181 closed bars, W = 461 |
| E200-D1 | 461 | t0 | T0-stub | 273 | False | False | warm-up: 273 closed bars, W = 461 |
| E200-D1 | 461 | t1 | T1-stub | 316 | False | False | warm-up: 316 closed bars, W = 461 |
| E200-D1 | 461 | t1 | 2019Q1 | 365 | False | False | warm-up: 365 closed bars, W = 461 |
| E200-D1 | 461 | t1 | 2019Q2 | 455 | False | False | warm-up: 455 closed bars, W = 461 |
| E200-D1 | 461 | t1 | 2019Q3 | 546 | True | True |  |
| E200-D1 | 461 | t1 | 2019Q4 | 638 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q1 | 730 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q2 | 821 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q3 | 912 | True | True |  |
| E200-D1 | 461 | t1 | 2020Q4 | 1004 | True | True |  |
| ADX20-H1 | 90 | t0 | 2018Q2 | 2131 | True | True |  |
| ADX20-H1 | 90 | t0 | 2018Q3 | 4310 | True | True |  |
| ADX20-H1 | 90 | t0 | T0-stub | 6518 | True | True |  |
| ADX20-H1 | 90 | t1 | T1-stub | 7545 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q1 | 8721 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q2 | 10881 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q3 | 13065 | True | True |  |
| ADX20-H1 | 90 | t1 | 2019Q4 | 15273 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q1 | 17481 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q2 | 19664 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q3 | 21843 | True | True |  |
| ADX20-H1 | 90 | t1 | 2020Q4 | 24051 | True | True |  |
| ADX20-H4 | 90 | t0 | 2018Q2 | 540 | True | True |  |
| ADX20-H4 | 90 | t0 | 2018Q3 | 1086 | True | True |  |
| ADX20-H4 | 90 | t0 | T0-stub | 1638 | True | True |  |
| ADX20-H4 | 90 | t1 | T1-stub | 1895 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q1 | 2189 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q2 | 2729 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q3 | 3275 | True | True |  |
| ADX20-H4 | 90 | t1 | 2019Q4 | 3827 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q1 | 4379 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q2 | 4925 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q3 | 5470 | True | True |  |
| ADX20-H4 | 90 | t1 | 2020Q4 | 6022 | True | True |  |
| ADX20-D1 | 90 | t0 | 2018Q2 | 90 | True | True |  |
| ADX20-D1 | 90 | t0 | 2018Q3 | 181 | True | True |  |
| ADX20-D1 | 90 | t0 | T0-stub | 273 | True | True |  |
| ADX20-D1 | 90 | t1 | T1-stub | 316 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q1 | 365 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q2 | 455 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q3 | 546 | True | True |  |
| ADX20-D1 | 90 | t1 | 2019Q4 | 638 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q1 | 730 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q2 | 821 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q3 | 912 | True | True |  |
| ADX20-D1 | 90 | t1 | 2020Q4 | 1004 | True | True |  |
| DE50-D1 | 116 | t0 | 2018Q2 | 90 | False | False | warm-up: 90 closed bars, W = 116 |
| DE50-D1 | 116 | t0 | 2018Q3 | 181 | True | True |  |
| DE50-D1 | 116 | t0 | T0-stub | 273 | True | True |  |
| DE50-D1 | 116 | t1 | T1-stub | 316 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q1 | 365 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q2 | 455 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q3 | 546 | True | True |  |
| DE50-D1 | 116 | t1 | 2019Q4 | 638 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q1 | 730 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q2 | 821 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q3 | 912 | True | True |  |
| DE50-D1 | 116 | t1 | 2020Q4 | 1004 | True | True |  |
| ST-H1 | 53 | t0 | 2018Q2 | 2131 | True | True |  |
| ST-H1 | 53 | t0 | 2018Q3 | 4310 | True | True |  |
| ST-H1 | 53 | t0 | T0-stub | 6518 | True | True |  |
| ST-H1 | 53 | t1 | T1-stub | 7545 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q1 | 8721 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q2 | 10881 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q3 | 13065 | True | True |  |
| ST-H1 | 53 | t1 | 2019Q4 | 15273 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q1 | 17481 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q2 | 19664 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q3 | 21843 | True | True |  |
| ST-H1 | 53 | t1 | 2020Q4 | 24051 | True | True |  |
| ST-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| ST-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| ST-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| ST-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| ST-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| ST-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| ST-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| ST-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| ST-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| ST-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| ST-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| ST-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| PMAX-H1 | 53 | t0 | 2018Q2 | 2131 | True | True |  |
| PMAX-H1 | 53 | t0 | 2018Q3 | 4310 | True | True |  |
| PMAX-H1 | 53 | t0 | T0-stub | 6518 | True | True |  |
| PMAX-H1 | 53 | t1 | T1-stub | 7545 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q1 | 8721 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q2 | 10881 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q3 | 13065 | True | True |  |
| PMAX-H1 | 53 | t1 | 2019Q4 | 15273 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q1 | 17481 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q2 | 19664 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q3 | 21843 | True | True |  |
| PMAX-H1 | 53 | t1 | 2020Q4 | 24051 | True | True |  |
| PMAX-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| PMAX-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| PMAX-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| PMAX-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| PMAX-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| PMAX-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| PMAX-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| PMAX-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| PMAX-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| PMAX-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| PMAX-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| PMAX-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| PPST-H1 | 53 | t0 | 2018Q2 | 2131 | True | True |  |
| PPST-H1 | 53 | t0 | 2018Q3 | 4310 | True | True |  |
| PPST-H1 | 53 | t0 | T0-stub | 6518 | True | True |  |
| PPST-H1 | 53 | t1 | T1-stub | 7545 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q1 | 8721 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q2 | 10881 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q3 | 13065 | True | True |  |
| PPST-H1 | 53 | t1 | 2019Q4 | 15273 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q1 | 17481 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q2 | 19664 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q3 | 21843 | True | True |  |
| PPST-H1 | 53 | t1 | 2020Q4 | 24051 | True | True |  |
| PPST-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| PPST-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| PPST-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| PPST-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| PPST-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| PPST-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| PPST-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| PPST-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| PPST-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| PPST-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| PPST-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| PPST-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| AT-H1 | 17 | t0 | 2018Q2 | 2131 | True | True |  |
| AT-H1 | 17 | t0 | 2018Q3 | 4310 | True | True |  |
| AT-H1 | 17 | t0 | T0-stub | 6518 | True | True |  |
| AT-H1 | 17 | t1 | T1-stub | 7545 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q1 | 8721 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q2 | 10881 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q3 | 13065 | True | True |  |
| AT-H1 | 17 | t1 | 2019Q4 | 15273 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q1 | 17481 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q2 | 19664 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q3 | 21843 | True | True |  |
| AT-H1 | 17 | t1 | 2020Q4 | 24051 | True | True |  |
| AT-H4 | 17 | t0 | 2018Q2 | 540 | True | True |  |
| AT-H4 | 17 | t0 | 2018Q3 | 1086 | True | True |  |
| AT-H4 | 17 | t0 | T0-stub | 1638 | True | True |  |
| AT-H4 | 17 | t1 | T1-stub | 1895 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q1 | 2189 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q2 | 2729 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q3 | 3275 | True | True |  |
| AT-H4 | 17 | t1 | 2019Q4 | 3827 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q1 | 4379 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q2 | 4925 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q3 | 5470 | True | True |  |
| AT-H4 | 17 | t1 | 2020Q4 | 6022 | True | True |  |
| AT-D1 | 17 | t0 | 2018Q2 | 90 | True | True |  |
| AT-D1 | 17 | t0 | 2018Q3 | 181 | True | True |  |
| AT-D1 | 17 | t0 | T0-stub | 273 | True | True |  |
| AT-D1 | 17 | t1 | T1-stub | 316 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q1 | 365 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q2 | 455 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q3 | 546 | True | True |  |
| AT-D1 | 17 | t1 | 2019Q4 | 638 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q1 | 730 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q2 | 821 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q3 | 912 | True | True |  |
| AT-D1 | 17 | t1 | 2020Q4 | 1004 | True | True |  |
| RMI-H1 | 77 | t0 | 2018Q2 | 2131 | True | True |  |
| RMI-H1 | 77 | t0 | 2018Q3 | 4310 | True | True |  |
| RMI-H1 | 77 | t0 | T0-stub | 6518 | True | True |  |
| RMI-H1 | 77 | t1 | T1-stub | 7545 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q1 | 8721 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q2 | 10881 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q3 | 13065 | True | True |  |
| RMI-H1 | 77 | t1 | 2019Q4 | 15273 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q1 | 17481 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q2 | 19664 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q3 | 21843 | True | True |  |
| RMI-H1 | 77 | t1 | 2020Q4 | 24051 | True | True |  |
| RMI-H4 | 77 | t0 | 2018Q2 | 540 | True | True |  |
| RMI-H4 | 77 | t0 | 2018Q3 | 1086 | True | True |  |
| RMI-H4 | 77 | t0 | T0-stub | 1638 | True | True |  |
| RMI-H4 | 77 | t1 | T1-stub | 1895 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q1 | 2189 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q2 | 2729 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q3 | 3275 | True | True |  |
| RMI-H4 | 77 | t1 | 2019Q4 | 3827 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q1 | 4379 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q2 | 4925 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q3 | 5470 | True | True |  |
| RMI-H4 | 77 | t1 | 2020Q4 | 6022 | True | True |  |
| RMI-D1 | 77 | t0 | 2018Q2 | 90 | True | True |  |
| RMI-D1 | 77 | t0 | 2018Q3 | 181 | True | True |  |
| RMI-D1 | 77 | t0 | T0-stub | 273 | True | True |  |
| RMI-D1 | 77 | t1 | T1-stub | 316 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q1 | 365 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q2 | 455 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q3 | 546 | True | True |  |
| RMI-D1 | 77 | t1 | 2019Q4 | 638 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q1 | 730 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q2 | 821 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q3 | 912 | True | True |  |
| RMI-D1 | 77 | t1 | 2020Q4 | 1004 | True | True |  |
| VST-H1 | 117 | t0 | 2018Q2 | 2131 | True | False | not examinable (data): a zero-volume run in its span |
| VST-H1 | 117 | t0 | 2018Q3 | 4310 | True | False | not examinable (data): a zero-volume run in its span |
| VST-H1 | 117 | t0 | T0-stub | 6518 | True | True |  |
| VST-H1 | 117 | t1 | T1-stub | 7545 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q1 | 8721 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q2 | 10881 | True | False | not examinable (data): a zero-volume run in its span |
| VST-H1 | 117 | t1 | 2019Q3 | 13065 | True | True |  |
| VST-H1 | 117 | t1 | 2019Q4 | 15273 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q1 | 17481 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q2 | 19664 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q3 | 21843 | True | True |  |
| VST-H1 | 117 | t1 | 2020Q4 | 24051 | True | True |  |
| VST-H4 | 117 | t0 | 2018Q2 | 540 | True | True |  |
| VST-H4 | 117 | t0 | 2018Q3 | 1086 | True | True |  |
| VST-H4 | 117 | t0 | T0-stub | 1638 | True | True |  |
| VST-H4 | 117 | t1 | T1-stub | 1895 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q1 | 2189 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q2 | 2729 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q3 | 3275 | True | True |  |
| VST-H4 | 117 | t1 | 2019Q4 | 3827 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q1 | 4379 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q2 | 4925 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q3 | 5470 | True | True |  |
| VST-H4 | 117 | t1 | 2020Q4 | 6022 | True | True |  |
| VST-D1 | 117 | t0 | 2018Q2 | 90 | False | False | warm-up: 90 closed bars, W = 117 |
| VST-D1 | 117 | t0 | 2018Q3 | 181 | True | True |  |
| VST-D1 | 117 | t0 | T0-stub | 273 | True | True |  |
| VST-D1 | 117 | t1 | T1-stub | 316 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q1 | 365 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q2 | 455 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q3 | 546 | True | True |  |
| VST-D1 | 117 | t1 | 2019Q4 | 638 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q1 | 730 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q2 | 821 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q3 | 912 | True | True |  |
| VST-D1 | 117 | t1 | 2020Q4 | 1004 | True | True |  |
| SMB-H1 | 50 | t0 | 2018Q2 | 2131 | True | True |  |
| SMB-H1 | 50 | t0 | 2018Q3 | 4310 | True | True |  |
| SMB-H1 | 50 | t0 | T0-stub | 6518 | True | True |  |
| SMB-H1 | 50 | t1 | T1-stub | 7545 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q1 | 8721 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q2 | 10881 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q3 | 13065 | True | True |  |
| SMB-H1 | 50 | t1 | 2019Q4 | 15273 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q1 | 17481 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q2 | 19664 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q3 | 21843 | True | True |  |
| SMB-H1 | 50 | t1 | 2020Q4 | 24051 | True | True |  |
| SMB-H4 | 50 | t0 | 2018Q2 | 540 | True | True |  |
| SMB-H4 | 50 | t0 | 2018Q3 | 1086 | True | True |  |
| SMB-H4 | 50 | t0 | T0-stub | 1638 | True | True |  |
| SMB-H4 | 50 | t1 | T1-stub | 1895 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q1 | 2189 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q2 | 2729 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q3 | 3275 | True | True |  |
| SMB-H4 | 50 | t1 | 2019Q4 | 3827 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q1 | 4379 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q2 | 4925 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q3 | 5470 | True | True |  |
| SMB-H4 | 50 | t1 | 2020Q4 | 6022 | True | True |  |
| SMB-D1 | 50 | t0 | 2018Q2 | 90 | True | True |  |
| SMB-D1 | 50 | t0 | 2018Q3 | 181 | True | True |  |
| SMB-D1 | 50 | t0 | T0-stub | 273 | True | True |  |
| SMB-D1 | 50 | t1 | T1-stub | 316 | True | False | warm-up: a merge check fails |
| SMB-D1 | 50 | t1 | 2019Q1 | 365 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q2 | 455 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q3 | 546 | True | True |  |
| SMB-D1 | 50 | t1 | 2019Q4 | 638 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q1 | 730 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q2 | 821 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q3 | 912 | True | True |  |
| SMB-D1 | 50 | t1 | 2020Q4 | 1004 | True | True |  |
| X-ST-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| X-ST-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| X-ST-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| X-ST-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| X-ST-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| X-ST-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| X-ST-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| X-ST-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| X-ST-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| X-ST-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| X-ST-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| X-ST-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| X-ST-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| X-ST-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| X-ST-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| X-ST-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| X-ST-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| X-ST-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| X-ST-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| X-ST-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| X-ST-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| X-ST-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| X-ST-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| X-ST-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| X-PMAX-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| X-PMAX-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| X-PMAX-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| X-PMAX-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| X-PMAX-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| X-PMAX-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| X-PMAX-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| X-PMAX-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| X-PMAX-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| X-PMAX-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| X-PPST-H4 | 53 | t0 | 2018Q2 | 540 | True | True |  |
| X-PPST-H4 | 53 | t0 | 2018Q3 | 1086 | True | True |  |
| X-PPST-H4 | 53 | t0 | T0-stub | 1638 | True | True |  |
| X-PPST-H4 | 53 | t1 | T1-stub | 1895 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2019Q1 | 2189 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2019Q2 | 2729 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2019Q3 | 3275 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2019Q4 | 3827 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2020Q1 | 4379 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2020Q2 | 4925 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2020Q3 | 5470 | True | True |  |
| X-PPST-H4 | 53 | t1 | 2020Q4 | 6022 | True | True |  |
| X-PPST-D1 | 53 | t0 | 2018Q2 | 90 | True | True |  |
| X-PPST-D1 | 53 | t0 | 2018Q3 | 181 | True | True |  |
| X-PPST-D1 | 53 | t0 | T0-stub | 273 | True | True |  |
| X-PPST-D1 | 53 | t1 | T1-stub | 316 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2019Q1 | 365 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2019Q2 | 455 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2019Q3 | 546 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2019Q4 | 638 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2020Q1 | 730 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2020Q2 | 821 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2020Q3 | 912 | True | True |  |
| X-PPST-D1 | 53 | t1 | 2020Q4 | 1004 | True | True |  |
| X-AT-D1 | 17 | t0 | 2018Q2 | 90 | True | True |  |
| X-AT-D1 | 17 | t0 | 2018Q3 | 181 | True | True |  |
| X-AT-D1 | 17 | t0 | T0-stub | 273 | True | True |  |
| X-AT-D1 | 17 | t1 | T1-stub | 316 | True | True |  |
| X-AT-D1 | 17 | t1 | 2019Q1 | 365 | True | True |  |
| X-AT-D1 | 17 | t1 | 2019Q2 | 455 | True | True |  |
| X-AT-D1 | 17 | t1 | 2019Q3 | 546 | True | True |  |
| X-AT-D1 | 17 | t1 | 2019Q4 | 638 | True | True |  |
| X-AT-D1 | 17 | t1 | 2020Q1 | 730 | True | True |  |
| X-AT-D1 | 17 | t1 | 2020Q2 | 821 | True | True |  |
| X-AT-D1 | 17 | t1 | 2020Q3 | 912 | True | True |  |
| X-AT-D1 | 17 | t1 | 2020Q4 | 1004 | True | True |  |
<!-- /bot_filters2:warmup-BTCUSDm -->

## 5. The eligible set per base and window (PREREG 4.5)

A variant is eligible when every filter it reads is examinable on T0 (warm on at least 2 of the periods the data rule
keeps) and on every other window its base must pass (gold T1 and T2; BTC T1: on at least half of their periods), and
none is a VST filter. A pair is examined on the periods on which both its filters are warm. The stacked base's own
filter is left out of this test (7.3 covers it). A filter's row is written before its first Development run and is not
changed afterwards, except that a change of its study-4 port before the freeze fixes it again on the new blob
(PREREG 3.2; the old row stays in `eligible.csv`). A difference from the plan's expected sets is logged in
`DEVIATIONS.md` then.

**Stage 2 after a port change** (PREREG 3.2, 3.3). `pairs` ranks the singles of now: it refuses while a single or
exit is stale, so `dev` reruns them first. It runs the stage-2 pairs that this ranking chooses, a stale one again, and
it also reruns every stale pair row that 3.3 no longer chooses. The selection (`score`, `confirm`, `select`, `freeze`)
reads only the base, the singles, the exits and the stage-2 pairs of now. A pair row chosen from an earlier ranking is
listed as "not chosen by 3.3" in `FINALISTS.md`, never ranked, and still counted in multiple testing. `confirm` also
reruns a stale confirmation row of a former candidate.

<!-- bot_filters2:eligible -->
Against the plan's expected sets (4.5; a difference is logged in DEVIATIONS.md):

| base | singles_fixed | eligible | expected | missing_from_expected | beyond_expected | conditional_eligible | exits_not_eligible |
|---|---|---|---|---|---|---|---|
| xau_v3lite | 31 | 26 | 24 | - | - | DE50-D1, SMB-D1 | - |
| xau_top1 | 31 | 26 | 24 | - | - | DE50-D1, SMB-D1 | - |
| xau_top2 | 31 | 26 | 24 | - | - | DE50-D1, SMB-D1 | - |
| xau_top2_s100 | 31 | 26 | 24 | - | - | DE50-D1, SMB-D1 | - |
| xau_top2_msd | 31 | 26 | 24 | - | - | DE50-D1, SMB-D1 | - |
| btc_top2 | 31 | 26 | 25 | - | - | SMB-D1 | - |
| btc_turtle | 31 | 26 | 25 | - | - | SMB-D1 | - |

Per base and filter:

| base | vid | eligible | info_only | t0_periods | t1_periods | t2_periods | reason | port_blobs |
|---|---|---|---|---|---|---|---|---|
| xau_v3lite | PSX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | PSX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | PSX-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_v3lite | E200-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | E200-H4 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | E200-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_v3lite | ADX20-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | ADX20-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | ADX20-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_v3lite | DE50-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | PSX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | PSX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | PSX-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top1 | E200-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | E200-H4 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | E200-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top1 | ADX20-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | ADX20-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | ADX20-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top1 | DE50-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | PSX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | PSX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | PSX-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2 | E200-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | E200-H4 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | E200-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2 | ADX20-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | ADX20-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | ADX20-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2 | DE50-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | PSX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | PSX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | PSX-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2_s100 | E200-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | E200-H4 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | E200-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2_s100 | ADX20-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | ADX20-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | ADX20-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_s100 | DE50-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | PSX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | PSX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | PSX-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2_msd | E200-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | E200-H4 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | E200-D1 | False | False |  | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2018Q1;2018Q2;2018Q3;T2-stub | not examinable on T0 |  |
| xau_top2_msd | ADX20-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | ADX20-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | ADX20-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| xau_top2_msd | DE50-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  |  |
| btc_top2 | PSX-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | PSX-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | PSX-D1 | False | False | T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | not examinable on T0 |  |
| btc_top2 | E200-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | E200-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | E200-D1 | False | False |  | 2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | not examinable on T0 |  |
| btc_top2 | ADX20-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | ADX20-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | ADX20-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_top2 | DE50-D1 | True | False | 2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | PSX-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | PSX-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | PSX-D1 | False | False | T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | not examinable on T0 |  |
| btc_turtle | E200-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | E200-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | E200-D1 | False | False |  | 2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | not examinable on T0 |  |
| btc_turtle | ADX20-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | ADX20-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | ADX20-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| btc_turtle | DE50-D1 | True | False | 2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  |  |
| xau_v3lite | ST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_v3lite | ST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_v3lite | ST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_v3lite | PMAX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_v3lite | PMAX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_v3lite | PMAX-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_v3lite | PPST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_v3lite | PPST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_v3lite | PPST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_v3lite | AT-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_v3lite | AT-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_v3lite | AT-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_v3lite | RMI-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_v3lite | RMI-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_v3lite | RMI-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_v3lite | VST-H1 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_v3lite | VST-H4 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_v3lite | VST-D1 | False | True | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_v3lite | SMB-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_v3lite | SMB-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_v3lite | SMB-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top1 | ST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top1 | ST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top1 | ST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top1 | PMAX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top1 | PMAX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top1 | PMAX-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top1 | PPST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top1 | PPST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top1 | PPST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top1 | AT-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top1 | AT-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top1 | AT-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top1 | RMI-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top1 | RMI-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top1 | RMI-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top1 | VST-H1 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top1 | VST-H4 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top1 | VST-D1 | False | True | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top1 | SMB-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top1 | SMB-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top1 | SMB-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2 | ST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2 | ST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2 | ST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2 | PMAX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2 | PMAX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2 | PMAX-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2 | PPST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2 | PPST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2 | PPST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2 | AT-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2 | AT-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2 | AT-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2 | RMI-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2 | RMI-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2 | RMI-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2 | VST-H1 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2 | VST-H4 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2 | VST-D1 | False | True | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2 | SMB-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2 | SMB-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2 | SMB-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_s100 | ST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_s100 | ST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_s100 | ST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_s100 | PMAX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_s100 | PMAX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_s100 | PMAX-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_s100 | PPST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_s100 | PPST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_s100 | PPST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_s100 | AT-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_s100 | AT-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_s100 | AT-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_s100 | RMI-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_s100 | RMI-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_s100 | RMI-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_s100 | VST-H1 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_s100 | VST-H4 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_s100 | VST-D1 | False | True | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_s100 | SMB-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_s100 | SMB-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_s100 | SMB-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_msd | ST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_msd | ST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_msd | ST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | st=c8118961851e |
| xau_top2_msd | PMAX-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_msd | PMAX-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_msd | PMAX-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | pmax=cf11f7780def |
| xau_top2_msd | PPST-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_msd | PPST-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_msd | PPST-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | ppst=e56156721043 |
| xau_top2_msd | AT-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_msd | AT-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_msd | AT-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | at=7c4db655d08e |
| xau_top2_msd | RMI-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_msd | RMI-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_msd | RMI-D1 | True | False | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | rmi=a3177ee23a8a |
| xau_top2_msd | VST-H1 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_msd | VST-H4 | False | True | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_msd | VST-D1 | False | True | 2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub | VST: information only (its licence) | vst=f68e38651ada |
| xau_top2_msd | SMB-H1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_msd | SMB-H4 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q1;2017Q2;2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| xau_top2_msd | SMB-D1 | True | False | 2016Q2;2016Q3;2016Q4 | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 | 2017Q3;2017Q4;2018Q1;2018Q2;2018Q3;T2-stub |  | smb=08f41ae7875d |
| btc_top2 | ST-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_top2 | ST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_top2 | ST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_top2 | PMAX-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_top2 | PMAX-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_top2 | PMAX-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_top2 | PPST-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_top2 | PPST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_top2 | PPST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_top2 | AT-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_top2 | AT-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_top2 | AT-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_top2 | RMI-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_top2 | RMI-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_top2 | RMI-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_top2 | VST-H1 | False | True | T0-stub | T1-stub;2019Q1;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence); not examinable on T0 | vst=f68e38651ada |
| btc_top2 | VST-H4 | False | True | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence) | vst=f68e38651ada |
| btc_top2 | VST-D1 | False | True | 2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence) | vst=f68e38651ada |
| btc_top2 | SMB-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_top2 | SMB-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_top2 | SMB-D1 | True | False | 2018Q2;2018Q3;T0-stub | 2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_turtle | ST-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_turtle | ST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_turtle | ST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_turtle | PMAX-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_turtle | PMAX-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_turtle | PMAX-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_turtle | PPST-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_turtle | PPST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_turtle | PPST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_turtle | AT-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_turtle | AT-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_turtle | AT-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
| btc_turtle | RMI-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_turtle | RMI-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_turtle | RMI-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | rmi=a3177ee23a8a |
| btc_turtle | VST-H1 | False | True | T0-stub | T1-stub;2019Q1;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence); not examinable on T0 | vst=f68e38651ada |
| btc_turtle | VST-H4 | False | True | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence) | vst=f68e38651ada |
| btc_turtle | VST-D1 | False | True | 2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  | VST: information only (its licence) | vst=f68e38651ada |
| btc_turtle | SMB-H1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_turtle | SMB-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_turtle | SMB-D1 | True | False | 2018Q2;2018Q3;T0-stub | 2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | smb=08f41ae7875d |
| btc_turtle | EXIT:X-ST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_turtle | EXIT:X-ST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | st=c8118961851e |
| btc_turtle | EXIT:X-PMAX-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_turtle | EXIT:X-PMAX-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | pmax=cf11f7780def |
| btc_turtle | EXIT:X-PPST-H4 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_turtle | EXIT:X-PPST-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | ppst=e56156721043 |
| btc_turtle | EXIT:X-AT-D1 | True | False | 2018Q2;2018Q3;T0-stub | T1-stub;2019Q1;2019Q2;2019Q3;2019Q4;2020Q1;2020Q2;2020Q3;2020Q4 |  |  | at=7c4db655d08e |
<!-- /bot_filters2:eligible -->

## 6. The bases recomputed (PREREG 5)

The bases, stacked ones included, in the Development format on today's store before any variant runs. Their rows
are the first rows of every `dev_<base>.csv` (the identity checks); `score` writes this table.

<!-- bot_filters2:bases -->
| base | 2021 | 2022 | 2023 | 2024-25 | 2025-26 | mean_q | dd_fresh | score | periods_up | eligible_final10 |
|---|---|---|---|---|---|---|---|---|---|---|
| xau_v3lite | 27.98 | 15.52 | 102.41 | 143.8 | 392.94 | 136.53 | 45.21 | 3.02 | 5 | True |
| xau_top1 | 76.94 | -81.19 | -6.58 | 137.91 | 707.28 | 166.87 | 41.55 | 4.016 | 3 | False |
| xau_top2 | -11.65 | -10.08 | 7.69 | 156.45 | 442.73 | 117.03 | 18.52 | 6.32 | 3 | False |
| btc_top2 | -21.45 | 20.21 | 23.29 | 146.09 | 58.78 | 45.38 | 9.8 | 4.629 | 4 | True |
| btc_turtle | 79.27 | 13.42 | 44.63 | 198.48 | 179.57 | 103.07 | 25.42 | 4.056 | 5 | True |
| xau_top2_s100 | -18.88 | 18.69 | 27.73 | 158.53 | 393.86 | 115.99 | 12.31 | 9.42 | 4 | True |
| xau_top2_msd | 7.17 | -25.31 | 5.48 | 161.63 | 421.99 | 114.19 | 12.31 | 9.274 | 4 | True |
<!-- /bot_filters2:bases -->

## 7. Readings

The readings where the plan is silent are logged in `DEVIATIONS.md` before any result they could move exists.

## 8. Run time and memory

| Item | Gold | BTC |
|---|---|---|
| Per-second prepare 2021-01-01 .. 2026-11-13 | | |
| One variant in the Development format (23 quarters + 5y) | | |
| `warmup` (all filters, merge checks) | | |
| `datacheck` (the T0 prepares) | | |
