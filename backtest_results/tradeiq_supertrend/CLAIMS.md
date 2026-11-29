# TradeIQ video 3 (the Supertrend family): the video's claims (PREREG 8)

Written by `python -B -m backtesting.research.tradeiq3 claims` on 29 Nov 2026 13:41 UTC, after both freezes. The claims are a replication on the video's own window, `cw` (2021-01-01 to 2026-11-01), per market; they are not an exam, because the video selected on those data (8.1). Gold and BTC are graded. The claim markets (EURUSDm, GBPUSDm, USDJPYm and USTECm, 6.11) and the same table on `e1` (2018-11-13 to 2021-01-01) are information: they bear on no selection and no verdict (3.1).

Inputs: run's files as FINALISTS.md froze them (their sha256 checked: grid.csv, results_run.csv, trades_cw.csv.gz, trades_cw-a.csv.gz, trades_cw-b.csv.gz, run_info.csv, holes.csv, data_rows.csv, data_runs.csv); the markets loaded to 2026-11-13 as run loaded them; the holes from holes.csv. Code: tradeiq3_claims.py efa7459e8f46, tradeiq3.py 7897eedde90c; the result code is run_info.csv's.

## How a part is graded (8.1)

| Class | A part holds when |
|---|---|
| F, a figure | ours is within 25% of the video's figure and, where the figure has a boundary, on the same side of it (1 for a PF or a ratio of two positive quantities, 0 for an amount of R, 0.5 for a share stated as more or less than half). A part that does not hold but whose 95% interval holds the video's figure is "consistent (within noise)" |
| B, a bound or a range | ours lies inside it, not widened |
| D, a direction | the strict inequality holds (<= or >= where the row writes it) |
| Z, flat, nothing, break-even | flat or negative: at most 0.25 x the row's R per year, pro-rated (0 if that is not positive); flat: \|R\| at most 0.25 x \|R per year\|; shorts about break-even or worse: R(shorts) <= 0.25 x R(longs); about nothing: PF in [0.9, 1.1]; just above water: (1.0, 1.1]; halves about the same: the larger PF / the smaller <= 1.25 |
| O, an ordering | Spearman's rank correlation with the video's order is above 0 |
| M, "most" | at least 4 of the six; all six is 6 of 6; most of any other set is more than half; a part that cannot be tested counts as not holding |
| E, an episode | 8.3 (the rule modules' extras) |
| C, a code statement | as stated in the row |

Every F figure is shown with its 95% interval: the percentile interval of 2,000 bootstrap resamples of each row's trades (seeded with `numpy.random.default_rng([20261129, crc32(row id), crc32(window)])`), or for a count the exact Poisson interval. A part that divides by a quantity that is not above 0 "cannot be tested here (denominator not above 0)". On a market a claim "holds" when every testable part holds, "holds or is consistent (within noise)" when every testable part holds or is consistent, "does not hold" when none does, and "holds in part" otherwise. Where x2.0 is named the verdict uses the x2.0 run; the fixed-trade x2 figure (the x1.0 trades with every spread they paid doubled; closer to the video's own stress test) and `x2_same` (the share of the x1.0 positions the x2.0 run reproduces) are shown beside it (4.3). Our costs carry no financing (1.4, question 4).

## Notes

- BTCUSDm: 1 claim rows are not examinable on e1 (3.5; data_rows.csv) and are not run there: BTCUSDm|1H|VST|VS-T|LS|F0|X0|S2 (not examinable (data))

## The verdicts

Gold and BTC are graded on `cw`; a word in their columns that is information (claim 62 on BTC, 8.2) says so.

| # | The video's claim | Gold | BTC | Claim markets (information) | e1 gold (information) | e1 BTC (information) |
|---|---|---|---|---|---|---|
| 1 | It makes money, barely: about 0.1R a trade | holds | holds or is consistent (within noise) | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 2 | Seven trades in ten lose (about 30% winners) | holds | holds | - | holds | holds |
| 3 | PF 1.17, and 5R a year per market | holds | holds or is consistent (within noise) | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 4 | Its mean winner is 2.5R | holds | holds | - | holds | does not hold |
| 5 | Four in ten trades are losers closed within two days | holds | holds | - | does not hold | does not hold |
| 6 | About one trade a week on every market | holds | holds | - | holds | holds |
| 7 | Doubling the costs removes more than half its profit: 55%, from 5R to 2.3R a year | holds or is consistent (within noise) | holds or is consistent (within noise) | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 8 | Without its five best trades it made 48R of about 320R | holds in part | holds in part | - | does not hold | holds |
| 9 | On 1H the same signals lose: PF 0.98 (4H: 1.17) | holds | holds or is consistent (within noise) | - | holds in part | holds |
| 10 | The EMA200 almost halves the trades, lifts PF from 1.17 to 1.33 and almost doubles R per trade. Filtered, Supertrend is "a fair tool", but its 1.33 is what the first three of the six made with no filter, and the next three are further ahead (chapter 9; SURVEY.md 1.3) | holds | holds in part | - | holds in part | holds in part |
| 11 | Supertrend made nothing in 2025 | does not hold | does not hold | - | cannot be tested here | cannot be tested here |
| 12 | The video's example episodes | does not hold | holds in part | USDJPYm does not hold | cannot be tested here | cannot be tested here |
| 13 | Each of the six makes more R per trade than ST: PPST 2.2x, RMI 2.5x, PS 2.7x, PMAX 3.4x, SMB 4.4x, VST 12.9x, in that order | holds or is consistent (within noise) | holds in part | - | holds in part | holds or is consistent (within noise) |
| 14 | Per year they make about 1.5 times ST's R; with costs doubled, more than 2 times | holds in part | holds in part | - | holds or is consistent (within noise) | holds in part |
| 15 | Each wins less often than ST, but has a bigger mean winner | holds | holds | - | holds | holds in part |
| 16 | Each passes the video's five checks | holds in part | does not hold | - | does not hold | holds in part |
| 17 | On the coins each has PF above 1.7; on gold their PFs lie between 1.4 and 2.8 | does not hold | does not hold | - | does not hold | holds |
| 18 | Forex is flat (five of the six make about nothing; VST 2.27), and the indexes lose (five of the six; PS just above water) | - | - | USTECm holds in part; EURUSDm+GBPUSDm+USDJPYm holds in part | - | - |
| 19 | Longs carry all six; on five of them the shorts are about break-even or worse (VST is the exception) | holds in part | holds in part | - | holds in part | holds |
| 20 | 2025 was flat or negative for most of the six | does not hold | holds | - | cannot be tested here | cannot be tested here |
| 21 | They mostly catch the same big moves | holds | holds | - | holds | holds |
| 22 | They win about one trade in four, and ten losses in a row will happen | holds | holds in part | - | holds in part | holds in part |
| 23 | 1,935 trades (a third fewer than ST), 27% winners, PF 1.34, 7R a year (4.9 at x2), mean winner 3.4R | holds or is consistent (within noise) | holds or is consistent (within noise) | - | holds or is consistent (within noise) | holds in part |
| 24 | Its best markets are Solana (2.6) and BNB (2); it loses on the S&P 500, the NASDAQ, EURUSD and GBPUSD | - | - | EURUSDm holds; GBPUSDm holds; USTECm does not hold | - | - |
| 25 | With the EMA200: PF 1.47 in both halves, and 9 of 11 markets profitable | holds or is consistent (within noise) | holds | - | cannot be tested here | cannot be tested here |
| 26 | One fast candle does not move the line; it moves only when the swings move | does not hold | does not hold | - | does not hold | does not hold |
| 27 | Gold 4H, March 2023: one buy, no flip, +6.3R while ST took seven trades. BTC, October 2026: a buy stopped within a day | holds | holds | - | cannot be tested here | cannot be tested here |
| 28 | 1,822 trades, 26% winners, PF 1.37, 7.5R a year, two or three trades a month, 5.3R a year at x2 | holds in part | holds or is consistent (within noise) | - | holds in part | holds or is consistent (within noise) |
| 29 | It held in both halves: PF 1.48 in the older half; the newer half below 1.37 | holds in part | holds | - | cannot be tested here | cannot be tested here |
| 30 | Two best trades on coins; Solana and BNB above 2; gold 1.45; the S&P 500 at 0.64, so keep it off stock indexes | holds | - | USTECm holds | holds or is consistent (within noise) | - |
| 31 | 2022 cost it 72R and 2025 another 59R, across the 11 markets | does not hold | holds | - | cannot be tested here | cannot be tested here |
| 32 | ADX above 20 on the signal candle: PF 1.43, about the same in both halves | holds in part | holds | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 33 | "Don't add another oscillator": trend strength helps more than an oscillator | does not hold | does not hold | - | holds in part | holds in part |
| 34 | Its sell needs a real fall, so it sells late and winners run | holds | holds | - | holds in part | holds |
| 35 | BNB, October 2023 and October 2026 | cannot be tested here (no BNB (8.5)) | cannot be tested here (no BNB (8.5)) | - | - | - |
| 36 | 9R a year, the best of the six; 1,987 trades, 26% winners, PF 1.42, 6.5R a year at x2 | holds in part | holds in part | - | holds in part | holds in part |
| 37 | Doubling the costs takes only 27% of its profit (ST: 55%) | holds or is consistent (within noise) | cannot be tested here | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 38 | Without its five best trades, still almost 300R across the 11 markets (ST: 48R) | does not hold | does not hold | - | holds in part | does not hold |
| 39 | The widest: 9 of 11 markets, gold 1.6, and the only one of the six above water on the NASDAQ | holds | information (no verdict) | USTECm cannot be tested here | holds | information (no verdict) |
| 40 | Longs made nearly all of its profit; shorts only broke even; its worst run was 20 losses in a row (XRP) | holds in part | cannot be tested here | - | holds in part | holds |
| 41 | The EMA200 lifts PF from 1.42 to 1.59, with 10 of 11 markets profitable | holds | holds or is consistent (within noise) | - | holds | holds or is consistent (within noise) |
| 42 | Gold, October 2026: a long on a Friday, stopped on the Monday. ETH, February 2025: one short, +5.1R | does not hold | - | - | cannot be tested here | - |
| 43 | 1,369 trades (less than half of ST's), 26% winners, PF 1.49, almost 8R a year from about two trades a month, 5.9R at x2 | holds or is consistent (within noise) | holds or is consistent (within noise) | - | holds in part | holds in part |
| 44 | All five coins and gold made money; Bitcoin 1.8 | holds | holds | - | does not hold | holds or is consistent (within noise) |
| 45 | The shorts lost; the older half 1.81 against 1.2; 2025 was a losing year | holds in part | holds in part | - | holds | holds |
| 46 | Trade only the buys; a sell label means close and wait | holds | holds in part | - | holds | holds |
| 47 | When the signal agrees with the daily EMA50, PF 1.63, and the newer half improves the most, to 1.53 | holds or is consistent (within noise) | holds in part | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 48 | One wild candle cannot flip it: it flips less than ST | holds | holds | - | holds | holds |
| 49 | USDJPY, September 2021: one buy, +8.2R (ST -2R). Solana, September 2026: a buy stopped a day later | - | - | USDJPYm holds | - | - |
| 50 | 965 trades (less than a third of ST's), PF 1.58, 7R a year from about one trade a month, 5.3R at x2 | holds or is consistent (within noise) | holds in part | - | holds in part | holds or is consistent (within noise) |
| 51 | 20% winners, but the mean winner is more than six times the mean loser | holds | holds | - | holds | holds or is consistent (within noise) |
| 52 | Solana 3.3, gold 2.8, XRP and BNB above 2; the worst of the six on GBPUSD and both indexes | holds | - | GBPUSDm holds; USTECm cannot be tested here | holds | - |
| 53 | Its longest losing streak was 26 trades, on BNB, across a whole year | information (no verdict) | information (no verdict) | - | information (no verdict) | information (no verdict) |
| 54 | ADX above 20 lifts PF from 1.58 to 1.65 | holds or is consistent (within noise) | holds in part | - | holds or is consistent (within noise) | holds in part |
| 55 | Inside a range it prints nothing where ST flips; its signals come about four days late | holds | holds | - | holds | holds |
| 56 | "Take every signal": you cannot know which one will be the big one | holds | holds | - | holds | holds in part |
| 57 | BTC 4H, June 2022: one short at $27,550, covered 26 days later at $22,130, +4.5R; the long after it was stopped | - | does not hold | - | - | cannot be tested here |
| 58 | On BTC 4H the line flipped 246 times, and only 49 flips printed a triangle | - | holds | - | - | holds in part |
| 59 | 339 trades (about five a year per market), 19% winners, a mean winner of almost 12R, PF 2.56, about 7R a year, 9 of 11 markets | holds | holds | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 60 | Its sells made money too | does not hold | holds | - | does not hold | holds |
| 61 | One trade is 42% of all it made; without it, VST is 7.5x ST per trade | holds in part | holds in part | - | holds or is consistent (within noise) | holds in part |
| 62 | On gold it lost 20 times in a row over three years, and 2024 was flat | holds in part | holds in part (information) | - | does not hold | does not hold |
| 63 | The EMA200 lifts PF from 2.56 to 2.79 | holds in part | holds | - | holds or is consistent (within noise) | holds or is consistent (within noise) |
| 64 | The one for forex: USDJPY 3.3, EURUSD almost 3; 2.27 across forex | - | - | EURUSDm holds; USDJPYm holds; EURUSDm+GBPUSDm+USDJPYm holds | - | - |
| 65 | BNB, May to October 2025: one buy held 176 days, +49R | cannot be tested here (no BNB (8.5)) | cannot be tested here (no BNB (8.5)) | - | - | - |
| 66 | Pair one script with one filter from another family; a second trend line adds nothing ("they'll just agree") | holds in part | does not hold | - | holds in part | does not hold |
| 67 | Exit on the opposite signal, "not before": no target beats a target | holds | holds | - | holds | holds |
| 68 | Trade it on 4H; below 4H is worse | holds | holds | - | does not hold | holds |

## The claims, part by part (cw)

### Claim 1. It makes money, barely: about 0.1R a trade

Rows: V(ST). Test: R per trade: F (0.1). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R per trade | F | 0.111R | 0.100R (boundary 0) | [-0.113R, 0.352R] | **holds** |  |
| BTC (BTCUSDm) | R per trade | F | 0.169R | 0.100R (boundary 0) | [-0.098R, 0.467R] | **consistent (within noise)** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 2. Seven trades in ten lose (about 30% winners)

Rows: V(ST). Test: win rate: F (30%). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | win rate | F | 34.2% | 30.0% | [28.3%, 40.5%] | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 30.0% | 30.0% | [24.6%, 35.2%] | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 3. PF 1.17, and 5R a year per market

Rows: V(ST). Test: PF: F (1.17); R per year: F (5). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF | F | 1.191 | 1.170 (boundary 1) | [0.824, 1.654] | **holds** |  |
| Gold (XAUUSDm) | R per year | F | 4.51R a year | 5.00R a year (boundary 0) | [-4.60R a year, 14.31R a year] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 1.272 | 1.170 (boundary 1) | [0.849, 1.791] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 8.49R a year | 5.00R a year (boundary 0) | [-4.94R a year, 23.48R a year] | **consistent (within noise)** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 4. Its mean winner is 2.5R

Rows: V(ST). Test: mean winner: F (2.5). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | mean winner | F | 2.028R | 2.500R (boundary 0) | [1.607R, 2.446R] | **holds** |  |
| BTC (BTCUSDm) | mean winner | F | 2.633R | 2.500R (boundary 0) | [2.010R, 3.424R] | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 5. Four in ten trades are losers closed within two days

Rows: V(ST). Test: early_losers: F (40%). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | early_losers | F | 32.1% | 40.0% | [26.2%, 38.0%] | **holds** |  |
| BTC (BTCUSDm) | early_losers | F | 35.8% | 40.0% | [30.4%, 41.3%] | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 6. About one trade a week on every market

Rows: V(ST). Test: trades per week (cw's days / 7): F (0.90, the video's implied rate). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per week | F | 0.78 a week (237 trades) | 0.90 a week | [0.68 a week, 0.88 a week] | **holds** |  |
| BTC (BTCUSDm) | trades per week | F | 0.96 a week (293 trades) | 0.90 a week | [0.86 a week, 1.08 a week] | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 7. Doubling the costs removes more than half its profit: 55%, from 5R to 2.3R a year

Rows: V(ST) at x1.0 and x2.0. Test: 1 - R(x2.0) / R(x1.0): F (0.55, boundary 0.5); R per year at x2.0: F (2.3). Our costs carry no financing (4.3). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the share of R that doubling the costs removes | F | 11.6% | 55.0% (boundary 0.5) | [3.5%, 123.4%] | **consistent (within noise)** | fixed-trade x2 16.3%; x2_same ST 0.970; our costs carry no financing (4.3) |
| Gold (XAUUSDm) | R per year at x2.0 | F | 3.99R a year | 2.30R a year (boundary 0) | [-5.14R a year, 13.80R a year] | **consistent (within noise)** | fixed-trade x2 3.77R a year; x2_same ST 0.970; our costs carry no financing (4.3) |
| BTC (BTCUSDm) | the share of R that doubling the costs removes | F | 18.5% | 55.0% (boundary 0.5) | [5.8%, 184.2%] | **consistent (within noise)** | fixed-trade x2 22.1%; x2_same ST 0.959; our costs carry no financing (4.3) |
| BTC (BTCUSDm) | R per year at x2.0 | F | 6.92R a year | 2.30R a year (boundary 0) | [-6.48R a year, 21.82R a year] | **consistent (within noise)** | fixed-trade x2 6.61R a year; x2_same ST 0.959; our costs carry no financing (4.3) |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 8. Without its five best trades it made 48R of about 320R

Rows: V(ST). Test: the share of total R in the five best trades: F (85%); R without them > 0: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the share of total R in the five best trades | F | 142.5% | 85.0% | [45.1%, 1403.2%] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R without the five best trades > 0 | D | -11.18R without the five best (total 26.30R) |  | - | **does not hold** |  |
| BTC (BTCUSDm) | the share of total R in the five best trades | F | 131.3% | 85.0% | [53.0%, 1111.0%] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R without the five best trades > 0 | D | -15.48R without the five best (total 49.50R) |  | - | **does not hold** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 9. On 1H the same signals lose: PF 0.98 (4H: 1.17)

Rows: V1H(ST), V(ST). Test: PF(1H): F (0.98, below 1); PF(1H) < PF(4H): D; R per trade(1H) < R per trade(4H): D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(1H) | F | 0.885 | 0.980 (boundary 1) | [0.716, 1.065] | **holds** |  |
| Gold (XAUUSDm) | PF(1H) < PF(4H) | D | 0.885 (1H) against 1.191 (4H) |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(1H) < R per trade(4H) | D | -0.077R (1H) against 0.111R (4H) |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(1H) | F | 1.067 | 0.980 (boundary 1) | [0.839, 1.334] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | PF(1H) < PF(4H) | D | 1.067 (1H) against 1.272 (4H) |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(1H) < R per trade(4H) | D | 0.046R (1H) against 0.169R (4H) |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 10. The EMA200 almost halves the trades, lifts PF from 1.17 to 1.33 and almost doubles R per trade. Filtered, Supertrend is "a fair tool", but its 1.33 is what the first three of the six made with no filter, and the next three are further ahead (chapter 9; SURVEY.md 1.3)

Rows: K(ST), V(ST); V(PPST), V(RMI), V(PS); V(PMAX), V(SMB), V(VST). Test: trades(K) / trades(V) in [0.375, 0.625]: B; PF(K) > PF(V): D; PF(K): F (1.33); R per trade(K) / R per trade(V): F (2.0); R per trade(K) > R per trade(V): D; PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS): D; PF(K(ST)) < the PF of each of V(PMAX), V(SMB) and V(VST): D, three parts. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades(K) / trades(V) in [0.375, 0.625] | B | 127 / 237 = 0.536 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K) > PF(V) | D | 1.376 against 1.191 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K) | F | 1.376 | 1.330 (boundary 1) | [0.825, 2.169] | **holds** |  |
| Gold (XAUUSDm) | R per trade(K) / R per trade(V) | F | 1.971 | 2.000 (boundary 1) | [-1.227, 24.080] | **holds** |  |
| Gold (XAUUSDm) | R per trade(K) > R per trade(V) | D | 0.219R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS) | D | 1.376 against the median 1.539 of PPST 1.539, RMI 1.352, PS 1.667 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K(ST)) < PF(V(PMAX)) | D | 1.376 against 1.700 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K(ST)) < PF(V(SMB)) | D | 1.376 against 2.756 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K(ST)) < PF(V(VST)) | D | 1.376 against 2.417 |  | - | **holds** |  |
| BTC (BTCUSDm) | trades(K) / trades(V) in [0.375, 0.625] | B | 157 / 293 = 0.536 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K) > PF(V) | D | 1.447 against 1.272 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K) | F | 1.447 | 1.330 (boundary 1) | [0.883, 2.290] | **holds** |  |
| BTC (BTCUSDm) | R per trade(K) / R per trade(V) | F | 1.568 | 2.000 (boundary 1) | [-0.556, 16.429] | **holds** |  |
| BTC (BTCUSDm) | R per trade(K) > R per trade(V) | D | 0.265R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS) | D | 1.447 against the median 1.392 of PPST 1.392, RMI 1.594, PS 0.954 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PF(K(ST)) < PF(V(PMAX)) | D | 1.447 against 1.647 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K(ST)) < PF(V(SMB)) | D | 1.447 against 1.816 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K(ST)) < PF(V(VST)) | D | 1.447 against 2.190 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds in part**.

### Claim 11. Supertrend made nothing in 2025

Rows: V(ST). Test: R of 2025: Z (flat or negative). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R of 2025 flat or negative | Z | R of 2025 14.30 against at most 1.13 (0.25 x 4.51R a year x 0.9993 years) |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R of 2025 flat or negative | Z | R of 2025 8.91 against at most 2.12 (0.25 x 8.49R a year x 0.9993 years) |  | - | **does not hold** |  |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **does not hold**.

### Claim 12. The video's example episodes

Rows: V(ST). Test: E (8.3): (a) BTC, January 2023; (b) gold, March 2023; (c) BTC, June 2022; (d) USDJPYm, September 2021, as information. XRP 2022, BNB 2023, ETH 2025 and BNB 2025 cannot be tested here. Markets: G, B; info. Not testable here: XRP 2022, BNB 2023, ETH 2025 and BNB 2025 (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | (b) gold, March 2023 | E | - |  | - | **does not hold** | 2 long(s) decided in the episode's days; the closest: decided 2023-03-10 12:00:00+00:00, R 7.15, 6 trade(s) in the 35 days after it (1 with R > 0), summed R 2.22; parts held: r, count, sum |
| BTC (BTCUSDm) | (a) BTC, January 2023 | E | - |  | - | **does not hold** | 1 long(s) decided in the episode's days; the closest: decided 2023-01-04 04:00:00+00:00, fill 16868, out 16662 after 2.4 days, R -1.09; parts held: fill |
| BTC (BTCUSDm) | (c) BTC, June 2022 | E | - |  | - | **holds** | 5 trade(s) decided in the episode's days, 5 with R < 0, summed R -3.67; parts held: count, negative, sum |
| USDJPY (USDJPYm) | (d) USDJPYm, September 2021 (information) | E | - |  | - | **does not hold** (information) | 8 trade(s) decided in the episode's days, 5 with R < 0, summed R 2.88; parts held: negative |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **holds in part**; USDJPY (USDJPYm): **does not hold** (information).

### Claim 13. Each of the six makes more R per trade than ST: PPST 2.2x, RMI 2.5x, PS 2.7x, PMAX 3.4x, SMB 4.4x, VST 12.9x, in that order

Rows: V(six), V(ST). Test: R per trade(s) > R per trade(ST): D, six parts; each ratio: F (the video's figure, boundary 1), six parts, testable only where ST's R per trade is above 0 (8.1); the order: O, Spearman's rank correlation of the six scripts' R per trade themselves (not the ratios) with the video's order. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R per trade(PPST) > R per trade(ST) | D | 0.336R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(PPST) / R per trade(ST) | F | 3.028 | 2.200 (boundary 1) | [-0.745, 34.561] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade(RMI) > R per trade(ST) | D | 0.226R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(RMI) / R per trade(ST) | F | 2.033 | 2.500 (boundary 1) | [-1.608, 24.033] | **holds** |  |
| Gold (XAUUSDm) | R per trade(PS) > R per trade(ST) | D | 0.468R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(PS) / R per trade(ST) | F | 4.220 | 2.700 (boundary 1) | [-3.000, 52.580] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade(PMAX) > R per trade(ST) | D | 0.497R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(PMAX) / R per trade(ST) | F | 4.475 | 3.400 (boundary 1) | [-1.141, 51.326] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade(SMB) > R per trade(ST) | D | 1.358R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(SMB) / R per trade(ST) | F | 12.237 | 4.400 (boundary 1) | [-1.353, 121.164] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade(VST) > R per trade(ST) | D | 1.238R against 0.111R |  | - | **holds** |  |
| Gold (XAUUSDm) | R per trade(VST) / R per trade(ST) | F | 11.157 | 12.900 (boundary 1) | [-10.200, 141.636] | **holds** |  |
| Gold (XAUUSDm) | the order | O | Spearman 0.886; PPST 0.336R, RMI 0.226R, PS 0.468R, PMAX 0.497R, SMB 1.358R, VST 1.238R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(PPST) > R per trade(ST) | D | 0.265R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(PPST) / R per trade(ST) | F | 1.567 | 2.200 (boundary 1) | [-0.986, 16.297] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per trade(RMI) > R per trade(ST) | D | 0.394R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(RMI) / R per trade(ST) | F | 2.331 | 2.500 (boundary 1) | [-0.478, 25.948] | **holds** |  |
| BTC (BTCUSDm) | R per trade(PS) > R per trade(ST) | D | -0.036R against 0.169R |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R per trade(PS) / R per trade(ST) | F | -0.214 | 2.700 (boundary 1) | [-8.255, 6.648] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per trade(PMAX) > R per trade(ST) | D | 0.458R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(PMAX) / R per trade(ST) | F | 2.709 | 3.400 (boundary 1) | [-0.559, 26.917] | **holds** |  |
| BTC (BTCUSDm) | R per trade(SMB) > R per trade(ST) | D | 0.652R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(SMB) / R per trade(ST) | F | 3.856 | 4.400 (boundary 1) | [-0.988, 42.756] | **holds** |  |
| BTC (BTCUSDm) | R per trade(VST) > R per trade(ST) | D | 1.015R against 0.169R |  | - | **holds** |  |
| BTC (BTCUSDm) | R per trade(VST) / R per trade(ST) | F | 6.007 | 12.900 (boundary 1) | [-4.297, 71.748] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | the order | O | Spearman 0.829; PPST 0.265R, RMI 0.394R, PS -0.036R, PMAX 0.458R, SMB 0.652R, VST 1.015R |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds in part**.

### Claim 14. Per year they make about 1.5 times ST's R; with costs doubled, more than 2 times

Rows: V(six), V(ST) at x1.0 and x2.0. Test: the median of the six ratios of R per year at x1.0: F (1.5); the median at x2.0 > 2: B. Cannot be tested on a market where ST's R per year at that cost is not above 0. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the median ratio of R per year at x1.0 | F | 1.598 | 1.500 (boundary 1) | [0.211, 17.476] | **holds** |  |
| Gold (XAUUSDm) | the median ratio of R per year at x2.0 > 2 | B | 1.341 |  | - | **does not hold** | fixed-trade x2 1.829; x2_same PPST 0.952; RMI 0.992; PS 0.962; PMAX 0.983; SMB 0.985; VST 0.964; ST 0.970 |
| BTC (BTCUSDm) | the median ratio of R per year at x1.0 | F | 1.179 | 1.500 (boundary 1) | [0.109, 9.960] | **holds** |  |
| BTC (BTCUSDm) | the median ratio of R per year at x2.0 > 2 | B | 1.072 |  | - | **does not hold** | fixed-trade x2 1.344; x2_same PPST 0.964; RMI 0.946; PS 0.929; PMAX 0.965; SMB 0.955; VST 0.972; ST 0.959 |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 15. Each wins less often than ST, but has a bigger mean winner

Rows: V(six), V(ST). Test: win rate < ST's: D, all six; mean winner > ST's: D, all six. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | win rate < ST's, all six | M | 6 of 6 |  | - | **holds** | ST's win rate 34.2%; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| Gold (XAUUSDm) | mean winner > ST's, all six | M | 6 of 6 |  | - | **holds** | ST's mean winner 2.028R; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | win rate < ST's, all six | M | 6 of 6 |  | - | **holds** | ST's win rate 30.0%; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | mean winner > ST's, all six | M | 6 of 6 |  | - | **holds** | ST's mean winner 2.633R; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 16. Each passes the video's five checks

Rows: V(six). Test: per market, for each of the six: R > 0 in cw-a and in cw-b; R without the five best > 0; R at x2.0 > 0 (all D). The claim holds on a market when all six pass all three. Pooled over gold and BTC, as information: at least 37 trades (200 x 2 / 11) and R > 0 on both markets. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R > 0 in cw-a and in cw-b, all six | M | 5 of 6 |  | - | **does not hold** | PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST no (holds at 6 of 6: all six) |
| Gold (XAUUSDm) | R without the five best > 0, all six | M | 0 of 6 |  | - | **does not hold** | PPST no; RMI no; PS no; PMAX no; SMB no; VST no (holds at 6 of 6: all six) |
| Gold (XAUUSDm) | R at x2.0 > 0, all six | M | 6 of 6 |  | - | **holds** | fixed-trade x2 6 hold; x2_same PPST 0.952; RMI 0.992; PS 0.962; PMAX 0.983; SMB 0.985; VST 0.964; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six); the fixed-trade x2 copies: PPST yes, RMI yes, PS yes, PMAX yes, SMB yes, VST yes |
| BTC (BTCUSDm) | R > 0 in cw-a and in cw-b, all six | M | 4 of 6 |  | - | **does not hold** | PPST yes; RMI yes; PS no; PMAX yes; SMB yes; VST no (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | R without the five best > 0, all six | M | 0 of 6 |  | - | **does not hold** | PPST no; RMI no; PS no; PMAX no; SMB no; VST no (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | R at x2.0 > 0, all six | M | 5 of 6 |  | - | **does not hold** | fixed-trade x2 5 hold; x2_same PPST 0.964; RMI 0.946; PS 0.929; PMAX 0.965; SMB 0.955; VST 0.972; PPST yes; RMI yes; PS no; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six); the fixed-trade x2 copies: PPST yes, RMI yes, PS no, PMAX yes, SMB yes, VST yes |
| XAUUSDm+BTCUSDm | pooled over gold and BTC: at least 37 trades, all six | M | 6 of 6 |  | - | **holds** (information) | trades PPST 344, RMI 337, PS 179, PMAX 258, SMB 176, VST 64; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| XAUUSDm+BTCUSDm | pooled over gold and BTC: R > 0 on both markets, all six | M | 5 of 6 |  | - | **does not hold** (information) | PPST yes; RMI yes; PS no; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **does not hold**; XAUUSDm+BTCUSDm: **holds in part** (information).

### Claim 17. On the coins each has PF above 1.7; on gold their PFs lie between 1.4 and 2.8

Rows: V(six). Test: BTC: PF > 1.7, B, all six; gold: PF in [1.4, 2.8], B, all six. The count is reported. Markets: G (gold part), B (coins part).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | gold: PF in [1.4, 2.8], all six | M | 5 of 6 |  | - | **does not hold** | PFs PPST 1.539, RMI 1.352, PS 1.667, PMAX 1.700, SMB 2.756, VST 2.417; PPST yes; RMI no; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | BTC (the coins): PF > 1.7, all six | M | 2 of 6 |  | - | **does not hold** | PFs PPST 1.392, RMI 1.594, PS 0.954, PMAX 1.647, SMB 1.816, VST 2.190; PPST no; RMI no; PS no; PMAX no; SMB yes; VST yes (holds at 6 of 6: all six) |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **does not hold**.

### Claim 18. Forex is flat (five of the six make about nothing; VST 2.27), and the indexes lose (five of the six; PS just above water)

Rows: V(six) on EURUSDm, GBPUSDm, USDJPYm (pooled: their trades together) and USTECm. Test: FX: the five other than VST about nothing, Z; VST's pooled FX PF: F (2.27). USTECm: the five other than PS PF < 1, D; PS just above water, Z. Markets: info. Not testable here: the S&P 500 half (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: PPST about nothing | Z | 0.964 |  | - | **holds** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: RMI about nothing | Z | 1.136 |  | - | **does not hold** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: PS about nothing | Z | 1.079 |  | - | **holds** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: PMAX about nothing | Z | 1.043 |  | - | **holds** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: SMB about nothing | Z | 0.926 |  | - | **holds** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | FX pooled: VST's PF | F | 2.631 | 2.270 (boundary 1) | [0.967, 5.199] | **holds** (information) |  |
| Nasdaq (USTECm) | USTECm: PPST's PF < 1 | D | 1.031 |  | - | **does not hold** (information) |  |
| Nasdaq (USTECm) | USTECm: RMI's PF < 1 | D | 0.749 |  | - | **holds** (information) |  |
| Nasdaq (USTECm) | USTECm: PS just above water | Z | - |  | - | **cannot be tested here (USTECm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 is not examinable (warm-up) on cw (3.5))** (information) |  |
| Nasdaq (USTECm) | USTECm: PMAX's PF < 1 | D | 0.999 |  | - | **holds** (information) |  |
| Nasdaq (USTECm) | USTECm: SMB's PF < 1 | D | 1.000 |  | - | **holds** (information) |  |
| Nasdaq (USTECm) | USTECm: VST's PF < 1 | D | 1.346 |  | - | **does not hold** (information) |  |

The claim: Nasdaq (USTECm): **holds in part** (information); EURUSDm+GBPUSDm+USDJPYm: **holds in part** (information).

### Claim 19. Longs carry all six; on five of them the shorts are about break-even or worse (VST is the exception)

Rows: V(six). Test: R(longs) > R(shorts): D, all six; the five other than VST about break-even or worse: Z. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R(longs) > R(shorts), all six | M | 6 of 6 |  | - | **holds** | PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| Gold (XAUUSDm) | the five other than VST: shorts about break-even or worse | M | 4 of 5 |  | - | **does not hold** | PPST yes; RMI yes; PS no; PMAX yes; SMB yes (holds at 5 of 5: the five other than VST) |
| BTC (BTCUSDm) | R(longs) > R(shorts), all six | M | 6 of 6 |  | - | **holds** | PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | the five other than VST: shorts about break-even or worse | M | 4 of 5 |  | - | **does not hold** | PPST yes; RMI yes; PS cannot be tested; PMAX yes; SMB yes; 1 cannot be tested and count as not holding (holds at 5 of 5: the five other than VST) |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 20. 2025 was flat or negative for most of the six

Rows: V(six). Test: R of 2025 flat or negative (Z) for at least 4 of 6 (M). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R of 2025 flat or negative for at least 4 of 6 | M | 0 of 6 |  | - | **does not hold** | PPST no; RMI no; PS no; PMAX no; SMB no; VST no (holds at 4 of 6: most: 4 of 6) |
| BTC (BTCUSDm) | R of 2025 flat or negative for at least 4 of 6 | M | 6 of 6 |  | - | **holds** | PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 4 of 6: most: 4 of 6) |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **holds**.

### Claim 21. They mostly catch the same big moves

Rows: V(six). Test: for each script, how many of its five best trades (by R) overlap, for at least half of the shorter holding interval, one of the five best trades of another of the six. The claim holds when that number is at least 3 for at least 4 of the six (M). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6 | M | 6 of 6 |  | - | **holds** | overlapping best trades PPST 5, RMI 5, PS 5, PMAX 5, SMB 5, VST 4; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 4 of 6: most: 4 of 6) |
| BTC (BTCUSDm) | the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6 | M | 5 of 6 |  | - | **holds** | overlapping best trades PPST 5, RMI 5, PS 2, PMAX 5, SMB 4, VST 4; PPST yes; RMI yes; PS no; PMAX yes; SMB yes; VST yes (holds at 4 of 6: most: 4 of 6) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 22. They win about one trade in four, and ten losses in a row will happen

Rows: V(six). Test: the median of the six win rates: F (25%); the longest losing streak >= 10: B, all six. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the median of the six win rates | F | 26.9% | 25.0% | [21.9%, 31.5%] | **holds** |  |
| Gold (XAUUSDm) | the longest losing streak >= 10, all six | M | 6 of 6 |  | - | **holds** | the longest streaks PPST 12, RMI 11, PS 11, PMAX 10, SMB 10, VST 20; PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |
| BTC (BTCUSDm) | the median of the six win rates | F | 23.9% | 25.0% | [19.5%, 27.6%] | **holds** |  |
| BTC (BTCUSDm) | the longest losing streak >= 10, all six | M | 5 of 6 |  | - | **does not hold** | the longest streaks PPST 14, RMI 9, PS 26, PMAX 11, SMB 12, VST 10; PPST yes; RMI no; PS yes; PMAX yes; SMB yes; VST yes (holds at 6 of 6: all six) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds in part**.

### Claim 23. 1,935 trades (a third fewer than ST), 27% winners, PF 1.34, 7R a year (4.9 at x2), mean winner 3.4R

Rows: V(PPST), V(ST). Test: trades per market-year: F (30.2); trades / ST's: F (0.64); win rate: F (27%); PF: F (1.34); R per year: F (7); at x2.0: F (4.9); mean winner: F (3.4). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per market-year | F | 25.21 a market-year (147 trades) | 30.20 a market-year | [21.30 a market-year, 29.63 a market-year] | **holds** |  |
| Gold (XAUUSDm) | trades / ST's trades | F | 0.620 (147 / 237 trades) | 0.640 (boundary 1) | [0.501, 0.765] | **holds** |  |
| Gold (XAUUSDm) | win rate | F | 31.3% | 27.0% | [23.8%, 38.8%] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 1.539 | 1.340 (boundary 1) | [0.860, 2.510] | **holds** |  |
| Gold (XAUUSDm) | R per year | F | 8.47R a year | 7.00R a year (boundary 0) | [-2.39R a year, 21.87R a year] | **holds** |  |
| Gold (XAUUSDm) | R per year at x2.0 | F | 6.96R a year | 4.90R a year (boundary 0) | [-3.71R a year, 20.52R a year] | **consistent (within noise)** | fixed-trade x2 8.01R a year; x2_same PPST 0.952 |
| Gold (XAUUSDm) | mean winner | F | 3.067R | 3.400R (boundary 0) | [2.031R, 4.464R] | **holds** |  |
| BTC (BTCUSDm) | trades per market-year | F | 33.78 a market-year (197 trades) | 30.20 a market-year | [29.23 a market-year, 38.84 a market-year] | **holds** |  |
| BTC (BTCUSDm) | trades / ST's trades | F | 0.672 (197 / 293 trades) | 0.640 (boundary 1) | [0.558, 0.808] | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 28.4% | 27.0% | [22.3%, 34.5%] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 1.392 | 1.340 (boundary 1) | [0.815, 2.128] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 8.95R a year | 7.00R a year (boundary 0) | [-4.45R a year, 24.16R a year] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per year at x2.0 | F | 8.03R a year | 4.90R a year (boundary 0) | [-5.48R a year, 23.23R a year] | **consistent (within noise)** | fixed-trade x2 7.66R a year; x2_same PPST 0.964 |
| BTC (BTCUSDm) | mean winner | F | 3.305R | 3.400R (boundary 0) | [2.227R, 4.660R] | **holds** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 24. Its best markets are Solana (2.6) and BNB (2); it loses on the S&P 500, the NASDAQ, EURUSD and GBPUSD

Rows: V(PPST). Test: PF < 1 on USTECm, EURUSDm and GBPUSDm, each: D. Solana, BNB and the S&P 500 cannot be tested here. Markets: info. Not testable here: Solana, BNB and the S&P 500 (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Nasdaq (USTECm) | USTECm: PF < 1 | D | 1.031 |  | - | **does not hold** (information) |  |
| EURUSD (EURUSDm) | EURUSDm: PF < 1 | D | 0.856 |  | - | **holds** (information) |  |
| GBPUSD (GBPUSDm) | GBPUSDm: PF < 1 | D | 0.844 |  | - | **holds** (information) |  |

The claim: EURUSD (EURUSDm): **holds** (information); GBPUSD (GBPUSDm): **holds** (information); Nasdaq (USTECm): **does not hold** (information).

### Claim 25. With the EMA200: PF 1.47 in both halves, and 9 of 11 markets profitable

Rows: K(PPST). Test: PF in cw-a and in cw-b: F (1.47) each. The markets part cannot be tested per market; R > 0 on gold and BTC is reported. Markets: G, B. Not testable here: 9 of 11 markets (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF in cw-a | F | 1.550 | 1.470 (boundary 1) | [0.634, 3.078] | **holds** |  |
| Gold (XAUUSDm) | PF in cw-b | F | 2.253 | 1.470 (boundary 1) | [0.565, 5.148] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R > 0 (reported) | D | total R 48.69 |  | - | **holds** (information) |  |
| BTC (BTCUSDm) | PF in cw-a | F | 1.676 | 1.470 (boundary 1) | [0.610, 3.409] | **holds** |  |
| BTC (BTCUSDm) | PF in cw-b | F | 1.261 | 1.470 (boundary 1) | [0.396, 2.825] | **holds** |  |
| BTC (BTCUSDm) | R > 0 (reported) | D | total R 33.08 |  | - | **holds** (information) |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds**.

### Claim 26. One fast candle does not move the line; it moves only when the swings move

Rows: the PPST port, 4H, cw. Test: the share of bars on which TSL changes while no pivot is confirmed on that bar and the trend does not flip. The literal claim holds only at 0 (C). It is expected not to hold, because the line carries an ATR term that changes every bar. The practical version is claim 23's trade ratio. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the line moves only when the swings move (one fast candle does not move it) | C | - |  | - | **does not hold** | 1567 of 9312 4H bars (16.8%) move the line with no pivot confirmed and no flip (6658 such bars, 23.5% of them move it); the line moves on 2931 bars, 2522 bars confirm a pivot and 147 flip. The plan expects the claim not to hold: the line carries an ATR term that changes every bar; its practical version is claim 23's trade ratio |
| BTC (BTCUSDm) | the line moves only when the swings move (one fast candle does not move it) | C | - |  | - | **does not hold** | 2310 of 12743 4H bars (18.1%) move the line with no pivot confirmed and no flip (9038 such bars, 25.6% of them move it); the line moves on 4012 bars, 3538 bars confirm a pivot and 197 flip. The plan expects the claim not to hold: the line carries an ATR term that changes every bar; its practical version is claim 23's trade ratio |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **does not hold**.

### Claim 27. Gold 4H, March 2023: one buy, no flip, +6.3R while ST took seven trades. BTC, October 2026: a buy stopped within a day

Rows: V(PPST), V(ST). Test: E (8.3). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | 27(a) gold, March 2023: one buy, no flip, +6.3R while ST took seven trades (8.3) | E | - |  | - | **holds** | 2 long(s) of V(PPST) decided in March 2023; the closest: decided 2023-03-10 16:00:00+00:00, fill 1863.22, out 1995.62 (signal) after 35.0 days, R 7.06, 7 V(ST) trades decided inside it; parts held: fill, hold, exit, r, st_trades |
| BTC (BTCUSDm) | 27(b) BTC, October 2026: a buy stopped within a day (8.3) | E | - |  | - | **holds** | 1 long(s) of V(PPST) decided in October 2026; the closest: decided 2026-10-21 12:00:00+00:00, out (stop) 20.6 hours after its fill; parts held: stop, within |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 28. 1,822 trades, 26% winners, PF 1.37, 7.5R a year, two or three trades a month, 5.3R a year at x2

Rows: V(RMI). Test: trades per market-year: F (28.4); win rate: F (26%); PF: F (1.37); R per year: F (7.5); trades per month: B, [2, 3]; R per year at x2.0: F (5.3). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per market-year | F | 22.81 a market-year (133 trades) | 28.40 a market-year | [19.10 a market-year, 27.03 a market-year] | **holds** |  |
| Gold (XAUUSDm) | win rate | F | 31.6% | 26.0% | [24.1%, 39.8%] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 1.352 | 1.370 (boundary 1) | [0.775, 2.106] | **holds** |  |
| Gold (XAUUSDm) | R per year | F | 5.15R a year | 7.50R a year (boundary 0) | [-3.59R a year, 14.86R a year] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per year at x2.0 | F | 4.84R a year | 5.30R a year (boundary 0) | [-3.92R a year, 14.56R a year] | **holds** | fixed-trade x2 4.71R a year; x2_same RMI 0.992 |
| Gold (XAUUSDm) | trades per month in [2, 3] | B | 1.90 a month |  | - | **does not hold** |  |
| BTC (BTCUSDm) | trades per market-year | F | 34.98 a market-year (204 trades) | 28.40 a market-year | [30.35 a market-year, 40.13 a market-year] | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 27.0% | 26.0% | [21.1%, 32.8%] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 1.594 | 1.370 (boundary 1) | [0.898, 2.517] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 13.78R a year | 7.50R a year (boundary 0) | [-2.59R a year, 32.56R a year] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per year at x2.0 | F | 6.80R a year | 5.30R a year (boundary 0) | [-6.63R a year, 21.78R a year] | **consistent (within noise)** | fixed-trade x2 12.48R a year; x2_same RMI 0.946 |
| BTC (BTCUSDm) | trades per month in [2, 3] | B | 2.92 a month |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 29. It held in both halves: PF 1.48 in the older half; the newer half below 1.37

Rows: V(RMI). Test: PF(cw-a): F (1.48); PF(cw-b) < PF(cw): D, and PF(cw-b) > 1: B. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(cw-a) | F | 1.019 | 1.480 (boundary 1) | [0.413, 1.948] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | PF(cw-b) < PF(cw) | D | 1.718 against 1.352 |  | - | **does not hold** |  |
| Gold (XAUUSDm) | PF(cw-b) > 1 | B | 1.718 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(cw-a) | F | 1.738 | 1.480 (boundary 1) | [0.677, 3.312] | **holds** |  |
| BTC (BTCUSDm) | PF(cw-b) < PF(cw) | D | 1.452 against 1.594 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(cw-b) > 1 | B | 1.452 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds**.

### Claim 30. Two best trades on coins; Solana and BNB above 2; gold 1.45; the S&P 500 at 0.64, so keep it off stock indexes

Rows: V(RMI). Test: gold PF: F (1.45); USTECm PF < 1: D, information. The coins and the S&P 500 cannot be tested here. Markets: G; info. Not testable here: the coins and the S&P 500 (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | gold PF | F | 1.352 | 1.450 (boundary 1) | [0.775, 2.106] | **holds** |  |
| Nasdaq (USTECm) | USTECm: PF < 1 | D | 0.749 |  | - | **holds** (information) |  |

The claim: Gold (XAUUSDm): **holds**; Nasdaq (USTECm): **holds** (information).

### Claim 31. 2022 cost it 72R and 2025 another 59R, across the 11 markets

Rows: V(RMI). Test: R of 2022 < 0 and R of 2025 < 0: D (the video's amounts are pooled). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R of 2022 < 0 | D | R of 2022 3.08 |  | - | **does not hold** |  |
| Gold (XAUUSDm) | R of 2025 < 0 | D | R of 2025 15.73 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R of 2022 < 0 | D | R of 2022 -8.90 |  | - | **holds** |  |
| BTC (BTCUSDm) | R of 2025 < 0 | D | R of 2025 -15.67 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **holds**.

### Claim 32. ADX above 20 on the signal candle: PF 1.43, about the same in both halves

Rows: K(RMI). Test: PF: F (1.43); the halves about the same: Z. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF | F | 0.848 | 1.430 (boundary 1) | [0.418, 1.443] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | the halves about the same | Z | PF 0.690 (cw-a), 1.034 (cw-b) |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PF | F | 1.561 | 1.430 (boundary 1) | [0.753, 2.737] | **holds** |  |
| BTC (BTCUSDm) | the halves about the same | Z | PF 1.493 (cw-a), 1.637 (cw-b) |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds**.

### Claim 33. "Don't add another oscillator": trend strength helps more than an oscillator

Rows: RMI with ADX20 and with O50, 4H, LS. Test: PF(ADX20) > PF(O50): D. The same on 1H and 1D as information. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(ADX20) > PF(O50) on 4H | D | - |  | - | **does not hold** | graded (8.1); PF 0.8484 (ADX20, 91 trades) against 1.352 (O50, 133 trades) |
| Gold (XAUUSDm) | PF(ADX20) > PF(O50) on 1H | D | - |  | - | **does not hold** (information) | information (8.2: the same on 1H and 1D); PF 1.075 (ADX20, 316 trades) against 1.132 (O50, 469 trades) |
| Gold (XAUUSDm) | PF(ADX20) > PF(O50) on 1D | D | - |  | - | **does not hold** (information) | information (8.2: the same on 1H and 1D); PF 0.4592 (ADX20, 11 trades) against 0.6009 (O50, 16 trades) |
| BTC (BTCUSDm) | PF(ADX20) > PF(O50) on 4H | D | - |  | - | **does not hold** | graded (8.1); PF 1.561 (ADX20, 140 trades) against 1.606 (O50, 203 trades) |
| BTC (BTCUSDm) | PF(ADX20) > PF(O50) on 1H | D | - |  | - | **holds** (information) | information (8.2: the same on 1H and 1D); PF 1.231 (ADX20, 486 trades) against 1.206 (O50, 722 trades) |
| BTC (BTCUSDm) | PF(ADX20) > PF(O50) on 1D | D | - |  | - | **does not hold** (information) | information (8.2: the same on 1H and 1D); PF 0.5946 (ADX20, 18 trades) against 1.604 (O50, 24 trades) |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **does not hold**.

### Claim 34. Its sell needs a real fall, so it sells late and winners run

Rows: V(RMI), V(ST). Test: median holding time > ST's: D; mean winner > ST's: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | median holding time > ST's | D | 144.5 h against 108.0 h |  | - | **holds** |  |
| Gold (XAUUSDm) | mean winner > ST's | D | 2.747R against 2.028R |  | - | **holds** |  |
| BTC (BTCUSDm) | median holding time > ST's | D | 93.6 h against 84.9 h |  | - | **holds** |  |
| BTC (BTCUSDm) | mean winner > ST's | D | 3.921R against 2.633R |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 35. BNB, October 2023 and October 2026

Rows: -. Test: cannot be tested here (no BNB (8.5)). Markets: -. Not testable here: no BNB (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| - | the claim | - | - |  | - | **cannot be tested here (no BNB (8.5))** (information) |  |

### Claim 36. 9R a year, the best of the six; 1,987 trades, 26% winners, PF 1.42, 6.5R a year at x2

Rows: V(PS), V(six). Test: R per year: F (9), and the highest of the six: D; trades per market-year: F (31.0); win rate: F (26%); PF: F (1.42); R per year at x2.0: F (6.5). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R per year | F | 4.26R a year | 9.00R a year (boundary 0) | [-2.78R a year, 12.47R a year] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | the highest R per year of the six | D | PPST 8.47R a year, RMI 5.15R a year, PS 4.26R a year, PMAX 9.96R a year, SMB 15.37R a year, VST 5.95R a year |  | - | **does not hold** |  |
| Gold (XAUUSDm) | trades per market-year | F | 9.09 a market-year (53 trades) | 31.00 a market-year | [6.81 a market-year, 11.89 a market-year] | **does not hold** |  |
| Gold (XAUUSDm) | win rate | F | 26.4% | 26.0% | [15.1%, 39.6%] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 1.667 | 1.420 (boundary 1) | [0.617, 3.292] | **holds** |  |
| Gold (XAUUSDm) | R per year at x2.0 | F | 4.10R a year | 6.50R a year (boundary 0) | [-2.99R a year, 12.34R a year] | **consistent (within noise)** | fixed-trade x2 4.06R a year; x2_same PS 0.962 |
| BTC (BTCUSDm) | R per year | F | -0.78R a year | 9.00R a year (boundary 0) | [-10.78R a year, 10.52R a year] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | the highest R per year of the six | D | PPST 8.95R a year, RMI 13.78R a year, PS -0.78R a year, PMAX 11.07R a year, SMB 12.29R a year, VST 6.26R a year |  | - | **does not hold** |  |
| BTC (BTCUSDm) | trades per market-year | F | 21.61 a market-year (126 trades) | 31.00 a market-year | [18.00 a market-year, 25.73 a market-year] | **does not hold** |  |
| BTC (BTCUSDm) | win rate | F | 17.5% | 26.0% | [11.1%, 23.8%] | **does not hold** |  |
| BTC (BTCUSDm) | PF | F | 0.954 | 1.420 (boundary 1) | [0.409, 1.652] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per year at x2.0 | F | -1.73R a year | 6.50R a year (boundary 0) | [-11.73R a year, 9.59R a year] | **consistent (within noise)** | fixed-trade x2 -1.71R a year; x2_same PS 0.929 |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 37. Doubling the costs takes only 27% of its profit (ST: 55%)

Rows: V(PS), V(ST) at x1.0 and x2.0. Test: PS's share removed: F (0.27, boundary 0.5); PS's share < ST's: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PS's share removed by doubling the costs | F | 3.7% | 27.0% (boundary 0.5) | [1.0%, 41.1%] | **consistent (within noise)** | fixed-trade x2 4.7%; x2_same PS 0.962; our costs carry no financing (4.3) |
| Gold (XAUUSDm) | PS's share < ST's | D | 3.7% against 11.6% |  | - | **holds** | fixed-trade x2 -0.1163; x2_same PS 0.962; ST 0.970; our costs carry no financing (4.3) |
| BTC (BTCUSDm) | PS's share removed by doubling the costs | F | - | 27.0% (boundary 0.5) | - | **cannot be tested here (denominator not above 0: PS's R at x1.0 is not above 0)** | fixed-trade x2 -; x2_same PS 0.929; our costs carry no financing (4.3) |
| BTC (BTCUSDm) | PS's share < ST's | D | - against 18.5% |  | - | **cannot be tested here (denominator not above 0: an R at x1.0 is not above 0)** | fixed-trade x2 -; x2_same PS 0.929; ST 0.959; our costs carry no financing (4.3) |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **cannot be tested here**.

### Claim 38. Without its five best trades, still almost 300R across the 11 markets (ST: 48R)

Rows: V(PS), V(ST). Test: R without the five best > 0: D; the share of R kept without the five best, PS's > ST's: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PS: R without the five best > 0 | D | -21.37R |  | - | **does not hold** |  |
| Gold (XAUUSDm) | the share of R kept without the five best: PS's > ST's | D | -86.1% against -42.5% |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PS: R without the five best > 0 | D | -63.28R |  | - | **does not hold** |  |
| BTC (BTCUSDm) | the share of R kept without the five best: PS's > ST's | D | - against -31.3% |  | - | **cannot be tested here (denominator not above 0: a total R is not above 0)** |  |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **does not hold**.

### Claim 39. The widest: 9 of 11 markets, gold 1.6, and the only one of the six above water on the NASDAQ

Rows: V(PS), V(six). Test: gold PF: F (1.6); USTECm: PS's PF > 1, D, and the highest of the six, D (information). Markets: G; info. Not testable here: Solana, XRP; 9 of 11 markets (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | gold PF | F | 1.667 | 1.600 (boundary 1) | [0.617, 3.292] | **holds** |  |
| Gold (XAUUSDm) | R > 0 (reported) | D | total R 24.82 |  | - | **holds** (information) |  |
| BTC (BTCUSDm) | R > 0 (reported) | D | total R -4.56 |  | - | **does not hold** (information) |  |
| Nasdaq (USTECm) | USTECm: PS's PF > 1 | D | - |  | - | **cannot be tested here (USTECm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 is not examinable (warm-up) on cw (3.5))** (information) |  |
| Nasdaq (USTECm) | USTECm: PS's PF the highest of the six | D | - |  | - | **cannot be tested here (USTECm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 is not examinable (warm-up) on cw (3.5))** (information) |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **information (no verdict)**; Nasdaq (USTECm): **cannot be tested here** (information).

### Claim 40. Longs made nearly all of its profit; shorts only broke even; its worst run was 20 losses in a row (XRP)

Rows: V(PS). Test: R(longs) >= 0.75 x total R: B ("nearly all"); shorts about break-even (|R(shorts)| <= 0.25 x R(longs)): Z; the longest streak is reported (XRP cannot be tested). Markets: G, B. Not testable here: XRP (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R(longs) >= 0.75 x total R | B | R(longs) 19.17 of total R 24.82 |  | - | **holds** |  |
| Gold (XAUUSDm) | shorts about break-even | Z | R(shorts) 5.66, R(longs) 19.17 |  | - | **does not hold** |  |
| Gold (XAUUSDm) | the longest losing streak (reported) | info | 11 losses in a row (-10.53R, 340 days) |  | - | **information** (information) |  |
| BTC (BTCUSDm) | R(longs) >= 0.75 x total R | B | R(longs) -0.25 of total R -4.56 |  | - | **cannot be tested here (denominator not above 0: total R is not above 0)** |  |
| BTC (BTCUSDm) | shorts about break-even | Z | R(shorts) -4.30, R(longs) -0.25 |  | - | **cannot be tested here (R(longs) is not above 0)** |  |
| BTC (BTCUSDm) | the longest losing streak (reported) | info | 26 losses in a row (-24.82R, 442 days) |  | - | **information** (information) |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **cannot be tested here**.

### Claim 41. The EMA200 lifts PF from 1.42 to 1.59, with 10 of 11 markets profitable

Rows: K(PS), V(PS). Test: PF(K) > PF(V): D; PF(K): F (1.59). Markets: G, B. Not testable here: 10 of 11 markets (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(K) > PF(V) | D | 1.885 against 1.667 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K) | F | 1.885 | 1.590 (boundary 1) | [0.612, 4.078] | **holds** |  |
| BTC (BTCUSDm) | PF(K) > PF(V) | D | 0.978 against 0.954 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K) | F | 0.978 | 1.590 (boundary 1) | [0.364, 1.853] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R > 0 (reported) | D | total R 25.41 |  | - | **holds** (information) |  |
| BTC (BTCUSDm) | R > 0 (reported) | D | total R -1.48 |  | - | **does not hold** (information) |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 42. Gold, October 2026: a long on a Friday, stopped on the Monday. ETH, February 2025: one short, +5.1R

Rows: V(PS). Test: the gold episode: E (8.3); ETH cannot be tested here. Markets: G. Not testable here: ETH (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the October 2026 Friday long (8.3) | E | - |  | - | **does not hold** | 0 long(s) decided on a Friday of October 2026 |

The claim: Gold (XAUUSDm): **does not hold**.

### Claim 43. 1,369 trades (less than half of ST's), 26% winners, PF 1.49, almost 8R a year from about two trades a month, 5.9R at x2

Rows: V(PMAX), V(ST). Test: trades per market-year: F (21.3); trades / ST's < 0.5: B, and F (0.45); win rate: F (26%); PF: F (1.49); R per year: F (7.8); trades per month: F (2.0); R per year at x2.0: F (5.9). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per market-year | F | 20.06 a market-year (117 trades) | 21.30 a market-year | [16.59 a market-year, 24.05 a market-year] | **holds** |  |
| Gold (XAUUSDm) | trades / ST's trades | F | 0.494 (117 / 237 trades) | 0.450 (boundary 1) | [0.392, 0.619] | **holds** |  |
| Gold (XAUUSDm) | win rate | F | 27.4% | 26.0% | [19.7%, 35.9%] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 1.700 | 1.490 (boundary 1) | [0.815, 2.859] | **holds** |  |
| Gold (XAUUSDm) | R per year | F | 9.96R a year | 7.80R a year (boundary 0) | [-2.78R a year, 24.62R a year] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | trades per month | F | 1.67 a month (117 trades) | 2.00 a month | [1.38 a month, 2.00 a month] | **holds** |  |
| Gold (XAUUSDm) | R per year at x2.0 | F | 4.60R a year | 5.90R a year (boundary 0) | [-4.80R a year, 15.88R a year] | **holds** | fixed-trade x2 9.58R a year; x2_same PMAX 0.983 |
| Gold (XAUUSDm) | trades / ST's trades < 0.5 | B | 117 / 237 = 0.494 |  | - | **holds** |  |
| BTC (BTCUSDm) | trades per market-year | F | 24.18 a market-year (141 trades) | 21.30 a market-year | [20.35 a market-year, 28.51 a market-year] | **holds** |  |
| BTC (BTCUSDm) | trades / ST's trades | F | 0.481 (141 / 293 trades) | 0.450 (boundary 1) | [0.391, 0.590] | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 27.0% | 26.0% | [19.9%, 34.8%] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 1.647 | 1.490 (boundary 1) | [0.865, 2.776] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 11.07R a year | 7.80R a year (boundary 0) | [-2.37R a year, 27.76R a year] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | trades per month | F | 2.01 a month (141 trades) | 2.00 a month | [1.70 a month, 2.38 a month] | **holds** |  |
| BTC (BTCUSDm) | R per year at x2.0 | F | 9.91R a year | 5.90R a year (boundary 0) | [-3.43R a year, 26.61R a year] | **consistent (within noise)** | fixed-trade x2 10.11R a year; x2_same PMAX 0.965 |
| BTC (BTCUSDm) | trades / ST's trades < 0.5 | B | 141 / 293 = 0.481 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds or is consistent (within noise)**.

### Claim 44. All five coins and gold made money; Bitcoin 1.8

Rows: V(PMAX). Test: BTC PF: F (1.8); gold PF > 1: D. Markets: G, B. Not testable here: the other coins: Solana's 2.65, Ethereum's 2.1, and "all five coins" (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | gold PF > 1 | D | 1.700 |  | - | **holds** |  |
| BTC (BTCUSDm) | BTC PF | F | 1.647 | 1.800 (boundary 1) | [0.865, 2.776] | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 45. The shorts lost; the older half 1.81 against 1.2; 2025 was a losing year

Rows: V(PMAX). Test: R(shorts) < 0: D; PF(cw-a): F (1.81); PF(cw-b): F (1.2); PF(cw-a) > PF(cw-b): D; R of 2025 < 0: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R(shorts) < 0 | D | R(shorts) -14.83 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(cw-a) | F | 1.746 | 1.810 (boundary 1) | [0.881, 3.138] | **holds** |  |
| Gold (XAUUSDm) | PF(cw-b) | F | 1.680 | 1.200 (boundary 1) | [0.350, 3.654] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | PF(cw-a) > PF(cw-b) | D | 1.746 against 1.680 |  | - | **holds** |  |
| Gold (XAUUSDm) | R of 2025 < 0 | D | R of 2025 21.53 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R(shorts) < 0 | D | R(shorts) 0.94 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PF(cw-a) | F | 1.439 | 1.810 (boundary 1) | [0.654, 2.683] | **holds** |  |
| BTC (BTCUSDm) | PF(cw-b) | F | 1.905 | 1.200 (boundary 1) | [0.599, 4.043] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | PF(cw-a) > PF(cw-b) | D | 1.439 against 1.905 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R of 2025 < 0 | D | R of 2025 -15.10 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 46. Trade only the buys; a sell label means close and wait

Rows: VLO(PMAX), V(PMAX). Test: R per year(LO) > R per year(LS): D; PF(LO) > PF(LS): D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R per year(LO) > R per year(LS) | D | 12.51R a year against 9.96R a year |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(LO) > PF(LS) | D | 2.951 against 1.700 |  | - | **holds** |  |
| BTC (BTCUSDm) | R per year(LO) > R per year(LS) | D | 10.90R a year against 11.07R a year |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PF(LO) > PF(LS) | D | 2.275 against 1.647 |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds in part**.

### Claim 47. When the signal agrees with the daily EMA50, PF 1.63, and the newer half improves the most, to 1.53

Rows: K7, VLO(PMAX). Test: PF(K7): F (1.63); PF(K7, cw-b): F (1.53); PF(K7, cw-b) - PF(VLO, cw-b) > PF(K7, cw-a) - PF(VLO, cw-a): D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(K7) | F | 3.342 | 1.630 (boundary 1) | [0.958, 7.541] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | PF(K7, cw-b) | F | 4.415 | 1.530 (boundary 1) | [0.758, 11.844] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | the newer half improves the most | D | cw-b 4.415 - 3.498 against cw-a 1.953 - 2.429 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K7) | F | 2.600 | 1.630 (boundary 1) | [0.643, 6.162] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | PF(K7, cw-b) | F | 2.562 | 1.530 (boundary 1) | [0.146, 8.498] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | the newer half improves the most | D | cw-b 2.562 - 2.905 against cw-a 2.637 - 1.761 |  | - | **does not hold** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds in part**.

### Claim 48. One wild candle cannot flip it: it flips less than ST

Rows: the PMAX and ST ports, 4H, cw. Test: events per year: PMAX's < ST's: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PMAX flips less than ST: its events per year are fewer than ST's | D | - |  | - | **holds** | PMAX 117 events (20.06 a year), ST 237 (40.64 a year), on 9312 4H bars over 5.832 years |
| BTC (BTCUSDm) | PMAX flips less than ST: its events per year are fewer than ST's | D | - |  | - | **holds** | PMAX 141 events (24.18 a year), ST 293 (50.24 a year), on 12743 4H bars over 5.832 years |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 49. USDJPY, September 2021: one buy, +8.2R (ST -2R). Solana, September 2026: a buy stopped a day later

Rows: V(PMAX) on USDJPYm. Test: the USDJPY episode: E (8.3), information. Solana cannot be tested here. Markets: info. Not testable here: Solana (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| USDJPY (USDJPYm) | the USDJPY September 2021 long (8.3) | E | - |  | - | **holds** (information) | information (8.2: a claim market); 1 long(s) decided from 2021-09-01 to 2021-10-08; the closest: decided 2021-09-24 04:00:00+00:00, fill 110.428, out 113.599 after 35.0 days, R 8.31, the next trade a short out at gap stop; parts held: fill, hold, exit, r, next |

The claim: USDJPY (USDJPYm): **holds** (information).

### Claim 50. 965 trades (less than a third of ST's), PF 1.58, 7R a year from about one trade a month, 5.3R at x2

Rows: V(SMB), V(ST). Test: trades per market-year: F (15.0); trades / ST's < 1/3: B, and F (0.32); PF: F (1.58); R per year: F (7); trades per month: F (1.0); R per year at x2.0: F (5.3). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per market-year | F | 11.32 a market-year (66 trades) | 15.00 a market-year | [8.75 a market-year, 14.40 a market-year] | **holds** |  |
| Gold (XAUUSDm) | trades / ST's trades | F | 0.278 (66 / 237 trades) | 0.320 (boundary 1) | [0.209, 0.367] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 2.756 | 1.580 (boundary 1) | [0.722, 6.245] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per year | F | 15.37R a year | 7.00R a year (boundary 0) | [-2.64R a year, 42.52R a year] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | trades per month | F | 0.94 a month (66 trades) | 1.00 a month | [0.73 a month, 1.20 a month] | **holds** |  |
| Gold (XAUUSDm) | R per year at x2.0 | F | 14.86R a year | 5.30R a year (boundary 0) | [-2.84R a year, 41.42R a year] | **consistent (within noise)** | fixed-trade x2 15.11R a year; x2_same SMB 0.985 |
| Gold (XAUUSDm) | trades / ST's trades < 1/3 | B | 66 / 237 = 0.278 |  | - | **holds** |  |
| BTC (BTCUSDm) | trades per market-year | F | 18.86 a market-year (110 trades) | 15.00 a market-year | [15.50 a market-year, 22.73 a market-year] | **does not hold** |  |
| BTC (BTCUSDm) | trades / ST's trades | F | 0.375 (110 / 293 trades) | 0.320 (boundary 1) | [0.299, 0.469] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 1.816 | 1.580 (boundary 1) | [0.813, 3.252] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 12.29R a year | 7.00R a year (boundary 0) | [-3.01R a year, 31.28R a year] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | trades per month | F | 1.57 a month (110 trades) | 1.00 a month | [1.29 a month, 1.89 a month] | **does not hold** |  |
| BTC (BTCUSDm) | R per year at x2.0 | F | 11.57R a year | 5.30R a year (boundary 0) | [-4.16R a year, 30.91R a year] | **consistent (within noise)** | fixed-trade x2 11.54R a year; x2_same SMB 0.955 |
| BTC (BTCUSDm) | trades / ST's trades < 1/3 | B | 110 / 293 = 0.375 |  | - | **does not hold** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds in part**.

### Claim 51. 20% winners, but the mean winner is more than six times the mean loser

Rows: V(SMB). Test: win rate: F (20%); mean winner / |mean loser| > 6: B. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | win rate | F | 22.7% | 20.0% | [13.6%, 33.3%] | **holds** |  |
| Gold (XAUUSDm) | mean winner / \|mean loser\| > 6 | B | 9.378R / 1.001R |  | - | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 20.9% | 20.0% | [13.6%, 29.1%] | **holds** |  |
| BTC (BTCUSDm) | mean winner / \|mean loser\| > 6 | B | 6.937R / 1.010R |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 52. Solana 3.3, gold 2.8, XRP and BNB above 2; the worst of the six on GBPUSD and both indexes

Rows: V(SMB), V(six). Test: gold PF: F (2.8); on GBPUSDm and on USTECm SMB's PF is the lowest of the six: D, information. Markets: G; info. Not testable here: Solana, XRP, BNB (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | gold PF | F | 2.756 | 2.800 (boundary 1) | [0.722, 6.245] | **holds** |  |
| GBPUSD (GBPUSDm) | GBPUSDm: SMB's PF the lowest of the six | D | PPST 0.844, RMI 1.016, PS 0.871, PMAX 1.065, SMB 0.581, VST 1.309 |  | - | **holds** (information) |  |
| Nasdaq (USTECm) | USTECm: SMB's PF the lowest of the six | D | - |  | - | **cannot be tested here (USTECm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 is not examinable (warm-up) on cw (3.5))** (information) |  |

The claim: Gold (XAUUSDm): **holds**; GBPUSD (GBPUSDm): **holds** (information); Nasdaq (USTECm): **cannot be tested here** (information).

### Claim 53. Its longest losing streak was 26 trades, on BNB, across a whole year

Rows: V(SMB). Test: the longest streak and its span are reported, with no verdict (BNB cannot be tested). Markets: G, B (information). Not testable here: BNB (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the longest losing streak and its span (reported) | info | 10 losses in a row (-9.29R) from 2021-06-14 12:00:00+00:00 to 2022-02-04 10:30:00+00:00, 0.64 years |  | - | **information** (information) |  |
| BTC (BTCUSDm) | the longest losing streak and its span (reported) | info | 12 losses in a row (-11.68R) from 2022-06-26 12:00:00+00:00 to 2023-01-08 16:00:00+00:00, 0.54 years |  | - | **information** (information) |  |

The claim: Gold (XAUUSDm): **information (no verdict)**; BTC (BTCUSDm): **information (no verdict)**.

### Claim 54. ADX above 20 lifts PF from 1.58 to 1.65

Rows: K(SMB), V(SMB). Test: PF(K) > PF(V): D; PF(K): F (1.65). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(K) > PF(V) | D | 3.146 against 2.756 |  | - | **holds** |  |
| Gold (XAUUSDm) | PF(K) | F | 3.146 | 1.650 (boundary 1) | [0.612, 7.914] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | PF(K) > PF(V) | D | 1.269 against 1.816 |  | - | **does not hold** |  |
| BTC (BTCUSDm) | PF(K) | F | 1.269 | 1.650 (boundary 1) | [0.548, 2.272] | **holds** |  |

The claim: Gold (XAUUSDm): **holds or is consistent (within noise)**; BTC (BTCUSDm): **holds in part**.

### Claim 55. Inside a range it prints nothing where ST flips; its signals come about four days late

Rows: V(SMB); the ST and SMB ports, 4H, cw. Test: (a) a whipsaw stretch is a run of 20 consecutive 4H bars that holds 3 or more ST events; overlapping runs are merged into one stretch. SMB prints no event in more than half of the stretches: M. (b) The median number of 4H bars from the broken swing's bar to the event bar >= 25: C, settled by the code; the median is reported. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | (a) SMB prints no event in more than half of ST's whipsaw stretches | M | - |  | - | **holds** | 3 of 5 stretches without an SMB event; 237 ST and 102 SMB events on 9312 bars |
| Gold (XAUUSDm) | (b) its signals come late: the median delay from the broken swing's bar to the event bar is at least 25 bars | C | - |  | - | **holds** | median 46 bars over 102 events (min 26, max 176) |
| BTC (BTCUSDm) | (a) SMB prints no event in more than half of ST's whipsaw stretches | M | - |  | - | **holds** | 2 of 3 stretches without an SMB event; 293 ST and 155 SMB events on 12743 bars |
| BTC (BTCUSDm) | (b) its signals come late: the median delay from the broken swing's bar to the event bar is at least 25 bars | C | - |  | - | **holds** | median 50 bars over 155 events (min 26, max 190) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 56. "Take every signal": you cannot know which one will be the big one

Rows: V(SMB). Test: (a) the five best trades carry more than half of total R: B; (b) in 1,000 random-skip draws (each event kept with probability 0.5, seeded with numpy.random.default_rng([20261128, crc32(row id), draw]); executed by the harness), more than 5% of the draws end with total R <= 0: B. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | (a) the five best trades carry more than half of total R | B | - |  | - | **holds** | 66 trades; total R 89.63, the five best 110.97 |
| Gold (XAUUSDm) | (b) in 1000 random-skip draws more than 5% end with total R <= 0 | B | - |  | - | **holds** | 69 of 1000 draws at or below 0 R; median total R 50.70 (the row itself 89.63) |
| BTC (BTCUSDm) | (a) the five best trades carry more than half of total R | B | - |  | - | **holds** | 110 trades; total R 71.67, the five best 98.39 |
| BTC (BTCUSDm) | (b) in 1000 random-skip draws more than 5% end with total R <= 0 | B | - |  | - | **holds** | 87 of 1000 draws at or below 0 R; median total R 36.44 (the row itself 71.67) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 57. BTC 4H, June 2022: one short at $27,550, covered 26 days later at $22,130, +4.5R; the long after it was stopped

Rows: V(SMB). Test: E (8.3). Markets: B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| BTC (BTCUSDm) | the June 2022 short (8.3) | E | - |  | - | **does not hold** | 1 short(s) decided in June 2022; the closest: decided 2022-06-12 04:00:00+00:00, fill 27518.73, out 21703.20 after 14.3 days, R 4.91, the next trade a long out at stop; parts held: fill, exit, r, next |

The claim: BTC (BTCUSDm): **does not hold**.

### Claim 58. On BTC 4H the line flipped 246 times, and only 49 flips printed a triangle

Rows: the VST port, BTC 4H, cw, Binance volume (Exness tick volume as information). Test: flips: F (246); triangles: F (49); triangles / flips: F (0.20). Markets: B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| BTC (BTCUSDm) | flips | F | 245 | 246 | [215.3, 277.7] | **holds** | graded (8.1); a count: the exact Poisson 95% interval |
| BTC (BTCUSDm) | triangles | F | 50 | 49 | [37.11, 65.92] | **holds** | graded (8.1); a count: the exact Poisson 95% interval |
| BTC (BTCUSDm) | triangles per flip | F | 0.2041 | 0.2 | [0.1554, 0.26] | **holds** | graded (8.1); a share of the flips: the exact binomial 95% interval (Clopper-Pearson) |
| BTC (BTCUSDm) | flips | F | 245 | 246 | [215.3, 277.7] | **holds** (information) | information (8.2: Exness tick volume); a count: the exact Poisson 95% interval |
| BTC (BTCUSDm) | triangles | F | 52 | 49 | [38.84, 68.19] | **holds** (information) | information (8.2: Exness tick volume); a count: the exact Poisson 95% interval |
| BTC (BTCUSDm) | triangles per flip | F | 0.2122 | 0.2 | [0.1628, 0.2688] | **holds** (information) | information (8.2: Exness tick volume); a share of the flips: the exact binomial 95% interval (Clopper-Pearson) |

The claim: BTC (BTCUSDm): **holds**.

### Claim 59. 339 trades (about five a year per market), 19% winners, a mean winner of almost 12R, PF 2.56, about 7R a year, 9 of 11 markets

Rows: V(VST). Test: trades per market-year: F (5.3); win rate: F (19%); mean winner: F (11.9); PF: F (2.56); R per year: F (7.27). Markets: G, B. Not testable here: 9 of 11 markets (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | trades per market-year | F | 4.80 a market-year (28 trades) | 5.30 a market-year | [3.19 a market-year, 6.94 a market-year] | **holds** |  |
| Gold (XAUUSDm) | win rate | F | 14.3% | 19.0% | [3.6%, 28.6%] | **holds** |  |
| Gold (XAUUSDm) | mean winner | F | 14.783R | 11.900R (boundary 0) | [2.356R, 33.766R] | **holds** |  |
| Gold (XAUUSDm) | PF | F | 2.417 | 2.560 (boundary 1) | [0.086, 6.722] | **holds** |  |
| Gold (XAUUSDm) | R per year | F | 5.95R a year | 7.27R a year (boundary 0) | [-4.30R a year, 20.79R a year] | **holds** |  |
| Gold (XAUUSDm) | R > 0 (reported) | D | total R 34.67 |  | - | **holds** (information) |  |
| BTC (BTCUSDm) | trades per market-year | F | 6.17 a market-year (36 trades) | 5.30 a market-year | [4.32 a market-year, 8.55 a market-year] | **holds** |  |
| BTC (BTCUSDm) | win rate | F | 16.7% | 19.0% | [5.6%, 30.6%] | **holds** |  |
| BTC (BTCUSDm) | mean winner | F | 11.205R | 11.900R (boundary 0) | [4.277R, 22.214R] | **holds** |  |
| BTC (BTCUSDm) | PF | F | 2.190 | 2.560 (boundary 1) | [0.393, 5.548] | **holds** |  |
| BTC (BTCUSDm) | R per year | F | 6.26R a year | 7.27R a year (boundary 0) | [-3.65R a year, 21.46R a year] | **holds** |  |
| BTC (BTCUSDm) | R > 0 (reported) | D | total R 36.53 |  | - | **holds** (information) |  |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 60. Its sells made money too

Rows: V(VST). Test: R(shorts) > 0: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | R(shorts) > 0 | D | R(shorts) -5.70 (16 shorts) |  | - | **does not hold** |  |
| BTC (BTCUSDm) | R(shorts) > 0 | D | R(shorts) 13.52 (14 shorts) |  | - | **holds** |  |

The claim: Gold (XAUUSDm): **does not hold**; BTC (BTCUSDm): **holds**.

### Claim 61. One trade is 42% of all it made; without it, VST is 7.5x ST per trade

Rows: V(VST), V(ST). Test: the best trade's share of total R: F (0.42), testable where total R > 0; R per trade without the best trade / ST's R per trade: F (7.5), testable where ST's R per trade > 0; R per trade without the best trade > ST's R per trade: D. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the best trade's share of total R | F | 97.4% | 42.0% | [26.3%, 534.4%] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade without the best trade / ST's R per trade | F | 0.302 | 7.500 (boundary 1) | [-29.211, 73.080] | **consistent (within noise)** |  |
| Gold (XAUUSDm) | R per trade without the best trade > ST's R per trade | D | 0.033R against 0.111R |  | - | **does not hold** |  |
| BTC (BTCUSDm) | the best trade's share of total R | F | 90.3% | 42.0% | [24.0%, 733.8%] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per trade without the best trade / ST's R per trade | F | 0.599 | 7.500 (boundary 1) | [-13.047, 31.938] | **consistent (within noise)** |  |
| BTC (BTCUSDm) | R per trade without the best trade > ST's R per trade | D | 0.101R against 0.169R |  | - | **does not hold** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part**.

### Claim 62. On gold it lost 20 times in a row over three years, and 2024 was flat

Rows: V(VST). Test: gold: the longest streak: F (20); its span in years: F (3); R of 2024: Z (flat). The same figures on BTC are information. Markets: G (BTC: information).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | the longest losing streak | F | 20 trades | 20 trades | [6 trades, 24 trades] | **holds** |  |
| Gold (XAUUSDm) | the streak's span in years | F | 3.18 years (2021-04-15 16:00:00+00:00 to 2024-06-20 14:58:00+00:00) | 3.00 years | - | **holds** |  |
| Gold (XAUUSDm) | R of 2024 flat | Z | R of 2024 -3.03 against \|R\| at most 1.49 (0.25 x 5.95R a year x 1.0021 years) |  | - | **does not hold** |  |
| BTC (BTCUSDm) | the longest losing streak | F | 10 trades | 20 trades | [6 trades, 25 trades] | **consistent (within noise)** (information) |  |
| BTC (BTCUSDm) | the streak's span in years | F | 0.87 years (2024-06-17 16:00:00+00:00 to 2025-05-01 10:20:00+00:00) | 3.00 years | - | **does not hold** (information) |  |
| BTC (BTCUSDm) | R of 2024 flat | Z | R of 2024 24.86 against \|R\| at most 1.57 (0.25 x 6.26R a year x 1.0021 years) |  | - | **does not hold** (information) |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds in part** (information).

### Claim 63. The EMA200 lifts PF from 2.56 to 2.79

Rows: K(VST), V(VST). Test: PF(K) > PF(V): D; PF(K): F (2.79). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(K) > PF(V) | D | 2.417 against 2.417 |  | - | **does not hold** |  |
| Gold (XAUUSDm) | PF(K) | F | 2.417 | 2.790 (boundary 1) | [0.086, 6.266] | **holds** |  |
| BTC (BTCUSDm) | PF(K) > PF(V) | D | 2.344 against 2.190 |  | - | **holds** |  |
| BTC (BTCUSDm) | PF(K) | F | 2.344 | 2.790 (boundary 1) | [0.405, 5.842] | **holds** |  |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **holds**.

### Claim 64. The one for forex: USDJPY 3.3, EURUSD almost 3; 2.27 across forex

Rows: V(VST) on USDJPYm, EURUSDm, GBPUSDm. Test: USDJPYm PF: F (3.3); EURUSDm PF: F (3.0); the three pairs pooled: F (2.27). Markets: info.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| USDJPY (USDJPYm) | USDJPYm PF | F | 3.757 | 3.300 (boundary 1) | [0.474, 10.389] | **holds** (information) |  |
| EURUSD (EURUSDm) | EURUSDm PF | F | 3.176 | 3.000 (boundary 1) | [0.627, 8.834] | **holds** (information) |  |
| EURUSDm+GBPUSDm+USDJPYm | the three pairs pooled | F | 2.631 | 2.270 (boundary 1) | [0.967, 5.199] | **holds** (information) |  |

The claim: EURUSD (EURUSDm): **holds** (information); USDJPY (USDJPYm): **holds** (information); EURUSDm+GBPUSDm+USDJPYm: **holds** (information).

### Claim 65. BNB, May to October 2025: one buy held 176 days, +49R

Rows: -. Test: cannot be tested here (no BNB (8.5)). Markets: -. Not testable here: no BNB (8.5).

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| - | the claim | - | - |  | - | **cannot be tested here (no BNB (8.5))** (information) |  |

### Claim 66. Pair one script with one filter from another family; a second trend line adds nothing ("they'll just agree")

Rows: 4H, LS and LO. The two-trend-line rows are the AG rows and the base set's 4H STH rows, each paired with its signal script's F0 row and with its E200, ADX20 and D50 rows of the same side. Test: (a) "adds nothing": a two-trend-line row's PF is at most its F0 row's PF, for more than half of the two-trend-line rows; (b) "another family is better": over every pair of a two-trend-line row with one of the same script's E200, ADX20 and D50 rows, the other-family row has the higher PF in more than half of the pairs. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | (a) adds nothing | M | - |  | - | **does not hold** | graded (8.1); 6 of 24 two-trend-line rows hold |
| Gold (XAUUSDm) | (b) another family is better | M | - |  | - | **holds** | graded (8.1); 45 of 72 pairs hold |
| BTC (BTCUSDm) | (a) adds nothing | M | - |  | - | **does not hold** | graded (8.1); 9 of 24 two-trend-line rows hold |
| BTC (BTCUSDm) | (b) another family is better | M | - |  | - | **does not hold** | graded (8.1); 36 of 72 pairs hold |

The claim: Gold (XAUUSDm): **holds in part**; BTC (BTCUSDm): **does not hold**.

### Claim 67. Exit on the opposite signal, "not before": no target beats a target

Rows: 4H, F0, LS and LO. X0 against XT2 and XT3 for ST and the six, and against SNP-M (PS) and SMB-X1 (SMB). Test: X0's R14 per year > the other row's in more than half of the pairs. R14 (4.4), because SNP-M's and SMB-X1's own R is measured on their plan stops. Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | X0's R14 per year beats the other exit's in more than half of the pairs | M | 27 of 32 |  | - | **holds** | ST LS X0 against ST XT2 no; ST LS X0 against ST XT3 no; ST LO X0 against ST XT2 yes; ST LO X0 against ST XT3 no; PPST LS X0 against PP XT2 yes; PPST LS X0 against PP XT3 yes; PPST LO X0 against PP XT2 yes; PPST LO X0 against PP XT3 yes; RMI LS X0 against RMI XT2 yes; RMI LS X0 against RMI XT3 yes; RMI LO X0 against RMI XT2 yes; RMI LO X0 against RMI XT3 yes; PS LS X0 against SNP XT2 yes; PS LS X0 against SNP XT3 yes; PS LO X0 against SNP XT2 yes; PS LO X0 against SNP XT3 yes; PMAX LS X0 against PMAX XT2 yes; PMAX LS X0 against PMAX XT3 yes; PMAX LO X0 against PMAX XT2 yes; PMAX LO X0 against PMAX XT3 yes; SMB LS X0 against SMB XT2 yes; SMB LS X0 against SMB XT3 yes; SMB LO X0 against SMB XT2 yes; SMB LO X0 against SMB XT3 yes; VST LS X0 against VS-T XT2 yes; VST LS X0 against VS-T XT3 yes; VST LO X0 against VS-T XT2 yes; VST LO X0 against VS-T XT3 yes; PS LS X0 against SNP-M XP no; PS LO X0 against SNP-M XP no; SMB LS X0 against SMB-X1 XP yes; SMB LO X0 against SMB-X1 XP yes (holds at 17 of 32: more than half of 32) |
| BTC (BTCUSDm) | X0's R14 per year beats the other exit's in more than half of the pairs | M | 29 of 32 |  | - | **holds** | ST LS X0 against ST XT2 yes; ST LS X0 against ST XT3 yes; ST LO X0 against ST XT2 yes; ST LO X0 against ST XT3 yes; PPST LS X0 against PP XT2 yes; PPST LS X0 against PP XT3 yes; PPST LO X0 against PP XT2 yes; PPST LO X0 against PP XT3 yes; RMI LS X0 against RMI XT2 yes; RMI LS X0 against RMI XT3 yes; RMI LO X0 against RMI XT2 yes; RMI LO X0 against RMI XT3 yes; PS LS X0 against SNP XT2 no; PS LS X0 against SNP XT3 yes; PS LO X0 against SNP XT2 no; PS LO X0 against SNP XT3 yes; PMAX LS X0 against PMAX XT2 yes; PMAX LS X0 against PMAX XT3 yes; PMAX LO X0 against PMAX XT2 yes; PMAX LO X0 against PMAX XT3 yes; SMB LS X0 against SMB XT2 yes; SMB LS X0 against SMB XT3 yes; SMB LO X0 against SMB XT2 yes; SMB LO X0 against SMB XT3 yes; VST LS X0 against VS-T XT2 yes; VST LS X0 against VS-T XT3 yes; VST LO X0 against VS-T XT2 yes; VST LO X0 against VS-T XT3 yes; PS LS X0 against SNP-M XP yes; PS LO X0 against SNP-M XP no; SMB LS X0 against SMB-X1 XP yes; SMB LO X0 against SMB-X1 XP yes (holds at 17 of 32: more than half of 32) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

### Claim 68. Trade it on 4H; below 4H is worse

Rows: V(six), V1H(six). Test: PF(4H) > PF(1H) for at least 4 of the six (M). Markets: G, B.

| Market | Part | Class | Ours | The video's | 95% interval | Word | Note |
|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | PF(4H) > PF(1H) for at least 4 of the six | M | 6 of 6 |  | - | **holds** | PPST yes; RMI yes; PS yes; PMAX yes; SMB yes; VST yes (holds at 4 of 6: most: 4 of 6) |
| BTC (BTCUSDm) | PF(4H) > PF(1H) for at least 4 of the six | M | 5 of 6 |  | - | **holds** | PPST yes; RMI yes; PS no; PMAX yes; SMB yes; VST yes (holds at 4 of 6: most: 4 of 6) |

The claim: Gold (XAUUSDm): **holds**; BTC (BTCUSDm): **holds**.

## The claim rows per market (6.11, 7.11; in R)

Every claim row on every claim window, per market (7.11: "The claims get R-based tables per market"): V(s) and K(s) of ST and the six (PMAX's K is K7, LO with D50), and on gold and BTC V1H(s) and VLO(s), all S2 rows, so their R is their R14 (4.4); on `cw`, `cw-a` and `cw-b`, and after both freezes on `e1` (gold, BTC, EURUSDm, GBPUSDm and USDJPYm; USTECm has no `e1`). Gold's and BTC's rows are those the claims grade; the claim markets' are information (6.11). R per year is total R over the window's years (4.6); at x2.0 it is the x2.0 run's, with the fixed-trade x2 figure (4.3; the video rows of gold and BTC on `cw` and `e1`) and `x2_same` beside it. Flagged and Across a hole count the row's x1.0 trades that hold a flagged bar or span a hole of more than an hour (3.7). A row DATA.md marks not examinable on a window is not read there (3.5). `claims_tables.csv` holds every line.

### Gold (XAUUSDm)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 237 | 34.2% | 1.191 | 0.111 | 4.51 | 3.99 (fixed 3.77; x2_same 0.970) | 0 | 37 |
| V(ST) | cw-a | 132 | 32.6% | 0.991 | -0.006 | -0.25 | -1.05 (x2_same 0.970) | 0 | 20 |
| V(ST) | cw-b | 104 | 35.6% | 1.478 | 0.253 | 9.27 | 9.06 (x2_same 0.971) | 0 | 17 |
| K(ST) | cw | 127 | 32.3% | 1.376 | 0.219 | 4.76 | 4.45 (x2_same 0.969) | 0 | 19 |
| K(ST) | cw-a | 71 | 28.2% | 0.899 | -0.066 | -1.56 | -2.06 (x2_same 0.958) | 0 | 11 |
| K(ST) | cw-b | 56 | 37.5% | 2.184 | 0.578 | 11.43 | 11.31 (x2_same 0.982) | 0 | 8 |
| V1H(ST) | cw | 853 | 26.8% | 0.885 | -0.077 | -11.28 | -15.34 (x2_same 0.957) | 0 | 36 |
| V1H(ST) | cw-a | 447 | 28.2% | 0.936 | -0.042 | -6.25 | -12.00 (x2_same 0.944) | 0 | 15 |
| V1H(ST) | cw-b | 406 | 25.6% | 0.835 | -0.112 | -16.04 | -18.31 (x2_same 0.970) | 0 | 21 |
| VLO(ST) | cw | 118 | 31.4% | 1.389 | 0.231 | 4.68 | 4.43 (x2_same 0.975) | 0 | 22 |
| VLO(ST) | cw-a | 66 | 30.3% | 1.038 | 0.025 | 0.55 | 0.18 (x2_same 0.970) | 0 | 12 |
| VLO(ST) | cw-b | 52 | 32.7% | 1.949 | 0.492 | 9.02 | 8.90 (x2_same 0.981) | 0 | 10 |
| V(PPST) | cw | 147 | 31.3% | 1.539 | 0.336 | 8.47 | 6.96 (fixed 8.01; x2_same 0.952) | 0 | 30 |
| V(PPST) | cw-a | 76 | 35.5% | 1.456 | 0.273 | 6.93 | 4.12 (x2_same 0.934) | 0 | 14 |
| V(PPST) | cw-b | 71 | 26.8% | 1.651 | 0.423 | 10.61 | 10.47 (x2_same 0.972) | 0 | 16 |
| K(PPST) | cw | 89 | 32.6% | 1.877 | 0.547 | 8.35 | 6.98 (x2_same 0.955) | 0 | 18 |
| K(PPST) | cw-a | 45 | 35.6% | 1.550 | 0.338 | 5.08 | 2.50 (x2_same 0.933) | 0 | 7 |
| K(PPST) | cw-b | 44 | 29.5% | 2.253 | 0.793 | 12.31 | 12.22 (x2_same 0.977) | 0 | 11 |
| V1H(PPST) | cw | 557 | 26.4% | 0.949 | -0.037 | -3.53 | -6.80 (x2_same 0.952) | 0 | 30 |
| V1H(PPST) | cw-a | 291 | 28.2% | 0.997 | -0.002 | -0.21 | -3.49 (x2_same 0.935) | 0 | 15 |
| V1H(PPST) | cw-b | 266 | 24.8% | 0.905 | -0.070 | -6.56 | -9.81 (x2_same 0.970) | 0 | 15 |
| VLO(PPST) | cw | 73 | 34.2% | 2.298 | 0.799 | 10.00 | 9.85 (x2_same 0.973) | 0 | 17 |
| VLO(PPST) | cw-a | 38 | 34.2% | 1.758 | 0.477 | 6.05 | 5.83 (x2_same 0.974) | 0 | 7 |
| VLO(PPST) | cw-b | 35 | 34.3% | 2.982 | 1.188 | 14.68 | 14.60 (x2_same 0.971) | 0 | 10 |
| V(RMI) | cw | 133 | 31.6% | 1.352 | 0.226 | 5.15 | 4.84 (fixed 4.71; x2_same 0.992) | 0 | 23 |
| V(RMI) | cw-a | 70 | 30.0% | 1.019 | 0.012 | 0.28 | -0.18 (x2_same 0.986) | 0 | 11 |
| V(RMI) | cw-b | 63 | 33.3% | 1.718 | 0.463 | 10.29 | 10.16 (x2_same 1.000) | 0 | 12 |
| K(RMI) | cw | 91 | 28.6% | 0.848 | -0.103 | -1.61 | -1.82 (x2_same 1.000) | 0 | 15 |
| K(RMI) | cw-a | 49 | 26.5% | 0.690 | -0.211 | -3.45 | -3.79 (x2_same 1.000) | 0 | 7 |
| K(RMI) | cw-b | 42 | 31.0% | 1.034 | 0.023 | 0.34 | 0.25 (x2_same 1.000) | 0 | 8 |
| V1H(RMI) | cw | 471 | 23.1% | 1.125 | 0.090 | 7.27 | 5.12 (x2_same 0.953) | 0 | 30 |
| V1H(RMI) | cw-a | 239 | 23.8% | 1.154 | 0.111 | 8.85 | 5.57 (x2_same 0.929) | 0 | 12 |
| V1H(RMI) | cw-b | 232 | 22.8% | 1.103 | 0.074 | 6.05 | 5.15 (x2_same 0.983) | 0 | 18 |
| VLO(RMI) | cw | 66 | 33.3% | 1.989 | 0.627 | 7.10 | 6.94 (x2_same 1.000) | 0 | 13 |
| VLO(RMI) | cw-a | 35 | 28.6% | 1.090 | 0.061 | 0.71 | 0.46 (x2_same 1.000) | 0 | 6 |
| VLO(RMI) | cw-b | 31 | 38.7% | 3.155 | 1.267 | 13.87 | 13.80 (x2_same 1.000) | 0 | 7 |
| V(PS) | cw | 53 | 26.4% | 1.667 | 0.468 | 4.26 | 4.10 (fixed 4.06; x2_same 0.962) | 0 | 14 |
| V(PS) | cw-a | 31 | 22.6% | 1.076 | 0.055 | 0.56 | 0.30 (x2_same 0.968) | 0 | 7 |
| V(PS) | cw-b | 22 | 31.8% | 2.533 | 1.052 | 8.16 | 8.12 (x2_same 0.955) | 0 | 7 |
| K(PS) | cw | 42 | 28.6% | 1.885 | 0.605 | 4.36 | 4.22 (x2_same 0.952) | 0 | 11 |
| K(PS) | cw-a | 25 | 20.0% | 1.160 | 0.119 | 0.99 | 0.76 (x2_same 0.960) | 0 | 6 |
| K(PS) | cw-b | 17 | 41.2% | 3.229 | 1.320 | 7.92 | 7.89 (x2_same 0.941) | 0 | 5 |
| V1H(PS) | cw | 753 | 23.5% | 1.043 | 0.029 | 3.78 | -2.10 (x2_same 0.967) | 0 | 44 |
| V1H(PS) | cw-a | 405 | 24.2% | 1.072 | 0.049 | 6.57 | -0.88 (x2_same 0.958) | 0 | 18 |
| V1H(PS) | cw-b | 350 | 22.9% | 0.995 | -0.004 | -0.44 | -4.68 (x2_same 0.977) | 0 | 26 |
| VLO(PS) | cw | 30 | 20.0% | 1.819 | 0.639 | 3.29 | 3.20 (x2_same 0.967) | 0 | 6 |
| VLO(PS) | cw-a | 18 | 11.1% | 0.932 | -0.058 | -0.35 | -0.50 (x2_same 1.000) | 0 | 3 |
| VLO(PS) | cw-b | 12 | 33.3% | 3.512 | 1.685 | 7.13 | 7.11 (x2_same 0.917) | 0 | 3 |
| V(PMAX) | cw | 117 | 27.4% | 1.700 | 0.497 | 9.96 | 4.60 (fixed 9.58; x2_same 0.983) | 0 | 24 |
| V(PMAX) | cw-a | 60 | 33.3% | 1.746 | 0.483 | 9.68 | 9.29 (x2_same 0.983) | 0 | 10 |
| V(PMAX) | cw-b | 57 | 21.1% | 1.680 | 0.527 | 10.59 | -0.03 (x2_same 0.982) | 0 | 14 |
| K(PMAX) | cw | 38 | 31.6% | 3.342 | 1.608 | 10.48 | 5.29 (x2_same 0.974) | 0 | 9 |
| K(PMAX) | cw-a | 15 | 26.7% | 1.953 | 0.698 | 3.49 | 3.38 (x2_same 1.000) | 0 | 2 |
| K(PMAX) | cw-b | 23 | 34.8% | 4.415 | 2.241 | 18.19 | 7.63 (x2_same 0.957) | 0 | 7 |
| V1H(PMAX) | cw | 399 | 26.3% | 1.256 | 0.184 | 12.58 | 9.29 (x2_same 0.942) | 0 | 22 |
| V1H(PMAX) | cw-a | 215 | 23.7% | 1.130 | 0.096 | 6.92 | 2.27 (x2_same 0.930) | 0 | 12 |
| V1H(PMAX) | cw-b | 184 | 29.9% | 1.426 | 0.294 | 19.07 | 17.22 (x2_same 0.962) | 0 | 10 |
| VLO(PMAX) | cw | 58 | 34.5% | 2.951 | 1.257 | 12.51 | 7.26 (x2_same 0.983) | 0 | 13 |
| VLO(PMAX) | cw-a | 30 | 36.7% | 2.429 | 0.871 | 8.72 | 8.50 (x2_same 1.000) | 0 | 5 |
| VLO(PMAX) | cw-b | 28 | 32.1% | 3.498 | 1.704 | 16.84 | 6.28 (x2_same 0.964) | 0 | 8 |
| V(SMB) | cw | 66 | 22.7% | 2.756 | 1.358 | 15.37 | 14.86 (fixed 15.11; x2_same 0.985) | 0 | 14 |
| V(SMB) | cw-a | 36 | 22.2% | 1.012 | 0.009 | 0.11 | -0.82 (x2_same 0.972) | 0 | 9 |
| V(SMB) | cw-b | 30 | 26.7% | 5.070 | 3.031 | 32.09 | 32.02 (x2_same 1.000) | 0 | 5 |
| K(SMB) | cw | 52 | 21.2% | 3.146 | 1.647 | 14.68 | 14.21 (x2_same 0.981) | 0 | 9 |
| K(SMB) | cw-a | 29 | 24.1% | 1.026 | 0.019 | 0.18 | -0.69 (x2_same 0.966) | 0 | 6 |
| K(SMB) | cw-b | 23 | 21.7% | 5.789 | 3.769 | 30.59 | 30.54 (x2_same 1.000) | 0 | 3 |
| V1H(SMB) | cw | 269 | 21.6% | 1.115 | 0.092 | 4.23 | 3.12 (x2_same 0.967) | 0 | 28 |
| V1H(SMB) | cw-a | 140 | 24.3% | 1.097 | 0.075 | 3.52 | 1.83 (x2_same 0.943) | 0 | 13 |
| V1H(SMB) | cw-b | 129 | 19.4% | 1.155 | 0.126 | 5.72 | 5.22 (x2_same 0.992) | 0 | 15 |
| VLO(SMB) | cw | 31 | 29.0% | 5.722 | 3.299 | 17.54 | 17.10 (x2_same 0.968) | 0 | 9 |
| VLO(SMB) | cw-a | 19 | 26.3% | 1.448 | 0.316 | 2.00 | 1.17 (x2_same 0.947) | 0 | 5 |
| VLO(SMB) | cw-b | 12 | 41.7% | 14.489 | 8.156 | 34.54 | 34.51 (x2_same 1.000) | 0 | 4 |
| V(VST) | cw | 28 | 14.3% | 2.417 | 1.238 | 5.95 | 5.86 (fixed 5.80; x2_same 0.964) | 0 | 7 |
| V(VST) | cw-a | 19 | 5.3% | 0.128 | -0.846 | -5.36 | -5.51 (x2_same 0.947) | 0 | 3 |
| V(VST) | cw-b | 9 | 33.3% | 9.397 | 5.637 | 17.90 | 17.88 (x2_same 1.000) | 0 | 4 |
| K(VST) | cw | 28 | 14.3% | 2.417 | 1.238 | 5.95 | 5.86 (x2_same 0.964) | 0 | 7 |
| K(VST) | cw-a | 19 | 5.3% | 0.128 | -0.846 | -5.36 | -5.51 (x2_same 0.947) | 0 | 3 |
| K(VST) | cw-b | 9 | 33.3% | 9.397 | 5.637 | 17.90 | 17.88 (x2_same 1.000) | 0 | 4 |
| V1H(VST) | cw | 97 | 11.3% | 1.018 | 0.016 | 0.27 | -0.21 (x2_same 0.969) | 0 | 7 |
| V1H(VST) | cw-a | 49 | 12.2% | 0.458 | -0.496 | -8.11 | -8.80 (x2_same 0.939) | 0 | 2 |
| V1H(VST) | cw-b | 48 | 10.4% | 1.600 | 0.547 | 9.27 | 9.03 (x2_same 1.000) | 0 | 5 |
| VLO(VST) | cw | 12 | 16.7% | 4.954 | 3.364 | 6.92 | 6.88 (x2_same 0.917) | 0 | 3 |
| VLO(VST) | cw-a | 9 | 0.0% | 0.000 | -1.022 | -3.07 | -3.13 (x2_same 0.889) | 0 | 1 |
| VLO(VST) | cw-b | 3 | 66.7% | 49.999 | 16.521 | 17.49 | 17.48 (x2_same 1.000) | 0 | 2 |
| V(ST) | e1 | 93 | 28.0% | 1.006 | 0.004 | 0.16 | -1.03 (fixed -1.60; x2_same 0.968) | 0 | 13 |
| K(ST) | e1 | 55 | 27.3% | 1.382 | 0.250 | 6.43 | 5.64 (x2_same 0.964) | 0 | 7 |
| V1H(ST) | e1 | 275 | 29.5% | 1.300 | 0.202 | 25.96 | 9.50 (x2_same 0.887) | 0 | 17 |
| VLO(ST) | e1 | 47 | 34.0% | 1.739 | 0.421 | 9.27 | 8.65 (x2_same 0.957) | 0 | 6 |
| V(PPST) | e1 | 63 | 19.0% | 0.641 | -0.287 | -8.47 | -9.42 (fixed -9.90; x2_same 0.937) | 0 | 12 |
| K(PPST) | e1 | 43 | 23.3% | 0.887 | -0.087 | -1.74 | -2.36 (x2_same 0.953) | 0 | 10 |
| V1H(PPST) | e1 | 187 | 27.8% | 1.237 | 0.165 | 14.44 | 1.08 (x2_same 0.888) | 0 | 12 |
| VLO(PPST) | e1 | 32 | 25.0% | 1.236 | 0.179 | 2.68 | 2.24 (x2_same 0.969) | 0 | 8 |
| V(RMI) | e1 | 41 | 22.0% | 0.758 | -0.188 | -3.60 | -4.12 (fixed -4.48; x2_same 0.976) | 0 | 11 |
| K(RMI) | e1 | 30 | 23.3% | 1.007 | 0.006 | 0.08 | -0.28 (x2_same 0.967) | 0 | 9 |
| V1H(RMI) | e1 | 151 | 26.5% | 1.679 | 0.481 | 33.98 | 27.90 (x2_same 0.894) | 0 | 10 |
| VLO(RMI) | e1 | 21 | 19.0% | 1.140 | 0.117 | 1.15 | 0.85 (x2_same 0.952) | 0 | 6 |
| V(PS) | e1 | 32 | 21.9% | 1.303 | 0.245 | 3.67 | 3.20 (fixed 2.92; x2_same 0.938) | 0 | 7 |
| K(PS) | e1 | 24 | 29.2% | 1.912 | 0.668 | 7.51 | 7.14 (x2_same 0.958) | 0 | 6 |
| V1H(PS) | e1 | 260 | 21.9% | 1.261 | 0.178 | 21.73 | 11.35 (x2_same 0.900) | 0 | 18 |
| VLO(PS) | e1 | 18 | 22.2% | 2.049 | 0.846 | 7.13 | 6.83 (x2_same 0.889) | 0 | 4 |
| V(PMAX) | e1 | 41 | 17.1% | 0.603 | -0.333 | -6.39 | -6.96 (fixed -7.39; x2_same 0.927) | 0 | 10 |
| K(PMAX) | e1 | 16 | 18.8% | 1.216 | 0.182 | 1.36 | 1.11 (x2_same 0.875) | 0 | 5 |
| V1H(PMAX) | e1 | 147 | 22.4% | 1.310 | 0.237 | 16.30 | 8.70 (x2_same 0.884) | 0 | 12 |
| VLO(PMAX) | e1 | 21 | 14.3% | 0.910 | -0.077 | -0.76 | -1.08 (x2_same 0.905) | 0 | 6 |
| V(SMB) | e1 | 20 | 25.0% | 3.485 | 1.887 | 17.67 | 17.34 (fixed 17.21; x2_same 0.950) | 0 | 8 |
| K(SMB) | e1 | 16 | 31.2% | 4.800 | 2.619 | 19.62 | 19.37 (x2_same 0.938) | 0 | 8 |
| V1H(SMB) | e1 | 102 | 16.7% | 1.267 | 0.226 | 10.77 | 3.31 (x2_same 0.833) | 0 | 8 |
| VLO(SMB) | e1 | 10 | 50.0% | 10.135 | 4.770 | 22.34 | 22.14 (x2_same 1.000) | 0 | 5 |
| V(VST) | e1 | 8 | 25.0% | 4.038 | 2.341 | 8.77 | 8.65 (fixed 8.58; x2_same 0.875) | 0 | 3 |
| K(VST) | e1 | 7 | 28.6% | 4.844 | 2.821 | 9.25 | 9.15 (x2_same 0.857) | 0 | 3 |
| V1H(VST) | e1 | 33 | 9.1% | 1.338 | 0.324 | 5.01 | 4.16 (x2_same 0.909) | 0 | 3 |
| VLO(VST) | e1 | 4 | 50.0% | 12.129 | 5.709 | 10.69 | 10.63 (x2_same 1.000) | 0 | 2 |

### BTC (BTCUSDm)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 293 | 30.0% | 1.272 | 0.169 | 8.49 | 6.92 (fixed 6.61; x2_same 0.959) | 0 | 15 |
| V(ST) | cw-a | 145 | 25.5% | 1.200 | 0.134 | 6.46 | 3.98 (x2_same 0.938) | 0 | 4 |
| V(ST) | cw-b | 148 | 34.5% | 1.353 | 0.204 | 10.63 | 10.02 (x2_same 0.980) | 0 | 11 |
| K(ST) | cw | 157 | 32.5% | 1.447 | 0.265 | 7.13 | 6.11 (x2_same 0.962) | 0 | 9 |
| K(ST) | cw-a | 77 | 26.0% | 1.236 | 0.156 | 4.01 | 2.33 (x2_same 0.935) | 0 | 2 |
| K(ST) | cw-b | 80 | 38.8% | 1.703 | 0.370 | 10.44 | 10.11 (x2_same 0.988) | 0 | 7 |
| V1H(ST) | cw | 1143 | 28.1% | 1.067 | 0.046 | 9.03 | -11.32 (x2_same 0.908) | 0 | 22 |
| V1H(ST) | cw-a | 560 | 27.0% | 1.064 | 0.046 | 8.52 | -21.23 (x2_same 0.863) | 0 | 7 |
| V1H(ST) | cw-b | 583 | 29.2% | 1.070 | 0.047 | 9.57 | -0.83 (x2_same 0.952) | 0 | 15 |
| VLO(ST) | cw | 146 | 28.8% | 1.486 | 0.301 | 7.54 | 6.58 (x2_same 0.966) | 0 | 7 |
| VLO(ST) | cw-a | 72 | 23.6% | 1.372 | 0.251 | 6.02 | 4.45 (x2_same 0.944) | 0 | 0 |
| VLO(ST) | cw-b | 74 | 33.8% | 1.618 | 0.350 | 9.14 | 8.83 (x2_same 0.986) | 0 | 7 |
| V(PPST) | cw | 197 | 28.4% | 1.392 | 0.265 | 8.95 | 8.03 (fixed 7.66; x2_same 0.964) | 0 | 15 |
| V(PPST) | cw-a | 97 | 25.8% | 1.238 | 0.164 | 5.32 | 3.95 (x2_same 0.938) | 0 | 6 |
| V(PPST) | cw-b | 100 | 31.0% | 1.549 | 0.362 | 12.78 | 12.35 (x2_same 0.990) | 0 | 9 |
| K(PPST) | cw | 112 | 33.0% | 1.465 | 0.295 | 5.67 | 5.11 (x2_same 0.982) | 0 | 10 |
| K(PPST) | cw-a | 55 | 32.7% | 1.676 | 0.429 | 7.87 | 7.01 (x2_same 0.964) | 0 | 4 |
| K(PPST) | cw-b | 57 | 33.3% | 1.261 | 0.166 | 3.35 | 3.09 (x2_same 1.000) | 0 | 6 |
| V1H(PPST) | cw | 789 | 21.7% | 0.854 | -0.110 | -14.91 | -30.56 (x2_same 0.909) | 0 | 14 |
| V1H(PPST) | cw-a | 390 | 22.3% | 0.925 | -0.057 | -7.41 | -33.50 (x2_same 0.872) | 0 | 4 |
| V1H(PPST) | cw-b | 399 | 21.1% | 0.784 | -0.162 | -22.85 | -27.46 (x2_same 0.945) | 0 | 10 |
| VLO(PPST) | cw | 98 | 27.6% | 1.836 | 0.566 | 9.50 | 9.09 (x2_same 0.969) | 0 | 6 |
| VLO(PPST) | cw-a | 48 | 22.9% | 1.489 | 0.339 | 5.43 | 4.84 (x2_same 0.958) | 0 | 1 |
| VLO(PPST) | cw-b | 50 | 32.0% | 2.186 | 0.783 | 13.82 | 13.59 (x2_same 0.980) | 0 | 5 |
| V(RMI) | cw | 204 | 27.0% | 1.594 | 0.394 | 13.78 | 6.80 (fixed 12.48; x2_same 0.946) | 0 | 14 |
| V(RMI) | cw-a | 97 | 25.8% | 1.738 | 0.511 | 16.52 | 3.38 (x2_same 0.907) | 0 | 1 |
| V(RMI) | cw-b | 107 | 28.0% | 1.452 | 0.288 | 10.87 | 10.42 (x2_same 0.981) | 0 | 13 |
| K(RMI) | cw | 140 | 28.6% | 1.561 | 0.357 | 8.56 | 1.88 (x2_same 0.936) | 0 | 12 |
| K(RMI) | cw-a | 66 | 24.2% | 1.493 | 0.347 | 7.64 | -5.08 (x2_same 0.879) | 0 | 0 |
| K(RMI) | cw-b | 74 | 32.4% | 1.637 | 0.366 | 9.55 | 9.24 (x2_same 0.986) | 0 | 12 |
| V1H(RMI) | cw | 723 | 24.6% | 1.210 | 0.153 | 18.93 | -0.98 (x2_same 0.881) | 0 | 16 |
| V1H(RMI) | cw-a | 343 | 23.3% | 1.205 | 0.154 | 17.57 | -13.25 (x2_same 0.831) | 0 | 5 |
| V1H(RMI) | cw-b | 380 | 25.8% | 1.214 | 0.152 | 20.36 | 12.01 (x2_same 0.926) | 0 | 11 |
| VLO(RMI) | cw | 102 | 23.5% | 2.181 | 0.839 | 14.67 | 8.09 (x2_same 0.912) | 0 | 8 |
| VLO(RMI) | cw-a | 48 | 20.8% | 2.476 | 1.098 | 17.58 | 4.99 (x2_same 0.854) | 0 | 0 |
| VLO(RMI) | cw-b | 54 | 25.9% | 1.894 | 0.609 | 11.61 | 11.36 (x2_same 0.963) | 0 | 8 |
| V(PS) | cw | 126 | 17.5% | 0.954 | -0.036 | -0.78 | -1.73 (fixed -1.71; x2_same 0.929) | 0 | 9 |
| V(PS) | cw-a | 66 | 13.6% | 0.784 | -0.174 | -3.82 | -5.43 (x2_same 0.894) | 0 | 3 |
| V(PS) | cw-b | 60 | 21.7% | 1.150 | 0.115 | 2.44 | 2.18 (x2_same 0.967) | 0 | 6 |
| K(PS) | cw | 88 | 19.3% | 0.978 | -0.017 | -0.25 | -0.85 (x2_same 0.955) | 0 | 7 |
| K(PS) | cw-a | 45 | 17.8% | 1.203 | 0.152 | 2.29 | 1.32 (x2_same 0.956) | 0 | 2 |
| K(PS) | cw-b | 43 | 20.9% | 0.749 | -0.194 | -2.94 | -3.14 (x2_same 0.953) | 0 | 5 |
| V1H(PS) | cw | 1031 | 23.8% | 1.279 | 0.193 | 34.08 | 19.87 (x2_same 0.917) | 0 | 18 |
| V1H(PS) | cw-a | 544 | 22.8% | 1.295 | 0.212 | 38.42 | 17.92 (x2_same 0.884) | 0 | 5 |
| V1H(PS) | cw-b | 487 | 24.8% | 1.261 | 0.172 | 29.53 | 21.97 (x2_same 0.953) | 0 | 13 |
| VLO(PS) | cw | 73 | 15.1% | 0.996 | -0.003 | -0.04 | -0.58 (x2_same 0.932) | 0 | 2 |
| VLO(PS) | cw-a | 39 | 10.3% | 0.680 | -0.276 | -3.58 | -4.47 (x2_same 0.923) | 0 | 1 |
| VLO(PS) | cw-b | 34 | 20.6% | 1.405 | 0.309 | 3.70 | 3.54 (x2_same 0.941) | 0 | 1 |
| V(PMAX) | cw | 141 | 27.0% | 1.647 | 0.458 | 11.07 | 9.91 (fixed 10.11; x2_same 0.965) | 0 | 11 |
| V(PMAX) | cw-a | 73 | 26.0% | 1.439 | 0.311 | 7.58 | 5.97 (x2_same 0.959) | 0 | 4 |
| V(PMAX) | cw-b | 68 | 27.9% | 1.905 | 0.627 | 15.06 | 14.37 (x2_same 0.971) | 0 | 7 |
| K(PMAX) | cw | 41 | 29.3% | 2.600 | 1.131 | 7.95 | 7.75 (x2_same 1.000) | 0 | 1 |
| K(PMAX) | cw-a | 21 | 33.3% | 2.637 | 1.142 | 8.00 | 7.72 (x2_same 1.000) | 0 | 0 |
| K(PMAX) | cw-b | 20 | 25.0% | 2.562 | 1.118 | 7.89 | 7.77 (x2_same 1.000) | 0 | 1 |
| V1H(PMAX) | cw | 557 | 20.5% | 1.020 | 0.016 | 1.52 | -9.60 (x2_same 0.887) | 0 | 14 |
| V1H(PMAX) | cw-a | 285 | 19.6% | 0.970 | -0.024 | -2.31 | -20.26 (x2_same 0.839) | 0 | 6 |
| V1H(PMAX) | cw-b | 272 | 21.7% | 1.084 | 0.064 | 6.11 | 1.67 (x2_same 0.938) | 0 | 8 |
| VLO(PMAX) | cw | 70 | 28.6% | 2.275 | 0.908 | 10.90 | 10.57 (x2_same 1.000) | 0 | 5 |
| VLO(PMAX) | cw-a | 36 | 25.0% | 1.761 | 0.580 | 6.97 | 6.48 (x2_same 1.000) | 0 | 1 |
| VLO(PMAX) | cw-b | 34 | 32.4% | 2.905 | 1.256 | 15.07 | 14.89 (x2_same 1.000) | 0 | 4 |
| V(SMB) | cw | 110 | 20.9% | 1.816 | 0.652 | 12.29 | 11.57 (fixed 11.54; x2_same 0.955) | 0 | 11 |
| V(SMB) | cw-a | 52 | 23.1% | 2.427 | 1.118 | 19.40 | 18.70 (x2_same 0.942) | 0 | 4 |
| V(SMB) | cw-b | 60 | 18.3% | 1.266 | 0.218 | 4.62 | 3.85 (x2_same 0.967) | 0 | 7 |
| K(SMB) | cw | 88 | 19.3% | 1.269 | 0.221 | 3.34 | 2.69 (x2_same 0.943) | 0 | 9 |
| K(SMB) | cw-a | 44 | 25.0% | 1.756 | 0.587 | 8.62 | 8.03 (x2_same 0.932) | 0 | 4 |
| K(SMB) | cw-b | 44 | 13.6% | 0.876 | -0.108 | -1.67 | -2.38 (x2_same 0.955) | 0 | 5 |
| V1H(SMB) | cw | 417 | 15.8% | 1.208 | 0.180 | 12.90 | 7.64 (x2_same 0.892) | 0 | 16 |
| V1H(SMB) | cw-a | 219 | 15.1% | 1.176 | 0.158 | 11.57 | 5.78 (x2_same 0.840) | 0 | 6 |
| V1H(SMB) | cw-b | 198 | 16.7% | 1.246 | 0.205 | 14.31 | 9.60 (x2_same 0.949) | 0 | 10 |
| VLO(SMB) | cw | 55 | 27.3% | 3.081 | 1.554 | 14.66 | 14.43 (x2_same 0.982) | 0 | 4 |
| VLO(SMB) | cw-a | 27 | 25.9% | 3.472 | 1.911 | 17.21 | 16.87 (x2_same 0.963) | 0 | 1 |
| VLO(SMB) | cw-b | 30 | 26.7% | 2.503 | 1.116 | 11.81 | 11.67 (x2_same 1.000) | 0 | 3 |
| V(VST) | cw | 36 | 16.7% | 2.190 | 1.015 | 6.26 | 6.14 (fixed 6.04; x2_same 0.972) | 0 | 8 |
| V(VST) | cw-a | 13 | 23.1% | 2.187 | 0.956 | 4.15 | 3.98 (x2_same 0.923) | 0 | 2 |
| V(VST) | cw-b | 24 | 12.5% | 0.762 | -0.211 | -1.79 | -1.89 (x2_same 1.000) | 0 | 5 |
| K(VST) | cw | 34 | 17.6% | 2.344 | 1.134 | 6.61 | 6.48 (x2_same 0.971) | 0 | 8 |
| K(VST) | cw-a | 13 | 23.1% | 2.187 | 0.956 | 4.15 | 3.98 (x2_same 0.923) | 0 | 2 |
| K(VST) | cw-b | 22 | 13.6% | 0.841 | -0.139 | -1.08 | -1.18 (x2_same 1.000) | 0 | 5 |
| V1H(VST) | cw | 123 | 14.6% | 1.104 | 0.094 | 1.98 | 0.41 (x2_same 0.919) | 0 | 7 |
| V1H(VST) | cw-a | 63 | 11.1% | 0.438 | -0.533 | -11.21 | -13.64 (x2_same 0.873) | 0 | 2 |
| V1H(VST) | cw-b | 60 | 18.3% | 1.891 | 0.752 | 15.92 | 15.27 (x2_same 0.967) | 0 | 5 |
| VLO(VST) | cw | 22 | 13.6% | 2.182 | 1.046 | 3.95 | 3.86 (x2_same 1.000) | 0 | 3 |
| VLO(VST) | cw-a | 9 | 22.2% | 1.497 | 0.405 | 1.22 | 1.10 (x2_same 1.000) | 0 | 1 |
| VLO(VST) | cw-b | 14 | 7.1% | 0.255 | -0.700 | -3.46 | -3.52 (x2_same 1.000) | 0 | 1 |
| V(ST) | e1 | 101 | 29.7% | 2.171 | 0.736 | 34.82 | 26.26 (fixed 29.13; x2_same 0.822) | 1 | 1 |
| K(ST) | e1 | 53 | 30.2% | 3.221 | 1.431 | 35.52 | 31.80 (x2_same 0.868) | 1 | 1 |
| V1H(ST) | e1 | 350 | 23.4% | 0.913 | -0.075 | -12.29 | -73.16 (x2_same 0.671) | 1 | 2 |
| VLO(ST) | e1 | 51 | 39.2% | 3.484 | 1.502 | 35.88 | 30.30 (x2_same 0.843) | 0 | 1 |
| V(PPST) | e1 | 69 | 29.0% | 3.055 | 1.431 | 46.25 | 40.40 (fixed 42.06; x2_same 0.855) | 1 | 1 |
| K(PPST) | e1 | 41 | 34.1% | 4.899 | 2.624 | 50.37 | 48.53 (x2_same 0.854) | 1 | 1 |
| V1H(PPST) | e1 | 232 | 28.0% | 1.647 | 0.533 | 57.93 | -15.83 (x2_same 0.634) | 0 | 2 |
| VLO(PPST) | e1 | 35 | 40.0% | 6.520 | 3.178 | 52.08 | 47.81 (x2_same 0.857) | 0 | 1 |
| V(RMI) | e1 | 58 | 24.1% | 2.923 | 1.417 | 38.48 | 35.86 (fixed 35.09; x2_same 0.862) | 1 | 1 |
| K(RMI) | e1 | 47 | 25.5% | 3.480 | 1.738 | 38.24 | 36.07 (x2_same 0.830) | 1 | 1 |
| V1H(RMI) | e1 | 240 | 25.8% | 1.783 | 0.625 | 70.29 | -10.42 (x2_same 0.654) | 0 | 2 |
| VLO(RMI) | e1 | 29 | 27.6% | 4.626 | 2.565 | 34.83 | 33.68 (x2_same 0.931) | 0 | 1 |
| V(PS) | e1 | 29 | 24.1% | 8.334 | 5.495 | 74.62 | 72.04 (fixed 72.38; x2_same 0.724) | 1 | 0 |
| K(PS) | e1 | 20 | 30.0% | 11.588 | 7.953 | 74.49 | 72.25 (x2_same 0.750) | 1 | 0 |
| V1H(PS) | e1 | 355 | 22.3% | 1.231 | 0.200 | 33.25 | -70.81 (x2_same 0.668) | 1 | 1 |
| VLO(PS) | e1 | 13 | 38.5% | 23.698 | 12.600 | 76.70 | 76.15 (x2_same 0.846) | 0 | 0 |
| V(PMAX) | e1 | 53 | 22.6% | 2.760 | 1.351 | 33.52 | 30.10 (fixed 30.16; x2_same 0.792) | 1 | 1 |
| K(PMAX) | e1 | 16 | 37.5% | 9.027 | 5.448 | 40.82 | 40.21 (x2_same 0.938) | 0 | 1 |
| V1H(PMAX) | e1 | 177 | 27.1% | 1.862 | 0.714 | 59.16 | 18.82 (x2_same 0.644) | 1 | 2 |
| VLO(PMAX) | e1 | 27 | 33.3% | 5.865 | 3.181 | 40.22 | 39.28 (x2_same 0.889) | 0 | 1 |
| V(SMB) | e1 | 26 | 30.8% | 10.024 | 6.952 | 84.64 | 83.23 (fixed 82.52; x2_same 0.808) | 1 | 2 |
| K(SMB) | e1 | 21 | 38.1% | 13.968 | 8.877 | 87.29 | 86.31 (x2_same 0.810) | 1 | 2 |
| V1H(SMB) | e1 | 139 | 23.0% | 2.345 | 1.215 | 79.08 | 22.01 (x2_same 0.604) | 1 | 1 |
| VLO(SMB) | e1 | 13 | 38.5% | 19.136 | 12.412 | 75.56 | 74.96 (x2_same 0.846) | 0 | 2 |
| V(VST) | e1 | 12 | 25.0% | 10.086 | 7.448 | 41.85 | 41.29 (fixed 40.98; x2_same 0.667) | 1 | 1 |
| K(VST) | e1 | 9 | 22.2% | 11.876 | 9.313 | 39.25 | 38.79 (x2_same 0.778) | 1 | 0 |
| V1H(VST) | e1 | not examinable (data) |  |  |  |  |  |  |  |
| VLO(VST) | e1 | 4 | 50.0% | 42.868 | 22.203 | 41.59 | 41.41 (x2_same 0.500) | 0 | 1 |

### EURUSD (EURUSDm) (information)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 251 | 31.9% | 1.020 | 0.012 | 0.53 | -1.47 (x2_same 0.964) | 0 | 8 |
| V(ST) | cw-a | 140 | 30.0% | 0.895 | -0.068 | -3.16 | -4.19 (x2_same 0.957) | 0 | 3 |
| V(ST) | cw-b | 111 | 34.2% | 1.146 | 0.087 | 3.42 | 2.47 (x2_same 0.982) | 0 | 5 |
| K(ST) | cw | 134 | 33.6% | 1.003 | 0.002 | 0.05 | -0.50 (x2_same 0.970) | 0 | 3 |
| K(ST) | cw-a | 77 | 32.5% | 0.919 | -0.050 | -1.29 | -1.86 (x2_same 0.961) | 0 | 0 |
| K(ST) | cw-b | 57 | 35.1% | 1.123 | 0.073 | 1.46 | 0.94 (x2_same 0.982) | 0 | 3 |
| V(PPST) | cw | 153 | 26.8% | 0.856 | -0.101 | -2.65 | -3.57 (x2_same 0.948) | 0 | 5 |
| V(PPST) | cw-a | 78 | 29.5% | 0.999 | -0.001 | -0.02 | -0.72 (x2_same 0.949) | 0 | 2 |
| V(PPST) | cw-b | 75 | 24.0% | 0.738 | -0.190 | -5.03 | -6.18 (x2_same 0.947) | 0 | 3 |
| K(PPST) | cw | 88 | 30.7% | 1.091 | 0.061 | 0.92 | 0.44 (x2_same 0.943) | 0 | 2 |
| K(PPST) | cw-a | 43 | 34.9% | 1.194 | 0.125 | 1.79 | 1.49 (x2_same 0.953) | 0 | 1 |
| K(PPST) | cw-b | 45 | 26.7% | 1.036 | 0.025 | 0.40 | -0.25 (x2_same 0.933) | 0 | 1 |
| V(RMI) | cw | 136 | 26.5% | 1.168 | 0.118 | 2.75 | 1.77 (x2_same 0.926) | 0 | 6 |
| V(RMI) | cw-a | 76 | 31.6% | 1.236 | 0.150 | 3.81 | 3.13 (x2_same 0.921) | 0 | 3 |
| V(RMI) | cw-b | 60 | 20.0% | 1.103 | 0.081 | 1.71 | 0.42 (x2_same 0.933) | 0 | 3 |
| K(RMI) | cw | 92 | 25.0% | 1.128 | 0.090 | 1.43 | 0.83 (x2_same 0.935) | 0 | 6 |
| K(RMI) | cw-a | 48 | 29.2% | 1.163 | 0.103 | 1.64 | 1.13 (x2_same 0.896) | 0 | 3 |
| K(RMI) | cw-b | 44 | 20.5% | 1.105 | 0.083 | 1.28 | 0.59 (x2_same 0.977) | 0 | 3 |
| V(PS) | cw | 68 | 22.1% | 0.915 | -0.067 | -0.78 | -2.01 (x2_same 0.897) | 0 | 6 |
| V(PS) | cw-a | 35 | 20.0% | 0.963 | -0.029 | -0.34 | -0.85 (x2_same 0.886) | 0 | 1 |
| V(PS) | cw-b | 33 | 24.2% | 0.926 | -0.058 | -0.68 | -2.67 (x2_same 0.909) | 0 | 5 |
| K(PS) | cw | 47 | 25.5% | 1.200 | 0.149 | 1.20 | 0.77 (x2_same 0.894) | 0 | 4 |
| K(PS) | cw-a | 25 | 24.0% | 1.310 | 0.229 | 1.91 | 1.46 (x2_same 0.920) | 0 | 1 |
| K(PS) | cw-b | 22 | 27.3% | 1.174 | 0.131 | 1.02 | 0.60 (x2_same 0.864) | 0 | 3 |
| V(PMAX) | cw | 113 | 28.3% | 0.936 | -0.045 | -0.87 | -1.56 (x2_same 0.912) | 0 | 3 |
| V(PMAX) | cw-a | 58 | 34.5% | 1.419 | 0.262 | 5.07 | 4.60 (x2_same 0.931) | 0 | 2 |
| V(PMAX) | cw-b | 55 | 21.8% | 0.565 | -0.341 | -6.62 | -7.53 (x2_same 0.891) | 0 | 1 |
| K(PMAX) | cw | 29 | 27.6% | 0.842 | -0.117 | -0.58 | -0.68 (x2_same 0.931) | 0 | 0 |
| K(PMAX) | cw-a | 11 | 36.4% | 1.620 | 0.403 | 1.48 | 1.41 (x2_same 1.000) | 0 | 0 |
| K(PMAX) | cw-b | 18 | 22.2% | 0.559 | -0.350 | -2.23 | -2.36 (x2_same 0.889) | 0 | 0 |
| V(SMB) | cw | 79 | 21.5% | 0.816 | -0.142 | -1.92 | -2.36 (x2_same 0.937) | 0 | 5 |
| V(SMB) | cw-a | 41 | 24.4% | 0.737 | -0.193 | -2.63 | -3.20 (x2_same 0.927) | 0 | 2 |
| V(SMB) | cw-b | 38 | 18.4% | 0.893 | -0.087 | -1.17 | -1.47 (x2_same 0.947) | 0 | 3 |
| K(SMB) | cw | 57 | 10.5% | 0.427 | -0.517 | -5.05 | -5.68 (x2_same 0.877) | 0 | 3 |
| K(SMB) | cw-a | 28 | 10.7% | 0.316 | -0.571 | -5.33 | -6.04 (x2_same 0.857) | 0 | 2 |
| K(SMB) | cw-b | 29 | 10.3% | 0.519 | -0.465 | -4.76 | -5.30 (x2_same 0.897) | 0 | 1 |
| V(VST) | cw | 23 | 26.1% | 3.176 | 1.623 | 6.40 | 6.32 (x2_same 1.000) | 0 | 2 |
| V(VST) | cw-a | 12 | 33.3% | 4.980 | 2.695 | 10.79 | 10.70 (x2_same 1.000) | 0 | 1 |
| V(VST) | cw-b | 11 | 18.2% | 1.554 | 0.455 | 1.77 | 1.68 (x2_same 1.000) | 0 | 1 |
| K(VST) | cw | 18 | 33.3% | 4.513 | 2.357 | 7.27 | 7.20 (x2_same 1.000) | 0 | 2 |
| K(VST) | cw-a | 9 | 44.4% | 7.966 | 3.931 | 11.80 | 11.73 (x2_same 1.000) | 0 | 1 |
| K(VST) | cw-b | 9 | 22.2% | 2.006 | 0.782 | 2.48 | 2.41 (x2_same 1.000) | 0 | 1 |
| V(ST) | e1 | 94 | 33.0% | 1.001 | 0.001 | 0.04 | -3.78 (x2_same 0.936) | 0 | 3 |
| K(ST) | e1 | 46 | 32.6% | 1.326 | 0.190 | 4.08 | 3.39 (x2_same 0.978) | 0 | 2 |
| V(PPST) | e1 | 73 | 16.4% | 0.399 | -0.447 | -15.29 | -16.77 (x2_same 0.918) | 0 | 3 |
| K(PPST) | e1 | 45 | 24.4% | 0.711 | -0.187 | -3.94 | -5.12 (x2_same 0.933) | 0 | 2 |
| V(RMI) | e1 | 57 | 17.5% | 0.374 | -0.474 | -12.64 | -13.95 (x2_same 0.912) | 0 | 2 |
| K(RMI) | e1 | 43 | 16.3% | 0.409 | -0.452 | -9.10 | -9.69 (x2_same 0.907) | 0 | 2 |
| V(PS) | e1 | 35 | 28.6% | 0.739 | -0.153 | -2.51 | -4.97 (x2_same 0.971) | 0 | 2 |
| K(PS) | e1 | 20 | 40.0% | 1.495 | 0.210 | 1.96 | -0.34 (x2_same 0.950) | 0 | 2 |
| V(PMAX) | e1 | 55 | 14.5% | 0.403 | -0.491 | -12.64 | -14.34 (x2_same 0.909) | 0 | 2 |
| K(PMAX) | e1 | 15 | 6.7% | 0.368 | -0.559 | -3.92 | -4.13 (x2_same 0.800) | 0 | 1 |
| V(SMB) | e1 | 30 | 6.7% | 0.543 | -0.439 | -6.17 | -7.12 (x2_same 0.900) | 0 | 1 |
| K(SMB) | e1 | 25 | 8.0% | 0.660 | -0.323 | -3.78 | -4.68 (x2_same 0.880) | 0 | 1 |
| V(VST) | e1 | 16 | 6.2% | 0.289 | -0.661 | -4.96 | -5.15 (x2_same 0.938) | 0 | 1 |
| K(VST) | e1 | 14 | 7.1% | 0.334 | -0.611 | -4.00 | -4.19 (x2_same 0.929) | 0 | 1 |

### GBPUSD (GBPUSDm) (information)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 264 | 31.4% | 0.866 | -0.084 | -3.81 | -6.81 (x2_same 0.936) | 0 | 8 |
| V(ST) | cw-a | 133 | 32.3% | 0.883 | -0.073 | -3.22 | -4.69 (x2_same 0.947) | 0 | 3 |
| V(ST) | cw-b | 131 | 30.5% | 0.853 | -0.093 | -4.32 | -8.16 (x2_same 0.931) | 0 | 5 |
| K(ST) | cw | 144 | 34.0% | 1.082 | 0.050 | 1.24 | -0.84 (x2_same 0.917) | 0 | 4 |
| K(ST) | cw-a | 71 | 36.6% | 1.195 | 0.112 | 2.66 | 1.74 (x2_same 0.915) | 0 | 1 |
| K(ST) | cw-b | 73 | 31.5% | 0.984 | -0.010 | -0.26 | -3.56 (x2_same 0.918) | 0 | 3 |
| V(PPST) | cw | 156 | 27.6% | 0.844 | -0.105 | -2.80 | -6.68 (x2_same 0.904) | 0 | 7 |
| V(PPST) | cw-a | 76 | 28.9% | 0.905 | -0.062 | -1.58 | -4.34 (x2_same 0.895) | 0 | 3 |
| V(PPST) | cw-b | 80 | 27.5% | 0.811 | -0.129 | -3.63 | -8.70 (x2_same 0.912) | 0 | 4 |
| K(PPST) | cw | 97 | 28.9% | 0.997 | -0.002 | -0.03 | -0.98 (x2_same 0.928) | 0 | 4 |
| K(PPST) | cw-a | 49 | 30.6% | 1.241 | 0.158 | 2.58 | 1.04 (x2_same 0.918) | 0 | 2 |
| K(PPST) | cw-b | 48 | 29.2% | 0.796 | -0.138 | -2.34 | -2.66 (x2_same 0.938) | 0 | 2 |
| V(RMI) | cw | 126 | 24.6% | 1.016 | 0.011 | 0.24 | -2.59 (x2_same 0.897) | 0 | 6 |
| V(RMI) | cw-a | 66 | 22.7% | 0.758 | -0.173 | -3.82 | -5.97 (x2_same 0.879) | 0 | 2 |
| V(RMI) | cw-b | 60 | 26.7% | 1.307 | 0.214 | 4.53 | 1.00 (x2_same 0.917) | 0 | 4 |
| K(RMI) | cw | 86 | 23.3% | 0.936 | -0.045 | -0.67 | -2.84 (x2_same 0.872) | 0 | 5 |
| K(RMI) | cw-a | 45 | 17.8% | 0.512 | -0.356 | -5.35 | -7.17 (x2_same 0.844) | 0 | 2 |
| K(RMI) | cw-b | 41 | 29.3% | 1.438 | 0.296 | 4.28 | 1.74 (x2_same 0.902) | 0 | 3 |
| V(PS) | cw | 81 | 19.8% | 0.871 | -0.103 | -1.43 | -2.58 (x2_same 0.877) | 0 | 4 |
| V(PS) | cw-a | 39 | 25.6% | 1.391 | 0.292 | 3.80 | 2.58 (x2_same 0.846) | 0 | 2 |
| V(PS) | cw-b | 42 | 14.3% | 0.498 | -0.425 | -6.30 | -7.38 (x2_same 0.905) | 0 | 2 |
| K(PS) | cw | 66 | 21.2% | 0.774 | -0.178 | -2.01 | -2.86 (x2_same 0.864) | 0 | 4 |
| K(PS) | cw-a | 30 | 30.0% | 1.729 | 0.521 | 5.21 | 4.56 (x2_same 0.900) | 0 | 2 |
| K(PS) | cw-b | 36 | 13.9% | 0.164 | -0.708 | -8.99 | -10.04 (x2_same 0.833) | 0 | 2 |
| V(PMAX) | cw | 100 | 28.0% | 1.065 | 0.045 | 0.78 | -2.11 (x2_same 0.900) | 0 | 4 |
| V(PMAX) | cw-a | 52 | 25.0% | 0.981 | -0.014 | -0.24 | -1.27 (x2_same 0.904) | 0 | 2 |
| V(PMAX) | cw-b | 48 | 31.2% | 1.171 | 0.110 | 1.86 | -3.00 (x2_same 0.896) | 0 | 2 |
| K(PMAX) | cw | 29 | 24.1% | 0.646 | -0.251 | -1.25 | -2.28 (x2_same 0.931) | 0 | 0 |
| K(PMAX) | cw-a | 13 | 7.7% | 0.010 | -0.930 | -4.03 | -4.10 (x2_same 0.923) | 0 | 0 |
| K(PMAX) | cw-b | 16 | 37.5% | 1.580 | 0.301 | 1.70 | -0.35 (x2_same 0.938) | 0 | 0 |
| V(SMB) | cw | 80 | 18.8% | 0.581 | -0.345 | -4.73 | -6.30 (x2_same 0.850) | 0 | 6 |
| V(SMB) | cw-a | 37 | 21.6% | 0.913 | -0.067 | -0.83 | -2.14 (x2_same 0.811) | 0 | 2 |
| V(SMB) | cw-b | 43 | 16.3% | 0.327 | -0.583 | -8.85 | -10.71 (x2_same 0.884) | 0 | 4 |
| K(SMB) | cw | 53 | 15.1% | 0.381 | -0.537 | -4.88 | -6.25 (x2_same 0.811) | 0 | 2 |
| K(SMB) | cw-a | 24 | 16.7% | 0.483 | -0.439 | -3.51 | -4.46 (x2_same 0.750) | 0 | 1 |
| K(SMB) | cw-b | 29 | 13.8% | 0.301 | -0.619 | -6.33 | -8.14 (x2_same 0.862) | 0 | 1 |
| V(VST) | cw | 36 | 19.4% | 1.309 | 0.255 | 1.57 | 1.32 (x2_same 0.861) | 0 | 4 |
| V(VST) | cw-a | 20 | 15.0% | 1.284 | 0.247 | 1.65 | 1.53 (x2_same 0.850) | 0 | 2 |
| V(VST) | cw-b | 16 | 25.0% | 1.346 | 0.264 | 1.49 | 1.09 (x2_same 0.875) | 0 | 2 |
| K(VST) | cw | 36 | 19.4% | 1.309 | 0.255 | 1.57 | 1.32 (x2_same 0.861) | 0 | 4 |
| K(VST) | cw-a | 20 | 15.0% | 1.284 | 0.247 | 1.65 | 1.53 (x2_same 0.850) | 0 | 2 |
| K(VST) | cw-b | 16 | 25.0% | 1.346 | 0.264 | 1.49 | 1.09 (x2_same 0.875) | 0 | 2 |
| V(ST) | e1 | 97 | 25.8% | 0.835 | -0.111 | -5.06 | -6.15 (x2_same 0.959) | 0 | 2 |
| K(ST) | e1 | 55 | 21.8% | 0.785 | -0.154 | -3.97 | -4.59 (x2_same 0.964) | 0 | 1 |
| V(PPST) | e1 | 55 | 21.8% | 0.983 | -0.013 | -0.32 | -1.21 (x2_same 0.927) | 0 | 3 |
| K(PPST) | e1 | 34 | 20.6% | 1.187 | 0.149 | 2.37 | 1.84 (x2_same 0.912) | 0 | 1 |
| V(RMI) | e1 | 51 | 21.6% | 0.951 | -0.039 | -0.94 | -1.61 (x2_same 0.922) | 0 | 2 |
| K(RMI) | e1 | 38 | 21.1% | 0.885 | -0.092 | -1.63 | -2.16 (x2_same 0.921) | 0 | 2 |
| V(PS) | e1 | 28 | 25.0% | 0.756 | -0.178 | -2.33 | -2.59 (x2_same 0.893) | 0 | 0 |
| K(PS) | e1 | 22 | 31.8% | 1.082 | 0.053 | 0.55 | 0.35 (x2_same 0.955) | 0 | 0 |
| V(PMAX) | e1 | 53 | 17.0% | 0.689 | -0.250 | -6.21 | -7.34 (x2_same 0.943) | 0 | 2 |
| K(PMAX) | e1 | 19 | 21.1% | 1.071 | 0.053 | 0.48 | 0.29 (x2_same 1.000) | 0 | 1 |
| V(SMB) | e1 | 27 | 22.2% | 1.043 | 0.033 | 0.41 | 0.15 (x2_same 1.000) | 0 | 1 |
| K(SMB) | e1 | 21 | 19.0% | 0.971 | -0.022 | -0.22 | -0.42 (x2_same 1.000) | 0 | 1 |
| V(VST) | e1 | 8 | 12.5% | 0.238 | -0.683 | -2.56 | -2.68 (x2_same 0.875) | 0 | 0 |
| K(VST) | e1 | 8 | 12.5% | 0.238 | -0.683 | -2.56 | -2.68 (x2_same 0.875) | 0 | 0 |

### USDJPY (USDJPYm) (information)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 250 | 32.0% | 1.138 | 0.086 | 3.69 | 0.41 (x2_same 0.912) | 0 | 5 |
| V(ST) | cw-a | 142 | 29.6% | 0.995 | -0.003 | -0.15 | -2.62 (x2_same 0.930) | 0 | 3 |
| V(ST) | cw-b | 108 | 36.1% | 1.354 | 0.213 | 8.12 | 3.96 (x2_same 0.889) | 0 | 2 |
| K(ST) | cw | 132 | 38.6% | 1.591 | 0.315 | 7.13 | 5.30 (x2_same 0.932) | 0 | 3 |
| K(ST) | cw-a | 78 | 38.5% | 1.547 | 0.285 | 7.42 | 6.02 (x2_same 0.936) | 0 | 2 |
| K(ST) | cw-b | 54 | 40.7% | 1.689 | 0.377 | 7.19 | 4.89 (x2_same 0.926) | 0 | 1 |
| V(PPST) | cw | 163 | 25.2% | 1.168 | 0.122 | 3.41 | 2.27 (x2_same 0.933) | 0 | 4 |
| V(PPST) | cw-a | 84 | 22.6% | 1.257 | 0.192 | 5.38 | 4.43 (x2_same 0.940) | 0 | 2 |
| V(PPST) | cw-b | 79 | 29.1% | 1.104 | 0.072 | 2.01 | 0.63 (x2_same 0.924) | 0 | 2 |
| K(PPST) | cw | 93 | 26.9% | 1.327 | 0.231 | 3.69 | 3.26 (x2_same 0.935) | 0 | 1 |
| K(PPST) | cw-a | 50 | 24.0% | 1.682 | 0.498 | 8.30 | 7.77 (x2_same 0.960) | 0 | 1 |
| K(PPST) | cw-b | 43 | 32.6% | 0.949 | -0.034 | -0.51 | -0.88 (x2_same 0.907) | 0 | 0 |
| V(RMI) | cw | 137 | 28.5% | 1.216 | 0.151 | 3.55 | -0.51 (x2_same 0.905) | 0 | 6 |
| V(RMI) | cw-a | 68 | 26.5% | 1.306 | 0.223 | 5.06 | -1.21 (x2_same 0.868) | 0 | 3 |
| V(RMI) | cw-b | 69 | 30.4% | 1.120 | 0.080 | 1.96 | 0.22 (x2_same 0.942) | 0 | 3 |
| K(RMI) | cw | 97 | 30.9% | 1.583 | 0.389 | 6.48 | 2.93 (x2_same 0.876) | 0 | 6 |
| K(RMI) | cw-a | 50 | 24.0% | 1.405 | 0.303 | 5.05 | -1.06 (x2_same 0.820) | 0 | 3 |
| K(RMI) | cw-b | 47 | 38.3% | 1.825 | 0.481 | 7.98 | 7.14 (x2_same 0.936) | 0 | 3 |
| V(PS) | cw | 64 | 20.3% | 1.504 | 0.411 | 4.51 | 3.60 (x2_same 0.844) | 0 | 3 |
| V(PS) | cw-a | 37 | 24.3% | 1.734 | 0.573 | 7.08 | 6.18 (x2_same 0.811) | 0 | 2 |
| V(PS) | cw-b | 27 | 14.8% | 1.316 | 0.272 | 2.60 | 1.64 (x2_same 0.889) | 0 | 1 |
| K(PS) | cw | 52 | 23.1% | 1.710 | 0.551 | 4.92 | 4.31 (x2_same 0.865) | 0 | 3 |
| K(PS) | cw-a | 30 | 26.7% | 2.105 | 0.816 | 8.17 | 7.50 (x2_same 0.800) | 0 | 2 |
| K(PS) | cw-b | 22 | 18.2% | 1.355 | 0.294 | 2.28 | 1.70 (x2_same 0.955) | 0 | 1 |
| V(PMAX) | cw | 110 | 26.4% | 1.126 | 0.095 | 1.79 | -0.35 (x2_same 0.891) | 0 | 4 |
| V(PMAX) | cw-a | 52 | 21.2% | 1.137 | 0.109 | 1.89 | 0.28 (x2_same 0.827) | 0 | 1 |
| V(PMAX) | cw-b | 58 | 31.0% | 1.114 | 0.082 | 1.68 | -1.01 (x2_same 0.948) | 0 | 3 |
| K(PMAX) | cw | 38 | 28.9% | 1.861 | 0.604 | 3.94 | 3.75 (x2_same 0.947) | 0 | 3 |
| K(PMAX) | cw-a | 21 | 28.6% | 2.379 | 1.007 | 7.05 | 6.91 (x2_same 0.905) | 0 | 1 |
| K(PMAX) | cw-b | 17 | 29.4% | 1.160 | 0.107 | 0.64 | 0.41 (x2_same 1.000) | 0 | 2 |
| V(SMB) | cw | 71 | 18.3% | 1.424 | 0.353 | 4.30 | 3.50 (x2_same 0.859) | 0 | 3 |
| V(SMB) | cw-a | 40 | 20.0% | 1.778 | 0.638 | 8.52 | 8.02 (x2_same 0.900) | 0 | 1 |
| V(SMB) | cw-b | 31 | 16.1% | 0.982 | -0.015 | -0.16 | -1.28 (x2_same 0.806) | 0 | 2 |
| K(SMB) | cw | 51 | 25.5% | 2.170 | 0.890 | 7.78 | 7.21 (x2_same 0.863) | 0 | 3 |
| K(SMB) | cw-a | 29 | 27.6% | 2.700 | 1.267 | 12.25 | 11.88 (x2_same 0.897) | 0 | 1 |
| K(SMB) | cw-b | 22 | 22.7% | 1.504 | 0.393 | 3.06 | 2.27 (x2_same 0.818) | 0 | 2 |
| V(VST) | cw | 33 | 21.2% | 3.757 | 2.215 | 12.54 | 11.06 (x2_same 0.939) | 0 | 3 |
| V(VST) | cw-a | 17 | 29.4% | 7.998 | 5.086 | 28.84 | 26.26 (x2_same 0.941) | 0 | 2 |
| V(VST) | cw-b | 16 | 18.8% | 0.744 | -0.210 | -1.19 | -1.54 (x2_same 0.938) | 0 | 1 |
| K(VST) | cw | 31 | 22.6% | 3.930 | 2.293 | 12.19 | 10.85 (x2_same 0.935) | 0 | 3 |
| K(VST) | cw-a | 17 | 29.4% | 7.652 | 4.834 | 27.41 | 24.84 (x2_same 0.941) | 0 | 2 |
| K(VST) | cw-b | 14 | 21.4% | 0.898 | -0.079 | -0.39 | -0.45 (x2_same 0.929) | 0 | 1 |
| V(ST) | e1 | 91 | 36.3% | 0.265 | -1.683 | -71.73 | -74.95 (x2_same 0.934) | 1 | 3 |
| K(ST) | e1 | 50 | 36.0% | 0.137 | -3.243 | -75.93 | -77.95 (x2_same 0.960) | 1 | 2 |
| V(PPST) | e1 | 61 | 31.1% | 0.180 | -2.638 | -75.35 | -77.83 (x2_same 0.918) | 1 | 3 |
| K(PPST) | e1 | 39 | 35.9% | 0.150 | -3.976 | -72.61 | -74.40 (x2_same 0.974) | 1 | 2 |
| V(RMI) | e1 | 55 | 29.1% | 0.141 | -3.125 | -80.48 | -82.67 (x2_same 0.891) | 1 | 3 |
| K(RMI) | e1 | 33 | 30.3% | 0.100 | -5.043 | -77.93 | -78.84 (x2_same 0.909) | 1 | 2 |
| V(PS) | e1 | 20 | 15.0% | 0.083 | -8.183 | -76.63 | -77.36 (x2_same 0.950) | 1 | 3 |
| K(PS) | e1 | 15 | 13.3% | 0.046 | -11.095 | -77.93 | -78.59 (x2_same 0.933) | 1 | 2 |
| V(PMAX) | e1 | 53 | 24.5% | 0.099 | -3.541 | -87.87 | -88.97 (x2_same 0.887) | 1 | 2 |
| K(PMAX) | e1 | 15 | 26.7% | 0.011 | -11.784 | -82.77 | -83.02 (x2_same 0.933) | 1 | 0 |
| V(SMB) | e1 | 34 | 14.7% | 0.025 | -5.559 | -88.50 | -90.58 (x2_same 0.941) | 1 | 2 |
| K(SMB) | e1 | 21 | 14.3% | 0.022 | -8.558 | -84.16 | -85.75 (x2_same 0.905) | 1 | 1 |
| V(VST) | e1 | 5 | 0.0% | 0.000 | -32.652 | -76.45 | -76.57 (x2_same 1.000) | 1 | 0 |
| K(VST) | e1 | 5 | 0.0% | 0.000 | -32.652 | -76.45 | -76.57 (x2_same 1.000) | 1 | 0 |

### Nasdaq (USTECm) (information)

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 284 | 27.5% | 0.893 | -0.066 | -3.20 | -4.23 (x2_same 0.961) | 0 | 117 |
| V(ST) | cw-a | 157 | 28.0% | 0.838 | -0.101 | -5.26 | -6.71 (x2_same 0.949) | 0 | 108 |
| V(ST) | cw-b | 127 | 26.8% | 0.918 | -0.050 | -2.25 | -2.85 (x2_same 0.976) | 0 | 9 |
| K(ST) | cw | 152 | 32.2% | 1.026 | 0.014 | 0.36 | -0.11 (x2_same 0.987) | 0 | 64 |
| K(ST) | cw-a | 80 | 36.2% | 1.227 | 0.113 | 3.01 | 2.34 (x2_same 0.988) | 0 | 59 |
| K(ST) | cw-b | 72 | 27.8% | 0.838 | -0.096 | -2.43 | -2.71 (x2_same 0.986) | 0 | 5 |
| V(PPST) | cw | 178 | 28.1% | 1.031 | 0.022 | 0.66 | 0.07 (x2_same 0.961) | 0 | 80 |
| V(PPST) | cw-a | 94 | 29.8% | 1.092 | 0.062 | 1.96 | 1.18 (x2_same 0.936) | 0 | 71 |
| V(PPST) | cw-b | 84 | 26.2% | 0.978 | -0.015 | -0.46 | -0.85 (x2_same 0.988) | 0 | 9 |
| K(PPST) | cw | 97 | 36.1% | 1.391 | 0.233 | 3.87 | 3.62 (x2_same 0.990) | 0 | 43 |
| K(PPST) | cw-a | 48 | 41.7% | 1.360 | 0.203 | 3.25 | 2.93 (x2_same 0.979) | 0 | 38 |
| K(PPST) | cw-b | 49 | 30.6% | 1.443 | 0.277 | 4.79 | 4.60 (x2_same 1.000) | 0 | 5 |
| V(RMI) | cw | 152 | 19.7% | 0.749 | -0.196 | -5.11 | -6.48 (x2_same 0.954) | 0 | 62 |
| V(RMI) | cw-a | 74 | 18.9% | 0.796 | -0.164 | -4.06 | -4.77 (x2_same 0.946) | 0 | 54 |
| V(RMI) | cw-b | 78 | 20.5% | 0.711 | -0.218 | -6.01 | -8.08 (x2_same 0.962) | 0 | 8 |
| K(RMI) | cw | 114 | 21.9% | 0.703 | -0.222 | -4.33 | -5.58 (x2_same 0.956) | 0 | 45 |
| K(RMI) | cw-a | 54 | 22.2% | 0.828 | -0.131 | -2.36 | -2.91 (x2_same 0.944) | 0 | 38 |
| K(RMI) | cw-b | 60 | 21.7% | 0.584 | -0.303 | -6.42 | -8.42 (x2_same 0.967) | 0 | 7 |
| V(PS) | cw | not examinable (warm-up) |  |  |  |  |  |  |  |
| V(PS) | cw-a | not examinable (warm-up) |  |  |  |  |  |  |  |
| V(PS) | cw-b | 40 | 22.5% | 1.109 | 0.078 | 1.10 | 0.88 (x2_same 1.000) | 0 | 8 |
| K(PS) | cw | not examinable (warm-up) |  |  |  |  |  |  |  |
| K(PS) | cw-a | not examinable (warm-up) |  |  |  |  |  |  |  |
| K(PS) | cw-b | 32 | 25.0% | 1.286 | 0.203 | 2.30 | 2.12 (x2_same 1.000) | 0 | 6 |
| V(PMAX) | cw | 137 | 24.8% | 0.999 | -0.001 | -0.02 | -0.53 (x2_same 0.993) | 0 | 59 |
| V(PMAX) | cw-a | 74 | 25.7% | 1.211 | 0.153 | 3.78 | 3.10 (x2_same 1.000) | 0 | 52 |
| V(PMAX) | cw-b | 63 | 23.8% | 0.791 | -0.154 | -3.42 | -3.73 (x2_same 0.984) | 0 | 7 |
| K(PMAX) | cw | 53 | 35.8% | 1.594 | 0.354 | 3.22 | 3.02 (x2_same 0.981) | 0 | 25 |
| K(PMAX) | cw-a | 27 | 33.3% | 1.820 | 0.527 | 4.75 | 4.47 (x2_same 1.000) | 0 | 20 |
| K(PMAX) | cw-b | 26 | 38.5% | 1.445 | 0.243 | 2.23 | 2.11 (x2_same 0.962) | 0 | 5 |
| V(SMB) | cw | 79 | 19.0% | 1.000 | -0.000 | -0.00 | -0.70 (x2_same 0.949) | 0 | 35 |
| V(SMB) | cw-a | 41 | 17.1% | 1.010 | 0.009 | 0.12 | -1.07 (x2_same 0.927) | 0 | 30 |
| V(SMB) | cw-b | 39 | 23.1% | 0.961 | -0.031 | -0.42 | -0.61 (x2_same 0.974) | 0 | 5 |
| K(SMB) | cw | 60 | 18.3% | 0.967 | -0.028 | -0.29 | -0.93 (x2_same 0.967) | 0 | 28 |
| K(SMB) | cw-a | 34 | 17.6% | 0.714 | -0.240 | -2.72 | -3.85 (x2_same 0.941) | 0 | 25 |
| K(SMB) | cw-b | 26 | 19.2% | 1.120 | 0.098 | 0.90 | 0.77 (x2_same 1.000) | 0 | 3 |
| V(VST) | cw | 33 | 21.2% | 1.346 | 0.294 | 1.66 | 1.54 (x2_same 1.000) | 0 | 15 |
| V(VST) | cw-a | 17 | 35.3% | 2.979 | 1.317 | 7.47 | 7.31 (x2_same 1.000) | 0 | 12 |
| V(VST) | cw-b | 16 | 6.2% | 0.239 | -0.793 | -4.48 | -4.56 (x2_same 1.000) | 0 | 3 |
| K(VST) | cw | 32 | 21.9% | 1.397 | 0.335 | 1.84 | 1.72 (x2_same 1.000) | 0 | 14 |
| K(VST) | cw-a | 16 | 37.5% | 3.276 | 1.463 | 7.81 | 7.66 (x2_same 1.000) | 0 | 11 |
| K(VST) | cw-b | 16 | 6.2% | 0.239 | -0.793 | -4.48 | -4.56 (x2_same 1.000) | 0 | 3 |

### BTC (BTCUSDm), without the trades that hold a flagged bar (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | e1 | 100 | 29.0% | 1.994 | 0.631 | 29.55 | 21.00 (fixed 23.88; x2_same 0.822) | 1 | 1 |
| K(ST) | e1 | 52 | 28.8% | 2.892 | 1.242 | 30.25 | 26.54 (x2_same 0.868) | 1 | 1 |
| V1H(ST) | e1 | 349 | 23.2% | 0.884 | -0.100 | -16.27 | -77.10 (x2_same 0.671) | 1 | 2 |
| V(PPST) | e1 | 68 | 27.9% | 2.847 | 1.305 | 41.55 | 35.72 (fixed 37.37; x2_same 0.855) | 1 | 1 |
| K(PPST) | e1 | 40 | 32.5% | 4.535 | 2.438 | 45.67 | 43.84 (x2_same 0.854) | 1 | 1 |
| V(RMI) | e1 | 57 | 22.8% | 2.740 | 1.304 | 34.81 | 32.20 (fixed 31.43; x2_same 0.862) | 1 | 1 |
| K(RMI) | e1 | 46 | 23.9% | 3.242 | 1.605 | 34.57 | 32.41 (x2_same 0.830) | 1 | 1 |
| V(PS) | e1 | 28 | 21.4% | 7.925 | 5.374 | 70.46 | 67.91 (fixed 68.24; x2_same 0.724) | 1 | 0 |
| K(PS) | e1 | 19 | 26.3% | 10.997 | 7.905 | 70.33 | 68.11 (x2_same 0.750) | 1 | 0 |
| V1H(PS) | e1 | 354 | 22.0% | 1.201 | 0.175 | 28.98 | -74.70 (x2_same 0.668) | 1 | 1 |
| V(PMAX) | e1 | 52 | 21.2% | 2.583 | 1.238 | 30.15 | 26.74 (fixed 26.80; x2_same 0.792) | 1 | 1 |
| V1H(PMAX) | e1 | 176 | 26.7% | 1.671 | 0.559 | 46.06 | 5.76 (x2_same 0.644) | 1 | 2 |
| V(SMB) | e1 | 25 | 28.0% | 9.715 | 6.983 | 81.74 | 80.34 (fixed 79.63; x2_same 0.808) | 1 | 2 |
| K(SMB) | e1 | 20 | 35.0% | 13.537 | 9.011 | 84.39 | 83.42 (x2_same 0.810) | 1 | 2 |
| V1H(SMB) | e1 | 138 | 22.5% | 2.137 | 1.035 | 66.86 | 9.82 (x2_same 0.604) | 1 | 1 |
| V(VST) | e1 | 11 | 18.2% | 9.244 | 7.372 | 37.97 | 37.44 (fixed 37.13; x2_same 0.667) | 1 | 1 |
| K(VST) | e1 | 8 | 12.5% | 10.801 | 9.442 | 35.37 | 34.94 (x2_same 0.778) | 1 | 0 |
| V1H(VST) | e1 | not examinable (data) |  |  |  |  |  |  |  |

### USDJPY (USDJPYm), without the trades that hold a flagged bar (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | e1 | 90 | 36.7% | 1.179 | 0.093 | 3.94 | 0.79 (x2_same 0.934) | 1 | 3 |
| K(ST) | e1 | 49 | 36.7% | 0.979 | -0.011 | -0.26 | -2.21 (x2_same 0.960) | 1 | 2 |
| V(PPST) | e1 | 60 | 31.7% | 0.952 | -0.030 | -0.83 | -3.24 (x2_same 0.918) | 1 | 3 |
| K(PPST) | e1 | 38 | 36.8% | 1.175 | 0.107 | 1.91 | 0.19 (x2_same 0.974) | 1 | 2 |
| V(RMI) | e1 | 54 | 29.6% | 0.811 | -0.121 | -3.06 | -5.18 (x2_same 0.891) | 1 | 3 |
| K(RMI) | e1 | 32 | 31.2% | 0.945 | -0.033 | -0.50 | -1.34 (x2_same 0.909) | 1 | 2 |
| V(PS) | e1 | 19 | 15.8% | 1.114 | 0.080 | 0.71 | 0.06 (x2_same 0.950) | 1 | 3 |
| K(PS) | e1 | 14 | 14.3% | 0.863 | -0.090 | -0.59 | -1.17 (x2_same 0.933) | 1 | 2 |
| V(PMAX) | e1 | 52 | 25.0% | 0.526 | -0.357 | -8.70 | -9.73 (x2_same 0.887) | 1 | 2 |
| K(PMAX) | e1 | 14 | 28.6% | 0.206 | -0.549 | -3.60 | -3.78 (x2_same 0.933) | 1 | 0 |
| V(SMB) | e1 | 33 | 15.2% | 0.181 | -0.675 | -10.44 | -12.44 (x2_same 0.941) | 1 | 2 |
| K(SMB) | e1 | 20 | 15.0% | 0.237 | -0.651 | -6.09 | -7.61 (x2_same 0.905) | 1 | 1 |
| V(VST) | e1 | 4 | 0.0% | 0.000 | -1.031 | -1.93 | -1.99 (x2_same 1.000) | 1 | 0 |
| K(VST) | e1 | 4 | 0.0% | 0.000 | -1.031 | -1.93 | -1.99 (x2_same 1.000) | 1 | 0 |

### Gold (XAUUSDm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 200 | 29.5% | 0.836 | -0.103 | -3.55 | -4.18 (fixed -4.20; x2_same 0.970) | 0 | 37 |
| V(ST) | cw-a | 112 | 27.7% | 0.698 | -0.204 | -7.61 | -8.67 (x2_same 0.970) | 0 | 20 |
| V(ST) | cw-b | 87 | 31.0% | 1.027 | 0.016 | 0.48 | 0.30 (x2_same 0.971) | 0 | 17 |
| K(ST) | cw | 108 | 26.9% | 0.851 | -0.094 | -1.74 | -2.20 (x2_same 0.969) | 0 | 19 |
| K(ST) | cw-a | 60 | 21.7% | 0.537 | -0.329 | -6.58 | -7.37 (x2_same 0.958) | 0 | 11 |
| K(ST) | cw-b | 48 | 33.3% | 1.375 | 0.198 | 3.35 | 3.25 (x2_same 0.982) | 0 | 8 |
| V1H(ST) | cw | 817 | 25.9% | 0.848 | -0.103 | -14.41 | -18.36 (x2_same 0.957) | 0 | 36 |
| V1H(ST) | cw-a | 432 | 27.8% | 0.904 | -0.064 | -9.22 | -14.82 (x2_same 0.944) | 0 | 15 |
| V1H(ST) | cw-b | 385 | 24.2% | 0.794 | -0.142 | -19.33 | -21.53 (x2_same 0.970) | 0 | 21 |
| VLO(ST) | cw | 96 | 27.1% | 1.003 | 0.002 | 0.03 | -0.35 (x2_same 0.975) | 0 | 22 |
| VLO(ST) | cw-a | 54 | 25.9% | 0.891 | -0.075 | -1.34 | -2.00 (x2_same 0.970) | 0 | 12 |
| VLO(ST) | cw-b | 42 | 28.6% | 1.173 | 0.098 | 1.45 | 1.36 (x2_same 0.981) | 0 | 10 |
| V(PPST) | cw | 117 | 22.2% | 0.750 | -0.182 | -3.65 | -5.29 (fixed -4.06; x2_same 0.952) | 0 | 30 |
| V(PPST) | cw-a | 62 | 27.4% | 0.867 | -0.092 | -1.89 | -4.99 (x2_same 0.934) | 0 | 14 |
| V(PPST) | cw-b | 55 | 16.4% | 0.665 | -0.258 | -5.01 | -5.11 (x2_same 0.972) | 0 | 16 |
| K(PPST) | cw | 71 | 23.9% | 0.912 | -0.064 | -0.78 | -2.13 (x2_same 0.955) | 0 | 18 |
| K(PPST) | cw-a | 38 | 28.9% | 0.978 | -0.015 | -0.19 | -2.74 (x2_same 0.933) | 0 | 7 |
| K(PPST) | cw-b | 33 | 18.2% | 0.899 | -0.077 | -0.90 | -0.97 (x2_same 0.977) | 0 | 11 |
| V1H(PPST) | cw | 527 | 24.5% | 0.849 | -0.113 | -10.17 | -12.74 (x2_same 0.952) | 0 | 30 |
| V1H(PPST) | cw-a | 276 | 27.2% | 0.953 | -0.034 | -3.14 | -6.63 (x2_same 0.935) | 0 | 15 |
| V1H(PPST) | cw-b | 251 | 21.9% | 0.748 | -0.193 | -17.12 | -18.70 (x2_same 0.970) | 0 | 15 |
| VLO(PPST) | cw | 56 | 25.0% | 1.083 | 0.059 | 0.57 | 0.44 (x2_same 0.973) | 0 | 17 |
| VLO(PPST) | cw-a | 31 | 25.8% | 0.975 | -0.018 | -0.19 | -0.38 (x2_same 0.974) | 0 | 7 |
| VLO(PPST) | cw-b | 25 | 24.0% | 1.305 | 0.212 | 1.87 | 1.82 (x2_same 0.971) | 0 | 10 |
| V(RMI) | cw | 110 | 20.9% | 0.864 | -0.101 | -1.90 | -2.17 (fixed -2.30; x2_same 0.992) | 0 | 23 |
| V(RMI) | cw-a | 59 | 18.6% | 0.563 | -0.324 | -6.37 | -6.79 (x2_same 0.986) | 0 | 11 |
| V(RMI) | cw-b | 51 | 23.5% | 1.213 | 0.157 | 2.83 | 2.72 (x2_same 1.000) | 0 | 12 |
| K(RMI) | cw | 76 | 18.4% | 0.605 | -0.305 | -3.98 | -4.18 (x2_same 1.000) | 0 | 15 |
| K(RMI) | cw-a | 42 | 16.7% | 0.477 | -0.402 | -5.64 | -5.95 (x2_same 1.000) | 0 | 7 |
| K(RMI) | cw-b | 34 | 20.6% | 0.762 | -0.185 | -2.22 | -2.30 (x2_same 1.000) | 0 | 8 |
| V1H(RMI) | cw | 441 | 21.1% | 0.985 | -0.011 | -0.85 | -2.88 (x2_same 0.953) | 0 | 30 |
| V1H(RMI) | cw-a | 227 | 22.5% | 1.044 | 0.032 | 2.43 | -0.68 (x2_same 0.929) | 0 | 12 |
| V1H(RMI) | cw-b | 214 | 20.1% | 0.931 | -0.051 | -3.87 | -4.70 (x2_same 0.983) | 0 | 18 |
| VLO(RMI) | cw | 53 | 22.6% | 1.218 | 0.160 | 1.45 | 1.31 (x2_same 1.000) | 0 | 13 |
| VLO(RMI) | cw-a | 29 | 17.2% | 0.431 | -0.444 | -4.30 | -4.52 (x2_same 1.000) | 0 | 6 |
| VLO(RMI) | cw-b | 24 | 29.2% | 2.316 | 0.890 | 7.54 | 7.48 (x2_same 1.000) | 0 | 7 |
| V(PS) | cw | 39 | 10.3% | 0.316 | -0.593 | -3.97 | -4.10 (fixed -4.13; x2_same 0.962) | 0 | 14 |
| V(PS) | cw-a | 24 | 8.3% | 0.129 | -0.753 | -6.03 | -6.25 (x2_same 0.968) | 0 | 7 |
| V(PS) | cw-b | 15 | 13.3% | 0.613 | -0.338 | -1.79 | -1.82 (x2_same 0.955) | 0 | 7 |
| K(PS) | cw | 31 | 16.1% | 0.468 | -0.435 | -2.31 | -2.42 (x2_same 0.952) | 0 | 11 |
| K(PS) | cw-a | 19 | 10.5% | 0.164 | -0.715 | -4.53 | -4.73 (x2_same 0.960) | 0 | 6 |
| K(PS) | cw-b | 12 | 25.0% | 1.012 | 0.009 | 0.04 | 0.01 (x2_same 0.941) | 0 | 5 |
| V1H(PS) | cw | 709 | 21.9% | 0.918 | -0.057 | -6.94 | -11.54 (x2_same 0.967) | 0 | 44 |
| V1H(PS) | cw-a | 387 | 22.5% | 0.983 | -0.012 | -1.54 | -7.88 (x2_same 0.958) | 0 | 18 |
| V1H(PS) | cw-b | 324 | 21.3% | 0.827 | -0.122 | -13.90 | -16.70 (x2_same 0.977) | 0 | 26 |
| VLO(PS) | cw | 24 | 4.2% | 0.289 | -0.662 | -2.72 | -2.80 (x2_same 0.967) | 0 | 6 |
| VLO(PS) | cw-a | 15 | 0.0% | 0.000 | -0.953 | -4.77 | -4.89 (x2_same 1.000) | 0 | 3 |
| VLO(PS) | cw-b | 9 | 11.1% | 0.802 | -0.177 | -0.56 | -0.58 (x2_same 0.917) | 0 | 3 |
| V(PMAX) | cw | 93 | 18.3% | 0.607 | -0.319 | -5.08 | -5.48 (fixed -5.43; x2_same 0.983) | 0 | 24 |
| V(PMAX) | cw-a | 50 | 24.0% | 0.904 | -0.072 | -1.20 | -1.54 (x2_same 0.983) | 0 | 10 |
| V(PMAX) | cw-b | 43 | 11.6% | 0.336 | -0.584 | -8.87 | -9.32 (x2_same 0.982) | 0 | 14 |
| K(PMAX) | cw | 29 | 17.2% | 0.592 | -0.339 | -1.69 | -1.93 (x2_same 0.974) | 0 | 9 |
| K(PMAX) | cw-a | 13 | 15.4% | 0.685 | -0.267 | -1.16 | -1.26 (x2_same 1.000) | 0 | 2 |
| K(PMAX) | cw-b | 16 | 18.8% | 0.584 | -0.340 | -1.92 | -2.31 (x2_same 0.957) | 0 | 7 |
| V1H(PMAX) | cw | 377 | 23.9% | 1.061 | 0.046 | 2.95 | -0.27 (x2_same 0.942) | 0 | 22 |
| V1H(PMAX) | cw-a | 203 | 21.7% | 1.009 | 0.007 | 0.47 | -4.08 (x2_same 0.930) | 0 | 12 |
| V1H(PMAX) | cw-b | 174 | 27.0% | 1.137 | 0.099 | 6.06 | 4.26 (x2_same 0.962) | 0 | 10 |
| VLO(PMAX) | cw | 45 | 24.4% | 0.825 | -0.129 | -1.00 | -1.29 (x2_same 0.983) | 0 | 13 |
| VLO(PMAX) | cw-a | 25 | 28.0% | 1.194 | 0.134 | 1.12 | 0.93 (x2_same 1.000) | 0 | 5 |
| VLO(PMAX) | cw-b | 20 | 20.0% | 0.487 | -0.413 | -2.91 | -3.31 (x2_same 0.964) | 0 | 8 |
| V(SMB) | cw | 52 | 7.7% | 0.268 | -0.689 | -6.14 | -6.64 (fixed -6.37; x2_same 0.985) | 0 | 14 |
| V(SMB) | cw-a | 27 | 7.4% | 0.217 | -0.742 | -6.68 | -7.60 (x2_same 0.972) | 0 | 9 |
| V(SMB) | cw-b | 25 | 12.0% | 0.365 | -0.567 | -5.00 | -5.06 (x2_same 1.000) | 0 | 5 |
| K(SMB) | cw | 43 | 7.0% | 0.278 | -0.669 | -4.93 | -5.40 (x2_same 0.981) | 0 | 9 |
| K(SMB) | cw-a | 23 | 8.7% | 0.268 | -0.659 | -5.06 | -5.94 (x2_same 0.966) | 0 | 6 |
| K(SMB) | cw-b | 20 | 10.0% | 0.338 | -0.599 | -4.23 | -4.27 (x2_same 1.000) | 0 | 3 |
| V1H(SMB) | cw | 241 | 17.0% | 0.779 | -0.187 | -7.74 | -8.74 (x2_same 0.967) | 0 | 28 |
| V1H(SMB) | cw-a | 127 | 18.9% | 0.758 | -0.200 | -8.47 | -10.03 (x2_same 0.943) | 0 | 13 |
| V1H(SMB) | cw-b | 114 | 15.8% | 0.820 | -0.154 | -6.21 | -6.64 (x2_same 0.992) | 0 | 15 |
| VLO(SMB) | cw | 22 | 9.1% | 0.340 | -0.617 | -2.33 | -2.76 (x2_same 0.968) | 0 | 9 |
| VLO(SMB) | cw-a | 14 | 14.3% | 0.451 | -0.482 | -2.25 | -3.07 (x2_same 0.947) | 0 | 5 |
| VLO(SMB) | cw-b | 8 | 12.5% | 0.281 | -0.652 | -1.84 | -1.86 (x2_same 1.000) | 0 | 4 |
| V(VST) | cw | 21 | 4.8% | 0.304 | -0.676 | -2.43 | -2.51 (fixed -2.56; x2_same 0.964) | 0 | 7 |
| V(VST) | cw-a | 16 | 0.0% | 0.000 | -1.023 | -5.46 | -5.59 (x2_same 0.947) | 0 | 3 |
| V(VST) | cw-b | 5 | 20.0% | 1.539 | 0.434 | 0.77 | 0.75 (x2_same 1.000) | 0 | 4 |
| K(VST) | cw | 21 | 4.8% | 0.304 | -0.676 | -2.43 | -2.51 (x2_same 0.964) | 0 | 7 |
| K(VST) | cw-a | 16 | 0.0% | 0.000 | -1.023 | -5.46 | -5.59 (x2_same 0.947) | 0 | 3 |
| K(VST) | cw-b | 5 | 20.0% | 1.539 | 0.434 | 0.77 | 0.75 (x2_same 1.000) | 0 | 4 |
| V1H(VST) | cw | 90 | 6.7% | 0.423 | -0.555 | -8.56 | -9.02 (x2_same 0.969) | 0 | 7 |
| V1H(VST) | cw-a | 47 | 8.5% | 0.396 | -0.576 | -9.03 | -9.71 (x2_same 0.939) | 0 | 2 |
| V1H(VST) | cw-b | 43 | 4.7% | 0.463 | -0.522 | -7.92 | -8.14 (x2_same 1.000) | 0 | 5 |
| VLO(VST) | cw | 9 | 0.0% | 0.000 | -1.020 | -1.57 | -1.60 (x2_same 0.917) | 0 | 3 |
| VLO(VST) | cw-a | 8 | 0.0% | 0.000 | -1.021 | -2.72 | -2.78 (x2_same 0.889) | 0 | 1 |
| VLO(VST) | cw-b | 1 | 0.0% | 0.000 | -1.011 | -0.36 | -0.36 (x2_same 1.000) | 0 | 2 |
| V(ST) | e1 | 80 | 26.2% | 0.591 | -0.269 | -10.07 | -11.12 (fixed -11.62; x2_same 0.968) | 0 | 13 |
| K(ST) | e1 | 48 | 22.9% | 0.638 | -0.248 | -5.58 | -6.29 (x2_same 0.964) | 0 | 7 |
| V1H(ST) | e1 | 258 | 26.7% | 1.022 | 0.015 | 1.84 | -14.23 (x2_same 0.887) | 0 | 17 |
| VLO(ST) | e1 | 41 | 29.3% | 0.779 | -0.133 | -2.56 | -3.10 (x2_same 0.957) | 0 | 6 |
| V(PPST) | e1 | 51 | 13.7% | 0.399 | -0.513 | -12.25 | -13.52 (fixed -13.43; x2_same 0.937) | 0 | 12 |
| K(PPST) | e1 | 33 | 18.2% | 0.638 | -0.296 | -4.57 | -5.54 (x2_same 0.953) | 0 | 10 |
| V1H(PPST) | e1 | 175 | 25.1% | 1.004 | 0.003 | 0.26 | -12.80 (x2_same 0.888) | 0 | 12 |
| VLO(PPST) | e1 | 24 | 16.7% | 0.795 | -0.175 | -1.97 | -2.29 (x2_same 0.969) | 0 | 8 |
| V(RMI) | e1 | 30 | 13.3% | 0.120 | -0.753 | -10.57 | -10.97 (fixed -11.24; x2_same 0.976) | 0 | 11 |
| K(RMI) | e1 | 21 | 9.5% | 0.088 | -0.799 | -7.86 | -8.12 (x2_same 0.967) | 0 | 9 |
| V1H(RMI) | e1 | 141 | 23.4% | 1.411 | 0.303 | 20.01 | 15.86 (x2_same 0.894) | 0 | 10 |
| VLO(RMI) | e1 | 15 | 0.0% | 0.000 | -1.031 | -7.24 | -7.48 (x2_same 0.952) | 0 | 6 |
| V(PS) | e1 | 25 | 8.0% | 0.171 | -0.787 | -9.22 | -9.59 (fixed -9.84; x2_same 0.938) | 0 | 7 |
| K(PS) | e1 | 18 | 11.1% | 0.244 | -0.695 | -5.86 | -6.15 (x2_same 0.958) | 0 | 6 |
| V1H(PS) | e1 | 242 | 19.8% | 0.960 | -0.029 | -3.24 | -13.17 (x2_same 0.900) | 0 | 18 |
| VLO(PS) | e1 | 14 | 7.1% | 0.204 | -0.767 | -5.03 | -5.27 (x2_same 0.889) | 0 | 4 |
| V(PMAX) | e1 | 31 | 3.2% | 0.067 | -0.912 | -13.24 | -13.68 (fixed -14.06; x2_same 0.927) | 0 | 10 |
| K(PMAX) | e1 | 11 | 0.0% | 0.000 | -1.038 | -5.35 | -5.53 (x2_same 0.875) | 0 | 5 |
| V1H(PMAX) | e1 | 135 | 19.3% | 0.942 | -0.046 | -2.89 | -8.10 (x2_same 0.884) | 0 | 12 |
| VLO(PMAX) | e1 | 15 | 0.0% | 0.000 | -0.993 | -6.98 | -7.21 (x2_same 0.905) | 0 | 6 |
| V(SMB) | e1 | 12 | 0.0% | 0.000 | -1.032 | -5.80 | -6.00 (fixed -6.11; x2_same 0.950) | 0 | 8 |
| K(SMB) | e1 | 8 | 0.0% | 0.000 | -1.028 | -3.85 | -3.97 (x2_same 0.938) | 0 | 8 |
| V1H(SMB) | e1 | 94 | 13.8% | 1.130 | 0.113 | 4.99 | 1.97 (x2_same 0.833) | 0 | 8 |
| VLO(SMB) | e1 | 5 | 0.0% | 0.000 | -1.044 | -2.45 | -2.55 (x2_same 1.000) | 0 | 5 |
| V(VST) | e1 | 5 | 0.0% | 0.000 | -1.027 | -2.41 | -2.47 (fixed -2.53; x2_same 0.875) | 0 | 3 |
| K(VST) | e1 | 4 | 0.0% | 0.000 | -1.028 | -1.92 | -1.98 (x2_same 0.857) | 0 | 3 |
| V1H(VST) | e1 | 30 | 3.3% | 0.124 | -0.892 | -12.54 | -13.31 (x2_same 0.909) | 0 | 3 |
| VLO(VST) | e1 | 2 | 0.0% | 0.000 | -1.026 | -0.96 | -0.99 (x2_same 1.000) | 0 | 2 |

### BTC (BTCUSDm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 278 | 28.1% | 1.199 | 0.127 | 6.05 | 4.53 (fixed 4.25; x2_same 0.959) | 0 | 15 |
| V(ST) | cw-a | 141 | 23.4% | 1.115 | 0.079 | 3.73 | 1.29 (x2_same 0.938) | 0 | 4 |
| V(ST) | cw-b | 137 | 32.8% | 1.300 | 0.176 | 8.51 | 7.97 (x2_same 0.980) | 0 | 11 |
| K(ST) | cw | 148 | 30.4% | 1.354 | 0.216 | 5.47 | 4.48 (x2_same 0.962) | 0 | 9 |
| K(ST) | cw-a | 75 | 24.0% | 1.147 | 0.100 | 2.50 | 0.83 (x2_same 0.935) | 0 | 2 |
| K(ST) | cw-b | 73 | 37.0% | 1.627 | 0.335 | 8.62 | 8.35 (x2_same 0.988) | 0 | 7 |
| V1H(ST) | cw | 1121 | 27.1% | 0.988 | -0.008 | -1.54 | -21.89 (x2_same 0.908) | 0 | 22 |
| V1H(ST) | cw-a | 553 | 26.2% | 0.981 | -0.014 | -2.55 | -32.51 (x2_same 0.863) | 0 | 7 |
| V1H(ST) | cw-b | 568 | 28.0% | 0.997 | -0.002 | -0.46 | -10.65 (x2_same 0.952) | 0 | 15 |
| VLO(ST) | cw | 139 | 27.3% | 1.428 | 0.269 | 6.41 | 5.48 (x2_same 0.966) | 0 | 7 |
| VLO(ST) | cw-b | 67 | 31.3% | 1.498 | 0.289 | 6.83 | 6.57 (x2_same 0.986) | 0 | 7 |
| V(PPST) | cw | 182 | 25.3% | 1.222 | 0.158 | 4.93 | 4.18 (fixed 3.69; x2_same 0.964) | 0 | 15 |
| V(PPST) | cw-a | 91 | 23.1% | 1.042 | 0.030 | 0.92 | -0.17 (x2_same 0.938) | 0 | 6 |
| V(PPST) | cw-b | 91 | 27.5% | 1.410 | 0.286 | 9.18 | 8.79 (x2_same 0.990) | 0 | 9 |
| K(PPST) | cw | 102 | 28.4% | 1.169 | 0.117 | 2.04 | 1.62 (x2_same 0.982) | 0 | 10 |
| K(PPST) | cw-a | 51 | 29.4% | 1.317 | 0.215 | 3.66 | 3.08 (x2_same 0.964) | 0 | 4 |
| K(PPST) | cw-b | 51 | 27.5% | 1.025 | 0.018 | 0.32 | 0.09 (x2_same 1.000) | 0 | 6 |
| V1H(PPST) | cw | 775 | 20.8% | 0.808 | -0.148 | -19.61 | -35.15 (x2_same 0.909) | 0 | 14 |
| V1H(PPST) | cw-a | 386 | 21.8% | 0.883 | -0.090 | -11.56 | -37.56 (x2_same 0.872) | 0 | 4 |
| V1H(PPST) | cw-b | 389 | 19.8% | 0.732 | -0.205 | -28.13 | -32.60 (x2_same 0.945) | 0 | 10 |
| VLO(PPST) | cw | 92 | 23.9% | 1.679 | 0.481 | 7.60 | 7.19 (x2_same 0.969) | 0 | 6 |
| VLO(PPST) | cw-a | 47 | 21.3% | 1.459 | 0.325 | 5.09 | 4.51 (x2_same 0.958) | 0 | 1 |
| VLO(PPST) | cw-b | 45 | 26.7% | 1.907 | 0.645 | 10.24 | 10.03 (x2_same 0.980) | 0 | 5 |
| V(RMI) | cw | 190 | 25.3% | 1.449 | 0.308 | 10.04 | 3.10 (fixed 8.80; x2_same 0.946) | 0 | 14 |
| V(RMI) | cw-a | 96 | 25.0% | 1.639 | 0.447 | 14.30 | 1.16 (x2_same 0.907) | 0 | 1 |
| V(RMI) | cw-b | 94 | 25.5% | 1.248 | 0.167 | 5.53 | 5.15 (x2_same 0.981) | 0 | 13 |
| K(RMI) | cw | 128 | 27.3% | 1.446 | 0.292 | 6.42 | -0.23 (x2_same 0.936) | 0 | 12 |
| K(RMI) | cw-b | 62 | 30.6% | 1.388 | 0.234 | 5.12 | 4.90 (x2_same 0.986) | 0 | 12 |
| V1H(RMI) | cw | 707 | 23.5% | 1.145 | 0.108 | 13.05 | -6.71 (x2_same 0.881) | 0 | 16 |
| V1H(RMI) | cw-a | 338 | 22.2% | 1.104 | 0.079 | 8.93 | -21.77 (x2_same 0.831) | 0 | 5 |
| V1H(RMI) | cw-b | 369 | 24.7% | 1.185 | 0.134 | 17.41 | 9.21 (x2_same 0.926) | 0 | 11 |
| VLO(RMI) | cw | 94 | 20.2% | 1.970 | 0.724 | 11.66 | 5.10 (x2_same 0.912) | 0 | 8 |
| VLO(RMI) | cw-b | 46 | 19.6% | 1.445 | 0.333 | 5.41 | 5.21 (x2_same 0.963) | 0 | 8 |
| V(PS) | cw | 117 | 14.5% | 0.867 | -0.109 | -2.19 | -2.98 (fixed -3.07; x2_same 0.929) | 0 | 9 |
| V(PS) | cw-a | 63 | 11.1% | 0.699 | -0.252 | -5.29 | -6.63 (x2_same 0.894) | 0 | 3 |
| V(PS) | cw-b | 54 | 18.5% | 1.072 | 0.057 | 1.09 | 0.87 (x2_same 0.967) | 0 | 6 |
| K(PS) | cw | 81 | 16.0% | 0.849 | -0.120 | -1.67 | -2.12 (x2_same 0.955) | 0 | 7 |
| K(PS) | cw-a | 43 | 16.3% | 1.103 | 0.080 | 1.15 | 0.44 (x2_same 0.956) | 0 | 2 |
| K(PS) | cw-b | 38 | 15.8% | 0.577 | -0.347 | -4.65 | -4.83 (x2_same 0.953) | 0 | 5 |
| V1H(PS) | cw | 1013 | 23.1% | 1.223 | 0.155 | 26.90 | 12.84 (x2_same 0.917) | 0 | 18 |
| V1H(PS) | cw-a | 539 | 22.3% | 1.235 | 0.170 | 30.55 | 10.15 (x2_same 0.884) | 0 | 5 |
| V1H(PS) | cw-b | 474 | 24.1% | 1.207 | 0.138 | 23.07 | 15.72 (x2_same 0.953) | 0 | 13 |
| VLO(PS) | cw | 71 | 12.7% | 0.918 | -0.069 | -0.84 | -1.37 (x2_same 0.932) | 0 | 2 |
| VLO(PS) | cw-a | 38 | 7.9% | 0.651 | -0.309 | -3.92 | -4.79 (x2_same 0.923) | 0 | 1 |
| VLO(PS) | cw-b | 33 | 18.2% | 1.264 | 0.207 | 2.41 | 2.26 (x2_same 0.941) | 0 | 1 |
| V(PMAX) | cw | 130 | 23.8% | 1.488 | 0.359 | 7.99 | 7.05 (fixed 7.08; x2_same 0.965) | 0 | 11 |
| V(PMAX) | cw-a | 69 | 24.6% | 1.279 | 0.201 | 4.62 | 3.04 (x2_same 0.959) | 0 | 4 |
| V(PMAX) | cw-b | 61 | 23.0% | 1.745 | 0.551 | 11.86 | 11.59 (x2_same 0.971) | 0 | 7 |
| K(PMAX) | cw | 40 | 27.5% | 2.568 | 1.136 | 7.79 | 7.59 (x2_same 1.000) | 0 | 1 |
| K(PMAX) | cw-b | 19 | 21.1% | 2.497 | 1.128 | 7.57 | 7.45 (x2_same 1.000) | 0 | 1 |
| V1H(PMAX) | cw | 543 | 19.3% | 0.921 | -0.063 | -5.88 | -16.53 (x2_same 0.887) | 0 | 14 |
| V1H(PMAX) | cw-a | 279 | 18.6% | 0.852 | -0.122 | -11.40 | -29.23 (x2_same 0.839) | 0 | 6 |
| V1H(PMAX) | cw-b | 264 | 20.5% | 1.007 | 0.005 | 0.48 | -3.10 (x2_same 0.938) | 0 | 8 |
| VLO(PMAX) | cw | 65 | 26.2% | 2.152 | 0.847 | 9.44 | 9.12 (x2_same 1.000) | 0 | 5 |
| VLO(PMAX) | cw-a | 35 | 25.7% | 1.830 | 0.627 | 7.31 | 6.84 (x2_same 1.000) | 0 | 1 |
| VLO(PMAX) | cw-b | 30 | 26.7% | 2.549 | 1.105 | 11.70 | 11.54 (x2_same 1.000) | 0 | 4 |
| V(SMB) | cw | 99 | 16.2% | 1.074 | 0.063 | 1.07 | 0.63 (fixed 0.36; x2_same 0.955) | 0 | 11 |
| V(SMB) | cw-a | 48 | 18.8% | 1.973 | 0.805 | 12.89 | 12.22 (x2_same 0.942) | 0 | 4 |
| V(SMB) | cw-b | 53 | 13.2% | 0.294 | -0.620 | -11.59 | -11.81 (x2_same 0.967) | 0 | 7 |
| K(SMB) | cw | 79 | 15.2% | 0.719 | -0.244 | -3.31 | -3.68 (x2_same 0.943) | 0 | 9 |
| K(SMB) | cw-a | 40 | 20.0% | 1.329 | 0.273 | 3.64 | 3.09 (x2_same 0.932) | 0 | 4 |
| K(SMB) | cw-b | 39 | 10.3% | 0.195 | -0.732 | -10.08 | -10.26 (x2_same 0.955) | 0 | 5 |
| V1H(SMB) | cw | 401 | 13.7% | 1.113 | 0.100 | 6.89 | 2.08 (x2_same 0.892) | 0 | 16 |
| V1H(SMB) | cw-a | 213 | 13.1% | 1.046 | 0.043 | 3.03 | -2.65 (x2_same 0.840) | 0 | 6 |
| V1H(SMB) | cw-b | 188 | 14.4% | 1.194 | 0.165 | 10.98 | 7.07 (x2_same 0.949) | 0 | 10 |
| VLO(SMB) | cw | 51 | 23.5% | 1.986 | 0.774 | 6.77 | 6.56 (x2_same 0.982) | 0 | 4 |
| VLO(SMB) | cw-a | 26 | 26.9% | 3.655 | 2.024 | 17.56 | 17.23 (x2_same 0.963) | 0 | 1 |
| VLO(SMB) | cw-b | 27 | 18.5% | 0.391 | -0.503 | -4.79 | -4.91 (x2_same 1.000) | 0 | 3 |
| V(VST) | cw | 28 | 3.6% | 0.087 | -0.902 | -4.33 | -4.44 (fixed -4.54; x2_same 0.972) | 0 | 8 |
| V(VST) | cw-a | 11 | 9.1% | 0.464 | -0.510 | -1.87 | -2.03 (x2_same 0.923) | 0 | 2 |
| V(VST) | cw-b | 19 | 5.3% | 0.132 | -0.833 | -5.59 | -5.67 (x2_same 1.000) | 0 | 5 |
| K(VST) | cw | 26 | 3.8% | 0.094 | -0.894 | -3.99 | -4.09 (x2_same 0.971) | 0 | 8 |
| K(VST) | cw-a | 11 | 9.1% | 0.464 | -0.510 | -1.87 | -2.03 (x2_same 0.923) | 0 | 2 |
| K(VST) | cw-b | 17 | 5.9% | 0.148 | -0.813 | -4.88 | -4.96 (x2_same 1.000) | 0 | 5 |
| V1H(VST) | cw | 116 | 12.1% | 0.657 | -0.317 | -6.30 | -7.82 (x2_same 0.919) | 0 | 7 |
| V1H(VST) | cw-a | 61 | 11.5% | 0.454 | -0.516 | -10.49 | -12.88 (x2_same 0.873) | 0 | 2 |
| V1H(VST) | cw-b | 55 | 12.7% | 0.893 | -0.096 | -1.87 | -2.48 (x2_same 0.967) | 0 | 5 |
| VLO(VST) | cw | 19 | 0.0% | 0.000 | -1.024 | -3.34 | -3.41 (x2_same 1.000) | 0 | 3 |
| VLO(VST) | cw-a | 8 | 12.5% | 0.662 | -0.310 | -0.83 | -0.94 (x2_same 1.000) | 0 | 1 |
| VLO(VST) | cw-b | 13 | 0.0% | 0.000 | -1.013 | -4.65 | -4.71 (x2_same 1.000) | 0 | 1 |
| V(ST) | e1 | 100 | 29.0% | 2.161 | 0.737 | 34.52 | 25.98 (fixed 28.86; x2_same 0.822) | 1 | 1 |
| K(ST) | e1 | 52 | 28.8% | 3.203 | 1.447 | 35.22 | 31.52 (x2_same 0.868) | 1 | 1 |
| V1H(ST) | e1 | 348 | 23.0% | 0.881 | -0.103 | -16.74 | -77.54 (x2_same 0.671) | 1 | 2 |
| VLO(ST) | e1 | 50 | 38.0% | 3.463 | 1.520 | 35.58 | 30.02 (x2_same 0.843) | 0 | 1 |
| V(PPST) | e1 | 68 | 29.4% | 3.125 | 1.468 | 46.75 | 40.93 (fixed 42.61; x2_same 0.855) | 1 | 1 |
| K(PPST) | e1 | 40 | 35.0% | 5.095 | 2.716 | 50.87 | 49.06 (x2_same 0.854) | 1 | 1 |
| V1H(PPST) | e1 | 230 | 27.4% | 1.598 | 0.497 | 53.57 | -17.21 (x2_same 0.634) | 0 | 2 |
| VLO(PPST) | e1 | 34 | 41.2% | 6.883 | 3.302 | 52.58 | 48.34 (x2_same 0.857) | 0 | 1 |
| V(RMI) | e1 | 57 | 24.6% | 2.998 | 1.460 | 38.98 | 36.38 (fixed 35.64; x2_same 0.862) | 1 | 1 |
| K(RMI) | e1 | 46 | 26.1% | 3.597 | 1.799 | 38.74 | 36.60 (x2_same 0.830) | 1 | 1 |
| V1H(RMI) | e1 | 238 | 25.2% | 1.746 | 0.601 | 67.02 | -13.63 (x2_same 0.654) | 0 | 2 |
| VLO(RMI) | e1 | 28 | 28.6% | 4.879 | 2.695 | 35.33 | 34.21 (x2_same 0.931) | 0 | 1 |
| V1H(PS) | e1 | 354 | 22.3% | 1.232 | 0.202 | 33.42 | -70.59 (x2_same 0.668) | 1 | 1 |
| V(PMAX) | e1 | 52 | 23.1% | 2.834 | 1.397 | 34.02 | 30.63 (fixed 30.70; x2_same 0.792) | 1 | 1 |
| K(PMAX) | e1 | 15 | 40.0% | 10.006 | 5.883 | 41.32 | 40.74 (x2_same 0.938) | 0 | 1 |
| V1H(PMAX) | e1 | 175 | 26.3% | 1.815 | 0.683 | 55.93 | 15.66 (x2_same 0.644) | 1 | 2 |
| VLO(PMAX) | e1 | 26 | 34.6% | 6.240 | 3.344 | 40.72 | 39.81 (x2_same 0.889) | 0 | 1 |
| V(SMB) | e1 | 24 | 25.0% | 9.339 | 6.960 | 78.22 | 76.84 (fixed 76.13; x2_same 0.808) | 1 | 2 |
| K(SMB) | e1 | 19 | 31.6% | 13.013 | 9.089 | 80.86 | 79.92 (x2_same 0.810) | 1 | 2 |
| V1H(SMB) | e1 | 138 | 22.5% | 2.325 | 1.206 | 77.91 | 20.88 (x2_same 0.604) | 1 | 1 |
| VLO(SMB) | e1 | 11 | 27.3% | 17.593 | 13.420 | 69.13 | 68.57 (x2_same 0.846) | 0 | 2 |
| V(VST) | e1 | 11 | 18.2% | 9.304 | 7.426 | 38.25 | 37.71 (fixed 37.40; x2_same 0.667) | 1 | 1 |
| V1H(VST) | e1 | not examinable (data) |  |  |  |  |  |  |  |
| VLO(VST) | e1 | 3 | 33.3% | 39.242 | 27.040 | 37.99 | 37.83 (x2_same 0.500) | 0 | 1 |

### EURUSD (EURUSDm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 243 | 30.9% | 0.982 | -0.012 | -0.48 | -2.46 (x2_same 0.964) | 0 | 8 |
| V(ST) | cw-a | 137 | 29.2% | 0.840 | -0.105 | -4.80 | -5.81 (x2_same 0.957) | 0 | 3 |
| V(ST) | cw-b | 106 | 33.0% | 1.134 | 0.082 | 3.06 | 2.15 (x2_same 0.982) | 0 | 5 |
| K(ST) | cw | 131 | 32.1% | 0.965 | -0.022 | -0.48 | -1.02 (x2_same 0.970) | 0 | 3 |
| K(ST) | cw-b | 54 | 31.5% | 1.031 | 0.020 | 0.37 | -0.13 (x2_same 0.982) | 0 | 3 |
| V(PPST) | cw | 148 | 25.7% | 0.822 | -0.127 | -3.24 | -4.14 (x2_same 0.948) | 0 | 5 |
| V(PPST) | cw-a | 76 | 27.6% | 0.908 | -0.064 | -1.63 | -2.32 (x2_same 0.949) | 0 | 2 |
| V(PPST) | cw-b | 72 | 23.6% | 0.756 | -0.178 | -4.52 | -5.64 (x2_same 0.947) | 0 | 3 |
| K(PPST) | cw | 86 | 29.1% | 1.019 | 0.013 | 0.19 | -0.28 (x2_same 0.943) | 0 | 2 |
| K(PPST) | cw-a | 42 | 33.3% | 1.063 | 0.042 | 0.59 | 0.28 (x2_same 0.953) | 0 | 1 |
| K(PPST) | cw-b | 44 | 25.0% | 1.016 | 0.011 | 0.18 | -0.46 (x2_same 0.933) | 0 | 1 |
| V(RMI) | cw | 130 | 24.6% | 1.129 | 0.093 | 2.07 | 1.13 (x2_same 0.926) | 0 | 6 |
| V(RMI) | cw-a | 73 | 28.8% | 1.124 | 0.082 | 2.01 | 1.38 (x2_same 0.921) | 0 | 3 |
| V(RMI) | cw-b | 57 | 19.3% | 1.140 | 0.111 | 2.23 | 0.96 (x2_same 0.933) | 0 | 3 |
| K(RMI) | cw | 86 | 22.1% | 1.070 | 0.051 | 0.75 | 0.19 (x2_same 0.935) | 0 | 6 |
| K(RMI) | cw-a | 45 | 24.4% | 0.984 | -0.011 | -0.16 | -0.63 (x2_same 0.896) | 0 | 3 |
| K(RMI) | cw-b | 41 | 19.5% | 1.156 | 0.125 | 1.80 | 1.13 (x2_same 0.977) | 0 | 3 |
| V(PS) | cw | 62 | 19.4% | 0.769 | -0.187 | -1.98 | -2.88 (x2_same 0.897) | 0 | 6 |
| V(PS) | cw-a | 34 | 17.6% | 0.769 | -0.185 | -2.10 | -2.60 (x2_same 0.886) | 0 | 1 |
| V(PS) | cw-b | 28 | 21.4% | 0.840 | -0.131 | -1.30 | -2.61 (x2_same 0.909) | 0 | 5 |
| K(PS) | cw | 43 | 23.3% | 1.024 | 0.019 | 0.14 | -0.28 (x2_same 0.894) | 0 | 4 |
| K(PS) | cw-a | 24 | 20.8% | 1.024 | 0.019 | 0.15 | -0.29 (x2_same 0.920) | 0 | 1 |
| K(PS) | cw-b | 19 | 26.3% | 1.135 | 0.103 | 0.69 | 0.30 (x2_same 0.864) | 0 | 3 |
| V(PMAX) | cw | 110 | 26.4% | 0.891 | -0.079 | -1.49 | -2.17 (x2_same 0.912) | 0 | 3 |
| V(PMAX) | cw-a | 56 | 32.1% | 1.333 | 0.216 | 4.03 | 3.57 (x2_same 0.931) | 0 | 2 |
| V(PMAX) | cw-b | 54 | 20.4% | 0.554 | -0.357 | -6.79 | -7.70 (x2_same 0.891) | 0 | 1 |
| V(SMB) | cw | 74 | 18.9% | 0.598 | -0.323 | -4.10 | -4.53 (x2_same 0.937) | 0 | 5 |
| V(SMB) | cw-a | 39 | 23.1% | 0.642 | -0.274 | -3.56 | -4.12 (x2_same 0.927) | 0 | 2 |
| V(SMB) | cw-b | 35 | 14.3% | 0.555 | -0.379 | -4.68 | -4.95 (x2_same 0.947) | 0 | 3 |
| K(SMB) | cw | 54 | 9.3% | 0.378 | -0.578 | -5.35 | -5.97 (x2_same 0.877) | 0 | 3 |
| K(SMB) | cw-a | 26 | 7.7% | 0.190 | -0.722 | -6.26 | -6.95 (x2_same 0.857) | 0 | 2 |
| K(SMB) | cw-b | 28 | 10.7% | 0.539 | -0.444 | -4.39 | -4.92 (x2_same 0.897) | 0 | 1 |
| V(VST) | cw | 21 | 23.8% | 1.902 | 0.693 | 2.50 | 2.42 (x2_same 1.000) | 0 | 2 |
| V(VST) | cw-a | 11 | 27.3% | 2.050 | 0.776 | 2.85 | 2.77 (x2_same 1.000) | 0 | 1 |
| V(VST) | cw-b | 10 | 20.0% | 1.752 | 0.603 | 2.13 | 2.05 (x2_same 1.000) | 0 | 1 |
| K(VST) | cw | 16 | 31.2% | 2.777 | 1.228 | 3.37 | 3.30 (x2_same 1.000) | 0 | 2 |
| K(VST) | cw-a | 8 | 37.5% | 3.280 | 1.447 | 3.86 | 3.80 (x2_same 1.000) | 0 | 1 |
| K(VST) | cw-b | 8 | 25.0% | 2.350 | 1.008 | 2.85 | 2.78 (x2_same 1.000) | 0 | 1 |
| V(ST) | e1 | 91 | 33.0% | 1.015 | 0.009 | 0.37 | -3.38 (x2_same 0.936) | 0 | 3 |
| K(ST) | e1 | 44 | 31.8% | 1.329 | 0.192 | 3.96 | 3.29 (x2_same 0.978) | 0 | 2 |
| V(PPST) | e1 | 70 | 17.1% | 0.414 | -0.437 | -14.32 | -15.76 (x2_same 0.918) | 0 | 3 |
| K(PPST) | e1 | 43 | 25.6% | 0.738 | -0.171 | -3.44 | -4.60 (x2_same 0.933) | 0 | 2 |
| V(RMI) | e1 | 55 | 18.2% | 0.393 | -0.453 | -11.68 | -12.95 (x2_same 0.912) | 0 | 2 |
| K(RMI) | e1 | 41 | 17.1% | 0.436 | -0.424 | -8.14 | -8.70 (x2_same 0.907) | 0 | 2 |
| V(PS) | e1 | 33 | 27.3% | 0.713 | -0.170 | -2.62 | -3.97 (x2_same 0.971) | 0 | 2 |
| K(PS) | e1 | 18 | 38.9% | 1.530 | 0.219 | 1.85 | 0.65 (x2_same 0.950) | 0 | 2 |
| V(PMAX) | e1 | 53 | 15.1% | 0.423 | -0.470 | -11.67 | -13.35 (x2_same 0.909) | 0 | 2 |
| K(PMAX) | e1 | 14 | 7.1% | 0.399 | -0.525 | -3.44 | -3.63 (x2_same 0.800) | 0 | 1 |
| V(SMB) | e1 | 29 | 6.9% | 0.563 | -0.419 | -5.69 | -6.63 (x2_same 0.900) | 0 | 1 |
| K(SMB) | e1 | 24 | 8.3% | 0.690 | -0.293 | -3.30 | -4.18 (x2_same 0.880) | 0 | 1 |
| V(VST) | e1 | 15 | 6.7% | 0.310 | -0.637 | -4.48 | -4.66 (x2_same 0.938) | 0 | 1 |
| K(VST) | e1 | 13 | 7.7% | 0.363 | -0.579 | -3.52 | -3.69 (x2_same 0.929) | 0 | 1 |

### GBPUSD (GBPUSDm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 256 | 30.5% | 0.855 | -0.092 | -4.05 | -7.03 (x2_same 0.936) | 0 | 8 |
| V(ST) | cw-a | 130 | 31.5% | 0.876 | -0.078 | -3.38 | -4.83 (x2_same 0.947) | 0 | 3 |
| V(ST) | cw-b | 126 | 29.4% | 0.838 | -0.105 | -4.66 | -8.47 (x2_same 0.931) | 0 | 5 |
| K(ST) | cw | 140 | 32.9% | 1.057 | 0.036 | 0.86 | -1.21 (x2_same 0.917) | 0 | 4 |
| K(ST) | cw-a | 70 | 35.7% | 1.170 | 0.099 | 2.32 | 1.40 (x2_same 0.915) | 0 | 1 |
| K(ST) | cw-b | 70 | 30.0% | 0.957 | -0.028 | -0.69 | -3.97 (x2_same 0.918) | 0 | 3 |
| V(PPST) | cw | 149 | 26.8% | 0.801 | -0.138 | -3.53 | -7.34 (x2_same 0.904) | 0 | 7 |
| V(PPST) | cw-a | 73 | 28.8% | 0.822 | -0.120 | -2.92 | -5.56 (x2_same 0.895) | 0 | 3 |
| V(PPST) | cw-b | 76 | 26.3% | 0.805 | -0.139 | -3.72 | -8.76 (x2_same 0.912) | 0 | 4 |
| K(PPST) | cw | 93 | 26.9% | 0.912 | -0.061 | -0.98 | -1.91 (x2_same 0.928) | 0 | 4 |
| K(PPST) | cw-a | 47 | 29.8% | 1.095 | 0.064 | 1.01 | -0.52 (x2_same 0.918) | 0 | 2 |
| K(PPST) | cw-b | 46 | 26.1% | 0.771 | -0.161 | -2.62 | -2.93 (x2_same 0.938) | 0 | 2 |
| V(RMI) | cw | 120 | 24.2% | 1.003 | 0.002 | 0.05 | -2.77 (x2_same 0.897) | 0 | 6 |
| V(RMI) | cw-a | 64 | 23.4% | 0.765 | -0.172 | -3.67 | -5.82 (x2_same 0.879) | 0 | 2 |
| V(RMI) | cw-b | 56 | 25.0% | 1.282 | 0.201 | 3.97 | 0.46 (x2_same 0.917) | 0 | 4 |
| K(RMI) | cw | 81 | 22.2% | 0.898 | -0.075 | -1.04 | -3.19 (x2_same 0.872) | 0 | 5 |
| K(RMI) | cw-a | 43 | 18.6% | 0.519 | -0.362 | -5.20 | -7.01 (x2_same 0.844) | 0 | 2 |
| K(RMI) | cw-b | 38 | 26.3% | 1.356 | 0.251 | 3.37 | 0.84 (x2_same 0.902) | 0 | 3 |
| V(PS) | cw | 77 | 18.2% | 0.680 | -0.261 | -3.44 | -4.38 (x2_same 0.877) | 0 | 4 |
| V(PS) | cw-a | 37 | 24.3% | 1.298 | 0.226 | 2.79 | 1.59 (x2_same 0.846) | 0 | 2 |
| V(PS) | cw-b | 40 | 12.5% | 0.231 | -0.664 | -9.38 | -10.03 (x2_same 0.905) | 0 | 2 |
| K(PS) | cw | 62 | 19.4% | 0.691 | -0.249 | -2.64 | -3.27 (x2_same 0.864) | 0 | 4 |
| K(PS) | cw-a | 28 | 28.6% | 1.618 | 0.450 | 4.20 | 3.57 (x2_same 0.900) | 0 | 2 |
| K(PS) | cw-b | 34 | 11.8% | 0.112 | -0.769 | -9.23 | -9.85 (x2_same 0.833) | 0 | 2 |
| V(PMAX) | cw | 96 | 26.0% | 0.999 | -0.001 | -0.01 | -2.89 (x2_same 0.900) | 0 | 4 |
| V(PMAX) | cw-a | 50 | 22.0% | 0.849 | -0.116 | -1.94 | -2.96 (x2_same 0.904) | 0 | 2 |
| V(PMAX) | cw-b | 46 | 30.4% | 1.194 | 0.125 | 2.03 | -2.81 (x2_same 0.896) | 0 | 2 |
| V(SMB) | cw | 74 | 20.3% | 0.631 | -0.302 | -3.83 | -5.27 (x2_same 0.850) | 0 | 6 |
| V(SMB) | cw-a | 35 | 22.9% | 0.948 | -0.041 | -0.48 | -1.57 (x2_same 0.811) | 0 | 2 |
| V(SMB) | cw-b | 39 | 17.9% | 0.368 | -0.536 | -7.38 | -9.18 (x2_same 0.884) | 0 | 4 |
| K(SMB) | cw | 51 | 15.7% | 0.400 | -0.517 | -4.52 | -5.76 (x2_same 0.811) | 0 | 2 |
| K(SMB) | cw-a | 23 | 17.4% | 0.508 | -0.414 | -3.17 | -3.92 (x2_same 0.750) | 0 | 1 |
| K(SMB) | cw-b | 28 | 14.3% | 0.314 | -0.602 | -5.95 | -7.72 (x2_same 0.862) | 0 | 1 |
| V(VST) | cw | 32 | 15.6% | 1.294 | 0.254 | 1.39 | 1.15 (x2_same 0.861) | 0 | 4 |
| V(VST) | cw-a | 18 | 11.1% | 1.282 | 0.257 | 1.54 | 1.44 (x2_same 0.850) | 0 | 2 |
| V(VST) | cw-b | 14 | 21.4% | 1.312 | 0.250 | 1.23 | 0.85 (x2_same 0.875) | 0 | 2 |
| K(VST) | cw | 32 | 15.6% | 1.294 | 0.254 | 1.39 | 1.15 (x2_same 0.861) | 0 | 4 |
| K(VST) | cw-a | 18 | 11.1% | 1.282 | 0.257 | 1.54 | 1.44 (x2_same 0.850) | 0 | 2 |
| K(VST) | cw-b | 14 | 21.4% | 1.312 | 0.250 | 1.23 | 0.85 (x2_same 0.875) | 0 | 2 |
| V(ST) | e1 | 95 | 24.2% | 0.809 | -0.132 | -5.87 | -6.93 (x2_same 0.959) | 0 | 2 |
| K(ST) | e1 | 54 | 20.4% | 0.768 | -0.170 | -4.29 | -4.89 (x2_same 0.964) | 0 | 1 |
| V(PPST) | e1 | 52 | 21.2% | 1.018 | 0.014 | 0.34 | -0.52 (x2_same 0.927) | 0 | 3 |
| K(PPST) | e1 | 33 | 21.2% | 1.225 | 0.179 | 2.77 | 2.25 (x2_same 0.912) | 0 | 1 |
| V(RMI) | e1 | 49 | 20.4% | 0.937 | -0.051 | -1.17 | -1.82 (x2_same 0.922) | 0 | 2 |
| K(RMI) | e1 | 36 | 19.4% | 0.864 | -0.111 | -1.87 | -2.37 (x2_same 0.921) | 0 | 2 |
| V(PMAX) | e1 | 51 | 17.6% | 0.710 | -0.236 | -5.63 | -6.74 (x2_same 0.943) | 0 | 2 |
| K(PMAX) | e1 | 18 | 22.2% | 1.153 | 0.113 | 0.95 | 0.78 (x2_same 1.000) | 0 | 1 |
| V(SMB) | e1 | 26 | 23.1% | 1.097 | 0.073 | 0.89 | 0.63 (x2_same 1.000) | 0 | 1 |
| K(SMB) | e1 | 20 | 20.0% | 1.035 | 0.027 | 0.25 | 0.06 (x2_same 1.000) | 0 | 1 |

### USDJPY (USDJPYm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 245 | 30.6% | 1.019 | 0.012 | 0.51 | -2.75 (x2_same 0.912) | 0 | 5 |
| V(ST) | cw-a | 139 | 28.1% | 0.917 | -0.055 | -2.54 | -4.99 (x2_same 0.930) | 0 | 3 |
| V(ST) | cw-b | 106 | 34.9% | 1.179 | 0.110 | 4.12 | -0.03 (x2_same 0.889) | 0 | 2 |
| K(ST) | cw | 129 | 37.2% | 1.392 | 0.214 | 4.73 | 2.91 (x2_same 0.932) | 0 | 3 |
| K(ST) | cw-a | 76 | 36.8% | 1.402 | 0.215 | 5.45 | 4.06 (x2_same 0.936) | 0 | 2 |
| K(ST) | cw-b | 53 | 39.6% | 1.417 | 0.232 | 4.35 | 2.05 (x2_same 0.926) | 0 | 1 |
| V(PPST) | cw | 159 | 23.3% | 1.017 | 0.013 | 0.34 | -0.79 (x2_same 0.933) | 0 | 4 |
| V(PPST) | cw-a | 82 | 20.7% | 1.121 | 0.093 | 2.54 | 1.61 (x2_same 0.940) | 0 | 2 |
| V(PPST) | cw-b | 77 | 27.3% | 0.932 | -0.048 | -1.31 | -2.67 (x2_same 0.924) | 0 | 2 |
| K(PPST) | cw | 92 | 26.1% | 1.205 | 0.147 | 2.31 | 1.88 (x2_same 0.935) | 0 | 1 |
| K(PPST) | cw-a | 49 | 22.4% | 1.461 | 0.344 | 5.62 | 5.10 (x2_same 0.960) | 0 | 1 |
| V(RMI) | cw | 131 | 26.0% | 0.961 | -0.029 | -0.64 | -2.25 (x2_same 0.905) | 0 | 6 |
| V(RMI) | cw-a | 65 | 24.6% | 1.041 | 0.031 | 0.66 | -0.84 (x2_same 0.868) | 0 | 3 |
| V(RMI) | cw-b | 66 | 27.3% | 0.877 | -0.087 | -2.02 | -3.74 (x2_same 0.942) | 0 | 3 |
| K(RMI) | cw | 91 | 27.5% | 1.210 | 0.146 | 2.29 | 1.19 (x2_same 0.876) | 0 | 6 |
| K(RMI) | cw-a | 47 | 21.3% | 1.054 | 0.042 | 0.66 | -0.70 (x2_same 0.820) | 0 | 3 |
| K(RMI) | cw-b | 44 | 34.1% | 1.414 | 0.258 | 4.01 | 3.18 (x2_same 0.936) | 0 | 3 |
| V(PS) | cw | 61 | 16.4% | 1.038 | 0.032 | 0.34 | -0.56 (x2_same 0.844) | 0 | 3 |
| V(PS) | cw-a | 35 | 20.0% | 1.075 | 0.062 | 0.72 | -0.15 (x2_same 0.811) | 0 | 2 |
| V(PS) | cw-b | 26 | 11.5% | 1.090 | 0.080 | 0.74 | -0.21 (x2_same 0.889) | 0 | 1 |
| K(PS) | cw | 49 | 18.4% | 1.108 | 0.089 | 0.75 | 0.15 (x2_same 0.865) | 0 | 3 |
| K(PS) | cw-a | 28 | 21.4% | 1.245 | 0.194 | 1.81 | 1.16 (x2_same 0.800) | 0 | 2 |
| K(PS) | cw-b | 21 | 14.3% | 1.066 | 0.057 | 0.42 | -0.15 (x2_same 0.955) | 0 | 1 |
| V(PMAX) | cw | 106 | 24.5% | 1.029 | 0.022 | 0.41 | -1.70 (x2_same 0.891) | 0 | 4 |
| V(PMAX) | cw-a | 51 | 21.6% | 1.166 | 0.131 | 2.23 | 0.62 (x2_same 0.827) | 0 | 1 |
| V(PMAX) | cw-b | 55 | 27.3% | 0.896 | -0.079 | -1.53 | -4.17 (x2_same 0.948) | 0 | 3 |
| K(PMAX) | cw | 35 | 25.7% | 1.628 | 0.461 | 2.77 | 2.60 (x2_same 0.947) | 0 | 3 |
| K(PMAX) | cw-a | 20 | 30.0% | 2.549 | 1.108 | 7.39 | 7.26 (x2_same 0.905) | 0 | 1 |
| K(PMAX) | cw-b | 15 | 20.0% | 0.467 | -0.403 | -2.13 | -2.32 (x2_same 1.000) | 0 | 2 |
| V(SMB) | cw | 68 | 16.2% | 1.176 | 0.151 | 1.76 | 0.98 (x2_same 0.859) | 0 | 3 |
| V(SMB) | cw-a | 39 | 17.9% | 1.450 | 0.379 | 4.93 | 4.44 (x2_same 0.900) | 0 | 1 |
| V(SMB) | cw-b | 29 | 13.8% | 0.821 | -0.156 | -1.60 | -2.69 (x2_same 0.806) | 0 | 2 |
| K(SMB) | cw | 48 | 22.9% | 1.809 | 0.637 | 5.24 | 4.68 (x2_same 0.863) | 0 | 3 |
| K(SMB) | cw-a | 28 | 25.0% | 2.202 | 0.928 | 8.66 | 8.30 (x2_same 0.897) | 0 | 1 |
| K(SMB) | cw-b | 20 | 20.0% | 1.284 | 0.230 | 1.62 | 0.86 (x2_same 0.818) | 0 | 2 |
| V(VST) | cw | 30 | 13.3% | 2.999 | 1.767 | 9.09 | 8.62 (x2_same 0.939) | 0 | 3 |
| V(VST) | cw-a | 15 | 20.0% | 6.680 | 4.678 | 23.41 | 22.79 (x2_same 0.941) | 0 | 2 |
| V(VST) | cw-b | 15 | 13.3% | 0.453 | -0.479 | -2.54 | -2.88 (x2_same 0.938) | 0 | 1 |
| K(VST) | cw | 28 | 14.3% | 3.101 | 1.821 | 8.74 | 8.41 (x2_same 0.935) | 0 | 3 |
| K(VST) | cw-a | 15 | 20.0% | 6.334 | 4.393 | 21.98 | 21.37 (x2_same 0.941) | 0 | 2 |
| K(VST) | cw-b | 13 | 15.4% | 0.547 | -0.379 | -1.74 | -1.80 (x2_same 0.929) | 0 | 1 |
| V(ST) | e1 | 88 | 35.2% | 0.207 | -1.875 | -77.25 | -80.43 (x2_same 0.934) | 1 | 3 |
| K(ST) | e1 | 48 | 35.4% | 0.084 | -3.577 | -80.41 | -82.41 (x2_same 0.960) | 1 | 2 |
| V(PPST) | e1 | 58 | 31.0% | 0.139 | -2.903 | -78.83 | -81.26 (x2_same 0.918) | 1 | 3 |
| K(PPST) | e1 | 37 | 35.1% | 0.105 | -4.402 | -76.26 | -78.03 (x2_same 0.974) | 1 | 2 |
| V(RMI) | e1 | 52 | 26.9% | 0.099 | -3.449 | -83.98 | -86.13 (x2_same 0.891) | 1 | 3 |
| K(RMI) | e1 | 31 | 25.8% | 0.054 | -5.642 | -81.90 | -82.78 (x2_same 0.909) | 1 | 2 |
| V(PS) | e1 | 17 | 11.8% | 0.042 | -9.973 | -79.39 | -80.06 (x2_same 0.950) | 1 | 3 |
| K(PS) | e1 | 13 | 7.7% | 0.003 | -13.335 | -81.18 | -81.80 (x2_same 0.933) | 1 | 2 |
| V(PMAX) | e1 | 51 | 23.5% | 0.068 | -3.788 | -90.46 | -91.52 (x2_same 0.887) | 1 | 2 |
| V(SMB) | e1 | 32 | 12.5% | 0.009 | -5.971 | -89.48 | -91.52 (x2_same 0.941) | 1 | 2 |
| K(SMB) | e1 | 20 | 10.0% | 0.005 | -9.143 | -85.63 | -87.20 (x2_same 0.905) | 1 | 1 |

### Nasdaq (USTECm), without the trades across a hole (information)

The lines whose trades change; the others are as above.

| Row | Window | Trades | Win rate | PF | R per trade | R per year | R per year at x2.0 (fixed-trade x2; x2_same) | Flagged | Across a hole |
|---|---|---|---|---|---|---|---|---|---|
| V(ST) | cw | 167 | 21.6% | 0.673 | -0.225 | -6.45 | -7.16 (x2_same 0.961) | 0 | 117 |
| V(ST) | cw-a | 49 | 14.3% | 0.388 | -0.497 | -8.13 | -8.96 (x2_same 0.949) | 0 | 108 |
| V(ST) | cw-b | 118 | 24.6% | 0.777 | -0.142 | -5.92 | -6.48 (x2_same 0.976) | 0 | 9 |
| K(ST) | cw | 88 | 25.0% | 0.756 | -0.158 | -2.38 | -2.61 (x2_same 0.987) | 0 | 64 |
| K(ST) | cw-a | 21 | 19.0% | 0.735 | -0.197 | -1.38 | -1.58 (x2_same 0.988) | 0 | 59 |
| K(ST) | cw-b | 67 | 26.9% | 0.764 | -0.145 | -3.44 | -3.70 (x2_same 0.986) | 0 | 5 |
| V(PPST) | cw | 98 | 21.4% | 0.675 | -0.244 | -4.09 | -4.38 (x2_same 0.961) | 0 | 80 |
| V(PPST) | cw-a | 23 | 21.7% | 0.575 | -0.323 | -2.48 | -2.69 (x2_same 0.936) | 0 | 71 |
| V(PPST) | cw-b | 75 | 21.3% | 0.719 | -0.209 | -5.54 | -5.91 (x2_same 0.988) | 0 | 9 |
| K(PPST) | cw | 54 | 27.8% | 1.163 | 0.110 | 1.02 | 0.89 (x2_same 0.990) | 0 | 43 |
| K(PPST) | cw-a | 10 | 40.0% | 1.390 | 0.240 | 0.80 | 0.71 (x2_same 0.979) | 0 | 38 |
| K(PPST) | cw-b | 44 | 25.0% | 1.141 | 0.097 | 1.51 | 1.34 (x2_same 1.000) | 0 | 5 |
| V(RMI) | cw | 90 | 15.6% | 0.464 | -0.439 | -6.78 | -7.88 (x2_same 0.954) | 0 | 62 |
| V(RMI) | cw-a | 20 | 10.0% | 0.131 | -0.790 | -5.27 | -5.46 (x2_same 0.946) | 0 | 54 |
| V(RMI) | cw-b | 70 | 17.1% | 0.572 | -0.339 | -8.38 | -10.43 (x2_same 0.962) | 0 | 8 |
| K(RMI) | cw | 69 | 15.9% | 0.321 | -0.545 | -6.45 | -7.50 (x2_same 0.956) | 0 | 45 |
| K(RMI) | cw-a | 16 | 12.5% | 0.170 | -0.730 | -3.90 | -4.05 (x2_same 0.944) | 0 | 38 |
| K(RMI) | cw-b | 53 | 17.0% | 0.372 | -0.490 | -9.16 | -11.14 (x2_same 0.967) | 0 | 7 |
| V(PS) | cw | not examinable (warm-up) |  |  |  |  |  |  |  |
| V(PS) | cw-a | not examinable (warm-up) |  |  |  |  |  |  |  |
| V(PS) | cw-b | 32 | 15.6% | 0.776 | -0.173 | -1.95 | -2.14 (x2_same 1.000) | 0 | 8 |
| K(PS) | cw | not examinable (warm-up) |  |  |  |  |  |  |  |
| K(PS) | cw-a | not examinable (warm-up) |  |  |  |  |  |  |  |
| K(PS) | cw-b | 26 | 15.4% | 0.798 | -0.161 | -1.47 | -1.62 (x2_same 1.000) | 0 | 6 |
| V(PMAX) | cw | 78 | 15.4% | 0.470 | -0.442 | -5.92 | -6.18 (x2_same 0.993) | 0 | 59 |
| V(PMAX) | cw-a | 22 | 13.6% | 0.254 | -0.656 | -4.82 | -5.06 (x2_same 1.000) | 0 | 52 |
| V(PMAX) | cw-b | 56 | 16.1% | 0.601 | -0.326 | -6.45 | -6.73 (x2_same 0.984) | 0 | 7 |
| K(PMAX) | cw | 28 | 28.6% | 1.012 | 0.008 | 0.04 | -0.05 (x2_same 0.981) | 0 | 25 |
| K(PMAX) | cw-a | 7 | 28.6% | 0.911 | -0.063 | -0.15 | -0.22 (x2_same 1.000) | 0 | 20 |
| K(PMAX) | cw-b | 21 | 28.6% | 1.180 | 0.117 | 0.86 | 0.77 (x2_same 0.962) | 0 | 5 |
| V(SMB) | cw | 44 | 9.1% | 0.304 | -0.643 | -4.85 | -5.40 (x2_same 0.949) | 0 | 35 |
| V(SMB) | cw-a | 11 | 9.1% | 0.139 | -0.801 | -2.94 | -3.85 (x2_same 0.927) | 0 | 30 |
| V(SMB) | cw-b | 34 | 11.8% | 0.461 | -0.481 | -5.78 | -5.94 (x2_same 0.974) | 0 | 5 |
| K(SMB) | cw | 32 | 9.4% | 0.394 | -0.558 | -3.06 | -3.58 (x2_same 0.967) | 0 | 28 |
| K(SMB) | cw-a | 9 | 11.1% | 0.174 | -0.752 | -2.26 | -3.16 (x2_same 0.941) | 0 | 25 |
| K(SMB) | cw-b | 23 | 8.7% | 0.479 | -0.482 | -3.91 | -4.03 (x2_same 1.000) | 0 | 3 |
| V(VST) | cw | 18 | 0.0% | 0.000 | -1.101 | -3.40 | -3.46 (x2_same 1.000) | 0 | 15 |
| V(VST) | cw-a | 5 | 0.0% | 0.000 | -1.031 | -1.72 | -1.77 (x2_same 1.000) | 0 | 12 |
| V(VST) | cw-b | 13 | 0.0% | 0.000 | -1.128 | -5.18 | -5.24 (x2_same 1.000) | 0 | 3 |
| K(VST) | cw | 18 | 0.0% | 0.000 | -1.101 | -3.40 | -3.46 (x2_same 1.000) | 0 | 14 |
| K(VST) | cw-a | 5 | 0.0% | 0.000 | -1.031 | -1.72 | -1.77 (x2_same 1.000) | 0 | 11 |
| K(VST) | cw-b | 13 | 0.0% | 0.000 | -1.128 | -5.18 | -5.24 (x2_same 1.000) | 0 | 3 |

## Without the trades that hold a flagged bar, or across a hole (3.7, 6.11; information)

Every part this module computes from run's trades is computed again without the trades whose holding holds a flagged M1 bar (3.7's bad prints, kept as stored) and without those across a hole of more than an hour, on the markets where such a trade exists. The extras' parts (claims 12, 26, 27, 42, 48, 49, 55-58) are not recomputed: they execute their own runs.

785 parts recomputed; 233 change their word.

| # | Market | Window | Trade set | Part | All trades | Without them |
|---|---|---|---|---|---|---|
| 1 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade | holds | consistent (within noise) |
| 3 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | consistent (within noise) |
| 3 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | holds | does not hold |
| 3 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | holds |
| 4 | Gold (XAUUSDm) | cw | without the trades across a hole | mean winner | holds | does not hold |
| 6 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per week | holds | does not hold |
| 7 | Gold (XAUUSDm) | cw | without the trades across a hole | the share of R that doubling the costs removes | consistent (within noise) | cannot be tested here (denominator not above 0: R at x1.0 is not above 0) |
| 8 | Gold (XAUUSDm) | cw | without the trades across a hole | the share of total R in the five best trades | consistent (within noise) | cannot be tested here (denominator not above 0: total R is not above 0) |
| 9 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(1H) < PF(4H) | holds | does not hold |
| 9 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(1H) < R per trade(4H) | holds | does not hold |
| 9 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(1H) | consistent (within noise) | holds |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K) | holds | consistent (within noise) |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(K) / R per trade(V) | holds | cannot be tested here (denominator not above 0: V's R per trade is not above 0) |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K(ST)) <= the median PF of V(PPST), V(RMI) and V(PS) | holds | does not hold |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K(ST)) < PF(V(PMAX)) | holds | does not hold |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K(ST)) < PF(V(SMB)) | holds | does not hold |
| 10 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K(ST)) < PF(V(VST)) | holds | does not hold |
| 10 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(K(ST)) < PF(V(SMB)) | holds | does not hold |
| 10 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(K(ST)) < PF(V(VST)) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PPST) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PPST) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(RMI) / R per trade(ST) | holds | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PS) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PS) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PMAX) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(PMAX) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(SMB) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(SMB) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(VST) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade(VST) / R per trade(ST) | holds | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | cw | without the trades across a hole | the order | holds | does not hold |
| 13 | BTC (BTCUSDm) | cw | without the trades across a hole | R per trade(SMB) > R per trade(ST) | holds | does not hold |
| 13 | BTC (BTCUSDm) | cw | without the trades across a hole | R per trade(SMB) / R per trade(ST) | holds | consistent (within noise) |
| 13 | BTC (BTCUSDm) | cw | without the trades across a hole | R per trade(VST) > R per trade(ST) | holds | does not hold |
| 13 | BTC (BTCUSDm) | cw | without the trades across a hole | R per trade(VST) / R per trade(ST) | consistent (within noise) | does not hold |
| 13 | BTC (BTCUSDm) | cw | without the trades across a hole | the order | holds | does not hold |
| 14 | Gold (XAUUSDm) | cw | without the trades across a hole | the median ratio of R per year at x1.0 | holds | cannot be tested here (denominator not above 0: ST's R per year at x1.0 is not above 0) |
| 14 | Gold (XAUUSDm) | cw | without the trades across a hole | the median ratio of R per year at x2.0 > 2 | does not hold | cannot be tested here (denominator not above 0: ST's R per year at x2.0 is not above 0) |
| 14 | BTC (BTCUSDm) | cw | without the trades across a hole | the median ratio of R per year at x1.0 | holds | consistent (within noise) |
| 15 | BTC (BTCUSDm) | cw | without the trades across a hole | mean winner > ST's, all six | holds | does not hold |
| 16 | Gold (XAUUSDm) | cw | without the trades across a hole | R at x2.0 > 0, all six | holds | does not hold |
| 18 | EURUSDm+GBPUSDm+USDJPYm | cw | without the trades across a hole | FX pooled: PPST about nothing | holds | does not hold |
| 18 | EURUSDm+GBPUSDm+USDJPYm | cw | without the trades across a hole | FX pooled: RMI about nothing | does not hold | holds |
| 18 | EURUSDm+GBPUSDm+USDJPYm | cw | without the trades across a hole | FX pooled: PS about nothing | holds | does not hold |
| 18 | EURUSDm+GBPUSDm+USDJPYm | cw | without the trades across a hole | FX pooled: SMB about nothing | holds | does not hold |
| 18 | Nasdaq (USTECm) | cw | without the trades across a hole | USTECm: PPST's PF < 1 | does not hold | holds |
| 18 | Nasdaq (USTECm) | cw | without the trades across a hole | USTECm: VST's PF < 1 | does not hold | holds |
| 19 | Gold (XAUUSDm) | cw | without the trades across a hole | R(longs) > R(shorts), all six | holds | does not hold |
| 19 | BTC (BTCUSDm) | cw | without the trades across a hole | R(longs) > R(shorts), all six | holds | does not hold |
| 20 | Gold (XAUUSDm) | cw | without the trades across a hole | R of 2025 flat or negative for at least 4 of 6 | does not hold | holds |
| 22 | Gold (XAUUSDm) | cw | without the trades across a hole | the median of the six win rates | holds | does not hold |
| 22 | BTC (BTCUSDm) | cw | without the trades across a hole | the longest losing streak >= 10, all six | does not hold | holds |
| 23 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per market-year | holds | does not hold |
| 23 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | does not hold |
| 23 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | holds | does not hold |
| 23 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 23 | Gold (XAUUSDm) | cw | without the trades across a hole | mean winner | holds | consistent (within noise) |
| 23 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year at x2.0 | consistent (within noise) | holds |
| 24 | Nasdaq (USTECm) | cw | without the trades across a hole | USTECm: PF < 1 | does not hold | holds |
| 25 | Gold (XAUUSDm) | cw | without the trades across a hole | PF in cw-a | holds | consistent (within noise) |
| 25 | Gold (XAUUSDm) | cw | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 25 | BTC (BTCUSDm) | cw | without the trades across a hole | PF in cw-b | holds | consistent (within noise) |
| 28 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per market-year | holds | does not hold |
| 28 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | consistent (within noise) |
| 28 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 28 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year at x2.0 | holds | consistent (within noise) |
| 29 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(cw-a) | consistent (within noise) | does not hold |
| 30 | Gold (XAUUSDm) | cw | without the trades across a hole | gold PF | holds | consistent (within noise) |
| 31 | Gold (XAUUSDm) | cw | without the trades across a hole | R of 2022 < 0 | does not hold | holds |
| 32 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 34 | Gold (XAUUSDm) | cw | without the trades across a hole | median holding time > ST's | holds | does not hold |
| 36 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 36 | Gold (XAUUSDm) | cw | without the trades across a hole | win rate | holds | does not hold |
| 36 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | does not hold |
| 36 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 37 | Gold (XAUUSDm) | cw | without the trades across a hole | PS's share removed by doubling the costs | consistent (within noise) | cannot be tested here (denominator not above 0: PS's R at x1.0 is not above 0) |
| 37 | Gold (XAUUSDm) | cw | without the trades across a hole | PS's share < ST's | holds | cannot be tested here (denominator not above 0: an R at x1.0 is not above 0) |
| 38 | Gold (XAUUSDm) | cw | without the trades across a hole | the share of R kept without the five best: PS's > ST's | does not hold | cannot be tested here (denominator not above 0: a total R is not above 0) |
| 39 | Gold (XAUUSDm) | cw | without the trades across a hole | gold PF | holds | does not hold |
| 39 | Gold (XAUUSDm) | cw | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 40 | Gold (XAUUSDm) | cw | without the trades across a hole | R(longs) >= 0.75 x total R | holds | cannot be tested here (denominator not above 0: total R is not above 0) |
| 40 | Gold (XAUUSDm) | cw | without the trades across a hole | shorts about break-even | does not hold | cannot be tested here (R(longs) is not above 0) |
| 41 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K) | holds | does not hold |
| 41 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(K) > PF(V) | holds | does not hold |
| 41 | Gold (XAUUSDm) | cw | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per market-year | holds | does not hold |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | win rate | holds | consistent (within noise) |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | does not hold |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per month | holds | does not hold |
| 43 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year at x2.0 | holds | does not hold |
| 43 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | holds |
| 43 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year at x2.0 | consistent (within noise) | holds |
| 44 | Gold (XAUUSDm) | cw | without the trades across a hole | gold PF > 1 | holds | does not hold |
| 45 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(cw-a) | holds | does not hold |
| 45 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(cw-b) | consistent (within noise) | does not hold |
| 45 | Gold (XAUUSDm) | cw | without the trades across a hole | R of 2025 < 0 | does not hold | holds |
| 45 | BTC (BTCUSDm) | cw | without the trades across a hole | R(shorts) < 0 | does not hold | holds |
| 45 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(cw-a) | holds | consistent (within noise) |
| 46 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year(LO) > R per year(LS) | does not hold | holds |
| 47 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K7) | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per market-year | holds | does not hold |
| 50 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per month | holds | does not hold |
| 50 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 50 | BTC (BTCUSDm) | cw | without the trades across a hole | trades per market-year | does not hold | holds |
| 50 | BTC (BTCUSDm) | cw | without the trades across a hole | PF | holds | consistent (within noise) |
| 51 | Gold (XAUUSDm) | cw | without the trades across a hole | win rate | holds | does not hold |
| 51 | Gold (XAUUSDm) | cw | without the trades across a hole | mean winner / \|mean loser\| > 6 | holds | does not hold |
| 51 | BTC (BTCUSDm) | cw | without the trades across a hole | mean winner / \|mean loser\| > 6 | holds | does not hold |
| 52 | Gold (XAUUSDm) | cw | without the trades across a hole | gold PF | holds | does not hold |
| 54 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K) | consistent (within noise) | does not hold |
| 54 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(K) | holds | does not hold |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | trades per market-year | holds | consistent (within noise) |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | win rate | holds | does not hold |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | mean winner | holds | does not hold |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | PF | holds | does not hold |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | R per year | holds | does not hold |
| 59 | Gold (XAUUSDm) | cw | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 59 | BTC (BTCUSDm) | cw | without the trades across a hole | win rate | holds | does not hold |
| 59 | BTC (BTCUSDm) | cw | without the trades across a hole | mean winner | holds | does not hold |
| 59 | BTC (BTCUSDm) | cw | without the trades across a hole | PF | holds | does not hold |
| 59 | BTC (BTCUSDm) | cw | without the trades across a hole | R per year | holds | does not hold |
| 59 | BTC (BTCUSDm) | cw | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 60 | BTC (BTCUSDm) | cw | without the trades across a hole | R(shorts) > 0 | holds | does not hold |
| 61 | Gold (XAUUSDm) | cw | without the trades across a hole | the best trade's share of total R | consistent (within noise) | cannot be tested here (denominator not above 0: total R is not above 0) |
| 61 | Gold (XAUUSDm) | cw | without the trades across a hole | R per trade without the best trade / ST's R per trade | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 61 | BTC (BTCUSDm) | cw | without the trades across a hole | the best trade's share of total R | consistent (within noise) | cannot be tested here (denominator not above 0: total R is not above 0) |
| 61 | BTC (BTCUSDm) | cw | without the trades across a hole | R per trade without the best trade / ST's R per trade | consistent (within noise) | does not hold |
| 62 | Gold (XAUUSDm) | cw | without the trades across a hole | the streak's span in years | holds | does not hold |
| 63 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(K) | holds | does not hold |
| 63 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(K) | holds | does not hold |
| 64 | EURUSD (EURUSDm) | cw | without the trades across a hole | EURUSDm PF | holds | consistent (within noise) |
| 66 | Gold (XAUUSDm) | cw | without the trades across a hole | (a) adds nothing | does not hold | holds |
| 66 | BTC (BTCUSDm) | cw | without the trades across a hole | (b) another family is better | does not hold | holds |
| 67 | Gold (XAUUSDm) | cw | without the trades across a hole | X0's R14 per year beats the other exit's in more than half of the pairs | holds | does not hold |
| 68 | Gold (XAUUSDm) | cw | without the trades across a hole | PF(4H) > PF(1H) for at least 4 of the six | holds | does not hold |
| 68 | BTC (BTCUSDm) | cw | without the trades across a hole | PF(4H) > PF(1H) for at least 4 of the six | holds | does not hold |
| 8 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | the share of total R in the five best trades | holds | consistent (within noise) |
| 8 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | R without the five best trades > 0 | holds | does not hold |
| 10 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | PF(K) | does not hold | consistent (within noise) |
| 15 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | win rate < ST's, all six | does not hold | holds |
| 34 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | median holding time > ST's | holds | does not hold |
| 59 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | win rate | consistent (within noise) | holds |
| 60 | BTC (BTCUSDm) | e1 | without the trades that hold a flagged bar | R(shorts) > 0 | holds | does not hold |
| 1 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade | consistent (within noise) | does not hold |
| 3 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | holds | does not hold |
| 3 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 4 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner | holds | does not hold |
| 7 | Gold (XAUUSDm) | e1 | without the trades across a hole | the share of R that doubling the costs removes | consistent (within noise) | cannot be tested here (denominator not above 0: R at x1.0 is not above 0) |
| 7 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 8 | Gold (XAUUSDm) | e1 | without the trades across a hole | the share of total R in the five best trades | does not hold | cannot be tested here (denominator not above 0: total R is not above 0) |
| 10 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) | holds | does not hold |
| 10 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(K) / R per trade(V) | consistent (within noise) | cannot be tested here (denominator not above 0: V's R per trade is not above 0) |
| 10 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K(ST)) < PF(V(SMB)) | holds | does not hold |
| 10 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K(ST)) < PF(V(VST)) | holds | does not hold |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(PPST) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(RMI) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(PS) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(PS) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(PMAX) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(SMB) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(SMB) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(VST) > R per trade(ST) | holds | does not hold |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade(VST) / R per trade(ST) | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 13 | Gold (XAUUSDm) | e1 | without the trades across a hole | the order | holds | does not hold |
| 14 | Gold (XAUUSDm) | e1 | without the trades across a hole | the median ratio of R per year at x1.0 | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per year at x1.0 is not above 0) |
| 15 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner > ST's, all six | holds | does not hold |
| 19 | Gold (XAUUSDm) | e1 | without the trades across a hole | R(longs) > R(shorts), all six | holds | does not hold |
| 21 | Gold (XAUUSDm) | e1 | without the trades across a hole | the five best trades overlap another script's, at least 3 of 5, for at least 4 of 6 | holds | does not hold |
| 22 | Gold (XAUUSDm) | e1 | without the trades across a hole | the median of the six win rates | holds | does not hold |
| 23 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | consistent (within noise) | does not hold |
| 23 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 23 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 23 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 23 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner | holds | consistent (within noise) |
| 24 | GBPUSD (GBPUSDm) | e1 | without the trades across a hole | GBPUSDm: PF < 1 | holds | does not hold |
| 28 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | holds | consistent (within noise) |
| 28 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 28 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 28 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 30 | Gold (XAUUSDm) | e1 | without the trades across a hole | gold PF | consistent (within noise) | does not hold |
| 32 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 33 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(ADX20) > PF(O50) on 4H | holds | does not hold |
| 33 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(ADX20) > PF(O50) on 1D | does not hold | cannot be tested here (a PF that does not exist: no trade with a finite R) |
| 34 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner > ST's | holds | does not hold |
| 34 | BTC (BTCUSDm) | e1 | without the trades across a hole | median holding time > ST's | holds | does not hold |
| 36 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 36 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | holds | does not hold |
| 36 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | holds | does not hold |
| 36 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 37 | Gold (XAUUSDm) | e1 | without the trades across a hole | PS's share removed by doubling the costs | consistent (within noise) | cannot be tested here (denominator not above 0: PS's R at x1.0 is not above 0) |
| 37 | Gold (XAUUSDm) | e1 | without the trades across a hole | PS's share < ST's | holds | cannot be tested here (denominator not above 0: an R at x1.0 is not above 0) |
| 38 | Gold (XAUUSDm) | e1 | without the trades across a hole | the share of R kept without the five best: PS's > ST's | holds | cannot be tested here (denominator not above 0: a total R is not above 0) |
| 39 | Gold (XAUUSDm) | e1 | without the trades across a hole | gold PF | holds | does not hold |
| 39 | Gold (XAUUSDm) | e1 | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 40 | Gold (XAUUSDm) | e1 | without the trades across a hole | R(longs) >= 0.75 x total R | holds | cannot be tested here (denominator not above 0: total R is not above 0) |
| 40 | Gold (XAUUSDm) | e1 | without the trades across a hole | shorts about break-even | does not hold | cannot be tested here (R(longs) is not above 0) |
| 41 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) | holds | does not hold |
| 41 | Gold (XAUUSDm) | e1 | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 43 | Gold (XAUUSDm) | e1 | without the trades across a hole | trades per market-year | holds | does not hold |
| 43 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | consistent (within noise) | does not hold |
| 43 | Gold (XAUUSDm) | e1 | without the trades across a hole | trades per month | holds | does not hold |
| 46 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(LO) > PF(LS) | holds | does not hold |
| 47 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K7) | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | e1 | without the trades across a hole | trades / ST's trades | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | consistent (within noise) | does not hold |
| 50 | Gold (XAUUSDm) | e1 | without the trades across a hole | trades per month | holds | does not hold |
| 50 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year at x2.0 | consistent (within noise) | does not hold |
| 50 | BTC (BTCUSDm) | e1 | without the trades across a hole | trades per market-year | holds | consistent (within noise) |
| 51 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | holds | does not hold |
| 51 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner / \|mean loser\| > 6 | holds | cannot be tested here (no winner or no loser) |
| 51 | BTC (BTCUSDm) | e1 | without the trades across a hole | win rate | consistent (within noise) | holds |
| 52 | Gold (XAUUSDm) | e1 | without the trades across a hole | gold PF | holds | does not hold |
| 54 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) > PF(V) | holds | does not hold |
| 54 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) | consistent (within noise) | does not hold |
| 54 | BTC (BTCUSDm) | e1 | without the trades across a hole | PF(K) | does not hold | consistent (within noise) |
| 59 | Gold (XAUUSDm) | e1 | without the trades across a hole | win rate | consistent (within noise) | does not hold |
| 59 | Gold (XAUUSDm) | e1 | without the trades across a hole | mean winner | holds | cannot be tested here (no winner) |
| 59 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF | consistent (within noise) | does not hold |
| 59 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per year | holds | does not hold |
| 59 | Gold (XAUUSDm) | e1 | without the trades across a hole | R > 0 (reported) | holds | does not hold |
| 59 | BTC (BTCUSDm) | e1 | without the trades across a hole | win rate | consistent (within noise) | holds |
| 61 | Gold (XAUUSDm) | e1 | without the trades across a hole | the best trade's share of total R | consistent (within noise) | cannot be tested here (denominator not above 0: total R is not above 0) |
| 61 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade without the best trade / ST's R per trade | consistent (within noise) | cannot be tested here (denominator not above 0: ST's R per trade is not above 0) |
| 61 | Gold (XAUUSDm) | e1 | without the trades across a hole | R per trade without the best trade > ST's R per trade | holds | does not hold |
| 63 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) > PF(V) | holds | does not hold |
| 63 | Gold (XAUUSDm) | e1 | without the trades across a hole | PF(K) | consistent (within noise) | does not hold |
| 66 | Gold (XAUUSDm) | e1 | without the trades across a hole | (a) adds nothing | does not hold | holds |
| 66 | Gold (XAUUSDm) | e1 | without the trades across a hole | (b) another family is better | holds | does not hold |
| 67 | Gold (XAUUSDm) | e1 | without the trades across a hole | X0's R14 per year beats the other exit's in more than half of the pairs | holds | does not hold |

## The trades that hold a flagged bar (3.7, 6.11)

| vid | window | cost | entry_time | exit_time | side | r | reason |
|---|---|---|---|---|---|---|---|
| BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.254 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.239 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.225 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.254 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.239 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.225 | signal |
| BTCUSDm\|1H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-12 03:00:00+00:00 | 2020-03-13 10:00:00+00:00 | -1 | 8.504 | signal |
| BTCUSDm\|1H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-12 03:00:00+00:00 | 2020-03-13 10:00:00+00:00 | -1 | 8.454 | signal |
| BTCUSDm\|1H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-12 03:00:00+00:00 | 2020-03-13 10:00:00+00:00 | -1 | 8.405 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.033 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.020 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.006 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.033 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.020 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.006 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.883 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.855 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.827 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.883 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.855 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.827 | signal |
| BTCUSDm\|1H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-10 17:00:00+00:00 | 2020-03-15 22:00:00+00:00 | -1 | 9.104 | signal |
| BTCUSDm\|1H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-12 02:00:00+00:00 | 2020-03-15 22:00:00+00:00 | -1 | 8.370 | signal |
| BTCUSDm\|1H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-12 02:00:00+00:00 | 2020-03-15 22:00:00+00:00 | -1 | 8.305 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|1H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-07 22:00:00+00:00 | 2020-03-19 13:00:00+00:00 | -1 | 27.981 | signal |
| BTCUSDm\|1H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-07 22:00:00+00:00 | 2020-03-19 13:00:00+00:00 | -1 | 27.941 | signal |
| BTCUSDm\|1H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-07 22:00:00+00:00 | 2020-03-19 13:00:00+00:00 | -1 | 27.901 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.195 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.183 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.171 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.195 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.183 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.171 | signal |
| BTCUSDm\|1H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 15:00:00+00:00 | 2020-03-19 10:00:00+00:00 | -1 | 26.094 | signal |
| BTCUSDm\|1H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 15:00:00+00:00 | 2020-03-19 10:00:00+00:00 | -1 | 26.059 | signal |
| BTCUSDm\|1H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 15:00:00+00:00 | 2020-03-19 10:00:00+00:00 | -1 | 26.024 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.283 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.257 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.231 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.283 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.257 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.231 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.055 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.048 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.041 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 1.0 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.055 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 1.5 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.048 | signal |
| BTCUSDm\|1D\|RMI\|RMI\|LS\|O50\|X0\|S2 | e1 | 2.0 | 2020-02-29 00:00:00+00:00 | 2020-04-28 00:00:00+00:00 | -1 | 1.041 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-PPST\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-PPST\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-PPST\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.033 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.020 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.006 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.033 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.020 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.006 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.254 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.239 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.225 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.254 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.239 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.225 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-ST\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-ST\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|COMBO\|PMAX\|LS\|AG-ST\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.254 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.239 | signal |
| BTCUSDm\|4H\|ST\|ST\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.225 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.033 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.020 | signal |
| BTCUSDm\|4H\|PPST\|PP\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 10.006 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.835 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.823 | signal |
| BTCUSDm\|4H\|RMI\|RMI\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 16:00:00+00:00 | 2020-03-19 20:00:00+00:00 | -1 | 7.811 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.883 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.855 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.827 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.883 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.855 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.827 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.883 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.855 | signal |
| BTCUSDm\|4H\|PS\|SNP\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 12:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.827 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.196 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.184 | signal |
| BTCUSDm\|4H\|PMAX\|PMAX\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-03-20 20:00:00+00:00 | -1 | 7.171 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 20:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 4.375 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 20:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 4.361 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 20:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 4.348 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.195 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.183 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.171 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.195 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.183 | signal |
| BTCUSDm\|4H\|SMB\|SMB\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-02-26 04:00:00+00:00 | 2020-04-03 12:00:00+00:00 | -1 | 6.171 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.283 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.257 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.231 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.283 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.257 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.231 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.283 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.257 | signal |
| BTCUSDm\|4H\|VST\|VS-T\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 04:00:00+00:00 | 2020-04-02 00:00:00+00:00 | -1 | 8.231 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|STH\|X0\|S2 | e1 | 1.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.722 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|STH\|X0\|S2 | e1 | 1.5 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.707 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|STH\|X0\|S2 | e1 | 2.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.692 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.722 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.707 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.692 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.722 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.707 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.692 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.722 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.707 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.692 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|D50\|X0\|S2 | e1 | 1.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.722 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|D50\|X0\|S2 | e1 | 1.5 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.707 | signal |
| BTCUSDm\|4H\|AT\|AT\|LS\|D50\|X0\|S2 | e1 | 2.0 | 2020-03-08 08:00:00+00:00 | 2020-03-19 16:00:00+00:00 | -1 | 11.692 | signal |
| USDJPYm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.592 | gap stop |
| USDJPYm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.667 | gap stop |
| USDJPYm\|4H\|ST\|ST\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.742 | gap stop |
| USDJPYm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.592 | gap stop |
| USDJPYm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.667 | gap stop |
| USDJPYm\|4H\|ST\|ST\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2019-04-11 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -161.742 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.137 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.207 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.278 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.137 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.207 | gap stop |
| USDJPYm\|4H\|PPST\|PP\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.278 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.342 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.419 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.495 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.342 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.419 | gap stop |
| USDJPYm\|4H\|RMI\|RMI\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2019-04-12 04:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.495 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.171 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.250 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.328 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.171 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.250 | gap stop |
| USDJPYm\|4H\|PS\|SNP\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2019-04-12 00:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -165.328 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.067 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.145 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.222 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LO\|D50\|X0\|S2 | e1 | 1.0 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.067 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LO\|D50\|X0\|S2 | e1 | 1.5 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.145 | gap stop |
| USDJPYm\|4H\|PMAX\|PMAX\|LO\|D50\|X0\|S2 | e1 | 2.0 | 2019-04-12 16:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -169.222 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.705 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.781 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.858 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 1.0 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.705 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 1.5 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.781 | gap stop |
| USDJPYm\|4H\|SMB\|SMB\|LS\|ADX20\|X0\|S2 | e1 | 2.0 | 2019-04-12 08:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -166.858 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 1.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.137 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 1.5 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.207 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|F0\|X0\|S2 | e1 | 2.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.278 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 1.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.137 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 1.5 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.207 | gap stop |
| USDJPYm\|4H\|VST\|VS-T\|LS\|E200\|X0\|S2 | e1 | 2.0 | 2019-04-11 20:00:00+00:00 | 2019-04-15 06:28:00+00:00 | 1 | -159.278 | gap stop |

## e1 (information, after both freezes)

The same table on `e1` for gold, BTC, EURUSDm, GBPUSDm and USDJPYm (6.11: USTECm has no `e1`), in `claims_e1.csv`; its claim rows were run there for this table (`results_claims_e1.csv`, `trades_claims_e1.csv.gz`). `e1` has no halves, and the years 2022, 2024 and 2025 lie outside it, so the parts that read them cannot be tested there.

| # | Market | Word (information) | Testable parts |
|---|---|---|---|
| 1 | Gold (XAUUSDm) | holds or is consistent (within noise) | 1 |
| 1 | BTC (BTCUSDm) | holds or is consistent (within noise) | 1 |
| 2 | Gold (XAUUSDm) | holds | 1 |
| 2 | BTC (BTCUSDm) | holds | 1 |
| 3 | Gold (XAUUSDm) | holds or is consistent (within noise) | 2 |
| 3 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 4 | Gold (XAUUSDm) | holds | 1 |
| 4 | BTC (BTCUSDm) | does not hold | 1 |
| 5 | Gold (XAUUSDm) | does not hold | 1 |
| 5 | BTC (BTCUSDm) | does not hold | 1 |
| 6 | Gold (XAUUSDm) | holds | 1 |
| 6 | BTC (BTCUSDm) | holds | 1 |
| 7 | Gold (XAUUSDm) | holds or is consistent (within noise) | 2 |
| 7 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 8 | Gold (XAUUSDm) | does not hold | 2 |
| 8 | BTC (BTCUSDm) | holds | 2 |
| 9 | Gold (XAUUSDm) | holds in part | 3 |
| 9 | BTC (BTCUSDm) | holds | 3 |
| 10 | Gold (XAUUSDm) | holds in part | 9 |
| 10 | BTC (BTCUSDm) | holds in part | 9 |
| 11 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 11 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 12 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 12 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 12 | USDJPY (USDJPYm) | cannot be tested here | 0 |
| 13 | Gold (XAUUSDm) | holds in part | 13 |
| 13 | BTC (BTCUSDm) | holds or is consistent (within noise) | 13 |
| 14 | Gold (XAUUSDm) | holds or is consistent (within noise) | 1 |
| 14 | BTC (BTCUSDm) | holds in part | 2 |
| 15 | Gold (XAUUSDm) | holds | 2 |
| 15 | BTC (BTCUSDm) | holds in part | 2 |
| 16 | Gold (XAUUSDm) | does not hold | 2 |
| 16 | BTC (BTCUSDm) | holds in part | 2 |
| 16 | XAUUSDm+BTCUSDm | does not hold | 2 |
| 17 | Gold (XAUUSDm) | does not hold | 1 |
| 17 | BTC (BTCUSDm) | holds | 1 |
| 18 | EURUSDm+GBPUSDm+USDJPYm | does not hold | 6 |
| 18 | Nasdaq (USTECm) | cannot be tested here | 0 |
| 19 | Gold (XAUUSDm) | holds in part | 2 |
| 19 | BTC (BTCUSDm) | holds | 2 |
| 20 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 20 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 21 | Gold (XAUUSDm) | holds | 1 |
| 21 | BTC (BTCUSDm) | holds | 1 |
| 22 | Gold (XAUUSDm) | holds in part | 2 |
| 22 | BTC (BTCUSDm) | holds in part | 2 |
| 23 | Gold (XAUUSDm) | holds or is consistent (within noise) | 7 |
| 23 | BTC (BTCUSDm) | holds in part | 7 |
| 24 | Nasdaq (USTECm) | cannot be tested here | 0 |
| 24 | EURUSD (EURUSDm) | holds | 1 |
| 24 | GBPUSD (GBPUSDm) | holds | 1 |
| 25 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 25 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 26 | Gold (XAUUSDm) | does not hold | 1 |
| 26 | BTC (BTCUSDm) | does not hold | 1 |
| 27 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 27 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 28 | Gold (XAUUSDm) | holds in part | 6 |
| 28 | BTC (BTCUSDm) | holds or is consistent (within noise) | 6 |
| 29 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 29 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 30 | Gold (XAUUSDm) | holds or is consistent (within noise) | 1 |
| 30 | Nasdaq (USTECm) | cannot be tested here | 0 |
| 31 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 31 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 32 | Gold (XAUUSDm) | holds or is consistent (within noise) | 1 |
| 32 | BTC (BTCUSDm) | holds or is consistent (within noise) | 1 |
| 33 | Gold (XAUUSDm) | holds in part | 3 |
| 33 | BTC (BTCUSDm) | holds in part | 3 |
| 34 | Gold (XAUUSDm) | holds in part | 2 |
| 34 | BTC (BTCUSDm) | holds | 2 |
| 35 |  | cannot be tested here | 0 |
| 36 | Gold (XAUUSDm) | holds in part | 6 |
| 36 | BTC (BTCUSDm) | holds in part | 6 |
| 37 | Gold (XAUUSDm) | holds or is consistent (within noise) | 2 |
| 37 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 38 | Gold (XAUUSDm) | holds in part | 2 |
| 38 | BTC (BTCUSDm) | does not hold | 2 |
| 39 | Gold (XAUUSDm) | holds | 1 |
| 39 | BTC (BTCUSDm) | information (no verdict) | 0 |
| 39 | Nasdaq (USTECm) | cannot be tested here | 0 |
| 40 | Gold (XAUUSDm) | holds in part | 2 |
| 40 | BTC (BTCUSDm) | holds | 2 |
| 41 | Gold (XAUUSDm) | holds | 2 |
| 41 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 42 | Gold (XAUUSDm) | cannot be tested here | 0 |
| 43 | Gold (XAUUSDm) | holds in part | 8 |
| 43 | BTC (BTCUSDm) | holds in part | 8 |
| 44 | Gold (XAUUSDm) | does not hold | 1 |
| 44 | BTC (BTCUSDm) | holds or is consistent (within noise) | 1 |
| 45 | Gold (XAUUSDm) | holds | 1 |
| 45 | BTC (BTCUSDm) | holds | 1 |
| 46 | Gold (XAUUSDm) | holds | 2 |
| 46 | BTC (BTCUSDm) | holds | 2 |
| 47 | Gold (XAUUSDm) | holds or is consistent (within noise) | 1 |
| 47 | BTC (BTCUSDm) | holds or is consistent (within noise) | 1 |
| 48 | Gold (XAUUSDm) | holds | 1 |
| 48 | BTC (BTCUSDm) | holds | 1 |
| 49 | USDJPY (USDJPYm) | cannot be tested here | 0 |
| 50 | Gold (XAUUSDm) | holds in part | 7 |
| 50 | BTC (BTCUSDm) | holds or is consistent (within noise) | 7 |
| 51 | Gold (XAUUSDm) | holds | 2 |
| 51 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 52 | Gold (XAUUSDm) | holds | 1 |
| 52 | GBPUSD (GBPUSDm) | does not hold | 1 |
| 52 | Nasdaq (USTECm) | cannot be tested here | 0 |
| 53 | Gold (XAUUSDm) | information (no verdict) | 0 |
| 53 | BTC (BTCUSDm) | information (no verdict) | 0 |
| 54 | Gold (XAUUSDm) | holds or is consistent (within noise) | 2 |
| 54 | BTC (BTCUSDm) | holds in part | 2 |
| 55 | Gold (XAUUSDm) | holds | 1 |
| 55 | BTC (BTCUSDm) | holds | 1 |
| 56 | Gold (XAUUSDm) | holds | 2 |
| 56 | BTC (BTCUSDm) | holds in part | 2 |
| 57 | BTC (BTCUSDm) | cannot be tested here | 0 |
| 58 | BTC (BTCUSDm) | holds in part | 6 |
| 59 | Gold (XAUUSDm) | holds or is consistent (within noise) | 5 |
| 59 | BTC (BTCUSDm) | holds or is consistent (within noise) | 5 |
| 60 | Gold (XAUUSDm) | does not hold | 1 |
| 60 | BTC (BTCUSDm) | holds | 1 |
| 61 | Gold (XAUUSDm) | holds or is consistent (within noise) | 3 |
| 61 | BTC (BTCUSDm) | holds in part | 3 |
| 62 | Gold (XAUUSDm) | does not hold | 2 |
| 62 | BTC (BTCUSDm) | does not hold | 2 |
| 63 | Gold (XAUUSDm) | holds or is consistent (within noise) | 2 |
| 63 | BTC (BTCUSDm) | holds or is consistent (within noise) | 2 |
| 64 | USDJPY (USDJPYm) | does not hold | 1 |
| 64 | EURUSD (EURUSDm) | does not hold | 1 |
| 64 | EURUSDm+GBPUSDm+USDJPYm | does not hold | 1 |
| 65 |  | cannot be tested here | 0 |
| 66 | Gold (XAUUSDm) | holds in part | 2 |
| 66 | BTC (BTCUSDm) | does not hold | 2 |
| 67 | Gold (XAUUSDm) | holds | 1 |
| 67 | BTC (BTCUSDm) | holds | 1 |
| 68 | Gold (XAUUSDm) | does not hold | 1 |
| 68 | BTC (BTCUSDm) | holds | 1 |

## Settled by the code (8.4)

| Script | Statement | What the code does | Holds | Source |
|---|---|---|---|---|
| ST | a line 3 ATR from the candle middle | the bands are hl2 -/+ 3 x ATR(10), Wilder (l.4-7, l.11-12, l.15) | yes | tradeiq3_rules_st.code_facts |
| ST | that only rises in an uptrend | the lower band is the greater of its raw value and the previous bar's final band while the previous close is strictly above that band (l.13-14), else its raw value: in an uptrend the line only rises, except on the bar after a close at or below its own band (a bar wider than 6 ATR, or an exact tie) | yes | tradeiq3_rules_st.code_facts |
| ST | and flips on a close through it | the trend turns down on a close strictly below the previous bar's final lower band and up on a close strictly above the previous bar's final upper band (l.18-20) | yes | tradeiq3_rules_st.code_facts |
| PPST | A centre through the pivots with the band 3 ATR from it: true. "One fast candle does not move it" is true of the centre, not of the line (claim 26). | - | - | the plan (8.4); porting/ppst.md confirms it; no module check |
| RMI | the line is the average of RSI and MFI | x = (RSI(14) of the close + MFI(14) of hlc3) / 2 (L25; the RSI is study 1's house RSI bit for bit) | yes | tradeiq3_rules_rmi.code_facts |
| RMI | a buy on a cross above 66 while a fast EMA rises | x[t-1] < 66 < x[t], x[t] > 30 and EMA(5)[t] - EMA(5)[t-1] > 0, all strict (L31-L34) | yes | tradeiq3_rules_rmi.code_facts |
| RMI | a sell below 30 | x[t] < 30: a level, not a cross (L36) | yes | tradeiq3_rules_rmi.code_facts |
| RMI | the sell also needs the EMA to fall | and EMA(5)[t] - EMA(5)[t-1] < 0, strict (L37) | yes | tradeiq3_rules_rmi.code_facts |
| RMI | the fast EMA is EMA(5) | ta.ema(close, 5), hard-coded (L34, L37), seeded with the first close | yes | tradeiq3_rules_rmi.code_facts |
| PS | 4H under Auto is a 13 / 34 EMA cross (then a checklist) | preset Swing: EMAs 13 / 34 / 89 | yes | tradeiq3_rules_ps.code_facts |
| PS | the RSI is only a veto on extremes (the gate's code 6), not a factor of evidence v2 | 4H RSI band 29.59 / 70.41 (non-strict); evidence v2's bits: 0 trend side, 1 trend slope, 2 structure break, 3 MACD acceleration, 4 ADX / DI, 5 volume spike, 6 VWAP side, 7 HTF bias | yes | tradeiq3_rules_ps.code_facts |
| PS | the MACD factor is its acceleration (the histogram rising for a long), not its side | bit 3: hist(t) - hist(t - 1) on the trade's side (L247) | yes | tradeiq3_rules_ps.code_facts |
| PS | three factors the video does not name are added: the trend slope, a structure break, the VWAP | bits 1, 2 and 6 of evidence v2 | yes | tradeiq3_rules_ps.code_facts |
| PMAX | it flips when an EMA crosses the line | the events are the average crossing the PMax line (L93, L95), the average EMA(10); invariant I1 makes them the direction's flips, asserted on every bar this module computes (reading 21) | yes | tradeiq3_rules_pmax.code_facts |
| PMAX | the EMA is of hl2, not of the close | src = hl2 (L8), for the average and for the price crosses | yes | tradeiq3_rules_pmax.code_facts |
| SMB | Swings of 25 bars each side; a signal on a close beyond the last swing; nothing in a range: true. The "dashed line" to the breaking candle is solid; the target lines are dashed (a trivial slip). | - | - | the plan (8.4); porting/smb.md confirms it; no module check |
| VST | A volume-weighted Supertrend with a nearest-neighbours label; a triangle only on a flip with full agreement; the circles are not the signal: true. | - | - | the plan (8.4); porting/vst.md confirms it; no module check |

## Not testable here (8.5)

- Claims 35 and 65 (BNB); the Solana half of claim 49.
- The other markets' parts of claims 12 (XRP, BNB x2, ETH), 24 (Solana, BNB, the S&P 500), 30 (the coins, the S&P 500), 39 (Solana, XRP), 40 (XRP), 42 (ETH), 52 (Solana, XRP, BNB) and 53 (BNB).
- The pooled market counts: "9 of 11 markets" in claims 25, 39 and 59, and "10 of 11" in claim 41. They need the video's 11 markets; we have two eligible ones. R > 0 on gold and BTC is reported beside them.
- The S&P 500 half of claim 18 (we have no US500; USTECm stands in for the NASDAQ only).
- The other coins of claim 44: Solana's 2.65, Ethereum's 2.1, and "all five coins" (we have BTC only).
- The 86,000 boosts; that 51 other indicators were tested and six passed; the publication dates; the five private TradeIQ MAX indicators; the presenter's backtest sheet.

## Files

`claims.csv` (every part on cw, every trade set), `claims_e1.csv` (e1, information), `claims_words.csv` (every word), `claims_tables.csv` (the claim rows per market, in R), `claims_flagged.csv` (the trades that hold a flagged bar), `results_claims_e1.csv` and `trades_claims_e1.csv.gz` (the claim rows on e1), and run's `results_run.csv` and `trades_cw*.csv.gz`.
