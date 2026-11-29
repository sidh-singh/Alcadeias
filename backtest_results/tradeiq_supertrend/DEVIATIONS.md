# Deviations from the pre-registration

Each entry is written before the result it could affect exists: the date, what changed against `PREREG.md`, why, and
which results it can move. Entries are appended, never edited.

`PREREG.md` was frozen on 29 Nov 2026 at about 03:20 IST (sha256 in `PREREG.md.sha256`).

## 1. The hygiene pass on the port files (29 Nov 2026, 02:57-04:00 IST), before any rule result

PREREG 11, item 9, announces it. Workflow `wf_0f36d45f-300` (one agent per script, then a check) reworded every verbatim
quote of a Pine source line in the port files (port A, port B, their three test files) and in `porting/<key>.md`,
because the owner's rule is that Pine source text is never copied into this public repository. Afterwards three short
fragments were reworded by hand (in `tests/tradeiq3_oracle_pmax.py`, `tests/test_tradeiq3_ind_st_a.py`,
`backtesting/research/tradeiq3_ind_st.py` and `porting/st.md`; docstrings and the note only).

- **What changed.** 1,234 quotes in all (ST 107, PPST 89, RMI 206, PS 174, PMAX 192, SMB 103, VST 223, AT 140) became
  plain English or neutral math; every source line reference (l.N, LN) was kept. Executable code was not changed. A line
  scan for source lines of 30 and of 20 characters now finds quotes only in executable code (the test transcriptions and
  the oracle counters), where a formula written in Python is the port itself. Parameter and alert titles are kept as
  names.
- **The syntax-tree check.** For each of the 40 Python files the tree without docstrings was compared before and after.
  33 are identical. The other 7 differ only in 26 string constants, all error messages in raise calls, whose old text
  quoted the scripts' own messages (the old text is kept only in the local record below). No structure changed. The new
  messages:
  - `backtesting/research/tradeiq3_ind_pmax.py` line 520: "ZLEMA's input (src plus its change over the lag)"
  - `tests/tradeiq3_oracle_pmax.py` line 782: "ZLEMA's input (src plus its change over the lag)"
  - `tests/tradeiq3_oracle_ppst.py` line 444: "factor: a number >= 1 is expected (the minimum of l.7), got "
  - `tests/tradeiq3_oracle_ppst.py` line 536: ": the two ATR call sites (l.33, l.34) disagree ("
  - `backtesting/research/tradeiq3_ind_ps.py` line 441: ": the timeframe in seconds is required (time-based charts
    only)"
  - `backtesting/research/tradeiq3_ind_ps.py` line 443: "the timeframe must be a positive number of seconds (a
    time-based chart)"
  - `backtesting/research/tradeiq3_ind_ps.py` line 446: "the timeframe must be a positive number of seconds (a
    time-based chart)"
  - `backtesting/research/tradeiq3_ind_ps.py` line 539: "the EMA lengths must rise (Fast < Slow < Trend)"
  - `backtesting/research/tradeiq3_ind_ps.py` line 541: "the target multiples must rise (TP1 < TP2 < TP3)"
  - `backtesting/research/tradeiq3_ind_ps.py` line 543: "the TP1 and TP2 partial closes must add up to less than 100%"
  - `backtesting/research/tradeiq3_ind_ps.py` line 545: "the date window is empty: start has to precede end"
  - `backtesting/research/tradeiq3_ind_ps.py` line 547: "an HTF that is on must be a strictly higher timeframe; empty or
    Off turns it off"
  - `backtesting/research/tradeiq3_ind_ps.py` line 549: "Session days: only the digits 1 to 7 (Sunday .. Saturday) may
    appear"
  - `backtesting/research/tradeiq3_ind_ps.py` line 552: "Session hours: HHMM-HHMM is expected, such as 0930-1600"
  - `backtesting/research/tradeiq3_ind_ps.py` line 600: "mintick: ticks below 1e-8 are not supported (they would need
    another precision model)"
  - `tests/tradeiq3_oracle_ps.py` line 914: "Session days: only the digits 1 to 7 (Sunday .. Saturday) may appear"
  - `tests/tradeiq3_oracle_ps.py` line 916: "Session hours: the spec has to begin with HHMM, such as 0930-1600"
  - `tests/tradeiq3_oracle_ps.py` line 1048: "the timeframe must be a positive number of seconds (a time-based chart)"
  - `tests/tradeiq3_oracle_ps.py` line 1054: "mintick: ticks below 1e-8 are not supported"
  - `tests/tradeiq3_oracle_ps.py` line 1086: "the EMA lengths must rise (Fast < Slow < Trend)"
  - `tests/tradeiq3_oracle_ps.py` line 1088: "the target multiples must rise (TP1 < TP2 < TP3)"
  - `tests/tradeiq3_oracle_ps.py` line 1090: "the TP1 and TP2 partial closes must add up to less than 100%"
  - `tests/tradeiq3_oracle_ps.py` line 1092: "the date window is empty: start has to precede end"
  - `tests/tradeiq3_oracle_ps.py` line 1096: "an HTF that is on must be a strictly higher timeframe; empty or Off turns
    it off"
  - `backtesting/research/tradeiq3_ind_vst.py` line 705: "k = n_ = 1 (n = 1): the script's outer sort loop (l.116, from
    0 to n1 - 2) counts down from 0 to -1 in Pine and then reads index 1 of the one-element distances array (l.118), a
    runtime error on bar 0"
  - `tests/tradeiq3_oracle_vst.py` line 417: "). With n = max(k, n_) = 1 Pine's inner sort loop (l.117, j from 0 to n1 -
    i - 2 with a step of 1) counts down from 0 to -1, so l.118 reads index 1 of the one-element distances array and the
    script stops on its first bar (reading 18; loops='up' reads the loop as empty)"
- **Tests after the pass.** Every port's three test files pass, real-bar parts included, through the memory lock: ST
  214, PPST 418, RMI 314, PS 243, PMAX 874 (6 skipped), SMB 232, VST 514, AT 294.
- **The record.** The 48 files as they were before the pass, and a JSON record with every changed literal and the sha256
  of each file before and after, are kept outside the public repository (locally, under `.git/study4_hygiene_before/`).
  No sealed value was added, removed or changed: the pass rewords source quotes only.
- **What it can move.** No result. The ports compute the same values; only messages and documentation changed.

## 2. The port work after about 02:20 IST, by kind (PREREG 11, item 9, After the freeze)

Written on 29 Nov 2026, before any rule result exists. PREREG 11, item 9 lists by kind what the port work (workflow
`wf_4426aa80-815`) had printed or written about bars outside `dv` by about 02:20 IST. The work went on until about
02:55 IST, when its last agent ended, and its collected result was saved at about 02:57. This entry lists, per script
and by kind, what it printed or wrote about bars outside `dv` after about 02:20, and where each kind sits. No value,
count or date of those bars is given. The list comes from the modification times of the scratch files under
`study4/ports/<key>/`, from the copies of the port files that the hygiene pass made in the session's scratch folder
before it changed them (they keep each file's time as the port work left it), and from the agents' own session
records, which show what each command printed.

- **ST, PPST and PMAX.** Their agents had ended by about 02:05 IST. They wrote nothing after 02:20; their final reports
  sit in the collected result (the last item).
- **RMI** (its agent ended at about 02:25).
  - `porting/rmi.md` (02:25): one passage changed, the final test run's counts and time.
  - Scratch `rmi/recon/final_run.log` (02:24): the pytest summary.
  - Nothing about bars outside `dv`.
- **SMB** (ended at about 02:35).
  - `porting/smb.md` (changed 02:20-02:21): the exact number of gold 1D bars from each of two later starts, both
    shortly before `dv`, to `dv` (section 8, item 2; the BTC count of the same kind there is older); that any start up
    to a fixed date before `dv` gives the same `dv` values; that the one exact pivot tie of the six series lies before
    `dv`; that the swing indexes shift with a later start. The other changes correct counts of readings and tests.
  - Printed to the console: those 1D bar counts for both symbols (from a check started before 02:20), and the close,
    level and swing of one `dv` bar.
  - No test or port file changed. The last test run printed its pass count only.
- **VST** (ended at about 02:33).
  - `porting/vst.md` (changed 02:22-02:32). Section 4, row 24: for later starts (182 days after the data start, and
    three dates before `dv`), whether every `dv` bar keeps its bits; for the two latest, the `dv` bars whose values
    change (counted on `dv`, with the date of the last one); and that the latest leaves fewer than W bars before `dv`
    on 1D. Section 5, item 3, the third opinion for VS-H: ST's port with its `ta.supertrend`-like readings gives VS-H's
    direction on every bar of the six series, and its bands and line after the first bars; as written, its direction
    differs only before ST's first flip, whose bar range over the six series it gives. Section 7, item 5; the test-run
    line; wording.
  - `tests/test_tradeiq3_ind_vst.py` (changed 02:21-02:22): a real-bar test asserting that identity on every bar, with
    a bound on the first bars where the as-written direction may differ, and one docstring line. It reports pass or
    fail.
  - Scratch `vst/recon/real3.json` and `real3.log` (02:20): per series and volume, for four later starts, the bars
    before `dv`, the `dv` bars with a changed value, discrete value or signal, and the last bar that differs.
    `vst/recon/real4.json` and `real4.log` (02:20): VS-H's line against ST's over the whole span, with both lines'
    whole-span flip counts, the flips not shared, the bar from which the directions agree and the last bars on which
    the bands and the line differ. `vst/recon/final_all.log` (02:31): the test summary.
  - Printed to the console (from 02:20:48): the content of `real3.log` and `real4.log`, then that of `real4.json`.
- **PS** (ended at about 02:55).
  - `porting/ps.md` (written at 02:36, last changed at 02:54), the whole note. Outside `dv` it holds: statements on
    every bar from the data start (the two ports agree on all 105 outputs; on 4H the 17:00 New York day starts on the
    UTC day's bars for both symbols; SNP-NY 4H and SNP-AA 4H and 1D give every key as SNP); the number of 1H bars, over
    the whole series, on which those two days start differently (section 8, item 2); that with the script's own start
    date there is no label before that date; on gold 1D, that the runs from the two start dates carry different closed
    model trades into the first `dv` bars and that neither holds an open one there (section 4, row 2; outcome-adjacent);
    warm-up lengths; and section 9, its disclosure, which describes the scratch runs' whole-span label totals by kind
    and names the months, inside `e1`, in which the outputs of the two start dates last differ.
  - `tests/test_tradeiq3_ind_ps.py` (changed 02:37-02:49): checks over every bar of the whole series (the 4H day
    anchors; SNP-NY 4H and SNP-AA 4H and 1D equal to SNP), the year rule of the recorded `dv` counts, the start-date
    check with BTC's tick volume on `dv`, and docstring lines stating these findings. They report pass or fail.
  - Port B's docstring (`tests/tradeiq3_oracle_ps.py`, 02:21): the wording of its tick prices; no bar data.
  - Scratch `ps/recon/years.py` (02:21) and `ps/recon/anchor4h.py` (02:37), scripts that saved no output. Printed to
    the console: each series' bar count from the data start, the number of 1H bars on which the two day anchors
    differ over the whole series (none on 4H), and whether the `dv` labels per year agree under two year rules (they
    do).
  - The PS reconciliation disclosure (`ps.md` section 9, and the third open issue of the agent's final report): its
    scratch runs, all before 02:20, printed the whole-span label totals (long, short, RE) for both start dates, both
    BTC volumes and no volume; the bar where the outputs of the two start dates last differ; and, on `dv` only, the
    model trade's exits by reason, its target touches and its step stops (outcome-adjacent; kept only in a scratch file
    from before 02:20 and on the console, and in no note or test).
- **AT** (ended at about 02:36).
  - `porting/at.md` (written at 02:21, last changed at 02:35), the whole note. Outside `dv` it holds: per series, the
    merge bars of two later starts (7 and 182 days after its first bar), as bar counts and dates (most in the warm-up,
    several inside `e0`; one 7-day merge, inside gold's `e0`, is named as deciding nothing), with run B's start dates
    and how far gold's first bar lies from PREREG 3.5's data start; the bars after which the line merges, and after
    which the RSI's two Wilder averages merge bit for bit; BTC 1H's longest zero-volume run (its start and length, as
    PREREG 2.3 has them, and the length of the longest such run on 4H) and the merge bar after it, with its date; the
    start modes (gold, and BTC 4H, in up mode; BTC 1H and 1D on the zero line for hours or weeks), and that some
    readings act only in the first days or months of the data; statements on every bar (the ports agree; no MFI or RSI
    is ever exactly 50; no raw signal follows one of the other side by one bar; traps 4 and 15 change nothing; a cut at
    2021-01-01 changes nothing before it); and section 9, item 7, its own list of these kinds.
  - Written into `at.md` and removed by the agent before it ended (between 02:21 and 02:34): the dates on which three
    readings stop acting in the first days or months of the data, the dates by which BTC's zero line is gone, and how
    often port B's old docstring had counted opposite raw signals one bar apart over the whole span.
  - Port B's docstring (`tests/tradeiq3_oracle_at.py`, changed 02:22-02:27): its section on what the readings change
    was cut back to `dv` facts. It keeps statements that some readings act only in the first days or months of the data,
    and statements on every bar. The old text survives in the scratch copies (PREREG 11, item 9).
  - Port A (`backtesting/research/tradeiq3_ind_at.py`, 02:27): one docstring paragraph rewrapped.
  - `tests/test_tradeiq3_ind_at.py` (changed 02:22-02:33): the threshold of a real-bar check, whose comment gave gold
    1D's label count from the data start for about eleven minutes, until the agent replaced it with one without a
    count; comment wording about run B's start; checks on synthetic bars. Its merge bars and its whole-span bar counts
    were written before 02:20 (PREREG 11, item 9 lists AT's merge bars in the tests, and per-series bar counts as a
    kind).
  - `tests/test_tradeiq3_ind_at_b.py` (02:24): the comment of the constant that counts BTC 1H's bars with both money
    flows 0 over the whole span now ties it to the longest outage. The constant itself is older.
  - Scratch `at/recon/real2.json` and `real2.log` (02:20): `dv` counts, and BTC's zero-volume runs of 14 or more bars
    over the whole span, with their start, length, merge bar and its date. `pytest_recon_real.log` (02:22): a failing
    run of that threshold check, which printed gold 1D's label count from the data start. `verify_tp.py` (02:24) and
    `final.log` (02:33): `dv` facts and the test summary.
  - Printed to the console: the content of `real2.log`; that failing assertion; port B's real-bar test, read back with
    its constants and bounds (the whole-span count of BTC 1H bars with both money flows 0, and the bounds on the merge
    of a start one year later); a diff of port B against its copy from before the reconciliation, which repeated the old
    docstring's whole-span facts; a listing of the note's lines that still held dates before `dv` (the data starts, run
    B's start dates, the merge table, the merge inside gold's `e0`, and the zero-volume run and its merge), made just
    after other such dates were removed from it; cross-checks of the note's `dv` tables.
  - The AT reconciliation disclosure (`at.md` section 9, item 7, and the first open issue of the agent's final report)
    lists these kinds.
- **Read-backs.** The agents above also read back the notes, tests and docstrings they were editing (SMB its whole note,
  VST parts of `vst.md`, PS parts of `ps.md`), and PS read parts of `st.md` as a model for its own note. These showed
  again kinds listed here or in PREREG 11, item 9, and are not listed one by one.
- **The collected result.** Scratch `ports_results.json` (about 02:57): the final reports of the 24 agents. Their
  counts are mostly `dv` counts, but the port B agents' test summaries, the ST reconciliation's counts, and the notes
  and open issues repeat kinds listed above or in PREREG 11, item 9: for example PPST's whole-span event counts, PS's
  label counts from the script's own start date, ST's whole-span flips and first-flip bars, the date of SMB's pivot tie,
  the dates of BTC 1H's three zero-volume runs, a merge date inside gold's `e0`, the months in which PS's two start
  dates last differ, and the dates of the gold 1H flips that ST's 2-decimal reading moves.

**What it changes.** Nothing: no rule, filter, window, threshold or row changes because of it, since the plan is
frozen (PREREG 11, item 9). None of it is a profit, a loss, a trade list or a score of a rule, and its outcome-adjacent
kinds are those that item already names (here PS's model exits, on `dv` only, and whether a model trade from before `dv`
is still open on gold 1D's first `dv` bars). Three findings of entry 3 rest on bars outside `dv`: SMB's late 1D merges
(item 18), BTC's zero-volume runs (item 21) and the bit-for-bit merge of AT's RSI averages (item 31). None decides
anything by itself. `DATA.md`'s merge checks and zero-volume checks, which PREREG 3.4 allows to read those bars, decide
the first two. The third is information only, because 3.5 Part 2 does not compare such levels. Item 2's remark that ST's
flips and `ta.supertrend`'s differ only in the warm-up rests on such bars too; it is information only, since entry 5
compares trade lists on `dv` only.

## 3. The readings the ports settled (porting/<key>.md)

Written on 29 Nov 2026, before any rule result exists. Each porting note ends with the readings it proposes for this
file: section 9 of `st.md`, `pmax.md` and `at.md`, and section 8 of `ppst.md`, `rmi.md`, `ps.md`, `smb.md` and
`vst.md`. They are logged here as the port work left them. Each reads the script, the spec or the plan where they are
silent, or records a fact the ports found. Unless an item says otherwise, it changes no signal of any row on the
study's bars, and the counts behind it are on `dv`; items 18, 21 and 31 rest on bars outside `dv`, described by kind
only.

1. **ST: `max` and `min` of two zeros (l.14, l.17).** Of +0.0 and -0.0, `max` gives +0.0 and `min` gives -0.0,
   whatever the order (IEEE 754-2019's maximum and minimum, as in JavaScript and Java). The spec's trap 12 says only
   that an operand is returned. Can move: nothing on these bars, whose prices are positive; only a bit-for-bit
   comparison at a price of exactly zero.
2. **ST: ST-PINE is not a distinct control on these bars** (information for 6.1). A scratch transcription of
   `ta.supertrend(3, 10)` gives the same flip bars as the script on all of `dv` on all six series, and so does the
   ports' combination of `ta.supertrend`'s readings, which the test asserts. The note finds the only differences in the
   warm-up, before 3.3's hard floors, so the same holds on the exam windows. So the six ST-PINE rows (LS and LO on 1H,
   4H and 1D, with F0, X0 and S2) trade the signals of ST's rows with the same tokens. The note asks that the
   duplication be recorded before any result (entry 5 does so), and that a common `ta.supertrend` port confirm it. By
   5.6 there is no common module, so ST-PINE's built-in lives in the ST port and is reconciled there. Can move: through
   entry 5, which of the two rows is named, and the trial count of 7.9.
3. **PPST: a NaN made by the arithmetic is na.** Pine's float na is NaN, so an inf - inf counts as na in `max`, `min`,
   `nz`, the conditions and the centre's na test. Port A did so; port B now does too (the reconciliation's one
   mismatch). Can move: nothing on the study's bars; only values that overflow to infinity.
4. **PPST: the ATR after an overflow.** With an ATR period of 1 and a true range that overflows, the ATR is NaN and
   stays NaN, as study 1's `tradeiq_ind.atr` does (spec 3.5 requires it bit for bit), where TradingView's reference
   `pine_rma` would restart its average. Can move: nothing; no row uses a period of 1 and no market overflows.
5. **RMI: `math.min` and `math.max` of two zeros (L52; also L21-L22)**, as in item 1. Can move: nothing on these bars.
6. **RMI: the scope of trap 5's alternative.** "x / 0 is na" is read as a rule of the platform and applied to every
   division of the script (L23 under the reference RSI, L24, L59, L62), not only to the MFI's. Can move: nothing under
   the script's readings; the alternative serves the counts, and alone on these bars it changes only the MFI.
7. **RMI: the outputs under an alternative reading (traps 10, 11)** are the values of their script expressions as the
   script read that way computes them: under the simple range mean, L59's weight is the range itself; under the
   close-term delay, `m` holds the delayed term. Can move: display outputs only; no row reads them.
8. **RMI: trap 2 is harmless only under the SMA seed** (information). Under the first-value seed of trap 3, `down`
   keeps -0.0 at the start. Can move: nothing; no signal can differ.
9. **RMI: RMI-R's RSI-only line** (not a reading; open when the port work ended). 5.6 and 6.3 need an input in both
   ports that puts RSI(14) in place of x in L31-L37, the levels unchanged, reconciled bit for bit on the real bars.
   Neither port had it then. Both have gained one since (`osc`), with the reconciliation of record, whose entry is to
   log it (item 34). Can move: nothing until then; the six RMI-R rows of each symbol read it.
10. **PS: the start date** (6.4: "the porting notes count, on `dv`, the labels that differ"). The count is 0 on all
    six series, with both BTC volumes: every output is the same on `dv` from the first `dv` label on. So SNP-2020's
    two rows trade SNP 4H's labels on `d`, `v` and `dv`. The two differ on the exams, where the script's own start
    date leaves no label before it. Can move: through entry 5, as in item 2.
11. **PS: SNP-NY on 4H is identical to SNP.** 17:00 New York is 21:00 or 22:00 UTC, inside the 20:00-24:00 bar, so on
    UTC 4H bars the New York day starts on exactly the bars where the UTC day starts, in winter and in summer, and
    every output is the same on every gold 4H bar. SNP-NY's two rows (gold, 4H, LS and LO) trade SNP 4H's signals.
    On 1H the 17:00 day would change 35 gold labels on `dv`, but the plan is frozen and the rows stay on 4H. Can move:
    through entry 5, as in item 2.
12. **PS: SNP-AA on 4H and 1D is identical to SNP.** "A+ and A" (0.65) and the Swing preset's minimum (0.6) ask for
    the same whole number of factors: 5 of 7 on 4H and 4 of 6 on 1D. So SNP-AA's 4H and 1D rows (LS, LO) trade SNP's
    signals on every window. On 1H (the Default preset's 0.5) it asks 5 of 7 instead of 4, and differs; "A+ Only"
    (0.8) differs on every timeframe. Can move: through entry 5, as in item 2.
13. **PS: the two unverified conventions of its section 5** (the day an overnight or 24-hour session belongs to; the
    float of a tick that is not a power of ten) concern no row: every row keeps the "Info only" session, and every
    market's tick is 10^-digits. Can move: nothing.
14. **PMAX: `max` and `min` of two zeros (L77, L80)**, as in item 1. Can move: nothing on these bars.
15. **PMAX: prices that overflow a double are refused.** Both ports refuse bars whose source, true range or ZLEMA input
    overflows (beyond about 9e307): Pine's handling of infinities is undocumented, and study 1's helpers refuse an na
    inside a series. Can move: nothing on any market.
16. **PMAX: what the note leaves to later** (not readings). It confirms 6.5 and reading 21 as written: the labels are
    the flips on every bar, and the source is hl2. The reconciliation of record on `load3`'s bars and on the claim
    markets' 4H bars is 5.6's, and the merge check (W = 53) belongs to `DATA.md` part 2. Can move: nothing.
17. **SMB: two non-default readings, settled at the reconciliation.** Under "testing first" the span and the levels
    come from the swing that `MS` returns; under "keeping the highest" an equal swing replaces the level. They serve
    sensitivity counts only, never a rule. Can move: nothing.
18. **SMB: its warm-up is longer than its first swing** (3.5). W = 50 is the first confirmable swing, but the state
    keeps the last swing of each side until a newer one replaces it, which on 1D can take months. The note's later 1D
    starts, shortly before `dv`, still change `dv` levels on both symbols and `dv` signals on gold; on 1H and 4H the
    two runs merge much sooner. 3.5 already asks a merge check for SMB (events, state and levels), and that check
    decides: `DATA.md` part 2 should expect SMB's 1D merge bars long after bar 50, and a series that has not merged on
    a window is not examinable there. Can move: the examinability of SMB's 1D series on the exam windows, as the merge
    check finds it; nothing on `dv`.
19. **SMB: values before the first signal.** `tp`, `tp1`, `tp2` and `sl` are 0.0 before the first signal (the script's
    starting value, L84-L87), not missing, so a rule reads them only on and after a signal bar, as SMB-X does. The
    swing indexes are float64 so that they can be missing before the first swing. Can move: nothing.
20. **SMB: the counters** (`total`, `tp1s`, `tp2s`, `tp3s`) count from the first bar given, so they depend on the
    start. No rule reads them; they are compared between the ports and never printed (3.4, 5.6). Can move: nothing.
21. **VST: BTC 1H's Binance volume has three zero-volume runs of ten or more hours, not one.** The note was written
    against an earlier text of the plan. As frozen, PREREG 2.3 and 3.5 Part 3 name all three and read them as Part 3
    says: a run with a bar inside a window's span makes the series "not examinable (data)" there, and a run that ends
    before the span is a warm-up event, settled by a merge check that starts after it. None lies inside `d`, `v` or
    `dv`, and the tick volume has none. `DATA.md` part 1 lists the runs, and part 2's zero-volume checks decide per
    series and window (6.7). Can move: the examinability on `e0` and `e1` of BTC's 1H VST series on Binance volume,
    and so of the rows that read VST's line, as 3.5 and 6.12 expect; nothing on the selection windows.
22. **VST: an overflow's na inside `ta.ema`, `ta.rma` and `ta.atr` is carried on**, as study 1's helpers do (spec
    section 3 makes them the built-ins), where TradingView's reference code would restart the average; the same choice
    as item 4. Can move: nothing; only values beyond about 1.8e308.
23. **VST: k = n_ = 1 is a runtime error of the script** (its sort loop then reads past a one-element array on the
    first bar), and both ports refuse it. Can move: nothing; every row uses k = 3 and n_ = 10.
24. **VST: VS-H is the VST ports' hl2 centre.** With the centre (high + low) / 2, l.63-83 are `ta.supertrend(3, 10)`,
    and the vote and the signals follow unchanged; the two ports agree bit for bit on all nine real series. VS-H's
    rows read the VST port with `centre="hl2"`. The note's other proposal, a common `ta.supertrend` tested against it,
    follows 5.6 instead: there is no common module, and VS-H's built-in lives in the VST port. Can move: the code path
    of the six VS-H rows of each symbol; nothing else.
25. **AT: the scopes of four readings, fixed at the reconciliation.** Trap 3's running order is L.8's SMA only; trap
    12's strict cross changes only a tie on the previous bar; trap 9's "na" division covers both divisions of the
    MFI; trap 6 is bar 0 only. Each follows the spec's wording and the script's call sites. Can move: nothing under the
    script's readings; they define the alternatives used for counts.
26. **AT: `math.max` of two zeros in L.8's true range** is +0.0 whatever the order, as in item 1. Can move: nothing.
27. **AT: AT-ALT trades AT's signals on `dv`** (information for 6.8). The labels never repeat a side on `dv` on any of
    the 15 series, because no raw signal follows one of the other side by one bar there. So "a repeated same-side
    label is not a signal" removes nothing, and AT-ALT's two rows (4H, F0, X0, S2; LS and LO) trade the signals of
    AT's rows with the same tokens. The exam windows were not counted. Can move: through entry 5, as in item 2.
28. **AT: AT-C is AT one bar later, almost exactly** (information). The Confirmed alarm differs from the label shifted
    by one bar on 0 to 2 alarms per series on `dv`, each a case where the label shows and the alarm stays silent. Can
    move: nothing; AT-C keeps trades of its own.
29. **AT: AT-TICK** (information for 6.8 and 2.3). With BTC's tick volume, 81 to 89 % of the labels are the same bar
    and side as with the Binance volume on `dv`. Can move: nothing.
30. **AT: the traps that cannot bite on `dv`.** No MFI or RSI is ever exactly 50, no close, low or high ever equals the
    line, the two MFI sums are never 0 together, and no two raw signals of opposite sides are one bar apart. The rows'
    signals do not depend on those readings there. Can move: nothing on `dv`.
31. **AT: the RSI of two starts merges bit for bit** (information, its section 6). The RSI's two Wilder averages, run
    from two starts, became equal bit for bit, which 3.5 Part 2 expects never to happen for such levels. Part 2 does
    not compare them, and Part 1's formula governs AT-R. Can move: nothing.
32. **AT: what the AT work printed about bars outside `dv`** (its item 7) is logged in entry 2.
33. **The findings that bear on rows, and where each is handled.**
    - Rows that trade the same signals on `dv` as an earlier row of their table: ST-PINE and ST (item 2), AT-ALT and
      AT (item 27), SNP-NY 4H and SNP 4H (item 11), SNP-AA 4H and 1D and SNP (item 12), and SNP-2020 and SNP on the
      selection windows (item 10). `ppst.md` shows one more case (its section 4, row 1, and section 7, item 1): on `dv`
      the other pivot-tie readings move flips on gold 1H only, so the three PP-TIE rows (4H, LS) trade PP's signals
      there. Entry 5 handles all of them.
    - The three BTC 1H zero-volume runs (item 21): `DATA.md` part 2, as 3.5 Part 3 says.
    - SMB's late 1D merges (item 18): the merge check.
    - None of them changes a rule, filter, window, threshold or row: the rows stay as section 6 lists them.
34. **Not logged here.** The reconciliations of record on `load3`'s bars (5.6; 9.2, step 5), written after the freeze,
    add sections with readings of their own: `ppst.md` section 9, `ps.md` section 10, `pmax.md` section 11 and `smb.md`
    section 10, and, written after this entry, `st.md` section 10, `vst.md` section 9, `at.md` section 10 and `rmi.md`
    section 9. They need an entry of their own before `run`.

## 4. The drafts begun before the freeze (PREREG 11, item 6), their reports and their readings

Written on 29 Nov 2026, before any rule result exists. PREREG 11, item 6 discloses three drafts begun before the
freeze, from the plan's text as it then stood: the shim (`backtesting/research/tradeiq3_market.py`, with
`tests/test_tradeiq3_market.py` and the static test `tests/test_tradeiq3_static.py`), the filters
(`tradeiq3_filters.py`, with `tests/test_tradeiq3_filters.py`) and the shared rule layer (`tradeiq3_rules_common.py`,
with `tests/test_tradeiq3_rules_common.py`). Each was built, checked by two reviewers (against the plan, and for
execution or look-ahead) and fixed, in workflows `wf_e6cd75e4-eee` and `wf_19f919f2-b8b`. Their final reports are kept
in the session's scratch folder (`study4/build/base_report.json` and `study4/build/rules_common_report.json`). Round
2's `bot_filters2.py`, drafted at the same time, belongs to round 2's `DEVIATIONS.md`.

- **When (IST).** The builders ran from about 01:57 to 02:52 (the filters to 02:24, the rule layer to 02:48, the shim
  to 02:52), the reviews from 02:24 to 03:20, and the fixes from 02:49 to 03:06 (the filters), 03:13 to 03:42 (the
  rule layer) and 03:20 to 04:20 (the shim); an integration check ran from 04:20 to 04:54. The plan was frozen at about
  03:20. The filters' two reviews (02:24-02:49) read the plan as edited at about 02:19. Their fixer re-read it as edited
  at 03:00:59 and found 3.5's table, 5.1-5.5 and the row tables of 6.1-6.11 unchanged (item 51). The shim's and the rule
  layer's reviews (02:48-03:20) read it across that edit; the shim's plan review checked the text as it stood at 03:00,
  and the rule layer's plan review found that the edit left the sections it checks unchanged in substance, but for 7.1's
  wording. The freeze's last edit, at about 03:18, changed only disclosure wording: that the port work had ended, its
  hygiene pass, and 11, item 6's sentence on the drafts' briefs and reports. So the reviews hold for the frozen text.
- **What they loaded and printed.** Each report says that its tests and checks ran on synthetic markets only: no store
  month and no Binance file was read, no rule ran on market data, and nothing was printed about real bars. The one
  exception is the shim's real-bar equivalence test (4.1). It is opt-in (`TRADEIQ3_REAL_EQUIV=1`, through the lock for
  memory-heavy jobs) and skips until `PREREG.md.sha256` exists. The shim's fixer ran it twice, at about 04:08 and 04:17
  IST, after the sha256 was written (03:19): `load3` read gold's and BTC's M1 bars, and BTC's klines, from their data
  starts to 2024-01-01, the test kept only the M1 bars of 2021-01-01 to 2024-01-01 before computing anything, ran seeded
  random Execs (no study row) through the shim and through study 2, and printed "2 passed" both times.
- **The check of item 6.** The reports were read for this entry. By kind, they hold two things about real bars before
  2021-01-01. The rule layer's plan review (its first finding, written at about 03:10 IST, before the freeze) states
  BTC's approximate price level at a time inside BTC's sealed windows. It came from general knowledge (that agent loaded
  no data) and serves to argue that a market's tick cannot be inferred from its prices. Some reports also repeat dates
  and times that the frozen plan itself gives: gold's first tick and the markets' data starts (2.1), the first M1 bar of
  gold's `e0` after the archive's hole (3.1, 3.3) and the first-ready date of gold's weekly row (3.5). No other value,
  count or date of a real bar before 2021-01-01 is given. None of it is a profit, a loss or a value of a rule, and no
  rule, filter, window, threshold or row changes.

The readings follow, one item each: what it decides, and what it can move. None changes a rule, filter, window,
threshold or row of section 6; each says how the harness, the filters or the rule layer carry the plan out where it is
silent.

**The shim: the builder's readings.**

1. **The Binance last_day (2.3).** The shim loads BTC's klines with last_day = the later of the day of the market's
   last M1 bar and 2026-11-26 (study 1's `BINANCE_LAST_DAY`); an earlier explicit last_day is refused, and a missing
   file raises `FileNotFoundError`. 2.3's text says the day of the market's last M1 bar. The hours returned are the
   same, because `load_binance` cuts at the market's end, while the letter of 2.3 would need daily kline files that
   are not on disk for markets cut before 2026-11-26 (7.5's look-ahead cuts, the exam's cuts). A reviewer called it a
   deviation from the letter of 2.3, and it is logged as one here. Can move: no volume of any hour; it lets cut
   markets load.
2. **Data starts.** `DATA_START` is each store's first month, as in 2.1's table; a missing store month inside a
   market's span raises (`store.load_m1` would skip it silently). Can move: nothing.
3. **Data ends.** Gold 2026-11-26, BTC 2026-11-27, EURUSDm and GBPUSDm 2026-11-16, USTECm 2026-11-13 21:55 and US30m
   21:54, as 2.1 has them. USDJPYm and the five FX and silver transfer markets get 2026-11-16 00:00 as an upper bound
   with no pinned last tick, so the store's last-tick check runs for gold, BTC, EURUSDm, GBPUSDm and USTECm only. A
   reviewer's note, accepted: USDJPYm's minute is pinned from `DATA.md` by a logged entry before the exam, and the
   transfer markets' after both freezes and before `tr`. Can move: nothing before both freezes, when nothing past
   2026-11-13 is loaded.
4. **Timeframes.** `TMarket3` serves 1H, 4H, 1D and 1W (1W only for FS's dashboard) and refuses M5 and M15 (2.2). Can
   move: nothing.
5. **R14 (4.4).** It is 2 x ATR(14) of the lane's signal timeframe at the trade's bar (a market entry's decision bar,
   or the bar of a stop order's fill), and NaN where that ATR does not exist. It equals R bit for bit on S0 rows and
   to about 1e-15 on S2 rows, where R uses the kernel's |fill - stop|. Can move: R14 figures in their last bits only.
   (No study 4 row enters by a stop order; for one, the shim would read the ATR of the fill bar, not 4.4's decision
   bar.)
6. **x2_same (4.3).** A position is keyed by (lane, decision bar, side, exit bar). It is reported on the x2.0 columns
   only, after the x1.0 run, and is NaN with no x1.0 position. Can move: that column only.
7. **The fixed-trade x2 figure (4.3).** Every buy fill (a long's entry, a short's exit of any kind) pays one more
   spread of its M1 bar, and every stop fill one more spread of slippage; sells at the bid and the trade list are
   unchanged; legs are weighted, and lanes keep the combined order. Can move: that figure only.
8. **events_per_year.** The script's events at the bars decided inside the window (closing after its start, filling
   before its end), over calendar days / 365.25; NaN when no events are given. Can move: that column (the claims).
9. **wrong_side_bars, hole_trades and flagged_trades (4.6, 3.7).** `wrong_side_bars` counts, per XAT trade, the bars
   from the decision bar + 1 whose level would have acted while the position was open, by the harness's
   `tighten_rows` rule. `hole_trades` counts the trades open across the holes it is given, so the driver passes
   `DATA.md`'s holes longer than an hour (a reviewer's note to filter them inside the function was not taken); it is
   NaN without them. `flagged_trades` uses 3.7's thresholds, and the first M1 bar is never flagged. Can move: those
   columns, and the figures 3.7 shows without such trades (information).
10. **The losing streak.** The longest run of P/L < 0 in exit order (on a tie, the first), with its summed R, the
    first loser's entry fill, the last loser's exit fill and its days; study 2's `max_losing_streak` (entry order) is
    kept beside it. Can move: those columns only.
11. **early_losers and the five best trades (4.6, 7.3).** `early_losers` is the share of trades with a finite R below
    0 held under 48 hours (NaN with no trades). With fewer than five trades, `net_ex5` and `r_ex5` remove all of them
    (about 0). `r_per_trade` is the mean of the finite R, and `r_per_year` of an empty window is 0. Can move: those
    columns; a row with fewer than five trades fails qualification rule 5, as it fails rule 2 anyway.
12. **metrics3 and scores3** are study 2's `metrics` without its guard, and study 2's `scores` plus the extra keys;
    both need a `Run3` from `run_exec3`. Can move: nothing.
13. **Abandonment (3.3), as first built.** `ABANDONED.md` names its entry on a line "Entry: <label>", and the entry
    exists when a heading or item of that folder's `DEVIATIONS.md` begins with the whole label; an invalid file keeps
    the joint rule. Replaced by item 25.
14. **selection_guard** refuses as soon as `FINALISTS.md` exists, whether or not its hash matches; the guard's fast
    paths read no file inside the open span. Can move: nothing (3.3).
15. **The spread diagnostic (2.4)** takes the 4H bars that open at or after the window's start and close by its end,
    under the score guard; the order of work keeps it to `d`, `v` and `dv`. Can move: that diagnostic only.
16. **run_variant3** keeps the trade lists of `d` and `v` by default (after study 2's `dev` and `val`). Can move:
    nothing by itself; entry 5 reads the x1.0 trade lists of `dv`, which `run` therefore keeps.
17. **The allow-list beyond 4.1's table**, needed by the code copied from studies 1 and 2:
    `tradeiq_market._edges_days`, `tradeiq2_market._NoSinglePath`, `tradeiq_market.binance_volume` (the volume of the
    klines `load3` sets), and `unit_curve`, `weekly_pnl` and `quarter_pnl` behind guarded wrappers. Can move: nothing.
18. **The static scan's forbidden set (3.3), extended.** The plan's list, plus the siblings that load or score the
    same way (the 5-minute klines and their checks, the store's internals, `external`'s and `balke`'s runners), the
    engines' unguarded internals and every allow-list name; `fetch_binance`, a download, is allowed. Can move:
    nothing; it decides which code the static test refuses.
19. **The assignment rule, extended.** Any module that is not study 4's counts, with its container items, the
    monkeypatch forms, `sys.modules` entries and mutating methods; other libraries' attributes do not; a name reached
    through a study 4 module's imports counts as the name itself. Can move: nothing.
20. **Study 2's Context** may be subclassed, but calling `run` on such an instance, on a subclass that keeps `run`, or
    through `super()` is flagged. Can move: nothing.
21. **The equivalence exemption.** Only the shim test's `test_equivalence*` and `_equiv*` functions may call study 2's
    six scorers, with every date literal inside [2021-01-01, 2024-01-01]; the real-bar run cuts `load3`'s market to
    that span and fails with labels only. Can move: nothing.
22. **The draft tolerance (3.3, last item).** Study 2's `load` with an end at or before 2026-11-13 is tolerated in a
    key's port tests until that key's reconciliation test uses `load3`; pending calls show as a skip. Refined by item
    24.

**The shim: the fixer's readings, after the reviews.**

23. **The real-bar equivalence is opt-in** (`TRADEIQ3_REAL_EQUIV=1`), because the lock exports no marker a test could
    read. Can move: nothing.
24. **A draft's end is an instant,** read through `store.to_ms` as study 2's `load` reads it; only a string literal, or
    a module-level constant bound once in its file, is tolerated. Can move: nothing.
25. **Abandonment, one rule for both guards** (replaces item 13). The first "Entry: <label>" line of `ABANDONED.md` is
    read, and the label must match the start of a heading or item of that folder's `DEVIATIONS.md` exactly. A study's
    own `ABANDONED.md`, valid or not, shuts it: no sealed window opens to it, and `run` and `select` refuse. Finality
    once the other study's exam has run is procedural, not enforced in code. Round 2's fixer made its guard read the
    same rule, and the integration check found both reading 1,792 wordings alike. Can move: when the sealed windows
    open if a study is abandoned (3.3, 3.6); nothing while neither is.
26. **The real-store rule.** Real data is the default store (or the folder `ALCADEIAS_STORE_DIR` moves it to) and
    `TM.BINANCE_DIR`, compared as resolved paths. Past 2026-11-13, or for a transfer market, they open only when both
    the folders the guard is given and the repository's own two study folders (found from the shim file's location)
    are frozen. Can move: nothing; a test that injects frozen tmp folders can no longer open the real store.
27. **The 3.7 runs.** A window's calendar quarters, a part quarter at either edge counted as one; deficient quarters
    are labelled "YYYY-Qn", and those outside the window are ignored; a window is examinable (data) when twice its kept
    quarters is at least its number of quarters. Can move: how an exam window splits into runs and whether it is
    examinable (data), as `DATA.md`'s counts decide (3.7); the windows of `run` are one run each.
28. **scores_runs3**, the scores of a window's runs. The drawdown comes from the runs' own mark kernel over their M1
    bars joined end to end; the balance after each exit counts as a peak (the kernels' rule), so it can differ from a
    reading on close marks alone when a position reverses at the same open. P/DD is the summed net over that drawdown;
    R and events per year use the runs' total length; weekly Sharpe and quarters are each run's own, concatenated;
    time in the market and the trade columns are pooled; counts are summed; `x2_same` is the pooled share. The runs
    must be of one Exec, one cost and one market, in time order. Can move: every score of an exam window that the
    data rule splits.
29. **buy_and_hold_runs3** holds 0.01 lot per run, bought at the run's first M1 open (the ask) and sold at its last
    close (the bid); the nets are summed and the drawdown is taken on the joined marks. Can move: buy-and-hold on a
    split exam window (7.7).
30. **The static scan, default-deny.** The private names and data folders of the five guarded modules are closed
    (except `external._supertrend`, 6.1's third opinion), and every other frozen module is closed except `PURE`
    (indicators, filters, rule builders, config; a test checks that they load and score nothing) and `OTHER_ALLOW`
    (tradeiq's `bootstrap_pvalues`, `within_group_variance` and the pure helpers `tradeiq2_rules_ha` uses, and study 2's
    vetted driver helpers with their shared column names and errors). Later modules add names there with a reason. This
    goes beyond the plan's literal list. Can move: nothing.
31. **The shim's private names** may be used only in its own test; the Context rule's lookups across files cover
    study 4 modules only. Can move: nothing.
32. **Imports and edits in the scan.** Computed dynamic-import names and computed `sys.modules` keys are not checked,
    because the driver finds its rule modules by key; literal imports of frozen non-pure modules are flagged, and
    literal imports of study 4 modules are checked as those modules; `sys.modules.update`, `clear` and `popitem`, and
    `exec`, `eval` and `compile`, are flagged; an augmented assignment is an edit only on a mutable container. Can
    move: nothing.
33. **The Context data flow** is conservative: a name that can hold a study 2 Context counts as holding one; container
    accessors pass it on, other method calls do not. Can move: nothing.

**The filters: the builder's readings.**

34. **STH and AG-x before the line exists.** The ports give a direction from bar 0; it counts only from the bar where
    the script's line exists (ST's line, PPST's `tsl`, PMAX's `pmax`), and before it neither side is allowed (5.2: a
    value that does not exist). Can move: only bars before each series' first valid bar, which the warm-up rule (3.5)
    keeps out of every scored window.
35. **D50B and D50C on 1D rows** read the signal bar itself, as 5.3 says for D50, so on 1D rows D50 equals D50B. Can
    move: nothing; no 1D row reads D50B or D50C.
36. **D50C's "1D bar before it"** is the previous bar of the 1D bars after short days are merged, and on the first 1D
    bar neither side is allowed. Can move: PMAX's D50C rows (sensitivity) only.
37. **VOL's source and comparison.** VOL reads `ctx.volume(tf)` with its default source (tick volume on gold and the
    claim markets; Binance volume on BTC, through `Context3`). The test is strict, so a bar of volume 0, a mean of 0 or
    a volume equal to its mean allows neither side. Its BTC part is replaced by item 49. Can move: the VOL rows (SMB
    with VOL).
38. **O50's short side** is RSI(14) < 50; exactly 50 allows neither; with `tradeiq_ind.rsi` a flat stretch (an RSI of
    100) allows longs. Can move: the O50 rows (RMI with O50).
39. **ADX20, ADX20GE and VOL** give the same mask for both sides, as two separate read-only arrays. Can move: nothing.
40. **Only 1H, 4H and 1D** are accepted for every name, study 2's included (5.1). Can move: nothing.
41. **Where each name is defined.** E200-4H only on 1H rows; E200-1D and STH on 1H and 4H rows; F2-4H and F2-1D as
    study 2 defines them; elsewhere an error. AG-x, HF200, VOL, O50, ADX20GE, D50B, D50C, FS and FR are defined on all
    three timeframes. Can move: nothing; `grid` builds only the rows of section 6.
42. **F3 and LO** are handed to study 2 by `allow()` but not listed by `available()`; `series_of` gives nothing for F0
    and LO and refuses F3, which has no row in 3.5. Can move: nothing.
43. **series_of** names 3.5's first column and the timeframe read: the higher one for E200-4H, E200-1D, F2-4H, F2-1D
    and STH; 1D for the D50 family; for FR, the ribbon of 4H on 1H rows and of 1D on 4H and 1D rows (study 2's
    `RIBBON_TF`); D50's decision close needs no warm-up. Can move: which series the warm-up rule and the merge checks
    read for each row (`DATA.md` part 2).
44. **The ports' inputs, written out:** ST 10, hl2, 3 and Wilder's ATR; PPST 2, 3, 10 and strict ties; PMAX the
    EMA(10) of hl2, ATR 10 (Wilder), 3 and the first-value seed (6.1, 6.2, 6.5; readings 14, 15 and 21). Can move:
    nothing.
45. **The first-value seed.** The close equals its EMA on bar 0, so E200 allows neither side there, nor E200-4H and
    E200-1D on the first higher bar, nor D50B on the first 1D bar. Can move: nothing on a scored window.
46. **Cache keys** ("filter3" and "filter3_line") meet no rule module's key, and study 2's names keep study 2's own
    arrays. Can move: nothing.

**The filters: the fixer's readings, and the reviewers' notes accepted.**

47. **FS's weekly row (5.3), on C7's rows only.** FS's weekly row is study 2's, unchanged: a week closes at the close
    of its last 1D bar, and a 1D bar belongs to the week of its last UTC day. When a week's last trading day (gold's
    Friday, BTC's Sunday) is short (under 360 M1 bars, so merged into the next week's first 1D bar) or has no bars (a
    holiday Friday on gold, a hole), the week closes at the close of its last full day, and the bars that close from
    then to the week's end read it as closed before their data could show that no full day was to come: a calendar
    look-ahead over those few bars. A market cut between a week's last full day and its ISO end (gold's weekend)
    leaves that week unclosed instead (study 2's DEVIATIONS 1), so FS on the week's last 4H and 1D bars can differ
    from the uncut market's; a truncation test compares FS only where both read the same weekly bar (`fs_week`). No
    other filter reads the weekly bars. Can move: C7's FS rows only, which are information and never selected.
48. **fs_week(ctx, tf)** gives, per bar, the index of the 1W bar that FS reads (the dashboard's own rule; -1 before
    the first closed week). Can move: nothing.
49. **VOL's source on BTC** (replaces item 37's BTC part). On BTC, a context that keeps study 2's `Context.volume` is
    accepted only if its `_binance` is the shim's `Context3._binance`, which reads the klines `load3` sets (2.3, 4.1).
    Every other case is refused with a `TypeError` before anything is read or cached, because it would load the klines
    through study 1's loader without 2.3's last_day (3.3). A context with its own `volume` answers for it; gold and
    the claim markets read tick volume and are not checked. Can move: nothing on the study's markets, which use
    `Context3`.
50. **VOL's volume** is a read-only float64 copy, cached, so no caller can write into the bars' tick volume. Can move:
    nothing.
51. **The plan these were checked against.** The fixer re-read the plan as edited at 03:00:59: since the builder's
    copy of 02:19, 3.5's table, 5.1-5.5 and the row tables of 6.1-6.11 had not changed. The freeze's last edit, at about
    03:18, changed only disclosure wording (the port work's end, its hygiene pass and 11, item 6's sentence on the
    drafts' reports). Can move: nothing.
52. **D50C equals D50B up to rounding** (a reviewer's plan finding, accepted as a disclosure). An EMA rises exactly
    when the close is above it: EMA[k] - EMA[k-1] = a (c[k] - EMA[k-1]) and c[k] - EMA[k] = (1 - a) (c[k] - EMA[k-1]).
    So readings (b) and (c) of D50 differ only where rounding decides (4 of 80,000 and 0 of 240,000 synthetic bars in
    the two checks). Both are implemented as written, and the rows stay, since the plan is frozen. Can move: PMAX's
    four 4H sensitivity rows (D50B and D50C, LS and LO) form two near-identical pairs; they are sensitivity rows, never
    selected, entry 5 does not merge them (its rule compares rows of one filter), and 7.9 counts all four.

**The shared rule layer: readings 1-22 of its report.**

53. **(1) A bar with both a buy and a sell event is refused** (`ValueError`). None arises by construction: ST, PPST,
    PMAX and RMI alternate; SMB with "Candle Close" cannot break both levels; AT's raw crosses and VST's flips are
    exclusive; PS prints one label a bar. Can move: nothing.
54. **(2) The ATR(14) rule (4.2) drops a candidate on every row, whatever its stop.** SA also needs a positive ATR of
    the script, SP a finite plan stop and XP finite plan targets. The filter is read first, so the dropped count holds
    only filter-allowed candidates; a dropped candidate opens nothing and makes nothing busy. Can move: entries where
    those values are missing (in practice, warm-up bars) and the dropped counts.
55. **(3) XAT's levels and wrong_side_bars.** A level at or beyond its own bar's close (at or above it for a long, at
    or below it for a short) is not used, and a NaN level is neither used nor counted. `wrong_side_bars` counts per
    trade, from bar e + 1, the bars whose level would have executed while the position was open (`tighten_rows`: a
    level due at an at-open exit's own M1 open is not counted). The shim now counts by the same rule, equal on every
    trade, a gap stop included. Can move: the four XAT rows and that column.
56. **(4) XAX, XCOL and XPX** are exit masks OR-ed with the unfiltered opposite events and acted on from bar e + 1.
    XAX and XPX are strict, and a NaN line exits nothing; XCOL exits a long on state 0 or -1 and a short on 0 or +1;
    XAX takes the line or its flags, not both. Can move: the AT-X rows and the XCOL and XPX sensitivity rows.
57. **(5) XTL** uses the lines exactly as given at every bar; a NaN level adds no tightening; the harness ignores a
    looser level and makes a crossed one a market exit. Can move: the XTL rows.
58. **(6) events_per_year** counts the events of both sides, before the filter and the side, at the window's candidate
    bars, as the shim does. Can move: that column only.
59. **(7) XM2** is study 2's M2 overlay exactly. Can move: C7's XM2 rows (not eligible).
60. **(8) tag** is the event's ordinal among the events of both sides from bar 0, and XP legs carry their targets per
    entry after every drop. Can move: the legs of the XP rows (SNP-M, SMB-X1, SMB-X3).
61. **(9) Statuses.** C7 rows (FS, FR, XM2) are "not eligible" whatever their signal. VST-signal rows, the two HF200
    COMBO rows included, are "VST information" unless their module marks them otherwise. Claim-market rows are
    "claim-market information" and transfer rows "transfer information" (item 70). Only "eligible" rows have
    `eligible` True; a row's script is its signal script's family token; "selectable" is the driver's. Can move: which
    rows can be selected, as 7.2 says.
62. **(10) Families by tokens (7.1).** AG-PPST, AG-PMAX, AG-ST, HF200, FS, FR, XAT and XM2 rows are COMBO, built only
    by the combo module with `signal=`; STH stays the script's own family. Can move: the families' champions, as 7.1
    and 7.4 define them.
63. **(11) Registry keys** are 3.5's first-column names, and short keys stand for the script rows; a rule without a
    row of its own reads a series derived from its script's row, with that row's W; FS's W is F; there is no Hull
    series. Can move: which W and merge checks each row's examinability uses (`DATA.md` part 2).
64. **(12) Each Read carries its volume source:** none, "auto" (gold's tick volume, BTC's Binance volume) or "tick"
    (the TICK rows). Can move: the zero-volume and merge checks per source.
65. **(13) The token checks** of 4.5 and 5.3 are unchanged. Can move: nothing.
66. **(14) What the merge checks compare.** ST's, PPST's and PMAX's computes give buy, sell and the direction where
    the script's line exists (else 0); PMAX adds XPX's crosses; AT gives its labels, its exact line and XAX's flags;
    the filter series give their allow flags. Can move: the merge bars `DATA.md` part 2 prints.
67. **(15) The truncation test** cuts at bar t's close and compares every decision at the bars up to t. The bars t are
    drawn with `default_rng(20261128)` from three pools: events, entries and exits; tightening bars; all bars. Can
    move: nothing.
68. **(16) filter_masks** calls `tradeiq3_filters.allow` directly, so a plain study 2 Context also gets study 4's
    filters. Can move: nothing.
69. **(17) FS takes gold's trading schedule as known** (C7's rows only; the rule layer's side of item 47). At gold's
    week-closing bars (Saturday 00:00 UTC; study 2's DEVIATIONS 1, MSD-P1), and after a short or missing Friday at
    every bar from the last full day's close to the weekend, FS reads the week as closed, as study 2's harness reading
    15 takes gold's published schedule as known; a market cut there, or a live run, builds the week as forming until
    its ISO end. `fs_calendar_bars` gives exactly those bars (none on BTC), and the FS rows' causality test skips them.
    Can move: C7's FS rows only (information, never selected).
70. **(18) Transfer rows (7.10).** `transfer_variant` moves a frozen row of gold or BTC (eligible or VST information)
    unchanged to a transfer market: its tokens, family, script and params are kept, the transfer symbol goes into the
    id, the status is "transfer information" (a label 7.2's table does not have; 7.10 calls the check
    information-weighted), and `params["from_id"]` is added, because gold's and BTC's champions can share every
    token. "auto" volume becomes the market's tick volume (2.3). Can move: the transfer check's bookkeeping only.
71. **(19) FS's F (3.5).** A dashboard row has a value at a chart bar's close when its last closed bar has its
    structure ready (two pivots on each side: `high_type` and `low_type` non-zero), study 2's own measure (MSD-P4). FS
    is ready when every row of its label is, and F is its first ready bar. `DATA.md` part 2 can compare it with the
    first-ready date of gold's weekly row that study 2 published. Can move: the FS rows' examinability (C7,
    information).
72. **(20) Run B of the merge check (3.5 Part 2)** is the series computed on the bars from run B's first bar
    (slicing, as study 2's convergence check did); for FS, the dashboard on a late-start market whose BTC klines are
    those of the hours that start at or after the start, which must be an hour's start. Can move: the merge bars
    `DATA.md` part 2 prints, and so examinability.
73. **(21) values=False on the real markets.** A mismatch keeps only its field, and `assert_causal` prints only that
    the check failed: no bar, value, count or list of fields (3.4; 11, item 9). Can move: nothing.
74. **(22) The compute keywords.** `tick` is the market's tick (10^-digits of its contract), `tf` the series'
    timeframe name, `symbol` the market and `tc` the bars' close times; PS's build reads the tick from the market,
    never from a constant. Can move: PS's labels on the claim and transfer markets, each with its own tick (6.4).

## 5. Duplicate rows (decided on 29 Nov 2026, before any result)

Written before any rule result exists. The rule reads trade lists only, never a profit.

- **The rule.** A row is a duplicate when its x1.0 trade list on `dv` (each trade's entry time, side and exit time) is
  identical to that of a row of the same symbol, timeframe, side set, filter, exit and stop that its module's table
  lists earlier (the main rule first). It is a duplicate of the first such row.
- **What follows.** A duplicate is scored and reported with the words "duplicate of <id>". It is not ranked, so it is
  never a champion, a finalist or the VST information champion. Multiple testing (7.9) counts it once with the row it
  copies: it is left out of the rows over which every SPA and Reality Check of 7.9 (against flat and against Supertrend,
  and their repeats over the selectable rows) and the deflated Sharpe ratio (its N and the variance of the Sharpe
  ratios) are computed, and `RESULTS.md` gives the number of duplicates beside the count of rows.
- **Why.** The ports showed exact duplicates among the registered rows (entry 3, item 33): ST-PINE, AT-ALT, SNP-NY
  4H, SNP-AA 4H and 1D, SNP-2020 and the PP-TIE rows trade the signals of earlier rows on `dv`. Ties in the ranking go
  to P/DD over `d` and then to the id (7.4), and those ids sort before the ids of the rows they copy (`-` comes before
  `|`), so without this rule a control such as ST-PINE could take a champion slot from the row it copies. The rule is
  mechanical and is applied to every row, not only to those.
- **When.** `select` applies it before ranking, to the trade lists of `run`, which therefore keeps every row's x1.0
  trade list on `dv`.
- **What it can move.** Which of two identical rows is named, and so which of them can be a champion and sit the exam.
  Also 7.9's count of trials (fewer trials), and with it the SPA and Reality Check p-values and the deflated Sharpe
  ratios, which are computed over fewer rows. Each row's own scores and qualification are unchanged, since a duplicate
  is still scored. Its trades equal those of the row it copies on `dv` only; on the exam windows they can differ
  (SNP-2020's do, and AT-ALT's were not counted).
