# TradeIQ video 3 (the Supertrend family): the champions and finalists (frozen)

Written by `python -B -m backtesting.research.tradeiq3 freeze` on 29 Nov 2026 11:11 UTC, once (7.5 item 4). Until this file and its sha256 (`FINALISTS.md.sha256`) exist together with round 2's, the guard of `tradeiq3_market.py` scores no window outside [2021-01-01, 2026-11-13) and loads nothing at or after 2026-11-13 (3.3, 3.6), so no result of a sealed window existed when the rows below were chosen. `freeze` refuses to write it again, and `run` and `select` refuse from now on.

The rule (PREREG 7.2-7.4). A row qualifies when all six hold, each on one continuous run of the named window: (1) net(d) > 0 at x1.0 and at x1.5 costs; (2) trades(dv) >= 30 on 1H and 4H, >= 15 on 1D, and trades(d) >= 15 (>= 8 on 1D), counted at x1.0; (3) P/DD(d) >= 1.0 (a P/DD that does not exist, no drawdown, fails) and at least 50% of d's calendar quarters positive (both inclusive); (4) net(v) > 0 at x1.0; (5) net_ex5(dv) > 0 at x1.0: net without its five best trades (r_ex5, in R, is reported beside it); (6) net(dv) > 0 at x2.0 costs. Selectable rows (eligible, not VST information, examinable on every window their symbol must pass: gold e1 and e2, BTC e1) are ranked by P/DD over dv at x1.0, ties to P/DD over d, then to the id by code point, a missing P/DD last. A family's champion is its selectable qualifier first in that order; the VST information champion is chosen the same way among the examinable VST information rows that qualify (examined with the champions, never a finalist); the finalists are the champions in rank order, at most one per signal script, 3 per symbol. A row whose dv trades at x1.0 repeat those of a row of its module table listed earlier (the main rule first) is a duplicate, not ranked (DEVIATIONS.md). They were computed from `results_run.csv`, `trades_dv.csv.gz` and DATA.md's `data_status.csv` by this command and are those of `qualification.csv` and `CANDIDATES.md`.

## The champions and the finalists

The exam reads its rows from this block, one per line: the role (`finalist`, `champion`, `vst-information-champion`), then the id.

```text
finalist XAUUSDm|4H|ST|ST|LO|E200|XT3|S2
finalist XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2
finalist XAUUSDm|4H|AT|AT|LO|E200|XT2|S2
champion XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2
champion XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2
finalist BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2
finalist BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2
```

### Gold (XAUUSDm): 5 champions, 3 finalists, no VST information champion (8 qualifiers, 8 ranked)

| # | Rank | Role | Family | Signal script | Row | TF | Side | Filter | Exit | Stop |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | finalist | ST | ST | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | 4H | LO | E200 | XT3 | S2 |
| 2 | 2 | finalist | SMB | SMB | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | 4H | LO | ADX20 | XT2 | S2 |
| 3 | 3 | finalist | AT | AT | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | 4H | LO | E200 | XT2 | S2 |
| 4 | 4 | champion | PS | PS | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | 4H | LS | E200 | XT2 | S2 |
| 5 | 5 | champion | PPST | PPST | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 4H | LS | E200 | XT3 | S2 |

The rows in words:

1. `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2` (finalist; family ST, signal script ST, 4-hour): Supertrend (10, 3), KivancOzbilgic's script (Pine v4; ATR period 10 with Wilder's ATR, source hl2, multiplier 3): the lower band U = hl2 - 3 x ATR(10) is raised to the previous bar's final U while the previous close is strictly above it, and otherwise reset to its raw value; the upper band D = hl2 + 3 x ATR(10) is the mirror (both bands run on every bar); the trend starts up, turns down on a close strictly below the previous bar's final U and up on a close strictly above the previous bar's final D; a buy event is the trend turning up, a sell event the trend turning down (they alternate), on 4H bars of the bid (UTC): a buy event opens a long; a sell event only closes it, at the next M1 open (long only). Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 3 x the initial risk from the fill, else out at the stop or the opposite event. Filter: a long only while the close is above the EMA(200) of the close (same timeframe), a short only below, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_st.py d7c0fd52ee53713b109d2512ad39961b0cdd153c with the files below.
2. `XAUUSDm|4H|SMB|SMB|LO|ADX20|XT2|S2` (finalist; family SMB, signal script SMB, 4-hour): Smart Money Breakout Signals [AlgoAlpha] (time horizon 25, break confirmation 'Candle Close'): swing highs and lows are pivots of 25 bars on each side (strict ties), known on their confirmation bar 25 bars late; the last confirmed swing high is the armed level (a newer swing replaces it and re-arms it, the update before the break test), and a bullish event is the first close strictly above it, after which it is disarmed; a bearish event is the mirror with the swing lows; BOS and CHoCH alike, so two events of one side in a row are possible, on 4H bars of the bid (UTC): a buy event opens a long; a sell event only closes it, at the next M1 open (long only). Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 2 x the initial risk from the fill, else out at the stop or the opposite event. Filter: either side only while ADX(14, 14) is above 20, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_smb.py 28231a585a5c044bef42eb2c5a3b4c9b6db1d159 with the files below.
3. `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2` (finalist; family AT, signal script AT, 4-hour): AlphaTrend's BUY and SELL labels, each a signal; labels can repeat a side (the AlphaTrend line (KivancOzbilgic; multiplier 1, common period 14) is max(low - ATR, its previous value) in up mode and min(high + ATR, its previous value) in down mode, the ATR the 14-bar simple average of the true range; up mode while the 14-bar money flow index of hlc3 is at least 50, on gold's tick volume; a raw buy (sell) is the line crossing over (under) its value two bars back, and a BUY (SELL) label is a raw buy (sell) whose latest raw sell (buy) came at least two bars after the raw buy (sell) before it (the script's barssince filter)), on 4H bars of the bid (UTC): a buy event opens a long; a sell event only closes it, at the next M1 open (long only). Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 2 x the initial risk from the fill, else out at the stop or the opposite event. Filter: a long only while the close is above the EMA(200) of the close (same timeframe), a short only below, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_at.py 1bdfc6965eb5983e7247f82e4aefdcdce9496ed7 with the files below.
4. `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2` (champion; family PS, signal script PS, 4-hour): Precision Sniper 2.3.0's "Long" and "Short" chart labels, the "RE" re-entry labels included (the script's full gate and its internal model trade, ported whole), under the Auto preset on 4H (Swing: EMAs 13 / 34 / 89, RSI 21, ATR 20, a minimum score of 6 / 10, a stop of 2.5 ATR), the VWAP of the UTC day (of the bar's open time), evidence model v2, volume on (the market's tick volume), the higher-timeframe filter off, grade filter All with Hide C, volatility mode Skip Signals (1.3), one re-entry per crossover cycle, the market's tick for the plan's rounding, entries from the data start (a declared deviation from the script's 2020-01-01, PREREG 1.4 question 8), on 4H bars of the bid (UTC): a buy event opens a long and a sell event a short; the opposite event closes the open trade at the next M1 open whatever the filter says, and reverses it at that open when its own entry is allowed. Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 2 x the initial risk from the fill, else out at the stop or the opposite event. Filter: a long only while the close is above the EMA(200) of the close (same timeframe), a short only below, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_ps.py f968f89e3ce0cd61f98b45f6a64e1ce7b579b2e1 with the files below.
5. `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2` (champion; family PPST, signal script PPST, 4-hour): Pivot Point SuperTrend's Buy and Sell flips (LonesomeTheBlue; pivot period 2, ATR factor 3, ATR period 10): swing highs and lows are pivots of 2 bars on each side with strict ties (a pivot is strictly above, or below, all four neighbours), known on their confirmation bar, 2 bars after the pivot's own bar; on that bar the centre becomes (2 x centre + pivot) / 3 (the first pivot starts it; a bar that confirms a pivot high and a pivot low feeds only the high); the bands are the centre minus and plus 3 x Wilder's ATR(10), ratcheted against the previous close (TUp, the lower band, is the greater of this bar's raw lower band, the centre minus 3 x ATR(10), and the previous bar's TUp while the previous close is strictly above the previous TUp, and otherwise the raw lower band; TDown, the upper band, is the smaller of the raw upper band and the previous TDown while the previous close is strictly below the previous TDown, and otherwise the raw upper band; no fallback: while the previous bar has no TUp or TDown, in the warm-up, its test fails and the band is its raw value); the trend starts at +1 and turns +1 on a close strictly above the previous bar's TDown and -1 on a close strictly below the previous bar's TUp (no turn while the previous bar has no bands; the up test first, whatever the current trend); a buy (sell) event is the trend turning +1 (-1), so the events alternate, on 4H bars of the bid (UTC): a buy event opens a long and a sell event a short; the opposite event closes the open trade at the next M1 open whatever the filter says, and reverses it at that open when its own entry is allowed. Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 3 x the initial risk from the fill, else out at the stop or the opposite event. Filter: a long only while the close is above the EMA(200) of the close (same timeframe), a short only below, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_ppst.py 8cf183535fae6cee8f56d9f86babe84eb001271f with the files below.

`d`, `v` and `dv` (per 0.01 lot after costs; x1.0 unless named):

| # | Row | d net | d x1.5 | d trades | d max DD | d P/DD | d positive quarters | v net | v trades | dv net | dv x2.0 | dv trades | dv net ex5 | dv R ex5 | dv max DD | dv P/DD (the ranking) | dv R / trade | dv R / year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | $161 | $157 | 35 | $102 | 1.58 | 7/12 | $1,461 | 38 | $1,621 | $1,608 | 73 | $488 | 16.8 | $290 | 5.5902 | 0.436 | 5.42 |
| 2 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | $161 | $158 | 27 | $150 | 1.08 | 6/12 | $679 | 19 | $840 | $832 | 46 | $139 | 12.6 | $155 | 5.4093 | 0.492 | 3.86 |
| 3 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | $174 | $170 | 31 | $103 | 1.68 | 8/12 | $1,007 | 41 | $1,181 | $1,148 | 72 | $413 | 19.6 | $232 | 5.0800 | 0.411 | 5.05 |
| 4 | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | $109 | $103 | 37 | $104 | 1.05 | 7/12 | $1,108 | 22 | $1,218 | $1,205 | 59 | $450 | 14.6 | $262 | 4.6447 | 0.418 | 4.20 |
| 5 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | $344 | $339 | 45 | $183 | 1.88 | 9/12 | $1,302 | 45 | $1,646 | $1,580 | 90 | $416 | 25.1 | $423 | 3.8900 | 0.446 | 6.84 |

### BTC (BTCUSDm): 2 champions, 2 finalists, no VST information champion (8 qualifiers, 6 ranked)

| # | Rank | Role | Family | Signal script | Row | TF | Side | Filter | Exit | Stop |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | finalist | PMAX | PMAX | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | 4H | LS | F0 | XT2 | S2 |
| 2 | 2 | finalist | PPST | PPST | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 4H | LS | E200 | XT3 | S2 |

The rows in words:

1. `BTCUSDm|4H|PMAX|PMAX|LS|F0|XT2|S2` (finalist; family PMAX, signal script PMAX, 4-hour): Profit Maximizer's events (PMax, KivancOzbilgic; ATR 10 Wilder, multiplier 3, moving average EMA(10) of hl2 seeded with its first value): the long band is the average minus 3 x ATR(10), raised to the previous bar's long band while the average stays strictly above that band (else reset to its raw value), the short band the mirror; the direction starts up, turns down when the average falls strictly below the previous bar's long band and up when it rises strictly above the previous bar's short band; the PMax line is the long band while up and the short band while down; a buy (sell) event is the average crossing over (under) the PMax line, which is exactly a flip of the direction (invariant I1), so the events alternate, on 4H bars of the bid (UTC): a buy event opens a long and a sell event a short; the opposite event closes the open trade at the next M1 open whatever the filter says, and reverses it at that open when its own entry is allowed. Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 2 x the initial risk from the fill, else out at the stop or the opposite event. Filter: no filter. An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_pmax.py 969b0b8f79d26b16acf1dc70a7d1d63686bf7fda with the files below.
2. `BTCUSDm|4H|PPST|PP|LS|E200|XT3|S2` (finalist; family PPST, signal script PPST, 4-hour): Pivot Point SuperTrend's Buy and Sell flips (LonesomeTheBlue; pivot period 2, ATR factor 3, ATR period 10): swing highs and lows are pivots of 2 bars on each side with strict ties (a pivot is strictly above, or below, all four neighbours), known on their confirmation bar, 2 bars after the pivot's own bar; on that bar the centre becomes (2 x centre + pivot) / 3 (the first pivot starts it; a bar that confirms a pivot high and a pivot low feeds only the high); the bands are the centre minus and plus 3 x Wilder's ATR(10), ratcheted against the previous close (TUp, the lower band, is the greater of this bar's raw lower band, the centre minus 3 x ATR(10), and the previous bar's TUp while the previous close is strictly above the previous TUp, and otherwise the raw lower band; TDown, the upper band, is the smaller of the raw upper band and the previous TDown while the previous close is strictly below the previous TDown, and otherwise the raw upper band; no fallback: while the previous bar has no TUp or TDown, in the warm-up, its test fails and the band is its raw value); the trend starts at +1 and turns +1 on a close strictly above the previous bar's TDown and -1 on a close strictly below the previous bar's TUp (no turn while the previous bar has no bands; the up test first, whatever the current trend); a buy (sell) event is the trend turning +1 (-1), so the events alternate, on 4H bars of the bid (UTC): a buy event opens a long and a sell event a short; the opposite event closes the open trade at the next M1 open whatever the filter says, and reverses it at that open when its own entry is allowed. Every decision is taken at a bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position at a time: an event of the open trade's side is ignored, and after a stop or a target the row waits for the next event of either side. Stop: 2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R). Exit: a target at 3 x the initial risk from the fill, else out at the stop or the opposite event. Filter: a long only while the close is above the EMA(200) of the close (same timeframe), a short only below, read at the entry's decision close (it never closes a trade). An event whose ATR(14) is missing or not above 0 opens nothing. Code: tradeiq3_rules_ppst.py 8cf183535fae6cee8f56d9f86babe84eb001271f with the files below.

`d`, `v` and `dv` (per 0.01 lot after costs; x1.0 unless named):

| # | Row | d net | d x1.5 | d trades | d max DD | d P/DD | d positive quarters | v net | v trades | dv net | dv x2.0 | dv trades | dv net ex5 | dv R ex5 | dv max DD | dv P/DD (the ranking) | dv R / trade | dv R / year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | $273 | $237 | 73 | $119 | 2.30 | 8/12 | $430 | 70 | $693 | $535 | 143 | $345 | 28.8 | $170 | 4.0643 | 0.271 | 6.61 |
| 2 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | $345 | $325 | 55 | $151 | 2.29 | 6/12 | $393 | 58 | $737 | $697 | 113 | $247 | 13.4 | $190 | 3.8784 | 0.252 | 4.85 |

## The checks before the freeze (7.5 items 1-3)

Provenance: the grid was checked against PREREG 6's count table (tradeiq3.COUNT_TABLE), the markets were the store's (tradeiq3_market.load3, to 2026-11-13) and the holes DATA.md's (holes.csv).

- 28 of 28 rows of the 7 would-be champions are the same on markets cut at each window's end (d and cw-a at 2024-01-01, cw and cw-b at 2026-11-01; freeze_checks.csv)
- the data served equal run_info.csv's (6 markets)
- the code and the versions equal run_info.csv's; git hash-object agrees
- the re-derivation's inputs (rederivation/) are this selection's and REDERIVATION.md names every would-be champion

## The selection's inputs

The sha256 of the files the rows were chosen from (later stages refuse files that differ):

```text
sha256 grid.csv 141a9bb53cfffbe1308d5d389cfc6d3d453cc36d26da66ce4e82dcd80af36fbe
sha256 results_run.csv 7ee7e16f2cc29a2ef6284e79209d91f5f609f5b71279a0a554fee9c19708da30
sha256 trades_d.csv.gz 9b44733f631685b1787b835730dcc20553f910b6fbca290a163e27dacce063c4
sha256 trades_v.csv.gz f752b8c57dd4c9bf59bcd156388555f5cb083fd973d30ba654281b7dede60221
sha256 trades_dv.csv.gz 3318771260017853e093c5f1334ea68c5e3dda6fe5a7cc79446e32e5982ee541
sha256 trades_cw.csv.gz aa3a4896b27897bc34689bb8f919486bbba9ca2643cb24411e44740812511e83
sha256 trades_cw-a.csv.gz 0577816d6174aec951954630cc16113e0d6525e628aa672b64d6c587dadbcdd0
sha256 trades_cw-b.csv.gz 0a5f1b5f0d289497bacc5a83e808b9afb2b12a954d9b2956fa4e42766b4db1fd
sha256 quarters_run.csv d7002fbf58a796d3f83ef591fa5f6c806d5bb7c1068d77fb5a5bbabdc1eec5f9
sha256 weekly_run.csv.gz 11e4b02eb09484732def34a0b113ae41179b63b8d4fc26aba046dc63b7f63687
sha256 buy_and_hold.csv c0754cb21b14c9405eb5d63628e2086f8b861e0fe031c10ebf75437f24f738c1
sha256 run_info.csv 674f43a9bd508e5ab7ada31c3d53baa18f7d1fe5cd8aa47a836a9a18e7bb4fdd
sha256 holes.csv e384f195df28c4625cbd637876bc46f15c8d9bf03ea968f0184697e6d2a86844
sha256 data_runs.csv ce077db81d7691563529574e30821cb22de7411ef8f777a2600f39ca098b1b85
sha256 data_rows.csv eeeef32ead3365e709dd4224cd29e9c8ecf84c15060561bf1528ecc7774f2fec
sha256 data_status.csv f8c9e1e55e67d8ca2c32d395d881e62f7da8c3736e0278309c50ed9eaf3daaa3
sha256 qualification.csv 0bbeb90b07777acce4dfdcefea672a1c29badf383a566ee2e7fae462e143a2e8
sha256 champions.csv 6df475fa76613fef9f0ae7b74f33d577d0689d4abad9ca60e5ba20a75629373a
sha256 CANDIDATES.md 42f57eda23e35f87754e657d564829f2a8617006e0baa5e685b6fffaa85361a5
sha256 rederivation/MANIFEST.json 2c7e7a565f65ad26dc56868cbb517a95dadef5b126996f4351f5df30630791a1
sha256 REDERIVATION.md 06a875929ac3ef27463717022306146c0da6805b2a9250224876ce7b6b4f407b
sha256 freeze_checks.csv 23c33482687cf0ce208391ae57f970c5d1e3e0a9748d383cb3e8dd2bb2d1a41d
```

## The environment (study 2's D13)

```text
env python 3.10.11
env numpy 1.26.3
env pandas 2.1.4
env numba 0.66.0
```

## The code (git blob ids, `git hash-object`)

`blob` lines: every file a result depends on (7.5 item 3: the harness, the shim, the filters, every port, the study 2 ports used, every rule module, studies 1 and 2's helpers); `info-blob` lines: the drivers, recorded, not required.

```text
blob tradeiq3_market.py 64f358f2fcb09f1f7fc271c1480f038f84e65b88
blob tradeiq3_filters.py d7340db87d2008677ecb63c2c8f9f41aa8dd846a
blob tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
blob tradeiq2_filters.py 6b148d5bc06920447c91e115f9f556f5361fbb96
blob tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
blob tradeiq_ind.py 2a6483a415eb50b9b5e067fe899f4922e085ce9f
blob tradeiq.py d0ad7f06a2268eb14d99d78965edc789a3aba125
blob external.py 5f037a44b07e954cd0a857e677914eec42205c90
blob balke.py c7e86b6febce665096f18b1b95cc10711557ed00
blob config.py 5585bf412626c3eb4bbb5aaf04daa55e3b78eaa2
blob store.py 3dda14c5133e1be9af5a4d9c299236bb1b493b92
blob tradeiq3_ind_at.py 7c4db655d08ebc13db75087f3b2f91f3f7101c8e
blob tradeiq3_ind_pmax.py cf11f7780def37fc90e810272d26289248cb0867
blob tradeiq3_ind_ppst.py e5615672104308d4557cc8a68707ae29b62a879d
blob tradeiq3_ind_ps.py 5816afb4f15b2632a01aabcbd48ff094dc2dbcb7
blob tradeiq3_ind_rmi.py a3177ee23a8ac28bfd5e0f659a74781bfc342418
blob tradeiq3_ind_smb.py 08f41ae7875d8625afac5720ba35b171a3d3f843
blob tradeiq3_ind_st.py c8118961851e907f4ba701cbd5b43ef6ac5ce5d0
blob tradeiq3_ind_vst.py f68e38651adaa48311310b6716a2941a3709ae63
blob tradeiq2_ind_coil.py 2d734f1864c5313bfc77d399c1abf52dc98572eb
blob tradeiq2_ind_msd.py 6dc2ce35e979fd762b8764480fc4a8364b9b4738
blob tradeiq2_ind_ribbon.py 100379b349c9d11d5f4a11f094ff1783c1ecaac8
blob tradeiq2_ind_ha.py e9d1844fdbfd5c62d75eb86a525425ce50497b73
blob tradeiq2_rules_ha.py 8863ff0c752e109f306cd3804ae11fb888acd77b
blob tradeiq2_rules_ribbon.py c51009eac6717225277a34e3f3413be4c8c83d05
blob tradeiq3_rules_at.py 1bdfc6965eb5983e7247f82e4aefdcdce9496ed7
blob tradeiq3_rules_combo.py ddde3b626ccb7075a963938c39870dba6d6e1a45
blob tradeiq3_rules_common.py 17eef0371ab9ac515307759b947b9c4de9410ef8
blob tradeiq3_rules_pmax.py 969b0b8f79d26b16acf1dc70a7d1d63686bf7fda
blob tradeiq3_rules_ppst.py 8cf183535fae6cee8f56d9f86babe84eb001271f
blob tradeiq3_rules_ps.py f968f89e3ce0cd61f98b45f6a64e1ce7b579b2e1
blob tradeiq3_rules_rmi.py a83a9e9bedb537e23ca71a5c796ed882a534d41c
blob tradeiq3_rules_smb.py 28231a585a5c044bef42eb2c5a3b4c9b6db1d159
blob tradeiq3_rules_st.py d7c0fd52ee53713b109d2512ad39961b0cdd153c
blob tradeiq3_rules_vst.py 95d3a2f6f314bab8ceac3c7dbca79c429f70133f
info-blob tradeiq3.py 7897eedde90c15c374a0711b4c0b1bd69c5cad59
info-blob tradeiq3_select.py 0815ce9be21a52388be1d37120c681d654ee28d2
info-blob tradeiq3_data.py 2a51aaee4ed462e5f8af9883ece209f530076e4a
info-blob tradeiq2.py 375e545a7f84ccc1793da02f75f3780cd8bcc63f
```

## The shim's allow-list (3.3, 4.1): the private helpers and loaders of studies 1 and 2 it calls

```text
allow store.load_m1 store.py 3dda14c5133e1be9af5a4d9c299236bb1b493b92
allow store.DEFAULT_STORE_DIR store.py 3dda14c5133e1be9af5a4d9c299236bb1b493b92
allow tradeiq_market.BINANCE_DIR tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.load_binance tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market._binance_files tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.binance_volume tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market._window_ix tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market._unit_marks tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.metrics tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.account_curve tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market._edges_days tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.unit_curve tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.weekly_pnl tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.quarter_pnl tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq_market.buy_and_hold tradeiq_market.py dc784854b60c0bcb4b01b189b8a7cd5516267b04
allow tradeiq2_market._run_single tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market._marks tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market._NoSinglePath tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market.Run2 tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market.COUNT_KEYS tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market.r_stats tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow tradeiq2_market._flat_trades tradeiq2_market.py 985bdb991d8069d8728bc2a33531ff3c4a597f13
allow balke._multi_kernel balke.py c7e86b6febce665096f18b1b95cc10711557ed00
```

## The data identity (7.5 item 3: the store spans and the Binance files' sha256; `run_info.csv`'s)

```text
data XAUUSDm m1_bars 3818086
data XAUUSDm first_m1 2016-01-03 23:00:00+00:00
data XAUUSDm last_m1 2026-11-12 23:59:00+00:00
data XAUUSDm served_until 2026-11-13 00:00:00+00:00
data XAUUSDm data_sha1 319a63184a8d6481ee1a53ed8f013f35ed962033
data XAUUSDm binance_sha1 (none)
data XAUUSDm klines_last_day (none)
data XAUUSDm klines_sha1 (none)
data XAUUSDm holes_sha1 65b7bc863c73ca77169945084e4b31488b13a4f4
data XAUUSDm store_first_tick 2016-01-03 23:00:02+00:00
data XAUUSDm store_last_tick 2026-11-25 23:59:59.968000+00:00
data BTCUSDm m1_bars 4642163
data BTCUSDm first_m1 2018-01-01 00:00:00+00:00
data BTCUSDm last_m1 2026-11-12 23:59:00+00:00
data BTCUSDm served_until 2026-11-13 00:00:00+00:00
data BTCUSDm data_sha1 a06b6b6065ba66079074b34ad15bb20d348657bb
data BTCUSDm binance_sha1 e9592fc2587f696dfcf5338658ac5c482a05a6df
data BTCUSDm klines_last_day 2026-11-26
data BTCUSDm klines_sha1 f9c427cb097032307911728aeb3eaff7658b42cd
data BTCUSDm holes_sha1 0474d16cb80c8034dae7976feb1fa7fcd0983dda
data BTCUSDm store_first_tick 2018-01-01 00:00:00.132000+00:00
data BTCUSDm store_last_tick 2026-11-26 23:59:59.006000+00:00
data EURUSDm m1_bars 3312958
data EURUSDm first_m1 2017-11-01 00:00:00+00:00
data EURUSDm last_m1 2026-11-12 23:59:00+00:00
data EURUSDm served_until 2026-11-13 00:00:00+00:00
data EURUSDm data_sha1 aa967e6d7c4b1ba70524049c7a3259f96ff87618
data EURUSDm binance_sha1 (none)
data EURUSDm klines_last_day (none)
data EURUSDm klines_sha1 (none)
data EURUSDm holes_sha1 9d62f6b17fb71cd3bea80cfbaa49f80a9955f6f2
data EURUSDm store_first_tick 2017-11-01 00:00:00.012000+00:00
data EURUSDm store_last_tick 2026-11-15 23:59:53.426000+00:00
data GBPUSDm m1_bars 3332024
data GBPUSDm first_m1 2017-11-01 00:00:00+00:00
data GBPUSDm last_m1 2026-11-12 23:59:00+00:00
data GBPUSDm served_until 2026-11-13 00:00:00+00:00
data GBPUSDm data_sha1 0cac8885f6a9183293879f6d60705eee2b1c93d9
data GBPUSDm binance_sha1 (none)
data GBPUSDm klines_last_day (none)
data GBPUSDm klines_sha1 (none)
data GBPUSDm holes_sha1 0aa8f1cc0147ef5d00bdee949494b3929fdc89bd
data GBPUSDm store_first_tick 2017-11-01 00:00:00.074000+00:00
data GBPUSDm store_last_tick 2026-11-15 23:59:59.828000+00:00
data USDJPYm m1_bars 3327484
data USDJPYm first_m1 2017-11-01 00:00:00+00:00
data USDJPYm last_m1 2026-11-12 23:59:00+00:00
data USDJPYm served_until 2026-11-13 00:00:00+00:00
data USDJPYm data_sha1 e5a9ddf4f93ea4ee4810b33269ce9b166a1034ec
data USDJPYm binance_sha1 (none)
data USDJPYm klines_last_day (none)
data USDJPYm klines_sha1 (none)
data USDJPYm holes_sha1 ae9e444e7f95af0eba4873f8d86e46e7f44a76cc
data USDJPYm store_first_tick 2017-11-01 00:00:00.903000+00:00
data USDJPYm store_last_tick 2026-11-15 23:59:59.746000+00:00
data USTECm m1_bars 2196721
data USTECm first_m1 2020-06-01 00:00:00+00:00
data USTECm last_m1 2026-11-11 23:59:00+00:00
data USTECm served_until 2026-11-13 00:00:00+00:00
data USTECm data_sha1 f89351fd7af049259f7ace7aeb28c0431732ccf4
data USTECm binance_sha1 (none)
data USTECm klines_last_day (none)
data USTECm klines_sha1 (none)
data USTECm holes_sha1 3705b4581c1f455379520df64566000ec7e6cb68
data USTECm store_first_tick 2020-06-01 00:00:00.073000+00:00
data USTECm store_last_tick 2026-11-13 21:54:59.935000+00:00
kline BTCUSDT-1h-2018-01.zip b649198039645124717f334443ae550d1060661ee03c5fb605cf067fab26dc85
kline BTCUSDT-1h-2018-02.zip 4e040b57a38af99b1f86efb12d95aed406b575af67b8038831523ff6362225d1
kline BTCUSDT-1h-2018-03.zip a3f45f20d28eab88292d1baac72402ebf59f4462d0bb834288f69b59a65cbf5f
kline BTCUSDT-1h-2018-04.zip d0fe439f2afab8677e423c9748bc96ef9694b8d60bf8a59790fd776d8ed18d87
kline BTCUSDT-1h-2018-05.zip a365154fb49c29060df5f5b6a79181e4e667ca1bac049df26a067faa634ffa62
kline BTCUSDT-1h-2018-06.zip 20894cb34d1049cbdd93df83be5f218c6ae1b5ca27b689b1b076ac5bc809fb81
kline BTCUSDT-1h-2018-07.zip 29610f0bb84011e494b83881584d1eb2d3a61c5801ee51ebea7c1c4e6a9b4210
kline BTCUSDT-1h-2018-08.zip cad3b2b11aefa082a07ae3d8f11dfd6ee5018702dfd3986277151b66ae002991
kline BTCUSDT-1h-2018-09.zip d8109c9f64af195fb9babf498f84ece9e7ac471618977202dcf710461e124d00
kline BTCUSDT-1h-2018-10.zip 959094f6d37e7cae75951cea30fdc3d5b1eb9de58a6cf1ce40f0e49d0adfb79b
kline BTCUSDT-1h-2018-11.zip a75aba58d80b798809e47819990fad71418c0982be1c4643b5a0490e0f86bd91
kline BTCUSDT-1h-2018-12.zip c5f05f2966529220add51dc1ee66ab7408ae787179f96c288e4f6ff021f51edd
kline BTCUSDT-1h-2019-01.zip 41cb84ccff03d5372f22e7502a1c563dd7b3b15347fe086b16daa98aced7a179
kline BTCUSDT-1h-2019-02.zip fc054507a0f33b54bcc2f292243b8caa765927572e92731283f42498c64dc4e6
kline BTCUSDT-1h-2019-03.zip 2c4a969908c2570299052b4faf27b4a39561b1043babc7a65a846a6a65abaa2e
kline BTCUSDT-1h-2019-04.zip d37e1150e8f4556a22cb2ed98d9b6eefe7b5df3be9f06587e273baea2bbf960e
kline BTCUSDT-1h-2019-05.zip ddffd71adc100760d31ab5ea0fb8d8ccf5f3c80a06a31808a024324b4a693799
kline BTCUSDT-1h-2019-06.zip 079b0071aaf0642d3608bca3ee14e50e394550176da3e4029d22761e288466e8
kline BTCUSDT-1h-2019-07.zip f45beec30a4812d42b8eb3a34da3f75e5dee0433032a06ba57ff48644ee7c2f9
kline BTCUSDT-1h-2019-08.zip 50b058b5774190b577f1bc45767aeb33f4e947dc00e8d143f6c4afa0f5a3cd34
kline BTCUSDT-1h-2019-09.zip 2aaaf6e4d0455b889225ca1cfde23a15e2359850f803bc9998df30ac1bbef63f
kline BTCUSDT-1h-2019-10.zip d44a2b3e463683c8bfc61c2f15f156665dc3dd3835e69c2ea3b49a518ca14b43
kline BTCUSDT-1h-2019-11.zip 63572600e87350f1d5679049a44e8338cf7b692d0c67220dc316267a91af108b
kline BTCUSDT-1h-2019-12.zip 87267b84d9f0e64ec94799d62de6730825c6a44f154ada5ed8c2dd267df78481
kline BTCUSDT-1h-2020-01.zip 4ef7fa698b6821493f4c8317bc616d48bcdf5951d32fe6e40aaa7608886e51ca
kline BTCUSDT-1h-2020-02.zip 0189065a1b789825448530cb3fdddcefa45ca13b0a6bca181f358c72d3a6d5e6
kline BTCUSDT-1h-2020-03.zip cc36c481c31ef93115d96b5a7045ec2ef737e5339546d6688cb1f677526c6787
kline BTCUSDT-1h-2020-04.zip 4f08d13c81cadf8d5fc7afcd0924d084d2f81c7d004323812e7508ad135f89e7
kline BTCUSDT-1h-2020-05.zip 1559b30329851938a54e6782cd28dcbf34ec27a6cc82132250db9a357f4eaf5a
kline BTCUSDT-1h-2020-06.zip 2ccf45a7307e09dec1fd3622d54057e7e44371bf70a8be1030687f654341799e
kline BTCUSDT-1h-2020-07.zip 378b83c163c8d315075189b039b027d705c3ae225461f04c1226569a4edfcb99
kline BTCUSDT-1h-2020-08.zip 3b4fbdfe798389a1317e333772f176bce711856d87e68c1b77f09631b0cf4b84
kline BTCUSDT-1h-2020-09.zip 46f236c7cd38d72d4a37e80a45e357e7bec48bc89cc6a36c0c17ceb92ce8d101
kline BTCUSDT-1h-2020-10.zip 72fe011922ace0851a44ffa51327d75545212a7e8179867d514a5934ce93a6e0
kline BTCUSDT-1h-2020-11.zip c3f3548fd082f0fa63d2138a5aca3b572729f6351de8a20c895a80acd3ae395b
kline BTCUSDT-1h-2020-12.zip c880c8e76e2dbcbed04bc1ddd549949a94a4314520dc1f1becbd881453aa5ede
kline BTCUSDT-1h-2021-01.zip a2fa12bec12d942e58dbc7fb223973bd2173dfccf8e09edc501bda40b3c3638e
kline BTCUSDT-1h-2021-02.zip 8cd20f5058dc7585cfa874a3ab0e5fd0096f369c182d8fda80dc16495050e018
kline BTCUSDT-1h-2021-03.zip 748783e9715835dd334fbc0cbbff0518962ebbcbe0430acb65f2f506193bad2d
kline BTCUSDT-1h-2021-04.zip e5a33803814e6771c4c85e8f2e28e90e46d40f14ca3180a8c10c305cf07fab74
kline BTCUSDT-1h-2021-05.zip 728503d417904afff17b403e66f74c18ed0067d3f8e4215130c8a97180c9fccc
kline BTCUSDT-1h-2021-06.zip 9ea9585cf2c938044d2d1b613f451ff9482bd7d2a38da2c9d22cf0c9f00f65ac
kline BTCUSDT-1h-2021-07.zip 993a88728e31b4c4e6f3b28442ab251de5ee434fe06865e1b57063a4f91fc8d9
kline BTCUSDT-1h-2021-08.zip 5cadb462255761842326a2c4b5fe2a91c8a2135c3ba6dd5f0969877f0722f4be
kline BTCUSDT-1h-2021-09.zip 0d344f8ab39d910c148b89fada91256afcb3e8b20eb812ebc158ac8ac527ea07
kline BTCUSDT-1h-2021-10.zip 8065fe2ddd9992398b49fb76e83a60e51392e1ecd4b46c438c075d3e5f6e2291
kline BTCUSDT-1h-2021-11.zip 64d376e949c3518c3b526cac41322114a2e7287395e9089f0da34e25079c2940
kline BTCUSDT-1h-2021-12.zip b01133a69b22aa7904742a06a892ff3811152377f61e23977051a937afe2fbaa
kline BTCUSDT-1h-2022-01.zip e04068d0aee5e3571dc7e9a1d220475047f544e1cf1bad800b7cbbf190281c40
kline BTCUSDT-1h-2022-02.zip 4e479b38278726cccb9257f5564c5c78477144d3ffe69df6afaf3b55ace617be
kline BTCUSDT-1h-2022-03.zip 1cfb082f6bc9a2937b5b846073ddf65f71b18f2502778ac667aab3421ef80085
kline BTCUSDT-1h-2022-04.zip 7157a267e70bcd9ae04a8898527fad00d7733e941df9b95a1d5e0ae6dcd61c3e
kline BTCUSDT-1h-2022-05.zip ff0744eceba5e6d2f7145ecfdc9d3fac84f4576c15221dbeb71c6d6e59484300
kline BTCUSDT-1h-2022-06.zip b18f6f8edbb41960f81aec100c7836fdc0de6d640ee4309a3d0fad999ae0a2c8
kline BTCUSDT-1h-2022-07.zip 9f0ba9663f9fada7692b3cfe645df3832599f9e785056ddd77bd464475553e9e
kline BTCUSDT-1h-2022-08.zip 3cc22044f94cb303d12013293ba6db6d44abdf1490d38d00f1389e98717a3891
kline BTCUSDT-1h-2022-09.zip a65dcd73017d92ea8d86e82ea1aee3dac55881f8672594d2e85d1cf392e1e78a
kline BTCUSDT-1h-2022-10.zip 2591cbbe022ce9d4559aee1fa41ea0033324c2c4debc776cfedc9588167d413b
kline BTCUSDT-1h-2022-11.zip 5608adf8602a8ac616ee03c2c4461a37f4646631d67edf3d2f1a94e82e5c5065
kline BTCUSDT-1h-2022-12.zip 69c5e5f01df947bfea48ab3c8e2f462b7358effa9e2700489a4ad0dbd29b24aa
kline BTCUSDT-1h-2023-01.zip ea8caf7fd56c7f7143723f56f8d12a2fc0b643badbcdae5c660db2d11454a11d
kline BTCUSDT-1h-2023-02.zip 53525b700548a19488fcb8754778acdf7941c9ba0b6e7eb548a51a376ef8d86b
kline BTCUSDT-1h-2023-03.zip 7f2afb8e0179a57ac31eab5205660298ba5eb77039ac2e21aef9b715ff3d06ce
kline BTCUSDT-1h-2023-04.zip 1787dc83836deafaa77d4276cbe3b3ca1fe0083b3017079e3560605ff4f7a4ba
kline BTCUSDT-1h-2023-05.zip 16b33557a4a4040fc56c711f4b1a750ebafb5a7f8dd46c060d9fc8c66cdc1982
kline BTCUSDT-1h-2023-06.zip 05f87fb5f004ee0aff019adb7015afab8df0baaaf2b77154d75ae53e18d59b11
kline BTCUSDT-1h-2023-07.zip f49a738a793055a583784e78a54840a43861fd110118cbe1add14ef1afb63032
kline BTCUSDT-1h-2023-08.zip e983243d44536a06ff4707cf35df29f636fe788e6fb69c3b3feed2ef43d343d4
kline BTCUSDT-1h-2023-09.zip 28e12ccaf15745bfe11f570b9079793750047fde3d340fe0231858b26bc0f9d9
kline BTCUSDT-1h-2023-10.zip 165ec50601f914d6c41b776414096bc73974bf45fcd41aaddfedd1cf66cb6c6e
kline BTCUSDT-1h-2023-11.zip 4f550d182d529839dd9cfc28ef0ecca8cd8003e991067e92a2af5b9e92762f49
kline BTCUSDT-1h-2023-12.zip 6117d93e3eb6574df6b0087a45cf12e171afe91789b523b0bfcce00d8f1b6e37
kline BTCUSDT-1h-2024-01.zip cf873a185bd5b24b8e00034e49583fcb49928e0c3a45c6fc27a632a683655417
kline BTCUSDT-1h-2024-02.zip b83aa7319ef1d4baa7b923c0fe802b88dfaf241c7456af295f1f656a24379b33
kline BTCUSDT-1h-2024-03.zip b0851daf609d6ab82fdf8f1d1c4fbd974bc1b4e6530a832067516ac1c2be63a6
kline BTCUSDT-1h-2024-04.zip e266707ad2ea3cd4680bf1ac5025f0c1bfeb38e703374a91f8dc193d1ec8d48f
kline BTCUSDT-1h-2024-05.zip 077c71eec71a8ecf2edb6e3a3927b600b8f358fd37066ce120c19fb5302a9ab8
kline BTCUSDT-1h-2024-06.zip 2e1f968fa34b9feabfb19cc6eec47a146e20d64a706f4b17d0babf4d2f475c39
kline BTCUSDT-1h-2024-07.zip 41fd58a70ae40bebb74682555cc5054709f8dde0f5c8193ae2103dac95274e5f
kline BTCUSDT-1h-2024-08.zip 88521a975ee7bfdd21f891d81f4243a01b90b977cf525d11747e27c66e3bad60
kline BTCUSDT-1h-2024-09.zip 123f402c6dbf19b9b72b4af7ad4d5325c73ba4833148cc398b803d7a34ac5c5f
kline BTCUSDT-1h-2024-10.zip 393b18ad2634f0cd3b2fd54321c8286ea143419cf3129b4cc44e089681912b03
kline BTCUSDT-1h-2024-11.zip 7a51fe8811c754ff43a2be0ba10e53a6d4218521e27ac765fbc9a1ca0fc15bac
kline BTCUSDT-1h-2024-12.zip dfec812f73a84257b195cbdaed34d020fa77e845625c061c13bd6a60e7ef9372
kline BTCUSDT-1h-2025-01.zip e7f2aaa5396a8062a57ab29ce9fab2d76b2c84ec58815d4ab7b3fe16f78c7118
kline BTCUSDT-1h-2025-02.zip 7420f55c93f61d7e734fc9d2507c7f2fcb5eaf48112277cecd241d4e1dbf3bd5
kline BTCUSDT-1h-2025-03.zip b5ae8bb57e5e526c2050c9f8229b723871a5af47d80c53453abf61847a5f3aa6
kline BTCUSDT-1h-2025-04.zip bbec48ed5f7b603bbceff943ad0dccd3c29cae6d14161bcd2eabc9f762ff0a35
kline BTCUSDT-1h-2025-05.zip da6213bf4c57ea60faed3ef1f6a0ecb87f22ca7a3a67614604cf44d2d6b265fe
kline BTCUSDT-1h-2025-06.zip d0760943538f48032dd066401e53f46bbf4868e6545929678e23bcdee032a5e8
kline BTCUSDT-1h-2025-07.zip 487738ee596380eaad32a2a93c75d17e1ebdd165a9b544c0e44be36079f5c02e
kline BTCUSDT-1h-2025-08.zip a99ec5bac64333fb521b2ab1bac5e8387eede6413cc7841656a02be95613c64f
kline BTCUSDT-1h-2025-09.zip b0ad5b54097f6adb440d07204fd215dae9b224fb73569fd4309a55c9234d46b3
kline BTCUSDT-1h-2025-10.zip 5426b1b48905963d50e11d1243910b5fa05a89c9a2003bcd5082561d352a2123
kline BTCUSDT-1h-2025-11.zip 1f28f02e33e1f19e5163cd45b67c07b3b75870e78dbbf9f861d1348ca372d942
kline BTCUSDT-1h-2025-12.zip d546c6e44b443e34cef5122043c5cdd3b9c76980e23cc408dafd9f6f76d65c05
kline BTCUSDT-1h-2026-01.zip a40e86beb4f1e6d4b19ca022c87b8b2f0e4e40874d349a5a75b27baa9634c858
kline BTCUSDT-1h-2026-02.zip 0be4e5c92892495c5da5b371fe8755f2d508b28a58414b4171284480806ed6c4
kline BTCUSDT-1h-2026-03.zip 44f383f9423f96cdc29e03b4ba8062296763dd740ab1d93f04b62c88bac30aa6
kline BTCUSDT-1h-2026-04.zip 9f8e49b70978177414a005a6e84b1cf891f97b0196526cbd579535449c14b6f6
kline BTCUSDT-1h-2026-05.zip 11b8537dc1769a7de9d6cb2e0354dd4a376018986a826c67d1078e25fbf8fb80
kline BTCUSDT-1h-2026-06.zip 7c446aee297f382ee92b8d9b3300a1d7c21bed8166118f3bb261275bed5e308e
kline BTCUSDT-1h-2026-07.zip ec98553c10acdbf3f210c55045614e8d3daf616e407c36718269361b1e972b16
kline BTCUSDT-1h-2026-08.zip 1fa85817e358f73e0dd9509f6f31c79bf9b23d9470971a882c8f814871a3fccf
kline BTCUSDT-1h-2026-09.zip 39b31046d702bd7e482e03b125d6fbfd730147aa5d9ad03d8b04bf1961a8e9bd
kline BTCUSDT-1h-2026-10.zip da174c1563c8436f1700be3587800376f6edadfa12e28a142ac8a5dc53f2d1a3
kline BTCUSDT-1h-2026-11-01.zip c249a8f52ba752d31c84be6fd8d1a5ea534c2a5b004217c62ab3faa21773597c
kline BTCUSDT-1h-2026-11-02.zip c91592166ee5b84953a3ab57ad1f54530c7e8b6387634a57ebccbe32bc534f45
kline BTCUSDT-1h-2026-11-03.zip f081400c4377c596b68aa5f9cadafb4c47b246e9372fef7baf83148f7692d649
kline BTCUSDT-1h-2026-11-04.zip faa565c58f60e4120bc9d075f44712ef32b94dd92eea5c040a005502a27e08a1
kline BTCUSDT-1h-2026-11-05.zip 9ddc37b7e816f9e5993932fc6ce64c71663adbe75db9f8b788f5a0b29b57ad52
kline BTCUSDT-1h-2026-11-06.zip f3ef73ff6eb17da40373971971374cb6ff78ad01bb33731ab4b0c6bc6526ec0d
kline BTCUSDT-1h-2026-11-07.zip 3e6503234dcdc17139d24cdb91f56fca50296daaf771a005a0e34446b4435f23
kline BTCUSDT-1h-2026-11-08.zip f0dbb3b2b892ff82ba136d0948e8e1bafe57a88a48dc2442a27bea3c8a7a95fb
kline BTCUSDT-1h-2026-11-09.zip 19197f5e2d76b0953cc3d6920b042d6ffba4c6ec6035a3affa8d5da014f74b79
kline BTCUSDT-1h-2026-11-10.zip 35fae9d73eed8792f28e40f5a2d041b62166e8e98e5360a81e71cead0ee7d47d
kline BTCUSDT-1h-2026-11-11.zip 819569d7624e266c45bf0e6184a3c9b07757d504f0711d3818f104a0ef6c1971
kline BTCUSDT-1h-2026-11-12.zip 6233ebe913114bc7388c32e13bc516d70647906a6f55617673624546bc664854
```
