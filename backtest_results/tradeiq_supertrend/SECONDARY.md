# TradeIQ video 3 (the Supertrend family): the secondary checks

Written by `tradeiq3_secondary` on 29 Nov 2026 14:04 UTC from the CSVs in this folder (PREREG 7.9, 7.10, 7.12, 9.1). Information-weighted checks never turn a pass into a fail or the reverse (3.1).

## Multiple testing (7.9)

On the weekly P/L of the `dv` runs at x1.0; studentised stationary bootstrap, a mean block of 8 weeks, 5,000 resamples, seed 20261128. Duplicates (DEVIATIONS 5) are counted once.

| Symbol | Universe | Benchmark | Rows | Duplicates | N | Weeks | SPA p | Reality Check p | SPA's best row |
|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | every row run on the symbol | flat | 672 | 21 | 651 | 307 | 0.2776 | 0.0898 | `XAUUSDm\|4H\|AT\|AT\|LS\|E200\|XT2\|S2` |
| Gold (XAUUSDm) | every row run on the symbol | the matched Supertrend row (information) | 672 | 21 | 645 | 307 | 0.2618 | 0.0678 | `XAUUSDm\|1H\|ST\|ST\|LS\|F2-4H\|X0\|S2` |
| Gold (XAUUSDm) | the selectable rows (information) | flat | 672 | 21 | 458 | 307 | 0.2362 | 0.0846 | `XAUUSDm\|4H\|AT\|AT\|LS\|E200\|XT2\|S2` |
| Gold (XAUUSDm) | the selectable rows (information) | the matched Supertrend row (information) | 672 | 21 | 452 | 307 | 0.2330 | 0.0648 | `XAUUSDm\|1H\|ST\|ST\|LS\|F2-4H\|X0\|S2` |
| BTC (BTCUSDm) | every row run on the symbol | flat | 678 | 19 | 659 | 307 | 0.3810 | 0.5880 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` |
| BTC (BTCUSDm) | every row run on the symbol | the matched Supertrend row (information) | 678 | 19 | 653 | 307 | 0.1646 | 0.3662 | `BTCUSDm\|1H\|SMB\|SMB\|LO\|STH\|X0\|S2` |
| BTC (BTCUSDm) | the selectable rows (information) | flat | 678 | 19 | 458 | 307 | 0.3242 | 0.7712 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` |
| BTC (BTCUSDm) | the selectable rows (information) | the matched Supertrend row (information) | 678 | 19 | 452 | 307 | 0.1404 | 0.3186 | `BTCUSDm\|1H\|SMB\|SMB\|LO\|STH\|X0\|S2` |

| Symbol | Row | Role | N | Weeks | Raw weekly Sharpe | Var of the trials | E[max] | DSR | E[max], null variance | DSR, null variance |
|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | `XAUUSDm\|4H\|ST\|ST\|LS\|E200\|XT3\|S2` | the highest dv weekly Sharpe | 651 | 307 | 0.1919 | 0.002436 | 0.1545 | 0.7783 | 0.1790 | 0.6043 |
| Gold (XAUUSDm) | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist 1 | 651 | 307 | 0.1760 | 0.002436 | 0.1545 | 0.6849 | 0.1790 | 0.4735 |
| Gold (XAUUSDm) | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist 2 | 651 | 307 | 0.1484 | 0.002436 | 0.1545 | 0.4489 | 0.1790 | 0.2609 |
| Gold (XAUUSDm) | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist 3 | 651 | 307 | 0.1411 | 0.002436 | 0.1545 | 0.4061 | 0.1790 | 0.2514 |
| BTC (BTCUSDm) | `BTCUSDm\|4H\|COMBO\|PMAX\|LS\|F0\|XM2\|S2` | the highest dv weekly Sharpe | 659 | 307 | 0.1216 | 0.002411 | 0.1539 | 0.2571 | 0.1792 | 0.1225 |
| BTC (BTCUSDm) | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist 1 | 659 | 307 | 0.1131 | 0.002411 | 0.1539 | 0.2311 | 0.1792 | 0.1170 |
| BTC (BTCUSDm) | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist 2 | 659 | 307 | 0.1130 | 0.002411 | 0.1539 | 0.2167 | 0.1792 | 0.1025 |

## The cumulative count (7.9): a lower bound

| Study | Symbol | Count | Unit | Source | Status |
|---|---|---|---|---|---|
| study 1 (TradeIQ video 1, RSI) | XAUUSDm | 336 | rows | tradeiq_rsi/multiple_testing.csv | read |
| study 1 (TradeIQ video 1, RSI) | BTCUSDm | 414 | rows | tradeiq_rsi/multiple_testing.csv | read |
| study 2 (TradeIQ video 2, 2027) | XAUUSDm | 775 | rows | tradeiq_2027/multiple_testing.csv | read |
| study 2 (TradeIQ video 2, 2027) | BTCUSDm | 762 | rows | tradeiq_2027/multiple_testing.csv | read |
| study 3 (entry filters, round 1) | XAUUSDm | 186 | variants | bot_filters/multiple_testing.csv | read |
| study 3 (entry filters, round 1) | BTCUSDm | 125 | variants | bot_filters/multiple_testing.csv | read |
| the ladder study | XAUUSDm | 1,493 | designs | ladder/SEARCH_<symbol>.md | read |
| the ladder study | BTCUSDm | 1,168 | designs | ladder/SEARCH_<symbol>.md | read |
| FINAL10 | XAUUSDm | 87 | designs | final10/selection.json | read |
| FINAL10 | BTCUSDm | 78 | designs | final10/selection.json | read |
| round 2 (entry filters, round 2) | XAUUSDm | 167 | variants | bot_filters_trend/dev_*.csv | read |
| round 2 (entry filters, round 2) | BTCUSDm | 72 | variants | bot_filters_trend/dev_*.csv | read |
| study 4 (this study) | XAUUSDm | 651 | rows counted once | tradeiq_supertrend/grid.csv, qualification.csv | read |
| study 4 (this study) | BTCUSDm | 659 | rows counted once | tradeiq_supertrend/grid.csv, qualification.csv | read |
| total (a lower bound) | XAUUSDm | 3,695 | rows, variants and designs | nan | read |
| total (a lower bound) | BTCUSDm | 3,278 | rows, variants and designs | nan | read |
| total (a lower bound) | both | 6,973 | rows, variants and designs | nan | read |
| backtest_results/improve/ | both | - | nan | improve/ | exists |
| backtest_results/balke/ | both | - | nan | balke/ | exists |
| backtest_results/optimise/ | both | - | nan | optimise/ | exists |
| backtest_results/sweeps/ | both | - | nan | sweeps/ | exists |
| backtest_results/levers/ | both | - | nan | levers/ | exists |
| backtest_results/robustness/ | both | - | nan | robustness/ | exists |
| backtest_results/candidates/ | both | - | nan | candidates/ | exists |

The deflated Sharpe of this study's best row at the cumulative N, with the null variance (information):

| Symbol | Best row | N | Weeks | E[max], null variance | DSR, null variance |
|---|---|---|---|---|---|
| Gold (XAUUSDm) | `XAUUSDm\|4H\|ST\|ST\|LS\|E200\|XT3\|S2` | 3,695 | 307 | 0.2064 | 0.3830 |
| BTC (BTCUSDm) | `BTCUSDm\|4H\|COMBO\|PMAX\|LS\|F0\|XM2\|S2` | 3,278 | 307 | 0.2046 | 0.0469 |

## The comparisons (7.12, 9.1): the words per symbol

A win is strictly more net at x1.0, and separately a strictly higher P/DD, in `d` and in `v`; the words are study 1's DEVIATIONS 30 rule. `comparisons_words.csv` has them per timeframe and per script too, and `dv` (and, after both freezes, `e1` and gold's `e2`) as information.

| Kind | Token | Against | Symbol | Pairs | d net | d P/DD | v net | v P/DD | Words |
|---|---|---|---|---|---|---|---|---|---|
| a filter against no filter | E200 | F0 | Gold (XAUUSDm) | 90 | 28/90 | 35/90 | 56/90 | 61/90 | **mixed** |
| the EMA against the SMA (C1) | E200 | F1 | Gold (XAUUSDm) | 48 | 17/48 | 17/48 | 15/48 | 14/47 | **does not help** |
| a filter against no filter | F1 | F0 | Gold (XAUUSDm) | 48 | 18/48 | 18/48 | 34/48 | 34/47 | **mixed** |
| a filter against no filter | F2-4H | F0 | Gold (XAUUSDm) | 16 | 7/16 | 6/16 | 16/16 | 16/16 | **mixed** |
| a filter against no filter | ADX20 | F0 | Gold (XAUUSDm) | 60 | 40/60 | 40/60 | 5/60 | 5/60 | **mixed** |
| a filter against no filter | D50 | F0 | Gold (XAUUSDm) | 56 | 16/56 | 15/56 | 35/56 | 37/56 | **mixed** |
| a filter against no filter | STH | F0 | Gold (XAUUSDm) | 32 | 12/32 | 10/32 | 19/32 | 23/32 | **mixed** |
| long only against both sides (C8) | LO | LS | Gold (XAUUSDm) | 330 | 211/330 | 233/330 | 185/330 | 207/327 | **helps** |
| a filter against no filter | F2-1D | F0 | Gold (XAUUSDm) | 22 | 4/22 | 4/22 | 13/22 | 16/22 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | F0 | Gold (XAUUSDm) | 16 | 4/16 | 2/16 | 9/16 | 11/16 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | E200 | Gold (XAUUSDm) | 16 | 3/16 | 1/16 | 3/16 | 5/16 | **does not help** |
| the two-trend-line test (claim 66, C3) | STH | ADX20 | Gold (XAUUSDm) | 16 | 2/16 | 2/16 | 14/16 | 15/16 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | D50 | Gold (XAUUSDm) | 16 | 3/16 | 2/16 | 2/16 | 5/16 | **does not help** |
| a filter against no filter | E200-4H | F0 | Gold (XAUUSDm) | 6 | 2/6 | 1/6 | 5/6 | 6/6 | **mixed** |
| the EMA against the SMA (C1) | E200-4H | F2-4H | Gold (XAUUSDm) | 6 | 3/6 | 3/6 | 0/6 | 0/6 | **does not help** |
| a filter against no filter | E200-1D | F0 | Gold (XAUUSDm) | 12 | 1/12 | 1/12 | 10/12 | 11/12 | **mixed** |
| the EMA against the SMA (C1) | E200-1D | F2-1D | Gold (XAUUSDm) | 12 | 8/12 | 8/12 | 7/12 | 6/12 | **mixed** |
| the exits against X0 (C6) | XT2 | X0 | Gold (XAUUSDm) | 32 | 18/32 | 25/32 | 2/32 | 22/32 | **mixed** |
| the exits against X0 (C6) | XT3 | X0 | Gold (XAUUSDm) | 32 | 21/32 | 23/32 | 7/32 | 20/32 | **mixed** |
| the exits against X0 (C6) | XBE | X0 | Gold (XAUUSDm) | 32 | 15/32 | 11/32 | 8/32 | 11/32 | **does not help** |
| the exits against X0 (C6) | XTL | X0 | Gold (XAUUSDm) | 16 | 5/16 | 5/16 | 5/16 | 9/16 | **mixed** |
| each script against Supertrend | PPST | ST | Gold (XAUUSDm) | 73 | 60/73 | 59/73 | 32/73 | 22/73 | **mixed** |
| each script against Supertrend | RMI | ST | Gold (XAUUSDm) | 56 | 32/56 | 31/56 | 6/56 | 7/55 | **mixed** |
| the controls against their script's main rule | RMI-R | RMI | Gold (XAUUSDm) | 6 | 4/6 | 4/6 | 2/6 | 2/6 | **mixed** |
| a filter against no filter | O50 | F0 | Gold (XAUUSDm) | 6 | 2/6 | 2/6 | 0/6 | 0/6 | **does not help** |
| a filter against no filter | ADX20GE | F0 | Gold (XAUUSDm) | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** |
| each script against Supertrend | PS | ST | Gold (XAUUSDm) | 76 | 64/76 | 62/76 | 14/76 | 17/75 | **mixed** |
| the script's own plan against its F0 x X0 x S2 row (C6) | SNP-M | F0 X0 S2 | Gold (XAUUSDm) | 6 | 1/6 | 1/6 | 4/6 | 4/6 | **mixed** |
| the controls against their script's main rule | SNP-X | SNP | Gold (XAUUSDm) | 6 | 4/6 | 4/6 | 5/6 | 5/6 | **helps** |
| each script against Supertrend | PMAX | ST | Gold (XAUUSDm) | 62 | 51/62 | 49/62 | 32/62 | 24/62 | **mixed** |
| a filter against no filter | D50B | F0 | Gold (XAUUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| a filter against no filter | D50C | F0 | Gold (XAUUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| each script against Supertrend | SMB | ST | Gold (XAUUSDm) | 50 | 33/50 | 31/50 | 33/50 | 16/50 | **mixed** |
| the script's own plan against its F0 x X0 x S2 row (C6) | SMB-X1 | F0 X0 S2 | Gold (XAUUSDm) | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** |
| the controls against their script's main rule | SMB-CH | SMB | Gold (XAUUSDm) | 6 | 4/6 | 4/6 | 4/6 | 4/6 | **helps** |
| a filter against no filter | VOL | F0 | Gold (XAUUSDm) | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** |
| volume on breakouts (C5) | VOL | F0 | Gold (XAUUSDm) | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** |
| each script against Supertrend | VST | ST | Gold (XAUUSDm) | 88 | 40/88 | 35/88 | 29/88 | 25/87 | **does not help** |
| the controls against their script's main rule | VS-H | VS-T | Gold (XAUUSDm) | 6 | 4/6 | 3/6 | 3/6 | 3/6 | **mixed** |
| each script against Supertrend | AT | ST | Gold (XAUUSDm) | 70 | 57/70 | 55/70 | 22/70 | 26/70 | **mixed** |
| the controls against their script's main rule | AT-R | AT | Gold (XAUUSDm) | 6 | 2/6 | 2/6 | 4/6 | 4/6 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PPST | F0 | Gold (XAUUSDm) | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PPST | E200 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PPST | ADX20 | Gold (XAUUSDm) | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PPST | D50 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PPST | F0 | Gold (XAUUSDm) | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PPST | K | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | F0 | Gold (XAUUSDm) | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | E200 | Gold (XAUUSDm) | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | ADX20 | Gold (XAUUSDm) | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | D50 | Gold (XAUUSDm) | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PMAX | F0 | Gold (XAUUSDm) | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PMAX | K | Gold (XAUUSDm) | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-ST | F0 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-ST | E200 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-ST | ADX20 | Gold (XAUUSDm) | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-ST | D50 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-ST | F0 | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-ST | K | Gold (XAUUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | F0 | Gold (XAUUSDm) | 16 | 9/16 | 9/16 | 3/16 | 7/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | K | Gold (XAUUSDm) | 16 | 13/16 | 11/16 | 6/16 | 8/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | E200 | Gold (XAUUSDm) | 16 | 11/16 | 9/16 | 2/16 | 5/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | XAT | X0 | Gold (XAUUSDm) | 4 | 0/4 | 1/4 | 0/4 | 4/4 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | FS | F0 | Gold (XAUUSDm) | 12 | 4/12 | 4/12 | 5/12 | 5/12 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | FR | F0 | Gold (XAUUSDm) | 12 | 2/12 | 1/12 | 4/12 | 6/12 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | XM2 | X0 | Gold (XAUUSDm) | 7 | 4/7 | 6/7 | 0/7 | 1/7 | **mixed** |
| a filter against no filter | E200 | F0 | BTC (BTCUSDm) | 90 | 57/90 | 55/90 | 61/90 | 64/90 | **helps** |
| the EMA against the SMA (C1) | E200 | F1 | BTC (BTCUSDm) | 48 | 23/48 | 21/48 | 26/48 | 26/48 | **mixed** |
| a filter against no filter | F1 | F0 | BTC (BTCUSDm) | 48 | 31/48 | 30/48 | 24/48 | 23/48 | **mixed** |
| a filter against no filter | F2-4H | F0 | BTC (BTCUSDm) | 16 | 14/16 | 13/16 | 14/16 | 14/16 | **helps** |
| a filter against no filter | ADX20 | F0 | BTC (BTCUSDm) | 60 | 29/60 | 28/60 | 24/60 | 23/60 | **does not help** |
| a filter against no filter | D50 | F0 | BTC (BTCUSDm) | 56 | 36/56 | 37/56 | 24/56 | 28/56 | **mixed** |
| a filter against no filter | STH | F0 | BTC (BTCUSDm) | 32 | 22/32 | 21/32 | 22/32 | 23/32 | **helps** |
| long only against both sides (C8) | LO | LS | BTC (BTCUSDm) | 333 | 121/333 | 123/333 | 179/333 | 189/333 | **mixed** |
| a filter against no filter | F2-1D | F0 | BTC (BTCUSDm) | 22 | 7/22 | 5/22 | 14/22 | 15/22 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | F0 | BTC (BTCUSDm) | 16 | 8/16 | 7/16 | 9/16 | 11/16 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | E200 | BTC (BTCUSDm) | 16 | 5/16 | 5/16 | 8/16 | 9/16 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | ADX20 | BTC (BTCUSDm) | 16 | 10/16 | 10/16 | 6/16 | 9/16 | **mixed** |
| the two-trend-line test (claim 66, C3) | STH | D50 | BTC (BTCUSDm) | 16 | 2/16 | 2/16 | 8/16 | 10/16 | **mixed** |
| a filter against no filter | E200-4H | F0 | BTC (BTCUSDm) | 6 | 6/6 | 6/6 | 6/6 | 5/6 | **helps** |
| the EMA against the SMA (C1) | E200-4H | F2-4H | BTC (BTCUSDm) | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** |
| a filter against no filter | E200-1D | F0 | BTC (BTCUSDm) | 12 | 9/12 | 11/12 | 10/12 | 9/12 | **helps** |
| the EMA against the SMA (C1) | E200-1D | F2-1D | BTC (BTCUSDm) | 12 | 10/12 | 10/12 | 9/12 | 9/12 | **the EMA does better than the SMA** |
| the exits against X0 (C6) | XT2 | X0 | BTC (BTCUSDm) | 32 | 2/32 | 3/32 | 16/32 | 21/32 | **mixed** |
| the exits against X0 (C6) | XT3 | X0 | BTC (BTCUSDm) | 32 | 6/32 | 4/32 | 7/32 | 10/32 | **does not help** |
| the exits against X0 (C6) | XBE | X0 | BTC (BTCUSDm) | 32 | 11/32 | 10/32 | 22/32 | 23/32 | **mixed** |
| the exits against X0 (C6) | XTL | X0 | BTC (BTCUSDm) | 16 | 6/16 | 7/16 | 7/16 | 9/16 | **mixed** |
| each script against Supertrend | PPST | ST | BTC (BTCUSDm) | 73 | 41/73 | 42/73 | 26/73 | 27/73 | **mixed** |
| each script against Supertrend | RMI | ST | BTC (BTCUSDm) | 58 | 32/58 | 32/58 | 31/58 | 32/58 | **helps** |
| the controls against their script's main rule | RMI-R | RMI | BTC (BTCUSDm) | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** |
| a filter against no filter | O50 | F0 | BTC (BTCUSDm) | 6 | 0/6 | 0/6 | 2/6 | 2/6 | **does not help** |
| a filter against no filter | ADX20GE | F0 | BTC (BTCUSDm) | 2 | 0/2 | 1/2 | 1/2 | 1/2 | **does not help** |
| each script against Supertrend | PS | ST | BTC (BTCUSDm) | 76 | 17/76 | 19/76 | 44/76 | 43/76 | **mixed** |
| the script's own plan against its F0 x X0 x S2 row (C6) | SNP-M | F0 X0 S2 | BTC (BTCUSDm) | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** |
| the controls against their script's main rule | SNP-X | SNP | BTC (BTCUSDm) | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** |
| each script against Supertrend | PMAX | ST | BTC (BTCUSDm) | 62 | 48/62 | 47/62 | 34/62 | 36/62 | **helps** |
| a filter against no filter | D50B | F0 | BTC (BTCUSDm) | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** |
| a filter against no filter | D50C | F0 | BTC (BTCUSDm) | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** |
| each script against Supertrend | SMB | ST | BTC (BTCUSDm) | 50 | 36/50 | 36/50 | 27/50 | 26/50 | **helps** |
| the script's own plan against its F0 x X0 x S2 row (C6) | SMB-X1 | F0 X0 S2 | BTC (BTCUSDm) | 6 | 0/6 | 0/6 | 3/6 | 3/6 | **does not help** |
| the controls against their script's main rule | SMB-CH | SMB | BTC (BTCUSDm) | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** |
| a filter against no filter | VOL | F0 | BTC (BTCUSDm) | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** |
| volume on breakouts (C5) | VOL | F0 | BTC (BTCUSDm) | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** |
| each script against Supertrend | VST | ST | BTC (BTCUSDm) | 90 | 48/90 | 43/90 | 38/90 | 37/90 | **mixed** |
| the controls against their script's main rule | VS-H | VS-T | BTC (BTCUSDm) | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** |
| each script against Supertrend | AT | ST | BTC (BTCUSDm) | 72 | 19/72 | 20/72 | 44/72 | 42/72 | **mixed** |
| the controls against their script's main rule | AT-R | AT | BTC (BTCUSDm) | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PPST | F0 | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PPST | E200 | BTC (BTCUSDm) | 2 | 1/2 | 1/2 | 1/2 | 0/2 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PPST | ADX20 | BTC (BTCUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PPST | D50 | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PPST | F0 | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PPST | K | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | F0 | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | E200 | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | ADX20 | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-PMAX | D50 | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PMAX | F0 | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | AG-PMAX | K | BTC (BTCUSDm) | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-ST | F0 | BTC (BTCUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-ST | E200 | BTC (BTCUSDm) | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** |
| the two-trend-line test (claim 66, C3) | AG-ST | ADX20 | BTC (BTCUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| the two-trend-line test (claim 66, C3) | AG-ST | D50 | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-ST | F0 | BTC (BTCUSDm) | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | AG-ST | K | BTC (BTCUSDm) | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | F0 | BTC (BTCUSDm) | 16 | 7/16 | 6/16 | 13/16 | 12/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | K | BTC (BTCUSDm) | 16 | 4/16 | 2/16 | 13/16 | 9/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | HF200 | E200 | BTC (BTCUSDm) | 16 | 5/16 | 4/16 | 10/16 | 6/16 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | XAT | X0 | BTC (BTCUSDm) | 4 | 2/4 | 3/4 | 1/4 | 2/4 | **mixed** |
| our combinations against the scripts alone (C3, C6, C7) | FS | F0 | BTC (BTCUSDm) | 12 | 3/12 | 4/12 | 6/12 | 6/12 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | FR | F0 | BTC (BTCUSDm) | 12 | 6/12 | 5/12 | 4/12 | 6/12 | **does not help** |
| our combinations against the scripts alone (C3, C6, C7) | XM2 | X0 | BTC (BTCUSDm) | 7 | 4/7 | 5/7 | 4/7 | 6/7 | **helps** |

## The placebo entries (7.10, information-weighted)

1,000 sets of one placebo trade per real trade; the statistic is total R14 at x1.0; p = (1 + the sets at or above the row's) / 1,001.

| Row | Role | Window | Real trades | Total R14 | p | Placebo median | Placebo 95th | Note |
|---|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | dv | 73 | 31.81 | 0.0390 | 8.53 | 29.84 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | e1 | 36 | 6.39 | 0.5814 | 8.46 | 26.45 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | e2 | 21 | -0.60 | 0.4356 | -1.54 | 8.84 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | e0 | - | - | - | - | - | not examinable (warm-up) |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | dv | 46 | 22.64 | 0.0300 | 4.11 | 19.46 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | e1 | 18 | 12.16 | 0.0959 | 2.81 | 14.78 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | e2 | 6 | 5.92 | 0.0799 | -0.80 | 6.89 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | e0 | 5 | -5.18 | 1.0000 | -0.63 | 4.25 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | dv | 72 | 29.63 | 0.0320 | 6.58 | 27.50 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | e1 | 36 | -2.72 | 0.8741 | 5.51 | 19.71 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | e2 | 20 | 4.79 | 0.1479 | -1.44 | 8.69 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | e0 | - | - | - | - | - | not examinable (warm-up) |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | dv | 59 | 24.64 | 0.0190 | 0.97 | 19.52 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | e1 | 31 | -1.68 | 0.7273 | 2.69 | 14.83 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | e2 | 15 | 5.77 | 0.1029 | -1.12 | 8.05 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | e0 | - | - | - | - | - | not examinable (warm-up) |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | dv | 90 | 40.14 | 0.0090 | 2.45 | 27.27 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | e1 | 43 | -4.36 | 0.6873 | 0.50 | 18.22 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | e2 | 28 | 8.69 | 0.0639 | -1.62 | 9.48 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | e0 | - | - | - | - | - | not examinable (warm-up) |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist | dv | 143 | 38.79 | 0.0300 | 2.17 | 33.94 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist | e1 | 53 | -10.52 | 0.8182 | -0.66 | 24.83 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist | e0 | 16 | 7.80 | 0.1059 | -0.72 | 10.76 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist | dv | 113 | 28.43 | 0.0539 | 0.15 | 29.15 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist | e1 | 41 | 7.76 | 0.2428 | -0.63 | 21.35 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist | e0 | 12 | 0.87 | 0.3816 | -0.67 | 9.98 |  |

## The transfer check (7.10, information-weighted)

Every champion unchanged on the six transfer markets over `tr`, in R. `tr` is out of sample only for this study's selection (7.10).

| Champion | Role | Examined | R > 0 at x1.0 and x2.0 | Verdict | Without flagged trades | Not examined | Note |
|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | 6 | 2 | **does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0)** | 2 markets |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | 6 | 2 | **does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0)** | 2 markets |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | 6 | 0 | **does not generalise (0 of 6 markets with R > 0 at x1.0 and x2.0)** | 0 markets |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | 6 | 2 | **does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0)** | 2 markets |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | 6 | 1 | **does not generalise (1 of 6 markets with R > 0 at x1.0 and x2.0)** | 1 markets |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist | 6 | 0 | **does not generalise (0 of 6 markets with R > 0 at x1.0 and x2.0)** | 0 markets |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist | 6 | 1 | **does not generalise (1 of 6 markets with R > 0 at x1.0 and x2.0)** | 1 markets |  |  |

Per champion and market at x1.0 (R at x2.0 beside it; the matched Supertrend row's R14 per year beside the champion's, 7.10):

| Champion | Market | From | Trades | R | R at x2.0 | R / year | R14 / year | Matched ST R14 / year | R without flagged | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 57 | 8.09 | 1.79 | 1.44 | 1.44 | 6.69 | 8.09 | not a clean test |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 35 | 2.48 | 0.82 | 0.44 | 0.44 | 6.69 | 2.48 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 63 | -2.46 | -15.21 | -0.44 | -0.44 | 6.69 | -2.46 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 66 | -4.47 | -8.36 | -0.80 | -0.80 | 5.57 | -4.47 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 83 | 19.28 | -0.06 | 3.43 | 3.43 | 5.57 | 19.28 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 111 | 4.67 | -4.32 | 0.83 | 0.83 | 5.57 | 4.67 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 83 | 19.28 | -0.06 | 3.43 | 3.43 | 5.57 | 19.28 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 70 | -18.31 | -21.40 | -3.26 | -3.26 | -3.60 | -18.31 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 23 | -5.52 | -6.03 | -0.98 | -0.98 | -3.60 | -5.52 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 64 | -23.84 | -25.61 | -4.24 | -4.24 | -3.60 | -23.84 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 66 | -21.52 | -25.22 | -3.83 | -3.83 | -3.08 | -21.52 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 101 | -21.21 | -28.65 | -3.78 | -3.78 | -3.08 | -21.21 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 106 | -23.01 | -32.87 | -4.10 | -4.10 | -3.08 | -23.01 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | 101 | -21.21 | -28.65 | -3.78 | -3.78 | -3.08 | -21.21 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 57 | -15.54 | -16.72 | -2.77 | -2.77 | -6.68 | -15.54 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 25 | -12.57 | -16.77 | -2.24 | -2.24 | -6.68 | -12.57 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 59 | -11.84 | -18.39 | -2.11 | -2.11 | -6.68 | -11.84 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 67 | 11.87 | 1.35 | 2.11 | 2.11 | -5.48 | 11.87 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 85 | -4.70 | -12.33 | -0.84 | -0.84 | -5.48 | -4.70 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 112 | -20.65 | -46.26 | -3.68 | -3.68 | -5.48 | -20.65 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 85 | -4.70 | -12.33 | -0.84 | -0.84 | -5.48 | -4.70 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | 69 | -12.33 | -16.52 | -2.29 | -2.29 | 3.34 | -12.33 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | 41 | 6.17 | 5.51 | 1.15 | 1.15 | 3.34 | 6.17 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | 72 | -3.21 | -11.56 | -0.60 | -0.60 | 3.34 | -3.21 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | 62 | -22.46 | -27.47 | -4.18 | -4.18 | 3.06 | -22.46 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | 80 | -11.42 | -19.18 | -2.13 | -2.13 | 3.06 | -11.42 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | 105 | -9.06 | -23.67 | -1.69 | -1.69 | 3.06 | -9.06 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | 80 | -11.42 | -19.18 | -2.13 | -2.13 | 3.06 | -11.42 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 63 | -5.11 | -8.60 | -0.91 | -0.91 | -2.63 | -5.11 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 26 | -5.08 | -6.70 | -0.90 | -0.90 | -2.63 | -5.08 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 72 | 1.64 | -6.38 | 0.29 | 0.29 | -2.63 | 1.64 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 66 | 22.54 | 2.91 | 4.01 | 4.01 | -5.93 | 22.54 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 77 | 10.98 | -1.65 | 1.96 | 1.96 | -5.93 | 10.98 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 110 | -12.72 | -37.98 | -2.26 | -2.26 | -5.93 | -12.72 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 77 | 10.98 | -1.65 | 1.96 | 1.96 | -5.93 | 10.98 |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 81 | 13.03 | 11.57 | 2.32 | 2.32 | 5.56 | 13.03 |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 29 | -2.33 | -2.74 | -0.41 | -0.41 | 5.56 | -2.33 |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 89 | 0.68 | -1.11 | 0.12 | 0.12 | 5.56 | 0.68 |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 64 | -12.62 | -13.49 | -2.25 | -2.25 | 5.62 | -12.62 |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 86 | 23.26 | 21.80 | 4.14 | 4.14 | 5.62 | 23.26 |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 127 | 7.46 | -3.31 | 1.33 | 1.33 | 5.62 | 7.46 |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 86 | 23.26 | 21.80 | 4.14 | 4.14 | 5.62 | 23.26 |  |

