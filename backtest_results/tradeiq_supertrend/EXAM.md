# TradeIQ video 3 (the Supertrend family): the exam (PREREG 7.6-7.8)

Computed by `python -B -m backtesting.research.tradeiq3 exam` on 2026-11-29 13:14:06+00:00 (UTC), after both freezes: this study's FINALISTS.md (sha256 `d26860fb1091faeff8c1ae29679b74d2dd5d2926cf89a3f3a46e8cb7ac3b91b6`) and round 2's (`4419008d01659afdc9aade28489e6d7acbf5f83e4fc93474784569ca4b2f5a10`) (PREREG 3.3, 3.6). The result code, the versions and the inputs are FINALISTS.md's. Per 0.01 lot after Exness costs (the spread at every fill, one extra spread on every stop fill; no swap). Each window is scored on the runs DATA.md's data rule leaves (3.7), each a continuous run that starts flat; its figures are the runs' together.

## The rule (PREREG 7.6)

- **The absolute leg:** net > 0 and P/DD >= 0.5 over the window at x1.0 (a P/DD that does not exist, no drawdown, fails).
- **The relative leg:** R14 per year at least that of the row's **matched Supertrend row** (ST|tf|side|F0|X0|S2) on the same runs; a window with no trades has R14 per year 0. R14 = P/L / (k x 2 x ATR(14) of the signal timeframe at the decision bar), the one unit across rows (4.4).
- **The words:** 'passes' (both legs), 'beats Supertrend, but loses' (the relative leg only), 'makes money, but no better than Supertrend' (the absolute leg only), 'fails' (neither). A row that is its own matched row passes or fails by the absolute leg alone.
- **What must pass:** a gold champion passes the exam with 'passes' on `e1` and on `e2` (both legs on `e2` too: no other rule was chosen before `run`, 1.4 question 10); a BTC champion with 'passes' on `e1`. `e0`, `fwd-1` and `fwd-2` are information-weighted, `fwd` information: their words never turn a pass into a fail. A required window the data rule makes not examinable cannot be passed (3.7): the champion can at most 'passes the windows that remain', and when no required window remains its verdict is 'no required window remains (not examinable (data))', which is no pass.
- **The labels** (none changes a word): 'not a clean test' on `e1` (every 4H row of the ST family and every 4H row that trades ST's signal, every 1H row with STH, the AG-ST rows; a BTC pass by an ST-family row rests on an unclean window); 'matched row not clean' on `e1` (every other 4H row: its baseline is ST's own 4H row); 'soft leak (idea)' on `e1` (BTC: F1, F2-4H, F2-1D, E200-4H, E200-1D, STH; gold: LO); 'thin' (a pass on fewer trades than 30, 15 on 1D, x the years scored / dv's 5.86); 'short window' (P/DD >= 0.5 is not scaled by length); 'the weaker merge check (7 days)' on `e0` (3.5 Part 2: only the 7-day offset fits before it); and, as information, the word gross of spread (x0) and without the trades across a hole or holding a flagged bar.

## The look-ahead checks (PREREG 7.5 item 2)

- champion: 36 of 36 comparisons the same.
- matched row: 17 of 17 comparisons the same.
- every row: 6674 of 6674 comparisons the same.

## The verdicts

### Gold (XAUUSDm)

| Role | Family | Row | e1 | e2 | e0 | fwd | Exam verdict | Labels |
|---|---|---|---|---|---|---|---|---|
| finalist | ST | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fails | fails | not examinable (warm-up) | beats Supertrend, but loses | fails the exam | not a clean test, short window, soft leak (idea), the weaker merge check (7 days) |
| finalist | SMB | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | makes money, but no better than Supertrend | passes | fails | beats Supertrend, but loses | fails the exam | matched row not clean, short window, soft leak (idea), the weaker merge check (7 days), thin |
| finalist | AT | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fails | passes | not examinable (warm-up) | beats Supertrend, but loses | fails the exam | matched row not clean, short window, soft leak (idea), the weaker merge check (7 days) |
| champion | PS | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fails | passes | not examinable (warm-up) | passes | fails the exam | matched row not clean, short window, the weaker merge check (7 days) |
| champion | PPST | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fails | passes | not examinable (warm-up) | beats Supertrend, but loses | fails the exam | matched row not clean, short window, the weaker merge check (7 days) |

5 rows examined: fails the exam: 5.

### BTC (BTCUSDm)

| Role | Family | Row | e1 | e0 | fwd | Exam verdict | Labels |
|---|---|---|---|---|---|---|---|
| finalist | PMAX | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fails | passes | beats Supertrend, but loses | fails the exam | matched row not clean, short window, the weaker merge check (7 days) |
| finalist | PPST | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | makes money, but no better than Supertrend | beats Supertrend, but loses | beats Supertrend, but loses | fails the exam | matched row not clean, short window, the weaker merge check (7 days) |

2 rows examined: fails the exam: 2.

## Per window (x1.0; the matched rows included)

| Symbol | Role | Row | Window | Weight | Runs | Trades | Net | Max DD | P/DD | R14 / year | Matched R14 / year | Word | Word x0 | Word without hole / flagged trades | B&H net | B&H P/DD | B&H exposure-matched | Edge over B&H | Labels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | required | 1 | 36 | -$1 | $168 | -0.01 | 2.99 | 9.27 | fails | fails | beats Supertrend, but loses | $692 | 2.24 | $141 | no | not a clean test; soft leak (idea) |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | required | 1 | 21 | -$3 | $84 | -0.03 | -0.32 | 2.15 | fails | fails | beats Supertrend, but loses | $51 | 0.25 | $6 | no | - |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -28.16 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$304 | -0.61 | $-0 | no | short window |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | required | 1 | 18 | $109 | $58 | 1.87 | 5.69 | 9.27 | makes money, but no better than Supertrend | makes money, but no better than Supertrend | passes | $692 | 2.24 | $61 | no | matched row not clean; soft leak (idea) |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | required | 1 | 6 | $57 | $31 | 1.82 | 3.18 | 2.15 | passes | passes | passes | $51 | 0.25 | $3 | yes | thin |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | information-weighted | 1 | 5 | -$96 | $125 | -0.77 | -6.88 | -2.53 | fails | fails | fails | -$84 | -0.33 | -$5 | no | short window; the weaker merge check (7 days) |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -28.16 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$304 | -0.61 | $-0 | no | short window |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | required | 1 | 36 | -$59 | $184 | -0.32 | -1.27 | 9.27 | fails | fails | beats Supertrend, but loses | $692 | 2.24 | $104 | no | matched row not clean; soft leak (idea) |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | required | 1 | 20 | $53 | $59 | 0.89 | 2.57 | 2.15 | passes | passes | passes | $51 | 0.25 | $6 | yes | - |
| Gold (XAUUSDm) | finalist | `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -28.16 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$304 | -0.61 | $-0 | no | short window |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | required | 1 | 31 | -$73 | $158 | -0.46 | -0.79 | 0.16 | fails | fails | beats Supertrend, but loses | $692 | 2.24 | $71 | no | matched row not clean |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | required | 1 | 15 | $59 | $40 | 1.47 | 3.10 | 1.99 | passes | makes money, but no better than Supertrend | passes | $51 | 0.25 | $5 | yes | - |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fwd | information | 1 | 1 | $176 | $40 | 4.35 | 56.19 | -56.33 | passes | passes | passes | -$304 | -0.61 | -$45 | yes | short window |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | required | 1 | 43 | -$264 | $381 | -0.69 | -2.04 | 0.16 | fails | fails | beats Supertrend, but loses | $692 | 2.24 | $177 | no | matched row not clean |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | required | 1 | 28 | $82 | $60 | 1.36 | 4.66 | 1.99 | passes | passes | passes | $51 | 0.25 | $10 | yes | - |
| Gold (XAUUSDm) | champion | `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -56.33 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$304 | -0.61 | $-0 | no | short window |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | required | 1 | 53 | -$49 | $77 | -0.64 | -4.93 | 34.82 | fails | fails | fails | $226 | 2.28 | $56 | no | matched row not clean |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | information-weighted | 1 | 16 | $24 | $9 | 2.61 | 12.60 | -4.44 | passes | passes | passes | -$6 | -0.14 | -$2 | yes | short window; the weaker merge check (7 days) |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -26.15 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$109 | -0.66 | $-0 | no | short window |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | required | 1 | 41 | $18 | $31 | 0.56 | 3.63 | 34.82 | makes money, but no better than Supertrend | makes money, but no better than Supertrend | makes money, but no better than Supertrend | $226 | 2.28 | $50 | no | matched row not clean |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | information-weighted | 1 | 12 | -$2 | $15 | -0.13 | 1.40 | -4.44 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$6 | -0.14 | -$1 | no | short window; the weaker merge check (7 days) |
| BTC (BTCUSDm) | finalist | `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | information | 1 | 0 | $0 | $0 | - | 0.00 | -26.15 | beats Supertrend, but loses | beats Supertrend, but loses | beats Supertrend, but loses | -$109 | -0.66 | $-0 | no | short window |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | e1 | required | 1 | 47 | $257 | $219 | 1.17 | 9.27 | 9.27 | passes | passes | fails | $692 | 2.24 | $304 | no | not a clean test; soft leak (idea) |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | e2 | required | 1 | 36 | $35 | $101 | 0.35 | 2.15 | 2.15 | fails | fails | fails | $51 | 0.25 | $17 | no | - |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | e0 | information-weighted | 1 | 13 | -$45 | $124 | -0.37 | -2.53 | -2.53 | fails | fails | fails | -$84 | -0.33 | -$17 | no | short window; the weaker merge check (7 days) |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LO\|F0\|X0\|S2` | fwd | information | 1 | 1 | -$93 | $101 | -0.93 | -28.16 | -28.16 | fails | fails | fails | -$304 | -0.61 | -$34 | no | short window |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | e1 | required | 1 | 93 | -$70 | $383 | -0.18 | 0.16 | 0.16 | fails | fails | fails | $692 | 2.24 | $543 | no | not a clean test |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | e2 | required | 1 | 73 | $39 | $167 | 0.23 | 1.99 | 1.99 | fails | fails | fails | $51 | 0.25 | $34 | no | - |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | e0 | information-weighted | 1 | 25 | $57 | $137 | 0.42 | 5.44 | 5.44 | fails | passes | fails | -$84 | -0.33 | -$57 | no | short window; the weaker merge check (7 days) |
| Gold (XAUUSDm) | matched row | `XAUUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | fwd | information | 1 | 2 | -$181 | $188 | -0.96 | -56.33 | -56.33 | fails | fails | fails | -$304 | -0.61 | -$46 | no | short window |
| BTC (BTCUSDm) | matched row | `BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | e1 | required | 1 | 101 | $120 | $50 | 2.42 | 34.82 | 34.82 | passes | passes | passes | $226 | 2.28 | $174 | yes | not a clean test |
| BTC (BTCUSDm) | matched row | `BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | e0 | information-weighted | 1 | 36 | $1 | $27 | 0.05 | -4.44 | -4.44 | fails | fails | fails | -$6 | -0.14 | -$5 | no | short window; the weaker merge check (7 days) |
| BTC (BTCUSDm) | matched row | `BTCUSDm\|4H\|ST\|ST\|LS\|F0\|X0\|S2` | fwd | information | 1 | 1 | -$30 | $30 | -1.00 | -26.15 | -26.15 | fails | fails | fails | -$109 | -0.66 | -$4 | no | short window |

Buy-and-hold beside every verdict (PREREG 7.7): 0.01 lot over the same runs. A pass is evidence of an edge over holding the market only if the row's P/DD is also above buy-and-hold's ('Edge over B&H'); otherwise the pass does not tell the two apart. The exposure-matched buy-and-hold is the row's time in the market x buy-and-hold's net.

Not examinable (3.5, 3.7; left out of the base rate): `XAUUSDm|4H|ST|ST|LO|E200|XT3|S2` on e0: not examinable (warm-up); `XAUUSDm|4H|AT|AT|LO|E200|XT2|S2` on e0: not examinable (warm-up); `XAUUSDm|4H|PS|SNP|LS|E200|XT2|S2` on e0: not examinable (warm-up); `XAUUSDm|4H|PPST|PP|LS|E200|XT3|S2` on e0: not examinable (warm-up).

## The data (PREREG 3.7, information)

The trades whose holding spans a hole longer than an hour or holds a flagged bar, and each window's figures and word without them (the row executed again with the other trades' entries only; 'same trades' checks that the other trades are unchanged):

| Champion | Window | Across a hole | Holding a flagged bar | Left out | Net without | P/DD without | Word | Word without | Same trades |
|---|---|---|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | 3 | 0 | 3 | -$7 | -0.04 | fails | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | 3 | 0 | 3 | $3 | 0.05 | fails | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | 2 | 0 | 2 | $114 | 2.47 | makes money, but no better than Supertrend | passes | yes |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | 1 | 0 | 1 | $44 | 1.43 | passes | passes | yes |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | 0 | 0 | 0 | -$96 | -0.77 | fails | fails | yes |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | 2 | 0 | 2 | -$74 | -0.40 | fails | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | 3 | 0 | 3 | $55 | 1.10 | passes | passes | yes |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | 0 | 0 | 0 | -$73 | -0.46 | fails | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | 1 | 0 | 1 | $34 | 0.85 | passes | passes | yes |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fwd | 0 | 0 | 0 | $176 | 4.35 | passes | passes | yes |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 8 | 0 | 8 | -$267 | -0.76 | fails | beats Supertrend, but loses | yes |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | 2 | 0 | 2 | $60 | 0.73 | passes | passes | yes |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | 1 | 0 | 1 | -$55 | -0.66 | fails | fails | yes |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | 2 | 0 | 2 | $18 | 2.39 | passes | passes | yes |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 1 | 0 | 1 | $21 | 0.73 | makes money, but no better than Supertrend | makes money, but no better than Supertrend | yes |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | 0 | 0 | 0 | -$2 | -0.13 | beats Supertrend, but loses | beats Supertrend, but loses | yes |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0 | 0 | 0 | $0 | - | beats Supertrend, but loses | beats Supertrend, but loses | yes |

No champion's trade holds a flagged bar.

## What an exam can show (PREREG 7.8)

The plan's expected 4H trades per symbol, from the video's pooled rates, and the standard error of the mean R per trade in `e1`:

| Script | His trades / year | dv | e1 | e2 (gold) | e0 gold / BTC | His R / trade | SE in e1, at least |
|---|---|---|---|---|---|---|---|
| ST | 47 | 276 | 101 | 88 | 35 / 29 | 0.11 | 0.15 |
| PPST | 30 | 177 | 64 | 56 | 23 / 19 | 0.23 | 0.24 |
| RMI | 28 | 167 | 61 | 53 | 21 / 18 | 0.26 | 0.27 |
| PS | 31 | 182 | 66 | 58 | 23 / 19 | 0.29 | 0.25 |
| PMAX | 21 | 125 | 46 | 40 | 16 / 13 | 0.37 | 0.34 |
| SMB | 15 | 88 | 32 | 28 | 11 / 9 | 0.47 | 0.52 |
| VST | 5 | 31 | 11 | 10 | 4 / 3 | 1.38 | 1.52 |

**The exam can catch a gross failure. It cannot rank the six, nor tell 0.1R from 0.3R.** With no edge at all a window passes about one time in four (25%), and gold's two windows together about one time in twenty (5%; 15%-26% with the video's edge). A single pass is weak evidence; the base rate's comparison of the qualifiers with the selectable rows that do not qualify is the test this exam can make.

| Champion | Window | Trades | R14 / trade | Its standard error | Thin below | Thin |
|---|---|---|---|---|---|---|
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e1 | 36 | 0.177 | 0.283 | 10.9 | no |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | e2 | 21 | -0.029 | 0.352 | 9.5 | no |
| `XAUUSDm\|4H\|ST\|ST\|LO\|E200\|XT3\|S2` | fwd | 0 | - | - | 0.2 | no |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e1 | 18 | 0.675 | 0.370 | 10.9 | no |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e2 | 6 | 0.987 | 0.641 | 9.5 | yes |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | e0 | 5 | -1.036 | 0.006 | 3.9 | no |
| `XAUUSDm\|4H\|SMB\|SMB\|LO\|ADX20\|XT2\|S2` | fwd | 0 | - | - | 0.2 | no |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e1 | 36 | -0.075 | 0.235 | 10.9 | no |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | e2 | 20 | 0.239 | 0.335 | 9.5 | no |
| `XAUUSDm\|4H\|AT\|AT\|LO\|E200\|XT2\|S2` | fwd | 0 | - | - | 0.2 | no |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e1 | 31 | -0.054 | 0.259 | 10.9 | no |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | e2 | 15 | 0.385 | 0.404 | 9.5 | no |
| `XAUUSDm\|4H\|PS\|SNP\|LS\|E200\|XT2\|S2` | fwd | 1 | 2.000 | - | 0.2 | no |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 43 | -0.101 | 0.250 | 10.9 | no |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e2 | 28 | 0.310 | 0.347 | 9.5 | no |
| `XAUUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0 | - | - | 0.2 | no |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e1 | 53 | -0.198 | 0.186 | 10.9 | no |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | e0 | 16 | 0.487 | 0.394 | 3.2 | no |
| `BTCUSDm\|4H\|PMAX\|PMAX\|LS\|F0\|XT2\|S2` | fwd | 0 | - | - | 0.2 | no |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e1 | 41 | 0.189 | 0.281 | 10.9 | no |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | e0 | 12 | 0.072 | 0.519 | 3.2 | no |
| `BTCUSDm\|4H\|PPST\|PP\|LS\|E200\|XT3\|S2` | fwd | 0 | - | - | 0.2 | no |

- Gold (XAUUSDm) e1: 0 of 5 champions pass (about 1.2 expected with no edge; void champions left out).
- Gold (XAUUSDm) e2: 4 of 5 champions pass (about 1.2 expected with no edge; void champions left out).
- Gold (XAUUSDm) e0: 0 of 1 champions pass (about 0.2 expected with no edge; void champions left out).
- Gold (XAUUSDm) fwd: 1 of 5 champions pass (about 1.2 expected with no edge; void champions left out).
- Gold (XAUUSDm) e1 and e2: 0 of 5 champions pass both (about 0.25 expected with no edge).
- BTC (BTCUSDm) e1: 0 of 2 champions pass (about 0.5 expected with no edge; void champions left out).
- BTC (BTCUSDm) e0: 1 of 2 champions pass (about 0.5 expected with no edge; void champions left out).
- BTC (BTCUSDm) fwd: 0 of 2 champions pass (about 0.5 expected with no edge; void champions left out).

## The base rate (PREREG 7.7, information)

The same legs and words for every gold and BTC row on every exam window it is examinable on (the relative leg in R14 against its matched row), the share of each word over the rows with a word there:

| Symbol | Window | Rows | N | passes | beats Supertrend, but loses | makes money, but no better than Supertrend | fails | Void |
|---|---|---|---|---|---|---|---|---|
| Gold (XAUUSDm) | e1 | all rows | 639 | 20% | 7% | 27% | 46% | 0 |
| Gold (XAUUSDm) | e1 | selectable rows | 466 | 22% | 8% | 26% | 45% | - |
| Gold (XAUUSDm) | e1 | VST information rows | 82 | 22% | 5% | 35% | 38% | - |
| Gold (XAUUSDm) | e1 | not-eligible rows | 39 | 15% | 15% | 13% | 56% | - |
| Gold (XAUUSDm) | e1 | qualifiers | 8 | 0% | 0% | 12% | 88% | - |
| Gold (XAUUSDm) | e1 | champions | 5 | 0% | 0% | 20% | 80% | - |
| Gold (XAUUSDm) | e1 | finalists | 3 | 0% | 0% | 33% | 67% | - |
| Gold (XAUUSDm) | e1 | selectable qualifiers | 8 | 0% | 0% | 12% | 88% | - |
| Gold (XAUUSDm) | e1 | selectable non-qualifiers | 458 | 22% | 8% | 26% | 44% | - |
| Gold (XAUUSDm) | e1 | buy-and-hold (its absolute leg) | 1 | 100% | 0% | 0% | 0% | - |
| Gold (XAUUSDm) | e2 | all rows | 583 | 21% | 18% | 1% | 60% | 0 |
| Gold (XAUUSDm) | e2 | selectable rows | 466 | 19% | 21% | 2% | 59% | - |
| Gold (XAUUSDm) | e2 | VST information rows | 78 | 23% | 9% | 0% | 68% | - |
| Gold (XAUUSDm) | e2 | not-eligible rows | 39 | 36% | 5% | 3% | 56% | - |
| Gold (XAUUSDm) | e2 | qualifiers | 8 | 75% | 0% | 0% | 25% | - |
| Gold (XAUUSDm) | e2 | champions | 5 | 80% | 0% | 0% | 20% | - |
| Gold (XAUUSDm) | e2 | finalists | 3 | 67% | 0% | 0% | 33% | - |
| Gold (XAUUSDm) | e2 | selectable qualifiers | 8 | 75% | 0% | 0% | 25% | - |
| Gold (XAUUSDm) | e2 | selectable non-qualifiers | 458 | 18% | 21% | 2% | 59% | - |
| Gold (XAUUSDm) | e2 | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | all rows | 382 | 19% | 36% | 1% | 44% | 0 |
| Gold (XAUUSDm) | e0 | selectable rows | 296 | 19% | 37% | 1% | 43% | - |
| Gold (XAUUSDm) | e0 | VST information rows | 46 | 20% | 41% | 0% | 39% | - |
| Gold (XAUUSDm) | e0 | not-eligible rows | 40 | 20% | 20% | 0% | 60% | - |
| Gold (XAUUSDm) | e0 | qualifiers | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | champions | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | finalists | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | selectable qualifiers | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e0 | selectable non-qualifiers | 295 | 19% | 37% | 1% | 43% | - |
| Gold (XAUUSDm) | e0 | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | fwd | all rows | 672 | 7% | 80% | 0% | 13% | 0 |
| Gold (XAUUSDm) | fwd | selectable rows | 466 | 8% | 77% | 0% | 15% | - |
| Gold (XAUUSDm) | fwd | VST information rows | 82 | 1% | 83% | 0% | 16% | - |
| Gold (XAUUSDm) | fwd | not-eligible rows | 72 | 7% | 89% | 0% | 4% | - |
| Gold (XAUUSDm) | fwd | qualifiers | 8 | 12% | 88% | 0% | 0% | - |
| Gold (XAUUSDm) | fwd | champions | 5 | 20% | 80% | 0% | 0% | - |
| Gold (XAUUSDm) | fwd | finalists | 3 | 0% | 100% | 0% | 0% | - |
| Gold (XAUUSDm) | fwd | selectable qualifiers | 8 | 12% | 88% | 0% | 0% | - |
| Gold (XAUUSDm) | fwd | selectable non-qualifiers | 458 | 8% | 76% | 0% | 15% | - |
| Gold (XAUUSDm) | fwd | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | all rows | 583 | 1% | 0% | 0% | 99% | 0 |
| Gold (XAUUSDm) | e1 and e2 | selectable rows | 466 | 2% | 0% | 0% | 98% | - |
| Gold (XAUUSDm) | e1 and e2 | VST information rows | 78 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | not-eligible rows | 39 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | qualifiers | 8 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | champions | 5 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | finalists | 3 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | selectable qualifiers | 8 | 0% | 0% | 0% | 100% | - |
| Gold (XAUUSDm) | e1 and e2 | selectable non-qualifiers | 458 | 2% | 0% | 0% | 98% | - |
| Gold (XAUUSDm) | e1 and e2 | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |
| BTC (BTCUSDm) | e1 | all rows | 565 | 46% | 6% | 30% | 17% | 0 |
| BTC (BTCUSDm) | e1 | selectable rows | 466 | 46% | 7% | 32% | 15% | - |
| BTC (BTCUSDm) | e1 | VST information rows | 56 | 48% | 0% | 9% | 43% | - |
| BTC (BTCUSDm) | e1 | not-eligible rows | 43 | 47% | 0% | 42% | 12% | - |
| BTC (BTCUSDm) | e1 | qualifiers | 6 | 0% | 0% | 17% | 83% | - |
| BTC (BTCUSDm) | e1 | champions | 2 | 0% | 0% | 50% | 50% | - |
| BTC (BTCUSDm) | e1 | finalists | 2 | 0% | 0% | 50% | 50% | - |
| BTC (BTCUSDm) | e1 | selectable qualifiers | 6 | 0% | 0% | 17% | 83% | - |
| BTC (BTCUSDm) | e1 | selectable non-qualifiers | 460 | 47% | 7% | 32% | 14% | - |
| BTC (BTCUSDm) | e1 | buy-and-hold (its absolute leg) | 1 | 100% | 0% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | all rows | 455 | 15% | 61% | 0% | 23% | 0 |
| BTC (BTCUSDm) | e0 | selectable rows | 358 | 14% | 59% | 0% | 27% | - |
| BTC (BTCUSDm) | e0 | VST information rows | 36 | 8% | 83% | 0% | 8% | - |
| BTC (BTCUSDm) | e0 | not-eligible rows | 51 | 31% | 61% | 0% | 8% | - |
| BTC (BTCUSDm) | e0 | qualifiers | 5 | 60% | 40% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | champions | 2 | 50% | 50% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | finalists | 2 | 50% | 50% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | selectable qualifiers | 4 | 50% | 50% | 0% | 0% | - |
| BTC (BTCUSDm) | e0 | selectable non-qualifiers | 354 | 14% | 59% | 0% | 27% | - |
| BTC (BTCUSDm) | e0 | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |
| BTC (BTCUSDm) | fwd | all rows | 678 | 6% | 78% | 0% | 16% | 0 |
| BTC (BTCUSDm) | fwd | selectable rows | 466 | 8% | 74% | 0% | 18% | - |
| BTC (BTCUSDm) | fwd | VST information rows | 82 | 0% | 84% | 0% | 16% | - |
| BTC (BTCUSDm) | fwd | not-eligible rows | 78 | 3% | 88% | 0% | 9% | - |
| BTC (BTCUSDm) | fwd | qualifiers | 8 | 0% | 100% | 0% | 0% | - |
| BTC (BTCUSDm) | fwd | champions | 2 | 0% | 100% | 0% | 0% | - |
| BTC (BTCUSDm) | fwd | finalists | 2 | 0% | 100% | 0% | 0% | - |
| BTC (BTCUSDm) | fwd | selectable qualifiers | 6 | 0% | 100% | 0% | 0% | - |
| BTC (BTCUSDm) | fwd | selectable non-qualifiers | 460 | 8% | 73% | 0% | 19% | - |
| BTC (BTCUSDm) | fwd | buy-and-hold (its absolute leg) | 1 | 0% | 0% | 0% | 100% | - |

**Does the selection carry out of sample?** (7.7: this comparison, not any single champion's pass, is the test.)

- Gold (XAUUSDm) e1: the selectable qualifiers pass 0% (0 of 8), the selectable rows that do not qualify 22% (101 of 458); with no edge about 25%.
- Gold (XAUUSDm) e2: the selectable qualifiers pass 75% (6 of 8), the selectable rows that do not qualify 18% (84 of 458); with no edge about 25%.
- Gold (XAUUSDm) e0: the selectable qualifiers pass 0% (0 of 1), the selectable rows that do not qualify 19% (56 of 295); with no edge about 25%.
- Gold (XAUUSDm) fwd: the selectable qualifiers pass 12% (1 of 8), the selectable rows that do not qualify 8% (38 of 458); with no edge about 25%.
- Gold (XAUUSDm) e1 and e2: the selectable qualifiers pass 0% (0 of 8), the selectable rows that do not qualify 2% (8 of 458); with no edge about 5%.
- BTC (BTCUSDm) e1: the selectable qualifiers pass 0% (0 of 6), the selectable rows that do not qualify 47% (215 of 460); with no edge about 25%.
- BTC (BTCUSDm) e0: the selectable qualifiers pass 50% (2 of 4), the selectable rows that do not qualify 14% (49 of 354); with no edge about 25%.
- BTC (BTCUSDm) fwd: the selectable qualifiers pass 0% (0 of 6), the selectable rows that do not qualify 8% (36 of 460); with no edge about 25%.

## The spread of the sealed windows (PREREG 2.4)

| Symbol | Window start | End | 4H bars | Median spread / (2 x ATR(14)) |
|---|---|---|---|---|
| XAUUSDm | 2018-11-13 | 2021-01-01 | 3,405 | 0.0234 |
| XAUUSDm | 2017-01-01 | 2018-11-13 | 2,978 | 0.0277 |
| XAUUSDm | 2016-04-01 | 2017-01-01 | 1,195 | 0.0412 |
| BTCUSDm | 2018-11-13 | 2021-01-01 | 4,679 | 0.0500 |
| BTCUSDm | 2018-04-01 | 2018-11-13 | 1,355 | 0.0605 |

## The checks before the exam (PREREG 3.3, 3.6, 7.5 item 3)

| Check | Result | Differs |
|---|---|---|
| both FINALISTS.md frozen (3.3, 3.6) | yes | - |
| FINALISTS.md's champions are the selection the frozen files give (7.4) | yes | - |
| the files FINALISTS.md records equal their sha256 (7.5 item 3) | yes | - |
| the result code is FINALISTS.md's (7.5 item 3) | yes | - |
| the versions are FINALISTS.md's (7.5 item 3) | yes | - |
| the data served to 2026-11-13 equal run_info.csv's (7.5 item 3) | yes | - |

## Files

`exam.csv`, `exam_trades.csv.gz`, `exam_buy_and_hold.csv`, `exam_runs.csv`, `exam_checks.csv`, `exam_info.csv`, `exam_spread.csv`; the base rate's `results_exam.csv`, `trades_exam_<window>.csv.gz`, `results_recheck_run.csv`, `results_recheck_cut.csv`, `base_rate.csv`. Scores carry the suffixes `_x15` (x1.5), `_x2` (x2.0) and `_x0` (gross of spread).
