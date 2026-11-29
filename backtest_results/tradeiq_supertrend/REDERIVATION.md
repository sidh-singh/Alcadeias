# The independent re-derivation before the freeze (29 Nov 2026, IST)

PREREG 7.5 item 1 requires two checks before `FINALISTS.md` is frozen. First, agents that do not use the harness's
execution code re-execute every would-be champion's decisions with their own fill-and-exit code. They compare every
trade and every score on `d`, `v` and `dv` at x1.0, x1.5 and x2.0. Second, another agent re-derives the selection from
the result files. This was done for the run and select of commit 2e65fdb. Seven agents each re-executed one would-be
champion and an eighth re-derived the selection. A reconciler then checked their outputs against the run's files once
more and wrote this file.

**No difference was found.** Every trade, score, quarter and week of the seven would-be champions equals the run's
text exactly, so no tolerance was needed. The selection re-derived from the result files is `select`'s in every column.

## The would-be champions

These are the seven rows of `rederivation/MANIFEST.json` (`roles`) and of the role block of `FINALISTS.draft.md`, in
that order. Each is shown with its rank and its P/DD over `dv` at x1.0, the ranking metric. Neither symbol has a VST
information champion.

- finalist `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2` (gold rank 1, P/DD 5.590157990051074)
- finalist `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2` (gold rank 2, P/DD 5.409284297135981)
- finalist `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2` (gold rank 3, P/DD 5.079998061457021)
- champion `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2` (gold rank 4, P/DD 4.644654262520583)
- champion `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2` (gold rank 5, P/DD 3.889996008270825)
- finalist `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2` (BTC rank 1, P/DD 4.064312169706664)
- finalist `BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2` (BTC rank 2, P/DD 3.8784270465240693)

## What was re-derived, and how

- **Inputs.** The inputs are `rederivation/`, written by `select`; its README gives the format.
  - The decisions are each would-be champion's Exec as its rule module built it on the market `run` used.
    `decisions_entries.csv.gz` holds 598 entries: decision and fill times, side, stop distance, target multiple and
    R14's unit. `decisions_bars.csv.gz` holds 1,152 bars: the script's events and the exit masks.
  - The run's own lines of these rows are `trades.csv.gz` (3,576 trades), `scores.csv` (21 window lines),
    `quarters.csv` (336 lines) and `weekly.csv.gz` (4,305 lines).
  - The decisions were re-executed, not rebuilt: 7.5 item 1 checks the execution and the scores of the rules' own
    decisions.
- **Windows and rows.** The windows are `d` (2021-01-01 to 2024-01-01), `v` (2024-01-01 to 2026-11-13) and `dv`
  (2021-01-01 to 2026-11-13), each at x1.0, x1.5 and x2.0, so each row has nine runs.
  - All seven are 4-hour rows. Their stops are S2, 2 x ATR(14), which equals `risk14` on all 598 entries. Their targets
    are XT2 or XT3, 2 or 3 x the initial risk.
  - None has a tightening, a break-even, `close_gap`, an absolute level, a fixed exit, a second leg or a dropped event.
- **Data.** The data are the M1 bars of `tradeiq3_market.load3(symbol, "2026-11-13")`, the data only, loaded through
  the memory lock. Every agent kept only the bars from 2021-01-01 on and printed no value of an earlier bar. For gold
  that is 2,068,928 bars, 2021-01-03 23:05 to 2026-11-12 23:59 UTC. Nothing sealed was used.
- **Execution.** Each agent wrote its own code from PREREG 3.7 and 4.1-4.5, the README, study 2's harness docstring and
  study 2's harness readings 1-15 (study 2's DEVIATIONS.md). No agent imported, read or called the harness's execution
  or score code:
  - `tradeiq2_market`'s `_Sim`, `_run_single` and `run_exec`;
  - `tradeiq3_market`'s `run_exec3` and `scores3`;
  - `tradeiq_market`'s metrics and account code;
  - `external.run_path`.
- **Scores.** Each agent computed all 67 score columns at each cost with its own code, on its own M1 equity marks. The
  definitions came from PREREG 4.6 and study 1's DEVIATIONS.md item 6.
- **Comparison.** Every field was compared as text: Python's shortest float repr against the files read as strings.
  Every float matched to the bit, so the tolerance is 0 everywhere.
- **Selection.** The eighth agent re-derived it with its own code for PREREG 7.2-7.4 and DEVIATIONS 5.
  - Its inputs: `results_run.csv`, `trades_dv.csv.gz` (for the duplicate rule), `data_rows.csv` and `grid.csv`.
  - It compared the result with `qualification.csv`, `champions.csv`, `data_status.csv` and `CANDIDATES.md`.
  - It did not import or read `tradeiq3_select` or any execution or score code.
- **Reconciliation.** The reconciler did three things:
  - compared every agent's own output files with the run's lines once more;
  - checked the inputs' hashes;
  - checked that one set of readings reproduces all seven rows (see Methods).

## Result

| Row | Role | Trade lines | Score cells | Quarter lines | Week lines | Result |
|---|---|---|---|---|---|---|
| gold ST | finalist | 438 of 438 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| gold SMB | finalist | 276 of 276 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| gold AT | finalist | 432 of 432 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| gold PS | champion | 354 of 354 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| gold PPST | champion | 540 of 540 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| BTC PMAX | finalist | 858 of 858 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| BTC PPST | finalist | 678 of 678 | 603 of 603 | 48 of 48 | 615 of 615 | identical |
| All | | 3,576 of 3,576 | 4,221 of 4,221 | 336 of 336 | 4,305 of 4,305 | identical |

Each "of" reads identical / compared.
- A trade line has 20 fields, 71,520 in all.
- A score cell is one of the 67 score columns at one cost on one window, so 201 per window line.
- A quarter line holds the P/L and the held flag at all three costs; a week line holds the P/L at all three costs.
- Each table below lists the trades at each cost: the count is the same at x1.0, x1.5 and x2.0 in every window.

### Finalist, gold rank 1: `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 35 / 35 / 35 | 105 of 105 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 38 / 38 / 38 | 114 of 114 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 73 / 73 / 73 | 219 of 219 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `st_xau`). All 73 candidates were taken.
- Exit reasons over the nine runs: 198 stops, 136 targets, 96 signal exits and 8 gap targets.
- Drawdown trough: on a bar where a stop fills inside the bar, the trough is the fill. The bar's bid low gives a max_dd
  of 102.88430699337277 instead of 101.52632577592749 on `d` at x1.0.
- `events` counts the bars that close after the start and fill before the end. Bar 12709 closes 2023-12-30 00:00 and
  fills 2024-01-01 23:05, so `d` has 132 events, not 133.
- Not exercised: gap stops, window-end closes, busy candidates, a bar touching both levels, an exit inside the fill
  bar, a signal exit whose open is beyond a level, and a bid high exactly at a target.

### Finalist, gold rank 2: `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 27 / 27 / 27 | 81 of 81 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 19 / 19 / 19 | 57 of 57 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 46 / 46 / 46 | 138 of 138 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `smb_xau`).
- Candidates: 47. One is busy in `d` and `dv` at every cost. Its fill at 2021-05-17 00:00 comes while the trade of
  2021-05-06 is still open; that trade hits its target at 01:22.
- Exit reasons: 138 stops, 136 targets and 2 gap targets; no signal exit.
- x2_same on `dv` is 45/46. Bar 11096's stop hits at 07:10 at x2.0 instead of 08:08, which is in another 4-hour bar.
- Not exercised: gap stops, signal exits, window-end closes, a bar touching both levels, an exit inside the fill bar,
  and a price exactly at a level.

### Finalist, gold rank 3: `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 31 / 31 / 31 | 93 of 93 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 41 / 41 / 41 | 123 of 123 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 72 / 72 / 72 | 216 of 216 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `at_xau4h`). All 72 candidates were taken.
- Exit reasons: 186 stops, 182 targets, 56 signal exits and 8 gap targets.
- `events`: this row also pins the window-edge reading. `d` has 126 events, not 127: the sell of bar 12709 fills
  after `d` ends.
- `r_ex5` sums the five best R largest first. Another order is 1 ulp off on `d` at x1.0.
- x2_same on `dv` is 71/72. Bar 8371 exits at its target at x1.0 and on the signal at x2.0.
- Not exercised: gap stops, window-end closes, busy candidates, a bar touching both levels, an exit inside the fill
  bar, a signal exit's open at or below the stop, and a price exactly at a level.

### Champion, gold rank 4: `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 37 / 37 / 37 | 111 of 111 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 22 / 22 / 22 | 66 of 66 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 59 / 59 / 59 | 177 of 177 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `ps_xau`).
- Candidates: 60 (35 long, 25 short). One is busy in `d` and `dv` at every cost: bar 8109, a short, decided while the
  short of bar 8062 is still open.
- Exit reasons: 184 stops, 156 targets, 12 gap targets and 2 signal exits.
- Sums: this row pins how the R and R14 totals and the slippage are summed. A plain sequential sum is 1-2 ulp off in
  25 cells; numpy's sum matches.
- x2_same on `dv` is 57/59: bars 9539 and 14971 change their 4-hour exit bar.
- Not exercised: gap stops, window-end closes, a bar touching both levels, an exit inside the fill bar, a signal exit
  and a gap stop at one open, and a re-entry inside the bar of an in-bar exit.

### Champion, gold rank 5: `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 45 / 45 / 45 | 135 of 135 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 45 / 45 / 45 | 135 of 135 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 90 / 90 / 90 | 270 of 270 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `ppst_xau`).
- Candidates: 90 (49 long, 41 short), all taken. In each run, 2 to 5 reversals happen at a single M1 open.
- Exit reasons: 294 stops, 176 targets, 54 signal exits, 8 gap stops, 6 window-end closes and 2 gap targets.
- Target: it is set on the recomputed risk. 3 x `stop_dist` instead is 1 ulp off on 6 to 11 trades per run.
- Gap target: it fills at the M1 open. Filling at the level would move that exit by 0.0237.
- Holes: the agent's own hole finder reproduces the 62 gold holes in `holes.csv` from 2021 on.
- Not exercised: a gap through the stop at a signal exit's open, a bar touching both levels, and busy candidates.

### Finalist, BTC rank 1: `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 73 / 73 / 73 | 219 of 219 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 70 / 70 / 70 | 210 of 210 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 143 / 143 / 143 | 429 of 429 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `btc_pmax`). All 143 candidates (71 long, 72 short) were taken.
- Exit reasons: 469 stops, 350 targets, 30 signal exits, 4 gap stops, 3 window-end closes and 2 gap targets.
- This row pins four readings:
  - net is a sequential sum in exit order;
  - the five best trades are summed largest first;
  - a window-end exit is stamped at the last M1 bar's close;
  - the drawdown's trough on an in-bar exit bar is the fill. The bar's worst mark would raise max_dd by 1.134 at
    x1.5 and by 0.937 at x2.0, on `v` and `dv`.
- Holes: the agent's hole finder reproduces the 27 BTC holes in `holes.csv` from 2021 on.
- Not exercised: a bar touching both levels, a stop or target inside the fill bar, a price exactly at a level, and
  busy candidates.

### Finalist, BTC rank 2: `BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2`

| Window | Trades at x1.0 / x1.5 / x2.0 | Trade lines | Score cells | Quarter lines | Week lines |
|---|---|---|---|---|---|
| d | 55 / 55 / 55 | 165 of 165 | 201 of 201 | 12 of 12 | 158 of 158 |
| v | 58 / 58 / 58 | 174 of 174 | 201 of 201 | 12 of 12 | 150 of 150 |
| dv | 113 / 113 / 113 | 339 of 339 | 201 of 201 | 24 of 24 | 307 of 307 |

Result: identical (agent `btc_ppst4h`). All 113 candidates (55 long, 58 short) were taken.
- Exit reasons: 370 stops, 184 targets, 110 signal exits, 6 gap stops, 6 window-end closes and 2 gap targets.
- One gap stop is the x2.0 short of 2021-06-08: its ask open, with the doubled spread, gaps through the stop.
- One fill comes after a 4-hour data hole: decided 2024-04-12 20:00, filled 2024-04-13 00:00.
- Net: this row also pins net as a sequential sum. numpy's pairwise sum misses the last bit on 7 of 9 runs.
- Not exercised: a bar touching both levels (none in 4,171,846 M1 bars scanned), a price exactly at a trigger, and
  busy candidates.

## The selection check

The eighth agent applied these rules:
- PREREG 7.2 for the statuses and 7.3 for qualification rules 1-6;
- DEVIATIONS 5 for duplicates;
- PREREG 7.4 for the ranking: P/DD over `dv` at x1.0, then over `d`, then the id;
- the champion per symbol and family;
- at most three finalists per symbol, one per signal script, VST excluded;
- the VST information champion.

| | Gold (XAUUSDm) | BTC (BTCUSDm) |
|---|---|---|
| Rows | 672 | 678 |
| Eligible: selectable / not examinable | 518: 466 / 52 | 518: 466 / 52 |
| VST information / not eligible | 82 / 72 | 82 / 78 |
| Selectable rows passing rules 1 to k, k = 1..6 | 245 / 226 / 46 / 31 / 8 / 8 | 198 / 185 / 62 / 56 / 6 / 6 |
| Qualifiers (any status) / ranked | 8 / 8 | 8 / 6 |
| Champions | 5: ST, SMB, AT, PS, PPST | 2: PMAX, PPST |
| Finalists | 3: ST, SMB, AT | 2: PMAX, PPST |
| VST information champion | none | none |
| Duplicates (none qualifies) | 21 | 19 |

Gold's eight ranked rows, by P/DD over `dv` at x1.0:
1. `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2` 5.5902
2. `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2` 5.4093
3. `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2` 5.0800
4. `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2` 4.6447
5. `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2` 3.8900
6. `XAUUSDm|4H|AT|AT|LS|E200|XT3|S2` 3.3654
7. `XAUUSDm|4H|PPST|PP|LS|E200|XT2|S2` 3.3644
8. `XAUUSDm|4H|AT|AT|LO|E200|XT3|S2` 3.0524

The three gold finalists use three different signal scripts, so no champion was skipped.

BTC's six ranked rows:
1. `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2` 4.0643
2. `BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2` 3.8784
3. `BTCUSDm|4H|PMAX|PMAX|LO|F0|XT2|S2` 3.2970
4. `BTCUSDm|4H|PMAX|PMAX|LS|D50|XT2|S2` 2.5468
5. `BTCUSDm|4H|PMAX|PMAX|LS|D50|XT3|S2` 2.1818
6. `BTCUSDm|4H|PPST|PP|LS|E200|XT2|S2` 2.1659

BTC's other two qualifiers are not ranked:
- `BTCUSDm|4H|COMBO|PMAX|LS|F0|XM2|S2` is not eligible (C7), at 3.6861;
- `BTCUSDm|4H|PMAX|PMAX|LS|E200-1D|X0|S2` is not examinable (e1 warm-up), at 3.1967.

**What the selection agent matched:**
- `qualification.csv`, every compared column on all 1,350 rows: status, status_7_2, examinable_required, not_ranked
  and not_ranked_on, duplicate_of, min_trades and min_trades_d, q1-q6, qualifies, ranked, vst_ranked, rank, vst_rank,
  family_rank, role, champion, champion_rank, finalist, vst_champion, mt_once and the tokens;
- every numeric column of `qualification.csv` against `results_run.csv`, bit for bit;
- all 20 lines of `champions.csv`;
- every table of `CANDIDATES.md`, numbers as printed, including the 40 duplicate pairs in the same order;
- the statuses of `data_status.csv` on all 1,406 rows, the 56 claim-market rows included;
- the not-examinable lists of DATA.md part 2: 104 eligible rows and 30 VST information rows.

The seven would-be champions and their roles equal those in `MANIFEST.json` and `FINALISTS.draft.md`. A mutation test
showed that the comparator can fail: 7 injected changes gave 12 reported differences.

**Its other checks.**
- The grid's statuses, families and signal scripts agree with a classification by tokens from PREREG 6.1-6.10 and 7.1.
- The trade counts of `trades_d`, `trades_v` and `trades_dv` equal `results_run.csv`'s at every cost.
- Net equals the sum of the trade P/L to within 2.7e-12, and net_ex5 and r_ex5 recomputed from the `dv` trades match.
- P/DD equals net / max DD bit for bit.
- pos_q equals the count of positive `d` quarters in `quarters_run.csv`.
- No `d` max DD is 0 or less.

**The reconciler's check of the selection.** It compared the agent's tables with the run's again: all 71,550 cells of
the 53 columns both qualification tables hold, and 200 cells of `champions.csv`. All are identical.

**Observations.** None of these is a difference between the re-derivation and the run, and none moves a qualifier,
rank or role.
- **A float residue in rule 5.** `BTCUSDm|1D|VST|VS-H|LO|F0|X0|S2` has 4 `dv` trades.
  - Its `net_ex5` in `results_run.csv` is +4.263256414560601e-14 rather than 0, because net and the sum of its five
    best trades are summed in different orders.
  - So `q5` is True in `qualification.csv`, and in the re-derivation, which reads the same value. DEVIATIONS 4 item
    11 says that a row with fewer than five trades fails rule 5.
  - The row fails rules 2, 3 and 4, is VST information and never qualifies.
  - The other 27 rows with fewer than five `dv` trades have `q5` False. One of them, `BTCUSDm|1D|PS|SNP-A|LO|F0|X0|S2`,
    has the same residue with the other sign (-1.42e-14).
- **Rule 3's quarters.** Rule 3 counts positive quarters over `d`'s 12 calendar quarters, as PREREG 7.3 words it, and
  both `select` and the re-derivation read it so. Counting only the quarters with exposure would change gold's PPST
  champion:
  - `XAUUSDm|4H|PPST|PP|LO|E200|XT2|S2` and `XAUUSDm|4H|PPST|PP|LO|E200|XT3|S2` would qualify;
  - the XT3 row, at 4.1474, would replace `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2`, at 3.8900, as gold's PPST champion;
  - the finalists would not change, because third place is 5.0800. This is the only reading found that moves
    anything.
- **No ties.** No two ranked rows share a `dv` P/DD, so the tie-breaks never act.
  - The closest pair is gold's ranks 6 and 7 (3.36541 and 3.36440); it moves no role.
  - Gold's third finalist is decided by AT's 5.0800 against PS's 4.6447.
- **Identical trade lists.** 50 groups of rows have identical `dv` trade lists under different filters. They are not
  duplicates under DEVIATIONS 5, and none contains a qualifier.

## Methods

### The execution rules every agent implemented

These come from PREREG 4.1-4.5, the README and harness readings 1-15.
- **Candidates.** A window's candidates are the entries whose decision bar closes after its start and whose fill is
  before its end. The fill (`exec_time`) is the first M1 open at or after the close; four agents checked this on all
  of their row's decisions. Each window starts flat.
- **One position at a time.** A candidate whose fill comes before the previous exit is busy. After an exit at an M1
  open, a new position may fill at that open; after an exit inside an M1 bar, it may fill from the next bar.
- **The fill and the levels.**
  - A buy fills at the ask (the bid open + the spread x the cost) and a sell at the bid. Each cost copy multiplies
    every M1 spread.
  - The stop is the fill -/+ `stop_dist`; the initial risk is |fill - stop|; the target is the fill +/- `target_r` x
    the risk.
- **Stops and targets, on every M1 bar from the fill bar.**
  - A bar that opens through the stop fills at its open: a long at the bid, a short at the ask.
  - Otherwise a stop touched inside the bar fills at the level: by the bid low for a long, the ask high for a short.
  - Every stop fill pays one more spread: that bar's, times the cost.
  - A target is touched by the bid high for a long, or by the ask low for a short. It fills at the level, or at the
    open when the bar opens beyond it ('gap target').
  - The stop is tested first, so it wins a bar that touches both.
- **Signal exits and the window's end.**
  - Otherwise the first exit mask of the position's side after its decision bar closes it at that bar's exec open: a
    long at the bid, a short at the ask.
  - A position still open at the window's end closes at the last M1 close, stamped at that bar's close.
- **P/L.** P/L = (exit - entry) x side x k, with k = 1 for gold and 0.01 for BTC. R = P/L / (k x risk) and R14 = P/L /
  (k x `risk14`). hold_h is the holding time in seconds / 3600.

### The score readings

These come from PREREG 4.6 and study 1's DEVIATIONS item 6.
- **Equity and drawdown.**
  - Equity on each M1 bar is the realised P/L plus the open position marked at the close: a long at the bid, a short
    at the ask.
  - The worst mark is at the bid low for a long, or the ask high for a short. On a bar where a stop or target fills
    inside the bar, the trough is the exit fill.
  - max_dd is the largest drop from the running peak of the close marks, starting at 0, to a worst mark. P/DD = net /
    max_dd.
- **Quarters, weeks and Sharpe.**
  - Quarter and week P/L are differences of the close-marked equity at the edges. Quarters are calendar quarters;
    weeks start at Saturday 00:00 UTC, with the partial first and last weeks kept.
  - sharpe_w is the mean / std (ddof 1) of the weekly P/L, times sqrt(52); sr_w_raw is the same without sqrt(52).
  - skew_w is pandas' bias-corrected skew. kurt_w is pandas' bias-corrected excess kurtosis + 3: Pearson's kurtosis,
    3 for a normal distribution.
- **Time in market.** time_in_mkt is the M1 bars a position is held through, from the fill bar to the bar before the
  exit bar (an end close holds its last bar), divided by the window's M1 bars.
- **Streaks, early losers and the five best.**
  - years = days / 365.25.
  - The losing streak is the longest run of P/L < 0 in exit order; on a tie, the first.
  - early_losers is the share of trades with R < 0 held under 48 hours.
  - net_ex5 and r_ex5 are net and total R minus the five best P/L or R, summed largest first.
- **Events, x2_same and holes.**
  - `events` counts the buy and sell events of the bars that close after the window's start and fill before its end.
  - x2_same is the share of x2.0 positions that have the same decision bar, side and signal-timeframe exit bar as at
    x1.0. The exit bar is the 4-hour bar holding the exit.
  - hole_trades counts the trades spanning a hole of over an hour in `holes.csv`. Containment and overlap give the
    same counts on every row.
  - flagged_trades is 0, because no bar is flagged on either market from 2021 on.
- **Sums.** net is a sequential sum in exit order. The other totals are numpy sums and the averages numpy means.

### Readings the files settled

Where the documents leave the arithmetic open, the agents tried readings and kept the one that reproduces the files.
Each of these settles a convention, not a trade:
1. **The float order of the risk.** The risk is |fill - (fill -/+ `stop_dist`)|, not `stop_dist`. With `stop_dist`,
   the target exits' prices, P/L and R are 1-3 ulp off, and the risk column differs in its last bits.
2. **time_in_mkt.** It leaves out the M1 bar of an in-bar exit. Four agents' first passes counted that bar, one bar
   too many per such exit, and two more found that counting it misses. The wording is study 1's: "the M1 bars through
   which a position is held".
3. **kurt_w is Pearson's kurtosis.** The excess kurtosis is exactly 3 lower in every cell. scipy's estimators differ
   from pandas' in the last bits.
4. **x2_same keys on the 4-hour exit bar.** The M1 exit bar gives 0.56 to 0.89 instead of the files' 0.92 to 1.0.
5. **The drawdown's trough at an in-bar exit is the fill.** Two rows pin it: gold ST on `d` at x1.0, and BTC PMAX on
   `v` and `dv` at x1.5 and x2.0. The other five rows give the same max_dd under every reading.
6. **`events` at a window's edge.** Gold ST and AT pin it on `d`.
7. **Summation orders.** net is sequential, the other totals use numpy's pairwise sum, and the five best are summed
   largest first.
8. **The gap target fills at the open,** as the files' reason 'gap target' says.
9. **n_blocks and n_decisions.** No study document defines them. They match as the window's calendar quarters and as
   its candidates, and the selection uses neither.

### One set of readings for all seven rows

On two points the agents' stated readings differed, because their own rows could not tell them apart. The reconciler
tested both readings against all 21 window lines:
- **Net.** A sequential sum in exit order matches all 63 runs. numpy's pairwise sum misses 14, all on BTC, so gold ST's
  pairwise reading matched only because the two coincide on gold.
- **Events.** Counting the bars that close after the start and fill before the end matches all 21 lines. Counting the
  bars that close in (start, end] misses gold ST's and AT's `d`. None of the other five rows has an event bar that
  closes in `d` and fills after it.

With these two readings, one reading reproduces every trade-derived score column on all 63 runs: net, total_r,
r_total, r14_total, slippage, long_pnl, short_pnl, profit_factor, win_rate, net_ex5, r_ex5, best_trade, worst_trade,
n_long and n_short. The readings of the M1 marks agree too:
- every agent's final time_in_mkt, x2_same, skew_w and kurt_w are the same reading;
- the drawdown's trough is pinned by two rows and makes no difference on the other five.

### What the match does not test

- **Never exercised by any of the seven rows:**
  - a bar touching both the stop and the target, so "the stop wins" is not tested;
  - a tightening, break-even, `close_gap`, absolute level, fixed exit or multi-leg plan: none is in the 598 entries
    and 1,152 bars;
  - a dropped entry;
  - a flagged bar.
- **Reported absent by five or six of the seven rows (the others do not say):** an exit inside the fill bar, a gap
  through a level at a signal exit's open, and a price exactly at a level. Each row's own list is in its section
  above.
- **Exercised at least once each:** gap stops, gap targets, window-end closes, busy candidates, shorts, reversals at
  one open and a fill after a data hole.

### The comparison can fail

Three agents changed one rule of their own code at a time:
- **Gold ST's six changes** gave 32 to 1,356 differing trade cells. Making the target touch strict instead gave 0,
  because no bid high equals a target exactly.
- **Gold AT's alternatives** changed trades out of 432:

  | Alternative | Trades changed |
  |---|---|
  | risk from `stop_dist` | 408 |
  | no extra spread on stops | 186 |
  | the x1.0 spread on every cost copy | 124 |
  | target touched at the ask high | 82 |
  | stop touched at the ask low | 72 |
  | gap target at the level | 8 |
  | buying at the bid | 432 |

- **Gold PS's changes** altered 2 to 210 of its 354 trade lines.

### Independence, data and writing

- **No agent imported, read or called the harness's execution, score or account code.**
- **What they read of the code:**
  - All seven read the module docstring of `tradeiq2_market.py` through `ast.get_docstring`, and no function body.
    The README names it as a source of the rules.
  - One also printed the module docstrings of `tradeiq3_market.py` and `tradeiq_market.py`.
  - Three read the data-loading code of `tradeiq3_market.py` (`TMarket3` and `load3`), and one read only their
    docstrings.
  - One of those three read lines 556-725, which also hold `data_start3`, `_flagged_ix`, `atr14_of`, `flagged_bars`
    and `set_klines3`'s docstring. It also saw the module's `def` lines in a grep: names and signatures only.
  - The permission system refused one agent's request to read the loader. That agent learned the data layout from the
    loaded object's attribute names, shapes and dtypes.
  - Two agents called the market's `costed()` only to check that its spreads equal their own spread x cost, bit for
    bit.
- **Data.**
  - `load3` holds the whole history in memory, but nothing before 2021-01-01 was saved, used or printed.
  - Two agents displayed the first lines of `holes.csv`, which hold 2016 hole dates and no price. Those dates are
    already in DATA.md.
- **Writing.**
  - No agent wrote in the repository or ran git add, commit or push. Their code and outputs stayed outside the
    repository, one folder per agent: `st_xau`, `smb_xau`, `at_xau4h`, `ps_xau`, `ppst_xau`, `btc_pmax`,
    `btc_ppst4h` and `selection`.
  - The selection agent's one stray shell redirect wrote a list of file hashes to `/tmp`; it was deleted at once.
- **The reconciler's checks.**
  - The sha256 of the seven files in `rederivation/` equals `MANIFEST.json`.
  - The 20 files that `FINALISTS.draft.md` lists (from `grid.csv` to `rederivation/MANIFEST.json`) have the sha256 it
    records.
  - git shows no change in the study folder since 2e65fdb.
  - The trade counts and exit reasons the agents report equal the files' counts.

## Statement

No difference was found.
- All 3,576 trade lines (71,520 fields), 4,221 score cells, 336 quarter lines and 4,305 week lines of the seven
  would-be champions, on `d`, `v` and `dv` at x1.0, x1.5 and x2.0, are identical to the run's text.
- The selection re-derived from the result files is `select`'s in every column.

Under 7.5 item 1 nothing stops the freeze. The look-ahead checks (7.5 item 2), the code identity (item 3) and
`FINALISTS.md` (item 4) are `freeze`'s own.
