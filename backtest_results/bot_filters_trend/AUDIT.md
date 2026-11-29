# Entry filters on the bots' designs, round 2 (the Supertrend family): the audit of the selection

Written 29 Nov 2026, 13:06 IST (07:36 UTC), on `backtest_hedging` at d43085b, before the freeze.

Selection sha256: 92c75fc0236c616f3c777dd1b062209e31a119b64eaa5f5fd130b1effed8cd59

That is the sha256 of `selection_draft.csv`, which `python3 -B -m backtesting.research.bot_filters2 select` wrote and
printed. It was recomputed from the file for this audit, and it matches. `freeze` builds the same table again from the
result files, writes it as `selection.csv`, and refuses unless this file names its sha256 (PREREG 6; DEVIATIONS,
reading 20). If the selection changes before the freeze, its sha256 changes and `freeze` refuses: the new selection
must then be audited again.

The plan is the frozen `PREREG.md`, whose sha256 matches `PREREG.md.sha256`:
cf11fb564cacb03b39de259656297e0dff259548f3ce963573513b99942a5eb7. The selection is its section 5 (the score and
"better": round 1's PREREG 5, unchanged) and its section 6 (round 1's candidates, confirmation and finalists,
restricted to eligible variants). The result files are the ones committed at d43085b; none has changed since.

## Verdict

Both audits agree with `selection_draft.csv` on every one of the seven bases: the same candidates in the same order,
the same Development and confirmed scores (up to the draft's rounding), the same "better" verdicts, and the same
finalists in the same order. The two audits also agree with each other. Neither found a difference.

## The two audits

Two auditors worked separately. Each read the result files only (`dev_<base>.csv`, `confirm_<base>.csv` and
`eligible.csv`), loaded no market data, ran none of `select`, `freeze` or `exam`, and wrote nothing to the
repository. Their scripts and outputs were kept outside the repository.

**Audit A: new code, from the plans' text.** A script written from round 1's and round 2's PREREG only. It did not
import or read `bot_filters.py` or `bot_filters2.py`.

- The yardstick (round 1's PREREG 5): a period's value is the mean net of its quarters (4, 4, 4, 6 and 5 quarters).
  The score is the mean of the five period values, divided by the larger of the worst-quarter drawdown % and 1. A
  period is up when its value is above 0. The 5-year row is not scored.
- "Better": a strictly higher score than the base's, at least the base's periods up, a mean of at least 90% of the
  base's (with round 1's 1e-9 margin), no quarter wiped, and a worst drawdown of at most 50%.
- Eligibility: singles and exits from `eligible.csv`. A pair is eligible when both its members are, and the periods
  on which both are warm still meet the minimums: at least 2 on T0, 5 of 9 on T1 and, on gold, 4 of 8 on T2.
- Stage 2 (PREREG 3.3): the three best eligible singles above the base (by score, then mean, then id) and every pair
  among them, compared with the pair rows in the files. The candidates: the three best "better" eligible variants.
- The confirmation: per quarter, the median over seeds 1-8 of net and of drawdown, then the same yardstick and
  "better" against the raw-tick base. The finalists: up to two confirmed candidates by confirmed score; on the
  Turtle, which has no confirmation, by Development score.
- Against the draft: the same 13 rows, with rank, finalist and both "better" flags identical, and the scores within
  4.1e-10 (the draft's rounding).

**Audit B: round 1's library, then again by hand.** A driver on round 1's `bot_filters.py` (blob c764f3950866,
unchanged). It did not import or call `bot_filters2.py`.

- Pass 1: round 1's `quarter_table`, `yardstick` (which refuses a variant that lacks a quarter), `mark_better`,
  `candidates` and `finalists`, on the per-second rows (tick bases) or the M1-bar rows (the Turtle). The
  confirmation on the raw-tick rows: 23 quarters x 8 timings, the median per quarter. Eligibility and stage 2 as in
  audit A.
- Pass 2: everything again in plain pandas, without the library: the medians, period values, score, periods up,
  wiped, "better", the ranking, stage 2, the candidates and the finalists. Its tables equal pass 1's for all 251
  Development yardsticks and all 10 confirmation yardsticks.
- Against the draft: the candidate order, rank, finalist order, both scores (within 5e-9) and both "better" flags
  match on all seven bases.

Other checks, all passed:

- Every variant has its 23 quarters and the 5-year row (both). Each quarter's period, start and end are those of
  PREREG 4.1, and its net is the final equity minus $2,000 (A).
- Every row's port blob equals the port file of now, so no row is stale (both).
- `eligible.csv` agrees with its own rule, and with `BUILD.md`'s table on all 224 rows (A). Its period lists agree
  with the warm-up rows: 603 lists, no mismatch (B). Every VST row is information only and not eligible, and PSX-D1
  and E200-D1 are not examinable on T0 (B).
- The pair rows in the files are exactly 3.3's pairs of now on every base, so none is "not chosen by 3.3" (both).
- The confirm files hold exactly the base and the candidates, with nothing wiped (A).
- ALLOW equals BASE on the five primary bases (both). The stacked bases' rows equal round 1's SLOPE100-D1 and MSD-D1
  rows on gold Top 2 (both). The confirmed bases equal round 1's confirmed rows (A).
- No exact score tie sits at any cut (both), and no decision depends on the 1e-9 margin (A).
- Reading "mean profit per quarter" as the plain mean of the 23 quarters, or taking the worst of the 8 timings for
  the confirmation's drawdown, gives the same candidates, verdicts and finalists (A).

## The result per base

The bases, as both audits recomputed them. The mean is the mean of the five period values, in dollars a quarter. The
floor is 90% of the base's mean. The drawdown is the worst quarter's, in %. The confirmed score is the base's on raw
ticks, the median of the 8 timings per quarter.

| Base | Key | Score | Mean | Worst DD | Periods up | Floor | Confirmed score |
|---|---|---|---|---|---|---|---|
| Gold V3-lite | `xau_v3lite` | 3.020201 | 136.53 | 45.21 | 5 of 5 | 122.88 | not needed |
| Gold Top 1 | `xau_top1` | 4.015886 | 166.87 | 41.55 | 3 of 5 | 150.19 | 3.942033 |
| Gold Top 2 | `xau_top2` | 6.320148 | 117.03 | 18.52 | 3 of 5 | 105.33 | 6.277345 |
| BTC Top 2 | `btc_top2` | 4.629037 | 45.38 | 9.80 | 4 of 5 | 40.84 | not needed |
| BTC Turtle System 2 + bot votes | `btc_turtle` | 4.055568 | 103.07 | 25.42 | 5 of 5 | 92.77 | none (no loop timing) |
| Gold Top 2 + SLOPE100-D1 | `xau_top2_s100` | 9.419529 | 115.99 | 12.31 | 4 of 5 | 104.39 | 9.613011 |
| Gold Top 2 + MSD-D1 | `xau_top2_msd` | 9.273687 | 114.19 | 12.31 | 4 of 5 | 102.77 | not needed |

The candidates, their confirmation and the finalists. A candidate has to stay "better" than the confirmed base on raw
ticks. The finalists are up to two confirmed candidates, by confirmed score. The Turtle's model has no loop timing, so
it has no confirmation (PREREG 6), and its finalists are its top two candidates by Development score.

| Base | Rank | Candidate | Development score | Confirmed score | Finalist |
|---|---|---|---|---|---|
| Gold V3-lite | | none | | | none: no filter improved it |
| Gold Top 1 | 1 | `ST-H4` | 8.069904, better | 7.970822, better | 1 |
| Gold Top 1 | 2 | `PPST-H1` | 6.912772, better | 6.732386, better | 2 |
| Gold Top 1 | 3 | `PPST-H4` | 5.398134, better | 5.408423, better | no (third) |
| Gold Top 2 | 1 | `SMB-D1` | 9.766863, better | 9.835241, better | 1 |
| Gold Top 2 | 2 | `PPST-D1&RMI-D1` | 9.035994, better | 8.940151, better | 2 |
| Gold Top 2 | 3 | `PPST-D1&SMB-D1` | 8.801349, better | 8.669350, better | no (third) |
| BTC Top 2 | | none | | | none: no filter improved it |
| BTC Turtle System 2 + bot votes | 1 | `PSX-H1&SMB-H4` | 4.354220, better | none (no loop timing) | 1 |
| BTC Turtle System 2 + bot votes | 2 | `SMB-H4&ADX20-H4` | 4.284353, better | none (no loop timing) | 2 |
| BTC Turtle System 2 + bot votes | 3 | `SMB-H4` | 4.254980, better | none (no loop timing) | no (third) |
| Gold Top 2 + SLOPE100-D1 | 1 | `SMB-D1` | 9.681632, better | 9.801179, better | 1 |
| Gold Top 2 + MSD-D1 | | none | | | none: no filter improved it |

The finalist of Gold Top 2 + SLOPE100-D1 is information-weighted, as every stacked base's is (PREREG 7.3).

Why three bases have no candidate (no variant, eligible or not, is "better"):

- Gold V3-lite: SMB-D1, SMB-H1, SMB-H4 and DE50-D1 beat the base's score, but each has 3 or 4 periods up against 5,
  and a mean of 77.0-98.5 against the floor of 122.88. Its three pairs score 2.38-2.71, below the base.
- BTC Top 2: no variant beats the base's score, so it has no stage-2 pairs either.
- Gold Top 2 + MSD-D1: ST-H4, PMAX-H4 and ST-D1 beat the base's score, but have 3 periods up against 4 and a mean
  of 78.6-90.8 against the floor of 102.77. DE50-D1 fails on periods up only. Its three pairs score 8.46-9.03, below
  the base.

The stage-2 pairs (PREREG 3.3), which both audits rebuilt and found equal to the pair rows in the files:

- Gold V3-lite: `SMB-H1&SMB-D1`, `SMB-H4&SMB-D1`, `SMB-H1&SMB-H4`.
- Gold Top 1: `ST-H4&PPST-H1`, `ST-H4&PPST-H4`, `PPST-H1&PPST-H4`.
- Gold Top 2: `RMI-D1&SMB-D1`, `PPST-D1&SMB-D1`, `PPST-D1&RMI-D1`.
- BTC Top 2: none (no single beats the base).
- BTC Turtle System 2 + bot votes: `PSX-H1&SMB-H4`, `SMB-H4&ADX20-H4`, `PSX-H1&ADX20-H4`.
- Gold Top 2 + SLOPE100-D1: none (only SMB-D1 beats the base).
- Gold Top 2 + MSD-D1: `ST-H4&PMAX-H4`, `ST-H4&ST-D1`, `ST-D1&PMAX-H4`.

## Observations (none of them changes the selection)

- Gold Top 1's confirmation has a thin margin (A). The confirmed base's 2023 period is -$0.67 a quarter. Were it 0
  or above, the base would have 4 periods up, and ST-H4 and PPST-H1 (3 up) would fail the confirmation. The mean of
  the 8 timings, which is not the plan's reading, flips exactly this. Under the plan's median both pass.
- The two exclusions decide outcomes, and the draft applies both. VST-H4 (information only) would otherwise be Gold
  Top 1's third candidate in place of PPST-H4, and it would be in the stage-2 trio of Gold Top 1, of Gold Top 2 +
  MSD-D1 and of the Turtle. E200-D1 (not examinable on T0) would otherwise take PPST-D1's place in Gold Top 2's
  stage-2 trio, and that base's candidates 2 and 3, both PPST-D1 pairs, would not exist.
- `PPST-D1&RMI-D1`, Gold Top 2's second finalist, has exactly the minimum of 2 T0 periods on which both filters are
  warm, so PREREG 7.2's remark for a filter "examined on two T0 periods only" applies to it (B).
- Near misses: on Gold Top 2, PMAX-D1 misses the floor by $0.20 a quarter (105.13 against 105.33), and SMB-H4 misses
  it too. Both score below the third candidate. On the Turtle, the exits X-PMAX-D1 and X-PPST-D1 are identical to
  the base on all 24 accounts (an equal score, not a higher one), as are PSX-H4, E200-H1 and E200-H4 (A). The other
  five exits score 2.05-2.85.
- One reading differs between the audits, without effect. For a stacked base, `bot_filters2` checks eligibility on
  T0 only (its required windows, PREREG 7.3), while B also required T1 and T2. The sets are the same, because every
  row of `eligible.csv` passes T1 and T2.
