# Deviations from the pre-registration

Each entry is written before the result it could affect exists: the date, what changed against `PREREG.md`, why, and
which results it can move. Entries are appended, never edited.

`PREREG.md` was frozen on 29 Nov 2026 at about 03:20 IST (sha256 in `PREREG.md.sha256`).

## 1. Study 4's hygiene pass on the port files (29 Nov 2026, 02:57-04:00 IST), before any Development run

Study 4's `DEVIATIONS.md`, entry 1, has the details. The pass reworded verbatim quotes of the Pine sources in study 4's
port files, their tests and porting notes. The ports' code is unchanged except 26 error-message strings, so no value
that this round's filters read changed, and no run of this round has to be repeated (none had run).

## 2. Readings written on 29 Nov 2026 with bot_filters2.py, before any variant result

Written on 29 Nov 2026 at about 05:17 IST. `bot_filters2.py`, `tests/test_bot_filters2.py` and `BUILD.md` were drafted
from the plan's text before the freeze, reviewed twice before it (plan conformance; timing and look-ahead), fixed
against the frozen plan after it, and committed in 2ac7fd8. Items 1-28 are the builder's 28 readings, items 29-38 the
fixer's 10, and items 39-43 the notes of both, as their reports give them (the build workflow's report, keys
`build:round2` and `fix:round2`, kept in the session's scratch folder). Each was checked against the code as committed.
Where a review asked for a reading to be logged, the item says so. The fixer's other changes carry out rules the plan
states (the identity gate of PREREG 2, the "second use" label of 7.2, the plan check of 11, step 1, the export gate of 8
and 10, the guard on the Turtle's exit plans, a causality test that catches a look-ahead of one bar, and a fix that
loads a prepare only when a row is pending); they need no reading.

When this was written, queue 1 had run the identity checks of gold, of the stacked bases and of the Turtle (04:58-05:11
IST: the bases and the always-allow filter only) and was running BTC's (from 05:14 IST). No single, pair or Turtle exit
has run, and no data check, warm-up row or eligibility row exists. "Can move" names the results a reading can change;
none of them exists yet.

1. **The plan as the code reads it** (builder, reading 1). No HMA filter (3.2); 31 singles per base, so 217 singles, at
   most 21 pairs and 7 Turtle exits: at most 245 variants (3.5). The filters that read no study-4 port (E200, ADX20,
   DE50, PSX) may run first (3.2). A port's rows also wait for its entry of item 6 of section 12, whose title names the
   port's file, `tradeiq3_ind_<key>.py` (item 35). Why: the plan's registry and its order of work. Can move: nothing
   measured; it fixes this round's share of N in multiple testing (9).
2. **When a side exists** (builder, reading 2). The plan's "a side is allowed only where every value the filter compares
   exists" (3.1) is read per family. ST, PMAX and PPST count their direction only where their line (`line`, `pmax`,
   `tsl`) is finite; VST where `st` is finite and the previous bar's ATR exists; AT where AT and AT[2] exist, and AT[1]
   and AT[3] too on a tie (green is long, red is short); RMI and SMB allow nothing before their first event; PSX, E200
   and DE50 count from bar 0 (EMAs seeded with the first value), ADX20 from its first ADX value. Why: no port gives a
   "valid from" flag. ST, PMAX and PPST start their trend at +1 on bar 0, VST forces +1 on its first ten bars and keeps
   a direction while its bands are na, so validity is read from the line each direction is compared with. Can move: each
   filter's first allowed bar, hence the merge checks (4.4). If the reconciliation renames these output keys,
   `port_sides` and `exit_events` must follow.
3. **PSX without the PS port** (builder, reading 3). PSX is computed with study 1's `tradeiq_ind.ema` (first-value seed)
   and the plan's lengths, without calling study 4's PS port. A test shows that it equals PS's own trend state, and that
   PS's Auto preset gives 9/21/55 on H1 and 13/34/89 on H4 and D1. Why: the plan defines PSX by its three EMAs ("It
   needs no internal model", 3.2). Can move: nothing while that test holds. PSX rows record no port blob, so a change of
   the PS port does not make them stale.
4. **The stacked bases** (builder, reading 4). A stacked base runs Top 2 with the engine id `<stack>&<variant>`. Its
   base is the stack alone, through round 1's `FilterBook`. It runs no always-allow variant, so its identity check is
   check 2: its 24 accounts against round 1's rows of its filter. Why: PREREG 2 composes "the variant's one or two
   filters, plus the stacked base's round-1 filter". Can move: nothing while check 2 passes.
5. **The bars a merge check compares** (builder, reading 5). From the bar in force at the period's start (the last bar
   closed at or before it) to the last bar that closes before the period's end. Why: 4.4 says "every bar of the period"
   without fixing the edges. This range is one bar longer than "the bars whose close lies in the period" when a silence
   precedes the start, so it is the stricter reading. Can move: a merge check's pass or fail, hence the periods on which
   a filter with path memory is examinable (4.4, 4.5).
6. **The merge-check offsets go by window** (builder, reading 6). T0 gets the 7-day offset; T1 and T2 get 182 and 7
   days, and both must pass. Why: the plan's parenthesis gives the offsets by window ("T1 and T2 ... (T0)", 4.4). So
   gold's last T0 quarter, which starts more than 182 days after gold's data start, gets only the 7-day check, and the
   exam says beside every T0 word that T0's merge check is the weaker one. Can move: whether that quarter is examinable
   for gold's filters with path memory (a 182-day check could only take it away), hence gold's T0 eligibility and exam
   periods.
7. **Zero volume** (builder, reading 7). The rule is applied to the volume each series reads, on both symbols (on gold's
   tick volume it is a no-op, as the builder notes). The span runs from W bars before the period's first bar to its last
   bar. A run that ends before the span is settled by an "after zero volume" merge check that starts on the bar after
   the last such run. Why: 4.4 asks for "a merge check that starts after it" without naming the bar. Can move: the BTC
   periods on which RMI, AT and VST are examinable. The timing review added a point the builder had not logged: study
   1's loader puts each kline on the UTC hour it opens in, so the off-hour klines that follow BTC's Binance outage
   before T0 (study 1's `DEVIATIONS.md`, entry 8) carry volume traded after their H1 bar's close. That is a small
   look-ahead in the warm-up before BTC's T0, never in Development. The "after zero volume" check starts on the first of
   those hours, so both of its runs read them, and no check shows that T0's values are free of them. The code was not
   changed (the review offered a later start, after the last off-hour kline, as an option). It is logged here, before
   the first BTC row that reads volume, as the review asked. Can move: through path memory, the T0 values of BTC's RMI,
   AT and VST.
8. **How a merge bar is named** (builder, reading 8). By its open time (UTC): the first bar from which runs A and B
   agree to the end of the loaded data, "-" if they never do. `MSD-D1`'s later-start check prints no merge bar. Why: 4.4
   asks for the merge checks "as pass or fail with their merge bars" without a format. Can move: nothing; it is how
   `BUILD.md` prints them.
9. **The stacked bases' own filters** (builder, reading 9). `SLOPE100-D1` needs 104 D1 bars and gets no merge check (an
   SMA is exact once full). `MSD-D1` is ready from its first ready day on gold (study 2's DEVIATIONS MSD-P4, which 7.3
   cites). Its merge check runs round 1's `FilterBook` on M1 bars that start at the data start plus the offset (the
   dashboard reads several rows, so the whole book starts later), matched by bar close time. Why: 7.3 applies the
   per-period warm-up rule to the stack's own filter. Can move: the stacked bases' T0 periods, and so whether their T0
   is examinable.
10. **Pairs** (builder, reading 10). A pair is eligible only if both its filters are eligible and the periods on which
    both are warm still meet every window its base must pass (at least 2 on T0, at least half on T1 and T2). Why: 4.5
    examines a pair "on the periods on which both its filters are warm", and "a variant that cannot sit its primary exam
    could never pass it". Can move: which stage-2 pairs can be candidates; a pair that fails still runs and counts in
    multiple testing.
11. **T0 not examinable for a base** (builder, reading 11). When the data rule leaves T0 "not examinable (data)" for a
    base, the T0 condition of eligibility is waived for it, and its finalists can at most "pass the second-use windows".
    Why: otherwise no finalist could exist, which would contradict 4.2's "at most they pass the second-use windows". Can
    move: the eligible set and the candidates of such a base, only if `datacheck` drops two or more of its T0 periods.
12. **Holes and the calendar** (builder, reading 12). One hole per silence, its length the silence's time outside the
    scheduled closures, so a silence across a daily break is one hole (split, no gold outage could ever exceed 24
    hours). Gold's calendar, in New York time: the weekend from Friday 17:00 to Sunday 18:00, the daily break from 17:00
    to 18:00 Monday to Thursday, and New Year's Day, Good Friday and Christmas Day (a Saturday holiday on the Friday
    before, a Sunday one on the Monday after), each closure widened by 5 minutes. On BTC every silence counts. A hole
    needs more than 60 seconds of unscheduled time, and a period's edges count. Why: study 4's 3.7 defines a hole
    without these details; a decision that differs from study 4's calendar is to be logged. The plan review asked for
    this round's T0 drops to be compared with study 4's `e0` drops (4.2: "the same ones"). The integration step found
    the two studies' gold calendars identical over all the years the studies use and their holes identical on synthetic
    outages, but no repository test holds this now, and the comparison of the decisions can only be made once
    `datacheck` has run. Can move: the data rule's decisions, hence the periods of every exam.
13. **Expected M1 bars** (builder, reading 13). The mean of the symbol's M1 counts in the same calendar quarter of the
    plan's two reference years (4.2), times the period's days over the days of that calendar quarter, applied to every
    part quarter: BTC's T0 stub, the T1 stub, and on gold the T2 stub and the first T2 quarter, which starts after its
    quarter's first day. Why: 4.2 pro-rates "for the stub" only, and T1 and T2 have part quarters too. Can move: the
    test "fewer than half of the expected M1 bars" on those periods.
14. **A T0 period whose raw ticks do not prepare** (builder, reading 14). It is scored per second, with one timing, and
    labelled so; the raw-tick stage skips it and the per-second stage keeps it. Why: 4.2 and 7.1 give the rule; the code
    fixes which stage scores the period. Can move: that period's T0 figures (one timing instead of the median of eight).
15. **The share blocked** (builder, reading 15). It is computed on the per-second exam runs (one timing) of the periods
    examined, matching the base's baskets with the finalist's by exact open time (ms) and side; the Turtle uses its
    trades' entry times and sides on its M1-bar model. A run without a basket leaves one marker row, so that a resumed
    run knows it is done. Why: 7.1 defines the share but not the runs it is read from. Can move: the share reported
    beside each verdict (information), never a word.
16. **"Passes (loses less)"** (builder, reading 16). The word applies when round 1's `exam_pass` holds, the base's mean
    per period is at most 0 and the finalist's own mean is at most 0. "Passes the exam" counts it as a pass, but the
    flag that a result can support a live proposal is then false; that flag is always false for the VST filters and for
    the stacked bases. Why: 7.1-7.3. Can move: the words and the live flag, not a pass or a fail.
17. **"Not a clean test" on T1** (builder, reading 17). The label goes on any variant that reads a filter of 4.6 on that
    base, pairs included: `ST-H4` and `ADX20-H4` on the gold bases, `ST-H4` on BTC Top 2, `ST-H4` and `EXIT:X-ST-H4` on
    the Turtle. The stacked bases get no such label: their T1 is information. The fixer added 7.2's "second use" label
    to the primary bases' T1 and T2. Why: 4.6 names base-filter pairs and their close relatives. Can move: labels only.
18. **The base rate** (builder, reading 18). Each eligible single is compared with the base on its own warm periods, and
    the always-block reference on every period the data rule keeps. Neither is counted in multiple testing. Why: 7.1
    does not say on which periods. Can move: the base-rate shares (information).
19. **Multiple testing** (builder, reading 19). A primary base's SPA over both rounds uses this round's base row
    (recomputed, and equal to round 1's by the identity check) with round 1's variants from its `daily5y` file. A
    stacked base: SPA over its own variants against the stacked base, and its deflated Sharpe with N = every variant run
    on gold Top 2 in both rounds (round 1's, this round's `xau_top2` and both stacked bases'), using the variance of
    those variants' daily Sharpe ratios, each computed on its own base's five-year matrix (round 1's arithmetic). Why: 9
    fixes N but not which base row or matrix. Can move: the SPA p-values and the deflated Sharpe ratios.
20. **The audit** (builder, reading 20). `freeze` requires `AUDIT.md` in the study folder naming the sha256 of the
    selection table (`selection.csv`); `select` writes `selection_draft.csv` and prints that sha256. Why: 6 requires an
    independent audit that matches before the freeze, not its form. Can move: nothing measured.
21. **The compare gate** (builder, reading 21). Study 4's exam counts as done when its `EXAM.md` exists, or when study 4
    is validly abandoned. A base without finalists is compared without an exam (round 1's rule). Why: 10 names study 4's
    exam without a marker. Can move: when the accounts of 10 can run.
22. **Admitting a port** (builder, reading 22). For `warmup`, a study-4 port is admitted when it is named in `--ports`
    and its porting notes exist; for `dev`, its entry of item 6 must exist too. Whether the reconciliation "of record"
    on `load3`'s bars has happened is the orchestrator's call when it names the port. The plan review noted that the
    code cannot tell the drafts' reconciliation from the one of record (the notes of all eight ports exist already) and
    asked for a marker or a logged admission. The code was not changed, so each admission is to be logged with the
    port's entry of item 6. Can move: which port blob the rows read (item 24 makes a later change visible).
23. **Abandonment** (builder, reading 23, as the fixer changed it). A study's `ABANDONED.md` counts only when it matches
    its sha256 and its first line of the form `Entry: <label>` (or `DEVIATIONS.md entry: <label>`; the label without
    backticks, quotes and stars) names an entry that exists: a heading or a list item of that study's `DEVIATIONS.md`
    that begins with the label, followed by the end of the line or by a character that is not a letter or a digit. This
    is study 4's rule exactly; a test compares the two on seven wordings, and the integration step compared them on
    1,792. This round's own `ABANDONED.md` shuts every sealed window here. Why: 4.3 asks the guard to check "that the
    named entry exists"; the builder's first version accepted any substring, so the two jointly sealed studies could
    have disagreed on whether a seal is open. Can move: when the sealed windows open if a study is abandoned.
24. **A port that changes** (builder, reading 24). Every row records the 12-hex blob prefix of each study-4 port it
    read. A row whose blob differs from the file of now is stale: the runners rerun it, `score`, `confirm` and `select`
    refuse it, and `ports-check` lists it. The fixer extended this to the warm-up and eligibility rows (item 34). After
    this round's freeze the exam refuses any code file whose blob differs from what `FINALISTS.md` records. 3.2 says the
    exam then runs on the recorded blob (git keeps it); the plan review noted that this means restoring the recorded
    file in the working tree, a procedure not yet written down. Why: 3.2. Can move: which rows are rerun; no value.
25. **BTC's klines** (builder, reading 25). The kline files are listed up to the later of study 1's default last day and
    the market's last day, so that no hour after the default last day reads as an outage on a market that runs past it.
    Only the klines of hours that close by the market's end are kept, and a missing file raises. Why: study 4's 2.3. Can
    move: BTC's volume filters on the forward window and its re-scores; nothing in Development, whose market ends before
    the default last day.
26. **What the engine's prepare loads after a window's end** (builder, reading 26). `fast.prepare`, as FINAL10 and round
    1 run it, loads up to 7 days of per-second rows after a window's end and keeps only the first row's time, never a
    price. So the Development and identity prepares load the rows of the seven days after 2026-11-13, as do the raw-tick
    prepares of the IS quarter's confirmation. That departs from the letter of 4.3 ("nothing at or after 2026-11-13
    00:00 UTC is loaded"), and it is logged as a deviation of 4.3. Why: the engine cannot be edited, and round 1 behaved
    the same way. The plan review asked for it to be logged before the first identity run; it is logged here, after the
    identity checks above had run. Can move: no result. Only a time is kept, and FINAL10's published accounts, which the
    identity checks reproduce, were made the same way.
27. **Continuous accounts and the forward window** (builder, reading 27). The exam's continuous accounts (final equity,
    max drawdown, CAGR / drawdown) and the words of the forward window and its re-scores are each computed as one
    continuous account, with the exam's comparison (information). The fixer split the exam's continuous accounts by
    stretch when the data rule drops a period (item 32). Why: 7.1 and 7.4 do not fix the form. Can move: information
    figures only.
28. **Round 1's verdict as a cross-check** (builder, reading 28). Round 1's `exam_verdict` runs unchanged on T1 and T2
    wherever every period of the window is examined, and a disagreement with this round's word raises. Why: both rounds
    run the same T1 and T2 periods, so a wrong subset of periods would show. Can move: nothing; it stops the exam on a
    mismatch.
29. **Stale rows block the selection** (fixer, reading 1). Any stale Development row blocks `score`, `select` and
    `freeze`: stale singles and exits point to `dev`, stale pairs to `pairs`, even pair rows that 3.3 no longer chooses,
    which `pairs` reruns too. `confirm` reruns the stale confirmation rows of former candidates, and `select` refuses
    while any remain. The plan review had suggested refusing only the rows that can be chosen; the fixer kept the
    stricter rule. Why: 3.2 reruns "every round 2 row that reads that port, and everything chosen from those rows", and
    multiple testing then never reads a stale row. Can move: the order of reruns after a port change; no value.
30. **Pairs chosen before a port changed** (fixer, reading 2). A pair row chosen from an earlier ranking is listed as
    "not chosen by 3.3" in `score`, `select` and `FINALISTS.md`. It is never ranked, and it still counts in multiple
    testing as a variant that was run (3.5). Why: 3.2 and 3.5. Can move: the candidates (it cannot be one) and N (it
    counts).
31. **`pairs` waits for stale exits and base rows** (fixer, reading 3). `pairs` refuses while a Turtle exit or a base
    row is stale, though the exits do not enter the pair ranking: `dev` reruns them with the singles. Why: one rerun
    order for everything `dev` runs. Can move: the order of reruns only.
32. **Continuous accounts per stretch** (fixer, reading 4). When the data rule drops a period, each stretch of
    consecutive kept periods gets its own continuous account (final equity, max drawdown, CAGR / drawdown) and its own
    prepare, named T0-a, T0-b and so on, and labelled. They are not joined end to end, as study 4's 3.7 does with R,
    because a per-second max drawdown cannot be rebuilt from daily marks. The Turtle's base rate stays one call per
    window: its M1-bar model holds the whole market, and no prepare spans a dropped period. Why: study 4's 3.7, which
    4.2 applies ("each maximal stretch of consecutive kept quarters is one continuous run that starts flat"). Can move:
    the exam's continuous figures and the base rate's prepares, only if a period is dropped.
33. **The comparison's T0 account after a drop** (fixer, reading 5). PREREG 10's T0 account becomes the longest stretch
    of kept T0 periods (the earliest on a tie), labelled "T0 cut to ..." in the export; with no T0 period kept, there is
    no T0 account. The fixer's example is gold's T0 quarter that holds the data hole named in 4.2. Why: 10 asks for "T0
    as one continuous account", which cannot run across a dropped period. Can move: the page's T0 account (information).
34. **Port blobs on the warm-up rows** (fixer, reading 6). `MSD-D1`'s rows record study 2's MSD port, whose code its
    merge check runs through round 1's `FilterBook`. `SLOPE100-D1`, E200, DE50, PSX and ADX20 record nothing (frozen
    code, no merge check, or W counts only). A row is fresh when its recorded blob equals the file's of now. Readers
    take the last row of each key, and a recompute appends, so the old rows stay in the files for the log. Why: 3.2, and
    the plan review's finding that the warm-up rows recorded no blob. Can move: which warm-up and eligibility rows are
    in force.
35. **The form of the DEVIATIONS.md gates** (fixer, reading 7). An entry is a heading or a list item whose title begins
    with "PREREG 12, item 7" or "PREREG 12, item 6"; an entry number such as `D3.` and bold marks may come first. An
    item-6 title must name the port's file on that line, and one title may cover several ports. Item 7 gates every
    variant except the base and the always-allow filter, pairs and exits included. The identity drivers need neither
    entry (11, step 2 comes before step 4). Checked with the code on this file: a heading numbered in this file's own
    way (`## 3. PREREG 12, ...`) is not found, because a number before "PREREG" counts only in the form `D<n>.`. Entry 3
    therefore holds a list item that begins with "PREREG 12, item 7", and each entry of item 6 needs one too, or a
    heading in one of the accepted forms. Why: a mention inside another entry must not open a gate (the plan review's
    probe). Can move: when the Development variants may start.
36. **The plan check** (fixer, reading 8). Every command but `ports-check` (read only), and the library entry points,
    first check that this round's `PREREG.md` matches its sha256. `BUILD.md` records the first check, made by `identity`
    at 04:58 IST. Study 4's plan is that study's to check. Why: 11, step 1. Can move: nothing measured.
37. **The export gate** (fixer, reading 9). The export checks this round's freeze in the folder it reads (by default the
    study folder), that no `ABANDONED.md` is there, study 4's freeze or valid abandonment, and study 4's `EXAM.md`. It
    reads each base's data rule from the same folder, to cut T0 as `compare` did. Why: 8 and 10. Can move: when the
    export can run.
38. **Which Turtle plans are guarded** (fixer, reading 10). Exit plans, which run the Turtle's path on their window, are
    guarded; gate plans (masks over every M1 bar, no trade) are not. Why: 4.3 guards every call that runs a design. Can
    move: nothing measured.
39. **The order of the commands** (builder, notes). Every command that loads data runs through the agents' memory lock
    (`heavy.sh`), one at a time, never beside study 4's `run` or `exam` (8): the identity checks (gold, stacked, Turtle,
    BTC); `datacheck` and `warmup` per symbol; `dev` per base for the filters that read no port; per reconciled port,
    `warmup --ports`, the port's entry of item 6, then `dev --ports`; `pairs`, `score`, `confirm`, `select`, the audit
    and `freeze`; after study 4's freeze, `exam`, `baserate`, `verdict`, `mt`, `compare` and `export`; later the
    re-scores. The builder asks for an entry here for every period the data rule drops and for any difference between
    the eligible sets and the plan's expected ones (4.5). Queue 1 runs the first eight of these commands, with 2 workers
    where the builder proposed 4, which changes only the run time. Can move: nothing measured.
40. **The comparison page** (builder, notes; fixer, not fixed). `compare_page.py` was frozen for this work and was not
    edited. Before the export shows correctly, it must register the source `bot_filters_trend` (its `SOURCES`, the
    `bot_filters` colour group in `_group_of`, and `WINDOW_META` for `t0`); until then the page puts the source under
    "earlier". Can move: the page's grouping only. Open until the export.
41. **The plan text the drafts were written from** (builder, notes). The builder wrote the drafts from the plan's
    630-line text (sha256 6387926...617b), before `PREREG.md.sha256` existed. The plan review read the 656-line text
    (f83aeb96...a718), which had added item 7 of section 12, the Hull deadline and step 4's wait for the item-7 entry.
    The frozen text has 657 lines (cf11fb56...). Its last revision changed only the wording on study 4's port work and
    its hygiene pass (the opening paragraph, 11's step 1 and 12); the fixer worked on the frozen text. Can move:
    nothing; every command now checks the frozen hash (item 36).
42. **The builder's disclosure** (builder, notes). It is logged in entry 3, as the fixer's notes ask.
43. **Small notes** (fixer, not fixed). Three lines of `tests/test_bot_filters2.py` that are longer than 120 characters
    (lines 103, 1653 and 2013) were left as they are. The entries of this file are the orchestrator's to write. Can
    move: nothing.

## 3. PREREG 12, item 7: what the drafts printed about bars outside 2021-01-01 to 2026-11-13 before the freeze

- PREREG 12, item 7: this entry. `bot_filters2.item7_logged`, which every Development run of a variant other than the
  base and the always-allow filter waits for (PREREG 11, step 4), finds it by this line. Its parser takes a heading only
  without an entry number or with one of the form `D<n>.`, so the heading above alone would not count (entry 2, item
  35).

Written on 29 Nov 2026 at about 05:17 IST, before any Development run of a variant. Every item is named by kind: no
value, count or date of a bar before 2021-01-01 is given here. Study 4's port work is not covered; it gets its entries
of item 6 before the rows that read each port.

**The drafts.** `bot_filters2.py`, `tests/test_bot_filters2.py` and the `BUILD.md` template were drafted before the
freeze (about 03:20 IST), from the plan's text as it then stood (entry 2, item 41). They were reviewed before the freeze
(by about 03:17 IST: plan conformance; timing and look-ahead) and fixed after it, against the frozen text. Their tests
ran on synthetic M1 random walks, synthetic Binance volume, a hand-made store, hand-made result files and stub engine
hooks only: 63 tests in the draft, 76 after the fix, when one test also reads the plan's text. Nothing was run on market
data, and no profit or loss was computed on real bars. Every table of `BUILD.md` read "not run yet" until queue 1's
first identity check began at 04:58 IST.

**What was printed about bars outside the span before the freeze, by kind:**

1. **The builder**, while learning the format of the result files, printed the header and one row of round 1's committed
   `exam_xau_top2.csv`: the base's result on one period of T1, a sealed-window result that round 1 has already published
   in its `RESULTS.md`. It computed nothing on real data.
2. **The draft files** hold, besides the plan's own windows, periods, stubs and hard floors, the first ready day of
   `MSD-D1` on gold: a constant taken from study 2's committed `DEVIATIONS.md` (MSD-P4), which the frozen plan states
   too (7.3). They hold no figure computed from bars.
3. **The plan review** used synthetic result files and stub hooks. The one real figure it read was FINAL10's published
   five-year Turtle account, a Development figure. Its probe of a dropped T0 period printed only the plan's period
   bounds.
4. **The timing review** used synthetic markets. Its note on BTC's volume (entry 2, item 7) names the month of a Binance
   outage before BTC's T0 and the off-hour klines that follow it, from study 1's committed `DEVIATIONS.md` (entry 8) and
   its loader's docstring; the frozen plan names the outage too (4.4). The note also says on which of those hours the
   "after zero volume" merge check starts, a reading of the code.

Nothing else about bars outside the span was printed by the drafts or their reviews.

**After the freeze** (12, item 6: until both freezes nothing is printed beyond what `BUILD.md` and study 4's `DATA.md`
print):

5. **The fixer's report** names, as its example of a cut T0 account (entry 2, item 33), the gold T0 quarter that holds a
   known data hole, the hole's dates and the span the cut account would then have: facts the frozen plan states (4.2 and
   its table of windows). Its tests used synthetic data and the plan's text only.
6. **The integration step** (04:24-04:51 IST) used synthetic data. It compared the two studies' gold calendars (their
   scheduled closures, not bars) and did not read study 4's `DATA.md` or `holes.csv`.

**Study 4's drafts that item 7 names** (its shim, its filters and its shared rule module; study 4's PREREG 11, item 6,
under which study 4's `DEVIATIONS.md` logs them in full):

7. **The shim.** Its builder's report names each store's first month and the time of gold's first tick, and its plan
   review (before the freeze) names the time of gold's first M1 bar on its hard-floor day, after the archive's hole:
   facts that study 4's frozen plan states (2.1, 3.1, 3.3). Its tests ran on synthetic markets; its real-bar equivalence
   test ran after the freeze, through the memory lock, and printed only pass or fail.
8. **The filters.** The builder, the two reviews and the fixer (all before the freeze) used synthetic markets only and
   printed nothing about real bars.
9. **The shared rule module.** Its plan review (before the freeze) gives a round figure for BTC's price at one time
   inside BTC's sealed span, from general market knowledge (no bar was read; the plan's disclosure 3 calls that market
   path broadly known), to show that a tick size cannot be read from prices. Its fixer (after the freeze) repeats
   MSD-P4's published first ready day on gold. Their tests ran on synthetic markets.

**What it means.** Each item repeats a published result, a committed file, a frozen plan or general market knowledge, or
is a reading of the code. No value was computed from a bar before 2021-01-01, and no filter of this round has run on any
design. Nothing in the plan changes because of these items: it is frozen. Can move: no result.

## 4. Corrections to entries 2 and 3, before any Development run of a variant

Written on 29 Nov 2026 at about 06:24 IST, when no variant row exists. Entries 2 and 3 stay as written; these lines
correct or complete them. Can move: no result.

- Entry 3, item 1: the row the builder printed is one of the base's eight raw-tick runs on one period of T1. Round 1
  published it in its committed `exam_xau_top2.csv`. Round 1's `RESULTS.md` gives T1's summaries only, not that row.
- Entry 3, item 1, completed: the builder's report also repeats the facts of item 2 (the plan's sealed periods and
  stubs, and MSD-P4's published first ready day of `MSD-D1` on gold). "Nothing else" in entry 3 is meant with these.
- Entry 3, "What it means": "No value was computed from a bar before 2021-01-01" is said of the items listed. The
  identity checks of 04:58-05:17 IST read bars before 2021 as history only: round 1's stack filters from gold's first
  M1 bar (4.3 lets indicators read every bar from the data start), the Turtle's market from its start, and the
  prepare's warm-up, as FINAL10 runs it. Their blocks in `BUILD.md` print nothing about those bars. Their logs print
  one figure that spans them, the number of M1 bars in the Turtle's market from its start to the Development end (a
  whole-span total). The rows of the stacked bases and of the Turtle give, in round 1's `history_from` column, the
  time of the first M1 bar their filter book loads, as round 1's committed rows and study 4's `DATA.md` do. The
  data checks and the warm-up that followed are covered by entry 5.
- Entry 2, item 22, its reason: 3.2 runs a port's rows only after its reconciliation of record (study 4's 5.6), which
  the code cannot see. So the admission is the orchestrator's, and it is logged with the port's entry of item 6.
- Entry 2, item 23, made exact: `has_entry` (both studies' rule) finds any line that begins with the label once
  leading spaces, `#`, `*`, `+` and `-` are set aside, a plain line included. Entry 2's items are numbered 1 to 43, so
  a bare number up to 43 is found by them whether or not an entry of that number exists. An `ABANDONED.md` of this
  round therefore names its entry by its number and the start of its title (for example `Entry: 5. Abandonment`),
  never by a bare number.
- Entry 2, item 37: the export needs study 4's `EXAM.md` only when study 4 is not validly abandoned.
- Entry 2, completed (the builder's test notes; the integration step's open item 9): the runners write the prepare,
  the trend, the history start and the filters' steps into round 1's `_G` dict, the worker interface that round 1's
  own runners fill. No file of round 1 is edited and none of its attributes is rebound; that is how PREREG 2's "never
  edits it" is read. Can move: nothing.

## 5. The data rule's decisions (4.2) and the eligible sets (4.5) of the filters that read no study-4 port

Written on 29 Nov 2026 at about 06:24 IST, from `BUILD.md` sections 3 to 5 and the files behind them
(`datarule_XAUUSDm.csv`, `datarule_BTCUSDm.csv`, `warmup_XAUUSDm.csv`, `warmup_BTCUSDm.csv` and `eligible.csv`), which
`datacheck` and `warmup` wrote at 05:17:33-05:17:40 IST, seconds after entries 2 and 3. It is the entry that 4.2
("every drop is logged before any result"), 4.5 and entry 2, item 39 ask for. The code does not wait for it:
`require_ready` checks only the entries of items 7 and 6 of section 12. When it was written, queue 2 (the Development
singles of these filters on all seven bases) had not started, and no `dev_<base>.csv` held a row of a variant (only
the base's and, on the five primary bases, the always-allow filter's). Everything is named by kind: no value, count or
date of a bar before 2021-01-01 is given here. The checks below were made by programs on these files and on study 4's
`data_quarters.csv`. The comparisons printed only true or false, and nothing was printed beyond what `BUILD.md` and
study 4's `DATA.md` print.

- **The data rule (4.2).** No period of T0, T1 or T2 is dropped, on either symbol: none is deficient (fewer than half
  of its expected M1 bars, or a hole longer than 24 hours), and on T0 the per-second and the raw-tick prepares built
  for every period, so none is scored per second only. The gold T0 quarter that holds the hole named in 4.2 is kept.
  So T0 is examinable (data) for all seven bases, and each sealed window is one stretch: entry 2's items 11, 14, 32
  and 33 (T0 not examinable, a period scored per second only, accounts per stretch, the cut T0 account) do not come
  into play. `datacheck` built and counted the T0 prepares and ran nothing on them. Both commands read the bars
  before 2021-01-01 for their counts and holes, and `warmup` computed `MSD-D1` from the data start and from later
  starts for its merge checks, as 4.2 and 4.4 require. Their logs print nothing about those bars beyond `BUILD.md`'s
  tables.
- **Against study 4's `e0`** (4.2: "the same ones"; the plan review's note 13 asked for this comparison). Study 4's
  `DATA.md` leaves out no quarter of `e0`, on either symbol, so the two studies' T0 decisions are the same: neither
  leaves out a period. Their decisions also agree on T1 against `e1` and on T2 against `e2`. On every period whose
  span the two studies share (all of T0 and T1 on both symbols, and every T2 period but the first, whose start is two
  days after that of `e2`'s first quarter, 4.2), the two tables also agree on the M1 bars, the expected M1 bars, the
  longest hole (to the hundredth of an hour) and the list of holes longer than an hour. This is the comparison that
  entry 2, item 12 left until `datacheck` had run: on real bars the two studies find the same holes on those periods,
  so gold's two calendars agree there. No code compares the two tables (the plan review had asked `datacheck` or
  `warmup` to); this entry records the check.
- **The eligible block (`BUILD.md` section 5).** It holds, on each of the seven bases, the ten singles that read no
  study-4 port (E200, ADX20 and PSX on H1, H4 and D1, and `DE50-D1`), none with a port blob, and no Turtle exit yet
  (every exit reads a port). On every base the eligible ones are `E200-H1`, `E200-H4`, `ADX20-H1`, `ADX20-H4`,
  `ADX20-D1`, `PSX-H1`, `PSX-H4` and `DE50-D1`; `PSX-D1` and `E200-D1` are not (not examinable on T0), as 4.5 expects.
  Against 4.5's expected sets nothing is missing and nothing is beyond them, on any base. Of these ten, `DE50-D1` is
  the one that 4.5 lists as conditional on gold (on BTC it is expected), and it is eligible on the five gold bases.
  `SMB-D1`, conditional on both symbols, reads a study-4 port; its eligibility is fixed when that port is admitted.
  The periods on which each of the ten is warm also agree with 4.5's table; where the table calls a period
  borderline, `BUILD.md`'s counts settle it.
- **The stacked bases' own filters** (left out of 4.5's test; 7.3). `SLOPE100-D1` is warm on T0's last two periods and
  `MSD-D1` on none, as 7.3 expects: `xau_top2_s100` is examined on those two periods at most (7.3's "just enough"),
  and the T0 of `xau_top2_msd` is not examinable. Both filters are warm on every T1 period, and `SLOPE100-D1` on every
  T2 period. `MSD-D1` is not examinable on T2: it is not ready at the start of T2's first period (the first ready day
  that 7.3 cites comes after T2's start), and its 182-day merge check fails on some later periods, so it is warm on
  fewer than half of T2's periods. A reading: 4.4 applies the per-period rule to every sealed window, and 7.3 to the
  stacked base's own filter, so the exam (`exam_periods`, `exam_verdict2`) words the T2 of `xau_top2_msd` "not
  examinable (warm-up)" for every variant; 7.3's "T1 and T2 are computed and reported" is read, for that base's T2,
  as reported with that word. Why: 7.3 names the stacked filters' warm-up on T0 only. Can move: the T2 information of
  `xau_top2_msd` only, which is never counted (7.3); no verdict and no eligible set.

**What it means.** No period is dropped and no eligible set differs from the plan, so nothing here changes a rule, a
window or a set: the decisions are those `BUILD.md` fixed at 05:17 IST. Can move: no result, except the reading on
the T2 of `xau_top2_msd`, which moves only that information.

## 6. PREREG 12, item 6: the study 4 ports this round reads, admitted at commit 2fc12a3

- PREREG 12, item 6: `tradeiq3_ind_st.py`, `tradeiq3_ind_ppst.py` and `tradeiq3_ind_pmax.py` (the ports of ST, PPST
  and PMAX: those filters, and the Turtle's six exits of the three families).
- PREREG 12, item 6: `tradeiq3_ind_rmi.py`, `tradeiq3_ind_smb.py`, `tradeiq3_ind_vst.py` and `tradeiq3_ind_at.py`
  (the ports of RMI, SMB, VST and AT: those filters, and the Turtle's `X-AT-D1`).
- PREREG 12, item 6: `tradeiq3_ind_ps.py`, for completeness. No row of this round reads the PS port: PSX is computed
  from study 1's EMAs and records no port blob (entry 2, item 3). Only the round's test
  `test_psx_is_precision_snipers_own_trend_state` calls it, on synthetic bars. `bot_filters2.PORT_MODULES` has no key
  for it, so the gate never asks for it (`item6_logged("ps")` raises `KeyError`).

Written on 29 Nov 2026 at about 06:45 IST, before any Development row that reads a study-4 port. Queue 2 (the
Development singles of the filters that read no port) was running, and no row of a `dev_<base>.csv`,
`warmup_<symbol>.csv` or `eligible.csv` recorded a study-4 port blob (the only blob recorded is study 2's MSD port, on
gold's warm-up rows). `bot_filters2.item6_logged`, which `dev` waits for (`require_ready`), finds the lines above:
each names its ports' files on the line itself, as entry 2, item 35 requires. This entry is written before these
ports' merge checks and eligibility (`warmup --ports`), which PREREG 11, step 4 lists before it. That moves nothing:
`dev` still waits for both, and what `warmup` prints is `BUILD.md`'s (4.4). `dv` below is study 4's name for
2021-01-01 to 2026-11-13. Everything is named by kind: no value, count or date of a bar before 2021-01-01 is given.

**(a) What the port work printed or wrote about bars outside `dv` after this plan's freeze.** By PREREG 12, item 6
("When"), whatever the port drafts wrote after about 02:20 IST counts as written after the freeze (about 03:20 IST).
Three stages of work followed.

*The drafts after about 02:20 IST* (workflow `wf_4426aa80-815`, to about 02:55 IST). Study 4's `DEVIATIONS.md`, entry
2, lists them per script and by kind, with where each sits; it also lists the agents' read-backs of their own notes
and the drafts' collected result (`ports_results.json`, about 02:57). In short:

1. **ST, PPST and PMAX.** Nothing: their agents had ended by about 02:05. Their final reports in the collected result
   repeat kinds that PREREG 12, item 6 lists (for example ST's whole-span flips and first-flip bars, and PPST's
   whole-span event counts).
2. **RMI.** Nothing about bars outside `dv`: a passage of `porting/rmi.md` with test counts, and a test summary.
3. **SMB.** In `porting/smb.md`: the exact number of gold 1D bars from each of two later starts, shortly before `dv`, to
   `dv`; that any start up to a date before `dv` gives the same `dv` values; where the six series' exact pivot ties lie
   relative to `dv`; that the swing indexes shift with a later start. The console showed those 1D counts for both
   symbols. The collected result names the date of an SMB pivot tie.
4. **VST.** In `porting/vst.md`, in `tests/test_tradeiq3_ind_vst.py` and in scratch logs that were printed to the
   console: for four later starts, the bars each leaves before `dv` and what it changes on `dv`, and whether the latest
   leaves W 1D bars before `dv`; VS-H's direction against ST's port over the whole span (equal on every bar under ST's
   `ta.supertrend`-like readings, and as written different only before ST's first flip, whose bar range is given), with
   both lines' whole-span flip counts, the flips they do not share and the last bars on which they differ. The test also
   holds a bound on the first bars where the as-written direction may differ, and reports pass or fail.
5. **PS.** The whole of `porting/ps.md`, written then: statements on every bar from the data start; a whole-series count
   of the 1H bars on which two day anchors differ; warm-up lengths; that no label comes before the script's own start
   date; in its section 9, by kind, what scratch runs before 02:20 printed, and the months, inside `e1`, in which the
   outputs of two start dates last differ; and, outcome-adjacent, how gold 1D's runs from two start dates differ in the
   closed and open model trades they carry into the first `dv` bars. Its tests gained checks over every bar (pass or
   fail) and docstring lines that state these findings. The console showed each series' bar count from the data start,
   and that 1H count.
6. **AT.** The whole of `porting/at.md`: per series, the merge bars of two later starts as bar counts and dates (some
   inside `e0`), run B's start dates, how far gold's first bar lies from the data start, the bars after which the line
   and the RSI's two averages merge, BTC 1H's longest zero-volume run (and the longest such run's length on 4H) and the
   merge bar after it, with its date, the start modes, that some readings act only in the first days or months of the
   data, and statements on every bar; and text written and then removed (dates on which readings stop acting, the dates
   by which BTC's zero line is gone, port B's old whole-span count of opposite signals one bar apart). Port B's
   docstring had its section on what the readings change cut back to `dv` facts; it keeps statements that some readings
   act only in the first days or months of the data, and statements on every bar. A comment in port B's test now ties
   its whole-span count of BTC 1H bars with both money flows 0 to the longest outage. For about eleven minutes a test
   comment gave gold 1D's label count from the data start, which a failing test run printed. Scratch logs and the
   console held BTC's zero-volume runs over the whole span, with their merge bars and dates, port B's real-bar test with
   its whole-span constants, port B's old docstring in a diff, and the note's lines that held such dates.

*The drafts' read-backs and collected result.* Their agents read back the notes, tests and docstrings they were editing
(SMB its whole note, VST parts of `vst.md`, PS parts of `ps.md`), and PS read parts of `st.md`; these showed again kinds
listed here. The collected result (`ports_results.json`, about 02:57) holds the agents' final reports: mostly `dv`
counts, but the port B agents' test summaries, the ST reconciliation's counts and the notes and open issues repeat kinds
listed here or in PREREG 12, item 6: PPST's whole-span event counts, PS's label counts from the script's own start date,
ST's whole-span flips and first-flip bars, the date of an SMB pivot tie, the dates of BTC 1H's zero-volume runs, a merge
date inside gold's `e0`, the months in which PS's two start dates last differ, and the dates of the gold 1H flips that
ST's 2-decimal reading moves.

*Study 4's hygiene pass* (02:57-04:00 IST; entry 1 of this file and of study 4's). It reworded quotes and added,
removed or changed no fact about bars. Its copies of the files as they were before it (locally under
`.git/study4_hygiene_before/`, outside the public repository, and in the session's scratch folder) hold the drafts'
facts as they then stood.

*The port-finishing work* (workflow `wf_10df62c4-bd7`, about 04:20-06:05 IST). The reports of its twelve agents are
kept in the session's scratch folder (`study4/ports/ports_finish_results.json`, saved at about 06:08; keys
`add:st:A`, `add:st:B`, `add:rmi:A`, `add:rmi:B` and `record:<key>`), and each porting note gained a section
"Reconciliation of record". For every port (ST, PPST, PMAX, RMI, SMB, VST, AT and PS), the reconciliation of record
ran through the memory lock on `load3`'s bars from each data start to 2026-11-13, with nothing at or after that
instant loaded, recorded counts from `dv` only, and printed pass or fail only. Every check that reads the bars before
2021-01-01 reports pass or fail. A failure names the series, the reading, the check, the keys that differ or `dv`
counts; an error on the real bars is reported by its type; the test runs printed their pass and skip summaries. No
rule was run, no trade list was made and no profit or loss was computed. Beyond that, per port, by each agent's report
and by its note's section of record:

7. **ST.** The two agents that wrote ST-PINE (`pine_supertrend`) in port A and in port B used synthetic bars only and
   loaded no market data; port B's agent planted its mistakes in a scratch copy of port B, beside a copy of port B's
   test, which repeat what those files then held. The record agent dropped the first reconciliation's whole-series
   constants from the tests (bar counts from the data start, the first-flip bars, whole-series flip counts), which stay
   in `st.md` section 7, in port B's docstring and in commit 14e705a, and it kept scratch copies of `st.md` and the
   three test files as they were, which repeat them. Its scratch run printed `dv` counts and pass or fail only. `st.md`
   section 10 names nothing before 2021-01-01 but the plan's data starts (PREREG 2.1).
8. **PPST.** The record agent's scratch scripts printed only `dv` counts, dates inside `dv` and pass or fail; four
   copies of port B with a planted misreading, each beside copies of the three test files, were kept in scratch.
   `ppst.md` section 9 names nothing before 2021-01-01 but the plan's data starts and the claim markets' first store
   months.
9. **PMAX.** The record agent replaced port B's test constants about the whole span (flip counts from the data start,
   the warm-up bars by which two readings give the script's values, whole-span bounds) with `dv` counts and
   pass-or-fail checks, and kept the plan's data starts as checks. It kept scratch copies of `pmax.md` and the three
   test files as they were, which repeat the old constants. Its scratch scripts printed `dv` counts, pass or fail and
   bar times of November 2026 only, and it did not open the drafts' scratch logs. Port B's docstring still holds the
   drafts' whole-span counts, warm-up bars and dates. `pmax.md` section 11 names no date before 2021-01-01.
10. **RMI.** The two agents that wrote RMI-R's line (`osc="rsi"`) in port A and in port B used synthetic bars only; port
    B's agent kept a scratch copy of the committed port B. The record agent fixed port B's `rsi_mfi` under `osc="rsi"`
    (the one mismatch). It kept scratch copies of both ports, of the reconciliation and of port B's test (as committed,
    and as they were before its edits), and copies of port B with a planted misreading or a control, some beside copies
    of the three test files; the copies of port B repeat its committed docstring's whole-span measurements. Its scratch
    outputs hold `dv` counts and pass or fail. `rmi.md` section 9 names nothing before 2021-01-01 but the plan's data
    starts and the claim markets' first store months.
11. **SMB.** The record agent dropped the tests' whole-span constants (bar counts from the data start; in port B's
    real-bar test, whole-span counts, the dates of a pivot tie and of a swallowed break before 2021-01-01, and the 4H
    statistics table's counters and rates). To do so it read the old test files and `smb.md`, and one review diff
    displayed the removed lines again in its session: committed content, of kinds PREREG 12, item 6 lists, copied
    into no file or report. Its scratch probe printed pass or fail over the whole span, `dv` counts, `dv`
    closest-approach shares and `dv`'s length in years. It did not open the drafts' scratch logs or the whole-span
    section of port B's docstring. `smb.md` section 10 names nothing before 2021-01-01 but the start date of the
    later-start check of trap 15, an input of that check, whose result is read on `dv` bars only.
12. **VST.** The record agent dropped the tests' whole-span constants (bar counts from the data start, the dates of BTC
    1H's zero-volume runs, the warm-up bars from which some readings stop changing a value, and a bound on where ST's
    port parts from VS-H), which stay in `vst.md` sections 1-8, in port B's docstring and in commit 14e705a, and it kept
    scratch copies of the two test files as they were, which repeat them. For its sharpness check it planted four
    misreadings in scratch copies of port B, each beside copies of the three test files, and ran the real-bar tests on
    EURUSDm 4H, pass or fail; the copies of port B repeat its docstring's whole-span facts. Reading the repository (the
    plan, `vst.md` sections 1-8, port B's docstring, the draft tests and study 4's `DATA.md`), it saw the facts about
    bars before 2021-01-01 that those files print, and it displayed some: `DATA.md`'s zero-volume, kline-gap and span
    tables, `data_zero_volume.csv`, and the rows of `holes.csv` on USTECm in November 2026 (inside `dv`). The
    reconciliation now compares each series' zero-volume runs with `data_zero_volume.csv` (`DATA.md` part 1), pass or
    fail. Its scratch scan printed `dv` counts, margins and shares, and pass or fail. It did not open the drafts'
    scratch logs. `vst.md` section 9 names no date before 2021-01-01.
13. **AT.** The record agent dropped the tests' whole-span constants (bar counts from the data start, the merge bars of
    two later starts, a label floor counted from the data start, port B's whole-span count of bars with both money
    flows 0, and bounds on the merge of a start one year later), which stay in commit 14e705a and in `at.md` sections
    6 and 9. It reports that it printed or recorded nothing new about bars before 2021-01-01. `at.md` section 10 names
    nothing before 2021-01-01 but the plan's data starts and PREREG 3.5's own example of a start 182 days later.
14. **PS.** The record agent's scratch script printed, per claim market, whether the two ports agree, the tick and the
    `dv` counts. It printed or recorded nothing about a bar before 2021-01-01, and it did not open the drafts' scratch
    logs. Port B's real-bar smoke test keeps its draft design (thresholds over the bars from the script's own start
    date), reported as pass or fail. `ps.md` section 10 names nothing before 2021-01-01 but the year of that start date,
    an input of PS's start-date rows. The SMB agent found that the reconciliation's `real_check` calls `pytest.fail`
    inside its `except` block, so on a failure pytest could print the original error's message through the exception
    chain. Port B's `real_step` (`tests/test_tradeiq3_ind_ps_b.py`) does the same, in a module whose assertions are
    rewritten. No real-bar test failed, so nothing was printed; both helpers are study 4's to fix.
15. **The collected result** (`ports_finish_results.json`) repeats, by value, a few of the constants that the tests no
    longer assert: the warm-up bars of item 9 and of item 12, as bar numbers from the data start, VST's bound, and the
    floors that PMAX's old sanity checks set on whole-span label and bar counts, all committed in 14e705a. Its only
    dates before 2021-01-01 are the plans' (the data starts, and PREREG 3.5's example of a start 182 days later) and two
    start dates that are inputs (PS's own, and that of SMB's later-start check). Its other counts are from `dv` or from
    synthetic bars, or follow from the scripts' code (where each warm-up ends).
16. **Copies and read-backs.** The scratch copies above (of files before an edit, or with a planted misreading)
    repeat what those files held, the drafts' whole-span facts included where a file holds them (PREREG 12, item 6,
    "Where"). The agents that edited a port B file or a test had its committed text before them; only the SMB and VST
    agents report such a display. Both repeat kinds listed here or in PREREG 12, item 6.
17. **This entry.** Writing it, its author read study 4's `DEVIATIONS.md`, `ports_finish_results.json`, the notes'
    sections of record and `ps.md` section 9. They showed again some kinds above (the bar numbers of item 15, the
    months of item 5, the plan's data starts). Its own scans of those texts printed only how many dates they hold. It
    loaded no market data, computed nothing about bars and copies none of those facts here.

**(b) The admission** (entry 2, item 22; entry 4). Each port is admitted as reconciled of record (study 4's PREREG
5.6) at commit 2fc12a3 (29 Nov 2026, 06:08 IST). At that commit port A and port B are identical bit for bit on
`load3`'s bars (gold's and BTC's 1H, 4H and 1D, and, for every port but AT, which has no claim-market row, the claim
markets' 4H), after RMI's one mismatch was fixed in port B; every port test that reads real bars reads `load3`'s, and
study 4's static scan finds no draft load left. The files admitted are port A's, with these git blob ids
(`git rev-parse 2fc12a3:<path>`; a row records the first 12 hex digits, entry 2, item 24):

- `backtesting/research/tradeiq3_ind_st.py`: `c8118961851e907f4ba701cbd5b43ef6ac5ce5d0`
- `backtesting/research/tradeiq3_ind_ppst.py`: `e5615672104308d4557cc8a68707ae29b62a879d`
- `backtesting/research/tradeiq3_ind_pmax.py`: `cf11f7780def37fc90e810272d26289248cb0867`
- `backtesting/research/tradeiq3_ind_rmi.py`: `a3177ee23a8ac28bfd5e0f659a74781bfc342418`
- `backtesting/research/tradeiq3_ind_smb.py`: `08f41ae7875d8625afac5720ba35b171a3d3f843`
- `backtesting/research/tradeiq3_ind_vst.py`: `f68e38651adaa48311310b6716a2941a3709ae63`
- `backtesting/research/tradeiq3_ind_at.py`: `7c4db655d08ebc13db75087f3b2f91f3f7101c8e`
- `backtesting/research/tradeiq3_ind_ps.py`: `5816afb4f15b2632a01aabcbd48ff094dc2dbcb7` (no row reads it)

When this was written, the working tree's files had these blobs. Since 14e705a, commit 2fc12a3 changed two of them:
ST's gained `pine_supertrend` beside `st`, which is unchanged, and RMI's gained the input `osc`, whose default
(`"rsi_mfi"`) gives the committed port's bits on synthetic and real bars (`rmi.md` section 9). This round calls each
port with the script's defaults (`port_run`), so it reads the values it would have read at 14e705a. A later change of
a port before this round's freeze reruns every round 2 row that reads it, and everything chosen from those rows,
logged in this file (PREREG 3.2); the recorded blobs make those rows stale (entry 2, items 24 and 29). After this
round's freeze, a change is a deviation of both studies, and the exam runs on the blob that `FINALISTS.md` records.

**(c) What it can move.** Nothing. The plan is frozen, so no rule, filter, window, threshold or row changes because of
what (a) lists (PREREG 12, item 6). The admission fixes which port blobs the rows of ST, PMAX, PPST, AT, RMI, VST and
SMB (and the Turtle's exits) read; it moves no value. Can move: no result.

(Checked and corrected before any result, 29 Nov 2026.)

## 7. The eligible sets of the filters that read a study-4 port (PREREG 4.5), fixed before their Development runs

Written on 29 Nov 2026 at about 09:35 IST. `warmup --ports st,ppst,pmax,rmi,smb,vst,at` fixed the eligibility of the
21 port filters in `BUILD.md` and `eligible.csv` before their first Development run (gold at 07:28 IST, BTC at 09:27
IST; the runs followed at 07:29 and 09:27). Named by kind; no value about bars before 2021-01-01.

- **Gold** (each of the five gold bases): 26 of 31 singles eligible, the plan's 24 plus DE50-D1 and SMB-D1, whose
  conditions in 4.5 held. **BTC** (Top 2 and the Turtle): 26 of 31, the plan's 25 plus SMB-D1, whose condition held.
  The Turtle's seven exits are all eligible, as the plan expects.
- Not eligible on every base, as the plan says: PSX-D1 and E200-D1 (not examinable on T0) and VST-H1, VST-H4, VST-D1
  (information only, the licence). Nothing is missing from the expected sets and nothing lies beyond them.
- **What it can move.** Nothing: the sets are those the rule fixed before any port-filter result existed.
