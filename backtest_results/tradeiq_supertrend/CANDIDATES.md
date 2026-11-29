# TradeIQ video 3 (the Supertrend family): the candidates after d, v and dv

Written by `python -B -m backtesting.research.tradeiq3 select` on 29 Nov 2026 10:08 UTC from the CSVs of `run` (written 2026-11-29 10:07:41+00:00). **This is not `FINALISTS.md`.** Nothing is frozen: the would-be champions and finalists below are what PREREG 7.2-7.4 give; they become champions and finalists only when `freeze` writes `FINALISTS.md` and its sha256 (7.5). No window outside [2021-01-01, 2026-11-13) has been scored (3.3): `run` served every market to 2026-11-13 00:00 UTC. The text `freeze` would write now is `FINALISTS.draft.md`.

Per 0.01 lot after Exness costs (the spread at every fill, one extra spread on every stop fill; no swap). `d` is 2021-01-01 to 2024-01-01, `v` 2024-01-01 to 2026-11-13, `dv` the two as one continuous run; every window starts flat. P/DD = net profit / max drawdown on equity marked at M1 extremes. R per trade and R per year are the row's own R over `dv` at x1.0 (4.4), reported beside the ranking.

The re-derivation's inputs (7.5 item 1) are in `rederivation/`: the decisions of the 7 would-be champions and their trades and scores on `d`, `v` and `dv` at the three costs.

## The rule (PREREG 7.2-7.4)

A row **qualifies** when all six hold, each on one continuous run of the named window (7.3):

1. net(d) > 0 at x1.0 and at x1.5 costs;
2. trades(dv) >= 30 on 1H and 4H, >= 15 on 1D, and trades(d) >= 15 (>= 8 on 1D), counted at x1.0;
3. P/DD(d) >= 1.0 (a P/DD that does not exist, no drawdown, fails) and at least 50% of d's calendar quarters positive (both inclusive);
4. net(v) > 0 at x1.0;
5. net_ex5(dv) > 0 at x1.0: net without its five best trades (r_ex5, in R, is reported beside it);
6. net(dv) > 0 at x2.0 costs.

**Selectable** rows (7.2: eligible, not VST information, examinable on every window their symbol must pass, gold `e1` and `e2`, BTC `e1`; DATA.md part 2 decides) are **ranked** by P/DD over `dv` at x1.0, ties to P/DD over `d`, then to the id by code point, a missing P/DD last (7.4). The **champion** of a symbol and family is its selectable qualifier first in that order. The **VST information champion** is chosen the same way among the VST information rows (VST's own and the two VST-signal HF200 rows) that qualify and are examinable; it is examined with the champions, never a finalist. The **finalists** are the champions in rank order, VST's excluded, at most one per signal script (a COMBO row counts as the script whose signal it trades), 3 per symbol. A **duplicate** (its `dv` trades at x1.0 identical to those of a row of the same module table, symbol, timeframe, side, filter, exit and stop listed earlier, the main rule first; DEVIATIONS.md) is scored and reported, not ranked, and counted once by multiple testing. Rows that DATA.md marks not examinable (data) on `d`, `v` or `dv` are not ranked (3.5 Part 3).

## What was run

| Symbol | Rows | Eligible | Selectable | Not examinable | VST information | Not eligible | Claim-market information | Data served |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | 672 | 518 | 466 | 52 | 82 | 72 | 0 | to 2026-11-13 00:00 (data sha1 319a63184a8d) |
| BTC (BTCUSDm) | 678 | 518 | 466 | 52 | 82 | 78 | 0 | to 2026-11-13 00:00 (data sha1 a06b6b6065ba) |
| EURUSD (EURUSDm) | 14 | 0 | - | - | - | - | 14 | to 2026-11-13 00:00 (data sha1 aa967e6d7c4b) |
| GBPUSD (GBPUSDm) | 14 | 0 | - | - | - | - | 14 | to 2026-11-13 00:00 (data sha1 0cac8885f6a9) |
| USDJPY (USDJPYm) | 14 | 0 | - | - | - | - | 14 | to 2026-11-13 00:00 (data sha1 e5a9ddf4f93e) |
| Nasdaq (USTECm) | 14 | 0 | - | - | - | - | 14 | to 2026-11-13 00:00 (data sha1 f89351fd7af0) |

## Headline

| Symbol | Selectable | Rule 1 | Rules 1-2 | Rules 1-3 | Rules 1-4 | Rules 1-5 | Rules 1-6 | Qualifiers (every status) | Ranked | Duplicates | Champions | Would-be finalists | VST information champion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | 466 | 245 | 226 | 46 | 31 | 8 | 8 | 8 | 8 | 21 | 5 | 3 | none |
| BTC (BTCUSDm) | 466 | 198 | 185 | 62 | 56 | 6 | 6 | 8 | 6 | 19 | 2 | 2 | none |

The rule columns count the selectable rows that pass rules 1 to k; 'Qualifiers' counts every gold or BTC row that passes all six, whatever its status.

## Gold (XAUUSDm): the would-be champions and finalists

| # | Rank | Row | Status | Family | Group | d net | d x1.5 | d trades | dv trades | d P/DD | d +Q | v net | dv net ex5 | dv R ex5 | dv x2.0 | dv P/DD | R / trade | R / year | Role or note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | selectable | ST | ST | $161 | $157 | 35 | 73 | 1.58 | 58% | $1,461 | $488 | 16.8 | $1,608 | 5.5902 | 0.436 | 5.42 | finalist |
| 2 | 2 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | selectable | SMB | SMB | $161 | $158 | 27 | 46 | 1.08 | 50% | $679 | $139 | 12.6 | $832 | 5.4093 | 0.492 | 3.86 | finalist |
| 3 | 3 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | selectable | AT | AT | $174 | $170 | 31 | 72 | 1.68 | 67% | $1,007 | $413 | 19.6 | $1,148 | 5.0800 | 0.411 | 5.05 | finalist |
| 4 | 4 | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | selectable | PS | PS | $109 | $103 | 37 | 59 | 1.05 | 58% | $1,108 | $450 | 14.6 | $1,205 | 4.6447 | 0.418 | 4.20 | champion |
| 5 | 5 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | selectable | PPST | PPST | $344 | $339 | 45 | 90 | 1.88 | 75% | $1,302 | $416 | 25.1 | $1,580 | 3.8900 | 0.446 | 6.84 | champion |

Families with no champion (their answer is "none"): RMI, PMAX, COMBO. VST has no selectable row (7.2: its rows are VST information).

The VST information champion: none (no VST information row qualifies and is examinable on every required window).

Gold (XAUUSDm) by family:

| Family | Rows | Selectable | VST information | Qualifiers | Selectable qualifiers | Ranked | VST ranked | Duplicates | Would-be champion | Its dv P/DD |
|---|---|---|---|---|---|---|---|---|---|---|
| ST | 76 | 68 | 0 | 1 | 1 | 1 | 0 | 6 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | 5.5902 |
| PPST | 73 | 62 | 0 | 2 | 2 | 2 | 0 | 3 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 3.8900 |
| RMI | 69 | 66 | 0 | 0 | 0 | 0 | 0 | 0 | none | - |
| PS | 82 | 58 | 0 | 1 | 1 | 1 | 0 | 8 | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | 4.6447 |
| PMAX | 76 | 62 | 0 | 0 | 0 | 0 | 0 | 0 | none | - |
| SMB | 71 | 54 | 0 | 1 | 1 | 1 | 0 | 0 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | 5.4093 |
| VST | 90 | 0 | 80 | 0 | 0 | 0 | 0 | 2 | none | - |
| AT | 76 | 70 | 0 | 3 | 3 | 3 | 0 | 2 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | 5.0800 |
| COMBO | 59 | 26 | 2 | 0 | 0 | 0 | 0 | 0 | none | - |

## Gold (XAUUSDm): every qualifier (8)

First the ranked selectable qualifiers by rank, then the ranked VST information qualifiers by VST rank (rank column: their VST rank), then the qualifiers that are not ranked, in the same order.

| Rank | Row | Status | Family | Group | d net | d x1.5 | d trades | dv trades | d P/DD | d +Q | v net | dv net ex5 | dv R ex5 | dv x2.0 | dv P/DD | R / trade | R / year | Role or note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | selectable | ST | ST | $161 | $157 | 35 | 73 | 1.58 | 58% | $1,461 | $488 | 16.8 | $1,608 | 5.5902 | 0.436 | 5.42 | finalist |
| 2 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | selectable | SMB | SMB | $161 | $158 | 27 | 46 | 1.08 | 50% | $679 | $139 | 12.6 | $832 | 5.4093 | 0.492 | 3.86 | finalist |
| 3 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | selectable | AT | AT | $174 | $170 | 31 | 72 | 1.68 | 67% | $1,007 | $413 | 19.6 | $1,148 | 5.0800 | 0.411 | 5.05 | finalist |
| 4 | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | selectable | PS | PS | $109 | $103 | 37 | 59 | 1.05 | 58% | $1,108 | $450 | 14.6 | $1,205 | 4.6447 | 0.418 | 4.20 | champion |
| 5 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | selectable | PPST | PPST | $344 | $339 | 45 | 90 | 1.88 | 75% | $1,302 | $416 | 25.1 | $1,580 | 3.8900 | 0.446 | 6.84 | champion |
| 6 | `XAUUSDm\|4H\|AT\|AT\|LS\|E200\|XT3\|S2` | selectable | AT | AT | $244 | $235 | 66 | 127 | 1.16 | 58% | $1,389 | $431 | 16.8 | $1,607 | 3.3654 | 0.251 | 5.44 |  |
| 7 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT2\|S2` | selectable | PPST | PPST | $297 | $229 | 45 | 90 | 2.37 | 67% | $875 | $323 | 17.1 | $1,055 | 3.3644 | 0.307 | 4.71 |  |
| 8 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT3\|S2` | selectable | AT | AT | $168 | $164 | 31 | 72 | 1.44 | 58% | $1,009 | $71 | 13.1 | $1,165 | 3.0524 | 0.391 | 4.80 |  |

## BTC (BTCUSDm): the would-be champions and finalists

| # | Rank | Row | Status | Family | Group | d net | d x1.5 | d trades | dv trades | d P/DD | d +Q | v net | dv net ex5 | dv R ex5 | dv x2.0 | dv P/DD | R / trade | R / year | Role or note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | selectable | PMAX | PMAX | $273 | $237 | 73 | 143 | 2.30 | 67% | $430 | $345 | 28.8 | $535 | 4.0643 | 0.271 | 6.61 | finalist |
| 2 | 2 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | selectable | PPST | PPST | $345 | $325 | 55 | 113 | 2.29 | 50% | $393 | $247 | 13.4 | $697 | 3.8784 | 0.252 | 4.85 | finalist |

Families with no champion (their answer is "none"): ST, RMI, PS, SMB, AT, COMBO. VST has no selectable row (7.2: its rows are VST information).

The VST information champion: none (no VST information row qualifies and is examinable on every required window).

BTC (BTCUSDm) by family:

| Family | Rows | Selectable | VST information | Qualifiers | Selectable qualifiers | Ranked | VST ranked | Duplicates | Would-be champion | Its dv P/DD |
|---|---|---|---|---|---|---|---|---|---|---|
| ST | 76 | 68 | 0 | 0 | 0 | 0 | 0 | 6 | none | - |
| PPST | 73 | 62 | 0 | 2 | 2 | 2 | 0 | 3 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 3.8784 |
| RMI | 71 | 64 | 0 | 0 | 0 | 0 | 0 | 0 | none | - |
| PS | 82 | 60 | 0 | 0 | 0 | 0 | 0 | 6 | none | - |
| PMAX | 76 | 62 | 0 | 5 | 4 | 4 | 0 | 0 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | 4.0643 |
| SMB | 71 | 54 | 0 | 0 | 0 | 0 | 0 | 0 | none | - |
| VST | 92 | 0 | 80 | 0 | 0 | 0 | 0 | 2 | none | - |
| AT | 78 | 70 | 0 | 0 | 0 | 0 | 0 | 2 | none | - |
| COMBO | 59 | 26 | 2 | 1 | 0 | 0 | 0 | 0 | none | - |

## BTC (BTCUSDm): every qualifier (8)

First the ranked selectable qualifiers by rank, then the ranked VST information qualifiers by VST rank (rank column: their VST rank), then the qualifiers that are not ranked, in the same order.

| Rank | Row | Status | Family | Group | d net | d x1.5 | d trades | dv trades | d P/DD | d +Q | v net | dv net ex5 | dv R ex5 | dv x2.0 | dv P/DD | R / trade | R / year | Role or note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | selectable | PMAX | PMAX | $273 | $237 | 73 | 143 | 2.30 | 67% | $430 | $345 | 28.8 | $535 | 4.0643 | 0.271 | 6.61 | finalist |
| 2 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | selectable | PPST | PPST | $345 | $325 | 55 | 113 | 2.29 | 50% | $393 | $247 | 13.4 | $697 | 3.8784 | 0.252 | 4.85 | finalist |
| 3 | `BTCUSDm\|4H\|PMAX\|PMAX\|LO\|F0\|XT2\|S2` | selectable | PMAX | PMAX | $131 | $125 | 36 | 71 | 1.39 | 67% | $283 | $123 | 16.8 | $395 | 3.2970 | 0.377 | 4.57 |  |
| 4 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|XT2\|S2` | selectable | PMAX | PMAX | $227 | $220 | 43 | 81 | 2.86 | 75% | $226 | $145 | 11.6 | $335 | 2.5468 | 0.267 | 3.68 |  |
| 5 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|XT3\|S2` | selectable | PMAX | PMAX | $352 | $345 | 43 | 81 | 2.81 | 67% | $110 | $47 | 6.3 | $386 | 2.1818 | 0.263 | 3.63 |  |
| 6 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT2\|S2` | selectable | PPST | PPST | $185 | $166 | 55 | 113 | 1.38 | 67% | $230 | $74 | 2.6 | $377 | 2.1659 | 0.111 | 2.14 |  |
| - | `BTCUSDm\|4H\|COMBO\|PMAX\|LS\|F0\|XM2\|S2` | not eligible | COMBO | PMAX | $332 | $309 | 73 | 143 | 2.82 | 67% | $484 | $154 | 12.9 | $730 | 3.6861 | 0.438 | 10.68 | not eligible: scored and reported, never selected |
| - | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|E200-1D\|X0\|S2` | not examinable | PMAX | PMAX | $420 | $412 | 35 | 72 | 2.85 | 75% | $582 | $3 | 3.1 | $975 | 3.1967 | 1.067 | 13.10 | not examinable on a required window (DATA.md): never selected |

## Duplicates (the duplicate rule, DEVIATIONS.md)

| Row | Duplicate of | Status | Qualifies |
|---|---|---|---|
| `XAUUSDm\|1H\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `XAUUSDm\|1H\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|1H\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `XAUUSDm\|1H\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|4H\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|4H\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `XAUUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|1D\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `XAUUSDm\|1D\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|1D\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `XAUUSDm\|1D\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|4H\|PPST\|PP-TIE-L\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PPST\|PP-TIE-R\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PPST\|PP-TIE-B\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PS\|SNP-AA\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|4H\|PS\|SNP-AA\|LO\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LO\|F0\|X0\|S2` | selectable | no |
| `XAUUSDm\|1D\|PS\|SNP-AA\|LS\|F0\|X0\|S2` | `XAUUSDm\|1D\|PS\|SNP\|LS\|F0\|X0\|S2` | not examinable | no |
| `XAUUSDm\|1D\|PS\|SNP-AA\|LO\|F0\|X0\|S2` | `XAUUSDm\|1D\|PS\|SNP\|LO\|F0\|X0\|S2` | not examinable | no |
| `XAUUSDm\|4H\|PS\|SNP-2020\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PS\|SNP-2020\|LO\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LO\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PS\|SNP-NY\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|PS\|SNP-NY\|LO\|F0\|X0\|S2` | `XAUUSDm\|4H\|PS\|SNP\|LO\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|1D\|VST\|VS-G\|LS\|F0\|X0\|S2` | `XAUUSDm\|1D\|VST\|VS-T\|LS\|F0\|X0\|S2` | VST information | no |
| `XAUUSDm\|1D\|VST\|VS-G\|LO\|F0\|X0\|S2` | `XAUUSDm\|1D\|VST\|VS-T\|LO\|F0\|X0\|S2` | VST information | no |
| `XAUUSDm\|4H\|AT\|AT-ALT\|LS\|F0\|X0\|S2` | `XAUUSDm\|4H\|AT\|AT\|LS\|F0\|X0\|S2` | not eligible | no |
| `XAUUSDm\|4H\|AT\|AT-ALT\|LO\|F0\|X0\|S2` | `XAUUSDm\|4H\|AT\|AT\|LO\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|1H\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `BTCUSDm\|1H\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|1H\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `BTCUSDm\|1H\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|4H\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|4H\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `BTCUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|1D\|ST\|ST-PINE\|LS\|F0\|X0\|S2` | `BTCUSDm\|1D\|ST\|ST\|LS\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|1D\|ST\|ST-PINE\|LO\|F0\|X0\|S2` | `BTCUSDm\|1D\|ST\|ST\|LO\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|4H\|PPST\|PP-TIE-L\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|4H\|PPST\|PP-TIE-R\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|4H\|PPST\|PP-TIE-B\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|4H\|PS\|SNP-AA\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|4H\|PS\|SNP-AA\|LO\|F0\|X0\|S2` | `BTCUSDm\|4H\|PS\|SNP\|LO\|F0\|X0\|S2` | selectable | no |
| `BTCUSDm\|1D\|PS\|SNP-AA\|LS\|F0\|X0\|S2` | `BTCUSDm\|1D\|PS\|SNP\|LS\|F0\|X0\|S2` | not examinable | no |
| `BTCUSDm\|1D\|PS\|SNP-AA\|LO\|F0\|X0\|S2` | `BTCUSDm\|1D\|PS\|SNP\|LO\|F0\|X0\|S2` | not examinable | no |
| `BTCUSDm\|4H\|PS\|SNP-2020\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|4H\|PS\|SNP-2020\|LO\|F0\|X0\|S2` | `BTCUSDm\|4H\|PS\|SNP\|LO\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|1D\|VST\|VS-G\|LS\|F0\|X0\|S2` | `BTCUSDm\|1D\|VST\|VS-T\|LS\|F0\|X0\|S2` | VST information | no |
| `BTCUSDm\|1D\|VST\|VS-G\|LO\|F0\|X0\|S2` | `BTCUSDm\|1D\|VST\|VS-T\|LO\|F0\|X0\|S2` | VST information | no |
| `BTCUSDm\|4H\|AT\|AT-ALT\|LS\|F0\|X0\|S2` | `BTCUSDm\|4H\|AT\|AT\|LS\|F0\|X0\|S2` | not eligible | no |
| `BTCUSDm\|4H\|AT\|AT-ALT\|LO\|F0\|X0\|S2` | `BTCUSDm\|4H\|AT\|AT\|LO\|F0\|X0\|S2` | not eligible | no |

Each is scored and reported, not ranked, and counted once by multiple testing (`mt_once` False in `qualification.csv`).

## Buy-and-hold of 0.01 lot, for reference (7.7)

| Symbol | Window | Net x1.0 | Net x1.5 | Net x2.0 | Max DD | P/DD |
|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | d | $153 | $153 | $152 | $455 | 0.34 |
| Gold (XAUUSDm) | v | $1,815 | $1,814 | $1,813 | $1,741 | 1.04 |
| Gold (XAUUSDm) | dv | $1,971 | $1,970 | $1,970 | $1,741 | 1.13 |
| BTC (BTCUSDm) | d | $132 | $132 | $132 | $535 | 0.25 |
| BTC (BTCUSDm) | v | $291 | $291 | $291 | $685 | 0.42 |
| BTC (BTCUSDm) | dv | $424 | $423 | $423 | $685 | 0.62 |

## Files

`qualification.csv` (every gold and BTC row: its statuses, duplicate, the numbers the rules read, q1-q6, ranks and roles), `champions.csv`, `FINALISTS.draft.md`, `rederivation/` (the re-derivation's inputs, 7.5 item 1), and run's `grid.csv`, `results_run.csv` (`_x15` = x1.5, `_x2` = x2.0), `trades_<window>.csv.gz`, `quarters_run.csv`, `weekly_run.csv.gz`, `buy_and_hold.csv`, `run_info.csv`.
