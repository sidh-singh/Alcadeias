# TradeIQ video 3 (the Supertrend family): the tables of RESULTS.md

Written by `python -B -m backtesting.research.tradeiq3 report` on 29 Nov 2026 16:46 UTC from the files of `run`, `select`, `freeze` and, where they exist, the exam, the claims, the secondary checks and the comparison page (both studies are frozen: the sealed windows' files are read). Per 0.01 lot after Exness costs (no swap), x1.0 unless named; every window one continuous run that starts flat (the exam windows: the data rule's runs, 3.7). The words are the plan's (7.6, 7.7, 7.12, 8.1), as the modules that compute them wrote them. PREREG 9.1 lists what RESULTS.md covers; RESULTS.md is written from these tables.

## 1. Counts (6.12, 7.2-7.4)

Rows by status (grid.csv; 7.2's statuses of the rule modules), the plan's 6.12 rows beside:

| Symbol | Family | Rows | Plan's rows | Eligible | Sensitivity | Not eligible | VST information | Claim-market information |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | ST | 76 | 76 | 74 | 2 | 0 | 0 | 0 |
| Gold (XAUUSDm) | PPST | 73 | 73 | 68 | 5 | 0 | 0 | 0 |
| Gold (XAUUSDm) | RMI | 69 | 69 | 68 | 1 | 0 | 0 | 0 |
| Gold (XAUUSDm) | PS | 82 | 82 | 74 | 8 | 0 | 0 | 0 |
| Gold (XAUUSDm) | PMAX | 76 | 76 | 68 | 8 | 0 | 0 | 0 |
| Gold (XAUUSDm) | SMB | 71 | 71 | 68 | 3 | 0 | 0 | 0 |
| Gold (XAUUSDm) | VST | 90 | 90 | 0 | 4 | 6 | 80 | 0 |
| Gold (XAUUSDm) | AT | 76 | 76 | 72 | 4 | 0 | 0 | 0 |
| Gold (XAUUSDm) | COMBO | 59 | 59 | 26 | 0 | 31 | 2 | 0 |
| Gold (XAUUSDm) | all | 672 | 672 | 518 | 35 | 37 | 82 | 0 |
| BTC (BTCUSDm) | ST | 76 | 76 | 74 | 2 | 0 | 0 | 0 |
| BTC (BTCUSDm) | PPST | 73 | 73 | 68 | 5 | 0 | 0 | 0 |
| BTC (BTCUSDm) | RMI | 71 | 71 | 68 | 3 | 0 | 0 | 0 |
| BTC (BTCUSDm) | PS | 82 | 82 | 74 | 8 | 0 | 0 | 0 |
| BTC (BTCUSDm) | PMAX | 76 | 76 | 68 | 8 | 0 | 0 | 0 |
| BTC (BTCUSDm) | SMB | 71 | 71 | 68 | 3 | 0 | 0 | 0 |
| BTC (BTCUSDm) | VST | 92 | 92 | 0 | 6 | 6 | 80 | 0 |
| BTC (BTCUSDm) | AT | 78 | 78 | 72 | 6 | 0 | 0 | 0 |
| BTC (BTCUSDm) | COMBO | 59 | 59 | 26 | 0 | 31 | 2 | 0 |
| BTC (BTCUSDm) | all | 678 | 678 | 518 | 41 | 37 | 82 | 0 |
| EURUSD (EURUSDm) | ST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | PPST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | RMI | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | PS | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | PMAX | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | SMB | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | VST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | all | 14 | - | 0 | 0 | 0 | 0 | 14 |
| GBPUSD (GBPUSDm) | ST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | PPST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | RMI | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | PS | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | PMAX | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | SMB | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | VST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| GBPUSD (GBPUSDm) | all | 14 | - | 0 | 0 | 0 | 0 | 14 |
| USDJPY (USDJPYm) | ST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | PPST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | RMI | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | PS | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | PMAX | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | SMB | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | VST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| USDJPY (USDJPYm) | all | 14 | - | 0 | 0 | 0 | 0 | 14 |
| Nasdaq (USTECm) | ST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | PPST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | RMI | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | PS | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | PMAX | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | SMB | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | VST | 2 | - | 0 | 0 | 0 | 0 | 2 |
| Nasdaq (USTECm) | all | 14 | - | 0 | 0 | 0 | 0 | 14 |

The statuses of 7.2 (DATA.md part 2 decides selectable and not examinable; the plan's expectation beside), the duplicates (DEVIATIONS.md entry 5: scored, not ranked, counted once by multiple testing), and the qualification funnel of the selectable rows (7.3: rules 1 to k); the qualifiers of every status; the ranked rows (7.4); the family's champion:

| Symbol | Family | Selectable | Plan | Not examinable | Plan | VST information | Not eligible | Duplicates | d net > 0 | v net > 0 | Both | Rule 1 | 1-2 | 1-3 | 1-4 | 1-5 | 1-6 | Qualifiers | Ranked | VST ranked | Champion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | ST | 68 | 68 | 6 | 6 | 0 | 2 | 6 | 22 | 61 | 22 | 21 | 21 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` |
| Gold (XAUUSDm) | PPST | 62 | 62 | 6 | 6 | 0 | 5 | 3 | 42 | 53 | 37 | 39 | 35 | 6 | 5 | 2 | 2 | 2 | 2 | 0 | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` |
| Gold (XAUUSDm) | RMI | 66 | 66 | 2 | 2 | 0 | 1 | 0 | 33 | 44 | 21 | 30 | 28 | 4 | 3 | 0 | 0 | 0 | 0 | 0 | none |
| Gold (XAUUSDm) | PS | 58 | 58 | 16 | 16 | 0 | 8 | 8 | 40 | 46 | 33 | 33 | 27 | 4 | 3 | 1 | 1 | 1 | 1 | 0 | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` |
| Gold (XAUUSDm) | PMAX | 62 | 62 | 6 | 6 | 0 | 8 | 0 | 42 | 54 | 34 | 40 | 38 | 10 | 4 | 0 | 0 | 0 | 0 | 0 | none |
| Gold (XAUUSDm) | SMB | 54 | 66 | 14 | 2 | 0 | 3 | 0 | 30 | 47 | 26 | 26 | 23 | 6 | 5 | 1 | 1 | 1 | 1 | 0 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` |
| Gold (XAUUSDm) | VST | 0 | 0 | 0 | - | 80 | 10 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none |
| Gold (XAUUSDm) | AT | 70 | 70 | 2 | 2 | 0 | 4 | 2 | 41 | 68 | 40 | 38 | 37 | 7 | 7 | 3 | 3 | 3 | 3 | 0 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` |
| Gold (XAUUSDm) | COMBO | 26 | 26 | 0 | 0 | 2 | 31 | 0 | 19 | 20 | 14 | 18 | 17 | 8 | 3 | 0 | 0 | 0 | 0 | 0 | none |
| Gold (XAUUSDm) | all | 466 | 478 | 52 | 40 | 82 | 72 | 21 | 269 | 393 | 227 | 245 | 226 | 46 | 31 | 8 | 8 | 8 | 8 | 0 | - |
| BTC (BTCUSDm) | ST | 68 | 68 | 6 | 6 | 0 | 2 | 6 | 33 | 41 | 28 | 27 | 27 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | PPST | 62 | 62 | 6 | 6 | 0 | 5 | 3 | 34 | 31 | 17 | 32 | 31 | 5 | 5 | 2 | 2 | 2 | 2 | 0 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` |
| BTC (BTCUSDm) | RMI | 64 | 66 | 4 | 2 | 0 | 3 | 0 | 34 | 46 | 26 | 24 | 21 | 9 | 7 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | PS | 60 | 72 | 14 | 2 | 0 | 8 | 6 | 12 | 42 | 9 | 7 | 7 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | PMAX | 62 | 62 | 6 | 6 | 0 | 8 | 0 | 44 | 40 | 38 | 42 | 35 | 19 | 18 | 4 | 4 | 5 | 4 | 0 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` |
| BTC (BTCUSDm) | SMB | 54 | 66 | 14 | 2 | 0 | 3 | 0 | 35 | 37 | 27 | 30 | 28 | 14 | 12 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | VST | 0 | 0 | 0 | - | 80 | 12 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | AT | 70 | 70 | 2 | 2 | 0 | 6 | 2 | 23 | 48 | 23 | 22 | 22 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | none |
| BTC (BTCUSDm) | COMBO | 26 | 26 | 0 | 0 | 2 | 31 | 0 | 16 | 20 | 15 | 14 | 14 | 9 | 8 | 0 | 0 | 1 | 0 | 0 | none |
| BTC (BTCUSDm) | all | 466 | 492 | 52 | 26 | 82 | 78 | 19 | 231 | 305 | 183 | 198 | 185 | 62 | 56 | 6 | 6 | 8 | 6 | 0 | - |

## 2. Each script against Supertrend (7.12)

The questions: do pivots help? (7.12); does it beat Supertrend? (9.1; 1.3 question 1); does the EMA cross help? (7.12)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PPST against ST | all | 73 | 60/73 | 59/73 | 32/73 | 22/73 | **mixed** | 35/73, 32/73 | 2.77 vs -0.71 | 10.09 vs 9.31 | 6/73, 11/73 | 33/67, 33/67 |
| Gold (XAUUSDm) | RMI against ST | all | 56 | 32/56 | 31/56 | 6/56 | 7/55 | **mixed** | 14/56, 11/56 | 0.79 vs -0.88 | 4.90 vs 8.95 | 16/56, 14/48 | 27/54, 28/54 |
| Gold (XAUUSDm) | PS against ST | all | 76 | 64/76 | 62/76 | 14/76 | 17/75 | **mixed** | 22/76, 22/76 | 0.72 vs -0.68 | 6.70 vs 8.89 | 14/74, 13/70 | 29/60, 29/60 |
| Gold (XAUUSDm) | PMAX against ST | all | 62 | 51/62 | 49/62 | 32/62 | 24/62 | **mixed** | 31/62, 25/62 | 2.57 vs -0.88 | 11.39 vs 9.47 | 10/62, 9/62 | 38/56, 33/56 |
| Gold (XAUUSDm) | SMB against ST | all | 50 | 33/50 | 31/50 | 33/50 | 16/50 | **mixed** | 35/50, 16/50 | -0.18 vs -0.95 | 16.48 vs 8.95 | 22/50, 22/50 | 16/40, 18/40 |
| Gold (XAUUSDm) | VST against ST | all | 88 | 40/88 | 35/88 | 29/88 | 25/87 | **does not help** | 30/88, 27/88 | -1.29 vs -0.95 | 8.10 vs 8.89 | 37/88, 40/87 | 39/84, 34/84 |
| Gold (XAUUSDm) | AT against ST | all | 70 | 57/70 | 55/70 | 22/70 | 26/70 | **mixed** | 27/70, 29/70 | 0.12 vs -0.70 | 5.36 vs 8.89 | 33/70, 28/70 | 32/68, 28/68 |
| BTC (BTCUSDm) | PPST against ST | all | 73 | 41/73 | 42/73 | 26/73 | 27/73 | **mixed** | 23/73, 31/73 | 1.23 vs 3.96 | 1.72 vs 6.78 | 59/67, 55/67 | -, - |
| BTC (BTCUSDm) | RMI against ST | all | 58 | 32/58 | 32/58 | 31/58 | 32/58 | **helps** | 34/58, 32/58 | 8.18 vs 4.44 | 3.18 vs 6.59 | 33/54, 31/54 | -, - |
| BTC (BTCUSDm) | PS against ST | all | 76 | 17/76 | 19/76 | 44/76 | 43/76 | **mixed** | 29/76, 30/76 | -1.15 vs 3.76 | 4.01 vs 7.20 | 59/62, 57/62 | -, - |
| BTC (BTCUSDm) | PMAX against ST | all | 62 | 48/62 | 47/62 | 34/62 | 36/62 | **helps** | 45/62, 45/62 | 4.12 vs 4.04 | 4.33 vs 6.59 | 31/56, 28/56 | -, - |
| BTC (BTCUSDm) | SMB against ST | all | 50 | 36/50 | 36/50 | 27/50 | 26/50 | **helps** | 30/50, 31/50 | 10.34 vs 3.21 | 6.74 vs 6.29 | 37/40, 35/40 | -, - |
| BTC (BTCUSDm) | VST against ST | all | 90 | 48/90 | 43/90 | 38/90 | 37/90 | **mixed** | 57/90, 59/90 | 1.22 vs 3.76 | 0.72 vs 7.20 | 13/62, 12/57 | -, - |
| BTC (BTCUSDm) | AT against ST | all | 72 | 19/72 | 20/72 | 44/72 | 42/72 | **mixed** | 28/72, 28/72 | 0.84 vs 3.50 | 5.77 vs 7.03 | 45/70, 40/70 | -, - |
| Gold (XAUUSDm) | PPST against ST | tf 1H | 22 | 13/22 | 12/22 | 20/22 | 19/22 | **helps** | 22/22, 19/22 | -2.24 vs -3.68 | 7.55 vs 11.34 | 3/22, 6/22 | 3/20, 3/20 |
| Gold (XAUUSDm) | PPST against ST | tf 4H | 39 | 39/39 | 39/39 | 3/39 | 1/39 | **mixed** | 3/39, 3/39 | 4.48 vs -0.25 | 10.09 vs 9.82 | 2/39, 3/39 | 30/37, 30/37 |
| Gold (XAUUSDm) | PPST against ST | tf 1D | 12 | 8/12 | 8/12 | 9/12 | 2/12 | **mixed** | 10/12, 10/12 | -0.48 vs -0.88 | 10.22 vs 5.21 | 1/12, 2/12 | 0/10, 0/10 |
| Gold (XAUUSDm) | RMI against ST | tf 1H | 18 | 16/18 | 16/18 | 6/18 | 6/18 | **mixed** | 9/18, 8/18 | 3.90 vs -2.73 | 6.06 vs 10.36 | 13/18, 11/18 | 7/18, 7/18 |
| Gold (XAUUSDm) | RMI against ST | tf 4H | 24 | 14/24 | 13/24 | 0/24 | 0/24 | **mixed** | 1/24, 0/24 | 0.98 vs -0.25 | 11.71 vs 10.45 | 1/24, 1/24 | 19/24, 20/24 |
| Gold (XAUUSDm) | RMI against ST | tf 1D | 14 | 2/14 | 2/14 | 0/14 | 1/13 | **does not help** | 4/14, 3/14 | -1.53 vs -0.88 | -0.11 vs 5.21 | 2/14, 2/6 | 1/12, 1/12 |
| Gold (XAUUSDm) | PS against ST | tf 1H | 20 | 19/20 | 18/20 | 11/20 | 10/20 | **mixed** | 12/20, 11/20 | 6.04 vs -2.73 | 6.87 vs 10.36 | 4/20, 4/20 | 10/20, 10/20 |
| Gold (XAUUSDm) | PS against ST | tf 4H | 40 | 29/40 | 30/40 | 1/40 | 6/40 | **mixed** | 2/40, 5/40 | 0.39 vs -0.25 | 6.95 vs 8.95 | 10/38, 9/38 | 19/38, 19/38 |
| Gold (XAUUSDm) | PS against ST | tf 1D | 16 | 16/16 | 14/16 | 2/16 | 1/15 | **mixed** | 8/16, 6/16 | 1.72 vs -0.88 | 3.29 vs 5.21 | 0/16, 0/12 | 0/2, 0/2 |
| Gold (XAUUSDm) | PMAX against ST | tf 1H | 22 | 19/22 | 18/22 | 22/22 | 21/22 | **helps** | 21/22, 21/22 | -0.46 vs -3.68 | 19.04 vs 11.34 | 6/22, 6/22 | 14/20, 11/20 |
| Gold (XAUUSDm) | PMAX against ST | tf 4H | 28 | 28/28 | 28/28 | 1/28 | 1/28 | **mixed** | 1/28, 1/28 | 4.42 vs -0.18 | 9.91 vs 10.28 | 2/28, 1/28 | 22/26, 20/26 |
| Gold (XAUUSDm) | PMAX against ST | tf 1D | 12 | 4/12 | 3/12 | 9/12 | 2/12 | **mixed** | 9/12, 3/12 | -1.04 vs -0.88 | 9.51 vs 5.21 | 2/12, 2/12 | 2/10, 2/10 |
| Gold (XAUUSDm) | SMB against ST | tf 1H | 16 | 13/16 | 12/16 | 10/16 | 8/16 | **mixed** | 11/16, 9/16 | -1.01 vs -2.73 | 14.64 vs 10.36 | 4/16, 4/16 | 10/16, 10/16 |
| Gold (XAUUSDm) | SMB against ST | tf 4H | 22 | 14/22 | 14/22 | 14/22 | 5/22 | **mixed** | 14/22, 4/22 | 1.39 vs -0.27 | 30.27 vs 10.28 | 18/22, 18/22 | 6/22, 8/22 |
| Gold (XAUUSDm) | SMB against ST | tf 1D | 12 | 6/12 | 5/12 | 9/12 | 3/12 | **mixed** | 10/12, 3/12 | -0.58 vs -0.88 | 13.87 vs 5.21 | 0/12, 0/12 | 0/2, 0/2 |
| Gold (XAUUSDm) | VST against ST | tf 1H | 26 | 21/26 | 17/26 | 16/26 | 18/26 | **helps** | 20/26, 20/26 | -1.51 vs -3.31 | 10.60 vs 10.36 | 2/26, 2/26 | 23/26, 21/26 |
| Gold (XAUUSDm) | VST against ST | tf 4H | 40 | 6/40 | 7/40 | 6/40 | 2/40 | **does not help** | 1/40, 0/40 | -2.68 vs -0.25 | 13.86 vs 9.31 | 30/40, 30/40 | 16/40, 13/40 |
| Gold (XAUUSDm) | VST against ST | tf 1D | 22 | 13/22 | 11/22 | 7/22 | 5/21 | **mixed** | 9/22, 7/22 | -0.33 vs -1.05 | 1.93 vs 5.21 | 5/22, 8/21 | 0/18, 0/18 |
| Gold (XAUUSDm) | AT against ST | tf 1H | 18 | 12/18 | 11/18 | 18/18 | 18/18 | **helps** | 18/18, 18/18 | -0.82 vs -2.73 | 14.42 vs 10.36 | 5/18, 3/18 | 0/18, 0/18 |
| Gold (XAUUSDm) | AT against ST | tf 4H | 38 | 34/38 | 33/38 | 1/38 | 5/38 | **mixed** | 5/38, 8/38 | 1.68 vs -0.25 | 6.18 vs 9.13 | 18/38, 17/38 | 25/38, 22/38 |
| Gold (XAUUSDm) | AT against ST | tf 1D | 14 | 11/14 | 11/14 | 3/14 | 3/14 | **mixed** | 4/14, 3/14 | -0.71 vs -0.88 | 2.02 vs 5.21 | 10/14, 8/14 | 7/12, 6/12 |
| BTC (BTCUSDm) | PPST against ST | tf 1H | 22 | 21/22 | 21/22 | 1/22 | 0/22 | **mixed** | 6/22, 14/22 | -3.05 vs 10.81 | -5.21 vs 7.90 | 20/20, 20/20 | -, - |
| BTC (BTCUSDm) | PPST against ST | tf 4H | 39 | 14/39 | 14/39 | 19/39 | 21/39 | **mixed** | 11/39, 11/39 | 5.20 vs 3.50 | 6.33 vs 7.29 | 35/37, 34/37 | -, - |
| BTC (BTCUSDm) | PPST against ST | tf 1D | 12 | 6/12 | 7/12 | 6/12 | 6/12 | **mixed** | 6/12, 6/12 | 0.07 vs 1.06 | -0.04 vs 1.67 | 4/10, 1/10 | -, - |
| BTC (BTCUSDm) | RMI against ST | tf 1H | 18 | 17/18 | 16/18 | 11/18 | 11/18 | **helps** | 15/18, 14/18 | 13.48 vs 13.85 | 5.70 vs 8.63 | 18/18, 18/18 | -, - |
| BTC (BTCUSDm) | RMI against ST | tf 4H | 26 | 6/26 | 8/26 | 10/26 | 11/26 | **does not help** | 9/26, 8/26 | 9.17 vs 3.76 | 6.66 vs 8.52 | 11/26, 7/26 | -, - |
| BTC (BTCUSDm) | RMI against ST | tf 1D | 14 | 9/14 | 8/14 | 10/14 | 10/14 | **helps** | 10/14, 10/14 | 0.57 vs 1.38 | 0.75 vs 1.67 | 4/10, 6/10 | -, - |
| BTC (BTCUSDm) | PS against ST | tf 1H | 20 | 17/20 | 19/20 | 20/20 | 19/20 | **helps** | 18/20, 20/20 | 29.30 vs 9.95 | 17.49 vs 10.42 | 20/20, 20/20 | -, - |
| BTC (BTCUSDm) | PS against ST | tf 4H | 40 | 0/40 | 0/40 | 11/40 | 12/40 | **does not help** | 1/40, 0/40 | -3.58 vs 4.44 | 3.48 vs 8.69 | 38/38, 34/38 | -, - |
| BTC (BTCUSDm) | PS against ST | tf 1D | 16 | 0/16 | 0/16 | 13/16 | 12/16 | **mixed** | 10/16, 10/16 | -0.93 vs 1.38 | 2.84 vs 1.67 | 1/4, 3/4 | -, - |
| BTC (BTCUSDm) | PMAX against ST | tf 1H | 22 | 15/22 | 14/22 | 8/22 | 9/22 | **mixed** | 12/22, 13/22 | -2.35 vs 10.81 | 2.85 vs 7.90 | 20/20, 20/20 | -, - |
| BTC (BTCUSDm) | PMAX against ST | tf 4H | 28 | 25/28 | 25/28 | 16/28 | 17/28 | **helps** | 21/28, 20/28 | 7.22 vs 3.98 | 9.44 vs 7.29 | 9/26, 6/26 | -, - |
| BTC (BTCUSDm) | PMAX against ST | tf 1D | 12 | 8/12 | 8/12 | 10/12 | 10/12 | **helps** | 12/12, 12/12 | 3.88 vs 1.06 | 1.04 vs 1.67 | 2/10, 2/10 | -, - |
| BTC (BTCUSDm) | SMB against ST | tf 1H | 16 | 12/16 | 12/16 | 13/16 | 13/16 | **helps** | 14/16, 15/16 | 18.05 vs 13.12 | 14.71 vs 8.63 | 16/16, 16/16 | -, - |
| BTC (BTCUSDm) | SMB against ST | tf 4H | 22 | 17/22 | 17/22 | 10/22 | 9/22 | **mixed** | 11/22, 11/22 | 8.06 vs 3.33 | 6.12 vs 7.07 | 20/22, 19/22 | -, - |
| BTC (BTCUSDm) | SMB against ST | tf 1D | 12 | 7/12 | 7/12 | 4/12 | 4/12 | **mixed** | 5/12, 5/12 | 6.10 vs 1.06 | -0.86 vs 1.67 | 1/2, 0/2 | -, - |
| BTC (BTCUSDm) | VST against ST | tf 1H | 26 | 13/26 | 9/26 | 23/26 | 23/26 | **mixed** | 20/26, 24/26 | -8.62 vs 9.95 | 10.92 vs 10.42 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | VST against ST | tf 4H | 42 | 21/42 | 20/42 | 2/42 | 2/42 | **does not help** | 17/42, 15/42 | 1.23 vs 4.01 | -0.58 vs 8.69 | 11/42, 6/42 | -, - |
| BTC (BTCUSDm) | VST against ST | tf 1D | 22 | 14/22 | 14/22 | 13/22 | 12/22 | **helps** | 20/22, 20/22 | 1.86 vs 1.38 | 0.72 vs 1.74 | 0/18, 4/13 | -, - |
| BTC (BTCUSDm) | AT against ST | tf 1H | 18 | 4/18 | 5/18 | 9/18 | 9/18 | **does not help** | 9/18, 9/18 | 6.60 vs 10.81 | 8.15 vs 9.68 | 18/18, 18/18 | -, - |
| BTC (BTCUSDm) | AT against ST | tf 4H | 40 | 6/40 | 5/40 | 22/40 | 20/40 | **mixed** | 6/40, 6/40 | -1.31 vs 3.73 | 8.43 vs 7.82 | 19/40, 16/40 | -, - |
| BTC (BTCUSDm) | AT against ST | tf 1D | 14 | 9/14 | 10/14 | 13/14 | 13/14 | **helps** | 13/14, 13/14 | 4.67 vs 1.38 | 3.82 vs 1.67 | 8/12, 6/12 | -, - |
| Gold (XAUUSDm) | PPST against ST | script PPST | 73 | 60/73 | 59/73 | 32/73 | 22/73 | **mixed** | 35/73, 32/73 | 2.77 vs -0.71 | 10.09 vs 9.31 | 6/73, 11/73 | 33/67, 33/67 |
| Gold (XAUUSDm) | RMI against ST | script RMI | 56 | 32/56 | 31/56 | 6/56 | 7/55 | **mixed** | 14/56, 11/56 | 0.79 vs -0.88 | 4.90 vs 8.95 | 16/56, 14/48 | 27/54, 28/54 |
| Gold (XAUUSDm) | PS against ST | script PS | 76 | 64/76 | 62/76 | 14/76 | 17/75 | **mixed** | 22/76, 22/76 | 0.72 vs -0.68 | 6.70 vs 8.89 | 14/74, 13/70 | 29/60, 29/60 |
| Gold (XAUUSDm) | PMAX against ST | script PMAX | 62 | 51/62 | 49/62 | 32/62 | 24/62 | **mixed** | 31/62, 25/62 | 2.57 vs -0.88 | 11.39 vs 9.47 | 10/62, 9/62 | 38/56, 33/56 |
| Gold (XAUUSDm) | SMB against ST | script SMB | 50 | 33/50 | 31/50 | 33/50 | 16/50 | **mixed** | 35/50, 16/50 | -0.18 vs -0.95 | 16.48 vs 8.95 | 22/50, 22/50 | 16/40, 18/40 |
| Gold (XAUUSDm) | VST against ST | script VST | 88 | 40/88 | 35/88 | 29/88 | 25/87 | **does not help** | 30/88, 27/88 | -1.29 vs -0.95 | 8.10 vs 8.89 | 37/88, 40/87 | 39/84, 34/84 |
| Gold (XAUUSDm) | AT against ST | script AT | 70 | 57/70 | 55/70 | 22/70 | 26/70 | **mixed** | 27/70, 29/70 | 0.12 vs -0.70 | 5.36 vs 8.89 | 33/70, 28/70 | 32/68, 28/68 |
| BTC (BTCUSDm) | PPST against ST | script PPST | 73 | 41/73 | 42/73 | 26/73 | 27/73 | **mixed** | 23/73, 31/73 | 1.23 vs 3.96 | 1.72 vs 6.78 | 59/67, 55/67 | -, - |
| BTC (BTCUSDm) | RMI against ST | script RMI | 58 | 32/58 | 32/58 | 31/58 | 32/58 | **helps** | 34/58, 32/58 | 8.18 vs 4.44 | 3.18 vs 6.59 | 33/54, 31/54 | -, - |
| BTC (BTCUSDm) | PS against ST | script PS | 76 | 17/76 | 19/76 | 44/76 | 43/76 | **mixed** | 29/76, 30/76 | -1.15 vs 3.76 | 4.01 vs 7.20 | 59/62, 57/62 | -, - |
| BTC (BTCUSDm) | PMAX against ST | script PMAX | 62 | 48/62 | 47/62 | 34/62 | 36/62 | **helps** | 45/62, 45/62 | 4.12 vs 4.04 | 4.33 vs 6.59 | 31/56, 28/56 | -, - |
| BTC (BTCUSDm) | SMB against ST | script SMB | 50 | 36/50 | 36/50 | 27/50 | 26/50 | **helps** | 30/50, 31/50 | 10.34 vs 3.21 | 6.74 vs 6.29 | 37/40, 35/40 | -, - |
| BTC (BTCUSDm) | VST against ST | script VST | 90 | 48/90 | 43/90 | 38/90 | 37/90 | **mixed** | 57/90, 59/90 | 1.22 vs 3.76 | 0.72 vs 7.20 | 13/62, 12/57 | -, - |
| BTC (BTCUSDm) | AT against ST | script AT | 72 | 19/72 | 20/72 | 44/72 | 42/72 | **mixed** | 28/72, 28/72 | 0.84 vs 3.50 | 5.77 vs 7.03 | 45/70, 40/70 | -, - |

## 3. A filter against no filter (7.12)

The questions: does ADX20 help?; does ADX20GE help?; does D50 help?; does D50B help?; does D50C help?; does E200 help?; does E200-1D help?; does E200-4H help?; does F1 help?; does F2-1D help?; does F2-4H help?; does O50 help?; does STH help?; does VOL help?

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | E200 against F0 | all | 90 | 28/90 | 35/90 | 56/90 | 61/90 | **mixed** | 55/90, 64/90 | 0.14 vs 0.49 | 7.72 vs 6.37 | 50/90, 48/88 | 19/72, 18/72 |
| Gold (XAUUSDm) | F1 against F0 | all | 48 | 18/48 | 18/48 | 34/48 | 34/47 | **mixed** | 33/48, 35/48 | -0.48 vs -0.19 | 9.78 vs 9.12 | 18/48, 19/46 | 18/44, 17/44 |
| Gold (XAUUSDm) | F2-4H against F0 | all | 16 | 7/16 | 6/16 | 16/16 | 16/16 | **mixed** | 14/16, 15/16 | -3.77 vs 1.29 | 15.58 vs 9.58 | 8/16, 10/16 | 5/16, 4/16 |
| Gold (XAUUSDm) | ADX20 against F0 | all | 60 | 40/60 | 40/60 | 5/60 | 5/60 | **mixed** | 12/60, 15/60 | 0.46 vs 0.02 | 1.93 vs 8.03 | 34/60, 32/57 | 38/56, 39/56 |
| Gold (XAUUSDm) | D50 against F0 | all | 56 | 16/56 | 15/56 | 35/56 | 37/56 | **mixed** | 36/56, 39/56 | -0.22 vs 0.41 | 10.75 vs 8.67 | 28/56, 32/55 | 6/52, 4/52 |
| Gold (XAUUSDm) | STH against F0 | all | 32 | 12/32 | 10/32 | 19/32 | 23/32 | **mixed** | 14/32, 21/32 | -0.75 vs 0.64 | 9.12 vs 10.41 | 15/32, 17/32 | 20/32, 20/32 |
| Gold (XAUUSDm) | F2-1D against F0 | all | 22 | 4/22 | 4/22 | 13/22 | 16/22 | **mixed** | 11/22, 15/22 | -0.60 vs 0.64 | 12.43 vs 10.41 | 12/22, 12/22 | 4/22, 3/22 |
| Gold (XAUUSDm) | E200-4H against F0 | all | 6 | 2/6 | 1/6 | 5/6 | 6/6 | **mixed** | 5/6, 5/6 | -2.95 vs 1.29 | 14.56 vs 9.49 | 3/6, 6/6 | 3/6, 1/6 |
| Gold (XAUUSDm) | E200-1D against F0 | all | 12 | 1/12 | 1/12 | 10/12 | 11/12 | **mixed** | 7/12, 8/12 | -1.46 vs 3.43 | 13.82 vs 10.28 | 5/12, 6/12 | -, - |
| Gold (XAUUSDm) | O50 against F0 | all | 6 | 2/6 | 2/6 | 0/6 | 0/6 | **does not help** | 2/6, 2/6 | 0.49 vs 0.49 | 7.79 vs 7.79 | 0/6, 0/5 | 0/6, 0/6 |
| Gold (XAUUSDm) | ADX20GE against F0 | all | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.63 vs 0.19 | 14.51 vs 20.17 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | D50B against F0 | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | D50C against F0 | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | VOL against F0 | all | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 1/6, 1/6 | -1.24 vs -0.17 | 14.62 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | E200 against F0 | all | 90 | 57/90 | 55/90 | 61/90 | 64/90 | **helps** | 66/90, 71/90 | 0.10 vs 0.70 | 3.29 vs 3.91 | 37/68, 36/68 | -, - |
| BTC (BTCUSDm) | F1 against F0 | all | 48 | 31/48 | 30/48 | 24/48 | 23/48 | **mixed** | 23/48, 27/48 | 2.38 vs 4.01 | 0.53 vs 5.47 | 18/42, 27/41 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | all | 16 | 14/16 | 13/16 | 14/16 | 14/16 | **helps** | 13/16, 13/16 | 12.89 vs 3.77 | 12.30 vs 12.31 | 11/14, 12/14 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | all | 60 | 29/60 | 28/60 | 24/60 | 23/60 | **does not help** | 26/60, 21/60 | 1.27 vs 3.38 | 2.78 vs 4.57 | 14/54, 19/53 | -, - |
| BTC (BTCUSDm) | D50 against F0 | all | 56 | 36/56 | 37/56 | 24/56 | 28/56 | **mixed** | 31/56, 36/56 | 3.56 vs 4.36 | 3.69 vs 5.24 | 26/50, 31/49 | -, - |
| BTC (BTCUSDm) | STH against F0 | all | 32 | 22/32 | 21/32 | 22/32 | 23/32 | **helps** | 22/32, 22/32 | 4.37 vs 5.37 | 6.15 vs 11.36 | 10/30, 12/30 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | all | 22 | 7/22 | 5/22 | 14/22 | 15/22 | **mixed** | 8/22, 8/22 | 1.14 vs 5.37 | 4.97 vs 10.34 | 2/22, 3/22 | -, - |
| BTC (BTCUSDm) | E200-4H against F0 | all | 6 | 6/6 | 6/6 | 6/6 | 5/6 | **helps** | 6/6, 5/6 | -0.28 vs -2.94 | 1.26 vs 8.28 | 4/6, 5/6 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | all | 12 | 9/12 | 11/12 | 10/12 | 9/12 | **helps** | 10/12, 9/12 | 6.40 vs 5.73 | 6.96 vs 11.35 | -, - | -, - |
| BTC (BTCUSDm) | O50 against F0 | all | 6 | 0/6 | 0/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 9.58 vs 9.86 | 11.49 vs 11.13 | 2/6, 2/6 | -, - |
| BTC (BTCUSDm) | ADX20GE against F0 | all | 2 | 0/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 8.13 vs 17.96 | 4.04 vs 7.80 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | D50B against F0 | all | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | D50C against F0 | all | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | all | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** | 5/6, 4/6 | 9.98 vs 14.39 | 7.90 vs 8.14 | 2/4, 2/4 | -, - |
| Gold (XAUUSDm) | E200 against F0 | tf 1H | 18 | 8/18 | 8/18 | 18/18 | 16/18 | **mixed** | 17/18, 16/18 | 0.81 vs 3.15 | 7.29 vs 8.10 | 10/18, 11/18 | 9/18, 9/18 |
| Gold (XAUUSDm) | F1 against F0 | tf 1H | 16 | 10/16 | 10/16 | 13/16 | 13/16 | **helps** | 13/16, 14/16 | 0.09 vs 1.29 | 9.65 vs 9.58 | 6/16, 8/16 | 12/16, 10/16 |
| Gold (XAUUSDm) | F2-4H against F0 | tf 1H | 16 | 7/16 | 6/16 | 16/16 | 16/16 | **mixed** | 14/16, 15/16 | -3.77 vs 1.29 | 15.58 vs 9.58 | 8/16, 10/16 | 5/16, 4/16 |
| Gold (XAUUSDm) | ADX20 against F0 | tf 1H | 16 | 9/16 | 7/16 | 3/16 | 3/16 | **mixed** | 3/16, 3/16 | 2.22 vs 1.29 | 1.62 vs 9.58 | 9/16, 7/16 | 13/16, 12/16 |
| Gold (XAUUSDm) | D50 against F0 | tf 1H | 16 | 6/16 | 5/16 | 15/16 | 16/16 | **mixed** | 13/16, 14/16 | -2.52 vs 1.29 | 14.38 vs 9.58 | 5/16, 8/16 | 3/16, 1/16 |
| Gold (XAUUSDm) | STH against F0 | tf 1H | 16 | 8/16 | 8/16 | 10/16 | 12/16 | **mixed** | 8/16, 10/16 | -0.14 vs 1.29 | 7.79 vs 9.58 | 3/16, 6/16 | 15/16, 15/16 |
| Gold (XAUUSDm) | E200 against F0 | tf 4H | 54 | 17/54 | 24/54 | 34/54 | 41/54 | **mixed** | 34/54, 43/54 | 0.46 vs 0.87 | 8.61 vs 6.59 | 34/54, 32/54 | 10/54, 9/54 |
| Gold (XAUUSDm) | F1 against F0 | tf 4H | 16 | 6/16 | 7/16 | 13/16 | 13/16 | **mixed** | 13/16, 15/16 | 0.56 vs 0.64 | 11.60 vs 10.41 | 6/16, 6/16 | 0/16, 0/16 |
| Gold (XAUUSDm) | F2-1D against F0 | tf 4H | 16 | 4/16 | 4/16 | 9/16 | 11/16 | **mixed** | 9/16, 11/16 | -0.23 vs 0.64 | 13.02 vs 10.41 | 10/16, 10/16 | 3/16, 3/16 |
| Gold (XAUUSDm) | ADX20 against F0 | tf 4H | 28 | 17/28 | 20/28 | 2/28 | 2/28 | **mixed** | 3/28, 5/28 | 2.09 vs 0.76 | 2.61 vs 8.90 | 23/28, 25/28 | 21/28, 23/28 |
| Gold (XAUUSDm) | D50 against F0 | tf 4H | 24 | 8/24 | 8/24 | 18/24 | 19/24 | **mixed** | 20/24, 22/24 | 0.97 vs 2.41 | 11.25 vs 9.27 | 21/24, 21/24 | 3/24, 3/24 |
| Gold (XAUUSDm) | STH against F0 | tf 4H | 16 | 4/16 | 2/16 | 9/16 | 11/16 | **mixed** | 6/16, 11/16 | -0.93 vs 0.64 | 9.35 vs 10.41 | 12/16, 11/16 | 5/16, 5/16 |
| Gold (XAUUSDm) | E200 against F0 | tf 1D | 18 | 3/18 | 3/18 | 4/18 | 4/18 | **does not help** | 4/18, 5/18 | -1.02 vs -0.90 | 5.21 vs 4.33 | 6/18, 5/16 | -, - |
| Gold (XAUUSDm) | F1 against F0 | tf 1D | 16 | 2/16 | 1/16 | 8/16 | 8/15 | **mixed** | 7/16, 6/16 | -1.26 vs -1.17 | 4.45 vs 3.45 | 6/16, 5/14 | 6/12, 7/12 |
| Gold (XAUUSDm) | ADX20 against F0 | tf 1D | 16 | 14/16 | 13/16 | 0/16 | 0/16 | **mixed** | 6/16, 7/16 | -0.37 vs -1.17 | 1.86 vs 3.45 | 2/16, 0/13 | 4/12, 4/12 |
| Gold (XAUUSDm) | D50 against F0 | tf 1D | 16 | 2/16 | 2/16 | 2/16 | 2/16 | **does not help** | 3/16, 3/16 | -0.99 vs -1.17 | 4.25 vs 3.45 | 2/16, 3/15 | 0/12, 0/12 |
| Gold (XAUUSDm) | E200-4H against F0 | tf 1H | 6 | 2/6 | 1/6 | 5/6 | 6/6 | **mixed** | 5/6, 5/6 | -2.95 vs 1.29 | 14.56 vs 9.49 | 3/6, 6/6 | 3/6, 1/6 |
| Gold (XAUUSDm) | E200-1D against F0 | tf 1H | 6 | 0/6 | 0/6 | 6/6 | 6/6 | **mixed** | 3/6, 4/6 | -5.51 vs 1.29 | 13.40 vs 9.49 | 2/6, 3/6 | -, - |
| Gold (XAUUSDm) | F2-1D against F0 | tf 1H | 6 | 0/6 | 0/6 | 4/6 | 5/6 | **mixed** | 2/6, 4/6 | -6.12 vs 1.29 | 11.91 vs 9.49 | 2/6, 2/6 | 1/6, 0/6 |
| Gold (XAUUSDm) | E200-1D against F0 | tf 4H | 6 | 1/6 | 1/6 | 4/6 | 5/6 | **mixed** | 4/6, 4/6 | 2.76 vs 6.49 | 13.82 vs 10.28 | 3/6, 3/6 | -, - |
| Gold (XAUUSDm) | O50 against F0 | tf 1H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.14 vs 6.61 | 9.26 vs 9.26 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | O50 against F0 | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.49 vs 0.49 | 11.89 vs 11.89 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | O50 against F0 | tf 1D | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.78 vs -1.78 | 0.39 vs 0.39 | 0/2, 0/1 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20GE against F0 | tf 4H | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.63 vs 0.19 | 14.51 vs 20.17 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | D50B against F0 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | D50C against F0 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | VOL against F0 | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | -6.57 vs 0.23 | 8.48 vs 11.45 | 0/2, 1/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VOL against F0 | tf 4H | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.41 vs 1.05 | 27.88 vs 31.88 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VOL against F0 | tf 1D | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 1/2, 1/2 | -1.12 vs -1.29 | 13.52 vs 13.52 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | E200 against F0 | tf 1H | 18 | 13/18 | 11/18 | 12/18 | 9/18 | **mixed** | 12/18, 11/18 | 7.04 vs 1.96 | 8.48 vs 11.37 | 5/14, 6/14 | -, - |
| BTC (BTCUSDm) | F1 against F0 | tf 1H | 16 | 15/16 | 13/16 | 11/16 | 8/16 | **mixed** | 13/16, 14/16 | 10.28 vs 3.77 | 4.03 vs 12.31 | 4/14, 6/14 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | tf 1H | 16 | 14/16 | 13/16 | 14/16 | 14/16 | **helps** | 13/16, 13/16 | 12.89 vs 3.77 | 12.30 vs 12.31 | 11/14, 12/14 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | tf 1H | 16 | 13/16 | 13/16 | 7/16 | 7/16 | **mixed** | 10/16, 7/16 | 3.79 vs 3.77 | 10.45 vs 12.31 | 3/14, 2/14 | -, - |
| BTC (BTCUSDm) | D50 against F0 | tf 1H | 16 | 15/16 | 14/16 | 12/16 | 12/16 | **helps** | 14/16, 14/16 | -1.53 vs 3.77 | 8.15 vs 12.31 | 8/14, 8/14 | -, - |
| BTC (BTCUSDm) | STH against F0 | tf 1H | 16 | 14/16 | 14/16 | 13/16 | 12/16 | **helps** | 14/16, 13/16 | 8.66 vs 3.77 | 11.78 vs 12.31 | 3/14, 3/14 | -, - |
| BTC (BTCUSDm) | E200 against F0 | tf 4H | 54 | 35/54 | 34/54 | 40/54 | 44/54 | **helps** | 46/54, 48/54 | -0.28 vs -0.22 | 3.73 vs 4.15 | 32/54, 30/54 | -, - |
| BTC (BTCUSDm) | F1 against F0 | tf 4H | 16 | 8/16 | 9/16 | 7/16 | 8/16 | **mixed** | 7/16, 8/16 | 3.77 vs 5.73 | 0.77 vs 10.53 | 12/16, 13/16 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | tf 4H | 16 | 3/16 | 2/16 | 10/16 | 12/16 | **mixed** | 3/16, 7/16 | 1.14 vs 5.73 | 6.44 vs 10.53 | 0/16, 0/16 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | tf 4H | 28 | 13/28 | 12/28 | 15/28 | 14/28 | **mixed** | 14/28, 12/28 | 3.41 vs 4.73 | 6.06 vs 8.61 | 11/28, 17/28 | -, - |
| BTC (BTCUSDm) | D50 against F0 | tf 4H | 24 | 15/24 | 17/24 | 10/24 | 13/24 | **mixed** | 12/24, 17/24 | 5.72 vs 6.02 | 4.40 vs 8.61 | 18/24, 19/24 | -, - |
| BTC (BTCUSDm) | STH against F0 | tf 4H | 16 | 8/16 | 7/16 | 9/16 | 11/16 | **mixed** | 8/16, 9/16 | 3.34 vs 5.73 | 5.54 vs 10.53 | 7/16, 9/16 | -, - |
| BTC (BTCUSDm) | E200 against F0 | tf 1D | 18 | 9/18 | 10/18 | 9/18 | 11/18 | **mixed** | 8/18, 12/18 | 0.10 vs 1.62 | 1.64 vs 1.53 | -, - | -, - |
| BTC (BTCUSDm) | F1 against F0 | tf 1D | 16 | 8/16 | 8/16 | 6/16 | 7/16 | **does not help** | 3/16, 5/16 | 0.53 vs 2.06 | 0.46 vs 1.45 | 2/12, 8/11 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | tf 1D | 16 | 3/16 | 3/16 | 2/16 | 2/16 | **does not help** | 2/16, 2/16 | -0.47 vs 2.06 | -0.36 vs 1.45 | 0/12, 0/11 | -, - |
| BTC (BTCUSDm) | D50 against F0 | tf 1D | 16 | 6/16 | 6/16 | 2/16 | 3/16 | **does not help** | 5/16, 5/16 | 2.20 vs 2.06 | 1.31 vs 1.45 | 0/12, 4/11 | -, - |
| BTC (BTCUSDm) | E200-4H against F0 | tf 1H | 6 | 6/6 | 6/6 | 6/6 | 5/6 | **helps** | 6/6, 5/6 | -0.28 vs -2.94 | 1.26 vs 8.28 | 4/6, 5/6 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | tf 1H | 6 | 4/6 | 5/6 | 6/6 | 5/6 | **helps** | 6/6, 4/6 | -1.06 vs -2.94 | 3.58 vs 8.28 | -, - | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | tf 1H | 6 | 4/6 | 3/6 | 4/6 | 3/6 | **mixed** | 5/6, 1/6 | -0.32 vs -2.94 | -1.26 vs 8.28 | 2/6, 3/6 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | tf 4H | 6 | 5/6 | 6/6 | 4/6 | 4/6 | **helps** | 4/6, 5/6 | 9.82 vs 6.24 | 8.50 vs 12.79 | -, - | -, - |
| BTC (BTCUSDm) | O50 against F0 | tf 1H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 9.82 vs 10.38 | 22.93 vs 22.93 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | O50 against F0 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 17.05 vs 17.05 | 11.49 vs 11.13 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | O50 against F0 | tf 1D | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.70 vs 0.70 | 1.55 vs 1.55 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | ADX20GE against F0 | tf 4H | 2 | 0/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 8.13 vs 17.96 | 4.04 vs 7.80 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | D50B against F0 | tf 4H | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | D50C against F0 | tf 4H | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 1H | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 1/2 | 18.73 vs 16.62 | 11.37 vs 12.93 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 4H | 2 | 0/2 | 1/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 6.93 vs 18.30 | 9.12 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 1D | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 9.98 vs 9.64 | -1.34 vs -1.51 | -, - | -, - |
| Gold (XAUUSDm) | E200 against F0 | script ST | 14 | 3/14 | 3/14 | 11/14 | 13/14 | **mixed** | 10/14, 13/14 | -1.04 vs 0.49 | 9.09 vs 8.88 | 5/14, 6/14 | 2/12, 2/12 |
| Gold (XAUUSDm) | F1 against F0 | script ST | 6 | 3/6 | 2/6 | 6/6 | 6/6 | **mixed** | 5/6, 5/6 | -1.07 vs -1.30 | 8.60 vs 7.05 | 1/6, 1/6 | 2/6, 2/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script ST | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -0.18 vs -4.34 | 19.71 vs -2.21 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script ST | 6 | 5/6 | 3/6 | 0/6 | 0/6 | **mixed** | 1/6, 1/6 | -0.46 vs -1.30 | 2.69 vs 7.05 | 2/6, 2/6 | 3/6, 3/6 |
| Gold (XAUUSDm) | D50 against F0 | script ST | 6 | 4/6 | 3/6 | 5/6 | 5/6 | **mixed** | 6/6, 6/6 | -0.95 vs -1.30 | 10.98 vs 7.05 | 3/6, 5/6 | 1/6, 1/6 |
| Gold (XAUUSDm) | STH against F0 | script ST | 4 | 2/4 | 2/4 | 3/4 | 4/4 | **mixed** | 2/4, 4/4 | -1.15 vs -1.34 | 8.29 vs 8.92 | 2/4, 2/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script ST | 4 | 1/4 | 1/4 | 2/4 | 2/4 | **does not help** | 2/4, 2/4 | -3.79 vs -1.34 | 11.08 vs 8.92 | 1/4, 1/4 | 1/4, 0/4 |
| Gold (XAUUSDm) | E200-4H against F0 | script ST | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -2.84 vs -4.34 | 13.76 vs -2.21 | 1/2, 2/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | E200-1D against F0 | script ST | 4 | 1/4 | 1/4 | 3/4 | 3/4 | **mixed** | 2/4, 2/4 | -2.95 vs -1.34 | 11.12 vs 8.92 | 1/4, 2/4 | -, - |
| Gold (XAUUSDm) | E200 against F0 | script PPST | 14 | 4/14 | 8/14 | 12/14 | 12/14 | **mixed** | 12/14, 12/14 | 2.91 vs 4.16 | 9.11 vs 7.63 | 11/14, 10/14 | 1/12, 2/12 |
| Gold (XAUUSDm) | F1 against F0 | script PPST | 6 | 1/6 | 2/6 | 5/6 | 5/6 | **mixed** | 6/6, 6/6 | -0.68 vs 2.00 | 9.72 vs 10.14 | 4/6, 4/6 | 4/6, 2/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -7.95 vs 1.93 | 13.47 vs 0.63 | 0/2, 0/2 | 1/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script PPST | 6 | 3/6 | 5/6 | 0/6 | 0/6 | **mixed** | 0/6, 0/6 | 2.32 vs 2.00 | -0.30 vs 10.14 | 4/6, 2/6 | 3/6, 5/6 |
| Gold (XAUUSDm) | D50 against F0 | script PPST | 6 | 0/6 | 0/6 | 4/6 | 4/6 | **mixed** | 3/6, 4/6 | -0.85 vs 2.00 | 10.40 vs 10.14 | 1/6, 2/6 | 0/6, 0/6 |
| Gold (XAUUSDm) | STH against F0 | script PPST | 4 | 1/4 | 2/4 | 2/4 | 3/4 | **mixed** | 2/4, 3/4 | 2.40 vs 5.06 | 8.23 vs 8.84 | 2/4, 1/4 | 2/4, 1/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script PPST | 4 | 0/4 | 0/4 | 3/4 | 4/4 | **mixed** | 2/4, 2/4 | -1.52 vs 5.06 | 10.83 vs 8.84 | 2/4, 2/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | E200-4H against F0 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -7.38 vs 1.93 | 7.58 vs 0.63 | 1/2, 2/2 | 1/2, 0/2 |
| Gold (XAUUSDm) | E200-1D against F0 | script PPST | 4 | 0/4 | 0/4 | 3/4 | 4/4 | **mixed** | 2/4, 2/4 | -1.71 vs 5.06 | 12.09 vs 8.84 | 2/4, 2/4 | -, - |
| Gold (XAUUSDm) | E200 against F0 | script RMI | 6 | 2/6 | 1/6 | 3/6 | 3/6 | **does not help** | 2/6, 3/6 | 0.65 vs 0.49 | 3.76 vs 7.79 | 5/6, 4/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | F1 against F0 | script RMI | 6 | 2/6 | 2/6 | 3/6 | 3/5 | **mixed** | 3/6, 3/6 | 1.32 vs 0.49 | 3.78 vs 7.79 | 2/6, 2/4 | 2/6, 1/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script RMI | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | -2.96 vs 6.61 | 10.40 vs 9.26 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script RMI | 12 | 4/12 | 4/12 | 0/12 | 0/12 | **does not help** | 1/12, 1/12 | -1.34 vs 0.49 | 0.58 vs 5.90 | 8/12, 8/11 | 11/12, 11/12 |
| Gold (XAUUSDm) | D50 against F0 | script RMI | 6 | 2/6 | 2/6 | 3/6 | 4/6 | **mixed** | 1/6, 2/6 | -0.04 vs 0.49 | 5.83 vs 7.79 | 2/6, 2/5 | 0/6, 0/6 |
| Gold (XAUUSDm) | STH against F0 | script RMI | 4 | 2/4 | 3/4 | 4/4 | 4/4 | **mixed** | 4/4, 4/4 | 3.81 vs 2.54 | 7.38 vs 11.83 | 2/4, 4/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script RMI | 2 | 1/2 | 1/2 | 1/2 | 2/2 | **mixed** | 1/2, 2/2 | -0.09 vs 0.49 | 12.28 vs 11.89 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | O50 against F0 | script RMI | 6 | 2/6 | 2/6 | 0/6 | 0/6 | **does not help** | 2/6, 2/6 | 0.49 vs 0.49 | 7.79 vs 7.79 | 0/6, 0/5 | 0/6, 0/6 |
| Gold (XAUUSDm) | ADX20GE against F0 | script RMI | 1 | 0/1 | 0/1 | 0/1 | 0/1 | **does not help** | 0/1, 0/1 | -3.45 vs 0.28 | 0.52 vs 10.36 | 1/1, 1/1 | 1/1, 1/1 |
| Gold (XAUUSDm) | E200 against F0 | script PS | 12 | 8/12 | 8/12 | 6/12 | 7/12 | **mixed** | 6/12, 8/12 | 0.15 vs 0.27 | 6.14 vs 6.48 | 8/12, 8/12 | 5/10, 5/10 |
| Gold (XAUUSDm) | F1 against F0 | script PS | 6 | 3/6 | 3/6 | 6/6 | 6/6 | **mixed** | 5/6, 5/6 | 0.56 vs 1.79 | 6.73 vs 5.00 | 2/6, 2/6 | 1/4, 1/4 |
| Gold (XAUUSDm) | F2-4H against F0 | script PS | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 2.01 vs 5.27 | 14.75 vs 5.52 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script PS | 6 | 4/6 | 4/6 | 0/6 | 0/6 | **mixed** | 0/6, 1/6 | 2.25 vs 1.79 | -0.52 vs 5.00 | 3/6, 1/4 | 3/4, 3/4 |
| Gold (XAUUSDm) | D50 against F0 | script PS | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 3/6, 3/6 | 1.79 vs 1.79 | 6.89 vs 5.00 | 2/6, 3/6 | 1/4, 1/4 |
| Gold (XAUUSDm) | STH against F0 | script PS | 4 | 1/4 | 1/4 | 2/4 | 1/4 | **does not help** | 0/4, 0/4 | 1.76 vs 2.27 | 2.95 vs 7.12 | 2/4, 2/4 | 3/4, 3/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script PS | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.80 vs 0.11 | 6.53 vs 7.12 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | E200 against F0 | script PMAX | 6 | 2/6 | 3/6 | 5/6 | 5/6 | **mixed** | 5/6, 5/6 | 3.63 vs 4.86 | 16.07 vs 13.38 | 4/6, 3/6 | 0/4, 0/4 |
| Gold (XAUUSDm) | F1 against F0 | script PMAX | 6 | 1/6 | 0/6 | 5/6 | 6/6 | **mixed** | 4/6, 6/6 | 0.97 vs 4.86 | 10.21 vs 13.38 | 5/6, 5/6 | 3/6, 3/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 2/2 | -4.60 vs 4.86 | 21.90 vs 18.06 | 1/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script PMAX | 6 | 2/6 | 3/6 | 0/6 | 0/6 | **does not help** | 1/6, 1/6 | 1.97 vs 4.86 | 7.53 vs 13.38 | 4/6, 4/6 | 4/6, 4/6 |
| Gold (XAUUSDm) | D50 against F0 | script PMAX | 14 | 0/14 | 0/14 | 11/14 | 12/14 | **mixed** | 11/14, 12/14 | 0.59 vs 3.74 | 10.09 vs 9.40 | 11/14, 11/14 | 0/14, 0/14 |
| Gold (XAUUSDm) | STH against F0 | script PMAX | 4 | 0/4 | 0/4 | 2/4 | 4/4 | **mixed** | 1/4, 3/4 | -1.78 vs 7.82 | 11.39 vs 16.93 | 3/4, 4/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script PMAX | 4 | 0/4 | 0/4 | 3/4 | 4/4 | **mixed** | 1/4, 4/4 | 1.06 vs 7.82 | 18.43 vs 16.93 | 2/4, 2/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | E200-4H against F0 | script PMAX | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 1/2, 1/2 | -2.43 vs 4.86 | 18.53 vs 18.06 | 1/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | E200-1D against F0 | script PMAX | 4 | 0/4 | 0/4 | 4/4 | 4/4 | **mixed** | 3/4, 4/4 | 0.46 vs 7.82 | 18.80 vs 16.93 | 2/4, 2/4 | -, - |
| Gold (XAUUSDm) | D50B against F0 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | D50C against F0 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.76 vs 9.20 | 10.63 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | E200 against F0 | script SMB | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | -0.00 vs -0.17 | 16.81 vs 16.63 | 1/6, 1/6 | 4/4, 4/4 |
| Gold (XAUUSDm) | F1 against F0 | script SMB | 6 | 2/6 | 3/6 | 3/6 | 2/6 | **does not help** | 3/6, 3/6 | 0.01 vs -0.17 | 16.94 vs 16.63 | 1/6, 1/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | F2-4H against F0 | script SMB | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -4.29 vs 0.23 | 18.14 vs 11.45 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script SMB | 12 | 12/12 | 12/12 | 4/12 | 4/12 | **mixed** | 6/12, 8/12 | 2.82 vs 0.93 | 12.85 vs 13.52 | 8/12, 10/12 | 7/10, 7/10 |
| Gold (XAUUSDm) | D50 against F0 | script SMB | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 3/6, 3/6 | -1.29 vs -0.17 | 18.21 vs 16.63 | 2/6, 2/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | STH against F0 | script SMB | 4 | 1/4 | 0/4 | 1/4 | 2/4 | **does not help** | 0/4, 1/4 | -1.96 vs 1.05 | 20.24 vs 24.68 | 0/4, 0/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | -0.60 vs 1.05 | 33.05 vs 31.88 | 1/2, 1/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VOL against F0 | script SMB | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 1/6, 1/6 | -1.24 vs -0.17 | 14.62 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| Gold (XAUUSDm) | ADX20GE against F0 | script SMB | 1 | 1/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | 0.18 vs 0.11 | 28.49 vs 29.97 | 1/1, 1/1 | 0/1, 0/1 |
| Gold (XAUUSDm) | E200 against F0 | script VST | 18 | 2/18 | 1/18 | 7/18 | 7/18 | **does not help** | 8/18, 8/18 | -0.51 vs -0.36 | 5.75 vs 5.28 | 10/18, 10/18 | 2/14, 2/14 |
| Gold (XAUUSDm) | F1 against F0 | script VST | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | -2.04 vs -2.21 | 11.50 vs 10.90 | 2/6, 2/6 | 2/6, 2/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script VST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -4.02 vs -4.67 | 14.33 vs 10.90 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script VST | 6 | 5/6 | 5/6 | 1/6 | 1/6 | **mixed** | 2/6, 2/6 | -1.53 vs -2.21 | 4.57 vs 10.90 | 2/6, 2/6 | 3/6, 3/6 |
| Gold (XAUUSDm) | D50 against F0 | script VST | 6 | 3/6 | 3/6 | 3/6 | 3/6 | **does not help** | 4/6, 4/6 | -2.61 vs -2.21 | 14.43 vs 10.90 | 3/6, 3/6 | 0/6, 0/6 |
| Gold (XAUUSDm) | STH against F0 | script VST | 4 | 4/4 | 2/4 | 2/4 | 2/4 | **mixed** | 3/4, 3/4 | -3.53 vs -4.21 | 15.85 vs 15.31 | 2/4, 2/4 | 3/4, 4/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script VST | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | -2.32 vs -4.21 | 17.99 vs 17.48 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | E200 against F0 | script AT | 14 | 3/14 | 7/14 | 9/14 | 11/14 | **mixed** | 8/14, 11/14 | 0.40 vs 1.42 | 7.90 vs 3.81 | 6/14, 6/14 | 5/12, 3/12 |
| Gold (XAUUSDm) | F1 against F0 | script AT | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** | 3/6, 3/6 | -0.65 vs -0.78 | 8.78 vs 2.29 | 1/6, 2/6 | 2/6, 4/6 |
| Gold (XAUUSDm) | F2-4H against F0 | script AT | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -0.72 vs -5.17 | 19.50 vs 10.92 | 1/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | ADX20 against F0 | script AT | 6 | 5/6 | 4/6 | 0/6 | 0/6 | **mixed** | 1/6, 1/6 | 0.23 vs -0.78 | 1.44 vs 2.29 | 3/6, 3/6 | 4/6, 3/6 |
| Gold (XAUUSDm) | D50 against F0 | script AT | 6 | 2/6 | 2/6 | 5/6 | 5/6 | **mixed** | 5/6, 5/6 | -0.05 vs -0.78 | 10.00 vs 2.29 | 4/6, 4/6 | 2/6, 0/6 |
| Gold (XAUUSDm) | STH against F0 | script AT | 4 | 1/4 | 0/4 | 3/4 | 3/4 | **mixed** | 2/4, 3/4 | -0.90 vs -0.21 | 7.35 vs 4.80 | 2/4, 2/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | F2-1D against F0 | script AT | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.08 vs 2.50 | 9.73 vs 4.80 | 1/2, 1/2 | 0/2, 0/2 |
| BTC (BTCUSDm) | E200 against F0 | script ST | 14 | 8/14 | 9/14 | 12/14 | 12/14 | **helps** | 11/14, 13/14 | 0.10 vs 1.81 | 6.46 vs 6.09 | 7/12, 6/12 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script ST | 6 | 3/6 | 4/6 | 2/6 | 1/6 | **mixed** | 3/6, 3/6 | 2.70 vs 6.24 | 0.79 vs 9.47 | 4/6, 6/6 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script ST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 13.12 vs 9.24 | 12.81 vs 15.16 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script ST | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 3/6, 3/6 | 2.58 vs 6.24 | 2.84 vs 9.47 | 1/6, 0/6 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script ST | 6 | 6/6 | 6/6 | 4/6 | 4/6 | **helps** | 5/6, 6/6 | 2.49 vs 6.24 | 3.47 vs 9.47 | 4/6, 6/6 | -, - |
| BTC (BTCUSDm) | STH against F0 | script ST | 4 | 2/4 | 2/4 | 4/4 | 4/4 | **mixed** | 3/4, 3/4 | 9.10 vs 7.49 | 8.53 vs 10.34 | 3/4, 2/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script ST | 4 | 2/4 | 2/4 | 2/4 | 2/4 | **does not help** | 2/4, 1/4 | 2.03 vs 7.49 | 4.98 vs 10.34 | 1/4, 1/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F0 | script ST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 4.30 vs 9.24 | 14.27 vs 15.16 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | script ST | 4 | 3/4 | 4/4 | 4/4 | 3/4 | **helps** | 4/4, 4/4 | 6.40 vs 7.49 | 7.96 vs 10.34 | -, - | -, - |
| BTC (BTCUSDm) | E200 against F0 | script PPST | 14 | 11/14 | 11/14 | 9/14 | 10/14 | **helps** | 13/14, 14/14 | 0.63 vs 1.14 | 2.45 vs 3.18 | 7/12, 9/12 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script PPST | 6 | 5/6 | 5/6 | 4/6 | 4/6 | **helps** | 4/6, 4/6 | 0.30 vs 0.22 | -0.65 vs -0.04 | 2/6, 4/6 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script PPST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 1.08 vs -10.83 | -0.69 vs -13.52 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script PPST | 6 | 3/6 | 3/6 | 3/6 | 3/6 | **does not help** | 4/6, 2/6 | -0.37 vs 0.22 | -1.62 vs -0.04 | 0/6, 1/6 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script PPST | 6 | 3/6 | 3/6 | 2/6 | 4/6 | **mixed** | 3/6, 4/6 | 0.22 vs 0.22 | -0.04 vs -0.04 | 3/6, 3/6 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PPST | 4 | 2/4 | 2/4 | 2/4 | 4/4 | **mixed** | 3/4, 3/4 | 1.84 vs -1.04 | 3.42 vs 3.19 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script PPST | 4 | 1/4 | 0/4 | 3/4 | 3/4 | **mixed** | 2/4, 1/4 | -0.69 vs -1.04 | 1.64 vs 3.19 | 1/4, 1/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F0 | script PPST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -0.28 vs -10.83 | -2.96 vs -13.52 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | script PPST | 4 | 3/4 | 4/4 | 3/4 | 3/4 | **helps** | 3/4, 3/4 | 3.41 vs -1.04 | 3.59 vs 3.19 | -, - | -, - |
| BTC (BTCUSDm) | E200 against F0 | script RMI | 6 | 4/6 | 4/6 | 2/6 | 2/6 | **mixed** | 3/6, 3/6 | 8.11 vs 9.86 | 1.65 vs 11.13 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script RMI | 6 | 4/6 | 3/6 | 1/6 | 2/6 | **mixed** | 1/6, 3/6 | 8.00 vs 9.86 | 0.42 vs 11.13 | 2/6, 3/6 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script RMI | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 23.16 vs 10.38 | 11.95 vs 22.93 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script RMI | 12 | 6/12 | 6/12 | 3/12 | 3/12 | **does not help** | 4/12, 3/12 | -0.08 vs 1.96 | 6.64 vs 8.82 | 3/12, 7/12 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script RMI | 6 | 6/6 | 6/6 | 3/6 | 4/6 | **mixed** | 6/6, 6/6 | 4.90 vs 9.86 | 5.76 vs 11.13 | 3/6, 3/6 | -, - |
| BTC (BTCUSDm) | STH against F0 | script RMI | 4 | 3/4 | 3/4 | 2/4 | 2/4 | **mixed** | 2/4, 2/4 | 8.87 vs 17.04 | 6.14 vs 16.36 | 2/4, 3/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script RMI | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 1.32 vs 17.05 | 4.81 vs 11.13 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | O50 against F0 | script RMI | 6 | 0/6 | 0/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 9.58 vs 9.86 | 11.49 vs 11.13 | 2/6, 2/6 | -, - |
| BTC (BTCUSDm) | ADX20GE against F0 | script RMI | 1 | 0/1 | 0/1 | 1/1 | 1/1 | **mixed** | 1/1, 1/1 | 7.64 vs 16.52 | 9.48 vs 10.79 | 0/1, 1/1 | -, - |
| BTC (BTCUSDm) | E200 against F0 | script PS | 12 | 11/12 | 9/12 | 7/12 | 8/12 | **helps** | 9/12, 9/12 | -1.63 vs -3.70 | 3.48 vs 3.70 | 3/10, 4/10 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script PS | 6 | 5/6 | 5/6 | 1/6 | 1/6 | **mixed** | 1/6, 2/6 | 0.07 vs -1.38 | -0.25 vs 3.44 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script PS | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 34.05 vs 41.52 | 23.86 vs 28.83 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script PS | 6 | 4/6 | 1/6 | 2/6 | 2/6 | **mixed** | 2/6, 1/6 | -1.61 vs -1.38 | 4.15 vs 3.44 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script PS | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | 1.76 vs -1.38 | 4.40 vs 3.44 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PS | 4 | 4/4 | 3/4 | 1/4 | 1/4 | **mixed** | 3/4, 2/4 | 14.64 vs 17.42 | 8.77 vs 15.00 | 1/4, 1/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script PS | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -4.58 vs -3.70 | 5.78 vs 2.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | E200 against F0 | script PMAX | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 4/6, 3/6 | 2.01 vs 4.12 | 1.20 vs 9.64 | 4/4, 4/4 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script PMAX | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** | 3/6, 3/6 | 4.88 vs 4.12 | 0.18 vs 9.64 | 5/6, 6/6 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script PMAX | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -2.75 vs -2.94 | 1.64 vs 9.64 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script PMAX | 6 | 1/6 | 2/6 | 4/6 | 4/6 | **mixed** | 2/6, 3/6 | 3.68 vs 4.12 | 13.98 vs 9.64 | 4/6, 4/6 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script PMAX | 14 | 7/14 | 8/14 | 3/14 | 4/14 | **mixed** | 3/14, 6/14 | 4.68 vs 5.59 | 3.44 vs 5.81 | 9/14, 9/14 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PMAX | 4 | 2/4 | 3/4 | 2/4 | 1/4 | **mixed** | 2/4, 2/4 | 5.78 vs 2.33 | 3.03 vs 13.84 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script PMAX | 4 | 1/4 | 1/4 | 2/4 | 2/4 | **does not help** | 1/4, 1/4 | 3.17 vs 2.33 | 3.89 vs 13.84 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F0 | script PMAX | 2 | 2/2 | 2/2 | 2/2 | 1/2 | **mixed** | 2/2, 1/2 | -3.69 vs -2.94 | 1.26 vs 9.64 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F0 | script PMAX | 4 | 3/4 | 3/4 | 3/4 | 3/4 | **helps** | 3/4, 2/4 | 5.35 vs 2.33 | 7.38 vs 13.84 | -, - | -, - |
| BTC (BTCUSDm) | D50B against F0 | script PMAX | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | D50C against F0 | script PMAX | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 5.87 vs 7.27 | 12.76 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | E200 against F0 | script SMB | 6 | 1/6 | 1/6 | 6/6 | 5/6 | **mixed** | 3/6, 3/6 | 12.62 vs 14.39 | 8.27 vs 8.14 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script SMB | 6 | 3/6 | 2/6 | 6/6 | 6/6 | **mixed** | 4/6, 4/6 | 14.57 vs 14.39 | 9.52 vs 8.14 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script SMB | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 15.83 vs 16.62 | 13.11 vs 12.93 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script SMB | 12 | 7/12 | 8/12 | 6/12 | 5/12 | **mixed** | 5/12, 4/12 | 8.42 vs 10.87 | 0.77 vs 3.73 | 6/10, 6/10 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script SMB | 6 | 2/6 | 3/6 | 4/6 | 4/6 | **mixed** | 4/6, 4/6 | 9.64 vs 14.39 | 10.53 vs 8.14 | 3/4, 3/4 | -, - |
| BTC (BTCUSDm) | STH against F0 | script SMB | 4 | 2/4 | 2/4 | 3/4 | 3/4 | **mixed** | 2/4, 3/4 | 11.34 vs 18.30 | 12.93 vs 11.58 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 1.76 vs 18.30 | 4.30 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | script SMB | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** | 5/6, 4/6 | 9.98 vs 14.39 | 7.90 vs 8.14 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | ADX20GE against F0 | script SMB | 1 | 0/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | 8.62 vs 19.40 | -1.41 vs 4.81 | 1/1, 1/1 | -, - |
| BTC (BTCUSDm) | E200 against F0 | script VST | 18 | 6/18 | 5/18 | 11/18 | 13/18 | **mixed** | 10/18, 12/18 | -0.33 vs -0.31 | 0.95 vs 0.46 | 3/10, 3/10 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script VST | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** | 3/6, 3/6 | 1.54 vs 1.54 | 0.33 vs 0.18 | 0/4, 0/3 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script VST | 2 | 2/2 | 1/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | -6.60 vs -10.28 | 7.76 vs 13.14 | -, - | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script VST | 6 | 2/6 | 2/6 | 1/6 | 2/6 | **does not help** | 2/6, 2/6 | 1.04 vs 1.54 | 0.18 vs 0.18 | 0/4, 0/3 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script VST | 6 | 2/6 | 1/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 1.55 vs 1.54 | 0.18 vs 0.18 | 0/4, 0/3 | -, - |
| BTC (BTCUSDm) | STH against F0 | script VST | 4 | 4/4 | 4/4 | 4/4 | 4/4 | **helps** | 4/4, 4/4 | -2.10 vs -4.07 | 7.49 vs 5.42 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script VST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | 0.72 vs 2.68 | -0.20 vs -1.92 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | E200 against F0 | script AT | 14 | 13/14 | 13/14 | 12/14 | 12/14 | **helps** | 13/14, 14/14 | -0.64 vs -0.97 | 5.11 vs 3.99 | 9/12, 6/12 | -, - |
| BTC (BTCUSDm) | F1 against F0 | script AT | 6 | 4/6 | 4/6 | 5/6 | 4/6 | **helps** | 4/6, 5/6 | 1.72 vs 3.18 | 4.48 vs 6.38 | 3/6, 5/6 | -, - |
| BTC (BTCUSDm) | F2-4H against F0 | script AT | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 12.42 vs 2.54 | 17.33 vs 5.15 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | ADX20 against F0 | script AT | 6 | 4/6 | 4/6 | 3/6 | 2/6 | **mixed** | 4/6, 3/6 | 1.07 vs 3.18 | -0.05 vs 6.38 | 0/6, 1/6 | -, - |
| BTC (BTCUSDm) | D50 against F0 | script AT | 6 | 6/6 | 6/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | 1.43 vs 3.18 | 4.00 vs 6.38 | 4/6, 6/6 | -, - |
| BTC (BTCUSDm) | STH against F0 | script AT | 4 | 3/4 | 2/4 | 4/4 | 4/4 | **mixed** | 3/4, 3/4 | 1.09 vs 1.37 | 10.51 vs 8.66 | 2/4, 3/4 | -, - |
| BTC (BTCUSDm) | F2-1D against F0 | script AT | 2 | 1/2 | 1/2 | 1/2 | 2/2 | **mixed** | 0/2, 2/2 | -1.75 vs -0.85 | 7.06 vs 10.60 | 0/2, 0/2 | -, - |

## 4. The EMA against the SMA (C1) (7.12)

The question: does the EMA do better than the SMA? (C1)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | E200 against F1 | all | 48 | 17/48 | 17/48 | 15/48 | 14/47 | **does not help** | 18/48, 18/48 | -0.10 vs -0.48 | 10.09 vs 9.78 | 18/48, 19/46 | 17/32, 18/32 |
| Gold (XAUUSDm) | E200-4H against F2-4H | all | 6 | 3/6 | 3/6 | 0/6 | 0/6 | **does not help** | 0/6, 0/6 | -2.95 vs -4.30 | 14.56 vs 18.87 | 5/6, 4/6 | 3/6, 3/6 |
| Gold (XAUUSDm) | E200-1D against F2-1D | all | 12 | 8/12 | 8/12 | 7/12 | 6/12 | **mixed** | 9/12, 9/12 | -1.46 vs -0.86 | 13.82 vs 13.10 | 9/12, 9/12 | -, - |
| BTC (BTCUSDm) | E200 against F1 | all | 48 | 23/48 | 21/48 | 26/48 | 26/48 | **mixed** | 25/48, 24/48 | 2.77 vs 2.38 | 2.97 vs 0.53 | 14/30, 12/30 | -, - |
| BTC (BTCUSDm) | E200-4H against F2-4H | all | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 1/6, 2/6 | -0.28 vs 1.08 | 1.26 vs 1.64 | 2/6, 3/6 | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | all | 12 | 10/12 | 10/12 | 9/12 | 9/12 | **the EMA does better than the SMA** | 12/12, 12/12 | 6.40 vs 1.53 | 6.96 vs 4.60 | -, - | -, - |
| Gold (XAUUSDm) | E200 against F1 | tf 1H | 16 | 6/16 | 6/16 | 7/16 | 6/16 | **does not help** | 7/16, 6/16 | 0.85 vs 0.09 | 8.09 vs 9.65 | 10/16, 11/16 | 3/16, 4/16 |
| Gold (XAUUSDm) | E200 against F1 | tf 4H | 16 | 6/16 | 7/16 | 8/16 | 8/16 | **does not help** | 8/16, 8/16 | 0.46 vs 0.56 | 12.94 vs 11.60 | 6/16, 6/16 | 14/16, 14/16 |
| Gold (XAUUSDm) | E200 against F1 | tf 1D | 16 | 5/16 | 4/16 | 0/16 | 0/15 | **does not help** | 3/16, 4/16 | -1.11 vs -1.26 | 4.25 vs 4.45 | 2/16, 2/14 | -, - |
| Gold (XAUUSDm) | E200-4H against F2-4H | tf 1H | 6 | 3/6 | 3/6 | 0/6 | 0/6 | **does not help** | 0/6, 0/6 | -2.95 vs -4.30 | 14.56 vs 18.87 | 5/6, 4/6 | 3/6, 3/6 |
| Gold (XAUUSDm) | E200-1D against F2-1D | tf 1H | 6 | 3/6 | 2/6 | 6/6 | 5/6 | **mixed** | 6/6, 6/6 | -5.51 vs -6.12 | 13.40 vs 11.91 | 5/6, 5/6 | -, - |
| Gold (XAUUSDm) | E200-1D against F2-1D | tf 4H | 6 | 5/6 | 6/6 | 1/6 | 1/6 | **mixed** | 3/6, 3/6 | 2.76 vs 2.02 | 13.82 vs 13.82 | 4/6, 4/6 | -, - |
| BTC (BTCUSDm) | E200 against F1 | tf 1H | 16 | 5/16 | 5/16 | 6/16 | 6/16 | **does not help** | 4/16, 3/16 | 8.96 vs 10.28 | 7.80 vs 4.03 | 10/14, 9/14 | -, - |
| BTC (BTCUSDm) | E200 against F1 | tf 4H | 16 | 12/16 | 10/16 | 13/16 | 13/16 | **the EMA does better than the SMA** | 13/16, 13/16 | 4.08 vs 3.77 | 5.46 vs 0.77 | 4/16, 3/16 | -, - |
| BTC (BTCUSDm) | E200 against F1 | tf 1D | 16 | 6/16 | 6/16 | 7/16 | 7/16 | **does not help** | 8/16, 8/16 | 0.27 vs 0.53 | 1.56 vs 0.46 | -, - | -, - |
| BTC (BTCUSDm) | E200-4H against F2-4H | tf 1H | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 1/6, 2/6 | -0.28 vs 1.08 | 1.26 vs 1.64 | 2/6, 3/6 | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | tf 1H | 6 | 4/6 | 4/6 | 6/6 | 6/6 | **the EMA does better than the SMA** | 6/6, 6/6 | -1.06 vs -0.32 | 3.58 vs -1.26 | -, - | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | tf 4H | 6 | 6/6 | 6/6 | 3/6 | 3/6 | **mixed** | 6/6, 6/6 | 9.82 vs 1.90 | 8.50 vs 8.08 | -, - | -, - |
| Gold (XAUUSDm) | E200 against F1 | script ST | 6 | 0/6 | 0/6 | 0/6 | 0/6 | **does not help** | 0/6, 0/6 | -2.05 vs -1.07 | 7.91 vs 8.60 | 4/6, 4/6 | 3/4, 3/4 |
| Gold (XAUUSDm) | E200-4H against F2-4H | script ST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -2.84 vs -0.18 | 13.76 vs 19.71 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | E200-1D against F2-1D | script ST | 4 | 3/4 | 3/4 | 2/4 | 2/4 | **mixed** | 2/4, 2/4 | -2.95 vs -3.79 | 11.12 vs 11.08 | 3/4, 3/4 | -, - |
| Gold (XAUUSDm) | E200 against F1 | script PPST | 6 | 2/6 | 3/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 0.67 vs -0.68 | 10.42 vs 9.72 | 0/6, 1/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | E200-4H against F2-4H | script PPST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -7.38 vs -7.95 | 7.58 vs 13.47 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | E200-1D against F2-1D | script PPST | 4 | 2/4 | 2/4 | 2/4 | 2/4 | **does not help** | 3/4, 3/4 | -1.71 vs -1.52 | 12.09 vs 10.83 | 4/4, 4/4 | -, - |
| Gold (XAUUSDm) | E200 against F1 | script RMI | 6 | 1/6 | 1/6 | 4/6 | 4/5 | **mixed** | 3/6, 4/6 | 0.65 vs 1.32 | 3.76 vs 3.78 | 4/6, 4/4 | 2/4, 3/4 |
| Gold (XAUUSDm) | E200 against F1 | script PS | 6 | 1/6 | 1/6 | 1/6 | 1/6 | **does not help** | 1/6, 1/6 | 0.68 vs 0.56 | 6.40 vs 6.73 | 2/6, 2/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | E200 against F1 | script PMAX | 6 | 5/6 | 5/6 | 4/6 | 3/6 | **mixed** | 4/6, 3/6 | 3.63 vs 0.97 | 16.07 vs 10.21 | 0/6, 0/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | E200-4H against F2-4H | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | -2.43 vs -4.60 | 18.53 vs 21.90 | 1/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | E200-1D against F2-1D | script PMAX | 4 | 3/4 | 3/4 | 3/4 | 2/4 | **mixed** | 4/4, 4/4 | 0.46 vs 1.06 | 18.80 vs 18.43 | 2/4, 2/4 | -, - |
| Gold (XAUUSDm) | E200 against F1 | script SMB | 6 | 2/6 | 2/6 | 1/6 | 1/6 | **does not help** | 2/6, 2/6 | -0.00 vs 0.01 | 16.81 vs 16.94 | 2/6, 2/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | E200 against F1 | script VST | 6 | 1/6 | 0/6 | 0/6 | 0/6 | **does not help** | 1/6, 1/6 | -2.15 vs -2.04 | 11.12 vs 11.50 | 2/6, 2/6 | 0/4, 0/4 |
| Gold (XAUUSDm) | E200 against F1 | script AT | 6 | 5/6 | 5/6 | 3/6 | 3/6 | **mixed** | 5/6, 5/6 | 0.16 vs -0.65 | 10.05 vs 8.78 | 4/6, 4/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | E200 against F1 | script ST | 6 | 5/6 | 5/6 | 6/6 | 6/6 | **the EMA does better than the SMA** | 6/6, 6/6 | 3.76 vs 2.70 | 7.23 vs 0.79 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F2-4H | script ST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 4.30 vs 13.12 | 14.27 vs 12.81 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | script ST | 4 | 4/4 | 4/4 | 3/4 | 3/4 | **the EMA does better than the SMA** | 4/4, 4/4 | 6.40 vs 2.03 | 7.96 vs 4.98 | -, - | -, - |
| BTC (BTCUSDm) | E200 against F1 | script PPST | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** | 2/6, 2/6 | -0.21 vs 0.30 | -0.35 vs -0.65 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F2-4H | script PPST | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 1/2 | -0.28 vs 1.08 | -2.96 vs -0.69 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | script PPST | 4 | 4/4 | 4/4 | 2/4 | 2/4 | **mixed** | 4/4, 4/4 | 3.41 vs -0.69 | 3.59 vs 1.64 | -, - | -, - |
| BTC (BTCUSDm) | E200 against F1 | script RMI | 6 | 3/6 | 2/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 8.11 vs 8.00 | 1.65 vs 0.42 | 1/4, 1/4 | -, - |
| BTC (BTCUSDm) | E200 against F1 | script PS | 6 | 4/6 | 4/6 | 5/6 | 6/6 | **the EMA does better than the SMA** | 4/6, 4/6 | 1.08 vs 0.07 | 2.80 vs -0.25 | 2/4, 1/4 | -, - |
| BTC (BTCUSDm) | E200 against F1 | script PMAX | 6 | 2/6 | 1/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | 2.01 vs 4.88 | 1.20 vs 0.18 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | E200-4H against F2-4H | script PMAX | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -3.69 vs -2.75 | 1.26 vs 1.64 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | E200-1D against F2-1D | script PMAX | 4 | 2/4 | 2/4 | 4/4 | 4/4 | **mixed** | 4/4, 4/4 | 5.35 vs 3.17 | 7.38 vs 3.89 | -, - | -, - |
| BTC (BTCUSDm) | E200 against F1 | script SMB | 6 | 2/6 | 2/6 | 1/6 | 1/6 | **does not help** | 2/6, 2/6 | 12.62 vs 14.57 | 8.27 vs 9.52 | 2/4, 2/4 | -, - |
| BTC (BTCUSDm) | E200 against F1 | script VST | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 3/6, 3/6 | 1.54 vs 1.54 | 0.50 vs 0.33 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | E200 against F1 | script AT | 6 | 3/6 | 3/6 | 5/6 | 4/6 | **mixed** | 4/6, 3/6 | 3.82 vs 1.72 | 4.51 vs 4.48 | 2/4, 1/4 | -, - |

## 5. The controls against their script's main rule (7.12)

The questions: does smart money beat a channel? (SMB-CH: a plain 50-bar channel break); does the checklist help? (SNP-X: the preset's EMA cross alone); does volume help? (AT-R: RSI(14) in place of the MFI); does volume help? (RMI-R: RSI(14) alone in place of x); does volume help? (VS-H: the same pipeline on ta.supertrend of hl2)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | RMI-R against RMI | all | 6 | 4/6 | 4/6 | 2/6 | 2/6 | **mixed** | 4/6, 3/6 | 1.98 vs 0.49 | 3.74 vs 7.79 | 5/6, 4/5 | 2/6, 2/6 |
| Gold (XAUUSDm) | SNP-X against SNP | all | 6 | 4/6 | 4/6 | 5/6 | 5/6 | **helps** | 5/6, 5/6 | 4.52 vs 1.79 | 13.65 vs 5.00 | 4/6, 4/6 | 3/4, 3/4 |
| Gold (XAUUSDm) | SMB-CH against SMB | all | 6 | 4/6 | 4/6 | 4/6 | 4/6 | **helps** | 4/6, 4/6 | -0.19 vs -0.17 | 16.79 vs 16.63 | 4/6, 4/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | VS-H against VS-T | all | 6 | 4/6 | 3/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | -0.76 vs -2.21 | 15.36 vs 10.90 | 2/6, 1/6 | 2/6, 2/6 |
| Gold (XAUUSDm) | AT-R against AT | all | 6 | 2/6 | 2/6 | 4/6 | 4/6 | **mixed** | 2/6, 2/6 | -0.50 vs -0.78 | 4.03 vs 2.29 | 2/6, 2/6 | 4/6, 4/6 |
| BTC (BTCUSDm) | RMI-R against RMI | all | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** | 2/6, 2/6 | 5.87 vs 9.86 | -1.84 vs 11.13 | 2/4, 3/4 | -, - |
| BTC (BTCUSDm) | SNP-X against SNP | all | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** | 4/6, 4/6 | 1.59 vs -1.38 | 12.88 vs 3.44 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | SMB-CH against SMB | all | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** | 4/6, 4/6 | 11.39 vs 14.39 | 7.01 vs 8.14 | 1/4, 2/4 | -, - |
| BTC (BTCUSDm) | VS-H against VS-T | all | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** | 1/6, 1/6 | 2.04 vs 1.54 | 2.35 vs 0.18 | 1/4, 0/3 | -, - |
| BTC (BTCUSDm) | AT-R against AT | all | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** | 4/6, 3/6 | 5.02 vs 3.18 | 5.98 vs 6.38 | 0/6, 0/6 | -, - |
| Gold (XAUUSDm) | RMI-R against RMI | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 1/2 | 1.98 vs 6.61 | 5.30 vs 9.26 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | RMI-R against RMI | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 6.31 vs 0.49 | 4.75 vs 11.89 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | RMI-R against RMI | tf 1D | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | -0.11 vs -1.78 | -0.70 vs 0.39 | 2/2, 1/1 | 0/2, 0/2 |
| Gold (XAUUSDm) | SNP-X against SNP | tf 1H | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 8.23 vs 5.27 | 30.08 vs 5.52 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | SNP-X against SNP | tf 4H | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 1/2, 1/2 | 4.52 vs 0.11 | 13.65 vs 7.12 | 0/2, 0/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | SNP-X against SNP | tf 1D | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -0.37 vs 1.79 | 9.69 vs 2.94 | 2/2, 2/2 | -, - |
| Gold (XAUUSDm) | SMB-CH against SMB | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -8.74 vs 0.23 | 23.81 vs 11.45 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | SMB-CH against SMB | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 6.08 vs 1.05 | 13.42 vs 31.88 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | SMB-CH against SMB | tf 1D | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -0.19 vs -1.29 | 16.48 vs 13.52 | 2/2, 2/2 | -, - |
| Gold (XAUUSDm) | VS-H against VS-T | tf 1H | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 3.27 vs -4.67 | 15.11 vs 10.90 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VS-H against VS-T | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -5.06 vs -4.21 | 16.37 vs 17.48 | 2/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | VS-H against VS-T | tf 1D | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -0.58 vs -0.84 | 14.54 vs 1.93 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AT-R against AT | tf 1H | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | -3.98 vs -5.17 | 14.88 vs 10.92 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AT-R against AT | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.29 vs 2.50 | 2.58 vs 4.80 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AT-R against AT | tf 1D | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | -0.79 vs -0.78 | 3.48 vs 1.82 | 0/2, 0/2 | 0/2, 0/2 |
| BTC (BTCUSDm) | RMI-R against RMI | tf 1H | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 28.96 vs 10.38 | -3.02 vs 22.93 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | RMI-R against RMI | tf 4H | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 5.87 vs 17.05 | 12.78 vs 11.13 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | RMI-R against RMI | tf 1D | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 0.47 vs 0.70 | -1.85 vs 1.55 | -, - | -, - |
| BTC (BTCUSDm) | SNP-X against SNP | tf 1H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -10.22 vs 41.52 | 15.21 vs 28.83 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SNP-X against SNP | tf 4H | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 8.61 vs -3.70 | 14.31 vs 2.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SNP-X against SNP | tf 1D | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 1.59 vs -1.38 | 4.63 vs 3.20 | -, - | -, - |
| BTC (BTCUSDm) | SMB-CH against SMB | tf 1H | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 13.64 vs 16.62 | 7.01 vs 12.93 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | SMB-CH against SMB | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 13.81 vs 18.30 | 13.39 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SMB-CH against SMB | tf 1D | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.09 vs 9.64 | 1.54 vs -1.51 | -, - | -, - |
| BTC (BTCUSDm) | VS-H against VS-T | tf 1H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 19.31 vs -10.28 | 3.62 vs 13.14 | -, - | -, - |
| BTC (BTCUSDm) | VS-H against VS-T | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 0.05 vs 2.68 | 1.21 vs -1.92 | 1/2, 0/2 | -, - |
| BTC (BTCUSDm) | VS-H against VS-T | tf 1D | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 2.04 vs 2.20 | 0.90 vs 0.18 | 0/2, 0/1 | -, - |
| BTC (BTCUSDm) | AT-R against AT | tf 1H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 9.61 vs 2.54 | 4.05 vs 5.15 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AT-R against AT | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 1/2, 1/2 | -0.31 vs -0.85 | 10.26 vs 10.60 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AT-R against AT | tf 1D | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 5.02 vs 5.35 | 4.17 vs 4.12 | 0/2, 0/2 | -, - |
| Gold (XAUUSDm) | RMI-R against RMI | script RMI | 6 | 4/6 | 4/6 | 2/6 | 2/6 | **mixed** | 4/6, 3/6 | 1.98 vs 0.49 | 3.74 vs 7.79 | 5/6, 4/5 | 2/6, 2/6 |
| Gold (XAUUSDm) | SNP-X against SNP | script PS | 6 | 4/6 | 4/6 | 5/6 | 5/6 | **helps** | 5/6, 5/6 | 4.52 vs 1.79 | 13.65 vs 5.00 | 4/6, 4/6 | 3/4, 3/4 |
| Gold (XAUUSDm) | SMB-CH against SMB | script SMB | 6 | 4/6 | 4/6 | 4/6 | 4/6 | **helps** | 4/6, 4/6 | -0.19 vs -0.17 | 16.79 vs 16.63 | 4/6, 4/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | VS-H against VS-T | script VST | 6 | 4/6 | 3/6 | 3/6 | 3/6 | **mixed** | 4/6, 4/6 | -0.76 vs -2.21 | 15.36 vs 10.90 | 2/6, 1/6 | 2/6, 2/6 |
| Gold (XAUUSDm) | AT-R against AT | script AT | 6 | 2/6 | 2/6 | 4/6 | 4/6 | **mixed** | 2/6, 2/6 | -0.50 vs -0.78 | 4.03 vs 2.29 | 2/6, 2/6 | 4/6, 4/6 |
| BTC (BTCUSDm) | RMI-R against RMI | script RMI | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** | 2/6, 2/6 | 5.87 vs 9.86 | -1.84 vs 11.13 | 2/4, 3/4 | -, - |
| BTC (BTCUSDm) | SNP-X against SNP | script PS | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** | 4/6, 4/6 | 1.59 vs -1.38 | 12.88 vs 3.44 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | SMB-CH against SMB | script SMB | 6 | 3/6 | 3/6 | 4/6 | 4/6 | **mixed** | 4/6, 4/6 | 11.39 vs 14.39 | 7.01 vs 8.14 | 1/4, 2/4 | -, - |
| BTC (BTCUSDm) | VS-H against VS-T | script VST | 6 | 2/6 | 2/6 | 3/6 | 3/6 | **does not help** | 1/6, 1/6 | 2.04 vs 1.54 | 2.35 vs 0.18 | 1/4, 0/3 | -, - |
| BTC (BTCUSDm) | AT-R against AT | script AT | 6 | 5/6 | 5/6 | 2/6 | 2/6 | **mixed** | 4/6, 3/6 | 5.02 vs 3.18 | 5.98 vs 6.38 | 0/6, 0/6 | -, - |

## 6. Volume on breakouts (C5) (7.12)

The question: does volume help breakouts? (SMB with VOL)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | VOL against F0 | all | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 1/6, 1/6 | -1.24 vs -0.17 | 14.62 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | VOL against F0 | all | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** | 5/6, 4/6 | 9.98 vs 14.39 | 7.90 vs 8.14 | 2/4, 2/4 | -, - |
| Gold (XAUUSDm) | VOL against F0 | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | -6.57 vs 0.23 | 8.48 vs 11.45 | 0/2, 1/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VOL against F0 | tf 4H | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.41 vs 1.05 | 27.88 vs 31.88 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | VOL against F0 | tf 1D | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 1/2, 1/2 | -1.12 vs -1.29 | 13.52 vs 13.52 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 1H | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 1/2 | 18.73 vs 16.62 | 11.37 vs 12.93 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 4H | 2 | 0/2 | 1/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 6.93 vs 18.30 | 9.12 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | VOL against F0 | tf 1D | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 9.98 vs 9.64 | -1.34 vs -1.51 | -, - | -, - |
| Gold (XAUUSDm) | VOL against F0 | script SMB | 6 | 2/6 | 2/6 | 2/6 | 2/6 | **does not help** | 1/6, 1/6 | -1.24 vs -0.17 | 14.62 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | VOL against F0 | script SMB | 6 | 4/6 | 5/6 | 4/6 | 4/6 | **helps** | 5/6, 4/6 | 9.98 vs 14.39 | 7.90 vs 8.14 | 2/4, 2/4 | -, - |

## 7. The exits against X0 (C6) (7.12)

The questions: does XBE beat exiting on the opposite signal? (claim 67's question); does XT2 beat exiting on the opposite signal? (claim 67's question); does XT3 beat exiting on the opposite signal? (claim 67's question); does XTL beat exiting on the opposite signal? (claim 67's question)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | XT2 against X0 | all | 32 | 18/32 | 25/32 | 2/32 | 22/32 | **mixed** | 4/32, 24/32 | 1.17 vs 0.51 | 4.23 vs 10.80 | 6/32, 4/32 | 17/32, 20/32 |
| Gold (XAUUSDm) | XT3 against X0 | all | 32 | 21/32 | 23/32 | 7/32 | 20/32 | **mixed** | 7/32, 20/32 | 1.87 vs 0.51 | 5.42 vs 10.80 | 7/32, 6/32 | 21/32, 19/32 |
| Gold (XAUUSDm) | XBE against X0 | all | 32 | 15/32 | 11/32 | 8/32 | 11/32 | **does not help** | 7/32, 8/32 | 0.18 vs 0.51 | 6.99 vs 10.80 | 12/32, 12/32 | 7/32, 7/32 |
| Gold (XAUUSDm) | XTL against X0 | all | 16 | 5/16 | 5/16 | 5/16 | 9/16 | **mixed** | 1/16, 8/16 | 0.96 vs 3.10 | 5.95 vs 10.61 | 5/16, 3/16 | 2/16, 1/16 |
| BTC (BTCUSDm) | XT2 against X0 | all | 32 | 2/32 | 3/32 | 16/32 | 21/32 | **mixed** | 8/32, 12/32 | -1.25 vs 5.37 | 2.78 vs 6.89 | 0/32, 0/32 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | all | 32 | 6/32 | 4/32 | 7/32 | 10/32 | **does not help** | 7/32, 8/32 | -0.81 vs 5.37 | 2.65 vs 6.89 | 0/32, 0/32 | -, - |
| BTC (BTCUSDm) | XBE against X0 | all | 32 | 11/32 | 10/32 | 22/32 | 23/32 | **mixed** | 16/32, 20/32 | 1.01 vs 5.37 | 4.09 vs 6.89 | 18/32, 21/32 | -, - |
| BTC (BTCUSDm) | XTL against X0 | all | 16 | 6/16 | 7/16 | 7/16 | 9/16 | **mixed** | 6/16, 7/16 | 4.84 vs 5.37 | 6.60 vs 9.41 | 0/16, 4/16 | -, - |
| Gold (XAUUSDm) | XT2 against X0 | tf 4H | 32 | 18/32 | 25/32 | 2/32 | 22/32 | **mixed** | 4/32, 24/32 | 1.17 vs 0.51 | 4.23 vs 10.80 | 6/32, 4/32 | 17/32, 20/32 |
| Gold (XAUUSDm) | XT3 against X0 | tf 4H | 32 | 21/32 | 23/32 | 7/32 | 20/32 | **mixed** | 7/32, 20/32 | 1.87 vs 0.51 | 5.42 vs 10.80 | 7/32, 6/32 | 21/32, 19/32 |
| Gold (XAUUSDm) | XBE against X0 | tf 4H | 32 | 15/32 | 11/32 | 8/32 | 11/32 | **does not help** | 7/32, 8/32 | 0.18 vs 0.51 | 6.99 vs 10.80 | 12/32, 12/32 | 7/32, 7/32 |
| Gold (XAUUSDm) | XTL against X0 | tf 4H | 16 | 5/16 | 5/16 | 5/16 | 9/16 | **mixed** | 1/16, 8/16 | 0.96 vs 3.10 | 5.95 vs 10.61 | 5/16, 3/16 | 2/16, 1/16 |
| BTC (BTCUSDm) | XT2 against X0 | tf 4H | 32 | 2/32 | 3/32 | 16/32 | 21/32 | **mixed** | 8/32, 12/32 | -1.25 vs 5.37 | 2.78 vs 6.89 | 0/32, 0/32 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | tf 4H | 32 | 6/32 | 4/32 | 7/32 | 10/32 | **does not help** | 7/32, 8/32 | -0.81 vs 5.37 | 2.65 vs 6.89 | 0/32, 0/32 | -, - |
| BTC (BTCUSDm) | XBE against X0 | tf 4H | 32 | 11/32 | 10/32 | 22/32 | 23/32 | **mixed** | 16/32, 20/32 | 1.01 vs 5.37 | 4.09 vs 6.89 | 18/32, 21/32 | -, - |
| BTC (BTCUSDm) | XTL against X0 | tf 4H | 16 | 6/16 | 7/16 | 7/16 | 9/16 | **mixed** | 6/16, 7/16 | 4.84 vs 5.37 | 6.60 vs 9.41 | 0/16, 4/16 | -, - |
| Gold (XAUUSDm) | XT2 against X0 | script ST | 4 | 3/4 | 3/4 | 0/4 | 3/4 | **mixed** | 0/4, 3/4 | -0.27 vs -0.86 | 7.70 vs 9.78 | 0/4, 0/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | XT3 against X0 | script ST | 4 | 4/4 | 4/4 | 2/4 | 4/4 | **mixed** | 2/4, 4/4 | 1.72 vs -0.86 | 10.71 vs 9.78 | 1/4, 1/4 | 3/4, 3/4 |
| Gold (XAUUSDm) | XBE against X0 | script ST | 4 | 4/4 | 3/4 | 3/4 | 4/4 | **helps** | 3/4, 4/4 | 0.78 vs -0.86 | 11.54 vs 9.78 | 0/4, 0/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XTL against X0 | script ST | 4 | 4/4 | 4/4 | 0/4 | 0/4 | **mixed** | 0/4, 0/4 | 0.25 vs -0.86 | 5.94 vs 9.78 | 0/4, 0/4 | 1/4, 1/4 |
| Gold (XAUUSDm) | XT2 against X0 | script PPST | 4 | 2/4 | 3/4 | 0/4 | 3/4 | **mixed** | 1/4, 3/4 | 3.65 vs 5.56 | 3.76 vs 13.48 | 2/4, 0/4 | 1/4, 2/4 |
| Gold (XAUUSDm) | XT3 against X0 | script PPST | 4 | 3/4 | 4/4 | 2/4 | 4/4 | **mixed** | 2/4, 4/4 | 5.48 vs 5.56 | 7.45 vs 13.48 | 2/4, 0/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | XBE against X0 | script PPST | 4 | 0/4 | 0/4 | 1/4 | 3/4 | **mixed** | 0/4, 0/4 | 1.82 vs 5.56 | 9.46 vs 13.48 | 4/4, 3/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XTL against X0 | script PPST | 4 | 1/4 | 1/4 | 2/4 | 3/4 | **mixed** | 1/4, 3/4 | 4.89 vs 5.56 | 9.85 vs 13.48 | 0/4, 0/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XT2 against X0 | script RMI | 4 | 3/4 | 3/4 | 1/4 | 1/4 | **mixed** | 1/4, 2/4 | -0.30 vs -0.89 | 2.85 vs 6.45 | 1/4, 0/4 | 1/4, 3/4 |
| Gold (XAUUSDm) | XT3 against X0 | script RMI | 4 | 4/4 | 3/4 | 0/4 | 1/4 | **mixed** | 0/4, 1/4 | 0.20 vs -0.89 | 3.01 vs 6.45 | 0/4, 0/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | XBE against X0 | script RMI | 4 | 2/4 | 2/4 | 1/4 | 1/4 | **does not help** | 1/4, 1/4 | -1.45 vs -0.89 | 3.62 vs 6.45 | 0/4, 0/4 | 0/4, 1/4 |
| Gold (XAUUSDm) | XT2 against X0 | script PS | 4 | 1/4 | 2/4 | 0/4 | 4/4 | **mixed** | 0/4, 4/4 | 0.32 vs 0.47 | 6.26 vs 7.09 | 0/4, 0/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XT3 against X0 | script PS | 4 | 0/4 | 0/4 | 1/4 | 4/4 | **mixed** | 1/4, 4/4 | -0.83 vs 0.47 | 6.89 vs 7.09 | 2/4, 1/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XBE against X0 | script PS | 4 | 2/4 | 2/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -0.17 vs 0.47 | 5.98 vs 7.09 | 3/4, 3/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XT2 against X0 | script PMAX | 4 | 0/4 | 4/4 | 0/4 | 2/4 | **mixed** | 0/4, 2/4 | 2.69 vs 6.40 | 1.91 vs 16.63 | 2/4, 2/4 | 1/4, 1/4 |
| Gold (XAUUSDm) | XT3 against X0 | script PMAX | 4 | 0/4 | 2/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | 3.72 vs 6.40 | 2.35 vs 16.63 | 2/4, 2/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XBE against X0 | script PMAX | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 1/4, 1/4 | 1.09 vs 6.40 | 10.08 vs 16.63 | 4/4, 4/4 | 2/4, 2/4 |
| Gold (XAUUSDm) | XTL against X0 | script PMAX | 4 | 0/4 | 0/4 | 3/4 | 4/4 | **mixed** | 0/4, 3/4 | 1.90 vs 6.40 | 9.68 vs 16.63 | 4/4, 2/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XT2 against X0 | script SMB | 4 | 2/4 | 3/4 | 0/4 | 4/4 | **mixed** | 0/4, 4/4 | 2.21 vs 1.09 | 4.29 vs 30.97 | 0/4, 1/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XT3 against X0 | script SMB | 4 | 2/4 | 2/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | 2.50 vs 1.09 | 4.98 vs 30.97 | 0/4, 2/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XBE against X0 | script SMB | 4 | 0/4 | 1/4 | 2/4 | 2/4 | **does not help** | 2/4, 2/4 | -0.21 vs 1.09 | 31.27 vs 30.97 | 1/4, 2/4 | 4/4, 3/4 |
| Gold (XAUUSDm) | XT2 against X0 | script VST | 4 | 4/4 | 4/4 | 0/4 | 2/4 | **mixed** | 0/4, 2/4 | -0.25 vs -4.21 | 0.84 vs 17.48 | 0/4, 0/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XT3 against X0 | script VST | 4 | 4/4 | 4/4 | 0/4 | 4/4 | **mixed** | 0/4, 4/4 | 0.25 vs -4.21 | 1.19 vs 17.48 | 0/4, 0/4 | 2/4, 0/4 |
| Gold (XAUUSDm) | XBE against X0 | script VST | 4 | 4/4 | 0/4 | 0/4 | 0/4 | **mixed** | 0/4, 0/4 | -2.57 vs -4.21 | 5.67 vs 17.48 | 0/4, 0/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | XT2 against X0 | script AT | 4 | 3/4 | 3/4 | 1/4 | 3/4 | **mixed** | 2/4, 4/4 | 1.90 vs 1.38 | 6.75 vs 8.17 | 1/4, 1/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XT3 against X0 | script AT | 4 | 4/4 | 4/4 | 2/4 | 3/4 | **mixed** | 2/4, 3/4 | 2.60 vs 1.38 | 6.37 vs 8.17 | 0/4, 0/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | XBE against X0 | script AT | 4 | 3/4 | 3/4 | 0/4 | 0/4 | **mixed** | 0/4, 0/4 | 2.41 vs 1.38 | 4.57 vs 8.17 | 0/4, 0/4 | 1/4, 1/4 |
| Gold (XAUUSDm) | XTL against X0 | script AT | 4 | 0/4 | 0/4 | 0/4 | 2/4 | **does not help** | 0/4, 2/4 | -0.24 vs 1.38 | 4.55 vs 8.17 | 1/4, 1/4 | 1/4, 0/4 |
| BTC (BTCUSDm) | XT2 against X0 | script ST | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 0/4, 1/4 | -2.14 vs 5.02 | 4.73 vs 9.47 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script ST | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.75 vs 5.02 | 2.49 vs 9.47 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script ST | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 0/4, 1/4 | -0.97 vs 5.02 | 5.02 vs 9.47 | 4/4, 3/4 | -, - |
| BTC (BTCUSDm) | XTL against X0 | script ST | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 0/4, 0/4 | 4.01 vs 5.02 | 7.04 vs 9.47 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script PPST | 4 | 0/4 | 1/4 | 1/4 | 1/4 | **does not help** | 1/4, 1/4 | 0.13 vs 5.37 | 1.32 vs 9.30 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script PPST | 4 | 2/4 | 2/4 | 2/4 | 3/4 | **mixed** | 2/4, 3/4 | 0.92 vs 5.37 | 4.86 vs 9.30 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script PPST | 4 | 1/4 | 1/4 | 2/4 | 3/4 | **mixed** | 2/4, 2/4 | 2.70 vs 5.37 | 1.94 vs 9.30 | 4/4, 4/4 | -, - |
| BTC (BTCUSDm) | XTL against X0 | script PPST | 4 | 3/4 | 3/4 | 3/4 | 3/4 | **helps** | 3/4, 3/4 | 5.99 vs 5.37 | 8.37 vs 9.30 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script RMI | 4 | 1/4 | 0/4 | 2/4 | 4/4 | **mixed** | 2/4, 2/4 | -0.93 vs 14.53 | 5.59 vs 10.14 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script RMI | 4 | 2/4 | 2/4 | 1/4 | 1/4 | **does not help** | 1/4, 2/4 | -0.42 vs 14.53 | 2.91 vs 10.14 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script RMI | 4 | 4/4 | 4/4 | 4/4 | 4/4 | **helps** | 4/4, 4/4 | 6.76 vs 14.53 | 11.35 vs 10.14 | 4/4, 4/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script PS | 4 | 1/4 | 0/4 | 4/4 | 4/4 | **mixed** | 4/4, 4/4 | -4.07 vs -1.85 | 5.97 vs 1.67 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script PS | 4 | 2/4 | 0/4 | 3/4 | 3/4 | **mixed** | 4/4, 2/4 | -2.99 vs -1.85 | 3.37 vs 1.67 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script PS | 4 | 1/4 | 0/4 | 4/4 | 4/4 | **mixed** | 4/4, 4/4 | -5.31 vs -1.85 | 3.89 vs 1.67 | 2/4, 3/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script PMAX | 4 | 0/4 | 2/4 | 2/4 | 4/4 | **mixed** | 0/4, 3/4 | 3.62 vs 7.79 | 4.66 vs 11.00 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script PMAX | 4 | 0/4 | 0/4 | 1/4 | 2/4 | **does not help** | 0/4, 1/4 | 3.91 vs 7.79 | 2.97 vs 11.00 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script PMAX | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | 7.27 vs 7.79 | -0.17 vs 11.00 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XTL against X0 | script PMAX | 4 | 3/4 | 4/4 | 2/4 | 2/4 | **mixed** | 3/4, 3/4 | 8.68 vs 7.79 | 9.49 vs 11.00 | 0/4, 4/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script SMB | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 0/4, 0/4 | 0.13 vs 12.91 | -0.99 vs 5.01 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script SMB | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | 1.50 vs 12.91 | -1.00 vs 5.01 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script SMB | 4 | 2/4 | 2/4 | 4/4 | 4/4 | **mixed** | 4/4, 4/4 | 13.61 vs 12.91 | 8.58 vs 5.01 | 0/4, 4/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script VST | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 0/4, 0/4 | -0.99 vs 2.68 | -0.41 vs -1.74 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script VST | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -1.02 vs 2.68 | -2.01 vs -1.74 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script VST | 4 | 0/4 | 0/4 | 4/4 | 4/4 | **mixed** | 0/4, 3/4 | 0.62 vs 2.68 | -0.42 vs -1.74 | 1/4, 1/4 | -, - |
| BTC (BTCUSDm) | XT2 against X0 | script AT | 4 | 0/4 | 0/4 | 2/4 | 3/4 | **mixed** | 1/4, 1/4 | -3.78 vs 0.01 | 2.83 vs 9.33 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XT3 against X0 | script AT | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -4.81 vs 0.01 | 1.43 vs 9.33 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | XBE against X0 | script AT | 4 | 3/4 | 3/4 | 2/4 | 2/4 | **mixed** | 2/4, 2/4 | -3.41 vs 0.01 | 9.66 vs 9.33 | 3/4, 2/4 | -, - |
| BTC (BTCUSDm) | XTL against X0 | script AT | 4 | 0/4 | 0/4 | 0/4 | 2/4 | **does not help** | 0/4, 1/4 | 0.55 vs 0.01 | 1.19 vs 9.33 | 0/4, 0/4 | -, - |

## 8. The script's own plan against its F0 x X0 x S2 row (C6) (7.12)

The questions: does SMB-X1, the script's own plan, beat the video's protocol?; does SNP-M, the script's own plan, beat the video's protocol?

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | SNP-M against F0 X0 S2 | all | 6 | 1/6 | 1/6 | 4/6 | 4/6 | **mixed** | 3/6, 3/6 | 0.97 vs 1.79 | 4.36 vs 5.00 | 2/6, 2/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | SMB-X1 against F0 X0 S2 | all | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | -0.66 vs -0.17 | 1.27 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | SNP-M against F0 X0 S2 | all | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** | 1/6, 1/6 | -4.05 vs -1.38 | 3.76 vs 3.44 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | SMB-X1 against F0 X0 S2 | all | 6 | 0/6 | 0/6 | 3/6 | 3/6 | **does not help** | 2/6, 2/6 | -1.14 vs 14.39 | 0.02 vs 8.14 | 0/4, 0/4 | -, - |
| Gold (XAUUSDm) | SNP-M against F0 X0 S2 | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | -7.08 vs 5.27 | 3.85 vs 5.52 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | SNP-M against F0 X0 S2 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.97 vs 0.11 | 13.41 vs 7.12 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | SNP-M against F0 X0 S2 | tf 1D | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.51 vs 1.79 | -0.00 vs 2.94 | 0/2, 0/2 | -, - |
| Gold (XAUUSDm) | SMB-X1 against F0 X0 S2 | tf 1H | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -2.91 vs 0.23 | 6.01 vs 11.45 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | SMB-X1 against F0 X0 S2 | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.66 vs 1.05 | 0.04 vs 31.88 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | SMB-X1 against F0 X0 S2 | tf 1D | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 0.78 vs -1.29 | 0.46 vs 13.52 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | SNP-M against F0 X0 S2 | tf 1H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | -22.02 vs 41.52 | 18.18 vs 28.83 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SNP-M against F0 X0 S2 | tf 4H | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 1/2, 1/2 | -4.05 vs -3.70 | 3.76 vs 2.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SNP-M against F0 X0 S2 | tf 1D | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | -0.70 vs -1.38 | 0.33 vs 3.20 | -, - | -, - |
| BTC (BTCUSDm) | SMB-X1 against F0 X0 S2 | tf 1H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -4.86 vs 16.62 | -1.32 vs 12.93 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SMB-X1 against F0 X0 S2 | tf 4H | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -0.77 vs 18.30 | -1.12 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | SMB-X1 against F0 X0 S2 | tf 1D | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -0.25 vs 9.64 | 1.00 vs -1.51 | -, - | -, - |
| Gold (XAUUSDm) | SNP-M against F0 X0 S2 | script PS | 6 | 1/6 | 1/6 | 4/6 | 4/6 | **mixed** | 3/6, 3/6 | 0.97 vs 1.79 | 4.36 vs 5.00 | 2/6, 2/6 | 2/4, 2/4 |
| Gold (XAUUSDm) | SMB-X1 against F0 X0 S2 | script SMB | 6 | 3/6 | 3/6 | 2/6 | 2/6 | **does not help** | 2/6, 2/6 | -0.66 vs -0.17 | 1.27 vs 16.63 | 1/6, 2/6 | 4/4, 4/4 |
| BTC (BTCUSDm) | SNP-M against F0 X0 S2 | script PS | 6 | 4/6 | 4/6 | 3/6 | 3/6 | **mixed** | 1/6, 1/6 | -4.05 vs -1.38 | 3.76 vs 3.44 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | SMB-X1 against F0 X0 S2 | script SMB | 6 | 0/6 | 0/6 | 3/6 | 3/6 | **does not help** | 2/6, 2/6 | -1.14 vs 14.39 | 0.02 vs 8.14 | 0/4, 0/4 | -, - |

## 9. The two-trend-line test (claim 66, C3) (7.12)

The questions: does a second trend line beat ADX20, a filter of another family? (claim 66 (b)); does a second trend line beat D50, a filter of another family? (claim 66 (b)); does a second trend line beat E200, a filter of another family? (claim 66 (b)); does the second trend line help? (claim 66 (a): it adds nothing)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | STH against F0 | all | 16 | 4/16 | 2/16 | 9/16 | 11/16 | **mixed** | 6/16, 11/16 | -0.93 vs 0.64 | 9.35 vs 10.41 | 12/16, 11/16 | 5/16, 5/16 |
| Gold (XAUUSDm) | STH against E200 | all | 16 | 3/16 | 1/16 | 3/16 | 5/16 | **does not help** | 3/16, 6/16 | -0.93 vs 0.46 | 9.35 vs 12.94 | 11/16, 10/16 | 10/16, 9/16 |
| Gold (XAUUSDm) | STH against ADX20 | all | 16 | 2/16 | 2/16 | 14/16 | 15/16 | **mixed** | 14/16, 15/16 | -0.93 vs 3.67 | 9.35 vs 2.61 | 11/16, 12/16 | 2/16, 2/16 |
| Gold (XAUUSDm) | STH against D50 | all | 16 | 3/16 | 2/16 | 2/16 | 5/16 | **does not help** | 1/16, 2/16 | -0.93 vs 1.28 | 9.35 vs 13.17 | 11/16, 9/16 | 10/16, 8/16 |
| Gold (XAUUSDm) | AG-PPST against F0 | all | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against E200 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 6.14 | 14.08 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PPST against ADX20 | all | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.19 vs 5.58 | 14.08 vs 2.16 | 0/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against D50 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | all | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 1/4 | -1.94 vs 3.30 | 3.93 vs 9.52 | 3/4, 3/4 | 0/4, 1/4 |
| Gold (XAUUSDm) | AG-PMAX against E200 | all | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.16 | 3.93 vs 11.86 | 2/4, 2/4 | 4/4, 3/4 |
| Gold (XAUUSDm) | AG-PMAX against ADX20 | all | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 1/4, 1/4 | -1.94 vs 4.85 | 3.93 vs 5.50 | 2/4, 3/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | AG-PMAX against D50 | all | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.39 | 3.93 vs 12.37 | 2/4, 2/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | AG-ST against F0 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against E200 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 6.14 | 13.38 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-ST against ADX20 | all | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.54 vs 5.58 | 13.38 vs 2.16 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against D50 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| BTC (BTCUSDm) | STH against F0 | all | 16 | 8/16 | 7/16 | 9/16 | 11/16 | **mixed** | 8/16, 9/16 | 3.34 vs 5.73 | 5.54 vs 10.53 | 7/16, 9/16 | -, - |
| BTC (BTCUSDm) | STH against E200 | all | 16 | 5/16 | 5/16 | 8/16 | 9/16 | **mixed** | 5/16, 6/16 | 3.34 vs 4.08 | 5.54 vs 5.46 | 3/16, 7/16 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | all | 16 | 10/16 | 10/16 | 6/16 | 9/16 | **mixed** | 7/16, 7/16 | 3.34 vs 4.80 | 5.54 vs 9.65 | 12/16, 7/16 | -, - |
| BTC (BTCUSDm) | STH against D50 | all | 16 | 2/16 | 2/16 | 8/16 | 10/16 | **mixed** | 4/16, 7/16 | 3.34 vs 5.72 | 5.54 vs 4.63 | 3/16, 5/16 | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | all | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against E200 | all | 2 | 1/2 | 1/2 | 1/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 5.87 | 14.56 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against ADX20 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.27 vs 3.68 | 14.56 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against D50 | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | all | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 5.73 | 0.06 vs 11.26 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against E200 | all | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -2.36 vs 4.00 | 0.06 vs 6.23 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against ADX20 | all | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 6.25 | 0.06 vs 12.61 | 0/4, 2/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against D50 | all | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 7.56 | 0.06 vs 4.40 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against E200 | all | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 7.61 vs 5.87 | 14.88 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against ADX20 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.61 vs 3.68 | 14.88 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against D50 | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |
| Gold (XAUUSDm) | STH against F0 | tf 4H | 16 | 4/16 | 2/16 | 9/16 | 11/16 | **mixed** | 6/16, 11/16 | -0.93 vs 0.64 | 9.35 vs 10.41 | 12/16, 11/16 | 5/16, 5/16 |
| Gold (XAUUSDm) | STH against E200 | tf 4H | 16 | 3/16 | 1/16 | 3/16 | 5/16 | **does not help** | 3/16, 6/16 | -0.93 vs 0.46 | 9.35 vs 12.94 | 11/16, 10/16 | 10/16, 9/16 |
| Gold (XAUUSDm) | STH against ADX20 | tf 4H | 16 | 2/16 | 2/16 | 14/16 | 15/16 | **mixed** | 14/16, 15/16 | -0.93 vs 3.67 | 9.35 vs 2.61 | 11/16, 12/16 | 2/16, 2/16 |
| Gold (XAUUSDm) | STH against D50 | tf 4H | 16 | 3/16 | 2/16 | 2/16 | 5/16 | **does not help** | 1/16, 2/16 | -0.93 vs 1.28 | 9.35 vs 13.17 | 11/16, 9/16 | 10/16, 8/16 |
| Gold (XAUUSDm) | AG-PPST against F0 | tf 4H | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against E200 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 6.14 | 14.08 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PPST against ADX20 | tf 4H | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.19 vs 5.58 | 14.08 vs 2.16 | 0/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against D50 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | tf 4H | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 1/4 | -1.94 vs 3.30 | 3.93 vs 9.52 | 3/4, 3/4 | 0/4, 1/4 |
| Gold (XAUUSDm) | AG-PMAX against E200 | tf 4H | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.16 | 3.93 vs 11.86 | 2/4, 2/4 | 4/4, 3/4 |
| Gold (XAUUSDm) | AG-PMAX against ADX20 | tf 4H | 4 | 0/4 | 0/4 | 2/4 | 2/4 | **does not help** | 1/4, 1/4 | -1.94 vs 4.85 | 3.93 vs 5.50 | 2/4, 3/4 | 0/4, 0/4 |
| Gold (XAUUSDm) | AG-PMAX against D50 | tf 4H | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.39 | 3.93 vs 12.37 | 2/4, 2/4 | 4/4, 4/4 |
| Gold (XAUUSDm) | AG-ST against F0 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against E200 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 6.14 | 13.38 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-ST against ADX20 | tf 4H | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.54 vs 5.58 | 13.38 vs 2.16 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against D50 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| BTC (BTCUSDm) | STH against F0 | tf 4H | 16 | 8/16 | 7/16 | 9/16 | 11/16 | **mixed** | 8/16, 9/16 | 3.34 vs 5.73 | 5.54 vs 10.53 | 7/16, 9/16 | -, - |
| BTC (BTCUSDm) | STH against E200 | tf 4H | 16 | 5/16 | 5/16 | 8/16 | 9/16 | **mixed** | 5/16, 6/16 | 3.34 vs 4.08 | 5.54 vs 5.46 | 3/16, 7/16 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | tf 4H | 16 | 10/16 | 10/16 | 6/16 | 9/16 | **mixed** | 7/16, 7/16 | 3.34 vs 4.80 | 5.54 vs 9.65 | 12/16, 7/16 | -, - |
| BTC (BTCUSDm) | STH against D50 | tf 4H | 16 | 2/16 | 2/16 | 8/16 | 10/16 | **mixed** | 4/16, 7/16 | 3.34 vs 5.72 | 5.54 vs 4.63 | 3/16, 5/16 | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against E200 | tf 4H | 2 | 1/2 | 1/2 | 1/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 5.87 | 14.56 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against ADX20 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.27 vs 3.68 | 14.56 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against D50 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | tf 4H | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 5.73 | 0.06 vs 11.26 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against E200 | tf 4H | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -2.36 vs 4.00 | 0.06 vs 6.23 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against ADX20 | tf 4H | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 6.25 | 0.06 vs 12.61 | 0/4, 2/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against D50 | tf 4H | 4 | 0/4 | 0/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 7.56 | 0.06 vs 4.40 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against E200 | tf 4H | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 7.61 vs 5.87 | 14.88 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against ADX20 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.61 vs 3.68 | 14.88 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against D50 | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |
| Gold (XAUUSDm) | STH against F0 | script ST | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 0/2, 2/2 | -2.34 vs 0.15 | 8.29 vs 8.92 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against E200 | script ST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | -2.34 vs -1.51 | 8.29 vs 10.79 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against ADX20 | script ST | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 1/2, 2/2 | -2.34 vs 4.52 | 8.29 vs 9.78 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script ST | 2 | 1/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -2.34 vs -1.52 | 8.29 vs 11.57 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 0.90 vs 6.49 | 8.23 vs 12.16 | 2/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against E200 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.90 vs 4.43 | 8.23 vs 14.34 | 2/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against ADX20 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.90 vs 5.50 | 8.23 vs 0.56 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.90 vs 4.44 | 8.23 vs 13.28 | 2/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against F0 | script RMI | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.50 vs 0.49 | 11.71 vs 11.89 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against E200 | script RMI | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 0.50 vs 0.73 | 11.71 vs 12.94 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | STH against ADX20 | script RMI | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 0.50 vs -2.76 | 11.71 vs 1.53 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script RMI | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 0.50 vs 1.35 | 11.71 vs 13.17 | 2/2, 2/2 | 2/2, 0/2 |
| Gold (XAUUSDm) | STH against F0 | script PS | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.33 vs 0.11 | 4.68 vs 7.12 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | STH against E200 | script PS | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.33 vs 0.68 | 4.68 vs 6.72 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against ADX20 | script PS | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.33 vs 1.84 | 4.68 vs -1.04 | 1/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script PS | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.33 vs 1.02 | 4.68 vs 6.89 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against F0 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 2/2 | 0.99 vs 9.20 | 9.77 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against E200 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.99 vs 6.14 | 9.77 vs 16.07 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | STH against ADX20 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 0.99 vs 5.58 | 9.77 vs 2.16 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.99 vs 3.79 | 9.77 vs 17.47 | 2/2, 1/2 | 0/2, 1/2 |
| Gold (XAUUSDm) | STH against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -2.95 vs 1.05 | 29.18 vs 31.88 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against E200 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -2.95 vs 1.39 | 29.18 vs 32.41 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against ADX20 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | -2.95 vs 1.61 | 29.18 vs 30.23 | 0/2, 0/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | STH against D50 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -2.95 vs 2.24 | 29.18 vs 31.82 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against F0 | script VST | 2 | 2/2 | 0/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | -3.53 vs -4.21 | 18.01 vs 17.48 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against E200 | script VST | 2 | 2/2 | 0/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | -3.53 vs -4.21 | 18.01 vs 17.48 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against ADX20 | script VST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -3.53 vs -3.17 | 18.01 vs 5.51 | 2/2, 1/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | STH against D50 | script VST | 2 | 1/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -3.53 vs -3.71 | 18.01 vs 18.01 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | STH against F0 | script AT | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 2/2 | -2.25 vs 2.50 | 7.35 vs 4.80 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against E200 | script AT | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 0/2, 2/2 | -2.25 vs 0.29 | 7.35 vs 10.05 | 2/2, 2/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | STH against ADX20 | script AT | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | -2.25 vs 6.13 | 7.35 vs 1.56 | 1/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | STH against D50 | script AT | 2 | 0/2 | 0/2 | 0/2 | 2/2 | **mixed** | 0/2, 1/2 | -2.25 vs 0.08 | 7.35 vs 10.00 | 2/2, 2/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | AG-PPST against F0 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against E200 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 6.14 | 14.08 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PPST against ADX20 | script PMAX | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.19 vs 5.58 | 14.08 vs 2.16 | 0/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against D50 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | -1.94 vs 6.49 | 3.16 vs 12.16 | 2/2, 2/2 | 0/2, 1/2 |
| Gold (XAUUSDm) | AG-PMAX against E200 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -1.94 vs 4.43 | 3.16 vs 14.34 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against ADX20 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 1/2 | **mixed** | 1/2, 1/2 | -1.94 vs 5.50 | 3.16 vs 0.56 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PMAX against D50 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -1.94 vs 4.44 | 3.16 vs 13.28 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | script ST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.59 vs 0.15 | 3.93 vs 8.92 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PMAX against E200 | script ST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.59 vs -1.51 | 3.93 vs 10.79 | 0/2, 0/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | AG-PMAX against ADX20 | script ST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -1.59 vs 4.52 | 3.93 vs 9.78 | 0/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PMAX against D50 | script ST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.59 vs -1.52 | 3.93 vs 11.57 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-ST against F0 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against E200 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 6.14 | 13.38 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-ST against ADX20 | script PMAX | 2 | 2/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.54 vs 5.58 | 13.38 vs 2.16 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against D50 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| BTC (BTCUSDm) | STH against F0 | script ST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 3.02 vs 6.24 | 8.20 vs 9.47 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script ST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 3.02 vs 3.76 | 8.20 vs 8.27 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script ST | 2 | 2/2 | 2/2 | 0/2 | 1/2 | **mixed** | 1/2, 1/2 | 3.02 vs 4.98 | 8.20 vs 12.74 | 2/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script ST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 0/2 | 3.02 vs 7.56 | 8.20 vs 2.40 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PPST | 2 | 1/2 | 1/2 | 0/2 | 2/2 | **mixed** | 1/2, 2/2 | 5.58 vs 5.37 | 6.07 vs 12.79 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 2/2 | 5.58 vs 5.93 | 6.07 vs 4.81 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script PPST | 2 | 1/2 | 1/2 | 1/2 | 2/2 | **mixed** | 1/2, 1/2 | 5.58 vs 8.31 | 6.07 vs 11.73 | 2/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 2/2 | **mixed** | 0/2, 2/2 | 5.58 vs 7.29 | 6.07 vs 5.12 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script RMI | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 8.87 vs 17.05 | 10.33 vs 11.13 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script RMI | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 8.87 vs 8.47 | 10.33 vs 1.86 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script RMI | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 8.87 vs 10.09 | 10.33 vs 8.87 | 2/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script RMI | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 8.87 vs 10.60 | 10.33 vs 5.76 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PS | 2 | 2/2 | 1/2 | 0/2 | 0/2 | **mixed** | 1/2, 0/2 | 0.79 vs -3.70 | -1.73 vs 2.74 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script PS | 2 | 1/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.79 vs 1.08 | -1.73 vs -0.54 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script PS | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 0.79 vs -3.98 | -1.73 vs 4.15 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script PS | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.79 vs 1.76 | -1.73 vs 3.98 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script PMAX | 2 | 0/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 5.78 vs 7.27 | 4.20 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script PMAX | 2 | 0/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 5.78 vs 5.87 | 4.20 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 5.78 vs 3.68 | 4.20 vs 15.97 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 5.78 vs 8.80 | 4.20 vs 6.29 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 1/2 | 2.92 vs 18.30 | 4.72 vs 8.25 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 2.92 vs 19.44 | 4.72 vs 9.47 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script SMB | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 2.92 vs 8.06 | 4.72 vs 1.90 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 2.92 vs 5.72 | 4.72 vs 10.53 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script VST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.74 vs 2.68 | -0.22 vs -1.92 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script VST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.74 vs 2.68 | -0.22 vs -1.39 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script VST | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 3.74 vs 1.75 | -0.22 vs -1.73 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script VST | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.74 vs 2.71 | -0.22 vs -1.63 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against F0 | script AT | 2 | 1/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | -0.25 vs -0.85 | 7.81 vs 10.60 | 1/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against E200 | script AT | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 0/2, 0/2 | -0.25 vs 0.50 | 7.81 vs 7.46 | 0/2, 2/2 | -, - |
| BTC (BTCUSDm) | STH against ADX20 | script AT | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -0.25 vs 3.77 | 7.81 vs 14.49 | 2/2, 1/2 | -, - |
| BTC (BTCUSDm) | STH against D50 | script AT | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 0/2, 1/2 | -0.25 vs 1.43 | 7.81 vs 1.90 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against E200 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 5.87 | 14.56 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against ADX20 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.27 vs 3.68 | 14.56 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against D50 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 5.37 | -0.47 vs 12.79 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against E200 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 5.93 | -0.47 vs 4.81 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against ADX20 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 8.31 | -0.47 vs 11.73 | 0/2, 2/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against D50 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 7.29 | -0.47 vs 5.12 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | script ST | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -5.37 vs 6.24 | 2.33 vs 9.47 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against E200 | script ST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -5.37 vs 3.76 | 2.33 vs 8.27 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against ADX20 | script ST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -5.37 vs 4.98 | 2.33 vs 12.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against D50 | script ST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -5.37 vs 7.56 | 2.33 vs 2.40 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against E200 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 7.61 vs 5.87 | 14.88 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against ADX20 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 7.61 vs 3.68 | 14.88 vs 15.97 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against D50 | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |

## 10. Our combinations against the scripts alone (C3, C6, C7) (7.12)

The questions: does AG-PMAX beat the script's video filter K?; does AG-PMAX help the script's signal?; does AG-PPST beat the script's video filter K?; does AG-PPST help the script's signal?; does AG-ST beat the script's video filter K?; does AG-ST help the script's signal?; does HF200 beat the script's video filter K?; does HF200 help the script's signal?; does study 2's FR help the script? (C7, not clean); does study 2's FS help the script? (C7, not clean); does study 2's XM2 help the script? (C7, not clean); does the AlphaTrend trail help the script's entries?; does the Hull average beat another 200-bar average (E200)?

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | AG-PPST against F0 | all | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against K | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | all | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 1/4 | -1.94 vs 3.30 | 3.93 vs 9.52 | 3/4, 3/4 | 0/4, 1/4 |
| Gold (XAUUSDm) | AG-PMAX against K | all | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.16 | 3.93 vs 11.86 | 2/4, 2/4 | 4/4, 3/4 |
| Gold (XAUUSDm) | AG-ST against F0 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against K | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | all | 16 | 9/16 | 9/16 | 3/16 | 7/16 | **mixed** | 4/16, 8/16 | 2.45 vs 0.64 | 8.76 vs 10.41 | 12/16, 12/16 | 3/16, 3/16 |
| Gold (XAUUSDm) | HF200 against K | all | 16 | 13/16 | 11/16 | 6/16 | 8/16 | **mixed** | 6/16, 8/16 | 2.45 vs 0.28 | 8.76 vs 11.86 | 8/16, 8/16 | 10/16, 10/16 |
| Gold (XAUUSDm) | HF200 against E200 | all | 16 | 11/16 | 9/16 | 2/16 | 5/16 | **mixed** | 2/16, 5/16 | 2.45 vs 0.46 | 8.76 vs 12.94 | 8/16, 8/16 | 11/16, 11/16 |
| Gold (XAUUSDm) | XAT against X0 | all | 4 | 0/4 | 1/4 | 0/4 | 4/4 | **mixed** | 0/4, 3/4 | -0.66 vs 0.34 | 4.90 vs 18.75 | 3/4, 4/4 | 3/4, 1/4 |
| Gold (XAUUSDm) | FS against F0 | all | 12 | 4/12 | 4/12 | 5/12 | 5/12 | **does not help** | 5/12, 5/12 | 0.03 vs 0.64 | 9.11 vs 13.83 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | all | 12 | 2/12 | 1/12 | 4/12 | 6/12 | **does not help** | 5/12, 5/12 | -1.16 vs 0.64 | 8.94 vs 13.83 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | all | 7 | 4/7 | 6/7 | 0/7 | 1/7 | **mixed** | 0/7, 2/7 | 2.17 vs 0.28 | 0.76 vs 10.36 | -, - | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | all | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against K | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | all | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 5.73 | 0.06 vs 11.26 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against K | all | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -2.36 vs 4.00 | 0.06 vs 6.23 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | all | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against K | all | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | all | 16 | 7/16 | 6/16 | 13/16 | 12/16 | **mixed** | 12/16, 10/16 | 6.41 vs 5.73 | 10.18 vs 10.53 | 4/16, 6/16 | -, - |
| BTC (BTCUSDm) | HF200 against K | all | 16 | 4/16 | 2/16 | 13/16 | 9/16 | **mixed** | 10/16, 8/16 | 6.41 vs 4.08 | 10.18 vs 5.17 | 6/16, 5/16 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | all | 16 | 5/16 | 4/16 | 10/16 | 6/16 | **mixed** | 7/16, 4/16 | 6.41 vs 4.08 | 10.18 vs 5.46 | 5/16, 4/16 | -, - |
| BTC (BTCUSDm) | XAT against X0 | all | 4 | 2/4 | 3/4 | 1/4 | 2/4 | **mixed** | 3/4, 3/4 | 5.42 vs 6.81 | 2.07 vs 4.06 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | FS against F0 | all | 12 | 3/12 | 4/12 | 6/12 | 6/12 | **does not help** | 4/12, 6/12 | 5.18 vs 6.20 | 3.28 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | all | 12 | 6/12 | 5/12 | 4/12 | 6/12 | **does not help** | 5/12, 3/12 | -0.39 vs 6.20 | 0.50 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | all | 7 | 4/7 | 5/7 | 4/7 | 6/7 | **helps** | 5/7, 6/7 | 10.54 vs 6.46 | 4.15 vs 10.26 | -, - | -, - |
| Gold (XAUUSDm) | AG-PPST against F0 | tf 4H | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against K | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | tf 4H | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 1/4 | -1.94 vs 3.30 | 3.93 vs 9.52 | 3/4, 3/4 | 0/4, 1/4 |
| Gold (XAUUSDm) | AG-PMAX against K | tf 4H | 4 | 1/4 | 1/4 | 0/4 | 1/4 | **does not help** | 0/4, 0/4 | -1.94 vs 1.16 | 3.93 vs 11.86 | 2/4, 2/4 | 4/4, 3/4 |
| Gold (XAUUSDm) | AG-ST against F0 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against K | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | tf 4H | 16 | 9/16 | 9/16 | 3/16 | 7/16 | **mixed** | 4/16, 8/16 | 2.45 vs 0.64 | 8.76 vs 10.41 | 12/16, 12/16 | 3/16, 3/16 |
| Gold (XAUUSDm) | HF200 against K | tf 4H | 16 | 13/16 | 11/16 | 6/16 | 8/16 | **mixed** | 6/16, 8/16 | 2.45 vs 0.28 | 8.76 vs 11.86 | 8/16, 8/16 | 10/16, 10/16 |
| Gold (XAUUSDm) | HF200 against E200 | tf 4H | 16 | 11/16 | 9/16 | 2/16 | 5/16 | **mixed** | 2/16, 5/16 | 2.45 vs 0.46 | 8.76 vs 12.94 | 8/16, 8/16 | 11/16, 11/16 |
| Gold (XAUUSDm) | XAT against X0 | tf 4H | 4 | 0/4 | 1/4 | 0/4 | 4/4 | **mixed** | 0/4, 3/4 | -0.66 vs 0.34 | 4.90 vs 18.75 | 3/4, 4/4 | 3/4, 1/4 |
| Gold (XAUUSDm) | FS against F0 | tf 4H | 12 | 4/12 | 4/12 | 5/12 | 5/12 | **does not help** | 5/12, 5/12 | 0.03 vs 0.64 | 9.11 vs 13.83 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | tf 4H | 12 | 2/12 | 1/12 | 4/12 | 6/12 | **does not help** | 5/12, 5/12 | -1.16 vs 0.64 | 8.94 vs 13.83 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | tf 4H | 7 | 4/7 | 6/7 | 0/7 | 1/7 | **mixed** | 0/7, 2/7 | 2.17 vs 0.28 | 0.76 vs 10.36 | -, - | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | tf 4H | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against K | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | tf 4H | 4 | 0/4 | 0/4 | 1/4 | 1/4 | **does not help** | 0/4, 0/4 | -2.36 vs 5.73 | 0.06 vs 11.26 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-PMAX against K | tf 4H | 4 | 0/4 | 0/4 | 0/4 | 0/4 | **does not help** | 0/4, 0/4 | -2.36 vs 4.00 | 0.06 vs 6.23 | 0/4, 1/4 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | tf 4H | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against K | tf 4H | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | tf 4H | 16 | 7/16 | 6/16 | 13/16 | 12/16 | **mixed** | 12/16, 10/16 | 6.41 vs 5.73 | 10.18 vs 10.53 | 4/16, 6/16 | -, - |
| BTC (BTCUSDm) | HF200 against K | tf 4H | 16 | 4/16 | 2/16 | 13/16 | 9/16 | **mixed** | 10/16, 8/16 | 6.41 vs 4.08 | 10.18 vs 5.17 | 6/16, 5/16 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | tf 4H | 16 | 5/16 | 4/16 | 10/16 | 6/16 | **mixed** | 7/16, 4/16 | 6.41 vs 4.08 | 10.18 vs 5.46 | 5/16, 4/16 | -, - |
| BTC (BTCUSDm) | XAT against X0 | tf 4H | 4 | 2/4 | 3/4 | 1/4 | 2/4 | **mixed** | 3/4, 3/4 | 5.42 vs 6.81 | 2.07 vs 4.06 | 0/4, 0/4 | -, - |
| BTC (BTCUSDm) | FS against F0 | tf 4H | 12 | 3/12 | 4/12 | 6/12 | 6/12 | **does not help** | 4/12, 6/12 | 5.18 vs 6.20 | 3.28 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | tf 4H | 12 | 6/12 | 5/12 | 4/12 | 6/12 | **does not help** | 5/12, 3/12 | -0.39 vs 6.20 | 0.50 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | tf 4H | 7 | 4/7 | 5/7 | 4/7 | 6/7 | **helps** | 5/7, 6/7 | 10.54 vs 6.46 | 4.15 vs 10.26 | -, - | -, - |
| Gold (XAUUSDm) | AG-PPST against F0 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 2/2, 2/2 | 9.19 vs 9.20 | 14.08 vs 13.38 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PPST against K | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.19 vs 3.79 | 14.08 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | -1.94 vs 6.49 | 3.16 vs 12.16 | 2/2, 2/2 | 0/2, 1/2 |
| Gold (XAUUSDm) | AG-PMAX against K | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | -1.94 vs 4.43 | 3.16 vs 14.34 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | AG-PMAX against F0 | script ST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.59 vs 0.15 | 3.93 vs 8.92 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-PMAX against K | script ST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -1.59 vs -1.51 | 3.93 vs 10.79 | 0/2, 0/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | AG-ST against F0 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 9.54 vs 9.20 | 13.38 vs 13.38 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | AG-ST against K | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 9.54 vs 3.79 | 13.38 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | script ST | 2 | 2/2 | 2/2 | 0/2 | 1/2 | **mixed** | 0/2, 1/2 | 2.30 vs 0.15 | 3.19 vs 8.92 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script ST | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 2.30 vs -1.51 | 3.19 vs 10.79 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against E200 | script ST | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 2.30 vs -1.51 | 3.19 vs 10.79 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | script PPST | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.24 vs 6.49 | 12.15 vs 12.16 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script PPST | 2 | 2/2 | 0/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 5.24 vs 4.43 | 12.15 vs 14.34 | 1/2, 1/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against E200 | script PPST | 2 | 2/2 | 0/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 5.24 vs 4.43 | 12.15 vs 14.34 | 1/2, 1/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | script RMI | 2 | 2/2 | 2/2 | 0/2 | 1/2 | **mixed** | 0/2, 1/2 | 0.83 vs 0.49 | 7.22 vs 11.89 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against K | script RMI | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 0.83 vs -2.76 | 7.22 vs 1.53 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against E200 | script RMI | 2 | 0/2 | 1/2 | 0/2 | 1/2 | **does not help** | 0/2, 1/2 | 0.83 vs 0.73 | 7.22 vs 12.94 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | script PS | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 1.99 vs 0.11 | 8.43 vs 7.12 | 2/2, 2/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | HF200 against K | script PS | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 1.99 vs 0.68 | 8.43 vs 6.72 | 1/2, 1/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | HF200 against E200 | script PS | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 1.99 vs 0.68 | 8.43 vs 6.72 | 1/2, 1/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | HF200 against F0 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.48 vs 9.20 | 11.45 vs 13.38 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 7.48 vs 3.79 | 11.45 vs 17.47 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against E200 | script PMAX | 2 | 2/2 | 1/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 7.48 vs 6.14 | 11.45 vs 16.07 | 0/2, 0/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against F0 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.05 vs 1.05 | 31.88 vs 31.88 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script SMB | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 1.05 vs 1.61 | 31.88 vs 30.23 | 0/2, 0/2 | 1/2, 1/2 |
| Gold (XAUUSDm) | HF200 against E200 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 1.05 vs 1.39 | 31.88 vs 32.41 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against F0 | script VST | 2 | 1/2 | 1/2 | 0/2 | 2/2 | **mixed** | 0/2, 2/2 | -3.86 vs -4.21 | 11.97 vs 17.48 | 1/2, 1/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script VST | 2 | 1/2 | 1/2 | 0/2 | 2/2 | **mixed** | 0/2, 2/2 | -3.86 vs -4.21 | 11.97 vs 17.48 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against E200 | script VST | 2 | 1/2 | 1/2 | 0/2 | 2/2 | **mixed** | 0/2, 2/2 | -3.86 vs -4.21 | 11.97 vs 17.48 | 0/2, 0/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against F0 | script AT | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 4.83 vs 2.50 | -2.38 vs 4.80 | 2/2, 2/2 | 0/2, 0/2 |
| Gold (XAUUSDm) | HF200 against K | script AT | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 4.83 vs 0.29 | -2.38 vs 10.05 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | HF200 against E200 | script AT | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 0/2, 0/2 | 4.83 vs 0.29 | -2.38 vs 10.05 | 2/2, 2/2 | 2/2, 2/2 |
| Gold (XAUUSDm) | XAT against X0 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 2/2 | **mixed** | 0/2, 1/2 | -0.66 vs 1.05 | 6.24 vs 31.88 | 1/2, 2/2 | 2/2, 1/2 |
| Gold (XAUUSDm) | XAT against X0 | script PS | 2 | 0/2 | 1/2 | 0/2 | 2/2 | **mixed** | 0/2, 2/2 | -0.45 vs 0.11 | 3.27 vs 7.12 | 2/2, 2/2 | 1/2, 0/2 |
| Gold (XAUUSDm) | FS against F0 | script PPST | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -0.09 vs 6.49 | 5.87 vs 12.16 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 1/2 | **does not help** | 0/2, 0/2 | 0.01 vs 6.49 | 2.00 vs 12.16 | -, - | -, - |
| Gold (XAUUSDm) | FS against F0 | script RMI | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 1/2, 1/2 | 0.99 vs 0.49 | 9.74 vs 11.89 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script RMI | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | -1.87 vs 0.49 | 10.63 vs 11.89 | -, - | -, - |
| Gold (XAUUSDm) | FS against F0 | script PS | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -2.37 vs 0.11 | 6.12 vs 7.12 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script PS | 2 | 0/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 1.09 vs 0.11 | 7.24 vs 7.12 | -, - | -, - |
| Gold (XAUUSDm) | FS against F0 | script PMAX | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 1.65 vs 9.20 | 8.54 vs 13.38 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script PMAX | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 1/2, 1/2 | -0.51 vs 9.20 | 3.08 vs 13.38 | -, - | -, - |
| Gold (XAUUSDm) | FS against F0 | script SMB | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 1/2, 1/2 | 0.29 vs 1.05 | 34.22 vs 31.88 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script SMB | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -6.31 vs 1.05 | 16.07 vs 31.88 | -, - | -, - |
| Gold (XAUUSDm) | FS against F0 | script VST | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | -1.47 vs -4.21 | 17.29 vs 17.48 | -, - | -, - |
| Gold (XAUUSDm) | FR against F0 | script VST | 2 | 2/2 | 0/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | -4.05 vs -4.21 | 17.66 vs 17.48 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script ST | 1 | 1/1 | 1/1 | 0/1 | 1/1 | **mixed** | 0/1, 1/1 | 2.17 vs -0.25 | 7.65 vs 8.89 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script PPST | 1 | 1/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | 7.27 vs 6.93 | -1.57 vs 10.09 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script RMI | 1 | 1/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 1/1 | 5.45 vs 0.28 | 0.76 vs 10.36 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script PS | 1 | 0/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | 0.21 vs 0.56 | 2.03 vs 7.53 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script PMAX | 1 | 0/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | 6.87 vs 9.68 | -4.38 vs 10.47 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script SMB | 1 | 0/1 | 0/1 | 0/1 | 0/1 | **does not help** | 0/1, 0/1 | -3.03 vs 0.11 | 3.09 vs 29.97 | -, - | -, - |
| Gold (XAUUSDm) | XM2 against X0 | script VST | 1 | 1/1 | 1/1 | 0/1 | 0/1 | **mixed** | 0/1, 0/1 | -2.20 vs -5.36 | 0.45 vs 17.67 | -, - | -, - |
| BTC (BTCUSDm) | AG-PPST against F0 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 7.27 vs 7.27 | 14.56 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PPST against K | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.27 vs 8.80 | 14.56 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 5.37 | -0.47 vs 12.79 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against K | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -0.57 vs 5.93 | -0.47 vs 4.81 | 0/2, 1/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against F0 | script ST | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | -5.37 vs 6.24 | 2.33 vs 9.47 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-PMAX against K | script ST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | -5.37 vs 3.76 | 2.33 vs 8.27 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against F0 | script PMAX | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 2/2 | 7.61 vs 7.27 | 14.88 vs 14.88 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | AG-ST against K | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.61 vs 8.80 | 14.88 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script ST | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 5.98 vs 6.24 | 10.91 vs 9.47 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script ST | 2 | 2/2 | 1/2 | 1/2 | 1/2 | **mixed** | 1/2, 1/2 | 5.98 vs 3.76 | 10.91 vs 8.27 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script ST | 2 | 2/2 | 1/2 | 1/2 | 1/2 | **mixed** | 1/2, 1/2 | 5.98 vs 3.76 | 10.91 vs 8.27 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script PPST | 2 | 2/2 | 2/2 | 2/2 | 1/2 | **mixed** | 2/2, 1/2 | 6.46 vs 5.37 | 12.53 vs 12.79 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script PPST | 2 | 1/2 | 1/2 | 2/2 | 1/2 | **mixed** | 2/2, 0/2 | 6.46 vs 5.93 | 12.53 vs 4.81 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script PPST | 2 | 1/2 | 1/2 | 2/2 | 1/2 | **mixed** | 2/2, 0/2 | 6.46 vs 5.93 | 12.53 vs 4.81 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script RMI | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.28 vs 17.05 | 9.27 vs 11.13 | 0/2, 2/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script RMI | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.28 vs 10.09 | 9.27 vs 8.87 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script RMI | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 9.28 vs 8.47 | 9.27 vs 1.86 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script PS | 2 | 1/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 1/2 | -4.11 vs -3.70 | 3.98 vs 2.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script PS | 2 | 0/2 | 0/2 | 2/2 | 1/2 | **mixed** | 0/2, 1/2 | -4.11 vs 1.08 | 3.98 vs -0.54 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script PS | 2 | 0/2 | 0/2 | 2/2 | 1/2 | **mixed** | 0/2, 1/2 | -4.11 vs 1.08 | 3.98 vs -0.54 | 1/2, 1/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 7.80 vs 7.27 | 15.06 vs 14.88 | 2/2, 2/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script PMAX | 2 | 0/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 7.80 vs 8.80 | 15.06 vs 6.29 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script PMAX | 2 | 1/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 0/2 | 7.80 vs 5.87 | 15.06 vs 12.66 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 18.30 vs 18.30 | 8.42 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script SMB | 2 | 1/2 | 0/2 | 2/2 | 2/2 | **mixed** | 2/2, 2/2 | 18.30 vs 8.06 | 8.42 vs 1.90 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script SMB | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 18.30 vs 19.44 | 8.42 vs 9.47 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script VST | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 0/2 | 0.46 vs 2.68 | -2.21 vs -1.92 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script VST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.46 vs 2.68 | -2.21 vs -1.39 | 2/2, 1/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script VST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.46 vs 2.68 | -2.21 vs -1.39 | 2/2, 1/2 | -, - |
| BTC (BTCUSDm) | HF200 against F0 | script AT | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.59 vs -0.85 | 11.88 vs 10.60 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against K | script AT | 2 | 0/2 | 0/2 | 2/2 | 0/2 | **mixed** | 1/2, 0/2 | 3.59 vs 0.50 | 11.88 vs 7.46 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | HF200 against E200 | script AT | 2 | 0/2 | 0/2 | 2/2 | 0/2 | **mixed** | 1/2, 0/2 | 3.59 vs 0.50 | 11.88 vs 7.46 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | XAT against X0 | script SMB | 2 | 0/2 | 1/2 | 1/2 | 2/2 | **mixed** | 1/2, 2/2 | 5.42 vs 18.30 | 5.64 vs 8.25 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | XAT against X0 | script PS | 2 | 2/2 | 2/2 | 0/2 | 0/2 | **mixed** | 2/2, 1/2 | 5.17 vs -3.70 | -1.92 vs 2.74 | 0/2, 0/2 | -, - |
| BTC (BTCUSDm) | FS against F0 | script PPST | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 3.44 vs 5.37 | 0.41 vs 12.79 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script PPST | 2 | 1/2 | 1/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.23 vs 5.37 | -0.58 vs 12.79 | -, - | -, - |
| BTC (BTCUSDm) | FS against F0 | script RMI | 2 | 1/2 | 1/2 | 2/2 | 2/2 | **mixed** | 1/2, 2/2 | 7.17 vs 17.05 | 5.58 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script RMI | 2 | 1/2 | 1/2 | 1/2 | 2/2 | **mixed** | 1/2, 1/2 | 1.33 vs 17.05 | 4.27 vs 11.13 | -, - | -, - |
| BTC (BTCUSDm) | FS against F0 | script PS | 2 | 2/2 | 2/2 | 2/2 | 2/2 | **helps** | 2/2, 2/2 | 3.26 vs -3.70 | 1.65 vs 2.74 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script PS | 2 | 2/2 | 1/2 | 1/2 | 1/2 | **mixed** | 2/2, 0/2 | -3.69 vs -3.70 | 0.27 vs 2.74 | -, - | -, - |
| BTC (BTCUSDm) | FS against F0 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 6.06 vs 7.27 | 7.85 vs 14.88 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script PMAX | 2 | 0/2 | 0/2 | 0/2 | 0/2 | **does not help** | 0/2, 0/2 | 0.05 vs 7.27 | -0.88 vs 14.88 | -, - | -, - |
| BTC (BTCUSDm) | FS against F0 | script SMB | 2 | 0/2 | 1/2 | 1/2 | 1/2 | **does not help** | 1/2, 1/2 | 7.34 vs 18.30 | 6.04 vs 8.25 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script SMB | 2 | 0/2 | 0/2 | 1/2 | 2/2 | **mixed** | 0/2, 0/2 | -0.98 vs 18.30 | 6.24 vs 8.25 | -, - | -, - |
| BTC (BTCUSDm) | FS against F0 | script VST | 2 | 0/2 | 0/2 | 1/2 | 1/2 | **does not help** | 0/2, 1/2 | 1.17 vs 2.68 | -1.48 vs -1.92 | -, - | -, - |
| BTC (BTCUSDm) | FR against F0 | script VST | 2 | 2/2 | 2/2 | 1/2 | 1/2 | **mixed** | 2/2, 2/2 | 3.73 vs 2.68 | -1.21 vs -1.92 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script ST | 1 | 1/1 | 1/1 | 0/1 | 1/1 | **mixed** | 1/1, 1/1 | 10.94 vs 6.46 | 4.15 vs 10.26 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script PPST | 1 | 1/1 | 1/1 | 1/1 | 1/1 | **helps** | 1/1, 1/1 | 10.54 vs 5.32 | 2.93 vs 12.27 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script RMI | 1 | 1/1 | 1/1 | 0/1 | 1/1 | **mixed** | 1/1, 1/1 | 25.27 vs 16.52 | 4.39 vs 10.79 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script PS | 1 | 1/1 | 1/1 | 1/1 | 1/1 | **helps** | 1/1, 1/1 | 5.47 vs -3.82 | 4.86 vs 2.17 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script PMAX | 1 | 0/1 | 1/1 | 1/1 | 1/1 | **mixed** | 1/1, 1/1 | 10.09 vs 7.58 | 11.59 vs 15.22 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script SMB | 1 | 0/1 | 0/1 | 1/1 | 1/1 | **mixed** | 0/1, 1/1 | 19.56 vs 19.40 | 2.17 vs 4.81 | -, - | -, - |
| BTC (BTCUSDm) | XM2 against X0 | script VST | 1 | 0/1 | 0/1 | 0/1 | 0/1 | **does not help** | 0/1, 0/1 | 0.14 vs 4.15 | 0.46 vs -0.41 | -, - | -, - |

## 11. Long only against both sides (C8) (7.12)

The question: does trading long only help? (C8)

| Symbol | Comparison | Within | Pairs | d wins (net) | d wins (P/DD) | v wins (net) | v wins (P/DD) | Word | dv wins (net, P/DD; information) | d R14/yr (median, first vs against) | v R14/yr (median) | e1 wins (net, P/DD; information) | e2 wins (net, P/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | LO against LS | all | 330 | 211/330 | 233/330 | 185/330 | 207/327 | **helps** | 191/330, 220/330 | 0.15 vs -0.18 | 9.51 vs 7.45 | 267/317, 271/307 | 132/289, 130/289 |
| BTC (BTCUSDm) | LO against LS | all | 333 | 121/333 | 123/333 | 179/333 | 189/333 | **mixed** | 164/333, 177/333 | 2.01 vs 2.89 | 4.01 vs 3.98 | 222/280, 250/275 | -, - |
| Gold (XAUUSDm) | LO against LS | tf 1H | 88 | 59/88 | 57/88 | 67/88 | 70/88 | **helps** | 66/88, 69/88 | -0.14 vs -1.37 | 13.29 vs 5.47 | 76/88, 86/88 | 46/85, 47/85 |
| Gold (XAUUSDm) | LO against LS | tf 4H | 179 | 97/179 | 120/179 | 90/179 | 110/179 | **helps** | 84/179, 109/179 | 0.93 vs 0.56 | 8.95 vs 8.71 | 152/166, 152/166 | 63/163, 61/163 |
| Gold (XAUUSDm) | LO against LS | tf 1D | 63 | 55/63 | 56/63 | 28/63 | 27/60 | **mixed** | 41/63, 42/63 | -0.33 vs -1.35 | 3.63 vs 3.33 | 39/63, 33/53 | 23/41, 22/41 |
| BTC (BTCUSDm) | LO against LS | tf 1H | 88 | 54/88 | 48/88 | 67/88 | 62/88 | **helps** | 65/88, 68/88 | 2.91 vs 7.02 | 10.28 vs 6.95 | 65/73, 72/73 | -, - |
| BTC (BTCUSDm) | LO against LS | tf 4H | 182 | 45/182 | 53/182 | 88/182 | 99/182 | **mixed** | 71/182, 80/182 | 2.25 vs 3.42 | 4.96 vs 5.15 | 122/166, 148/166 | -, - |
| BTC (BTCUSDm) | LO against LS | tf 1D | 63 | 22/63 | 22/63 | 24/63 | 28/63 | **does not help** | 28/63, 29/63 | 1.16 vs 1.53 | 0.67 vs 0.83 | 35/41, 30/36 | -, - |
| Gold (XAUUSDm) | LO against LS | script ST | 40 | 31/40 | 32/40 | 16/40 | 25/40 | **mixed** | 17/40, 27/40 | -0.39 vs -1.05 | 9.60 vs 8.76 | 34/40, 38/40 | 20/37, 24/37 |
| Gold (XAUUSDm) | LO against LS | script PPST | 39 | 22/39 | 27/39 | 28/39 | 29/39 | **helps** | 29/39, 32/39 | 1.86 vs 2.07 | 10.20 vs 7.51 | 35/37, 35/37 | 14/34, 15/34 |
| Gold (XAUUSDm) | LO against LS | script RMI | 37 | 20/37 | 24/37 | 24/37 | 24/36 | **helps** | 20/37, 20/37 | 0.71 vs 0.28 | 7.08 vs 4.27 | 25/35, 26/28 | 22/34, 20/34 |
| Gold (XAUUSDm) | LO against LS | script PS | 45 | 19/45 | 23/45 | 15/45 | 14/44 | **mixed** | 16/45, 17/45 | 0.72 vs 1.02 | 6.27 vs 6.96 | 32/42, 31/40 | 23/34, 20/34 |
| Gold (XAUUSDm) | LO against LS | script PMAX | 43 | 27/43 | 31/43 | 28/43 | 33/43 | **helps** | 28/43, 33/43 | 2.26 vs 2.64 | 11.14 vs 10.13 | 38/41, 36/41 | 10/38, 12/38 |
| Gold (XAUUSDm) | LO against LS | script SMB | 39 | 26/39 | 22/39 | 37/39 | 38/39 | **helps** | 38/39, 38/39 | -0.09 vs -0.66 | 16.97 vs 13.17 | 29/37, 31/37 | 13/30, 9/30 |
| Gold (XAUUSDm) | LO against LS | script VST | 48 | 40/48 | 39/48 | 20/48 | 21/47 | **mixed** | 27/48, 28/48 | -0.38 vs -2.57 | 10.59 vs 7.47 | 37/46, 36/45 | 12/44, 14/44 |
| Gold (XAUUSDm) | LO against LS | script AT | 39 | 26/39 | 35/39 | 17/39 | 23/39 | **mixed** | 16/39, 25/39 | 0.28 vs 0.06 | 6.69 vs 3.33 | 37/39, 38/39 | 18/38, 16/38 |
| BTC (BTCUSDm) | LO against LS | script ST | 40 | 10/40 | 10/40 | 15/40 | 15/40 | **does not help** | 10/40, 12/40 | 2.95 vs 4.16 | 5.67 vs 7.17 | 30/37, 36/37 | -, - |
| BTC (BTCUSDm) | LO against LS | script PPST | 39 | 7/39 | 8/39 | 26/39 | 24/39 | **mixed** | 15/39, 15/39 | 0.19 vs 1.83 | 1.21 vs 0.84 | 32/34, 32/34 | -, - |
| BTC (BTCUSDm) | LO against LS | script RMI | 38 | 11/38 | 12/38 | 21/38 | 22/38 | **mixed** | 17/38, 21/38 | 5.79 vs 9.05 | 3.76 vs 6.11 | 26/34, 31/34 | -, - |
| BTC (BTCUSDm) | LO against LS | script PS | 45 | 27/45 | 29/45 | 22/45 | 26/45 | **mixed** | 28/45, 23/45 | -0.93 vs -1.84 | 4.07 vs 3.56 | 29/35, 34/35 | -, - |
| BTC (BTCUSDm) | LO against LS | script PMAX | 43 | 7/43 | 7/43 | 33/43 | 30/43 | **mixed** | 21/43, 30/43 | 3.88 vs 6.03 | 5.48 vs 5.13 | 37/38, 36/38 | -, - |
| BTC (BTCUSDm) | LO against LS | script SMB | 39 | 11/39 | 17/39 | 36/39 | 37/39 | **mixed** | 35/39, 35/39 | 8.30 vs 8.54 | 6.26 vs 4.13 | 17/30, 26/30 | -, - |
| BTC (BTCUSDm) | LO against LS | script VST | 49 | 20/49 | 13/49 | 13/49 | 16/49 | **does not help** | 15/49, 17/49 | 0.13 vs 1.86 | -0.35 vs 0.99 | 21/33, 19/28 | -, - |
| BTC (BTCUSDm) | LO against LS | script AT | 40 | 28/40 | 27/40 | 13/40 | 19/40 | **mixed** | 23/40, 24/40 | 2.03 vs -0.73 | 5.77 vs 5.83 | 30/39, 36/39 | -, - |

Rows of a comparison without a counterpart in the grid (`comparisons_unmatched.csv`):

| Comparison | Rows |
|---|---|
| each script against Supertrend | 124 |
| the EMA against the SMA (C1) | 84 |

## 12. The champions and the finalists, with their exam words (7.4, 7.6)

The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R (7.8).

Per symbol, the frozen champions (FINALISTS.md), in 7.4's order (P/DD over dv at x1.0); the VST information champion is examined with them, never a finalist (1.4 question 5):

| Symbol | # | Role | Family | Row | dv P/DD | d P/DD | d net | v net | dv net | dv R / trade | dv R / year | dv R14 / year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | 1 | finalist | ST | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | 5.590 | 1.583 | $161 | $1,461 | $1,621 | 0.436 | 5.42 | 5.42 |
| Gold (XAUUSDm) | 2 | finalist | SMB | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | 5.409 | 1.076 | $161 | $679 | $840 | 0.492 | 3.86 | 3.86 |
| Gold (XAUUSDm) | 3 | finalist | AT | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | 5.080 | 1.685 | $174 | $1,007 | $1,181 | 0.411 | 5.05 | 5.05 |
| Gold (XAUUSDm) | 4 | champion | PS | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | 4.645 | 1.050 | $109 | $1,108 | $1,218 | 0.418 | 4.20 | 4.20 |
| Gold (XAUUSDm) | 5 | champion | PPST | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 3.890 | 1.882 | $344 | $1,302 | $1,646 | 0.446 | 6.84 | 6.84 |
| BTC (BTCUSDm) | 1 | finalist | PMAX | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | 4.064 | 2.296 | $273 | $430 | $693 | 0.271 | 6.61 | 6.61 |
| BTC (BTCUSDm) | 2 | finalist | PPST | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 3.878 | 2.285 | $345 | $393 | $737 | 0.252 | 4.85 | 4.85 |

**The data rule's waived windows (3.7: a required window that is not examinable (data) cannot be passed):** none. The data rule keeps every required window (Gold (XAUUSDm) e1 and e2; BTC (BTCUSDm) e1; `data_status.csv`'s required_waived is empty), so no champion is held to "pass the windows that remain".

Each window's length in years (7.6: P/DD >= 0.5 is not scaled by length, so it is a much stricter bar on a short window than on e1 or e2), its word (7.6: both legs at x1.0; the relative leg in R14 per year against the matched Supertrend row ST|tf|side|F0|X0|S2), the labels and notes beside it, buy-and-hold of 0.01 lot over the same window (net, max drawdown, P/DD) and the exposure-matched buy-and-hold (7.7), and the verdict (gold: e1 and e2; BTC: e1). e0 and the forward re-scores are information-weighted: they never turn a pass into a fail or the reverse.

| Symbol | Role | Row | Window | Years | Weight | Word | Net | P/DD | Trades | R14/yr | Matched R14/yr | R14/trade | B&H net | B&H max DD | B&H P/DD | B&H exposure-matched | Against B&H | Labels and notes | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | 2.14 | required | **fails** | -$1 | -0.01 | 36 | 2.99 | 9.27 | 0.177 | $692 | $309 | 2.24 | $141 |  | not a clean test; soft leak (idea) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | 1.86 | required | **fails** | -$3 | -0.03 | 21 | -0.32 | 2.15 | -0.029 | $51 | $206 | 0.25 | $6 |  |  | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e0 | 0.75 | information-weighted | **not examinable (warm-up)** | - | - | - | - | - | - | - | - | - | - |  | short window; the weaker merge check (7 days) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -28.16 | - | -$304 | $496 | -0.61 | $-0 |  | short window | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | 2.14 | required | **makes money, but no better than Supertrend** | $109 | 1.87 | 18 | 5.69 | 9.27 | 0.675 | $692 | $309 | 2.24 | $61 |  | matched row not clean; soft leak (idea) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | 1.86 | required | **passes** | $57 | 1.82 | 6 | 3.18 | 2.15 | 0.987 | $51 | $206 | 0.25 | $3 | evidence of an edge over holding the market | thin | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | 0.75 | information-weighted | **fails** | -$96 | -0.77 | 5 | -6.88 | -2.53 | -1.036 | -$84 | $252 | -0.33 | -$5 |  | short window; the weaker merge check (7 days) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -28.16 | - | -$304 | $496 | -0.61 | $-0 |  | short window | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | 2.14 | required | **fails** | -$59 | -0.32 | 36 | -1.27 | 9.27 | -0.075 | $692 | $309 | 2.24 | $104 |  | matched row not clean; soft leak (idea) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | 1.86 | required | **passes** | $53 | 0.89 | 20 | 2.57 | 2.15 | 0.239 | $51 | $206 | 0.25 | $6 | evidence of an edge over holding the market |  | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e0 | 0.75 | information-weighted | **not examinable (warm-up)** | - | - | - | - | - | - | - | - | - | - |  | short window; the weaker merge check (7 days) | fails the exam |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -28.16 | - | -$304 | $496 | -0.61 | $-0 |  | short window | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | 2.14 | required | **fails** | -$73 | -0.46 | 31 | -0.79 | 0.16 | -0.054 | $692 | $309 | 2.24 | $71 |  | matched row not clean; outcome-adjacent counts were seen before the freeze (11, item 9) | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | 1.86 | required | **passes** | $59 | 1.47 | 15 | 3.10 | 1.99 | 0.385 | $51 | $206 | 0.25 | $5 | evidence of an edge over holding the market | outcome-adjacent counts were seen before the freeze (11, item 9) | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e0 | 0.75 | information-weighted | **not examinable (warm-up)** | - | - | - | - | - | - | - | - | - | - |  | short window; the weaker merge check (7 days); outcome-adjacent counts were seen before the freeze (11, item 9) | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fwd | 0.04 | information | **passes** | $176 | 4.35 | 1 | 56.19 | -56.33 | 2.000 | -$304 | $496 | -0.61 | -$45 | evidence of an edge over holding the market | short window; outcome-adjacent counts were seen before the freeze (11, item 9) | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 2.14 | required | **fails** | -$264 | -0.69 | 43 | -2.04 | 0.16 | -0.101 | $692 | $309 | 2.24 | $177 |  | matched row not clean | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | 1.86 | required | **passes** | $82 | 1.36 | 28 | 4.66 | 1.99 | 0.310 | $51 | $206 | 0.25 | $10 | evidence of an edge over holding the market |  | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | 0.75 | information-weighted | **not examinable (warm-up)** | - | - | - | - | - | - | - | - | - | - |  | short window; the weaker merge check (7 days) | fails the exam |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -56.33 | - | -$304 | $496 | -0.61 | $-0 |  | short window | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | 2.14 | required | **fails** | -$49 | -0.64 | 53 | -4.93 | 34.82 | -0.198 | $226 | $99 | 2.28 | $56 |  | matched row not clean | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | 0.62 | information-weighted | **passes** | $24 | 2.61 | 16 | 12.60 | -4.44 | 0.487 | -$6 | $42 | -0.14 | -$2 | evidence of an edge over holding the market | short window; the weaker merge check (7 days) | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -26.15 | - | -$109 | $164 | -0.66 | $-0 |  | short window | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 2.14 | required | **makes money, but no better than Supertrend** | $18 | 0.56 | 41 | 3.63 | 34.82 | 0.189 | $226 | $99 | 2.28 | $50 |  | matched row not clean | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | 0.62 | information-weighted | **beats Supertrend, but loses** | -$2 | -0.13 | 12 | 1.40 | -4.44 | 0.072 | -$6 | $42 | -0.14 | -$1 |  | short window; the weaker merge check (7 days) | fails the exam |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0.04 | information | **beats Supertrend, but loses** | $0 | - | 0 | 0.00 | -26.15 | - | -$109 | $164 | -0.66 | $-0 |  | short window | fails the exam |

Information beside the words (7.6): gross of spread (x0), and without the trades across a hole or holding a flagged bar (3.7):

| Row | Window | Word x0 | Net x0 | P/DD x0 | Word without them | Net without them | P/DD without them | Trades across holes left out | Trades with a flagged bar left out |
|---|---|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | fails | $11 | 0.07 | beats Supertrend, but loses | -$7 | -0.04 | 3 | 0 |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | fails | $2 | 0.03 | beats Supertrend, but loses | $3 | 0.05 | 3 | 0 |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e0 | not examinable (warm-up) | - | - | not examinable (warm-up) | - | - | - | - |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | makes money, but no better than Supertrend | $112 | 1.96 | passes | $114 | 2.47 | 2 | 0 |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | passes | $57 | 1.87 | passes | $44 | 1.43 | 1 | 0 |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | fails | -$58 | -0.67 | fails | -$96 | -0.77 | 0 | 0 |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | fails | -$47 | -0.26 | beats Supertrend, but loses | -$74 | -0.40 | 2 | 0 |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | passes | $76 | 1.50 | passes | $55 | 1.10 | 3 | 0 |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e0 | not examinable (warm-up) | - | - | not examinable (warm-up) | - | - | - | - |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | fails | -$22 | -0.14 | beats Supertrend, but loses | -$73 | -0.46 | 0 | 0 |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | makes money, but no better than Supertrend | $62 | 1.55 | passes | $34 | 0.85 | 1 | 0 |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e0 | not examinable (warm-up) | - | - | not examinable (warm-up) | - | - | - | - |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fwd | passes | $176 | 4.35 | passes | $176 | 4.35 | 0 | 0 |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | fails | -$247 | -0.67 | beats Supertrend, but loses | -$267 | -0.76 | 8 | 0 |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | passes | $88 | 1.52 | passes | $60 | 0.73 | 2 | 0 |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | not examinable (warm-up) | - | - | not examinable (warm-up) | - | - | - | - |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | fails | -$23 | -0.37 | fails | -$55 | -0.66 | 1 | 0 |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | passes | $25 | 3.09 | passes | $18 | 2.39 | 2 | 0 |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | makes money, but no better than Supertrend | $24 | 0.93 | makes money, but no better than Supertrend | $21 | 0.73 | 1 | 0 |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | beats Supertrend, but loses | -$0 | -0.01 | beats Supertrend, but loses | -$2 | -0.13 | 0 | 0 |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | beats Supertrend, but loses | $0 | - | beats Supertrend, but loses | $0 | - | 0 | 0 |

## 13. Each family's best row (7.11: the focus rows of the accounts)

| Symbol | Family | Row | Role |
|---|---|---|---|
| Gold (XAUUSDm) | ST | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist |
| Gold (XAUUSDm) | PPST | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion |
| Gold (XAUUSDm) | RMI | `XAUUSDm\|1D\|RMI\|RMI-ST\|LS\|F0\|X0\|S0` | not qualifying |
| Gold (XAUUSDm) | PS | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion |
| Gold (XAUUSDm) | PMAX | `XAUUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|XT2\|S2` | not qualifying |
| Gold (XAUUSDm) | SMB | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist |
| Gold (XAUUSDm) | VST | `XAUUSDm\|4H\|VST\|VS-F\|LO\|E200\|X0\|S2` | not qualifying |
| Gold (XAUUSDm) | AT | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist |
| Gold (XAUUSDm) | COMBO | `XAUUSDm\|4H\|COMBO\|ST\|LS\|HF200\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | ST | `BTCUSDm\|4H\|ST\|ST\|LS\|D50\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | PPST | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist |
| BTC (BTCUSDm) | RMI | `BTCUSDm\|1H\|RMI\|RMI\|LO\|F2-4H\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | PS | `BTCUSDm\|1D\|PS\|SNP-X\|LS\|F0\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | PMAX | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist |
| BTC (BTCUSDm) | SMB | `BTCUSDm\|4H\|SMB\|SMB\|LO\|E200\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | VST | `BTCUSDm\|4H\|VST\|VS-T\|LS\|STH\|X0\|S2` | not qualifying |
| BTC (BTCUSDm) | AT | `BTCUSDm\|4H\|AT\|AT\|LS\|E200\|XT2\|S2` | not qualifying |
| BTC (BTCUSDm) | COMBO | `BTCUSDm\|4H\|COMBO\|SMB\|LO\|F0\|XAT\|S2` | not qualifying |

## 14. Buy-and-hold of 0.01 lot on the run windows (7.7)

| Symbol | Window | Net x1.0 | Net x1.5 | Net x2.0 | Max DD | P/DD |
|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | d | $153 | $153 | $152 | $455 | 0.34 |
| Gold (XAUUSDm) | v | $1,815 | $1,814 | $1,813 | $1,741 | 1.04 |
| Gold (XAUUSDm) | dv | $1,971 | $1,970 | $1,970 | $1,741 | 1.13 |
| Gold (XAUUSDm) | cw | $1,966 | $1,965 | $1,965 | $1,723 | 1.14 |
| Gold (XAUUSDm) | cw-a | $153 | $153 | $152 | $455 | 0.34 |
| Gold (XAUUSDm) | cw-b | $1,809 | $1,809 | $1,808 | $1,723 | 1.05 |
| BTC (BTCUSDm) | d | $132 | $132 | $132 | $535 | 0.25 |
| BTC (BTCUSDm) | v | $291 | $291 | $291 | $685 | 0.42 |
| BTC (BTCUSDm) | dv | $424 | $423 | $423 | $685 | 0.62 |
| BTC (BTCUSDm) | cw | $484 | $484 | $484 | $685 | 0.71 |
| BTC (BTCUSDm) | cw-a | $132 | $132 | $132 | $535 | 0.25 |
| BTC (BTCUSDm) | cw-b | $351 | $351 | $351 | $685 | 0.51 |
| EURUSD (EURUSDm) | cw | -$108 | -$108 | -$109 | $281 | -0.38 |
| EURUSD (EURUSDm) | cw-a | -$120 | -$121 | -$121 | $281 | -0.43 |
| EURUSD (EURUSDm) | cw-b | $9 | $7 | $5 | $103 | 0.09 |
| GBPUSD (GBPUSDm) | cw | -$27 | -$28 | -$28 | $389 | -0.07 |
| GBPUSD (GBPUSDm) | cw-a | -$93 | -$93 | -$94 | $389 | -0.24 |
| GBPUSD (GBPUSDm) | cw-b | $61 | $59 | $57 | $133 | 0.46 |
| USDJPY (USDJPYm) | cw | $54,289 | $54,230 | $54,171 | $24,712 | 2.20 |
| USDJPY (USDJPYm) | cw-a | $37,713 | $37,654 | $37,595 | $24,712 | 1.53 |
| USDJPY (USDJPYm) | cw-b | $16,520 | $16,345 | $16,170 | $22,369 | 0.74 |
| Nasdaq (USTECm) | cw | $166 | $166 | $166 | $63 | 2.63 |
| Nasdaq (USTECm) | cw-a | $39 | $39 | $39 | $63 | 0.62 |
| Nasdaq (USTECm) | cw-b | $127 | $127 | $127 | $59 | 2.14 |

## 15. The base rate (7.7) and the reading of the passes against the null rate (7.8)

The same two legs and words for every row on every exam window it is examinable on, as shares of the rows of each set with a word there (`base_rate.csv`; the C7 rows have no words on e1 and e2):

| Symbol | Window | Rows | With a word | Void | passes | beats Supertrend, but loses | makes money, but no better than Supertrend | fails | Null rate (7.8) |
|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | e1 | all rows | 639 | 0 | 20% | 7% | 27% | 46% | 25% |
| Gold (XAUUSDm) | e1 | selectable rows | 466 | - | 22% | 8% | 26% | 45% | 25% |
| Gold (XAUUSDm) | e1 | VST information rows | 82 | - | 22% | 5% | 35% | 38% | 25% |
| Gold (XAUUSDm) | e1 | not-eligible rows | 39 | - | 15% | 15% | 13% | 56% | 25% |
| Gold (XAUUSDm) | e1 | qualifiers | 8 | - | 0% | 0% | 12% | 88% | 25% |
| Gold (XAUUSDm) | e1 | champions | 5 | - | 0% | 0% | 20% | 80% | 25% |
| Gold (XAUUSDm) | e1 | finalists | 3 | - | 0% | 0% | 33% | 67% | 25% |
| Gold (XAUUSDm) | e1 | selectable qualifiers | 8 | - | 0% | 0% | 12% | 88% | 25% |
| Gold (XAUUSDm) | e1 | selectable non-qualifiers | 458 | - | 22% | 8% | 26% | 44% | 25% |
| Gold (XAUUSDm) | e1 | buy-and-hold (its absolute leg) | 1 | - | 100% | 0% | 0% | 0% | - |
| Gold (XAUUSDm) | e2 | all rows | 583 | 0 | 21% | 18% | 1% | 60% | 25% |
| Gold (XAUUSDm) | e2 | selectable rows | 466 | - | 19% | 21% | 2% | 59% | 25% |
| Gold (XAUUSDm) | e2 | VST information rows | 78 | - | 23% | 9% | 0% | 68% | 25% |
| Gold (XAUUSDm) | e2 | not-eligible rows | 39 | - | 36% | 5% | 3% | 56% | 25% |
| Gold (XAUUSDm) | e2 | qualifiers | 8 | - | 75% | 0% | 0% | 25% | 25% |
| Gold (XAUUSDm) | e2 | champions | 5 | - | 80% | 0% | 0% | 20% | 25% |
| Gold (XAUUSDm) | e2 | finalists | 3 | - | 67% | 0% | 0% | 33% | 25% |
| Gold (XAUUSDm) | e2 | selectable qualifiers | 8 | - | 75% | 0% | 0% | 25% | 25% |
| Gold (XAUUSDm) | e2 | selectable non-qualifiers | 458 | - | 18% | 21% | 2% | 59% | 25% |
| Gold (XAUUSDm) | e2 | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | all rows | 382 | 0 | 19% | 36% | 1% | 44% | 25% |
| Gold (XAUUSDm) | e0 | selectable rows | 296 | - | 19% | 37% | 1% | 43% | 25% |
| Gold (XAUUSDm) | e0 | VST information rows | 46 | - | 20% | 41% | 0% | 39% | 25% |
| Gold (XAUUSDm) | e0 | not-eligible rows | 40 | - | 20% | 20% | 0% | 60% | 25% |
| Gold (XAUUSDm) | e0 | qualifiers | 1 | - | 0% | 0% | 0% | 100% | 25% |
| Gold (XAUUSDm) | e0 | champions | 1 | - | 0% | 0% | 0% | 100% | 25% |
| Gold (XAUUSDm) | e0 | finalists | 1 | - | 0% | 0% | 0% | 100% | 25% |
| Gold (XAUUSDm) | e0 | selectable qualifiers | 1 | - | 0% | 0% | 0% | 100% | 25% |
| Gold (XAUUSDm) | e0 | selectable non-qualifiers | 295 | - | 19% | 37% | 1% | 43% | 25% |
| Gold (XAUUSDm) | e0 | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | fwd | all rows | 672 | 0 | 7% | 80% | 0% | 13% | 25% |
| Gold (XAUUSDm) | fwd | selectable rows | 466 | - | 8% | 77% | 0% | 15% | 25% |
| Gold (XAUUSDm) | fwd | VST information rows | 82 | - | 1% | 83% | 0% | 16% | 25% |
| Gold (XAUUSDm) | fwd | not-eligible rows | 72 | - | 7% | 89% | 0% | 4% | 25% |
| Gold (XAUUSDm) | fwd | qualifiers | 8 | - | 12% | 88% | 0% | 0% | 25% |
| Gold (XAUUSDm) | fwd | champions | 5 | - | 20% | 80% | 0% | 0% | 25% |
| Gold (XAUUSDm) | fwd | finalists | 3 | - | 0% | 100% | 0% | 0% | 25% |
| Gold (XAUUSDm) | fwd | selectable qualifiers | 8 | - | 12% | 88% | 0% | 0% | 25% |
| Gold (XAUUSDm) | fwd | selectable non-qualifiers | 458 | - | 8% | 76% | 0% | 15% | 25% |
| Gold (XAUUSDm) | fwd | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | all rows | 583 | 0 | 1% | 0% | 0% | 99% | 5% |
| Gold (XAUUSDm) | e1 and e2 | selectable rows | 466 | - | 2% | 0% | 0% | 98% | 5% |
| Gold (XAUUSDm) | e1 and e2 | VST information rows | 78 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | not-eligible rows | 39 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | qualifiers | 8 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | champions | 5 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | finalists | 3 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | selectable qualifiers | 8 | - | 0% | 0% | 0% | 100% | 5% |
| Gold (XAUUSDm) | e1 and e2 | selectable non-qualifiers | 458 | - | 2% | 0% | 0% | 98% | 5% |
| Gold (XAUUSDm) | e1 and e2 | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |
| BTC (BTCUSDm) | e1 | all rows | 565 | 0 | 46% | 6% | 30% | 17% | 25% |
| BTC (BTCUSDm) | e1 | selectable rows | 466 | - | 46% | 7% | 32% | 15% | 25% |
| BTC (BTCUSDm) | e1 | VST information rows | 56 | - | 48% | 0% | 9% | 43% | 25% |
| BTC (BTCUSDm) | e1 | not-eligible rows | 43 | - | 47% | 0% | 42% | 12% | 25% |
| BTC (BTCUSDm) | e1 | qualifiers | 6 | - | 0% | 0% | 17% | 83% | 25% |
| BTC (BTCUSDm) | e1 | champions | 2 | - | 0% | 0% | 50% | 50% | 25% |
| BTC (BTCUSDm) | e1 | finalists | 2 | - | 0% | 0% | 50% | 50% | 25% |
| BTC (BTCUSDm) | e1 | selectable qualifiers | 6 | - | 0% | 0% | 17% | 83% | 25% |
| BTC (BTCUSDm) | e1 | selectable non-qualifiers | 460 | - | 47% | 7% | 32% | 14% | 25% |
| BTC (BTCUSDm) | e1 | buy-and-hold (its absolute leg) | 1 | - | 100% | 0% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | all rows | 455 | 0 | 15% | 61% | 0% | 23% | 25% |
| BTC (BTCUSDm) | e0 | selectable rows | 358 | - | 14% | 59% | 0% | 27% | 25% |
| BTC (BTCUSDm) | e0 | VST information rows | 36 | - | 8% | 83% | 0% | 8% | 25% |
| BTC (BTCUSDm) | e0 | not-eligible rows | 51 | - | 31% | 61% | 0% | 8% | 25% |
| BTC (BTCUSDm) | e0 | qualifiers | 5 | - | 60% | 40% | 0% | 0% | 25% |
| BTC (BTCUSDm) | e0 | champions | 2 | - | 50% | 50% | 0% | 0% | 25% |
| BTC (BTCUSDm) | e0 | finalists | 2 | - | 50% | 50% | 0% | 0% | 25% |
| BTC (BTCUSDm) | e0 | selectable qualifiers | 4 | - | 50% | 50% | 0% | 0% | 25% |
| BTC (BTCUSDm) | e0 | selectable non-qualifiers | 354 | - | 14% | 59% | 0% | 27% | 25% |
| BTC (BTCUSDm) | e0 | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |
| BTC (BTCUSDm) | fwd | all rows | 678 | 0 | 6% | 78% | 0% | 16% | 25% |
| BTC (BTCUSDm) | fwd | selectable rows | 466 | - | 8% | 74% | 0% | 18% | 25% |
| BTC (BTCUSDm) | fwd | VST information rows | 82 | - | 0% | 84% | 0% | 16% | 25% |
| BTC (BTCUSDm) | fwd | not-eligible rows | 78 | - | 3% | 88% | 0% | 9% | 25% |
| BTC (BTCUSDm) | fwd | qualifiers | 8 | - | 0% | 100% | 0% | 0% | 25% |
| BTC (BTCUSDm) | fwd | champions | 2 | - | 0% | 100% | 0% | 0% | 25% |
| BTC (BTCUSDm) | fwd | finalists | 2 | - | 0% | 100% | 0% | 0% | 25% |
| BTC (BTCUSDm) | fwd | selectable qualifiers | 6 | - | 0% | 100% | 0% | 0% | 25% |
| BTC (BTCUSDm) | fwd | selectable non-qualifiers | 460 | - | 8% | 73% | 0% | 19% | 25% |
| BTC (BTCUSDm) | fwd | buy-and-hold (its absolute leg) | 1 | - | 0% | 0% | 0% | 100% | - |

The champions' passes against the rate expected with no edge at all (7.8: about one window in four; about one gold champion in twenty for both of gold's windows), void champions left out (7.5 item 2: a 'void (look-ahead)' result is void; they are counted beside), with the thin passes, and 7.7's test of whether the dv selection carries out of sample (the share of qualifiers that pass against the share of selectable rows that do not qualify and pass):

| Symbol | Window | Champions examined | Passes | Expected with no edge | Thin passes | Void champions left out | Selectable qualifiers that pass | Selectable non-qualifiers that pass |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | e1 | 5 | 0 | 1.25 | 0 | 0 | 0% | 22% |
| Gold (XAUUSDm) | e2 | 5 | 4 | 1.25 | 1 | 0 | 75% | 18% |
| Gold (XAUUSDm) | e0 | 1 | 0 | 0.25 | 0 | 0 | 0% | 19% |
| Gold (XAUUSDm) | fwd | 5 | 1 | 1.25 | 0 | 0 | 12% | 8% |
| Gold (XAUUSDm) | e1 and e2 | 5 | 0 | 0.25 | - | 0 | 0% | 2% |
| BTC (BTCUSDm) | e1 | 2 | 0 | 0.50 | 0 | 0 | 0% | 47% |
| BTC (BTCUSDm) | e0 | 2 | 1 | 0.50 | 0 | 0 | 50% | 14% |
| BTC (BTCUSDm) | fwd | 2 | 0 | 0.50 | 0 | 0 | 0% | 8% |

## 16. The claims (section 8)

Per market and window, the claims by their word (8.1; all trades); the claim markets and e1 are information:

| Market | Window | Claims | holds | holds or is consistent (within noise) | holds in part | does not hold | cannot be tested here | other (not computed, no verdict) |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | cw | 60 | 26 | 9 | 14 | 10 | 0 | 1 |
| BTC (BTCUSDm) | cw | 59 | 24 | 8 | 15 | 8 | 2 | 2 |
| USDJPY (USDJPYm) | cw | 3 | 2 | 0 | 0 | 1 | 0 | 0 |
| XAUUSDm+BTCUSDm | cw | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| EURUSDm+GBPUSDm+USDJPYm | cw | 2 | 1 | 0 | 1 | 0 | 0 | 0 |
| Nasdaq (USTECm) | cw | 5 | 1 | 0 | 1 | 1 | 2 | 0 |
| EURUSD (EURUSDm) | cw | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| GBPUSD (GBPUSDm) | cw | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
|  | cw | 2 | 0 | 0 | 0 | 0 | 2 | 0 |
| Gold (XAUUSDm) | e1 | 60 | 15 | 13 | 14 | 9 | 8 | 1 |
| BTC (BTCUSDm) | e1 | 59 | 16 | 14 | 13 | 6 | 8 | 2 |
| USDJPY (USDJPYm) | e1 | 3 | 0 | 0 | 0 | 1 | 2 | 0 |
| XAUUSDm+BTCUSDm | e1 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| EURUSDm+GBPUSDm+USDJPYm | e1 | 2 | 0 | 0 | 0 | 2 | 0 | 0 |
| Nasdaq (USTECm) | e1 | 5 | 0 | 0 | 0 | 0 | 5 | 0 |
| EURUSD (EURUSDm) | e1 | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| GBPUSD (GBPUSDm) | e1 | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
|  | e1 | 2 | 0 | 0 | 0 | 0 | 2 | 0 |

| Claim | Gold (XAUUSDm) cw | BTC (BTCUSDm) cw | USDJPY (USDJPYm) cw | XAUUSDm+BTCUSDm cw | EURUSDm+GBPUSDm+USDJPYm cw | Nasdaq (USTECm) cw | EURUSD (EURUSDm) cw | GBPUSD (GBPUSDm) cw |  cw | Gold (XAUUSDm) e1 | BTC (BTCUSDm) e1 | USDJPY (USDJPYm) e1 | XAUUSDm+BTCUSDm e1 | EURUSDm+GBPUSDm+USDJPYm e1 | Nasdaq (USTECm) e1 | EURUSD (EURUSDm) e1 | GBPUSD (GBPUSDm) e1 |  e1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 2 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 3 | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 4 | holds | holds |  |  |  |  |  |  |  | holds | does not hold |  |  |  |  |  |  |  |
| 5 | holds | holds |  |  |  |  |  |  |  | does not hold | does not hold |  |  |  |  |  |  |  |
| 6 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 7 | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 8 | holds in part | holds in part |  |  |  |  |  |  |  | does not hold | holds |  |  |  |  |  |  |  |
| 9 | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds in part | holds |  |  |  |  |  |  |  |
| 10 | holds | holds in part |  |  |  |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  |
| 11 | does not hold | does not hold |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 12 | does not hold | holds in part | does not hold |  |  |  |  |  |  | cannot be tested here | cannot be tested here | cannot be tested here |  |  |  |  |  |  |
| 13 | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  | holds in part | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 14 | holds in part | holds in part |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  |
| 15 | holds | holds |  |  |  |  |  |  |  | holds | holds in part |  |  |  |  |  |  |  |
| 16 | holds in part | does not hold |  | holds in part |  |  |  |  |  | does not hold | holds in part |  | does not hold |  |  |  |  |  |
| 17 | does not hold | does not hold |  |  |  |  |  |  |  | does not hold | holds |  |  |  |  |  |  |  |
| 18 |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  | does not hold | cannot be tested here |  |  |  |
| 19 | holds in part | holds in part |  |  |  |  |  |  |  | holds in part | holds |  |  |  |  |  |  |  |
| 20 | does not hold | holds |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 21 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 22 | holds | holds in part |  |  |  |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  |
| 23 | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  |
| 24 |  |  |  |  |  | does not hold | holds | holds |  |  |  |  |  |  | cannot be tested here | holds | holds |  |
| 25 | holds or is consistent (within noise) | holds |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 26 | does not hold | does not hold |  |  |  |  |  |  |  | does not hold | does not hold |  |  |  |  |  |  |  |
| 27 | holds | holds |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 28 | holds in part | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds in part | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 29 | holds in part | holds |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 30 | holds |  |  |  |  | holds |  |  |  | holds or is consistent (within noise) |  |  |  |  | cannot be tested here |  |  |  |
| 31 | does not hold | holds |  |  |  |  |  |  |  | cannot be tested here | cannot be tested here |  |  |  |  |  |  |  |
| 32 | holds in part | holds |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 33 | does not hold | does not hold |  |  |  |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  |
| 34 | holds | holds |  |  |  |  |  |  |  | holds in part | holds |  |  |  |  |  |  |  |
| 35 |  |  |  |  |  |  |  |  | cannot be tested here |  |  |  |  |  |  |  |  | cannot be tested here |
| 36 | holds in part | holds in part |  |  |  |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  |
| 37 | holds or is consistent (within noise) | cannot be tested here |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 38 | does not hold | does not hold |  |  |  |  |  |  |  | holds in part | does not hold |  |  |  |  |  |  |  |
| 39 | holds | information (no verdict) |  |  |  | cannot be tested here |  |  |  | holds | information (no verdict) |  |  |  | cannot be tested here |  |  |  |
| 40 | holds in part | cannot be tested here |  |  |  |  |  |  |  | holds in part | holds |  |  |  |  |  |  |  |
| 41 | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 42 | does not hold |  |  |  |  |  |  |  |  | cannot be tested here |  |  |  |  |  |  |  |  |
| 43 | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  | holds in part | holds in part |  |  |  |  |  |  |  |
| 44 | holds | holds |  |  |  |  |  |  |  | does not hold | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 45 | holds in part | holds in part |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 46 | holds | holds in part |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 47 | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 48 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 49 |  |  | holds |  |  |  |  |  |  |  |  | cannot be tested here |  |  |  |  |  |  |
| 50 | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  | holds in part | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 51 | holds | holds |  |  |  |  |  |  |  | holds | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 52 | holds |  |  |  |  | cannot be tested here |  | holds |  | holds |  |  |  |  | cannot be tested here |  | does not hold |  |
| 53 | information (no verdict) | information (no verdict) |  |  |  |  |  |  |  | information (no verdict) | information (no verdict) |  |  |  |  |  |  |  |
| 54 | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  |
| 55 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 56 | holds | holds |  |  |  |  |  |  |  | holds | holds in part |  |  |  |  |  |  |  |
| 57 |  | does not hold |  |  |  |  |  |  |  |  | cannot be tested here |  |  |  |  |  |  |  |
| 58 |  | holds |  |  |  |  |  |  |  |  | holds in part |  |  |  |  |  |  |  |
| 59 | holds | holds |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 60 | does not hold | holds |  |  |  |  |  |  |  | does not hold | holds |  |  |  |  |  |  |  |
| 61 | holds in part | holds in part |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds in part |  |  |  |  |  |  |  |
| 62 | holds in part | holds in part |  |  |  |  |  |  |  | does not hold | does not hold |  |  |  |  |  |  |  |
| 63 | holds in part | holds |  |  |  |  |  |  |  | holds or is consistent (within noise) | holds or is consistent (within noise) |  |  |  |  |  |  |  |
| 64 |  |  | holds |  | holds |  | holds |  |  |  |  | does not hold |  | does not hold |  | does not hold |  |  |
| 65 |  |  |  |  |  |  |  |  | cannot be tested here |  |  |  |  |  |  |  |  | cannot be tested here |
| 66 | holds in part | does not hold |  |  |  |  |  |  |  | holds in part | does not hold |  |  |  |  |  |  |  |
| 67 | holds | holds |  |  |  |  |  |  |  | holds | holds |  |  |  |  |  |  |  |
| 68 | holds | holds |  |  |  |  |  |  |  | does not hold | holds |  |  |  |  |  |  |  |

Claims 7 and 37 compare costs; 4.3: "The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4). This is disclosed wherever a claim compares costs (8.2, claims 7 and 37)."

The claims that hold in part, and their parts:

- claim 8, Gold (XAUUSDm) cw: holds or consistent: the share of total R in the five best trades. Does not hold: R without the five best trades > 0
- claim 8, BTC (BTCUSDm) cw: holds or consistent: the share of total R in the five best trades. Does not hold: R without the five best trades > 0
- claim 10, BTC (BTCUSDm) cw: holds or consistent: trades(K) / trades(V) in [0.375, 0.625]; PF(K) > PF(V); PF(K); R per trade(K) / R per trade(V); R per trade(K) > R per trade(V); PF(K(ST)) < PF(V(PMAX)); PF(K(ST)) < PF(V(SMB)); PF(K(ST)) < PF(V(VST)). Does not hold: PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS)
- claim 12, BTC (BTCUSDm) cw: holds or consistent: (c) BTC, June 2022. Does not hold: (a) BTC, January 2023
- claim 13, BTC (BTCUSDm) cw: holds or consistent: R per trade(PPST) > R per trade(ST); R per trade(PPST) / R per trade(ST); R per trade(RMI) > R per trade(ST); R per trade(RMI) / R per trade(ST); R per trade(PS) / R per trade(ST); R per trade(PMAX) > R per trade(ST); R per trade(PMAX) / R per trade(ST); R per trade(SMB) > R per trade(ST); R per trade(SMB) / R per trade(ST); R per trade(VST) > R per trade(ST); R per trade(VST) / R per trade(ST); the order. Does not hold: R per trade(PS) > R per trade(ST)
- claim 14, Gold (XAUUSDm) cw: holds or consistent: the median ratio of R per year at x1.0. Does not hold: the median ratio of R per year at x2.0 > 2
- claim 14, BTC (BTCUSDm) cw: holds or consistent: the median ratio of R per year at x1.0. Does not hold: the median ratio of R per year at x2.0 > 2
- claim 16, Gold (XAUUSDm) cw: holds or consistent: R at x2.0 > 0, all six. Does not hold: R > 0 in cw-a and in cw-b, all six; R without the five best > 0, all six
- claim 16, XAUUSDm+BTCUSDm cw: holds or consistent: pooled over gold and BTC: at least 37 trades, all six. Does not hold: pooled over gold and BTC: R > 0 on both markets, all six
- claim 18, EURUSDm+GBPUSDm+USDJPYm cw: holds or consistent: FX pooled: PPST about nothing; FX pooled: PS about nothing; FX pooled: PMAX about nothing; FX pooled: SMB about nothing; FX pooled: VST's PF. Does not hold: FX pooled: RMI about nothing
- claim 18, Nasdaq (USTECm) cw: holds or consistent: USTECm: RMI's PF < 1; USTECm: PMAX's PF < 1; USTECm: SMB's PF < 1. Does not hold: USTECm: PPST's PF < 1; USTECm: VST's PF < 1
- claim 19, Gold (XAUUSDm) cw: holds or consistent: R(longs) > R(shorts), all six. Does not hold: the five other than VST: shorts about break-even or worse
- claim 19, BTC (BTCUSDm) cw: holds or consistent: R(longs) > R(shorts), all six. Does not hold: the five other than VST: shorts about break-even or worse
- claim 22, BTC (BTCUSDm) cw: holds or consistent: the median of the six win rates. Does not hold: the longest losing streak >= 10, all six
- claim 28, Gold (XAUUSDm) cw: holds or consistent: trades per market-year; win rate; PF; R per year; R per year at x2.0. Does not hold: trades per month in [2, 3]
- claim 29, Gold (XAUUSDm) cw: holds or consistent: PF(cw-a); PF(cw-b) > 1. Does not hold: PF(cw-b) < PF(cw)
- claim 32, Gold (XAUUSDm) cw: holds or consistent: PF. Does not hold: the halves about the same
- claim 36, Gold (XAUUSDm) cw: holds or consistent: R per year; win rate; PF; R per year at x2.0. Does not hold: the highest R per year of the six; trades per market-year
- claim 36, BTC (BTCUSDm) cw: holds or consistent: R per year; PF; R per year at x2.0. Does not hold: the highest R per year of the six; trades per market-year; win rate
- claim 40, Gold (XAUUSDm) cw: holds or consistent: R(longs) >= 0.75 x total R. Does not hold: shorts about break-even
- claim 45, Gold (XAUUSDm) cw: holds or consistent: R(shorts) < 0; PF(cw-a); PF(cw-b); PF(cw-a) > PF(cw-b). Does not hold: R of 2025 < 0
- claim 45, BTC (BTCUSDm) cw: holds or consistent: PF(cw-a); PF(cw-b); R of 2025 < 0. Does not hold: R(shorts) < 0; PF(cw-a) > PF(cw-b)
- claim 46, BTC (BTCUSDm) cw: holds or consistent: PF(LO) > PF(LS). Does not hold: R per year(LO) > R per year(LS)
- claim 47, BTC (BTCUSDm) cw: holds or consistent: PF(K7); PF(K7, cw-b). Does not hold: the newer half improves the most
- claim 50, BTC (BTCUSDm) cw: holds or consistent: trades / ST's trades; PF; R per year; R per year at x2.0. Does not hold: trades per market-year; trades per month; trades / ST's trades < 1/3
- claim 54, BTC (BTCUSDm) cw: holds or consistent: PF(K). Does not hold: PF(K) > PF(V)
- claim 61, Gold (XAUUSDm) cw: holds or consistent: the best trade's share of total R; R per trade without the best trade / ST's R per trade. Does not hold: R per trade without the best trade > ST's R per trade
- claim 61, BTC (BTCUSDm) cw: holds or consistent: the best trade's share of total R; R per trade without the best trade / ST's R per trade. Does not hold: R per trade without the best trade > ST's R per trade
- claim 62, Gold (XAUUSDm) cw: holds or consistent: the longest losing streak; the streak's span in years. Does not hold: R of 2024 flat
- claim 62, BTC (BTCUSDm) cw: holds or consistent: the longest losing streak. Does not hold: the streak's span in years; R of 2024 flat
- claim 63, Gold (XAUUSDm) cw: holds or consistent: PF(K). Does not hold: PF(K) > PF(V)
- claim 66, Gold (XAUUSDm) cw: holds or consistent: (b) another family is better. Does not hold: (a) adds nothing
- claim 9, Gold (XAUUSDm) e1: holds or consistent: PF(1H). Does not hold: PF(1H) < PF(4H); R per trade(1H) < R per trade(4H)
- claim 10, Gold (XAUUSDm) e1: holds or consistent: trades(K) / trades(V) in [0.375, 0.625]; PF(K) > PF(V); PF(K); R per trade(K) / R per trade(V); R per trade(K) > R per trade(V); PF(K(ST)) < PF(V(SMB)); PF(K(ST)) < PF(V(VST)). Does not hold: PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS); PF(K(ST)) < PF(V(PMAX))
- claim 10, BTC (BTCUSDm) e1: holds or consistent: trades(K) / trades(V) in [0.375, 0.625]; PF(K) > PF(V); R per trade(K) / R per trade(V); R per trade(K) > R per trade(V); PF(K(ST)) < PF(V(SMB)); PF(K(ST)) < PF(V(VST)). Does not hold: PF(K); PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS); PF(K(ST)) < PF(V(PMAX))
- claim 13, Gold (XAUUSDm) e1: holds or consistent: R per trade(PPST) / R per trade(ST); R per trade(RMI) / R per trade(ST); R per trade(PS) > R per trade(ST); R per trade(PS) / R per trade(ST); R per trade(PMAX) / R per trade(ST); R per trade(SMB) > R per trade(ST); R per trade(SMB) / R per trade(ST); R per trade(VST) > R per trade(ST); R per trade(VST) / R per trade(ST); the order. Does not hold: R per trade(PPST) > R per trade(ST); R per trade(RMI) > R per trade(ST); R per trade(PMAX) > R per trade(ST)
- claim 14, BTC (BTCUSDm) e1: holds or consistent: the median ratio of R per year at x1.0. Does not hold: the median ratio of R per year at x2.0 > 2
- claim 15, BTC (BTCUSDm) e1: holds or consistent: mean winner > ST's, all six. Does not hold: win rate < ST's, all six
- claim 16, BTC (BTCUSDm) e1: holds or consistent: R at x2.0 > 0, all six. Does not hold: R without the five best > 0, all six
- claim 19, Gold (XAUUSDm) e1: holds or consistent: R(longs) > R(shorts), all six. Does not hold: the five other than VST: shorts about break-even or worse
- claim 22, Gold (XAUUSDm) e1: holds or consistent: the median of the six win rates. Does not hold: the longest losing streak >= 10, all six
- claim 22, BTC (BTCUSDm) e1: holds or consistent: the median of the six win rates. Does not hold: the longest losing streak >= 10, all six
- claim 23, BTC (BTCUSDm) e1: holds or consistent: trades per market-year; trades / ST's trades; win rate; PF; R per year; R per year at x2.0. Does not hold: mean winner
- claim 28, Gold (XAUUSDm) e1: holds or consistent: win rate; PF; R per year; R per year at x2.0. Does not hold: trades per market-year; trades per month in [2, 3]
- claim 33, Gold (XAUUSDm) e1: holds or consistent: PF(ADX20) > PF(O50) on 4H; PF(ADX20) > PF(O50) on 1H. Does not hold: PF(ADX20) > PF(O50) on 1D
- claim 33, BTC (BTCUSDm) e1: holds or consistent: PF(ADX20) > PF(O50) on 4H. Does not hold: PF(ADX20) > PF(O50) on 1H; PF(ADX20) > PF(O50) on 1D
- claim 34, Gold (XAUUSDm) e1: holds or consistent: mean winner > ST's. Does not hold: median holding time > ST's
- claim 36, Gold (XAUUSDm) e1: holds or consistent: R per year; win rate; PF; R per year at x2.0. Does not hold: the highest R per year of the six; trades per market-year
- claim 36, BTC (BTCUSDm) e1: holds or consistent: R per year; win rate; PF; R per year at x2.0. Does not hold: the highest R per year of the six; trades per market-year
- claim 38, Gold (XAUUSDm) e1: holds or consistent: the share of R kept without the five best: PS's > ST's. Does not hold: PS: R without the five best > 0
- claim 40, Gold (XAUUSDm) e1: holds or consistent: R(longs) >= 0.75 x total R. Does not hold: shorts about break-even
- claim 43, Gold (XAUUSDm) e1: holds or consistent: trades per market-year; trades / ST's trades; win rate; trades per month; trades / ST's trades < 0.5. Does not hold: PF; R per year; R per year at x2.0
- claim 43, BTC (BTCUSDm) e1: holds or consistent: trades per market-year; trades / ST's trades; win rate; PF; R per year; trades per month; R per year at x2.0. Does not hold: trades / ST's trades < 0.5
- claim 50, Gold (XAUUSDm) e1: holds or consistent: trades / ST's trades; PF; R per year; trades per month; R per year at x2.0; trades / ST's trades < 1/3. Does not hold: trades per market-year
- claim 54, BTC (BTCUSDm) e1: holds or consistent: PF(K) > PF(V). Does not hold: PF(K)
- claim 56, BTC (BTCUSDm) e1: holds or consistent: (a) the five best trades carry more than half of total R. Does not hold: (b) in 1000 random-skip draws more than 5% end with total R <= 0
- claim 58, BTC (BTCUSDm) e1: holds or consistent: triangles per flip; triangles per flip. Does not hold: flips; triangles; flips; triangles
- claim 61, BTC (BTCUSDm) e1: holds or consistent: the best trade's share of total R; R per trade without the best trade / ST's R per trade. Does not hold: R per trade without the best trade > ST's R per trade
- claim 66, Gold (XAUUSDm) e1: holds or consistent: (b) another family is better. Does not hold: (a) adds nothing

The same without the trades that hold a flagged bar or span a hole (3.7, information):

| Market | Window | Trades | Claims | holds | holds or is consistent (within noise) | holds in part | does not hold | cannot be tested here |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | cw | without the trades across a hole | 53 | 7 | 4 | 18 | 20 | 3 |
| BTC (BTCUSDm) | cw | without the trades across a hole | 51 | 17 | 5 | 15 | 10 | 2 |
| XAUUSDm+BTCUSDm | cw | without the trades across a hole | 1 | 0 | 0 | 1 | 0 | 0 |
| EURUSDm+GBPUSDm+USDJPYm | cw | without the trades across a hole | 2 | 1 | 0 | 1 | 0 | 0 |
| Nasdaq (USTECm) | cw | without the trades across a hole | 5 | 3 | 0 | 0 | 0 | 2 |
| EURUSD (EURUSDm) | cw | without the trades across a hole | 2 | 1 | 1 | 0 | 0 | 0 |
| GBPUSD (GBPUSDm) | cw | without the trades across a hole | 2 | 2 | 0 | 0 | 0 | 0 |
| USDJPY (USDJPYm) | cw | without the trades across a hole | 1 | 1 | 0 | 0 | 0 | 0 |
| BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | 51 | 12 | 14 | 12 | 6 | 5 |
| XAUUSDm+BTCUSDm | e1 | without the trades that hold a flagged bar | 1 | 0 | 0 | 0 | 1 | 0 |
| EURUSDm+GBPUSDm+USDJPYm | e1 | without the trades that hold a flagged bar | 2 | 0 | 0 | 0 | 2 | 0 |
| USDJPY (USDJPYm) | e1 | without the trades that hold a flagged bar | 1 | 0 | 0 | 0 | 1 | 0 |
| Gold (XAUUSDm) | e1 | without the trades across a hole | 53 | 3 | 0 | 12 | 29 | 8 |
| BTC (BTCUSDm) | e1 | without the trades across a hole | 51 | 14 | 14 | 11 | 5 | 5 |
| XAUUSDm+BTCUSDm | e1 | without the trades across a hole | 1 | 0 | 0 | 0 | 1 | 0 |
| EURUSDm+GBPUSDm+USDJPYm | e1 | without the trades across a hole | 2 | 0 | 0 | 0 | 2 | 0 |
| EURUSD (EURUSDm) | e1 | without the trades across a hole | 2 | 1 | 0 | 0 | 1 | 0 |
| GBPUSD (GBPUSDm) | e1 | without the trades across a hole | 2 | 0 | 0 | 0 | 2 | 0 |
| USDJPY (USDJPYm) | e1 | without the trades across a hole | 1 | 0 | 0 | 0 | 1 | 0 |

## 17. The transfer check and the placebo entries (7.10, information-weighted)

Every champion unchanged on the six transfer markets over tr, in R; it generalises when its total R is above 0 at x1.0 and at x2.0 on at least 4 of the 6 markets (4 of 5 where US30m cannot be examined). A champion the exam made void (look-ahead) is transferred all the same, and its note says so (7.5 item 2: its result is void):

| Champion | Role | Markets examined | R > 0 at both costs | Verdict | Generalises without the trades with a flagged bar | Not examined | Note |
|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | finalist | 6 | 2 | does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | finalist | 6 | 2 | does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | finalist | 6 | 0 | does not generalise (0 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | champion | 6 | 2 | does not generalise (2 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | champion | 6 | 1 | does not generalise (1 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | finalist | 6 | 0 | does not generalise (0 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | finalist | 6 | 1 | does not generalise (1 of 6 markets with R > 0 at x1.0 and x2.0) | False |  |  |

Per champion and market (7.10: the matched Supertrend row's R14 per year beside the champion's; each market also without the trades that hold a flagged bar, at x1.0 and x2.0):

| Champion | Market | From | R x1.0 | R x2.0 | R14/yr | Matched ST R14/yr | Trades | R x1.0 without flagged | R x2.0 without flagged | Label | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 8.1 | 1.8 | 1.44 | 6.69 | 57 | 8.1 | 1.8 | not a clean test |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 2.5 | 0.8 | 0.44 | 6.69 | 35 | 2.5 | 0.8 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | -2.5 | -15.2 | -0.44 | 6.69 | 63 | -2.5 | -15.2 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | -4.5 | -8.4 | -0.80 | 5.57 | 66 | -4.5 | -8.4 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 19.3 | -0.1 | 3.43 | 5.57 | 83 | 19.3 | -0.1 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | Silver (XAGUSDm) | 2021-01-01 | 4.7 | -4.3 | 0.83 | 5.57 | 111 | 4.7 | -4.3 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Silver (XAGUSDm) | 2021-01-01 | 19.3 | -0.1 | 3.43 | 5.57 | 83 | 19.3 | -0.1 |  |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -18.3 | -21.4 | -3.26 | -3.60 | 70 | -18.3 | -21.4 |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -5.5 | -6.0 | -0.98 | -3.60 | 23 | -5.5 | -6.0 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -23.8 | -25.6 | -4.24 | -3.60 | 64 | -23.8 | -25.6 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -21.5 | -25.2 | -3.83 | -3.08 | 66 | -21.5 | -25.2 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -21.2 | -28.6 | -3.78 | -3.08 | 101 | -21.2 | -28.6 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -23.0 | -32.9 | -4.10 | -3.08 | 106 | -23.0 | -32.9 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | AUDUSD (AUDUSDm) | 2021-01-01 | -21.2 | -28.6 | -3.78 | -3.08 | 101 | -21.2 | -28.6 |  |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -15.5 | -16.7 | -2.77 | -6.68 | 57 | -15.5 | -16.7 |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -12.6 | -16.8 | -2.24 | -6.68 | 25 | -12.6 | -16.8 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -11.8 | -18.4 | -2.11 | -6.68 | 59 | -11.8 | -18.4 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | 11.9 | 1.3 | 2.11 | -5.48 | 67 | 11.9 | 1.3 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -4.7 | -12.3 | -0.84 | -5.48 | 85 | -4.7 | -12.3 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -20.6 | -46.3 | -3.68 | -5.48 | 112 | -20.6 | -46.3 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | NZDUSD (NZDUSDm) | 2021-01-01 | -4.7 | -12.3 | -0.84 | -5.48 | 85 | -4.7 | -12.3 |  |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | -12.3 | -16.5 | -2.29 | 3.34 | 69 | -12.3 | -16.5 |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | 6.2 | 5.5 | 1.15 | 3.34 | 41 | 6.2 | 5.5 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | -3.2 | -11.6 | -0.60 | 3.34 | 72 | -3.2 | -11.6 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | -22.5 | -27.5 | -4.18 | 3.06 | 62 | -22.5 | -27.5 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | -11.4 | -19.2 | -2.13 | 3.06 | 80 | -11.4 | -19.2 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | USDCAD (USDCADm) | 2021-01-01 | -9.1 | -23.7 | -1.69 | 3.06 | 105 | -9.1 | -23.7 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCAD (USDCADm) | 2021-01-01 | -11.4 | -19.2 | -2.13 | 3.06 | 80 | -11.4 | -19.2 |  |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | -5.1 | -8.6 | -0.91 | -2.63 | 63 | -5.1 | -8.6 |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | -5.1 | -6.7 | -0.90 | -2.63 | 26 | -5.1 | -6.7 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 1.6 | -6.4 | 0.29 | -2.63 | 72 | 1.6 | -6.4 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 22.5 | 2.9 | 4.01 | -5.93 | 66 | 22.5 | 2.9 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 11.0 | -1.7 | 1.96 | -5.93 | 77 | 11.0 | -1.7 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | USDCHF (USDCHFm) | 2021-01-01 | -12.7 | -38.0 | -2.26 | -5.93 | 110 | -12.7 | -38.0 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | USDCHF (USDCHFm) | 2021-01-01 | 11.0 | -1.7 | 1.96 | -5.93 | 77 | 11.0 | -1.7 |  |  |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 13.0 | 11.6 | 2.32 | 5.56 | 81 | 13.0 | 11.6 |  |  |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | Dow (US30m) | 2021-01-01 | -2.3 | -2.7 | -0.41 | 5.56 | 29 | -2.3 | -2.7 |  |  |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 0.7 | -1.1 | 0.12 | 5.56 | 89 | 0.7 | -1.1 |  |  |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | Dow (US30m) | 2021-01-01 | -12.6 | -13.5 | -2.25 | 5.62 | 64 | -12.6 | -13.5 |  |  |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 23.3 | 21.8 | 4.14 | 5.62 | 86 | 23.3 | 21.8 |  |  |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | Dow (US30m) | 2021-01-01 | 7.5 | -3.3 | 1.33 | 5.62 | 127 | 7.5 | -3.3 |  |  |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | Dow (US30m) | 2021-01-01 | 23.3 | 21.8 | 4.14 | 5.62 | 86 | 23.3 | 21.8 |  |  |

The placebo entries (7.10): 1,000 sets of one placebo trade per real trade; p = (1 + the sets with total R14 at or above the row's) / 1,001; beside them whether the real trades' total R14 is results_run.csv's (dv) and the exam's (its windows), and the note of a void champion:

| Role | Row | Window | Examinable | Real trades | Real R14 total | p | Placebo median | 5th percentile | 95th percentile | Matches run | Matches exam | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | dv | True | 73 | 31.8 | 0.039 | 8.5 | -12.1 | 29.8 | True | - |  |
| finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | True | 36 | 6.4 | 0.581 | 8.5 | -5.5 | 26.5 | - | True |  |
| finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | True | 21 | -0.6 | 0.436 | -1.5 | -10.3 | 8.8 | - | True |  |
| finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e0 | False | - | - | - | - | - | - | - | - | not examinable (warm-up) |
| finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | dv | True | 46 | 22.6 | 0.030 | 4.1 | -9.7 | 19.5 | True | - |  |
| finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | True | 18 | 12.2 | 0.096 | 2.8 | -5.4 | 14.8 | - | True |  |
| finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | True | 6 | 5.9 | 0.080 | -0.8 | -4.9 | 6.9 | - | True |  |
| finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | True | 5 | -5.2 | 1.000 | -0.6 | -3.4 | 4.3 | - | True |  |
| finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | dv | True | 72 | 29.6 | 0.032 | 6.6 | -12.1 | 27.5 | True | - |  |
| finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | True | 36 | -2.7 | 0.874 | 5.5 | -7.0 | 19.7 | - | True |  |
| finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | True | 20 | 4.8 | 0.148 | -1.4 | -9.4 | 8.7 | - | True |  |
| finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e0 | False | - | - | - | - | - | - | - | - | not examinable (warm-up) |
| champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | dv | True | 59 | 24.6 | 0.019 | 1.0 | -13.5 | 19.5 | True | - |  |
| champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | True | 31 | -1.7 | 0.727 | 2.7 | -7.6 | 14.8 | - | True |  |
| champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | True | 15 | 5.8 | 0.103 | -1.1 | -7.9 | 8.0 | - | True |  |
| champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e0 | False | - | - | - | - | - | - | - | - | not examinable (warm-up) |
| champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | dv | True | 90 | 40.1 | 0.009 | 2.5 | -18.7 | 27.3 | True | - |  |
| champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | True | 43 | -4.4 | 0.687 | 0.5 | -12.9 | 18.2 | - | True |  |
| champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | True | 28 | 8.7 | 0.064 | -1.6 | -11.9 | 9.5 | - | True |  |
| champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | False | - | - | - | - | - | - | - | - | not examinable (warm-up) |
| finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | dv | True | 143 | 38.8 | 0.030 | 2.2 | -23.9 | 33.9 | True | - |  |
| finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | True | 53 | -10.5 | 0.818 | -0.7 | -17.1 | 24.8 | - | True |  |
| finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | True | 16 | 7.8 | 0.106 | -0.7 | -8.6 | 10.8 | - | True |  |
| finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | dv | True | 113 | 28.4 | 0.054 | 0.2 | -23.3 | 29.2 | True | - |  |
| finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | True | 41 | 7.8 | 0.243 | -0.6 | -15.6 | 21.4 | - | True |  |
| finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | True | 12 | 0.9 | 0.382 | -0.7 | -6.8 | 10.0 | - | True |  |

## 18. Multiple testing (7.9) and the cumulative count

As tradeiq3_secondary's `multiple-testing` computed them (`multiple_testing.csv`, `cumulative_count.csv`): the report computes none of 7.9 and checks both files against 7.9's settings and the study's own files (the checks section).

dv's weekly P/L at x1.0 (weeks from Saturday 00:00 UTC): Hansen's SPA and White's Reality Check (7.9: studentised, stationary bootstrap, a mean block of 8 weeks, 5,000 resamples, seed 20261128; the values the file records beside) and the deflated Sharpe on the raw weekly Sharpe (N every row run on the symbol, a duplicate counted once; the null variance 1 / (T - 1) beside):

| Symbol | Test | Universe | Benchmark | Role | Row | N | Weeks | Resamples | Block | Seed | SPA p | Reality Check p | DSR | DSR (null variance) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | SPA and Reality Check | every row run on the symbol | flat |  | - | 651 | 307 | 5,000 | 8.0 | 20261128 | 0.278 | 0.090 | - | - |
| Gold (XAUUSDm) | SPA and Reality Check | every row run on the symbol | the matched Supertrend row (information) |  | - | 645 | 307 | 5,000 | 8.0 | 20261128 | 0.262 | 0.068 | - | - |
| Gold (XAUUSDm) | SPA and Reality Check | the selectable rows (information) | flat |  | - | 458 | 307 | 5,000 | 8.0 | 20261128 | 0.236 | 0.085 | - | - |
| Gold (XAUUSDm) | SPA and Reality Check | the selectable rows (information) | the matched Supertrend row (information) |  | - | 452 | 307 | 5,000 | 8.0 | 20261128 | 0.233 | 0.065 | - | - |
| Gold (XAUUSDm) | deflated Sharpe | every row run on the symbol |  | the highest dv weekly Sharpe | `XAUUSDm\|4H\|ST\|ST\|LS\|E200\|XT3\|S2` | 651 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.778 | 0.604 |
| Gold (XAUUSDm) | deflated Sharpe | every row run on the symbol |  | finalist 1 | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | 651 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.685 | 0.473 |
| Gold (XAUUSDm) | deflated Sharpe | every row run on the symbol |  | finalist 2 | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | 651 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.449 | 0.261 |
| Gold (XAUUSDm) | deflated Sharpe | every row run on the symbol |  | finalist 3 | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | 651 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.406 | 0.251 |
| BTC (BTCUSDm) | SPA and Reality Check | every row run on the symbol | flat |  | - | 659 | 307 | 5,000 | 8.0 | 20261128 | 0.381 | 0.588 | - | - |
| BTC (BTCUSDm) | SPA and Reality Check | every row run on the symbol | the matched Supertrend row (information) |  | - | 653 | 307 | 5,000 | 8.0 | 20261128 | 0.165 | 0.366 | - | - |
| BTC (BTCUSDm) | SPA and Reality Check | the selectable rows (information) | flat |  | - | 458 | 307 | 5,000 | 8.0 | 20261128 | 0.324 | 0.771 | - | - |
| BTC (BTCUSDm) | SPA and Reality Check | the selectable rows (information) | the matched Supertrend row (information) |  | - | 452 | 307 | 5,000 | 8.0 | 20261128 | 0.140 | 0.319 | - | - |
| BTC (BTCUSDm) | deflated Sharpe | every row run on the symbol |  | the highest dv weekly Sharpe | `BTCUSDm\|4H\|COMBO\|PMAX\|LS\|F0\|XM2\|S2` | 659 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.257 | 0.122 |
| BTC (BTCUSDm) | deflated Sharpe | every row run on the symbol |  | finalist 1 | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | 659 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.231 | 0.117 |
| BTC (BTCUSDm) | deflated Sharpe | every row run on the symbol |  | finalist 2 | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | 659 | 307 | 5,000 | 8.0 | 20261128 | - | - | 0.217 | 0.103 |

How many rules and designs have been run on XAUUSDm and BTCUSDm, each count read from its study's own files; the searches not counted row by row are listed, so the total is a lower bound. This is the fourth study of its kind on the same two markets. Beside the totals, the deflated Sharpe of this study's best row at that N with the null variance, for information:

| Study | Symbol | Count | Unit | Source | How | Status | Best row | DSR (null variance) |
|---|---|---|---|---|---|---|---|---|
| study 1 (TradeIQ video 1, RSI) | Gold (XAUUSDm) | 336 | rows | tradeiq_rsi/multiple_testing.csv | N per symbol | read |  | - |
| study 1 (TradeIQ video 1, RSI) | BTC (BTCUSDm) | 414 | rows | tradeiq_rsi/multiple_testing.csv | N per symbol | read |  | - |
| study 2 (TradeIQ video 2, 2027) | Gold (XAUUSDm) | 775 | rows | tradeiq_2027/multiple_testing.csv | N_all per symbol ('all variants run') | read |  | - |
| study 2 (TradeIQ video 2, 2027) | BTC (BTCUSDm) | 762 | rows | tradeiq_2027/multiple_testing.csv | N_all per symbol ('all variants run') | read |  | - |
| study 3 (entry filters, round 1) | Gold (XAUUSDm) | 186 | variants | bot_filters/multiple_testing.csv | N per design, summed per symbol | read |  | - |
| study 3 (entry filters, round 1) | BTC (BTCUSDm) | 125 | variants | bot_filters/multiple_testing.csv | N per design, summed per symbol | read |  | - |
| the ladder study | Gold (XAUUSDm) | 1,493 | designs | ladder/SEARCH_<symbol>.md | N of its haircut (the Var[SR] line) | read |  | - |
| the ladder study | BTC (BTCUSDm) | 1,168 | designs | ladder/SEARCH_<symbol>.md | N of its haircut (the Var[SR] line) | read |  | - |
| FINAL10 | Gold (XAUUSDm) | 87 | designs | final10/selection.json | pool_size per symbol | read |  | - |
| FINAL10 | BTC (BTCUSDm) | 78 | designs | final10/selection.json | pool_size per symbol | read |  | - |
| round 2 (entry filters, round 2) | Gold (XAUUSDm) | 167 | variants | bot_filters_trend/dev_*.csv | variants (kind single, pair, exit) per symbol | read |  | - |
| round 2 (entry filters, round 2) | BTC (BTCUSDm) | 72 | variants | bot_filters_trend/dev_*.csv | variants (kind single, pair, exit) per symbol | read |  | - |
| study 4 (this study) | Gold (XAUUSDm) | 651 | rows counted once | tradeiq_supertrend/grid.csv, qualification.csv | rows per symbol, duplicates counted once (DEVIATIONS 5) | read |  | - |
| study 4 (this study) | BTC (BTCUSDm) | 659 | rows counted once | tradeiq_supertrend/grid.csv, qualification.csv | rows per symbol, duplicates counted once (DEVIATIONS 5) | read |  | - |
| total (a lower bound) | Gold (XAUUSDm) | 3,695 | rows, variants and designs |  | the counts above summed | read | `XAUUSDm\|4H\|ST\|ST\|LS\|E200\|XT3\|S2` | 0.383 |
| total (a lower bound) | BTC (BTCUSDm) | 3,278 | rows, variants and designs |  | the counts above summed | read | `BTCUSDm\|4H\|COMBO\|PMAX\|LS\|F0\|XM2\|S2` | 0.047 |
| total (a lower bound) | both symbols | 6,973 | rows, variants and designs |  | both symbols | read |  | - |
| backtest_results/improve/ | both symbols | - |  | improve/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/balke/ | both symbols | - |  | balke/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/optimise/ | both symbols | - |  | optimise/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/sweeps/ | both symbols | - |  | sweeps/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/levers/ | both symbols | - |  | levers/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/robustness/ | both symbols | - |  | robustness/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |
| backtest_results/candidates/ | both symbols | - |  | candidates/ | not counted row by row (7.9): the total is a lower bound | exists |  | - |

## 19. Compared with studies 1-3, round 2, the bots' designs and buy-and-hold (7.11)

The comparison page's $2,000 accounts at x1.0 (`backtest_results/compare/data/`), on the page's windows 8y, 5y, new and 1y.

Round 2's FINALISTS.md: frozen.

**Gold (XAUUSDm), 8y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | RMI-ST 1D LS F0 X0 S0 | variant | - | mixed | $3,145 | 157.2 | 12.5 | 48.9 | - | 17 | - | 0.62 |
| study 4 (this study) | AT 4H LO E200 XT2 S2 | finalist | fail | mixed | $1,665 | 83.3 | 7.9 | 12.5 | - | 108 | - | 0.70 |
| study 4 (this study) | ST 4H LS HF200 X0 S2 (COMBO) | variant | - | mixed | $2,200 | 110.0 | 9.7 | 20.8 | - | 230 | - | 0.48 |
| study 4 (this study) | PMAX 4H LS D50 XT2 S2 | variant | - | mixed | $1,338 | 66.9 | 6.6 | 11.7 | - | 93 | - | 0.66 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | champion | fail | mixed | $1,590 | 79.5 | 7.6 | 22.5 | - | 133 | - | 0.64 |
| study 4 (this study) | SNP 4H LS E200 XT2 S2 | champion | fail | mixed | $1,737 | 86.9 | 8.1 | 10.8 | - | 90 | - | 1.00 |
| study 4 (this study) | SMB 4H LO ADX20 XT2 S2 | finalist | fail | mixed | $1,301 | 65.0 | 6.5 | 10.6 | - | 64 | - | 0.89 |
| study 4 (this study) | ST 4H LO E200 XT3 S2 | finalist | fail | mixed | $2,775 | 138.7 | 11.5 | 17.5 | - | 109 | - | 0.99 |
| study 4 (this study) | VS-F 4H LO E200 X0 S2 | variant | - | mixed | $2,369 | 118.5 | 10.3 | 18.7 | - | 91 | - | 0.64 |
| study 1 (TradeIQ video 1) | 1H LaRSI R2 F1 S0 | finalist | pass | mixed | $4,982 | 249.1 | 16.9 | 33.4 | 1.62 | 740 | 1.49 | 0.68 |
| study 1 (TradeIQ video 1) | 1H QQE R2 F2-4H S0 | finalist | pass | mixed | $3,430 | 171.5 | 13.3 | 28.1 | 1.87 | 736 | 1.33 | 0.68 |
| study 1 (TradeIQ video 1) | 4H RSI R2 F1 S0 | finalist | pass | mixed | $3,467 | 173.4 | 13.4 | 42.9 | 0.91 | 467 | 1.44 | 0.50 |
| study 2 (TradeIQ video 2) | 1H RIB LO X0 F2-4H | finalist | pass | mixed | $7,368 | 368.4 | 21.3 | 17.3 | 4.21 | 446 | 1.97 | 1.11 |
| study 2 (TradeIQ video 2) | 1H STK STK-RA LO S1 | finalist | pass | mixed | $6,177 | 308.9 | 19.2 | 27.6 | 2.27 | 576 | 1.65 | 0.87 |
| study 2 (TradeIQ video 2) | 1H COIL COIL-RIB X-3R VOL | finalist | pass | mixed | $1,393 | 69.6 | 6.8 | 27.3 | 1.26 | 199 | 1.43 | 0.49 |
| study 3 (entry filters on the bots' designs) | Top 1 (base, no added filter) | base | - | mixed | $13,168 | 658.4 | 28.8 | 32.5 | - | 1,240 | - | 0.69 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 | finalist | fail | mixed | $19,124 | 956.2 | 34.3 | 29.6 | - | 1,182 | - | 0.95 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 and 4H QQE MOD colour | finalist | fail | mixed | $16,517 | 825.8 | 32.1 | 29.1 | - | 1,178 | - | 0.97 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | mixed | $6,545 | 327.2 | 19.9 | 17.1 | - | 1,316 | - | 0.96 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily Market Structure Dashboard | finalist | pass | mixed | $6,209 | 310.4 | 19.3 | 11.0 | - | 634 | - | 1.25 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily MA100 slope | finalist | pass | mixed | $6,314 | 315.7 | 19.5 | 21.1 | - | 887 | - | 1.10 |
| study 3 (entry filters on the bots' designs) | V3-lite (base, no added filter) | base | - | mixed | $9,957 | 497.9 | 25.0 | 33.0 | - | 809 | - | 0.98 |
| round 2 (the Supertrend family as bot filters) | Top 1 (base, no added filter) | base | - | mixed | $13,168 | 658.4 | 28.8 | 32.5 | - | 1,240 | - | 0.69 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 1H Pivot Point SuperTrend trend | finalist | fail | mixed | $13,714 | 685.7 | 29.4 | 29.9 | - | 1,142 | - | 0.72 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 4H Supertrend direction | finalist | fail | mixed | $13,078 | 653.9 | 28.7 | 32.2 | - | 1,044 | - | 0.75 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Market Structure Dashboard (base, no added filter) | base | - | mixed | $6,209 | 310.4 | 19.3 | 11.0 | - | 634 | - | 1.25 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope (base, no added filter) | base | - | mixed | $6,314 | 315.7 | 19.5 | 21.1 | - | 887 | - | 1.10 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope + daily Smart Money Breakout last break | finalist | - | mixed | $6,593 | 329.7 | 20.0 | 20.1 | - | 782 | - | 1.12 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | mixed | $6,545 | 327.2 | 19.9 | 17.1 | - | 1,316 | - | 0.96 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Pivot Point SuperTrend trend and daily RMI Trend Sniper state | finalist | fail | mixed | $5,572 | 278.6 | 18.1 | 13.2 | - | 760 | - | 1.12 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Smart Money Breakout last break | finalist | fail | mixed | $6,599 | 329.9 | 20.0 | 20.1 | - | 844 | - | 1.12 |
| round 2 (the Supertrend family as bot filters) | V3-lite (base, no added filter) | base | - | mixed | $9,957 | 497.9 | 25.0 | 33.0 | - | 809 | - | 0.98 |
| the bots' designs (FINAL10) | Top 1 | design | - | mixed | $13,168 | 658.4 | 28.8 | 32.5 | - | 1,240 | 1.25 | 0.69 |
| the bots' designs (FINAL10) | Top 2 | design | - | mixed | $6,545 | 327.2 | 19.9 | 17.1 | - | 1,316 | 1.33 | 0.96 |
| the bots' designs (FINAL10) | V3-lite | design | - | mixed | $9,957 | 497.9 | 25.0 | 33.0 | - | 809 | 1.41 | 0.98 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $2,678 | 133.9 | 11.2 | 27.2 | 1.54 | 1 | - | 0.67 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $4,454 | 222.7 | 15.8 | 31.1 | 1.54 | 1 | - | 0.67 |

**Gold (XAUUSDm), 5y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | RMI-ST 1D LS F0 X0 S0 | variant | - | in | $4,333 | 216.7 | 25.9 | 27.2 | - | 9 | - | 0.93 |
| study 4 (this study) | AT 4H LO E200 XT2 S2 | finalist | fail | in | $1,809 | 90.4 | 13.8 | 12.0 | - | 63 | - | 0.95 |
| study 4 (this study) | ST 4H LS HF200 X0 S2 (COMBO) | variant | - | in | $1,971 | 98.6 | 14.7 | 22.1 | - | 140 | - | 0.56 |
| study 4 (this study) | PMAX 4H LS D50 XT2 S2 | variant | - | in | $1,353 | 67.7 | 10.9 | 11.6 | - | 56 | - | 0.86 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | champion | fail | in | $2,490 | 124.5 | 17.6 | 20.8 | - | 77 | - | 1.07 |
| study 4 (this study) | SNP 4H LS E200 XT2 S2 | champion | fail | in | $1,502 | 75.1 | 11.9 | 10.7 | - | 47 | - | 1.20 |
| study 4 (this study) | SMB 4H LO ADX20 XT2 S2 | finalist | fail | in | $822 | 41.1 | 7.1 | 7.0 | - | 39 | - | 0.93 |
| study 4 (this study) | ST 4H LO E200 XT3 S2 | finalist | fail | in | $2,635 | 131.7 | 18.3 | 18.3 | - | 64 | - | 1.23 |
| study 4 (this study) | VS-F 4H LO E200 X0 S2 | variant | - | in | $2,432 | 121.6 | 17.3 | 18.5 | - | 55 | - | 0.84 |
| study 1 (TradeIQ video 1) | 1H LaRSI R2 F1 S0 | finalist | pass | mixed | $4,217 | 210.9 | 25.5 | 35.9 | 1.41 | 444 | 1.52 | 0.78 |
| study 1 (TradeIQ video 1) | 1H QQE R2 F2-4H S0 | finalist | pass | mixed | $2,780 | 139.0 | 19.0 | 26.6 | 1.69 | 459 | 1.37 | 0.79 |
| study 1 (TradeIQ video 1) | 4H RSI R2 F1 S0 | finalist | pass | mixed | $2,754 | 137.7 | 18.9 | 43.5 | 0.78 | 281 | 1.45 | 0.55 |
| study 2 (TradeIQ video 2) | 1H RIB LO X0 F2-4H | finalist | pass | mixed | $5,105 | 255.3 | 28.9 | 22.0 | 3.42 | 278 | 2.02 | 1.28 |
| study 2 (TradeIQ video 2) | 1H STK STK-RA LO S1 | finalist | pass | mixed | $4,951 | 247.6 | 28.3 | 29.0 | 1.98 | 355 | 1.70 | 1.02 |
| study 2 (TradeIQ video 2) | 1H COIL COIL-RIB X-3R VOL | finalist | pass | mixed | $448 | 22.4 | 4.1 | 28.9 | 0.47 | 130 | 1.19 | 0.25 |
| study 3 (entry filters on the bots' designs) | Top 1 (base, no added filter) | base | - | in | $10,433 | 521.7 | 44.1 | 31.5 | - | 783 | - | 0.86 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 | finalist | fail | in | $16,330 | 816.5 | 55.8 | 31.1 | - | 739 | - | 1.25 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 and 4H QQE MOD colour | finalist | fail | in | $16,326 | 816.3 | 55.8 | 31.4 | - | 737 | - | 1.25 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | in | $6,880 | 344.0 | 34.7 | 15.3 | - | 814 | - | 1.25 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily Market Structure Dashboard | finalist | pass | in | $5,586 | 279.3 | 30.6 | 12.2 | - | 404 | - | 1.58 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily MA100 slope | finalist | pass | in | $5,490 | 274.5 | 30.2 | 19.4 | - | 554 | - | 1.34 |
| study 3 (entry filters on the bots' designs) | V3-lite (base, no added filter) | base | - | in | $8,748 | 437.4 | 40.0 | 30.6 | - | 517 | - | 1.19 |
| round 2 (the Supertrend family as bot filters) | Top 1 (base, no added filter) | base | - | in | $10,433 | 521.7 | 44.1 | 31.5 | - | 783 | - | 0.86 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 1H Pivot Point SuperTrend trend | finalist | fail | in | $10,568 | 528.4 | 44.4 | 31.0 | - | 716 | - | 0.87 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 4H Supertrend direction | finalist | fail | in | $12,930 | 646.5 | 49.5 | 31.2 | - | 665 | - | 0.95 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Market Structure Dashboard (base, no added filter) | base | - | in | $5,586 | 279.3 | 30.6 | 12.2 | - | 404 | - | 1.58 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope (base, no added filter) | base | - | in | $5,490 | 274.5 | 30.2 | 19.4 | - | 554 | - | 1.34 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope + daily Smart Money Breakout last break | finalist | - | in | $5,541 | 277.1 | 30.4 | 19.9 | - | 525 | - | 1.33 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | in | $6,880 | 344.0 | 34.7 | 15.3 | - | 814 | - | 1.25 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Pivot Point SuperTrend trend and daily RMI Trend Sniper state | finalist | fail | in | $5,566 | 278.3 | 30.5 | 13.2 | - | 506 | - | 1.43 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Smart Money Breakout last break | finalist | fail | in | $5,463 | 273.1 | 30.1 | 20.6 | - | 534 | - | 1.33 |
| round 2 (the Supertrend family as bot filters) | V3-lite (base, no added filter) | base | - | in | $8,748 | 437.4 | 40.0 | 30.6 | - | 517 | - | 1.19 |
| the bots' designs (FINAL10) | Top 1 | design | - | in | $10,433 | 521.7 | 44.1 | 31.5 | - | 783 | 1.26 | 0.86 |
| the bots' designs (FINAL10) | Top 2 | design | - | in | $6,880 | 344.0 | 34.7 | 15.3 | - | 814 | 1.38 | 1.25 |
| the bots' designs (FINAL10) | V3-lite | design | - | in | $8,748 | 437.4 | 40.0 | 30.6 | - | 517 | 1.44 | 1.19 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $2,014 | 100.7 | 15.0 | 30.4 | 1.16 | 1 | - | 0.67 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $2,157 | 107.9 | 15.8 | 31.1 | 1.16 | 1 | - | 0.67 |

**Gold (XAUUSDm), new:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | RMI-ST 1D LS F0 X0 S0 | variant | - | out | -$87 | -4.3 | -2.0 | 6.9 | - | 1 | - | -0.83 |
| study 4 (this study) | AT 4H LO E200 XT2 S2 | finalist | fail | out | -$59 | -3.0 | -1.4 | 8.7 | - | 36 | - | -0.30 |
| study 4 (this study) | ST 4H LS HF200 X0 S2 (COMBO) | variant | - | out | $312 | 15.6 | 7.0 | 9.8 | - | 62 | - | 0.80 |
| study 4 (this study) | PMAX 4H LS D50 XT2 S2 | variant | - | out | $9 | 0.5 | 0.2 | 7.0 | - | 27 | - | 0.05 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | champion | fail | out | -$264 | -13.2 | -6.4 | 18.0 | - | 43 | - | -1.04 |
| study 4 (this study) | SNP 4H LS E200 XT2 S2 | champion | fail | out | -$73 | -3.7 | -1.7 | 7.7 | - | 31 | - | -0.37 |
| study 4 (this study) | SMB 4H LO ADX20 XT2 S2 | finalist | fail | out | $109 | 5.4 | 2.5 | 2.7 | - | 18 | - | 0.82 |
| study 4 (this study) | ST 4H LO E200 XT3 S2 | finalist | fail | out | -$1 | -0.1 | -0.0 | 7.8 | - | 36 | - | -0.01 |
| study 4 (this study) | VS-F 4H LO E200 X0 S2 | variant | - | out | -$44 | -2.2 | -1.0 | 12.2 | - | 29 | - | -0.17 |
| study 1 (TradeIQ video 1) | 1H LaRSI R2 F1 S0 | finalist | pass | mixed | $354 | 17.7 | 7.9 | 6.4 | 2.26 | 202 | 1.47 | 1.11 |
| study 1 (TradeIQ video 1) | 1H QQE R2 F2-4H S0 | finalist | pass | mixed | $360 | 18.0 | 8.1 | 6.4 | 2.60 | 219 | 1.42 | 1.18 |
| study 1 (TradeIQ video 1) | 4H RSI R2 F1 S0 | finalist | pass | mixed | $279 | 14.0 | 6.3 | 7.3 | 1.57 | 142 | 1.43 | 0.75 |
| study 2 (TradeIQ video 2) | 1H RIB LO X0 F2-4H | finalist | pass | mixed | $375 | 18.7 | 8.4 | 4.7 | 3.41 | 134 | 1.56 | 1.16 |
| study 2 (TradeIQ video 2) | 1H STK STK-RA LO S1 | finalist | pass | mixed | $407 | 20.4 | 9.1 | 6.8 | 2.34 | 169 | 1.52 | 1.20 |
| study 2 (TradeIQ video 2) | 1H COIL COIL-RIB X-3R VOL | finalist | pass | mixed | $230 | 11.5 | 5.2 | 3.3 | 3.00 | 51 | 1.76 | 0.96 |
| study 3 (entry filters on the bots' designs) | Top 1 (base, no added filter) | base | - | out | $226 | 11.3 | 5.1 | 21.7 | - | 325 | - | 0.33 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 | finalist | fail | out | $41 | 2.1 | 1.0 | 21.2 | - | 314 | - | 0.07 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 and 4H QQE MOD colour | finalist | fail | out | $125 | 6.3 | 2.9 | 20.5 | - | 312 | - | 0.21 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | out | -$90 | -4.5 | -2.1 | 10.7 | - | 358 | - | -0.24 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily Market Structure Dashboard | finalist | pass | out | $213 | 10.7 | 4.9 | 4.6 | - | 174 | - | 0.84 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily MA100 slope | finalist | pass | out | $182 | 9.1 | 4.2 | 4.7 | - | 250 | - | 0.68 |
| study 3 (entry filters on the bots' designs) | V3-lite (base, no added filter) | base | - | out | $340 | 17.0 | 7.6 | 8.5 | - | 201 | - | 0.80 |
| round 2 (the Supertrend family as bot filters) | Top 1 (base, no added filter) | base | - | out | $226 | 11.3 | 5.1 | 21.7 | - | 325 | - | 0.33 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 1H Pivot Point SuperTrend trend | finalist | fail | out | $360 | 18.0 | 8.1 | 14.3 | - | 298 | - | 0.63 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 4H Supertrend direction | finalist | fail | out | $170 | 8.5 | 3.9 | 11.9 | - | 263 | - | 0.33 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Market Structure Dashboard (base, no added filter) | base | - | out | $213 | 10.7 | 4.9 | 4.6 | - | 174 | - | 0.84 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope (base, no added filter) | base | - | out | $182 | 9.1 | 4.2 | 4.7 | - | 250 | - | 0.68 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope + daily Smart Money Breakout last break | finalist | - | out | $165 | 8.3 | 3.8 | 4.6 | - | 200 | - | 0.64 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | out | -$90 | -4.5 | -2.1 | 10.7 | - | 358 | - | -0.24 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Pivot Point SuperTrend trend and daily RMI Trend Sniper state | finalist | fail | out | $120 | 6.0 | 2.8 | 6.4 | - | 195 | - | 0.55 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Smart Money Breakout last break | finalist | fail | out | $186 | 9.3 | 4.2 | 4.7 | - | 223 | - | 0.71 |
| round 2 (the Supertrend family as bot filters) | V3-lite (base, no added filter) | base | - | out | $340 | 17.0 | 7.6 | 8.5 | - | 201 | - | 0.80 |
| the bots' designs (FINAL10) | Top 1 | design | - | out | $226 | 11.3 | 5.1 | 21.7 | - | 325 | 1.07 | 0.33 |
| the bots' designs (FINAL10) | Top 2 | design | - | out | -$90 | -4.5 | -2.1 | 10.7 | - | 358 | 0.95 | -0.24 |
| the bots' designs (FINAL10) | V3-lite | design | - | out | $340 | 17.0 | 7.6 | 8.5 | - | 201 | 1.23 | 0.80 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $692 | 34.6 | 14.9 | 10.8 | 2.24 | 1 | - | 1.22 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $1,151 | 57.5 | 23.7 | 14.9 | 2.24 | 1 | - | 1.22 |

**Gold (XAUUSDm), 1y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | RMI-ST 1D LS F0 X0 S0 | variant | - | in | $643 | 32.1 | 32.2 | 31.0 | - | 3 | - | 0.84 |
| study 4 (this study) | AT 4H LO E200 XT2 S2 | finalist | fail | in | $294 | 14.7 | 14.7 | 10.0 | - | 7 | - | 0.91 |
| study 4 (this study) | ST 4H LS HF200 X0 S2 (COMBO) | variant | - | in | $1,028 | 51.4 | 51.5 | 25.1 | - | 21 | - | 0.99 |
| study 4 (this study) | PMAX 4H LS D50 XT2 S2 | variant | - | in | $938 | 46.9 | 46.9 | 9.0 | - | 9 | - | 1.84 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | champion | fail | in | $1,496 | 74.8 | 74.9 | 8.9 | - | 13 | - | 2.17 |
| study 4 (this study) | SNP 4H LS E200 XT2 S2 | champion | fail | in | $1,363 | 68.1 | 68.2 | 8.2 | - | 8 | - | 2.81 |
| study 4 (this study) | SMB 4H LO ADX20 XT2 S2 | finalist | fail | in | $357 | 17.9 | 17.9 | 6.9 | - | 6 | - | 1.28 |
| study 4 (this study) | ST 4H LO E200 XT3 S2 | finalist | fail | in | $428 | 21.4 | 21.4 | 15.8 | - | 5 | - | 1.23 |
| study 4 (this study) | VS-F 4H LO E200 X0 S2 | variant | - | in | $691 | 34.6 | 34.6 | 24.2 | - | 5 | - | 0.94 |
| study 1 (TradeIQ video 1) | 1H LaRSI R2 F1 S0 | finalist | pass | out | $577 | 28.9 | 28.9 | 41.6 | 0.35 | 93 | 1.20 | 0.46 |
| study 1 (TradeIQ video 1) | 1H QQE R2 F2-4H S0 | finalist | pass | out | $284 | 14.2 | 14.2 | 31.9 | 0.27 | 73 | 1.13 | 0.39 |
| study 1 (TradeIQ video 1) | 4H RSI R2 F1 S0 | finalist | pass | out | -$141 | -7.0 | -7.1 | 46.4 | -0.09 | 46 | 0.92 | -0.17 |
| study 2 (TradeIQ video 2) | 1H RIB LO X0 F2-4H | finalist | pass | out | $1,772 | 88.6 | 88.7 | 28.1 | 1.78 | 38 | 2.43 | 1.83 |
| study 2 (TradeIQ video 2) | 1H STK STK-RA LO S1 | finalist | pass | out | $1,372 | 68.6 | 68.7 | 34.0 | 0.97 | 53 | 1.66 | 1.20 |
| study 2 (TradeIQ video 2) | 1H COIL COIL-RIB X-3R VOL | finalist | pass | out | $149 | 7.5 | 7.5 | 22.3 | 0.27 | 25 | 1.17 | 0.33 |
| study 3 (entry filters on the bots' designs) | Top 1 (base, no added filter) | base | - | in | $2,165 | 108.3 | 108.4 | 41.9 | - | 158 | - | 1.16 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 | finalist | fail | in | $6,979 | 348.9 | 349.4 | 39.3 | - | 150 | - | 2.26 |
| study 3 (entry filters on the bots' designs) | Top 1 + 1H longs only above MA200 and 4H QQE MOD colour | finalist | fail | in | $6,979 | 348.9 | 349.4 | 39.3 | - | 150 | - | 2.26 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | in | $2,018 | 100.9 | 101.0 | 17.3 | - | 157 | - | 1.68 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily Market Structure Dashboard | finalist | pass | in | $1,430 | 71.5 | 71.6 | 12.5 | - | 55 | - | 2.04 |
| study 3 (entry filters on the bots' designs) | Top 2 + daily MA100 slope | finalist | pass | in | $1,429 | 71.4 | 71.5 | 22.7 | - | 104 | - | 1.64 |
| study 3 (entry filters on the bots' designs) | V3-lite (base, no added filter) | base | - | in | $1,656 | 82.8 | 82.9 | 45.3 | - | 99 | - | 1.21 |
| round 2 (the Supertrend family as bot filters) | Top 1 (base, no added filter) | base | - | in | $2,165 | 108.3 | 108.4 | 41.9 | - | 158 | - | 1.16 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 1H Pivot Point SuperTrend trend | finalist | fail | in | $4,730 | 236.5 | 236.8 | 32.4 | - | 147 | - | 1.51 |
| round 2 (the Supertrend family as bot filters) | Top 1 + 4H Supertrend direction | finalist | fail | in | $5,500 | 275.0 | 275.3 | 32.9 | - | 134 | - | 1.62 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Market Structure Dashboard (base, no added filter) | base | - | in | $1,430 | 71.5 | 71.6 | 12.5 | - | 55 | - | 2.04 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope (base, no added filter) | base | - | in | $1,429 | 71.4 | 71.5 | 22.7 | - | 104 | - | 1.64 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily MA100 slope + daily Smart Money Breakout last break | finalist | - | in | $1,302 | 65.1 | 65.2 | 23.6 | - | 101 | - | 1.45 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | in | $2,018 | 100.9 | 101.0 | 17.3 | - | 157 | - | 1.68 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Pivot Point SuperTrend trend and daily RMI Trend Sniper state | finalist | fail | in | $1,539 | 77.0 | 77.0 | 14.5 | - | 100 | - | 1.88 |
| round 2 (the Supertrend family as bot filters) | Top 2 + daily Smart Money Breakout last break | finalist | fail | in | $1,302 | 65.1 | 65.2 | 23.6 | - | 101 | - | 1.45 |
| round 2 (the Supertrend family as bot filters) | V3-lite (base, no added filter) | base | - | in | $1,656 | 82.8 | 82.9 | 45.3 | - | 99 | - | 1.21 |
| the bots' designs (FINAL10) | Top 1 | design | - | in | $2,165 | 108.3 | 108.4 | 41.9 | - | 158 | 1.18 | 1.16 |
| the bots' designs (FINAL10) | Top 2 | design | - | in | $2,018 | 100.9 | 101.0 | 17.3 | - | 157 | 1.34 | 1.68 |
| the bots' designs (FINAL10) | V3-lite | design | - | in | $1,656 | 82.8 | 82.9 | 45.3 | - | 99 | 1.28 | 1.21 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | -$311 | -15.5 | -15.5 | 51.2 | -0.18 | 1 | - | -0.28 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | -$148 | -7.4 | -7.4 | 31.1 | -0.18 | 1 | - | -0.28 |

**BTC (BTCUSDm), 8y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | SNP-X 1D LS F0 X0 S2 | variant | - | mixed | $938 | 46.9 | 4.9 | 19.2 | - | 68 | - | 0.39 |
| study 4 (this study) | RMI 1H LO F2-4H X0 S2 | variant | - | mixed | $481 | 24.1 | 2.7 | 9.5 | - | 211 | - | 0.47 |
| study 4 (this study) | AT 4H LS E200 XT2 S2 | variant | - | mixed | $484 | 24.2 | 2.7 | 10.6 | - | 219 | - | 0.45 |
| study 4 (this study) | SMB 4H LO F0 XAT S2 (COMBO) | variant | - | mixed | $371 | 18.6 | 2.2 | 4.6 | - | 114 | - | 0.56 |
| study 4 (this study) | PMAX 4H LS F0 XT2 S2 | finalist | fail | mixed | $505 | 25.2 | 2.9 | 8.8 | - | 196 | - | 0.49 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | finalist | fail | mixed | $696 | 34.8 | 3.8 | 11.0 | - | 154 | - | 0.55 |
| study 4 (this study) | SMB 4H LO E200 X0 S2 | variant | - | mixed | $1,914 | 95.7 | 8.8 | 11.6 | - | 57 | - | 0.83 |
| study 4 (this study) | ST 4H LS D50 X0 S2 | variant | - | mixed | $913 | 45.7 | 4.8 | 16.8 | - | 201 | - | 0.40 |
| study 4 (this study) | VS-T 4H LS STH X0 S2 | variant | - | mixed | $726 | 36.3 | 3.9 | 14.6 | - | 29 | - | 0.56 |
| study 1 (TradeIQ video 1) | 1D LaRSI R2 F3 S1 | finalist | fail | mixed | $1,035 | 51.7 | 5.4 | 22.2 | 1.30 | 56 | 1.77 | 0.44 |
| study 1 (TradeIQ video 1) | 1D VWRSI R3 F0 S1 | finalist | fail | mixed | $234 | 11.7 | 1.4 | 15.6 | 0.57 | 114 | 1.15 | 0.18 |
| study 1 (TradeIQ video 1) | 4H TSI R2 F1 S0 | finalist | pass | mixed | $873 | 43.7 | 4.6 | 15.7 | 1.76 | 353 | 1.30 | 0.40 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | mixed | $2,149 | 107.4 | 9.5 | 16.6 | - | 1,110 | - | 0.76 |
| study 3 (entry filters on the bots' designs) | Top 2 + 4H QQE MOD colour | finalist | fail | mixed | $2,245 | 112.3 | 9.9 | 17.5 | - | 1,112 | - | 0.79 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes (base, no added filter) | base | - | mixed | $5,815 | 290.7 | 18.6 | 32.5 | - | 60 | - | 0.48 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 | finalist | fail | mixed | $7,030 | 351.5 | 20.7 | 27.3 | - | 52 | - | 0.56 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 and 1H Laguerre RSI side | finalist | fail | mixed | $7,072 | 353.6 | 20.8 | 27.3 | - | 51 | - | 0.57 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | mixed | $2,149 | 107.4 | 9.5 | 16.6 | - | 1,110 | - | 0.76 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes (base, no added filter) | base | - | mixed | $5,815 | 290.7 | 18.6 | 32.5 | - | 60 | - | 0.48 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 1H Precision Sniper trend state and 4H Smart Money Breakout last break | finalist | pass | mixed | $6,091 | 304.6 | 19.1 | 30.9 | - | 57 | - | 0.50 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 4H Smart Money Breakout last break and 4H ADX above 20 | finalist | pass | mixed | $5,369 | 268.4 | 17.7 | 35.0 | - | 57 | - | 0.45 |
| the bots' designs (FINAL10) | Top 2 | design | - | mixed | $2,149 | 107.4 | 9.5 | 16.6 | - | 1,110 | 1.20 | 0.76 |
| the bots' designs (FINAL10) | Turtle System 2 + bot votes | design | - | mixed | $5,815 | 290.7 | 18.6 | 32.5 | - | 60 | 2.15 | 0.48 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $650 | 32.5 | 3.6 | 21.4 | 0.95 | 1 | - | 0.31 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $20,392 | 1019.6 | 35.2 | 77.6 | 0.95 | 1 | - | 0.31 |

**BTC (BTCUSDm), 5y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | SNP-X 1D LS F0 X0 S2 | variant | - | in | $714 | 35.7 | 6.3 | 18.9 | - | 49 | - | 0.50 |
| study 4 (this study) | RMI 1H LO F2-4H X0 S2 | variant | - | in | $336 | 16.8 | 3.2 | 7.8 | - | 122 | - | 0.50 |
| study 4 (this study) | AT 4H LS E200 XT2 S2 | variant | - | in | $491 | 24.5 | 4.5 | 10.9 | - | 138 | - | 0.67 |
| study 4 (this study) | SMB 4H LO F0 XAT S2 (COMBO) | variant | - | in | $352 | 17.6 | 3.3 | 4.7 | - | 74 | - | 0.71 |
| study 4 (this study) | PMAX 4H LS F0 XT2 S2 | finalist | fail | in | $495 | 24.8 | 4.5 | 8.0 | - | 123 | - | 0.70 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | finalist | fail | in | $595 | 29.7 | 5.3 | 8.7 | - | 95 | - | 0.81 |
| study 4 (this study) | SMB 4H LO E200 X0 S2 | variant | - | in | $476 | 23.8 | 4.4 | 12.5 | - | 41 | - | 0.52 |
| study 4 (this study) | ST 4H LS D50 X0 S2 | variant | - | in | $370 | 18.5 | 3.5 | 10.8 | - | 131 | - | 0.37 |
| study 4 (this study) | VS-T 4H LS STH X0 S2 | variant | - | in | $661 | 33.1 | 5.9 | 12.6 | - | 21 | - | 0.72 |
| study 1 (TradeIQ video 1) | 1D LaRSI R2 F3 S1 | finalist | fail | mixed | $254 | 12.7 | 2.4 | 15.7 | 0.64 | 37 | 1.34 | 0.28 |
| study 1 (TradeIQ video 1) | 1D VWRSI R3 F0 S1 | finalist | fail | mixed | $223 | 11.1 | 2.1 | 13.0 | 0.67 | 75 | 1.21 | 0.27 |
| study 1 (TradeIQ video 1) | 4H TSI R2 F1 S0 | finalist | pass | mixed | $419 | 21.0 | 3.9 | 10.1 | 1.61 | 214 | 1.31 | 0.47 |
| study 2 (TradeIQ video 2) | 1D MSD-FILTER MSD-F6 LaRSI R1 S1 | finalist | pass | mixed | $406 | 20.3 | 3.8 | 20.8 | 0.83 | 95 | 1.23 | 0.32 |
| study 2 (TradeIQ video 2) | 1D HA-MANAGED HA-AND LaRSI-R2-F3-S1 | finalist | fail | mixed | $275 | 13.8 | 2.6 | 15.6 | 0.69 | 36 | 1.38 | 0.30 |
| study 2 (TradeIQ video 2) | 1D COIL COIL-RIB X-3R none | finalist | pass | mixed | $279 | 13.9 | 2.6 | 14.7 | 0.80 | 23 | 1.51 | 0.34 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | in | $1,919 | 95.9 | 14.4 | 16.1 | - | 675 | - | 0.90 |
| study 3 (entry filters on the bots' designs) | Top 2 + 4H QQE MOD colour | finalist | fail | in | $2,021 | 101.1 | 15.0 | 16.1 | - | 677 | - | 0.95 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes (base, no added filter) | base | - | in | $1,547 | 77.3 | 12.1 | 38.4 | - | 41 | - | 0.34 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 | finalist | fail | in | $2,650 | 132.5 | 18.4 | 30.3 | - | 33 | - | 0.50 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 and 1H Laguerre RSI side | finalist | fail | in | $2,671 | 133.5 | 18.5 | 30.2 | - | 32 | - | 0.50 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | in | $1,919 | 95.9 | 14.4 | 16.1 | - | 675 | - | 0.90 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes (base, no added filter) | base | - | in | $1,547 | 77.3 | 12.1 | 38.4 | - | 41 | - | 0.34 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 1H Precision Sniper trend state and 4H Smart Money Breakout last break | finalist | pass | in | $2,239 | 112.0 | 16.2 | 35.2 | - | 39 | - | 0.42 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 4H Smart Money Breakout last break and 4H ADX above 20 | finalist | pass | in | $1,395 | 69.8 | 11.2 | 40.3 | - | 39 | - | 0.31 |
| the bots' designs (FINAL10) | Top 2 | design | - | in | $1,919 | 95.9 | 14.4 | 16.1 | - | 675 | 1.21 | 0.90 |
| the bots' designs (FINAL10) | Turtle System 2 + bot votes | design | - | in | $1,547 | 77.3 | 12.1 | 38.4 | - | 41 | 1.58 | 0.34 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $72 | 3.6 | 0.7 | 26.1 | 0.10 | 1 | - | 0.05 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $223 | 11.2 | 2.1 | 76.6 | 0.10 | 1 | - | 0.05 |

**BTC (BTCUSDm), new:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | SNP-X 1D LS F0 X0 S2 | variant | - | out | $225 | 11.3 | 5.1 | 3.6 | - | 13 | - | 1.41 |
| study 4 (this study) | RMI 1H LO F2-4H X0 S2 | variant | - | out | $114 | 5.7 | 2.6 | 2.3 | - | 64 | - | 1.18 |
| study 4 (this study) | AT 4H LS E200 XT2 S2 | variant | - | out | $2 | 0.1 | 0.0 | 2.3 | - | 56 | - | 0.04 |
| study 4 (this study) | SMB 4H LO F0 XAT S2 (COMBO) | variant | - | out | -$4 | -0.2 | -0.1 | 1.1 | - | 29 | - | -0.07 |
| study 4 (this study) | PMAX 4H LS F0 XT2 S2 | finalist | fail | out | -$49 | -2.4 | -1.2 | 3.8 | - | 53 | - | -0.80 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | finalist | fail | out | $18 | 0.9 | 0.4 | 1.5 | - | 41 | - | 0.35 |
| study 4 (this study) | SMB 4H LO E200 X0 S2 | variant | - | out | $255 | 12.8 | 5.8 | 2.9 | - | 12 | - | 1.83 |
| study 4 (this study) | ST 4H LS D50 X0 S2 | variant | - | out | $167 | 8.4 | 3.8 | 2.4 | - | 51 | - | 1.34 |
| study 4 (this study) | VS-T 4H LS STH X0 S2 | variant | - | out | $61 | 3.0 | 1.4 | 2.4 | - | 6 | - | 0.78 |
| study 1 (TradeIQ video 1) | 1D LaRSI R2 F3 S1 | finalist | fail | mixed | $235 | 11.7 | 5.3 | 3.3 | 3.38 | 13 | 6.68 | 1.64 |
| study 1 (TradeIQ video 1) | 1D VWRSI R3 F0 S1 | finalist | fail | mixed | $106 | 5.3 | 2.4 | 2.0 | 2.53 | 28 | 2.59 | 1.05 |
| study 1 (TradeIQ video 1) | 4H TSI R2 F1 S0 | finalist | pass | mixed | $201 | 10.0 | 4.6 | 2.4 | 4.02 | 89 | 2.88 | 1.64 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | out | $81 | 4.1 | 1.9 | 2.3 | - | 322 | - | 0.65 |
| study 3 (entry filters on the bots' designs) | Top 2 + 4H QQE MOD colour | finalist | fail | out | $75 | 3.8 | 1.7 | 2.2 | - | 322 | - | 0.60 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes (base, no added filter) | base | - | out | $858 | 42.9 | 18.2 | 9.4 | - | 14 | - | 1.57 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 | finalist | fail | out | $824 | 41.2 | 17.5 | 10.9 | - | 15 | - | 1.51 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 and 1H Laguerre RSI side | finalist | fail | out | $824 | 41.2 | 17.5 | 10.9 | - | 15 | - | 1.51 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | out | $81 | 4.1 | 1.9 | 2.3 | - | 322 | - | 0.65 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes (base, no added filter) | base | - | out | $858 | 42.9 | 18.2 | 9.4 | - | 14 | - | 1.57 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 1H Precision Sniper trend state and 4H Smart Money Breakout last break | finalist | pass | out | $858 | 42.9 | 18.2 | 9.4 | - | 14 | - | 1.57 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 4H Smart Money Breakout last break and 4H ADX above 20 | finalist | pass | out | $858 | 42.9 | 18.2 | 9.4 | - | 14 | - | 1.57 |
| the bots' designs (FINAL10) | Top 2 | design | - | out | $81 | 4.1 | 1.9 | 2.3 | - | 322 | 1.15 | 0.65 |
| the bots' designs (FINAL10) | Turtle System 2 + bot votes | design | - | out | $858 | 42.9 | 18.2 | 9.4 | - | 14 | 9.36 | 1.57 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | $226 | 11.3 | 5.1 | 4.8 | 2.28 | 1 | - | 1.41 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | $7,085 | 354.3 | 103.1 | 71.7 | 2.28 | 1 | - | 1.41 |

**BTC (BTCUSDm), 1y:**

| Source | Row | Role | Exam | Sample | Net | Return % | CAGR % | Max DD % | P/DD | Trades | PF | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| study 4 (this study) | SNP-X 1D LS F0 X0 S2 | variant | - | in | $244 | 12.2 | 12.2 | 10.5 | - | 12 | - | 0.87 |
| study 4 (this study) | RMI 1H LO F2-4H X0 S2 | variant | - | in | $28 | 1.4 | 1.4 | 5.6 | - | 26 | - | 0.32 |
| study 4 (this study) | AT 4H LS E200 XT2 S2 | variant | - | in | $60 | 3.0 | 3.0 | 5.0 | - | 36 | - | 0.35 |
| study 4 (this study) | SMB 4H LO F0 XAT S2 (COMBO) | variant | - | in | -$30 | -1.5 | -1.5 | 5.2 | - | 14 | - | -0.26 |
| study 4 (this study) | PMAX 4H LS F0 XT2 S2 | finalist | fail | in | $93 | 4.7 | 4.7 | 6.4 | - | 22 | - | 0.61 |
| study 4 (this study) | PP 4H LS E200 XT3 S2 | finalist | fail | in | $126 | 6.3 | 6.3 | 7.4 | - | 19 | - | 0.88 |
| study 4 (this study) | SMB 4H LO E200 X0 S2 | variant | - | in | $35 | 1.7 | 1.7 | 6.1 | - | 8 | - | 0.22 |
| study 4 (this study) | ST 4H LS D50 X0 S2 | variant | - | in | $2 | 0.1 | 0.1 | 10.0 | - | 31 | - | 0.01 |
| study 4 (this study) | VS-T 4H LS STH X0 S2 | variant | - | in | $124 | 6.2 | 6.2 | 8.0 | - | 5 | - | 0.80 |
| study 1 (TradeIQ video 1) | 1D LaRSI R2 F3 S1 | finalist | fail | out | $13 | 0.7 | 0.7 | 7.6 | 0.09 | 8 | 1.10 | 0.08 |
| study 1 (TradeIQ video 1) | 1D VWRSI R3 F0 S1 | finalist | fail | out | -$213 | -10.6 | -10.6 | 15.7 | -0.64 | 12 | 0.34 | -1.51 |
| study 1 (TradeIQ video 1) | 4H TSI R2 F1 S0 | finalist | pass | out | -$8 | -0.4 | -0.4 | 6.7 | -0.06 | 39 | 0.98 | -0.04 |
| study 2 (TradeIQ video 2) | 1D MSD-FILTER MSD-F6 LaRSI R1 S1 | finalist | pass | out | $209 | 10.5 | 10.5 | 10.9 | 0.86 | 18 | 1.58 | 0.75 |
| study 2 (TradeIQ video 2) | 1D HA-MANAGED HA-AND LaRSI-R2-F3-S1 | finalist | fail | out | $13 | 0.7 | 0.7 | 7.6 | 0.09 | 8 | 1.10 | 0.08 |
| study 2 (TradeIQ video 2) | 1D COIL COIL-RIB X-3R none | finalist | pass | out | $8 | 0.4 | 0.4 | 14.9 | 0.02 | 7 | 1.03 | 0.04 |
| study 3 (entry filters on the bots' designs) | Top 2 (base, no added filter) | base | - | in | $119 | 5.9 | 5.9 | 13.1 | - | 138 | - | 0.43 |
| study 3 (entry filters on the bots' designs) | Top 2 + 4H QQE MOD colour | finalist | fail | in | $119 | 5.9 | 5.9 | 13.1 | - | 138 | - | 0.43 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes (base, no added filter) | base | - | in | $1,039 | 52.0 | 52.0 | 22.4 | - | 7 | - | 0.81 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 | finalist | fail | in | $946 | 47.3 | 47.3 | 22.4 | - | 6 | - | 0.74 |
| study 3 (entry filters on the bots' designs) | Turtle System 2 + bot votes + daily shorts only below MA200 and 1H Laguerre RSI side | finalist | fail | in | $946 | 47.3 | 47.3 | 22.4 | - | 6 | - | 0.74 |
| round 2 (the Supertrend family as bot filters) | Top 2 (base, no added filter) | base | - | in | $119 | 5.9 | 5.9 | 13.1 | - | 138 | - | 0.43 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes (base, no added filter) | base | - | in | $1,039 | 52.0 | 52.0 | 22.4 | - | 7 | - | 0.81 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 1H Precision Sniper trend state and 4H Smart Money Breakout last break | finalist | pass | in | $1,039 | 52.0 | 52.0 | 22.4 | - | 7 | - | 0.81 |
| round 2 (the Supertrend family as bot filters) | Turtle System 2 + bot votes + 4H Smart Money Breakout last break and 4H ADX above 20 | finalist | pass | in | $635 | 31.7 | 31.8 | 23.4 | - | 7 | - | 0.66 |
| the bots' designs (FINAL10) | Top 2 | design | - | in | $119 | 5.9 | 5.9 | 13.1 | - | 138 | 1.08 | 0.43 |
| the bots' designs (FINAL10) | Turtle System 2 + bot votes | design | - | in | $1,039 | 52.0 | 52.0 | 22.4 | - | 7 | 3.66 | 0.81 |
| buy-and-hold | Buy and hold 0.01 lot (study 1's reference) | benchmark | - | - | -$303 | -15.1 | -15.2 | 22.9 | -0.65 | 1 | - | -0.91 |
| buy-and-hold | Buy and hold, $2,000 fully invested (no leverage) | benchmark | - | - | -$596 | -29.8 | -29.8 | 44.5 | -0.65 | 1 | - | -0.91 |

## 20. The caveats (the plan's own sentences)

- The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R. (7.8)
- A single pass is weak evidence. A pass rate of the qualifiers well above that of the non-qualifiers is the test this exam can make. (7.8)
- The pre-2021 windows are not unseen by us. Other rules were scored there (studies 1-3, FINAL10, the ladder), the market path is known, and the classic Supertrend's H4 direction was scored there as FINAL10 hybrids and as the ladder's gate (11, item 1). (3.2)
- Since e1 is BTC's only required exam, a BTC pass by an ST-family row rests on an unclean window. (11 item 1)
- Studies 1-3 scored other rules on e1 and e2, and FINAL10 scored its designs on e1. (11 item 2)
- The relative leg of every 4H row on e1 compares with ST's own 4H row, so its baseline is partly known there too. (7.6)
- The relative leg keeps a trending window from passing everything; it does not keep a ranging window from failing everything (3.2). On gold's e2, known to be hard for trend rules, the words are expected to be decided mainly by the absolute leg. (7.6)
- The relative leg (7.6) was designed knowing study 2's base rates. (11 item 3)
- C1's F1 and F2 rows, with the higher-timeframe E200 rows of C1's grid, and C2's STH rows were motivated partly by study 1's results: "MA200 helped BTC" and "the 4H MA200 on 1H rules helped BTC" (SURVEY.md 4.4). [...] C8's second reason, "the bots' own experience on gold", rests on results the repository holds on FINAL10's windows, the 8-year and new windows included, which hold e1. [...] These rows' e1 words carry "soft leak (idea)" (7.6). (11 item 11)
- improve/external_strategies.md ran Supertrend (10, 3) on H4 alone, always in and long only, on gold and BTC by period over 2021-2026, which is dv and cw. [...] So claim 11 ("Supertrend made nothing in 2025") is broadly known on gold in advance, and so, largely, are claims 1 and 3 on gold (it made money over 2021-2026). (11 item 12)
- The Balke study also scored gold and BTC on 8y and on new, which is e1. (11 item 12)
- C7 is not clean. Study 3's exam found MSD-D1 helping gold Top 2 in T1 and T2. Study 2's only gold champion to pass both of its exams was a 4H HA-MANAGED M2 row. These partners were therefore picked knowing results on e1 and e2. Their rows are scored on d, v and dv and are never selected. (6.10)
- Only 7 days fits e0 and round 2's T0 [...]. Their merge check is the weaker one, and that is said wherever e0 or T0 is reported. (3.5)
- The forward windows are the only fully clean test, so they bear on the recommendation even though they cannot change a verdict. (7.6)
- tr is out of sample only for this study's selection. [...] Silver is also not a clean test for the classic Supertrend (11, item 1); ST-family champions' silver row is marked so. (7.10)
- Other searches on the same two markets are not counted row by row (improve/, balke/, optimise/, sweeps/, levers/, robustness/, candidates/), so the total is a lower bound, and RESULTS.md says so and lists them. [...] This is the fourth study of its kind on the same two markets. (7.9)
- The video's costs include financing; ours are Exness spreads with no swap (1.4, question 4). (4.3)
- Status: information only (the licence; the owner's decision, 1.4, question 5). Its rows run, qualify and are ranked like the others, and its best row sits the exam (7.2). It is never a finalist and never proposed for a bot. (6.7, the VST rows)
- Live changes are the owner's decision, and a demo account comes first. (1.3)

## 21. Checks (the report's own computation of the words other modules wrote, and its checks of their files)

| Check | Result | Where they differ |
|---|---|---|
| comparisons_words.csv's words are 7.12's rule on their own d and v counts | agrees |  |
| comparisons.csv's pairs are the report's own pairing of 7.12 (pair_rows) | agrees |  |
| the d and v wins of comparisons.csv are the report's own, pair by pair (x1.0) | agrees |  |
| multiple_testing.csv holds 7.9's tests per symbol (the SPA and Reality Check of both universes against both benchmarks, once each, 5,000 resamples, a mean block of 8 weeks, seed 20261128, one T) | agrees |  |
| multiple_testing.csv's rows, duplicates and N are the study's (qualification.csv: every row run on the symbol, a duplicate counted once, DEVIATIONS.md entry 5) | agrees |  |
| multiple_testing.csv's deflated Sharpe lines are 7.9's (the highest dv weekly Sharpe and the finalists, results_run.csv's dv Sharpe, skewness and kurtosis, the trials' variance, the null variance) | agrees |  |
| cumulative_count.csv's totals are its counts summed (7.9: a lower bound), this study's count is grid.csv's rows counted once, 7.9's searches not counted are listed, and the best row is multiple_testing.csv's | agrees |  |
| the exam's words are 7.6's rule on the lines' own numbers (exam.csv, rescore_<w>.csv) | agrees |  |
| every examinable e0 line's labels hold 3.5's 'the weaker merge check (7 days)' (exam.csv) | agrees |  |
| exam.csv's verdicts are 3.7's for the required windows data_status.csv waives (required_waived) | agrees |  |
| claims_words.csv's words are 8.1's rule on the parts (claims.csv, claims_e1.csv) | agrees |  |
| transfer_verdicts.csv's 'generalises' is 7.10's rule on transfer.csv | agrees |  |
| placebo.csv's real R14 totals are run's (dv) and the exam's (its windows): matches_run and matches_exam | agrees |  |

## Files

`report_counts.csv`, `report_exam.csv`, `report_family_best.csv`, `report_null_rate.csv`, `report_transfer.csv`, `report_compare.csv`, `report_checks.csv`; the inputs: run's `grid.csv`, `results_run.csv`, `buy_and_hold.csv`, `run_info.csv`; select's `qualification.csv` and `FINALISTS.md`; tradeiq3_secondary's `comparisons.csv`, `comparisons_words.csv`, `comparisons_unmatched.csv`, `multiple_testing.csv`, `cumulative_count.csv`, `placebo.csv`, `transfer.csv`, `transfer_verdicts.csv`; tradeiq3_exam's `exam.csv`, `base_rate.csv`, `rescore_<w>.csv`; tradeiq3_claims' `claims_words.csv`, `claims.csv`, `claims_e1.csv`; DATA.md part 2's `data_status.csv` (after both freezes); the comparison page's data.
