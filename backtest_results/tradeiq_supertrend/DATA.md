# The data of study 4 (PREREG 2.4)

Spans, counts and checks only, written before any result (PREREG 2.4). No rule is run for this file. Before both
freezes it prints counts, dates, pass or fail and merge bars, never a value (PREREG 3.4; 11, items 9 and 10), with
the one exception the plan names: the spread diagnostic of `d`, `v` and `dv` (2.4). The tables between the
`tradeiq3_data:` markers are written by `backtesting/research/tradeiq3_data.py` and are not edited by hand; the rest
of the file is kept as it is.

    python3 -B -m backtesting.research.tradeiq3_data part1         # part 1 (9.2 step 3)
    python3 -B -m backtesting.research.tradeiq3_data part2         # part 2 (9.2 step 6), after the ports and rules
    python3 -B -m backtesting.research.tradeiq3_data examinable    # the rows' examinability again, from the CSVs

`part1` and `part2` load market data, one symbol at a time, through the agents' memory lock (PREREG 3.6). The CSV
files beside this one (`data_*.csv`) hold the same tables in full; the selection reads them.

## Part 1: spans, the data rule and the checks (PREREG 2.4, part 1)

<!-- tradeiq3_data:part1 -->
Written 2026-11-29 (UTC) by `part1` for XAUUSDm, BTCUSDm, EURUSDm, GBPUSDm, USDJPYm, USTECm, with the shim's `load3` to 2026-11-13 (exclusive; reading 13) and the store's metadata. Both freezes: no.
<!-- /tradeiq3_data:part1 -->

### The store's span per symbol

<!-- tradeiq3_data:spans -->
| Symbol | Role | Store months | First tick | Last tick (the store's metadata) | Data start read | M1 bars to the load end | First M1 bar | Load end (exclusive) |
|---|---|---|---|---|---|---|---|---|
| XAUUSDm | eligible | 131 (2016-01 .. 2026-11) | 2016-01-03 23:00:02+00:00 | 2026-11-25 23:59:59.968000+00:00 | 2016-01-01 | 3,818,086 | 2016-01-03 23:00 | 2026-11-13 00:00 |
| BTCUSDm | eligible | 107 (2018-01 .. 2026-11) | 2018-01-01 00:00:00.132000+00:00 | 2026-11-26 23:59:59.006000+00:00 | 2018-01-01 | 4,642,163 | 2018-01-01 00:00 | 2026-11-13 00:00 |
| EURUSDm | claims | 109 (2017-11 .. 2026-11) | 2017-11-01 00:00:00.012000+00:00 | 2026-11-15 23:59:53.426000+00:00 | 2017-11-01 | 3,312,958 | 2017-11-01 00:00 | 2026-11-13 00:00 |
| GBPUSDm | claims | 109 (2017-11 .. 2026-11) | 2017-11-01 00:00:00.074000+00:00 | 2026-11-15 23:59:59.828000+00:00 | 2017-11-01 | 3,332,024 | 2017-11-01 00:00 | 2026-11-13 00:00 |
| USDJPYm | claims | 109 (2017-11 .. 2026-11) | 2017-11-01 00:00:00.903000+00:00 | 2026-11-15 23:59:59.746000+00:00 | 2017-11-01 | 3,327,484 | 2017-11-01 00:00 | 2026-11-13 00:00 |
| USTECm | claims | 78 (2020-06 .. 2026-11) | 2020-06-01 00:00:00.073000+00:00 | 2026-11-13 21:54:59.935000+00:00 | 2020-06-01 | 2,196,721 | 2020-06-01 00:00 | 2026-11-13 00:00 |
| XAGUSDm | transfer | 109 (2017-11 .. 2026-11) | — | — | 2017-11-01 | — | — | — |
| AUDUSDm | transfer | 109 (2017-11 .. 2026-11) | — | — | 2017-11-01 | — | — | — |
| NZDUSDm | transfer | 109 (2017-11 .. 2026-11) | — | — | 2017-11-01 | — | — | — |
| USDCADm | transfer | 109 (2017-11 .. 2026-11) | — | — | 2017-11-01 | — | — | — |
| USDCHFm | transfer | 109 (2017-11 .. 2026-11) | — | — | 2017-11-01 | — | — | — |
| US30m | transfer | 78 (2020-06 .. 2026-11) | — | — | 2020-06-01 | — | — | — |

The transfer markets are not loaded before both freezes (3.3): they get their store months only. A last tick past 2026-11-13 comes from the store's metadata; no other field of such a month is printed (2.4).
<!-- /tradeiq3_data:spans -->

### USDJPYm's span and contract

<!-- tradeiq3_data:usdjpy -->
- Store months: 109 (2017-11 .. 2026-11); first tick 2017-11-01 00:00:00.903000+00:00; last tick 2026-11-15 23:59:59.746000+00:00.
- Data end pinned (the end of the last tick's minute, exclusive): 2026-11-16 00:00; the shim's data end is the same instant.
- M1 bars to the load end: 3,327,484.
- Contract: 100,000 units per lot, 3 digits (PS's tick 10^-3, 6.4); results in JPY (2.1).
<!-- /tradeiq3_data:usdjpy -->

### The calendar of the holes (3.7)

<!-- tradeiq3_data:calendar -->
- Gold and silver (round 2's calendar, its PREREG 4.2): the weekend from Friday 17:00 to Sunday 18:00 New York time; the daily break 17:00 to 18:00 New York from Monday to Thursday; New Year's Day, Good Friday and Christmas Day (a Saturday holiday on the Friday before, a Sunday one on the Monday after), each closed from the day before 17:00 to the day 18:00 New York. Every closure is widened by 5 minutes.
- The FX pairs: the same calendar as gold. It is wider than their own sessions (they open at 17:00 New York on Sunday), so it can hide a hole there but never makes one.
- The indices (USTECm, US30m): gold's calendar plus the US exchange holidays (Martin Luther King Day, Presidents' Day, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving), each closed as a holiday above.
- BTCUSDm: no closure; it trades every minute.
<!-- /tradeiq3_data:calendar -->

### The data rule per quarter of every exam window (3.7)

A quarter is deficient when it holds fewer than half of its expected M1 bars (the mean of the same calendar quarter
of 2019 and 2020, pro-rated by calendar days for a part quarter) or a hole longer than 24 hours. A hole is counted by
its part inside the quarter; its length is its time outside the scheduled closures.

<!-- tradeiq3_data:quarters -->
**XAUUSDm**

| Window | Quarter | Span | M1 bars | Expected | Share | Longest hole | Holes > 1 h | Holes longer than an hour | Decision |
|---|---|---|---|---|---|---|---|---|---|
| e1 | 2018-Q4 | 2018-11-13 .. 2019-01-01 | 45,559 | 47,009 | 96.9% | 11.8 h | 3 | 2018-11-22 18:01 to 2018-11-22 23:01 (3.9 h); 2018-11-23 18:46 to 2018-11-25 23:05 (3.1 h); 2018-12-24 18:00 to 2018-12-26 07:00 (11.8 h) | kept |
| e1 | 2019-Q1 | 2019-01-01 .. 2019-04-01 | 86,099 | 86,846 | 99.1% | 3.9 h | 2 | 2019-01-21 17:59 to 2019-01-21 23:01 (3.9 h); 2019-02-18 17:59 to 2019-02-18 23:01 (3.9 h) | kept |
| e1 | 2019-Q2 | 2019-04-01 .. 2019-07-01 | 87,771 | 87,786 | 100.0% | 3.9 h | 2 | 2019-04-18 20:59 to 2019-04-22 00:10 (2.1 h); 2019-05-27 16:59 to 2019-05-27 22:01 (3.9 h) | kept |
| e1 | 2019-Q3 | 2019-07-01 .. 2019-10-01 | 90,407 | 90,390 | 100.0% | 3.9 h | 2 | 2019-07-04 16:59 to 2019-07-04 22:01 (3.9 h); 2019-09-02 16:59 to 2019-09-02 22:01 (3.9 h) | kept |
| e1 | 2019-Q4 | 2019-10-01 .. 2020-01-01 | 88,061 | 88,262 | 99.8% | 10.8 h | 4 | 2019-11-28 18:00 to 2019-11-28 23:01 (3.9 h); 2019-11-29 18:45 to 2019-12-01 23:05 (3.2 h); 2019-12-24 18:00 to 2019-12-26 06:01 (10.8 h); 2019-12-31 18:00 to 2020-01-01 00:00 (3.9 h) | kept |
| e1 | 2020-Q1 | 2020-01-01 .. 2020-04-01 | 87,592 | 86,846 | 100.9% | 3.9 h | 3 | 2020-01-01 00:00 to 2020-01-02 01:00 (1.9 h); 2020-01-20 18:00 to 2020-01-20 23:05 (3.9 h); 2020-02-17 17:59 to 2020-02-17 23:01 (3.9 h) | kept |
| e1 | 2020-Q2 | 2020-04-01 .. 2020-07-01 | 87,802 | 87,786 | 100.0% | 3.9 h | 1 | 2020-05-25 17:00 to 2020-05-25 22:05 (3.9 h) | kept |
| e1 | 2020-Q3 | 2020-07-01 .. 2020-10-01 | 90,373 | 90,390 | 100.0% | 4.2 h | 2 | 2020-07-03 16:46 to 2020-07-05 22:05 (4.2 h); 2020-09-07 17:00 to 2020-09-07 22:01 (3.9 h) | kept |
| e1 | 2020-Q4 | 2020-10-01 .. 2021-01-01 | 88,464 | 88,262 | 100.2% | 3.9 h | 4 | 2020-11-26 18:00 to 2020-11-26 23:01 (3.9 h); 2020-11-27 18:45 to 2020-11-29 23:05 (3.2 h); 2020-12-24 17:59 to 2020-12-27 23:05 (3.9 h); 2020-12-31 17:59 to 2021-01-01 00:00 (3.9 h) | kept |
| e2 | 2017-Q1 | 2017-01-01 .. 2017-04-01 | 87,756 | 86,846 | 101.0% | 4.3 h | 2 | 2017-01-16 17:41 to 2017-01-16 23:00 (4.2 h); 2017-02-20 17:35 to 2017-02-20 22:59 (4.3 h) | kept |
| e2 | 2017-Q2 | 2017-04-01 .. 2017-07-01 | 88,092 | 87,786 | 100.4% | 1.9 h | 2 | 2017-05-29 17:44 to 2017-05-29 18:56 (1.2 h); 2017-05-29 19:00 to 2017-05-29 22:00 (1.9 h) | kept |
| e2 | 2017-Q3 | 2017-07-01 .. 2017-10-01 | 88,838 | 90,390 | 98.3% | 6.1 h | 3 | 2017-07-04 17:01 to 2017-07-04 22:00 (3.9 h); 2017-09-04 17:04 to 2017-09-04 22:00 (3.9 h); 2017-09-05 15:29 to 2017-09-05 22:46 (6.1 h) | kept |
| e2 | 2017-Q4 | 2017-10-01 .. 2018-01-01 | 87,196 | 88,262 | 98.8% | 6.9 h | 5 | 2017-11-03 02:25 to 2017-11-03 05:12 (2.8 h); 2017-11-23 18:54 to 2017-11-23 23:00 (3.0 h); 2017-11-24 18:46 to 2017-11-26 23:00 (3.1 h); 2017-12-05 08:59 to 2017-12-05 10:32 (1.6 h); 2017-12-22 21:59 to 2017-12-26 06:00 (6.9 h) | kept |
| e2 | 2018-Q1 | 2018-01-01 .. 2018-04-01 | 85,769 | 86,846 | 98.8% | 6.9 h | 3 | 2018-01-01 00:00 to 2018-01-02 06:00 (6.9 h); 2018-01-15 18:01 to 2018-01-15 23:01 (3.9 h); 2018-02-19 18:31 to 2018-02-19 23:01 (3.4 h) | kept |
| e2 | 2018-Q2 | 2018-04-01 .. 2018-07-01 | 88,560 | 87,786 | 100.9% | 3.9 h | 1 | 2018-05-28 17:01 to 2018-05-28 22:01 (3.9 h) | kept |
| e2 | 2018-Q3 | 2018-07-01 .. 2018-10-01 | 88,347 | 90,390 | 97.7% | 3.9 h | 2 | 2018-07-04 17:01 to 2018-07-04 22:01 (3.9 h); 2018-09-03 17:01 to 2018-09-03 22:01 (3.9 h) | kept |
| e2 | 2018-Q4 | 2018-10-01 .. 2018-11-13 | 42,390 | 41,253 | 102.8% | 1.9 h | 1 | 2018-10-26 19:03 to 2018-10-28 22:05 (1.9 h) | kept |
| e0 | 2016-Q2 | 2016-04-01 .. 2016-07-01 | 85,853 | 87,786 | 97.8% | 21.9 h | 6 | 2016-04-01 00:00 to 2016-04-01 06:52 (6.9 h); 2016-05-13 19:06 to 2016-05-15 23:00 (2.7 h); 2016-05-30 17:59 to 2016-05-30 22:00 (2.9 h); 2016-06-17 19:06 to 2016-06-19 23:00 (2.7 h); 2016-06-27 09:20 to 2016-06-28 00:00 (13.5 h); 2016-06-28 00:57 to 2016-06-29 00:00 (21.9 h) | kept |
| e0 | 2016-Q3 | 2016-07-01 .. 2016-10-01 | 89,983 | 90,390 | 99.6% | 3.9 h | 3 | 2016-07-04 17:02 to 2016-07-04 22:00 (3.9 h); 2016-07-29 17:06 to 2016-07-31 22:05 (3.8 h); 2016-09-05 18:05 to 2016-09-05 22:00 (2.8 h) | kept |
| e0 | 2016-Q4 | 2016-10-01 .. 2017-01-01 | 87,720 | 88,262 | 99.4% | 3.9 h | 2 | 2016-11-24 18:02 to 2016-11-24 23:00 (3.9 h); 2016-11-25 18:45 to 2016-11-27 22:09 (3.2 h) | kept |

**BTCUSDm**

| Window | Quarter | Span | M1 bars | Expected | Share | Longest hole | Holes > 1 h | Holes longer than an hour | Decision |
|---|---|---|---|---|---|---|---|---|---|
| e1 | 2018-Q4 | 2018-11-13 .. 2019-01-01 | 70,459 | 70,522 | 99.9% | 0.9 h | 0 | — | kept |
| e1 | 2019-Q1 | 2019-01-01 .. 2019-04-01 | 129,596 | 130,276 | 99.5% | 0.0 h | 0 | — | kept |
| e1 | 2019-Q2 | 2019-04-01 .. 2019-07-01 | 130,987 | 130,802 | 100.1% | 0.8 h | 0 | — | kept |
| e1 | 2019-Q3 | 2019-07-01 .. 2019-10-01 | 132,472 | 132,423 | 100.0% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q4 | 2019-10-01 .. 2020-01-01 | 132,467 | 132,408 | 100.0% | 0.1 h | 0 | — | kept |
| e1 | 2020-Q1 | 2020-01-01 .. 2020-04-01 | 130,957 | 130,276 | 100.5% | 1.2 h | 1 | 2020-02-24 22:50 to 2020-02-25 00:00 (1.2 h) | kept |
| e1 | 2020-Q2 | 2020-04-01 .. 2020-07-01 | 130,617 | 130,802 | 99.9% | 5.8 h | 1 | 2020-05-30 10:18 to 2020-05-30 16:04 (5.8 h) | kept |
| e1 | 2020-Q3 | 2020-07-01 .. 2020-10-01 | 132,374 | 132,423 | 100.0% | 0.6 h | 0 | — | kept |
| e1 | 2020-Q4 | 2020-10-01 .. 2021-01-01 | 132,350 | 132,408 | 100.0% | 0.3 h | 0 | — | kept |
| e0 | 2018-Q2 | 2018-04-01 .. 2018-07-01 | 130,388 | 130,802 | 99.7% | 2.0 h | 5 | 2018-04-01 07:01 to 2018-04-01 09:00 (2.0 h); 2018-04-07 07:01 to 2018-04-07 09:00 (2.0 h); 2018-04-08 07:01 to 2018-04-08 09:00 (2.0 h); 2018-04-14 07:01 to 2018-04-14 09:00 (2.0 h); 2018-04-15 07:01 to 2018-04-15 09:00 (2.0 h) | kept |
| e0 | 2018-Q3 | 2018-07-01 .. 2018-10-01 | 132,348 | 132,423 | 99.9% | 1.5 h | 1 | 2018-09-09 05:11 to 2018-09-09 06:41 (1.5 h) | kept |
| e0 | 2018-Q4 | 2018-10-01 .. 2018-11-13 | 61,503 | 61,887 | 99.4% | 5.4 h | 1 | 2018-10-26 18:36 to 2018-10-27 00:00 (5.4 h) | kept |

**EURUSDm**

| Window | Quarter | Span | M1 bars | Expected | Share | Longest hole | Holes > 1 h | Holes longer than an hour | Decision |
|---|---|---|---|---|---|---|---|---|---|
| e1 | 2018-Q4 | 2018-11-13 .. 2019-01-01 | 48,747 | 48,044 | 101.5% | 4.8 h | 1 | 2018-12-24 18:00 to 2018-12-26 00:00 (4.8 h) | kept |
| e1 | 2019-Q1 | 2019-01-01 .. 2019-04-01 | 91,082 | 89,974 | 101.2% | 0.9 h | 0 | — | kept |
| e1 | 2019-Q2 | 2019-04-01 .. 2019-07-01 | 92,824 | 92,696 | 100.1% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q3 | 2019-07-01 .. 2019-10-01 | 91,838 | 92,898 | 98.9% | 0.2 h | 0 | — | kept |
| e1 | 2019-Q4 | 2019-10-01 .. 2020-01-01 | 88,176 | 90,204 | 97.8% | 10.8 h | 2 | 2019-12-24 18:00 to 2019-12-26 06:00 (10.8 h); 2019-12-31 18:00 to 2020-01-01 00:00 (3.9 h) | kept |
| e1 | 2020-Q1 | 2020-01-01 .. 2020-04-01 | 88,867 | 89,974 | 98.8% | 1.9 h | 1 | 2020-01-01 00:00 to 2020-01-02 01:00 (1.9 h) | kept |
| e1 | 2020-Q2 | 2020-04-01 .. 2020-07-01 | 92,568 | 92,696 | 99.9% | 0.3 h | 0 | — | kept |
| e1 | 2020-Q3 | 2020-07-01 .. 2020-10-01 | 93,959 | 92,898 | 101.1% | 0.1 h | 0 | — | kept |
| e1 | 2020-Q4 | 2020-10-01 .. 2021-01-01 | 92,233 | 90,204 | 102.2% | 0.1 h | 0 | — | kept |

**GBPUSDm**

| Window | Quarter | Span | M1 bars | Expected | Share | Longest hole | Holes > 1 h | Holes longer than an hour | Decision |
|---|---|---|---|---|---|---|---|---|---|
| e1 | 2018-Q4 | 2018-11-13 .. 2019-01-01 | 48,755 | 48,950 | 99.6% | 4.8 h | 1 | 2018-12-24 18:00 to 2018-12-26 00:00 (4.8 h) | kept |
| e1 | 2019-Q1 | 2019-01-01 .. 2019-04-01 | 91,134 | 90,768 | 100.4% | 0.9 h | 0 | — | kept |
| e1 | 2019-Q2 | 2019-04-01 .. 2019-07-01 | 93,378 | 93,038 | 100.4% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q3 | 2019-07-01 .. 2019-10-01 | 93,100 | 93,680 | 99.4% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q4 | 2019-10-01 .. 2020-01-01 | 91,149 | 91,906 | 99.2% | 10.8 h | 2 | 2019-12-24 18:00 to 2019-12-26 06:00 (10.8 h); 2019-12-31 18:00 to 2020-01-01 00:00 (3.9 h) | kept |
| e1 | 2020-Q1 | 2020-01-01 .. 2020-04-01 | 90,403 | 90,768 | 99.6% | 1.9 h | 1 | 2020-01-01 00:00 to 2020-01-02 01:00 (1.9 h) | kept |
| e1 | 2020-Q2 | 2020-04-01 .. 2020-07-01 | 92,697 | 93,038 | 99.6% | 0.3 h | 0 | — | kept |
| e1 | 2020-Q3 | 2020-07-01 .. 2020-10-01 | 94,261 | 93,680 | 100.6% | 0.1 h | 0 | — | kept |
| e1 | 2020-Q4 | 2020-10-01 .. 2021-01-01 | 92,663 | 91,906 | 100.8% | 0.1 h | 0 | — | kept |

**USDJPYm**

| Window | Quarter | Span | M1 bars | Expected | Share | Longest hole | Holes > 1 h | Holes longer than an hour | Decision |
|---|---|---|---|---|---|---|---|---|---|
| e1 | 2018-Q4 | 2018-11-13 .. 2019-01-01 | 48,698 | 48,428 | 100.6% | 4.8 h | 1 | 2018-12-24 18:00 to 2018-12-26 00:00 (4.8 h) | kept |
| e1 | 2019-Q1 | 2019-01-01 .. 2019-04-01 | 91,039 | 90,926 | 100.1% | 0.9 h | 0 | — | kept |
| e1 | 2019-Q2 | 2019-04-01 .. 2019-07-01 | 93,116 | 92,889 | 100.2% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q3 | 2019-07-01 .. 2019-10-01 | 93,837 | 93,751 | 100.1% | 0.1 h | 0 | — | kept |
| e1 | 2019-Q4 | 2019-10-01 .. 2020-01-01 | 90,518 | 90,927 | 99.6% | 10.8 h | 2 | 2019-12-24 18:00 to 2019-12-26 06:00 (10.8 h); 2019-12-31 18:00 to 2020-01-01 00:00 (3.9 h) | kept |
| e1 | 2020-Q1 | 2020-01-01 .. 2020-04-01 | 90,813 | 90,926 | 99.9% | 1.9 h | 1 | 2020-01-01 00:00 to 2020-01-02 01:00 (1.9 h) | kept |
| e1 | 2020-Q2 | 2020-04-01 .. 2020-07-01 | 92,662 | 92,889 | 99.8% | 0.3 h | 0 | — | kept |
| e1 | 2020-Q3 | 2020-07-01 .. 2020-10-01 | 93,665 | 93,751 | 99.9% | 0.1 h | 0 | — | kept |
| e1 | 2020-Q4 | 2020-10-01 .. 2021-01-01 | 91,336 | 90,927 | 100.4% | 0.2 h | 0 | — | kept |
<!-- /tradeiq3_data:quarters -->

### The runs each window keeps (3.7)

Each maximal stretch of kept quarters is one continuous run that starts flat. A window is not examinable (data) when
fewer than half of its quarters are kept. The windows outside the data rule are one run each (3.1).

<!-- tradeiq3_data:runs -->
| Symbol | Window | Run | Span | First M1 bar | Quarters kept | Examinable (data) | How |
|---|---|---|---|---|---|---|---|
| XAUUSDm | d | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | v | 1 | 2024-01-01 .. 2026-11-13 | 2024-01-01 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | dv | 1 | 2021-01-01 .. 2026-11-13 | 2021-01-03 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-03 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 23:05 | — | yes | one continuous run (3.1) |
| XAUUSDm | e1 | 1 | 2018-11-13 .. 2021-01-01 | 2018-11-13 00:00 | 9 of 9 | yes | the data rule (3.7) |
| XAUUSDm | e2 | 1 | 2017-01-01 .. 2018-11-13 | 2017-01-03 00:00 | 8 of 8 | yes | the data rule (3.7) |
| XAUUSDm | e0 | 1 | 2016-04-01 .. 2017-01-01 | 2016-04-01 06:52 | 3 of 3 | yes | the data rule (3.7) |
| BTCUSDm | d | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | v | 1 | 2024-01-01 .. 2026-11-13 | 2024-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | dv | 1 | 2021-01-01 .. 2026-11-13 | 2021-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 00:00 | — | yes | one continuous run (3.1) |
| BTCUSDm | e1 | 1 | 2018-11-13 .. 2021-01-01 | 2018-11-13 00:00 | 9 of 9 | yes | the data rule (3.7) |
| BTCUSDm | e0 | 1 | 2018-04-01 .. 2018-11-13 | 2018-04-01 00:00 | 3 of 3 | yes | the data rule (3.7) |
| EURUSDm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-03 22:05 | — | yes | one continuous run (3.1) |
| EURUSDm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 22:05 | — | yes | one continuous run (3.1) |
| EURUSDm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 22:05 | — | yes | one continuous run (3.1) |
| EURUSDm | e1 | 1 | 2018-11-13 .. 2021-01-01 | 2018-11-13 00:00 | 9 of 9 | yes | the data rule (3.7) |
| GBPUSDm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-03 22:06 | — | yes | one continuous run (3.1) |
| GBPUSDm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 22:06 | — | yes | one continuous run (3.1) |
| GBPUSDm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 22:05 | — | yes | one continuous run (3.1) |
| GBPUSDm | e1 | 1 | 2018-11-13 .. 2021-01-01 | 2018-11-13 00:00 | 9 of 9 | yes | the data rule (3.7) |
| USDJPYm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-03 22:06 | — | yes | one continuous run (3.1) |
| USDJPYm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 22:06 | — | yes | one continuous run (3.1) |
| USDJPYm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 22:05 | — | yes | one continuous run (3.1) |
| USDJPYm | e1 | 1 | 2018-11-13 .. 2021-01-01 | 2018-11-13 00:00 | 9 of 9 | yes | the data rule (3.7) |
| USTECm | cw | 1 | 2021-01-01 .. 2026-11-01 | 2021-01-03 23:30 | — | yes | one continuous run (3.1) |
| USTECm | cw-a | 1 | 2021-01-01 .. 2024-01-01 | 2021-01-03 23:30 | — | yes | one continuous run (3.1) |
| USTECm | cw-b | 1 | 2024-01-01 .. 2026-11-01 | 2024-01-01 23:05 | — | yes | one continuous run (3.1) |
<!-- /tradeiq3_data:runs -->

### Holes longer than an hour (3.7)

<!-- tradeiq3_data:holes -->
**XAUUSDm**: 120 holes longer than an hour from the data start to the load end. Those that touch an exam window:

| Exam window | From | To | Length |
|---|---|---|---|
| e0 | 2016-03-25 00:01 | 2016-04-01 06:52 | 100.1 h |
| e0 | 2016-05-13 19:06 | 2016-05-15 23:00 | 2.7 h |
| e0 | 2016-05-30 17:59 | 2016-05-30 22:00 | 2.9 h |
| e0 | 2016-06-17 19:06 | 2016-06-19 23:00 | 2.7 h |
| e0 | 2016-06-27 09:20 | 2016-06-28 00:00 | 13.5 h |
| e0 | 2016-06-28 00:57 | 2016-06-29 00:00 | 21.9 h |
| e0 | 2016-07-04 17:02 | 2016-07-04 22:00 | 3.9 h |
| e0 | 2016-07-29 17:06 | 2016-07-31 22:05 | 3.8 h |
| e0 | 2016-09-05 18:05 | 2016-09-05 22:00 | 2.8 h |
| e0 | 2016-11-24 18:02 | 2016-11-24 23:00 | 3.9 h |
| e0 | 2016-11-25 18:45 | 2016-11-27 22:09 | 3.2 h |
| e2 | 2017-01-16 17:41 | 2017-01-16 23:00 | 4.2 h |
| e2 | 2017-02-20 17:35 | 2017-02-20 22:59 | 4.3 h |
| e2 | 2017-05-29 17:44 | 2017-05-29 18:56 | 1.2 h |
| e2 | 2017-05-29 19:00 | 2017-05-29 22:00 | 1.9 h |
| e2 | 2017-07-04 17:01 | 2017-07-04 22:00 | 3.9 h |
| e2 | 2017-09-04 17:04 | 2017-09-04 22:00 | 3.9 h |
| e2 | 2017-09-05 15:29 | 2017-09-05 22:46 | 6.1 h |
| e2 | 2017-11-03 02:25 | 2017-11-03 05:12 | 2.8 h |
| e2 | 2017-11-23 18:54 | 2017-11-23 23:00 | 3.0 h |
| e2 | 2017-11-24 18:46 | 2017-11-26 23:00 | 3.1 h |
| e2 | 2017-12-05 08:59 | 2017-12-05 10:32 | 1.6 h |
| e2 | 2017-12-22 21:59 | 2017-12-26 06:00 | 6.9 h |
| e2 | 2017-12-29 21:59 | 2018-01-02 06:00 | 6.9 h |
| e2 | 2018-01-15 18:01 | 2018-01-15 23:01 | 3.9 h |
| e2 | 2018-02-19 18:31 | 2018-02-19 23:01 | 3.4 h |
| e2 | 2018-05-28 17:01 | 2018-05-28 22:01 | 3.9 h |
| e2 | 2018-07-04 17:01 | 2018-07-04 22:01 | 3.9 h |
| e2 | 2018-09-03 17:01 | 2018-09-03 22:01 | 3.9 h |
| e2 | 2018-10-26 19:03 | 2018-10-28 22:05 | 1.9 h |
| e1 | 2018-11-22 18:01 | 2018-11-22 23:01 | 3.9 h |
| e1 | 2018-11-23 18:46 | 2018-11-25 23:05 | 3.1 h |
| e1 | 2018-12-24 18:00 | 2018-12-26 07:00 | 11.8 h |
| e1 | 2019-01-21 17:59 | 2019-01-21 23:01 | 3.9 h |
| e1 | 2019-02-18 17:59 | 2019-02-18 23:01 | 3.9 h |
| e1 | 2019-04-18 20:59 | 2019-04-22 00:10 | 2.1 h |
| e1 | 2019-05-27 16:59 | 2019-05-27 22:01 | 3.9 h |
| e1 | 2019-07-04 16:59 | 2019-07-04 22:01 | 3.9 h |
| e1 | 2019-09-02 16:59 | 2019-09-02 22:01 | 3.9 h |
| e1 | 2019-11-28 18:00 | 2019-11-28 23:01 | 3.9 h |
| e1 | 2019-11-29 18:45 | 2019-12-01 23:05 | 3.2 h |
| e1 | 2019-12-24 18:00 | 2019-12-26 06:01 | 10.8 h |
| e1 | 2019-12-31 18:00 | 2020-01-02 01:00 | 5.8 h |
| e1 | 2020-01-20 18:00 | 2020-01-20 23:05 | 3.9 h |
| e1 | 2020-02-17 17:59 | 2020-02-17 23:01 | 3.9 h |
| e1 | 2020-05-25 17:00 | 2020-05-25 22:05 | 3.9 h |
| e1 | 2020-07-03 16:46 | 2020-07-05 22:05 | 4.2 h |
| e1 | 2020-09-07 17:00 | 2020-09-07 22:01 | 3.9 h |
| e1 | 2020-11-26 18:00 | 2020-11-26 23:01 | 3.9 h |
| e1 | 2020-11-27 18:45 | 2020-11-29 23:05 | 3.2 h |
| e1 | 2020-12-24 17:59 | 2020-12-27 23:05 | 3.9 h |
| e1 | 2020-12-31 17:59 | 2021-01-03 23:05 | 3.9 h |

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 9, 2022: 9, 2023: 8, 2024: 20, 2025: 10, 2026: 6.

**BTCUSDm**: 65 holes longer than an hour from the data start to the load end. Those that touch an exam window:

| Exam window | From | To | Length |
|---|---|---|---|
| e0 | 2018-04-01 07:01 | 2018-04-01 09:00 | 2.0 h |
| e0 | 2018-04-07 07:01 | 2018-04-07 09:00 | 2.0 h |
| e0 | 2018-04-08 07:01 | 2018-04-08 09:00 | 2.0 h |
| e0 | 2018-04-14 07:01 | 2018-04-14 09:00 | 2.0 h |
| e0 | 2018-04-15 07:01 | 2018-04-15 09:00 | 2.0 h |
| e0 | 2018-09-09 05:11 | 2018-09-09 06:41 | 1.5 h |
| e0 | 2018-10-26 18:36 | 2018-10-27 00:00 | 5.4 h |
| e1 | 2020-02-24 22:50 | 2020-02-25 00:00 | 1.2 h |
| e1 | 2020-05-30 10:18 | 2020-05-30 16:04 | 5.8 h |

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 2, 2022: 5, 2024: 15, 2025: 4, 2026: 1.

**EURUSDm**: 24 holes longer than an hour from the data start to the load end. Those that touch an exam window:

| Exam window | From | To | Length |
|---|---|---|---|
| e1 | 2018-12-24 18:00 | 2018-12-26 00:00 | 4.8 h |
| e1 | 2019-12-24 18:00 | 2019-12-26 06:00 | 10.8 h |
| e1 | 2019-12-31 18:00 | 2020-01-02 01:00 | 5.8 h |

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 2, 2022: 1, 2024: 11, 2025: 1, 2026: 1.

**GBPUSDm**: 21 holes longer than an hour from the data start to the load end. Those that touch an exam window:

| Exam window | From | To | Length |
|---|---|---|---|
| e1 | 2018-12-24 18:00 | 2018-12-26 00:00 | 4.8 h |
| e1 | 2019-12-24 18:00 | 2019-12-26 06:00 | 10.8 h |
| e1 | 2019-12-31 18:00 | 2020-01-02 01:00 | 5.8 h |

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 2, 2022: 1, 2024: 9, 2025: 1.

**USDJPYm**: 21 holes longer than an hour from the data start to the load end. Those that touch an exam window:

| Exam window | From | To | Length |
|---|---|---|---|
| e1 | 2018-12-24 18:00 | 2018-12-26 00:00 | 4.8 h |
| e1 | 2019-12-24 18:00 | 2019-12-26 06:00 | 10.8 h |
| e1 | 2019-12-31 18:00 | 2020-01-02 01:00 | 5.8 h |

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 2, 2022: 1, 2024: 10, 2025: 1.

**USTECm**: 763 holes longer than an hour from the data start to the load end.

Inside 2021-01-01 .. 2026-11-13, by year (the dates are in `holes.csv`): 2021: 243, 2022: 246, 2023: 107, 2024: 8, 2025: 6, 2026: 6.
<!-- /tradeiq3_data:holes -->

### Closed bars at each window's start and each run's start (3.5, Part 1)

<!-- tradeiq3_data:bars -->
| Symbol | Window | At | Instant | 1H bars | 4H bars | 1D bars |
|---|---|---|---|---|---|---|
| XAUUSDm | e1 | window start | 2018-11-13 | 16,801 | 4,523 | 732 |
| XAUUSDm | e2 | window start | 2017-01-01 | 5,766 | 1,545 | 251 |
| XAUUSDm | e0 | window start | 2016-04-01 | 1,324 | 350 | 57 |
| BTCUSDm | e1 | window start | 2018-11-13 | 7,545 | 1,895 | 316 |
| BTCUSDm | e0 | window start | 2018-04-01 | 2,131 | 540 | 90 |
| EURUSDm | e1 | window start | 2018-11-13 | 6,403 | 1,651 | 267 |
| GBPUSDm | e1 | window start | 2018-11-13 | 6,403 | 1,651 | 267 |
| USDJPYm | e1 | window start | 2018-11-13 | 6,405 | 1,652 | 267 |
<!-- /tradeiq3_data:bars -->

### Zero-volume runs of 10 or more bars (3.5, Part 3)

<!-- tradeiq3_data:zero -->
| Symbol | TF | Volume | From (first bar's open) | To (last bar's close) | Bars | Holds a day's first bar |
|---|---|---|---|---|---|---|
| BTCUSDm | 1H | Binance BTCUSDT | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | yes |
| BTCUSDm | 1H | Binance BTCUSDT | 2018-06-26 02:00 | 2018-06-26 12:00 | 10 | no |
| BTCUSDm | 1H | Binance BTCUSDT | 2019-05-15 03:00 | 2019-05-15 13:00 | 10 | no |

No run of 10 or more zero-volume bars: XAUUSDm, EURUSDm, GBPUSDm, USDJPYm, USTECm (every timeframe and source).

BTC's runs of Exness 1H bars without a Binance kline (volume 0; 2.3): 27 runs, 120 hours; 3 of ten hours or more; 1 holding a 00:00 UTC hour.

| From | To | Hours | Holds 00:00 UTC |
|---|---|---|---|
| 2018-01-04 04:00 | 2018-01-04 05:00 | 1 | no |
| 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | yes |
| 2018-06-26 02:00 | 2018-06-26 12:00 | 10 | no |
| 2018-06-27 13:00 | 2018-06-27 14:00 | 1 | no |
| 2018-07-04 01:00 | 2018-07-04 08:00 | 7 | no |
| 2018-10-19 06:00 | 2018-10-19 09:00 | 3 | no |
| 2018-11-14 02:00 | 2018-11-14 09:00 | 7 | no |
| 2019-03-12 02:00 | 2019-03-12 08:00 | 6 | no |
| 2019-05-15 03:00 | 2019-05-15 13:00 | 10 | no |
| 2019-08-15 02:00 | 2019-08-15 10:00 | 8 | no |
| 2019-11-13 02:00 | 2019-11-13 04:00 | 2 | no |
| 2019-11-25 02:00 | 2019-11-25 04:00 | 2 | no |
| 2020-02-09 02:00 | 2020-02-09 03:00 | 1 | no |
| 2020-02-19 12:00 | 2020-02-19 17:00 | 5 | no |
| 2020-03-04 10:00 | 2020-03-04 11:00 | 1 | no |
| 2020-04-25 02:00 | 2020-04-25 04:00 | 2 | no |
| 2020-06-28 02:00 | 2020-06-28 05:00 | 3 | no |
| 2020-11-30 06:00 | 2020-11-30 07:00 | 1 | no |
| 2020-12-21 15:00 | 2020-12-21 18:00 | 3 | no |
| 2020-12-25 02:00 | 2020-12-25 03:00 | 1 | no |
| 2021-02-11 04:00 | 2021-02-11 05:00 | 1 | no |
| 2021-03-06 02:00 | 2021-03-06 03:00 | 1 | no |
| 2021-04-20 02:00 | 2021-04-20 04:00 | 2 | no |
| 2021-04-25 05:00 | 2021-04-25 08:00 | 3 | no |
| 2021-08-13 02:00 | 2021-08-13 06:00 | 4 | no |
| 2021-09-29 07:00 | 2021-09-29 09:00 | 2 | no |
| 2023-03-24 13:00 | 2023-03-24 14:00 | 1 | no |
<!-- /tradeiq3_data:zero -->

### Flagged bars (3.7)

Bars whose bid high or low lies 3% or more from the previous M1 close on the FX pairs, 6% or more on gold, silver and
the indices, 10% or more on BTC. They are kept as stored.

<!-- tradeiq3_data:flagged -->
**XAUUSDm**: none.

**BTCUSDm**: 1.

| M1 bar (UTC) | Windows that hold it |
|---|---|
| 2020-03-13 02:31 | e1 |

**EURUSDm**: none.

**GBPUSDm**: none.

**USDJPYm**: 1.

| M1 bar (UTC) | Windows that hold it |
|---|---|
| 2019-04-15 06:28 | e1 |

**USTECm**: none.
<!-- /tradeiq3_data:flagged -->

### The Binance 1h kline check (2.3)

<!-- tradeiq3_data:binance -->
| Item | Result |
|---|---|
| span (the Exness 1H bars) | 2018-01-01 00:00:00+00:00 .. 2026-11-13 00:00:00+00:00 |
| klines' last day (2.3) | 2026-11-26 |
| Binance hours | 77,592 |
| Exness 1H bars | 77,495 |
| Exness 1H bars matched by a kline of the same open time | 77,375 |
| Exness 1H bars without a kline (volume 0) | 120 |
| gaps in the Binance series | 27 |
| hours missing in those gaps | 120 |
| the largest gap | 32 h |
| klines off the whole hour (floored to it) | 43 |
| Exness hours at or after 2026-11-13 without a kline | 0 |
| open times increasing | pass |
| correlation of 1H closes above 0.999 | pass |
| lag 0 the best for 1H log returns (of -2 .. +2 h) | pass |
| correlation of 1H closes above 0.999 in 2018 | pass |
| correlation of 1H closes above 0.999 in 2019 | pass |
| correlation of 1H closes above 0.999 in 2020 | pass |
| correlation of 1H closes above 0.999 in 2021 | pass |
| correlation of 1H closes above 0.999 in 2022 | pass |
| correlation of 1H closes above 0.999 in 2023 | pass |
| correlation of 1H closes above 0.999 in 2024 | pass |
| correlation of 1H closes above 0.999 in 2025 | pass |
| correlation of 1H closes above 0.999 in 2026 | pass |
| the check (2.3) | pass |

Counts and pass or fail only: the correlations are values of bars outside `dv` (3.4).
<!-- /tradeiq3_data:binance -->

### The spread diagnostic on `d`, `v` and `dv` (2.4)

The median spread as a share of 2 × ATR(14) on 4H bars. On `e0`, `e1` and `e2` it is printed only after both
freezes, with the exam (3.4).

<!-- tradeiq3_data:spread -->
| Symbol | Window | TF | Bars | Median spread / (2 × ATR(14)) |
|---|---|---|---|---|
| XAUUSDm | d | 4H | 4,782 | 1.30% |
| XAUUSDm | v | 4H | 4,587 | 0.47% |
| XAUUSDm | dv | 4H | 9,369 | 0.97% |
| BTCUSDm | d | 4H | 6,562 | 2.91% |
| BTCUSDm | v | 4H | 6,254 | 0.97% |
| BTCUSDm | dv | 4H | 12,816 | 1.99% |
<!-- /tradeiq3_data:spread -->

## Part 2: first valid bars, merge checks and examinability (PREREG 2.4, part 2)

<!-- tradeiq3_data:part2 -->
Written 2026-11-29 (UTC) by `part2` for XAUUSDm, BTCUSDm, EURUSDm, GBPUSDm, USDJPYm, USTECm: the series every row of the grid and its matched Supertrend row read, on the reconciled ports and the rule modules' computations (C.reads_of, C.series_values).
<!-- /tradeiq3_data:part2 -->

### First valid bars F and W (3.5, Part 1)

<!-- tradeiq3_data:series -->
F is not given where the series' outputs hold no first valid bar (the table's W applies; reading 7).

**XAUUSDm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 1H | — | 13 | 2016-01-04 12:00 | 76 | 76 | no |
| ATR(14) | 4H | — | 13 | 2016-01-06 00:00 | 76 | 76 | no |
| ATR(14) | 1D | — | 13 | 2016-01-21 00:00 | 76 | 76 | no |
| ST (10, 3) | 1H | — | 9 | 2016-01-04 08:00 | 53 | 53 | yes |
| ST (10, 3) | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| ST (10, 3) | 1D | — | 9 | 2016-01-15 00:00 | 53 | 53 | yes |
| ST-PINE | 1H | — | 9 | 2016-01-04 08:00 | 53 | 53 | yes |
| ST-PINE | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| ST-PINE | 1D | — | 9 | 2016-01-15 00:00 | 53 | 53 | yes |
| PPST | 1H | — | 11 | 2016-01-04 10:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| PPST | 1D | — | 9 | 2016-01-15 00:00 | 53 | 53 | yes |
| PMAX | 1H | — | 9 | 2016-01-04 08:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| PMAX | 1D | — | 9 | 2016-01-15 00:00 | 53 | 53 | yes |
| RMI | 1H | auto | 14 | 2016-01-04 13:00 | 77 | 77 | yes |
| RMI | 4H | auto | 14 | 2016-01-06 04:00 | 77 | 77 | yes |
| RMI | 1D | auto | 14 | 2016-01-22 00:00 | 77 | 77 | yes |
| RMI-R | 1H | — | 14 | 2016-01-04 13:00 | 77 | 77 | yes |
| RMI-R | 4H | — | 14 | 2016-01-06 04:00 | 77 | 77 | yes |
| RMI-R | 1D | — | 14 | 2016-01-22 00:00 | 77 | 77 | yes |
| PS labels | 1H | auto | 165 | 2016-01-12 22:00 | 165 | 165 | yes |
| PS labels | 4H | auto | 267 | 2016-03-07 12:00 | 267 | 267 | yes |
| PS labels | 1D | auto | 267 | 2017-01-25 00:00 | 267 | 267 | yes |
| SNP-X | 1H | — | 1 | 2016-01-04 00:00 | 49 | 49 | no |
| SNP-X | 4H | — | 1 | 2016-01-04 00:00 | 79 | 79 | no |
| SNP-X | 1D | — | 1 | 2016-01-05 00:00 | 79 | 79 | no |
| SMB | 1H | — | 50 | 2016-01-06 01:00 | 50 | 50 | yes |
| SMB | 4H | — | 50 | 2016-01-14 00:00 | 50 | 50 | yes |
| SMB | 1D | — | 50 | 2016-03-16 00:00 | 50 | 50 | yes |
| SMB-CH | 1H | — | 51 | 2016-01-06 02:00 | 51 | 51 | no |
| SMB-CH | 4H | — | 51 | 2016-01-14 04:00 | 51 | 51 | no |
| SMB-CH | 1D | — | 51 | 2016-03-17 00:00 | 51 | 51 | no |
| VST | 1H | auto | not given | — | 117 | 117 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| VST | 1D | auto | not given | — | 117 | 117 | yes |
| VS-H | 1H | — | not given | — | 117 | 117 | yes |
| VS-H | 4H | — | not given | — | 117 | 117 | yes |
| VS-H | 1D | — | not given | — | 117 | 117 | yes |
| AT | 1H | auto | 14 | 2016-01-04 13:00 | 17 | 17 | yes |
| AT | 4H | auto | 14 | 2016-01-06 04:00 | 17 | 17 | yes |
| AT | 1D | auto | 14 | 2016-01-22 00:00 | 17 | 17 | yes |
| AT-C | 1H | auto | not given | — | 18 | 18 | yes |
| AT-C | 4H | auto | not given | — | 18 | 18 | yes |
| AT-C | 1D | auto | not given | — | 18 | 18 | yes |
| AT-R | 1H | — | not given | — | 77 | 77 | yes |
| AT-R | 4H | — | not given | — | 77 | 77 | yes |
| AT-R | 1D | — | not given | — | 77 | 77 | yes |
| HMA(200) | 4H | — | 212 | 2016-02-23 16:00 | 212 | 212 | no |
| EMA(200) | 1H | — | 0 | 2016-01-03 23:00 | 461 | 461 | no |
| EMA(200) | 4H | — | 0 | 2016-01-03 20:00 | 461 | 461 | no |
| EMA(200) | 1D | — | 0 | 2016-01-03 00:00 | 461 | 461 | no |
| SMA(200) | 1H | — | 199 | 2016-01-14 08:00 | 199 | 199 | no |
| SMA(200) | 4H | — | 199 | 2016-02-19 16:00 | 199 | 199 | no |
| SMA(200) | 1D | — | 199 | 2016-10-19 00:00 | 199 | 199 | no |
| ADX(14, 14) | 1H | — | 27 | 2016-01-05 02:00 | 90 | 90 | no |
| ADX(14, 14) | 4H | — | 27 | 2016-01-08 08:00 | 90 | 90 | no |
| ADX(14, 14) | 1D | — | 27 | 2016-02-12 00:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2016-01-03 00:00 | 116 | 116 | no |
| the slope of that EMA(50) | 1D | — | 1 | 2016-01-05 00:00 | 117 | 117 | no |
| RSI(14) | 1H | — | 14 | 2016-01-04 13:00 | 77 | 77 | no |
| RSI(14) | 4H | — | 14 | 2016-01-06 04:00 | 77 | 77 | no |
| RSI(14) | 1D | — | 14 | 2016-01-22 00:00 | 77 | 77 | no |
| SMA(20) of volume | 1H | auto | 19 | 2016-01-04 18:00 | 20 | 20 | no |
| SMA(20) of volume | 4H | auto | 19 | 2016-01-07 00:00 | 20 | 20 | no |
| SMA(20) of volume | 1D | auto | 19 | 2016-02-02 00:00 | 20 | 20 | no |
| study 2's ribbon | 1D | — | 33 | 2016-02-21 00:00 | 76 | 76 | yes |
| study 2's dashboard | 4H | — | 1,630 | 2017-01-20 20:00 | F | 1,630 | yes |
| study 2's Heikin Ashi | 4H | — | not given | — | 7 | 7 | yes |
| PPST (PP-TIE-L) | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| PPST (PP-TIE-R) | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| PPST (PP-TIE-B) | 4H | — | 9 | 2016-01-05 08:00 | 53 | 53 | yes |
| PS labels (SNP-A) | 1H | auto | 165 | 2016-01-12 22:00 | 165 | 165 | yes |
| PS labels (SNP-A) | 4H | auto | 267 | 2016-03-07 12:00 | 267 | 267 | yes |
| PS labels (SNP-A) | 1D | auto | 267 | 2017-01-25 00:00 | 267 | 267 | yes |
| PS labels (SNP-AA) | 1H | auto | 165 | 2016-01-12 22:00 | 165 | 165 | yes |
| PS labels (SNP-AA) | 4H | auto | 267 | 2016-03-07 12:00 | 267 | 267 | yes |
| PS labels (SNP-AA) | 1D | auto | 267 | 2017-01-25 00:00 | 267 | 267 | yes |
| PS labels (SNP-V1) | 4H | auto | 267 | 2016-03-07 12:00 | 267 | 267 | yes |
| PS labels (SNP-2020) | 4H | auto | 6,326 | 2020-01-02 00:00 | 267 | 6,326 | yes |
| PS labels (SNP-NY) | 4H | auto | 267 | 2016-03-07 12:00 | 267 | 267 | yes |
| AT-ALT | 4H | auto | 14 | 2016-01-06 04:00 | 17 | 17 | yes |

**BTCUSDm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 1H | — | 13 | 2018-01-01 13:00 | 76 | 76 | no |
| ATR(14) | 4H | — | 13 | 2018-01-03 04:00 | 76 | 76 | no |
| ATR(14) | 1D | — | 13 | 2018-01-14 00:00 | 76 | 76 | no |
| ST (10, 3) | 1H | — | 9 | 2018-01-01 09:00 | 53 | 53 | yes |
| ST (10, 3) | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| ST (10, 3) | 1D | — | 9 | 2018-01-10 00:00 | 53 | 53 | yes |
| ST-PINE | 1H | — | 9 | 2018-01-01 09:00 | 53 | 53 | yes |
| ST-PINE | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| ST-PINE | 1D | — | 9 | 2018-01-10 00:00 | 53 | 53 | yes |
| PPST | 1H | — | 9 | 2018-01-01 09:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| PPST | 1D | — | 9 | 2018-01-10 00:00 | 53 | 53 | yes |
| PMAX | 1H | — | 9 | 2018-01-01 09:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| PMAX | 1D | — | 9 | 2018-01-10 00:00 | 53 | 53 | yes |
| RMI | 1H | auto | 14 | 2018-01-01 14:00 | 77 | 77 | yes |
| RMI | 4H | auto | 14 | 2018-01-03 08:00 | 77 | 77 | yes |
| RMI | 4H | tick | 14 | 2018-01-03 08:00 | 77 | 77 | yes |
| RMI | 1D | auto | 14 | 2018-01-15 00:00 | 77 | 77 | yes |
| RMI-R | 1H | — | 14 | 2018-01-01 14:00 | 77 | 77 | yes |
| RMI-R | 4H | — | 14 | 2018-01-03 08:00 | 77 | 77 | yes |
| RMI-R | 1D | — | 14 | 2018-01-15 00:00 | 77 | 77 | yes |
| PS labels | 1H | auto | 165 | 2018-01-07 23:00 | 165 | 165 | yes |
| PS labels | 4H | auto | 267 | 2018-02-14 12:00 | 267 | 267 | yes |
| PS labels | 4H | tick | 267 | 2018-02-14 12:00 | 267 | 267 | yes |
| PS labels | 1D | auto | 267 | 2018-09-25 00:00 | 267 | 267 | yes |
| SNP-X | 1H | — | 1 | 2018-01-01 01:00 | 49 | 49 | no |
| SNP-X | 4H | — | 1 | 2018-01-01 04:00 | 79 | 79 | no |
| SNP-X | 1D | — | 1 | 2018-01-02 00:00 | 79 | 79 | no |
| SMB | 1H | — | 50 | 2018-01-03 02:00 | 50 | 50 | yes |
| SMB | 4H | — | 50 | 2018-01-09 08:00 | 50 | 50 | yes |
| SMB | 1D | — | 50 | 2018-02-20 00:00 | 50 | 50 | yes |
| SMB-CH | 1H | — | 51 | 2018-01-03 03:00 | 51 | 51 | no |
| SMB-CH | 4H | — | 51 | 2018-01-09 12:00 | 51 | 51 | no |
| SMB-CH | 1D | — | 51 | 2018-02-21 00:00 | 51 | 51 | no |
| VST | 1H | auto | not given | — | 117 | 117 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| VST | 4H | tick | not given | — | 117 | 117 | yes |
| VST | 1D | auto | not given | — | 117 | 117 | yes |
| VS-H | 1H | — | not given | — | 117 | 117 | yes |
| VS-H | 4H | — | not given | — | 117 | 117 | yes |
| VS-H | 1D | — | not given | — | 117 | 117 | yes |
| AT | 1H | auto | 14 | 2018-01-01 14:00 | 17 | 17 | yes |
| AT | 4H | auto | 14 | 2018-01-03 08:00 | 17 | 17 | yes |
| AT | 4H | tick | 14 | 2018-01-03 08:00 | 17 | 17 | yes |
| AT | 1D | auto | 14 | 2018-01-15 00:00 | 17 | 17 | yes |
| AT-C | 1H | auto | not given | — | 18 | 18 | yes |
| AT-C | 4H | auto | not given | — | 18 | 18 | yes |
| AT-C | 1D | auto | not given | — | 18 | 18 | yes |
| AT-R | 1H | — | not given | — | 77 | 77 | yes |
| AT-R | 4H | — | not given | — | 77 | 77 | yes |
| AT-R | 1D | — | not given | — | 77 | 77 | yes |
| HMA(200) | 4H | — | 212 | 2018-02-05 08:00 | 212 | 212 | no |
| EMA(200) | 1H | — | 0 | 2018-01-01 00:00 | 461 | 461 | no |
| EMA(200) | 4H | — | 0 | 2018-01-01 00:00 | 461 | 461 | no |
| EMA(200) | 1D | — | 0 | 2018-01-01 00:00 | 461 | 461 | no |
| SMA(200) | 1H | — | 199 | 2018-01-09 09:00 | 199 | 199 | no |
| SMA(200) | 4H | — | 199 | 2018-02-03 04:00 | 199 | 199 | no |
| SMA(200) | 1D | — | 199 | 2018-07-19 00:00 | 199 | 199 | no |
| ADX(14, 14) | 1H | — | 27 | 2018-01-02 03:00 | 90 | 90 | no |
| ADX(14, 14) | 4H | — | 27 | 2018-01-05 12:00 | 90 | 90 | no |
| ADX(14, 14) | 1D | — | 27 | 2018-01-28 00:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2018-01-01 00:00 | 116 | 116 | no |
| the slope of that EMA(50) | 1D | — | 1 | 2018-01-02 00:00 | 117 | 117 | no |
| RSI(14) | 1H | — | 14 | 2018-01-01 14:00 | 77 | 77 | no |
| RSI(14) | 4H | — | 14 | 2018-01-03 08:00 | 77 | 77 | no |
| RSI(14) | 1D | — | 14 | 2018-01-15 00:00 | 77 | 77 | no |
| SMA(20) of volume | 1H | auto | 19 | 2018-01-01 19:00 | 20 | 20 | no |
| SMA(20) of volume | 4H | auto | 19 | 2018-01-04 04:00 | 20 | 20 | no |
| SMA(20) of volume | 1D | auto | 19 | 2018-01-20 00:00 | 20 | 20 | no |
| study 2's ribbon | 1D | — | 33 | 2018-02-03 00:00 | 76 | 76 | yes |
| study 2's dashboard | 4H | — | 1,469 | 2018-09-02 20:00 | F | 1,469 | yes |
| study 2's Heikin Ashi | 4H | — | not given | — | 7 | 7 | yes |
| PPST (PP-TIE-L) | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| PPST (PP-TIE-R) | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| PPST (PP-TIE-B) | 4H | — | 9 | 2018-01-02 12:00 | 53 | 53 | yes |
| PS labels (SNP-A) | 1H | auto | 165 | 2018-01-07 23:00 | 165 | 165 | yes |
| PS labels (SNP-A) | 4H | auto | 267 | 2018-02-14 12:00 | 267 | 267 | yes |
| PS labels (SNP-A) | 1D | auto | 267 | 2018-09-25 00:00 | 267 | 267 | yes |
| PS labels (SNP-AA) | 1H | auto | 165 | 2018-01-07 23:00 | 165 | 165 | yes |
| PS labels (SNP-AA) | 4H | auto | 267 | 2018-02-14 12:00 | 267 | 267 | yes |
| PS labels (SNP-AA) | 1D | auto | 267 | 2018-09-25 00:00 | 267 | 267 | yes |
| PS labels (SNP-V1) | 4H | auto | 267 | 2018-02-14 12:00 | 267 | 267 | yes |
| PS labels (SNP-2020) | 4H | auto | 4,379 | 2020-01-01 00:00 | 267 | 4,379 | yes |
| AT-ALT | 4H | auto | 14 | 2018-01-03 08:00 | 17 | 17 | yes |

**EURUSDm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | 13 | 2017-11-03 04:00 | 76 | 76 | no |
| ST (10, 3) | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| RMI | 4H | auto | 14 | 2017-11-03 08:00 | 77 | 77 | yes |
| PS labels | 4H | auto | 267 | 2018-01-03 16:00 | 267 | 267 | yes |
| SMB | 4H | — | 50 | 2017-11-13 00:00 | 50 | 50 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| EMA(200) | 4H | — | 0 | 2017-11-01 00:00 | 461 | 461 | no |
| ADX(14, 14) | 4H | — | 27 | 2017-11-07 08:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2017-11-01 00:00 | 116 | 116 | no |

**GBPUSDm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | 13 | 2017-11-03 04:00 | 76 | 76 | no |
| ST (10, 3) | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| RMI | 4H | auto | 14 | 2017-11-03 08:00 | 77 | 77 | yes |
| PS labels | 4H | auto | 267 | 2018-01-03 16:00 | 267 | 267 | yes |
| SMB | 4H | — | 50 | 2017-11-13 00:00 | 50 | 50 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| EMA(200) | 4H | — | 0 | 2017-11-01 00:00 | 461 | 461 | no |
| ADX(14, 14) | 4H | — | 27 | 2017-11-07 08:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2017-11-01 00:00 | 116 | 116 | no |

**USDJPYm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | 13 | 2017-11-03 04:00 | 76 | 76 | no |
| ST (10, 3) | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2017-11-02 12:00 | 53 | 53 | yes |
| RMI | 4H | auto | 14 | 2017-11-03 08:00 | 77 | 77 | yes |
| PS labels | 4H | auto | 267 | 2018-01-03 16:00 | 267 | 267 | yes |
| SMB | 4H | — | 50 | 2017-11-13 00:00 | 50 | 50 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| EMA(200) | 4H | — | 0 | 2017-11-01 00:00 | 461 | 461 | no |
| ADX(14, 14) | 4H | — | 27 | 2017-11-07 08:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2017-11-01 00:00 | 116 | 116 | no |

**USTECm**

| Series | TF | Volume | F (bar) | F (opens) | W (3.5's table) | W applied | Merge check |
|---|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | 13 | 2020-06-03 04:00 | 76 | 76 | no |
| ST (10, 3) | 4H | — | 9 | 2020-06-02 12:00 | 53 | 53 | yes |
| PPST | 4H | — | 9 | 2020-06-02 12:00 | 53 | 53 | yes |
| PMAX | 4H | — | 9 | 2020-06-02 12:00 | 53 | 53 | yes |
| RMI | 4H | auto | 14 | 2020-06-03 08:00 | 77 | 77 | yes |
| PS labels | 4H | auto | 267 | 2020-07-31 12:00 | 267 | 267 | yes |
| SMB | 4H | — | 50 | 2020-06-11 08:00 | 50 | 50 | yes |
| VST | 4H | auto | not given | — | 117 | 117 | yes |
| EMA(200) | 4H | — | 0 | 2020-06-01 00:00 | 461 | 461 | no |
| ADX(14, 14) | 4H | — | 27 | 2020-06-05 12:00 | 90 | 90 | no |
| EMA(50) of 1D | 1D | — | 0 | 2020-06-01 00:00 | 116 | 116 | no |
<!-- /tradeiq3_data:series -->

### The merge checks (3.5, Part 2)

Run A from the data start, run B from the first bar of the timeframe that opens at or after the data start plus 182
days (where that bar opens before the window's first run starts) and plus 7 days. On `e0` only 7 days fits, the
weaker check. The merge bar is the first bar from which A and B agree on every later bar; no value is printed.

<!-- tradeiq3_data:merge -->
An empty cell: the check does not apply there (182 days does not fit).

**XAUUSDm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | d | v | dv | cw | cw-a | cw-b | e1 | e2 | e0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-04 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-11 22:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| ST (10, 3) | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-20 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| ST (10, 3) | 1D | — | 182 days | 2016-07-05 00:00 | 2016-07-17 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-27 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-05 17:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-11 19:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-06 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 1D | — | 182 days | 2016-07-05 00:00 | 2016-10-05 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 1D | — | 7 days | 2016-01-12 00:00 | 2016-02-07 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-04 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-11 08:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 1D | — | 182 days | 2016-07-05 00:00 | 2016-07-17 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-27 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-04 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-12 11:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-12 20:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-27 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 1D | — | 182 days | 2016-07-05 00:00 | 2016-07-17 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-27 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-05 17:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-11 19:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-13 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 1D | auto | 182 days | 2016-07-05 00:00 | 2016-10-04 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-03-17 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-05 01:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI-R | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-12 13:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI-R | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-20 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 1D | — | 182 days | 2016-07-05 00:00 | 2016-10-04 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| RMI-R | 1D | — | 7 days | 2016-01-12 00:00 | 2016-02-24 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-13 10:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-19 11:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-08-16 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 1D | auto | 182 days | 2016-07-05 00:00 | 2017-05-25 00:00 | pass | pass | pass | pass | pass | pass | pass | fail |  |
| PS labels | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| SMB | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-14 17:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 4H | — | 182 days | 2016-07-04 00:00 | 2016-08-24 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| SMB | 4H | — | 7 days | 2016-01-11 00:00 | 2016-03-03 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 1D | — | 182 days | 2016-07-05 00:00 | 2017-04-11 00:00 | pass | pass | pass | pass | pass | pass | pass | fail |  |
| SMB | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-12 01:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-11 23:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-08-01 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-02-08 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 1D | auto | 182 days | 2016-07-05 00:00 | 2016-10-18 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-06-24 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | fail |
| VS-H | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-11 04:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-12 03:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| VS-H | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-15 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 4H | — | 7 days | 2016-01-11 00:00 | 2016-02-08 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| VS-H | 1D | — | 182 days | 2016-07-05 00:00 | 2016-10-13 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 1D | — | 7 days | 2016-01-12 00:00 | 2016-06-24 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | fail |
| AT | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-05 18:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-14 17:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-22 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-02-15 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 1D | auto | 182 days | 2016-07-05 00:00 | 2016-09-01 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-02-03 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-05 19:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-14 18:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-22 04:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-02-15 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 1D | auto | 182 days | 2016-07-05 00:00 | 2016-09-02 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 1H | — | 182 days | 2016-07-03 23:00 | 2016-07-05 18:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 1H | — | 7 days | 2016-01-10 23:00 | 2016-01-14 17:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 4H | — | 7 days | 2016-01-11 00:00 | 2016-02-15 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 1D | — | 182 days | 2016-07-05 00:00 | 2016-09-01 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| study 2's ribbon | 1D | — | 182 days | 2016-07-05 00:00 | 2016-08-24 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| study 2's ribbon | 1D | — | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| study 2's dashboard | 4H | — | 182 days | 2016-07-04 00:00 | 2018-05-18 20:00 | pass | pass | pass | pass | pass | pass | pass | fail |  |
| study 2's dashboard | 4H | — | 7 days | 2016-01-11 00:00 | 2016-04-07 20:00 | pass | pass | pass | pass | pass | pass | pass | pass | fail |
| study 2's Heikin Ashi | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-04 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| study 2's Heikin Ashi | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-L) | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-L) | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-R) | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-R) | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-B) | 4H | — | 182 days | 2016-07-04 00:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-B) | 4H | — | 7 days | 2016-01-11 00:00 | 2016-01-12 16:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-05 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-13 17:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-04 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 1D | auto | 182 days | 2016-07-05 00:00 | 2016-07-05 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 1H | auto | 182 days | 2016-07-03 23:00 | 2016-07-06 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-AA) | 1H | auto | 7 days | 2016-01-10 23:00 | 2016-01-19 08:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-08-16 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-AA) | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 1D | auto | 182 days | 2016-07-05 00:00 | 2017-05-25 00:00 | pass | pass | pass | pass | pass | pass | pass | fail |  |
| PS labels (SNP-AA) | 1D | auto | 7 days | 2016-01-12 00:00 | 2016-01-12 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-V1) | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-09-02 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-V1) | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-2020) | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-04 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-2020) | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-NY) | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-08-16 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-NY) | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-01-11 00:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-ALT | 4H | auto | 182 days | 2016-07-04 00:00 | 2016-07-22 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |  |
| AT-ALT | 4H | auto | 7 days | 2016-01-11 00:00 | 2016-02-15 12:00 | pass | pass | pass | pass | pass | pass | pass | pass | pass |

**BTCUSDm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | d | v | dv | cw | cw-a | cw-b | e1 | e0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-02 09:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| ST (10, 3) | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| ST (10, 3) | 1D | — | 182 days | 2018-07-02 00:00 | 2018-07-18 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST (10, 3) | 1D | — | 7 days | 2018-01-08 00:00 | 2018-02-06 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-02 14:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 09:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-10 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-09 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| ST-PINE | 1D | — | 182 days | 2018-07-02 00:00 | 2018-07-11 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| ST-PINE | 1D | — | 7 days | 2018-01-08 00:00 | 2018-01-17 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-02 09:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST | 1D | — | 182 days | 2018-07-02 00:00 | 2018-07-18 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST | 1D | — | 7 days | 2018-01-08 00:00 | 2018-02-06 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-02 09:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-09 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 20:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PMAX | 1D | — | 182 days | 2018-07-02 00:00 | 2018-07-24 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PMAX | 1D | — | 7 days | 2018-01-08 00:00 | 2018-03-27 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-03 07:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-04 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-10 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 4H | tick | 182 days | 2018-07-02 00:00 | 2018-07-11 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 4H | tick | 7 days | 2018-01-08 00:00 | 2018-01-17 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI | 1D | auto | 182 days | 2018-07-02 00:00 | 2018-07-19 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-02-06 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-04 14:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI-R | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 15:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-04 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| RMI-R | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 20:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| RMI-R | 1D | — | 182 days | 2018-07-02 00:00 | 2018-11-15 00:00 | pass | pass | pass | pass | pass | pass | fail |  |
| RMI-R | 1D | — | 7 days | 2018-01-08 00:00 | 2018-02-06 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-07 14:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-14 10:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-08-14 04:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 4H | tick | 182 days | 2018-07-02 00:00 | 2018-07-24 08:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels | 4H | tick | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels | 1D | auto | 182 days | 2018-07-02 00:00 | 2019-04-03 00:00 | pass | pass | pass | pass | pass | pass | fail |  |
| PS labels | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-10 09:00 | pass | pass | pass | pass | pass | pass | pass |  |
| SMB | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 01:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-17 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| SMB | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-31 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| SMB | 1D | — | 182 days | 2018-07-02 00:00 | 2018-11-14 00:00 | pass | pass | pass | pass | pass | pass | fail |  |
| SMB | 1D | — | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-06 02:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-20 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-10 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 4H | tick | 182 days | 2018-07-02 00:00 | 2018-07-20 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 4H | tick | 7 days | 2018-01-08 00:00 | 2018-01-10 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VST | 1D | auto | 182 days | 2018-07-02 00:00 | 2018-08-11 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VST | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-20 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VS-H | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-06 02:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 12:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VS-H | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-20 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-10 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| VS-H | 1D | — | 182 days | 2018-07-02 00:00 | 2018-08-11 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| VS-H | 1D | — | 7 days | 2018-01-08 00:00 | 2018-01-20 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-04 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-09 23:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-10 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-16 04:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 4H | tick | 182 days | 2018-07-02 00:00 | 2018-07-10 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 4H | tick | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT | 1D | auto | 182 days | 2018-07-02 00:00 | 2018-08-06 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-22 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-04 01:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-10 20:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-C | 1D | auto | 182 days | 2018-07-02 00:00 | 2018-08-07 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-C | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 1H | — | 182 days | 2018-07-02 00:00 | 2018-07-04 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 1H | — | 7 days | 2018-01-08 00:00 | 2018-01-11 05:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-10 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-R | 1D | — | 182 days | 2018-07-02 00:00 | 2018-08-06 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-R | 1D | — | 7 days | 2018-01-08 00:00 | 2018-03-10 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| study 2's ribbon | 1D | — | 182 days | 2018-07-02 00:00 | 2018-08-07 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| study 2's ribbon | 1D | — | 7 days | 2018-01-08 00:00 | 2018-02-16 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| study 2's dashboard | 4H | — | 182 days | 2018-07-02 00:00 | 2019-06-13 20:00 | pass | pass | pass | pass | pass | pass | fail |  |
| study 2's dashboard | 4H | — | 7 days | 2018-01-08 00:00 | 2018-02-24 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| study 2's Heikin Ashi | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-02 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| study 2's Heikin Ashi | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-L) | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-L) | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-R) | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-R) | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PPST (PP-TIE-B) | 4H | — | 182 days | 2018-07-02 00:00 | 2018-07-03 12:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PPST (PP-TIE-B) | 4H | — | 7 days | 2018-01-08 00:00 | 2018-01-16 08:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-03 23:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-11 04:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-23 04:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-A) | 1D | auto | 182 days | 2018-07-02 00:00 | 2018-07-02 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-A) | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 1H | auto | 182 days | 2018-07-02 00:00 | 2018-07-07 14:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-AA) | 1H | auto | 7 days | 2018-01-08 00:00 | 2018-01-14 05:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-08-13 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-AA) | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-AA) | 1D | auto | 182 days | 2018-07-02 00:00 | 2019-02-19 00:00 | pass | pass | pass | pass | pass | pass | fail |  |
| PS labels (SNP-AA) | 1D | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-V1) | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-08-13 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-V1) | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| PS labels (SNP-2020) | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-02 00:00 | pass | pass | pass | pass | pass | pass | pass |  |
| PS labels (SNP-2020) | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-08 00:00 | pass | pass | pass | pass | pass | pass | pass | pass |
| AT-ALT | 4H | auto | 182 days | 2018-07-02 00:00 | 2018-07-10 16:00 | pass | pass | pass | pass | pass | pass | pass |  |
| AT-ALT | 4H | auto | 7 days | 2018-01-08 00:00 | 2018-01-16 04:00 | pass | pass | pass | pass | pass | pass | pass | pass |

**EURUSDm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-08 12:00 | pass | pass | pass | pass |
| ST (10, 3) | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-10 16:00 | pass | pass | pass | pass |
| PPST | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-08 12:00 | pass | pass | pass | pass |
| PPST | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-10 16:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-09 20:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-09 12:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-11 12:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-12 20:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-08-14 20:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-08 00:00 | pass | pass | pass | pass |
| SMB | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-15 20:00 | pass | pass | pass | pass |
| SMB | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-08 00:00 | pass | pass | pass | pass |
| VST | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-04 00:00 | pass | pass | pass | pass |
| VST | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-12-03 20:00 | pass | pass | pass | pass |

**GBPUSDm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-16 12:00 | pass | pass | pass | pass |
| ST (10, 3) | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-17 00:00 | pass | pass | pass | pass |
| PPST | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-10 16:00 | pass | pass | pass | pass |
| PPST | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-10 16:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-21 12:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-09 12:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-21 08:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-17 00:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-02 00:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-08 00:00 | pass | pass | pass | pass |
| SMB | 4H | — | 182 days | 2018-05-02 00:00 | 2018-06-19 04:00 | pass | pass | pass | pass |
| SMB | 4H | — | 7 days | 2017-11-08 00:00 | 2018-01-02 08:00 | pass | pass | pass | pass |
| VST | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-04 00:00 | pass | pass | pass | pass |
| VST | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-12-03 20:00 | pass | pass | pass | pass |

**USDJPYm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-09 08:00 | pass | pass | pass | pass |
| ST (10, 3) | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-15 08:00 | pass | pass | pass | pass |
| PPST | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-10 08:00 | pass | pass | pass | pass |
| PPST | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-15 12:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2018-05-02 00:00 | 2018-05-15 20:00 | pass | pass | pass | pass |
| PMAX | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-17 12:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-15 12:00 | pass | pass | pass | pass |
| RMI | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-22 16:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-06-21 04:00 | pass | pass | pass | pass |
| PS labels | 4H | auto | 7 days | 2017-11-08 00:00 | 2018-01-26 20:00 | pass | pass | pass | pass |
| SMB | 4H | — | 182 days | 2018-05-02 00:00 | 2018-07-03 04:00 | pass | pass | pass | pass |
| SMB | 4H | — | 7 days | 2017-11-08 00:00 | 2017-11-08 00:00 | pass | pass | pass | pass |
| VST | 4H | auto | 182 days | 2018-05-02 00:00 | 2018-05-25 04:00 | pass | pass | pass | pass |
| VST | 4H | auto | 7 days | 2017-11-08 00:00 | 2017-11-10 00:00 | pass | pass | pass | pass |

**USTECm**

| Series | TF | Volume | Run B from | B's first bar | Merge bar | cw | cw-a | cw-b |
|---|---|---|---|---|---|---|---|---|
| ST (10, 3) | 4H | — | 182 days | 2020-11-30 00:00 | 2020-12-01 12:00 | pass | pass | pass |
| ST (10, 3) | 4H | — | 7 days | 2020-06-08 00:00 | 2020-06-09 12:00 | pass | pass | pass |
| PPST | 4H | — | 182 days | 2020-11-30 00:00 | 2020-12-01 12:00 | pass | pass | pass |
| PPST | 4H | — | 7 days | 2020-06-08 00:00 | 2020-06-09 12:00 | pass | pass | pass |
| PMAX | 4H | — | 182 days | 2020-11-30 00:00 | 2020-12-01 12:00 | pass | pass | pass |
| PMAX | 4H | — | 7 days | 2020-06-08 00:00 | 2020-06-12 12:00 | pass | pass | pass |
| RMI | 4H | auto | 182 days | 2020-11-30 00:00 | 2020-12-03 00:00 | pass | pass | pass |
| RMI | 4H | auto | 7 days | 2020-06-08 00:00 | 2020-06-15 04:00 | pass | pass | pass |
| PS labels | 4H | auto | 182 days | 2020-11-30 00:00 | 2021-01-25 16:00 | fail | fail | pass |
| PS labels | 4H | auto | 7 days | 2020-06-08 00:00 | 2020-06-08 00:00 | pass | pass | pass |
| SMB | 4H | — | 182 days | 2020-11-30 00:00 | 2020-12-16 16:00 | pass | pass | pass |
| SMB | 4H | — | 7 days | 2020-06-08 00:00 | 2020-07-02 04:00 | pass | pass | pass |
| VST | 4H | auto | 182 days | 2020-11-30 00:00 | 2020-12-24 00:00 | pass | pass | pass |
| VST | 4H | auto | 7 days | 2020-06-08 00:00 | 2020-07-02 12:00 | pass | pass | pass |
<!-- /tradeiq3_data:merge -->

### Zero volume per series (3.5, Part 3)

<!-- tradeiq3_data:zero-series -->
The zero-volume runs each series counts (3.5 Part 3), and run B after each:

| Symbol | Series | TF | Volume | Run from | Run to | Bars | Run B from | Merge bar |
|---|---|---|---|---|---|---|---|---|
| BTCUSDm | RMI | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-12 08:00 |
| BTCUSDm | PS labels | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-15 19:00 |
| BTCUSDm | PS labels | 4H | auto | 2018-02-08 04:00 | 2018-02-09 08:00 | 7 | 2018-02-09 08:00 | 2018-04-09 16:00 |
| BTCUSDm | VST | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-14 02:00 |
| BTCUSDm | VST | 1H | auto | 2018-06-26 02:00 | 2018-06-26 12:00 | 10 | 2018-06-26 12:00 | 2018-07-01 03:00 |
| BTCUSDm | VST | 1H | auto | 2019-05-15 03:00 | 2019-05-15 13:00 | 10 | 2019-05-15 13:00 | 2019-05-20 04:00 |
| BTCUSDm | AT | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-10 16:00 |
| BTCUSDm | AT-C | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-10 17:00 |
| BTCUSDm | SMA(20) of volume | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-10 04:00 |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-12 00:00 |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | 2018-02-08 04:00 | 2018-02-09 08:00 | 7 | 2018-02-09 08:00 | 2018-03-12 16:00 |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | 2018-02-08 01:00 | 2018-02-09 09:00 | 32 | 2018-02-09 09:00 | 2018-02-13 09:00 |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | 2018-02-08 04:00 | 2018-02-09 08:00 | 7 | 2018-02-09 08:00 | 2018-04-09 16:00 |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | 2018-02-08 04:00 | 2018-02-09 08:00 | 7 | 2018-02-09 08:00 | 2018-03-12 16:00 |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | 2018-02-08 04:00 | 2018-02-09 08:00 | 7 | 2018-02-09 08:00 | 2018-02-09 08:00 |

Where they lie, per window (a run inside the span makes the series "not examinable (data)" there; each run before it gets a merge check from the bar after it):

| Symbol | Series | TF | Volume | Window | Zero volume | Merge checks after the runs before the span |
|---|---|---|---|---|---|---|
| BTCUSDm | RMI | 1H | auto | d | before the span | pass |
| BTCUSDm | RMI | 1H | auto | v | before the span | pass |
| BTCUSDm | RMI | 1H | auto | dv | before the span | pass |
| BTCUSDm | RMI | 1H | auto | cw | before the span | pass |
| BTCUSDm | RMI | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | RMI | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | RMI | 1H | auto | e1 | before the span | pass |
| BTCUSDm | RMI | 1H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | d | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | v | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | dv | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | cw | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels | 1H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | d | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | v | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | dv | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | cw | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels | 4H | auto | e0 | before the span | fail |
| BTCUSDm | VST | 1H | auto | d | before the span | pass |
| BTCUSDm | VST | 1H | auto | v | before the span | pass |
| BTCUSDm | VST | 1H | auto | dv | before the span | pass |
| BTCUSDm | VST | 1H | auto | cw | before the span | pass |
| BTCUSDm | VST | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | VST | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | VST | 1H | auto | e1 | inside the span | pass |
| BTCUSDm | VST | 1H | auto | e0 | inside the span | pass |
| BTCUSDm | AT | 1H | auto | d | before the span | pass |
| BTCUSDm | AT | 1H | auto | v | before the span | pass |
| BTCUSDm | AT | 1H | auto | dv | before the span | pass |
| BTCUSDm | AT | 1H | auto | cw | before the span | pass |
| BTCUSDm | AT | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | AT | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | AT | 1H | auto | e1 | before the span | pass |
| BTCUSDm | AT | 1H | auto | e0 | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | d | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | v | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | dv | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | cw | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | e1 | before the span | pass |
| BTCUSDm | AT-C | 1H | auto | e0 | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | d | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | v | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | dv | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | cw | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | e1 | before the span | pass |
| BTCUSDm | SMA(20) of volume | 1H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 1H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels (SNP-A) | 4H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 1H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels (SNP-AA) | 4H | auto | e0 | before the span | fail |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | e1 | before the span | pass |
| BTCUSDm | PS labels (SNP-V1) | 4H | auto | e0 | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | d | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | v | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | dv | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | cw | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | cw-a | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | cw-b | before the span | pass |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | e1 | inside the span | — |
| BTCUSDm | PS labels (SNP-2020) | 4H | auto | e0 | inside the span | — |
<!-- /tradeiq3_data:zero-series -->

### Examinability per series and window

<!-- tradeiq3_data:examinable -->
**XAUUSDm**

| Series | TF | Volume | d | v | dv | cw | cw-a | cw-b | e1 | e2 | e0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ATR(14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ATR(14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ATR(14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| ST (10, 3) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ST (10, 3) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| RMI-R | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI-R | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI-R | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| PS labels | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels | 1D | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| SNP-X | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SNP-X | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SNP-X | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| SMB | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | yes |
| SMB-CH | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB-CH | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB-CH | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| VS-H | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| VS-H | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| VS-H | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| AT | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| HMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(200) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| EMA(200) | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| SMA(200) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(200) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| ADX(14, 14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| ADX(14, 14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| EMA(50) of 1D | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| the slope of that EMA(50) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| RSI(14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RSI(14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| RSI(14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| SMA(20) of volume | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(20) of volume | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(20) of volume | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| study 2's ribbon | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| study 2's dashboard | 4H | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| study 2's Heikin Ashi | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-L) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-R) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-B) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 1D | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| PS labels (SNP-AA) | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-AA) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-AA) | 1D | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| PS labels (SNP-V1) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-2020) | 4H | auto | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) | no (warm-up) |
| PS labels (SNP-NY) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-ALT | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes | yes |

Why:

| Series | TF | Volume | Window | Reason |
|---|---|---|---|---|
| ATR(14) | 1D | — | e0 | 57 closed bars, W 76 |
| RMI | 1D | auto | e0 | 57 closed bars, W 77 |
| RMI-R | 1D | — | e0 | 57 closed bars, W 77 |
| PS labels | 1D | auto | e2 | 251 closed bars, W 267; the merge check from the data start plus 182 days fails |
| PS labels | 1D | auto | e0 | 57 closed bars, W 267 |
| SNP-X | 1D | — | e0 | 57 closed bars, W 79 |
| SMB | 1D | — | e2 | the merge check from the data start plus 182 days fails |
| VST | 1D | auto | e0 | 57 closed bars, W 117; the merge check from the data start plus 7 days fails |
| VS-H | 1D | — | e0 | 57 closed bars, W 117; the merge check from the data start plus 7 days fails |
| AT-R | 1D | — | e0 | 57 closed bars, W 77 |
| EMA(200) | 4H | — | e0 | 350 closed bars, W 461 |
| EMA(200) | 1D | — | e2 | 251 closed bars, W 461 |
| EMA(200) | 1D | — | e0 | 57 closed bars, W 461 |
| SMA(200) | 1D | — | e0 | 57 closed bars, W 199 |
| ADX(14, 14) | 1D | — | e0 | 57 closed bars, W 90 |
| EMA(50) of 1D | 1D | — | e0 | 57 closed bars, W 116 |
| the slope of that EMA(50) | 1D | — | e0 | 57 closed bars, W 117 |
| RSI(14) | 1D | — | e0 | 57 closed bars, W 77 |
| study 2's ribbon | 1D | — | e0 | 57 closed bars, W 76 |
| study 2's dashboard | 4H | — | e2 | 1,545 closed bars, W 1,630; the merge check from the data start plus 182 days fails |
| study 2's dashboard | 4H | — | e0 | 350 closed bars, W 1,630; the merge check from the data start plus 7 days fails |
| PS labels (SNP-A) | 1D | auto | e2 | 251 closed bars, W 267 |
| PS labels (SNP-A) | 1D | auto | e0 | 57 closed bars, W 267 |
| PS labels (SNP-AA) | 1D | auto | e2 | 251 closed bars, W 267; the merge check from the data start plus 182 days fails |
| PS labels (SNP-AA) | 1D | auto | e0 | 57 closed bars, W 267 |
| PS labels (SNP-2020) | 4H | auto | e1 | 4,523 closed bars, W 6,326 |
| PS labels (SNP-2020) | 4H | auto | e2 | 1,545 closed bars, W 6,326 |
| PS labels (SNP-2020) | 4H | auto | e0 | 350 closed bars, W 6,326 |

**BTCUSDm**

| Series | TF | Volume | d | v | dv | cw | cw-a | cw-b | e1 | e0 |
|---|---|---|---|---|---|---|---|---|---|---|
| ATR(14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ATR(14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ATR(14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST (10, 3) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST (10, 3) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ST-PINE | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PMAX | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 4H | tick | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI-R | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI-R | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| RMI-R | 1D | — | yes | yes | yes | yes | yes | yes | no (warm-up) | yes |
| PS labels | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels | 4H | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| PS labels | 4H | tick | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels | 1D | auto | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| SNP-X | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SNP-X | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SNP-X | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB | 1D | — | yes | yes | yes | yes | yes | yes | no (warm-up) | yes |
| SMB-CH | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB-CH | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMB-CH | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 1H | auto | yes | yes | yes | yes | yes | yes | no (data) | no (data) |
| VST | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 4H | tick | yes | yes | yes | yes | yes | yes | yes | yes |
| VST | 1D | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| VS-H | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| VS-H | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| VS-H | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| AT | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT | 4H | tick | yes | yes | yes | yes | yes | yes | yes | yes |
| AT | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-C | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| AT-R | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| HMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(200) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(200) | 1D | — | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| SMA(200) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(200) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(200) | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| ADX(14, 14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| ADX(14, 14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| EMA(50) of 1D | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| the slope of that EMA(50) | 1D | — | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| RSI(14) | 1H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| RSI(14) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| RSI(14) | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(20) of volume | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(20) of volume | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| SMA(20) of volume | 1D | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| study 2's ribbon | 1D | — | yes | yes | yes | yes | yes | yes | yes | yes |
| study 2's dashboard | 4H | — | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| study 2's Heikin Ashi | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-L) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-R) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PPST (PP-TIE-B) | 4H | — | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-A) | 1D | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| PS labels (SNP-AA) | 1H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-AA) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | no (warm-up) |
| PS labels (SNP-AA) | 1D | auto | yes | yes | yes | yes | yes | yes | no (warm-up) | no (warm-up) |
| PS labels (SNP-V1) | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |
| PS labels (SNP-2020) | 4H | auto | yes | yes | yes | yes | yes | yes | no (data) | no (data) |
| AT-ALT | 4H | auto | yes | yes | yes | yes | yes | yes | yes | yes |

Why:

| Series | TF | Volume | Window | Reason |
|---|---|---|---|---|
| RMI-R | 1D | — | e1 | the merge check from the data start plus 182 days fails |
| PS labels | 4H | auto | e0 | the merge check after the zero-volume run from 2018-02-08 04:00 fails |
| PS labels | 1D | auto | e1 | the merge check from the data start plus 182 days fails |
| PS labels | 1D | auto | e0 | 90 closed bars, W 267 |
| SMB | 1D | — | e1 | the merge check from the data start plus 182 days fails |
| VST | 1H | auto | e1 | a zero-volume run inside the span (2019-05-15 03:00 to 2019-05-15 13:00) |
| VST | 1H | auto | e0 | a zero-volume run inside the span (2018-06-26 02:00 to 2018-06-26 12:00) |
| VST | 1D | auto | e0 | 90 closed bars, W 117 |
| VS-H | 1D | — | e0 | 90 closed bars, W 117 |
| EMA(200) | 1D | — | e1 | 316 closed bars, W 461 |
| EMA(200) | 1D | — | e0 | 90 closed bars, W 461 |
| SMA(200) | 1D | — | e0 | 90 closed bars, W 199 |
| EMA(50) of 1D | 1D | — | e0 | 90 closed bars, W 116 |
| the slope of that EMA(50) | 1D | — | e0 | 90 closed bars, W 117 |
| study 2's dashboard | 4H | — | e1 | the merge check from the data start plus 182 days fails |
| study 2's dashboard | 4H | — | e0 | 540 closed bars, W 1,469 |
| PS labels (SNP-A) | 1D | auto | e0 | 90 closed bars, W 267 |
| PS labels (SNP-AA) | 4H | auto | e0 | the merge check after the zero-volume run from 2018-02-08 04:00 fails |
| PS labels (SNP-AA) | 1D | auto | e1 | the merge check from the data start plus 182 days fails |
| PS labels (SNP-AA) | 1D | auto | e0 | 90 closed bars, W 267 |
| PS labels (SNP-2020) | 4H | auto | e1 | 1,895 closed bars, W 4,379; a zero-volume run inside the span (2018-02-08 04:00 to 2018-02-09 08:00) |
| PS labels (SNP-2020) | 4H | auto | e0 | 540 closed bars, W 4,379; a zero-volume run inside the span (2018-02-08 04:00 to 2018-02-09 08:00) |

**EURUSDm**

| Series | TF | Volume | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | yes | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes | yes |
| PS labels | 4H | auto | yes | yes | yes | yes |
| SMB | 4H | — | yes | yes | yes | yes |
| VST | 4H | auto | yes | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes | yes |
| EMA(50) of 1D | 1D | — | yes | yes | yes | yes |

**GBPUSDm**

| Series | TF | Volume | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | yes | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes | yes |
| PS labels | 4H | auto | yes | yes | yes | yes |
| SMB | 4H | — | yes | yes | yes | yes |
| VST | 4H | auto | yes | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes | yes |
| EMA(50) of 1D | 1D | — | yes | yes | yes | yes |

**USDJPYm**

| Series | TF | Volume | cw | cw-a | cw-b | e1 |
|---|---|---|---|---|---|---|
| ATR(14) | 4H | — | yes | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes | yes |
| PS labels | 4H | auto | yes | yes | yes | yes |
| SMB | 4H | — | yes | yes | yes | yes |
| VST | 4H | auto | yes | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes | yes |
| EMA(50) of 1D | 1D | — | yes | yes | yes | yes |

**USTECm**

| Series | TF | Volume | cw | cw-a | cw-b |
|---|---|---|---|---|---|
| ATR(14) | 4H | — | yes | yes | yes |
| ST (10, 3) | 4H | — | yes | yes | yes |
| PPST | 4H | — | yes | yes | yes |
| PMAX | 4H | — | yes | yes | yes |
| RMI | 4H | auto | yes | yes | yes |
| PS labels | 4H | auto | no (warm-up) | no (warm-up) | yes |
| SMB | 4H | — | yes | yes | yes |
| VST | 4H | auto | yes | yes | yes |
| EMA(200) | 4H | — | yes | yes | yes |
| ADX(14, 14) | 4H | — | yes | yes | yes |
| EMA(50) of 1D | 1D | — | yes | yes | yes |

Why:

| Series | TF | Volume | Window | Reason |
|---|---|---|---|---|
| PS labels | 4H | auto | cw | the merge check from the data start plus 182 days fails |
| PS labels | 4H | auto | cw-a | the merge check from the data start plus 182 days fails |
<!-- /tradeiq3_data:examinable -->

### Examinability of the rows and the counts of 6.12

<!-- tradeiq3_data:rows -->
| Family | Gold rows | Gold selectable | Gold not examinable | BTC rows | BTC selectable | BTC not examinable | VST information: rows; examinable gold / BTC | Not eligible (gold / BTC) |
|---|---|---|---|---|---|---|---|---|
| ST | 76 | 68 | 6 | 76 | 68 | 6 | 0; 0 / 0 | 2 / 2 |
| PPST | 73 | 62 | 6 | 73 | 62 | 6 | 0; 0 / 0 | 5 / 5 |
| RMI | 69 | 66 | 2 | 71 | **64** (plan 66) | **4** (plan 2) | 0; 0 / 0 | 1 / 3 |
| PS | 82 | 58 | 16 | 82 | **60** (plan 72) | **14** (plan 2) | 0; 0 / 0 | 8 / 8 |
| PMAX | 76 | 62 | 6 | 76 | 62 | 6 | 0; 0 / 0 | 8 / 8 |
| SMB | 71 | **54** (plan 66) | **14** (plan 2) | 71 | **54** (plan 66) | **14** (plan 2) | 0; 0 / 0 | 3 / 3 |
| VST | 90 | 0 | **0** (plan —) | 92 | 0 | **0** (plan —) | 80; 76 / 54 | 10 / 12 |
| AT | 76 | 70 | 2 | 78 | 70 | 2 | 0; 0 / 0 | 4 / 6 |
| COMBO | 59 | 26 | 0 | 59 | 26 | 0 | 2; 2 / 2 | 31 / 31 |
| Total | 672 | **466** (plan 478) | **52** (plan 40) | 678 | **466** (plan 492) | **52** (plan 26) | 82; 78 / 56 | 72 / 78 |

**The counts differ from 6.12** (in bold, the plan's in brackets): the rule decides, and the difference is logged in DEVIATIONS.md before `grid` (2.4 part 2). The claim markets' rows: 56 (6.12: 56).

The eligible rows that are not examinable on a required window (7.2):

| Row | Not examinable on |
|---|---|
| `XAUUSDm|1D|ST|ST|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|ST|ST|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|ST|ST|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|ST|ST|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|ST|ST|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|ST|ST|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PPST|PP|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PPST|PP|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|PPST|PP|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|PPST|PP|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|PPST|PP|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|PPST|PP|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|RMI|RMI|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|RMI|RMI|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LS|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LS|F1|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LS|ADX20|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LS|D50|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LO|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LO|F1|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LO|ADX20|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP|LO|D50|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-M|LS|F0|XP|SP` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-M|LO|F0|XP|SP` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-A|LS|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-A|LO|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-AA|LS|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PS|SNP-AA|LO|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PMAX|PMAX|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|PMAX|PMAX|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|PMAX|PMAX|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1H|PMAX|PMAX|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|PMAX|PMAX|LS|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|4H|PMAX|PMAX|LO|E200-1D|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|F1|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|ADX20|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|D50|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|F0|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|F1|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|ADX20|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|D50|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB-X1|LS|F0|XP|SP` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB-X1|LO|F0|XP|SP` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LS|VOL|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|SMB|SMB|LO|VOL|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|AT|AT|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|AT|AT|LO|E200|X0|S2` | e2 (warm-up) |
| `BTCUSDm|1D|ST|ST|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|ST|ST|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|ST|ST|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|ST|ST|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|ST|ST|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|ST|ST|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PPST|PP|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PPST|PP|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|PPST|PP|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|PPST|PP|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|PPST|PP|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|PPST|PP|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|RMI|RMI|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|RMI|RMI|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|RMI|RMI-R|LS|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|RMI|RMI-R|LO|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LS|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LS|F1|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LS|ADX20|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LS|D50|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LO|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LO|F1|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LO|ADX20|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP|LO|D50|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP-M|LS|F0|XP|SP` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP-M|LO|F0|XP|SP` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP-AA|LS|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PS|SNP-AA|LO|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PMAX|PMAX|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|PMAX|PMAX|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|PMAX|PMAX|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|PMAX|PMAX|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|PMAX|PMAX|LS|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|4H|PMAX|PMAX|LO|E200-1D|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|F1|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|ADX20|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|D50|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|F0|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|F1|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|ADX20|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|D50|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB-X1|LS|F0|XP|SP` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB-X1|LO|F0|XP|SP` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LS|VOL|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|SMB|SMB|LO|VOL|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|AT|AT|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|AT|AT|LO|E200|X0|S2` | e1 (warm-up) |

The VST information rows that are not examinable on a required window:

| Row | Not examinable on |
|---|---|
| `XAUUSDm|1D|VST|VS-T|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|VST|VS-T|LO|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|VST|VS-F|LS|E200|X0|S2` | e2 (warm-up) |
| `XAUUSDm|1D|VST|VS-F|LO|E200|X0|S2` | e2 (warm-up) |
| `BTCUSDm|1H|VST|VS-T|LS|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|E200|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|F1|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|F2-4H|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|ADX20|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|D50|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LS|STH|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|E200|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|F1|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|F2-4H|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|ADX20|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|D50|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-T|LO|STH|X0|S2` | e1 (data) |
| `BTCUSDm|1D|VST|VS-T|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|VST|VS-T|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|VST|VS-C|LS|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-C|LO|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-F|LS|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-F|LO|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-F|LS|E200|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-F|LO|E200|X0|S2` | e1 (data) |
| `BTCUSDm|1D|VST|VS-F|LS|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1D|VST|VS-F|LO|E200|X0|S2` | e1 (warm-up) |
| `BTCUSDm|1H|VST|VS-G|LS|F0|X0|S2` | e1 (data) |
| `BTCUSDm|1H|VST|VS-G|LO|F0|X0|S2` | e1 (data) |

No row is not examinable (data) on `d`, `v` or `dv` (3.5 Part 3).
<!-- /tradeiq3_data:rows -->
