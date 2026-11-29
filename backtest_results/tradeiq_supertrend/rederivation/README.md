# The inputs of the independent re-derivation (PREREG 7.5 item 1)

Written by `python -B -m backtesting.research.tradeiq3 select`. Before the freeze, agents that do not use the
harness's execution code re-execute every would-be champion's decisions with their own fill-and-exit code and compare
every trade and every score on `d`, `v` and `dv` at x1.0, x1.5 and x2.0; another agent re-derives the selection from
the result files (`results_run.csv`, `trades_dv.csv.gz` for the duplicate rule, `data_status.csv` / `data_rows.csv` for
the statuses) against `qualification.csv` and `champions.csv`. Their report is `REDERIVATION.md`; `freeze` refuses
until it names every would-be champion. Any difference stops the freeze until it is explained and fixed in
`DEVIATIONS.md`.

## The decisions

Each would-be champion's Exec as its rule module built it (`build(variant, Context3(market))`, on the market `run`
used: `tradeiq3_market.load3(symbol, "2026-11-13")`, whose data identity `MANIFEST.json` records), with the code of
`MANIFEST.json`'s blob ids. The decisions are the same for every window and cost. Only the bars that close after
2021-01-01 00:00 UTC are written: a window's candidates are decided at bars that close after its start, and every exit
and tightening acts from the bar after an entry's decision bar. Read every file with
`pandas.read_csv(..., float_precision="round_trip")`; the numbers are then exact.

`decisions_entries.csv.gz`, one line per entry candidate (an event the filter allowed, with a positive ATR(14)):
- `vid`, `n` (its order in the row's entries), `bar` (the decision bar's index in the row's timeframe bars, as the
  trades' `bar`), `close_time` (the decision bar's close, UTC: the decision instant), `exec_time` (the open of the first
  M1 bar at or after it: the fill; a buy at the ask = the bid open + that M1 bar's spread, a sell at the bid; '' when
  no M1 bar follows);
- `side` (+1 long, -1 short); `stop_dist` (a distance from the actual fill: S2 = 2 x ATR(14), SA = 2 x the script's
  ATR) or `stop_level` (SP: an absolute level, becoming |fill - level|; an entry whose fill is at or beyond it is
  dropped); `target_level` (XP: absolute; dropped when the fill is at or beyond it), `target_dist`, `target_r` (XT2 2,
  XT3 3: x the initial risk), `be_r` (XBE 1: the stop to the fill once price has gone 1 x the initial risk in favour);
  `risk` (S0: 2 x ATR(14), R's unit without a stop); NaN where none;
- `tag` (carried to the trades), `exit_bar_close` (an own fixed exit's bar close; '' none), `close_gap` (harness
  reading 15), `atr14` and `risk14` (2 x ATR(14) at the decision bar: R14's unit, 4.4);
- per leg of a multi-leg plan (`MANIFEST.json`'s `legs`): `leg<q>_<field>` columns with that leg's own target.

`decisions_bars.csv.gz`, one line per bar that holds anything of the following (the bars not listed hold nothing):
`vid`, `bar`, `close_time`, `exec_time` (the open where a decision of that bar executes); `buy`, `sell` (the
script's events, before filter and side); `exit_long`, `exit_short` (an open long / short exits at `exec_time`; they
act only from the bar after the entry's decision bar); `tighten_long`, `tighten_short` (a stop level decided at the
close, from the bar after the entry's decision bar; applied at `exec_time` when it lies below the bid for a long /
above the ask for a short, else that open is a market exit; a looser level changes nothing) and `tighten_be` (the
tighter of that level and the fill); `wrong_side_long`, `wrong_side_short` (XAT: the bar's level was not used);
`dropped` (a filter-allowed event dropped before the harness: no_atr, no_stop, no_plan).

The execution rules are PREREG 4.1-4.5, study 2's harness docstring (`tradeiq2_market.py`) and its harness readings
1-15 (study 2's DEVIATIONS.md): one position at a time (an entry whose fill comes before the previous exit is busy;
after an exit at an M1 open a new position may fill at that open), stops checked on every M1 bar (a gap through a stop
fills at the open, else at the level, and every stop fill pays one more spread), targets touched by the bid high (a
long) or the ask low (a short), the stop winning a bar that touches both, the window starting flat with the candidates
that close after its start and fill before its end, and a position still open at the window's end closed at its last
M1 close. Each cost copy multiplies every M1 spread (4.3).

## What to compare

`trades.csv.gz` (every trade of `trades_d.csv.gz`, `trades_v.csv.gz` and `trades_dv.csv.gz` of these rows, all three
costs), `scores.csv` (their `results_run.csv` lines of `d`, `v` and `dv`), `quarters.csv` and `weekly.csv.gz` (their
lines of `quarters_run.csv` and `weekly_run.csv.gz` on `d`, `v` and `dv`): run's own lines, byte for byte.
`MANIFEST.json` lists the rows, their tokens and params, the windows, the costs, each market's contract and data
identity, the code's blob ids and versions, and the sha256 of every file here.
