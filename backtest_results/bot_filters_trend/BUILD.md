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
(not checked yet)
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
(not run yet)
<!-- /bot_filters2:identity-XAUUSDm -->

BTC:

<!-- bot_filters2:identity-BTCUSDm -->
(not run yet)
<!-- /bot_filters2:identity-BTCUSDm -->

### 2.2 Check 2: the stacked bases reproduce round 1's rows (`identity-stacked`)

Each stacked base on all 24 Development accounts against round 1's `dev_xau_top2.csv` rows of its filter
(`SLOPE100-D1`, `MSD-D1`): final equity, max DD, trades and wiped, as round 1's `check_identity` compares them.

<!-- bot_filters2:identity-stacked -->
(not run yet)
<!-- /bot_filters2:identity-stacked -->

### 2.3 Check 3: the Turtle's no-op gate (`identity-turtle`)

The base and the no-op gate through `TurtleRunner2` against the published five-year account ($3,546.56), the same
trades on all 24 Development windows, and the exit overlay without flags and with inert flags at every H4 close.

<!-- bot_filters2:identity-turtle -->
(not run yet)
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
(not run yet)
<!-- /bot_filters2:datarule-XAUUSDm -->

BTC (`datacheck --symbol BTCUSDm`):

<!-- bot_filters2:datarule-BTCUSDm -->
(not run yet)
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
(not run yet)
<!-- /bot_filters2:warmup-XAUUSDm -->

BTC:

<!-- bot_filters2:warmup-BTCUSDm -->
(not run yet)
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
(not run yet)
<!-- /bot_filters2:eligible -->

## 6. The bases recomputed (PREREG 5)

The bases, stacked ones included, in the Development format on today's store before any variant runs. Their rows
are the first rows of every `dev_<base>.csv` (the identity checks); `score` writes this table.

<!-- bot_filters2:bases -->
(not run yet)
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
