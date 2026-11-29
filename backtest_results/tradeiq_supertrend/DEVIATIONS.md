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

## 6. The port-finishing work (29 Nov 2026, about 04:20-06:05 IST), before any rule result

Written on 29 Nov 2026 at about 06:55 IST, before any rule result exists. This is the entry that entry 3, items 9 and 34
leave open, and every report of the reconciliation of record asks for it. The work is workflow `wf_10df62c4-bd7`, which
ran from about 04:20 to 06:05 IST; its files were committed in 2fc12a3 (06:08 IST). It did four things:
- it wrote ST-PINE's `ta.supertrend` (`pine_supertrend`) and RMI-R's line (`osc="rsi"`) in port A and in port B,
  independently, and reconciled them (5.6);
- it fixed one output of RMI's port B, under `osc="rsi"`; apart from the two additions and this fix, no port file
  changed;
- it moved every port test that reads real bars to the shim's `load3` and `Context3` (3.3);
- it ran the reconciliation of record on `load3`'s bars (5.6; 9.2, step 5): gold and BTC 1H / 4H / 1D for all eight
  scripts, and the 4H bars of EURUSDm, GBPUSDm, USDJPYm and USTECm for ST and the six.

Each porting note got a section "Reconciliation of record (load3)": `st.md` section 10, `ppst.md` 9, `rmi.md` 9, `ps.md`
10, `pmax.md` 11, `smb.md` 10, `vst.md` 9 and `at.md` 10. The agents' final reports are kept in the session's scratch
folder (`study4/ports/ports_finish_results.json`, keys `add:st:A`, `add:st:B`, `add:rmi:A`, `add:rmi:B` and
`record:<key>`). Each item below was read from those reports and checked against the notes and the files as committed.
No rule was run, no trade list was made and no profit or loss was computed. Every count given here comes from `dv`; what
concerns bars before 2021-01-01 is named by kind only. Round 2's admissions of these ports belong to its own file (its
entry 2, item 22).

**What it added: ST-PINE (PREREG 6.1).**

- **Port A**: `pine_supertrend(o, h, l, c, *, factor=3.0, atr_period=10)` in `backtesting/research/tradeiq3_ind_st.py`,
  beside `st`, which is unchanged; it was written without reading port B. It returns `PINE_KEYS`: `trend` (int8, +1 up,
  the plan's sign), `line`, `buy` and `sell`, one value per bar, each final at its bar's close. The ST rule module calls
  it with factor 3 and ATR 10 and reads exactly these keys.
- **Port B**: the same function in `tests/tradeiq3_oracle_st.py`, with its call site `Supertrend` (built on port B's own
  ATR call site, the class that the script's ATR uses), `PINE_READINGS` (seven misreadings, for the sharpness checks
  only), `pine_run` and `pine_flips`. Port B's `st` and its earlier helpers are unchanged.
- **Their tests**, on synthetic bars only. Port A's file passes 171 tests (59 new cases), and each of 17 misreadings
  planted in memory fails 2 to 54 of the new ones. Port B's 36 new tests pass with its 48 earlier synthetic ones; of 23
  planted mistakes 21 are caught, and the 2 others are equivalent mutants (they compute the same doubles).
- **The readings** below are both writers', with their own numbers (port A's R1-R13, port B's R1-R13). The two ports
  read the function alike, and the reconciliation of record finds them identical bit for bit (items 17 and 22).

1. **The definition (A R1, B R1).** ST-PINE is TradingView's reference function for `ta.supertrend`, the Pine example of
   the manual's entry, since the built-in's native code is unpublished. Neither writer could read the manual's page as
   text (it is rendered by script). Both wrote the function from the reference as known, and checked it: against
   TradingView's help-page description of the steps (port A), against `spec_vstai.md`'s account of the VST script, which
   restates the same steps around another centre (both; port B also line by line against the script's l.63-83), and
   against VST port A's `centre="hl2"` path, bit for bit on synthetic bars (port A). No Pine text was copied. Port B
   asks that a reviewer compare the function with the live manual text. Can move: ST-PINE's six rows, if that text
   differs from the reference as written.
2. **The ATR (A R2, B R2).** `ta.atr(atr_period)` is study 1's verified `tradeiq_ind.atr`, the ATR `st` uses: Wilder's
   average of the true range (high - low on bar 0), seeded with the SMA of the first `atr_period` true ranges. Port B's
   own call sites give it bit for bit. Can move: nothing on these bars; item 18 gives the one domain where the two ports
   part.
3. **The source and the arithmetic (A R3, B R3).** The source is hl2 = (high + low) / 2, fixed, since the built-in takes
   none. The raw bands are hl2 + (factor x ATR) and hl2 - (factor x ATR): the product is rounded, then the sum, with no
   fused multiply-add and no rounding to the display precision; they are na while the ATR is. Can move: nothing; another
   order of operations could move last bits only.
4. **The previous bands (A R4, B R4).** They are the bands the previous bar ended with, after its ratchet, and 0.0 where
   they are na (the one-argument `nz`), not this bar's raw band as in the script (trap 4c). Can move: the warm-up only.
5. **The ratchet (A R5, B R5).** It is taken literally. The lower band takes its raw value when that is strictly above
   the previous band, or when the previous close is strictly below the previous band, and keeps the previous band
   otherwise; the upper band mirrors it. So a previous close exactly on the band keeps it, where the script resets it
   (trap 4b). When the raw band equals the previous one, the previous operand is kept with its own bits (a choice
   between two operands, not the script's order-free `max` / `min`), which only the sign of a zero can show. A
   comparison with na is false. Can move: an exact tie or a signed zero only; on `dv` ST-PINE equals ST on every bar
   (item 17).
6. **The start (A R6, B R7).** The direction is down (the plan's -1) on every bar whose previous bar has no ATR, bars 0
   to `atr_period` - 1, so the first ATR bar has no test however wide it is. The first event comes on bar `atr_period`
   at the earliest, and it is a buy. The script starts up and can flip a bar earlier (trap 4, spec trap 8). The help
   page's "until the ATR is calculated" could be read as this bar's ATR; that reading flips up on bar `atr_period` - 1
   on almost every series (with `atr_period` of 3 or more). Can move: each series' first event, in its warm-up.
7. **The flip test and the previous trend (A R7, B R8, B R9).** After a down bar the trend turns up if the close is
   strictly above this bar's final upper band; after an up bar it turns down if the close is strictly below this bar's
   final lower band (trap 4a: this bar's bands, not the previous bar's). Which test applies is read as the reference
   reads it: down when the previous line equals the previous final upper band (after `nz`) exactly, up otherwise; the
   previous direction is not used instead. When the previous bar's two bands coincide (an ATR of 0, a factor of 0, or
   bands that meet exactly), an up bar is read as down, and the trend can turn down with no price move. This is ported
   as written. Can move: nothing on `dv`, where ST-PINE equals ST on every bar (item 17).
8. **The line in the warm-up (A R8, B R6).** It is exported as the reference computes it, for positive prices: 0.0 on
   bar 0, na on bars 1 to `atr_period` - 2, a band from bar `atr_period` - 1 on; with `atr_period` 1, 0.0 on bar 0 as
   well. The native built-in may show na there. No ST-PINE row reads the line (they use X0 and S2), but the
   reconciliation compares it. Can move: nothing; no rule reads the line before its first band.
9. **The sign and the events (A R9, B R10, B R11).** `trend` is minus TradingView's direction: +1 means up, the line
   being the lower band, under the price; that is the plan's sign and `st`'s (6.1, spec trap 3). `buy` is the trend
   turning +1 and `sell` its turning -1, as for the ST rows; both are false on bar 0. The first event is a buy, and the
   events alternate. The built-in has no signal output of its own. Can move: nothing; it fixes what the rows read.
10. **The inputs (A R10, B R12).** `factor` is any finite number (0, negatives and -0.0 included; a bool is refused);
    `atr_period` an integer of at least 1 (an integral float is accepted, a bool is not); the prices finite, 1-D and of
    equal length. `factor` and `atr_period` are keyword-only, and there are no reading keywords: the alternatives live
    in the tests (port A's test transcription, port B's `PINE_READINGS`). TradingView's own input bounds are not
    modelled. Can move: nothing; every ST-PINE row uses factor 3 and ATR 10.
11. **The open and the volume (A R11, B R12).** `o` is checked (its length, its finiteness) but never read, and there is
    no volume argument. Non-finite intermediate values (an overflow near 1.8e308) are followed literally: a comparison
    with na is false and `nz` gives 0.0. Can move: nothing on any market.
12. **ST-PINE against the script (A R12).** `st` under its `ta.supertrend`-like readings (the zero fallback, the
    non-strict ratchet, the current band and the start down) gives the same final bands from bar `atr_period` - 1 on,
    and the same trend and events on every bar, except where `st` flips on that bar (a bar wider than 2 x factor x ATR)
    and from the bar after two coinciding bands; its line differs on bar 0 only. Port A's docstring states it, both
    ports' tests assert it, and the reconciliation of record finds it on every bar of the ten real series. Can move:
    nothing.
13. **The evidence and the docstrings (A R13, B R13).** Both writers used synthetic bars and the repository's specs and
    sources only; neither loaded market data. Port A's usage example now loads through `load3` and `Context3`, and its
    sentence that the built-in control belongs to the rules was replaced, since 5.6 puts `ta.supertrend` in the ST port;
    `st.md` section 6's mention of `tradeiq3_ind_common.py` is superseded by its section 10. Port B's docstring still
    says that its ST-PINE has not been run on market data (the third open point). Can move: nothing.

**What it added: RMI-R's line, `osc` (PREREG 6.3).**

- **Port A**: a keyword-only input `osc` of `rmi`, among its readings (`READINGS["osc"] = "rsi_mfi"`; the choices
  "rsi_mfi" and "rsi"). The default, "rsi_mfi", is the script as ported, bit for bit. Under "rsi" the output `rsi_mfi`
  is a copy of the RSI and the events are those of the RSI line; only ten outputs can differ from the default
  (`rsi_mfi`, `p_mom`, `n_mom`, `positive`, `negative`, `BUY`, `SELL`, `RWMA`, `max` and `min`). Any other value is
  refused, and the volume is still required. The RMI rule module calls it with a constant volume of 1
  (`RSI_ONLY_VOLUME`). Its tests: 100 pass (25 new cases), and 10 planted mistakes are all caught. Its docstring changed
  too (A R8): the usage example loads through the shim (`load3`, `Context3`, `Context3.volume`) in place of study 2's
  `M2.load` and `M2.Context`, and gains an RMI-R line; the status paragraph says that the earlier reconciliation ran on
  study 2's loader bars under every reading but `osc`, and that `osc` is reconciled with port B in the reconciliation of
  record; the data paragraph names `Context3.volume`.
- **Port B**: a keyword-only input `osc` after `nmom` (`OSCS`, the same two values), kept out of its `READINGS` because
  it is an input of the rows, not a misreading, with a history of the RSI (removed by the fix below) and a trace key
  `x`, the line the tests read. Its writer worked from the Pine source, the plan and the spec without opening port A or
  its tests. Its first draft kept L25's average in `rsi_mfi` under "rsi" (its R3): the one mismatch, below. Its tests:
  74 pass (31 new cases), and 17 planted misreadings are all caught, while two controls that compute the same doubles
  pass.
- **What both read alike.** The RSI replaces x in the four operands that read it, the bar before's included; the levels,
  the strict tests, the EMA's direction and the state are unchanged; the volume is still required and the MFI still
  computed. Their settled readings are those of the reconciliation (items 33-38).
- **Information from the writers.** With `momentum` above 1, `osc="rsi"` gives the classic Relative Momentum Index (trap
  1's alternative; port A's R7); no row uses it. Where both money flows are 0 over 14 bars, the MFI is na and the script
  cannot signal, while RMI-R can (port B's R7); on `dv` no bar of the ten series has both money flows 0 (`rmi.md`
  sections 6 and 9).

**The one port B fix (RMI, `osc="rsi"`).**

- **The mismatch.** Under `osc="rsi"`, port B's `rsi_mfi` held L25's average (computed, read by no test), and its line
  sat in the trace only; port A's `rsi_mfi` holds the line itself, the RSI. It was the only difference: on 300 random
  synthetic series `rsi_mfi` differed in 159 and nothing else did; every event, state and other output agreed.
- **Settled for port A**, for four reasons. 6.3 replaces x itself ("RSI(14) alone in place of x"), and the contract's
  output for x is `rsi_mfi` (`rmi.md` section 2). By the first reconciliation's rule each output is its expression as
  the script read that way computes it, and read as RMI-R the script computes x = RSI at L25. The events stay a function
  of `rsi_mfi` and the EMA under every input, whereas the average would move with a volume that RMI-R does not read. And
  the RMI rule module and its tests already read `rsi_mfi` as the RSI under `osc="rsi"`.
- **The fix.** Port B's L25 is the RSI under `osc="rsi"` (its `rsi_mfi` equals `rsi`, its separate RSI history is gone,
  its trace key `x` is unchanged), with its docstring and its own tests changed to match. Port A was not changed. A hand
  test (`test_mismatch_6`) pins the case.
- **Its effect.** Only `rsi_mfi` under `osc="rsi"`; no event or state moved under any reading. Under the default line
  both ports give the bits of the committed ones (14e705a), in 2,028 synthetic runs and on all ten real series with
  every volume source, so whatever reads the script's line reads the same values as before.
- **On the test side** (no port changed): the replay of port B's own tests no longer fails on its four cases that
  compose `osc="rsi"` with port B's own readings, which port A does not have; they are compared with port A's
  transcription instead. Before the fix the reconciliation had 58 failures (53 replays on the `rsi_mfi` mismatch, those
  4 cases and the contract test without `osc`); after it, none.

**The switch to `load3` (all eight scripts).**

- Every real-bar fixture, of the reconciliations and of port B's own tests, now loads with
  `tradeiq3_market.load3(symbol, end="2026-11-13")` and builds its bars with `Context3(mk).bars(tf)`; PS's and SMB's
  call `load3(symbol)`, whose default end is the same instant before both freezes. Port A's own tests read synthetic
  bars only (ST's and RMI's gained synthetic cases; the other six are unchanged).
- The volumes are those `Context3` serves: every market's tick volume and, for BTC, the Binance volume of the klines
  that `load3` sets (2.3); the tests check that `load3` set them.
- No port test calls study 2's `load` or `Context` any more. The static scan (`tests/test_tradeiq3_static.py`) passes
  its 168 tests with none skipped: no draft load is pending, and no key keeps the draft tolerance of entry 4, items 22
  and 24, since every reconciliation now uses `load3`.
- The recorded constants now come from `dv` only. Where the draft tests recorded whole-span constants (bar counts from
  the data start, first-flip bars, whole-span flip and label counts, AT's count of bars with both MFI sums 0, merge
  bars, the dates of a pivot tie, of a swallowed break and of zero-volume runs, whole-span bounds, and SMB's
  statistics-table counters and rates), the agents removed them or replaced them with `dv` counts or pass-or-fail
  checks. Every real-bar check now reports pass or fail only (but see the second open point).

**The reconciliation of record: the result per script.**

Each series runs from its market's data start to 2026-11-13 00:00 UTC (exclusive), through the agents' memory lock. Port
A and port B were compared on every bar, floats by their 64 bits with na on the same bars, flags and integers exactly.
Every comparison passed: the two ports are identical on every key and every bar of every series named below, the claim
markets included, and no tolerance was used. Every `dv` constant recorded for gold and BTC at the drafts' reconciliation
holds unchanged on `load3`'s bars, for both ports. The claim markets' `dv` counts are new, and the tests record them
(their 4H series have 9,419, 9,434, 9,431 and 9,191 `dv` bars: EURUSDm, GBPUSDm, USDJPYm and USTECm). No real-bar test
skipped.

- **ST** (10 series: gold and BTC 1H / 4H / 1D, the claim markets' 4H). `st`'s 11 keys under the defaults, each of its 8
  readings, their `ta.supertrend`-like combination and `change_atr=False` (alone and with trap 1's alternative), with
  each volume source; ST-PINE's 4 keys; the event tables; cuts at 2021-01-01, 2024-01-01 and 2026-11-01; the third
  opinion `external._supertrend`; port A's documented relation of ST-PINE to `st`. 478 tests pass: 221 in the
  reconciliation (56 on real bars), 171 in port A's file and 86 in port B's (2 on real bars).
- **PPST** (10 series). All 15 keys under the script's readings and each of the 14 alternatives; both volume sources;
  the event tables (pivots and flips); cuts at 2024-01-01 and 2026-11-01; port B's own real-bar checks. 448 pass (272,
  103 and 73).
- **RMI** (10 series). All 28 keys under the script's readings with every volume source; port A's 11 alternatives,
  `osc="rsi"` included; port B's 4 own readings against port A's transcription; RMI-R's line with every volume source
  and the constant volume of 1, composed with every other reading (the line is `tradeiq_ind.rsi(close, 14)` bit for
  bit); the event tables under both lines; cuts at 2024-01-01 and 2026-11-01. Identical after the fix above. 490 pass
  (310, 100 and 80; 66 on real bars).
- **PS** (10 series, 87 runs). On gold and BTC 1H / 4H / 1D, the 83 runs of `ps.md` section 3: the plan's inputs, the
  script's own start date, no volume and BTC's tick volume, the six readings, evidence v1, both grade filters, the 17:00
  New York VWAP day, "Conservative" on 4H, the higher-timeframe filter in both modes and alignments, and port B's four
  keywords against port A's base. On each claim market's 4H, the plan's inputs with its own tick. All 105 outputs. On
  the real bars the truncation check is port B's cut at one bar inside `dv`, as in the draft. 255 pass (50, 161 and 44;
  26 on real bars: 24 in the reconciliation, 2 in port B's).
- **PMAX** (10 series). All 16 keys under the script's readings and each of the 14 alternatives, with each volume
  source; the label and price-cross tables; cuts at 2024-01-01 and 2026-11-01. 908 pass, and 6 skip (port A's TSF over
  one bar, as before).
- **SMB** (10 series, 23 runs each). The defaults, the 14 alternative values of the 11 shared readings, 'Wicks', CHoCH
  off, the four combinations and the two swing sizes; no volume and BTC's Binance volume; the event tables; the house
  pivots; a cut at 2021-01-01. 272 pass (108, 105 and 59).
- **VST** (13 series: gold 1H / 4H / 1D; BTC 1H / 4H / 1D with each volume source; the claim markets' 4H). All 21
  outputs under the script's readings and each of the 14 other cases, VS-H's hl2 centre among them; the event tables;
  cuts at 2021-01-01, 2024-01-01 and 2026-11-01; the zero-volume windows against `DATA.md` part 1's list; the third
  opinion for VS-H (study 4's Supertrend port). 566 pass (341, 134 and 91).
- **AT** (15 series: gold 1H / 4H / 1D with its tick volume and with the RSI switch; BTC 1H / 4H / 1D with its Binance
  volume, its tick volume and the RSI switch; no claim market, item 85). All 31 keys under the script's readings, the 15
  shared alternatives on the MFI series and the 10 the RSI switch can meet; the third opinion (the RMI port's `ta.mfi`);
  two later starts; cuts at 2021-01-01, 2024-01-01 and 2026-11-01. 294 pass (62, 181 and 51; 20 on real bars).
- **Sharpness on `load3`'s bars** (5.6). Misreadings were planted again in scratch copies of port B, and the real-bar
  tests run against them: PPST 4 (of the draft's 25), RMI 12 with two controls, VST 4 (of 20, on EURUSDm 4H only) and AT
  the spec's 6; ST's 17 ran on synthetic bars. PS, PMAX and SMB rely on the drafts' sharpness checks. Every planted
  misreading is caught: the four that change nothing on any real bar (two of RMI's, two of AT's) by the synthetic parts,
  and PPST's tie misreading, which USTECm 4H's bars give nothing to act on, on the other five markets.

**The readings of the reconciliation of record.**

Each record agent made readings of its own (its report's readings, worded in its note's new section). They are listed
one by one, with each agent's numbers (PPST's in the order of its report), and none changes a rule, filter, window,
threshold or row of section 6. Several agents made the same reading; such items point to the first.

**ST** (`record:st`; `st.md` section 10).

14. **The load (R1).** The fixtures call `load3(symbol, end="2026-11-13")`, `load3`'s own end before both freezes,
    written out so that the tests keep 5.6's span after them, and they clear `ALCADEIAS_STORE_DIR` while loading, so
    that the repository's own store is read. Can move: nothing; it fixes which bars a later rerun reads.
15. **The claim markets' `dv` (R2).** 3.1 defines `dv` for gold and BTC only. The claim markets' counts use the same
    span and the harness's decision-bar rule: a bar counts when it closes after 2021-01-01 00:00 and its fill comes
    before 2026-11-13 00:00. One USTECm 4H bar closes inside the span but would fill after the cut, so it is not a `dv`
    bar (`DV_EDGE`); no other series has one. Can move: the claim markets' recorded counts only; their rows are scored
    on `cw` and its halves, the FX markets' also on `e1` after both freezes (6.11).
16. **Constants from `dv` only (R3).** `RECORDED` keeps the `dv` bars, buys, sells and flips per year. The first
    reconciliation's whole-series constants (the bars from the data start, the first-flip bar and the whole-series
    flips) are no longer recorded or checked, and every whole-span fact is a check that prints no value, bar or count.
    Can move: nothing.
17. **ST-PINE against ST on `dv` (R4).** It counts the `dv` decision bars on which a buy or a sell is in one output and
    not the same in the other, and compares the trend and the line (by its 64 bits) on the same bars. Result: 0, 0 and 0
    on all ten series (`RECORDED_PINE`). Can move: through entry 5 (the findings, below).
18. **The ATR's domain (R5).** The bit-for-bit agreement holds where Wilder's average stays out of NaN: no infinite true
    range with `atr_period` 1 (0 x infinity), and no inf - inf in its seed or update (a first bar whose high lies more
    than about 1.8e308 below its low, then an infinite true range). Outside it, study 1's `tradeiq_ind.rma` keeps the
    NaN for good while port B's call site seeds again, as the reference `pine_rma` reads its na test, and `st`'s `atr`
    parts the same way. It is not fixed: 5.6 makes the frozen `tradeiq_ind.atr` port A's ATR, and port B's call sites
    are shared with `st`. A hand test pins it. Can move: nothing; positive prices give finite true ranges.
19. **Input types (R6).** Port A accepts any real number type (a `fractions.Fraction`, for example) as `factor` or
    `atr_period`, port B only Python and numpy ints and floats; the same holds for `st`. Not changed. Can move: nothing;
    the study passes floats and ints.
20. **The volume (R7).** `st` runs with the plan's volume (BTC's Binance volume from `load3`'s klines, the others' tick
    volume) and is compared with the other source and with none: it reads none, and this shows it (5.6).
    `pine_supertrend` takes no volume. Can move: nothing.
21. **More checks on more series (R8).** The third opinion `external._supertrend` and the truncation check (three cuts,
    both functions, both ports) now run on all ten series; the check of the readings that change nothing stays on gold
    and BTC. They report pass or fail, and all pass. Can move: nothing.
22. **The replays (R9).** Every case of both ports' own ST-PINE tests (59 in port A's file, 36 in port B's) runs as
    written while each call is also made in the other port: 729 and 1,671 calls, all equal bit for bit. Can move:
    nothing.
23. **For the plan (R10).** On `dv`, ST-PINE's events, trend and line equal ST's on every bar of every series. So on
    gold and BTC its six rows would trade the signals of the ST base rows with F0, X0 and S2 on every window inside `dv`
    (`d`, `v`, `dv`, `cw`, `cw-a`, `cw-b`). Nothing is reported outside `dv`. Can move: through entry 5 (the findings,
    below).

**PPST** (`record:ppst`; `ppst.md` section 9).

24. **The claim markets' `dv` (R1)**, as item 15. Can move: their recorded counts only.
25. **The USTECm 4H edge bar (R2).** The store holds no USTECm M1 bar from 2026-11-12 00:00 to the cut, so the 4H bar
    that opens on 2026-11-11 at 20:00 closes at 2026-11-12 00:00 and would fill only after 2026-11-13 00:00: by the
    harness's rule it is not a `dv` decision bar (`_DV_EDGE`). On the other nine series `dv` is exactly the bars that
    close inside the span. Can move: USTECm 4H's `dv` count, by one bar (see the first open point).
26. **The alternatives on the claim markets (R3).** All 14 are compared bit for bit there too, although the claim rows
    read only the script's readings (6.11). Can move: nothing.
27. **Both BTC volume sources (R4).** PPST reads no volume; both sources are passed to both ports, to show that no bit
    changes. Can move: nothing.
28. **Truncation on the real bars (R5).** Each series is cut after its last bar closing at or before each of 7.5's cuts
    (2024-01-01, 2026-11-01), under the script's readings, for both ports and every key. Can move: nothing.
29. **The load end written out (R6)**, as item 14. Can move: nothing.
30. **The data starts (R7).** They are `load3`'s `DATA_START` (2.1; 5.6). For gold and BTC the test checks the plan's
    first M1 bar; for the claim markets, which the plan pins to no minute, that their first M1 bar lies in their first
    store month. Pass or fail. Can move: nothing.
31. **When a fixture skips (R8).** When the store lacks the series' first month or 2026-11, or when `load3` raises
    `FileNotFoundError` (the store or the klines are incomplete). Can move: nothing; a skip shows in the summary, and
    the run of record had none.
32. **Pass-or-fail reports (R9).** The real-bar checks go through `check()`, which calls `pytest.fail` without a
    traceback; a failure names only the series, the reading and the keys that differ, or the `dv` counts. A bare
    `assert` on arrays would have let pytest print them from the data start. Can move: nothing.

**RMI** (`record:rmi`; `rmi.md` section 9).

33. **RMI-R's line is the output `rsi_mfi` (R1).** Under `osc="rsi"` it holds a copy of the RSI, and no output holds
    L25's average. This is port A's reading (its R2); port B's first-draft reading (its R3) is withdrawn by the fix
    above. Can move: that output under `osc="rsi"`; no event or state.
34. **What `osc="rsi"` replaces (R2).** The RSI takes x's place in all four operands that read it: the bar before's
    (L31), then L32, L33 and L36. Unchanged: the levels 66 and 30, the strictness of traps 6 and 7 with their
    alternatives, the EMA's direction (L34, L37) and the state (L40-L46). Both ports read it so, and it composes with
    every other reading and with `momentum`. Can move: the RMI-R rows (six per symbol), which alone read it.
35. **The volume under `osc="rsi"` (R3).** It is still required, and L24 still runs: `tp`, `upper`, `lower` and `mf` are
    the script's, read by nothing. (The alternative that makes the MFI's outputs na and the volume optional, as AT's
    script switch does, was not taken: the RMI script has no such switch.) So no RMI-R event reads the volume: on all
    ten series the events and the state are the same with every volume source and with the constant volume. 3.5's
    zero-volume rule has nothing to decide for RMI-R's events, and BTC's RMI-R rows need no klines. Can move: the
    zero-volume decisions of `DATA.md` part 2 for BTC's RMI-R series (the findings, below).
36. **Which RSI (R4).** L23's guarded RSI on the script's length. Under the defaults it is `tradeiq_ind.rsi(close, 14)`
    bit for bit, the RSI of the O50 filter, checked on all ten series; under the readings of traps 1-5 it is whatever
    they give. Can move: nothing under the defaults.
37. **RMI-R's warm-up (R5).** Under the defaults the line starts on the same bar as the average, so 3.5's W = 77 for
    RMI-R is unchanged; under `rma_seed="first"`, which no row uses, it starts earlier. Can move: nothing.
38. **`osc` in the two ports' tables (R6).** Port A lists it with its readings, port B as an input of the rows; the
    reconciliation maps it one to one, by name and by value. Can move: nothing.
39. **The claim markets' `dv` (R7)**, as items 15 and 25. Can move: their recorded counts only.
40. **The alternatives and RMI-R's line on the claim markets (R8).** They are compared there too, although the claim
    rows read only the script's line and readings (6.11). The counts recorded there are the default line's `dv` signals
    per year and its degenerate bars only; RMI-R's `dv` counts are recorded for gold and BTC, the markets of its rows.
    Can move: nothing.
41. **Both BTC volume sources, for RMI-R (R9).** It is compared with the Binance volume, the tick volume and the rule
    module's constant volume of 1, its production call. Can move: nothing.
42. **Truncation on the real bars (R10).** Each series is cut after its last bar closing at or before each of 7.5's
    cuts, under both lines, with the study's volume, for both ports; port B's own test keeps its cut inside `dv`, now
    under both lines. Can move: nothing.
43. **The load end written out (R11)**, as item 14. Can move: nothing.
44. **When a fixture skips (R12)**, as item 31. Can move: nothing.
45. **Pass-or-fail reports (R13).** `check()` names only the series, the reading, the keys and `dv` counts, and an
    exception is reported by its type only (`pass_or_fail`, and port B's wrapper). Can move: nothing.

**PS** (`record:ps`; `ps.md` section 10).

46. **The claim markets' `dv` (R1)**, as item 15, with 4.1's decision bars. The shim's `WINDOWS["dv"]` names gold and
    BTC only; the claim rows' `cw` and its halves lie inside the span. Can move: their recorded counts only.
47. **The claim markets' volume and tick (R2).** Their volume is `Context3.volume`'s "auto" source (2.3), which the test
    finds equal to the tick volume on every market but BTC. Their tick is 10^-digits of the shim's contracts (EURUSDm
    and GBPUSDm 0.00001, USDJPYm 0.001, USTECm 0.01), checked against 6.4's list. Can move: PS's claim rows
    (information), through their tick, as 6.4 sets it.
48. **The claim markets' start (R3).** Each market starts at its `DATA_START` (5.6), and PS's entry start date is the
    first bar's open time: 6.4's declared deviation, applied to them as to gold and BTC, since 6.11 runs PS's rows there
    with 6.4's settings. Can move: PS's claim rows only (information); the start date's effect on `dv` was not counted
    there.
49. **The claim markets' inputs (R4).** Only the plan's inputs are reconciled there, the only ones V(PS) and K(PS) read
    (6.11; 5.6, "every input value a row uses"); the alternatives, 6.4's input rows and port B's keywords are reconciled
    on gold and BTC only. Can move: nothing, since no claim row reads another input.
50. **The VWAP day on the claim markets (R5)** is the UTC day of the bar's open time (6.4), as on gold; the bars of a
    Sunday evening, where the week opens, form a day of their own. Can move: PS's claim rows (information).
51. **BTC's volume (R6).** The klines `load3` sets, with the shim's last-day rule (entry 4, item 1), which the test
    asserts; BTC's tick volume is `Context3.volume(tf, source="tick")`, the series the drafts read. Can move: nothing.
52. **Complete bars only (R7)**, as in the drafts; the test checks that every bar of the load is complete, on all six
    markets. Can move: nothing.
53. **Reporting (R8, a test design).** Assertion rewriting is off in the reconciliation module (`PYTEST_DONT_REWRITE`);
    messages name `dv` bars only (`why_dv`); an error on the real bars is reported by its type (`real_check`); port B's
    real-bar test names only the failed step (`real_step`); a missing store or kline folder skips. Can move: nothing;
    but see the second open point on `real_check` and `real_step`.
54. **Port B's real-bar smoke test (R9)** keeps its draft design: the script's own default start date, and lower bounds
    over the bars from it (labels per side, the warm-up done, finite series), reported as pass or fail only. Can move:
    nothing.

**PMAX** (`record:pmax`, its items 1-8 and 4a; `pmax.md` section 11).

55. **The load end written out (1)**, as item 14, as `run` keeps its own (3.3). Can move: nothing.
56. **The claim markets' `dv` (2)**, as items 15 and 25; the same reading as `ppst.md` and `ps.md`. Can move: their
    recorded counts only.
57. **The claim markets' readings (3).** Their rows read the script's readings only (6.11: V(PMAX) and K7), but each of
    the 14 alternative values is compared there bit for bit, its `dv` label events recorded. Port B's docstring claims
    concern gold and BTC and are checked there only; on the claim markets port B's test runs its contract checks, its
    formulations, its no-tie check and the readings that act by construction. Can move: nothing.
58. **Whole-span constants replaced by `dv` ones (4; 3.4; 11, item 9).** Port B's flips from the data start became its
    flips on `dv` (`DV_FLIPS`), with its docstring's `dv` rates. The bars from which the SMA seed (reading 9) and the
    start at -1 (reading 6) give the script's values became one check: every key bit for bit from the first `dv` bar on.
    The sanity bounds over the whole span became bounds on `dv`, and a check that each series opens in its first store
    month. Can move: nothing.
59. **Kept as checks (4a).** The contract's warm-up facts, which follow from the periods and hold on any bars, and the
    plan's data-start constants (2.1), checked against the shim's `DATA_START`. Can move: nothing.
60. **The volume (5).** PMAX reads none: both sources are passed as `v` and change no bit, and the test checks that
    `load3` set BTC's klines with the shim's last day, and no other market's. Can move: nothing.
61. **Truncation on the real bars (6)**, at 7.5's two cuts, both inside `dv`: both ports give the full series' bits on
    every bar kept. Can move: nothing.
62. **The claim markets' start (7).** Each starts at the shim's `DATA_START`; the check is that its first M1 bar lies in
    that month, since the plan pins no first minute for them. Can move: nothing.
63. **Reporting (8).** Real-bar failures name the series and the check, and give `dv` counts or the keys that differ at
    most; errors give their type only. The failure is raised after the handler has ended, so pytest prints neither an
    assertion's introspection nor a chained message (checked on planted failures, also with `-l` and `--tb=long`). Can
    move: nothing.

**SMB** (`record:smb`; `smb.md` section 10).

64. **The claim markets' `dv` (R1)**, as item 15. Can move: their recorded counts only.
65. **The claim markets' inputs (R2).** Their rows read the script's defaults only (6.11), but every shared reading,
    'Wicks', CHoCH off, the four combinations and the two swing sizes are reconciled there too. Recorded there: the
    defaults' `dv` counts, 'Wicks' on `dv`, and what the six readings that are moot on gold and BTC change on `dv`. Can
    move: nothing.
66. **The claim markets' start and volume (R3).** Their `DATA_START` (5.6) and their tick volume, which SMB does not
    read. The later-start check of trap 15 runs on gold and BTC only: no claim row needs it, and its start does not fit
    USTECm's span. Can move: nothing.
67. **A `dv` finding on the claim markets (R4).** Readings that are moot on gold's and BTC's `dv` are not all moot
    there. On EURUSDm 4H each pivot-tie reading adds 2 `dv` signals and removes 1. On GBPUSDm 4H one `dv` close sits
    exactly on an armed level, so the inclusive break adds 1 signal and removes 1, and the tie readings move one swing
    low but no signal. On USDJPYm and USTECm none of the six changes anything. On all four no `dv` bar breaks both sides
    (under 'Wicks' too), no signal bar follows a signal bar and no swing equals its level. Can move: nothing; the claim
    rows read the defaults (strict ties, reading 14; the strict break as written).
68. **Reporting (R5).** `check()` raises the failure without a traceback and `from None`, with messages that name `dv`
    bars only; an error on the real bars, an assertion inside a helper included, is reported by its type and not chained
    (`on_real`, `real_step`). Can move: nothing.
69. **The constants (R6).** Port B's check of the closest close to an armed level now uses the `dv` minimum in place of
    its old whole-span bound, and its fact checks read `dv` only. Its whole-span checks are structural (the contract, no
    volume read, the invariants, the closed forms, the mirror, a cut inside `dv`, the trade statistics moving only the
    trackers and counters), pass or fail. The script's statistics table is no longer computed on real bars, and its
    counters are compared with closed forms only (5.6). Can move: nothing.

**VST** (`record:vst`; `vst.md` section 9).

70. **The claim markets' `dv` (R1)**, as items 15 and 25 (`DV_EDGE`). Can move: their recorded counts only.
71. **The claim markets' volume and start (R2).** Their Exness tick volume through `Context3.volume` (2.3), the only
    volume V(VST) and K(VST) read there, from their `DATA_START` (5.6). Can move: nothing.
72. **Every case on the claim markets (R3).** All 14 alternative readings and centres (VS-H's hl2 among them), the event
    tables, truncation, section 4's checks and the third opinion run there too, although their rows read the script's
    defaults (6.11). Can move: nothing.
73. **Truncation on the real bars (R4)**, at 2021-01-01, 2024-01-01 and 2026-11-01, under the script's readings, for
    both ports and every volume source. Can move: nothing.
74. **No whole-span constant is asserted (R5).** The draft tests' bar counts from the data start, the dates of BTC 1H's
    zero-volume runs, the warm-up merge bars and a bound on where the Supertrend port as written parts from VS-H are
    gone. Pass-or-fail checks replace them: the warm-up readings and the EMA centre's SMA seed change something
    somewhere and nothing from the first `dv` bar on; the Supertrend port as written differs from VS-H only before its
    own first flip; the zero-volume windows are exactly those of the runs of ten or more bars, none on `dv`. Can move:
    nothing.
75. **The warm-up bars that the script fixes (R6)**, from its code (`vst.md` section 1's table), and the bars from which
    numpy's vote and the Supertrend port's bands are compared, stay as checks; none was measured on the market's bars.
    Can move: nothing.
76. **The zero-volume runs against `DATA.md` (R7).** Each series' runs are compared, pass or fail, with `DATA.md` part
    1's list (`data_zero_volume.csv`; 6.7: each decision is `DATA.md`'s), under its source names; the test skips without
    the file. Can move: nothing; it ties the test to part 1's file (the open points, below).
77. **More of section 6 recorded (R8).** The flips and circles per year, VS-G, and VS-H's flips, triangles and circles
    on `dv`, for both ports. Gold's and BTC's equal section 6's on `load3`'s bars; the claim markets' are new. Can move:
    nothing.
78. **VS-H's volume (R9).** Its counts use each symbol's first volume source (BTC: Binance); VS-H reads no volume, which
    the third-opinion test checks for each source. Can move: nothing.
79. **The load end written out (R10)**, as item 14. Can move: nothing.
80. **When a fixture skips (R11)**, as item 31; any other `load3` error fails, reported by its type. Can move: nothing.
81. **Port B's real-bar bands (R12).** Its band on the share of tied distances is 52-59 % on the claim markets, whose
    `dv` shares are 53.5-57.6 %, and unchanged on gold and BTC; its broad band of flips a year keeps its bounds but is
    read on port B's own `dv` (the bars that open on or after 2021-01-01 and close by the cut). Can move: nothing.
82. **The "changes nothing at all" claims (R13)** of port B stay as pass-or-fail checks over the whole span, now on the
    claim markets too (`flip_band` previous, `lab_before` na, `lab_strict` False, `circle_bar0` True, `ema_seed` sma,
    `loops` up); the reconciliation's `flip_band="previous"` check works the same way. Can move: nothing.
83. **Reporting (R14).** Pass or fail, through `pytest.fail` without a traceback; messages name the series, the reading,
    the keys that differ or `dv` counts; an exception on the real bars (a port, the ST port, the shim) is reported by
    its type; helpers that assert are wrapped, so that their arrays are never printed. Can move: nothing.

**AT** (`record:at`, its items 1-9; `at.md` section 10).

84. **The load end written out (1)**, as item 14. Can move: nothing.
85. **No claim market for AT (2).** 5.6's clause on the claim markets' 4H bars covers the series a rule reads. 6.11's
    claim rows are ST's and the six's (PPST, RMI, PS, PMAX, SMB and VST; 1.2), and no row reads AT's line (XTL, XAT,
    XAX) on a claim market. So AT's reconciliation of record covers gold and BTC 1H / 4H / 1D only. Can move: nothing.
86. **Both BTC volume sources (3).** The Binance volume of `load3`'s klines (`Context3.volume(tf)`, whose last day the
    test checks) and the tick volume (`source="tick"`, AT-TICK); gold reads its tick volume. Can move: nothing.
87. **Truncation on the real bars (4)**, at 2021-01-01, as in the draft, and at 7.5's two cuts, for both ports and every
    series: each port's cut run against its full run, and the two cut runs against each other. Port B's own test keeps
    its cut inside `dv`. Can move: nothing.
88. **Run B of the two later starts (5)** counts its 7- and 182-day offsets from the market's first M1 bar, 3.5's data
    start as `tradeiq3_data.py` (its reading 5) reads it, no longer from each timeframe's first bar as the draft did.
    Pass or fail only; the merge checks of record are `DATA.md`'s. Can move: nothing here; the test now reads 3.5 as
    `DATA.md` part 2 will.
89. **Constants from `dv` only (6).** Dropped: `RECORDED`'s bar counts from the data start; `MERGE`, the merge bars
    outside `dv`, now a check that every key but the RSI agrees on every `dv` bar and that the merge comes before `dv`;
    and the floor on the labels over the whole span, now more than 30 labels on `dv`. In port B's test, the count of
    bars with both MFI sums 0 over the whole span became 0 on `dv` (on every series), and the bounds on the merge of a
    start one year later became pass or fail; its labels a year, flat stretches and alternation of the labels read `dv`.
    The dropped values are not repeated. Can move: nothing.
90. **Reporting (7).** `check()` and `check_identical()` name the series, the reading, the check and the keys that
    differ (`dv` counts may appear). The `real_bar_test` decorator reports any other error by its type, without a
    traceback and `from None`; `passes()` wraps port B's assert-based invariants; a scratch probe confirmed that no
    array value leaks. Can move: nothing.
91. **When a fixture skips (8)**, as item 31; any other `load3` error fails. Can move: nothing.
92. **Claims about every bar that are not counts (9)** stay over the whole span, as pass or fail: in port B's test the
    vectorised formulation, the invariants, the first values, `from_one` moving only the four counters, and no MFI or
    RSI of exactly 50 on any bar; in the reconciliation, `switch_strict` and `label_filter="alternate"` changing nothing
    on any bar, and the last-bit readings moving some bit. Can move: nothing.

**The findings that bear on rows.**

- **ST-PINE equals ST on `dv`, bar for bar** (items 17 and 23), on gold and BTC, and on the claim markets, where it has
  no row. Its six rows (LS and LO on 1H, 4H and 1D, with F0, X0 and S2) read the events of ST's base rows with the same
  tokens on every window inside `dv`. Entry 5 applies: `select` compares their x1.0 trade lists on `dv`, and an ST-PINE
  row whose list is identical to its ST row's is reported as that row's duplicate, is not ranked and is counted once in
  7.9 (the decision that `record:st`'s fourth open point leaves to the plan's owner, and which entry 5 takes). This
  confirms with the reviewed ports what entry 3, item 2 found with a scratch transcription. Nothing is said here about
  the windows outside `dv`: entry 3, item 2's remark on the warm-up rests on bars outside `dv` and is information only.
  Can move: through entry 5, which of the two rows is named, and 7.9's count of trials.
- **RMI-R reads no volume** (item 35). 3.5 Part 3 concerns the series that read volume, among them the MFI of RMI, and
  RMI-R's events do not read the MFI. So `DATA.md` part 2 has no zero-volume decision to make for BTC's RMI-R series,
  and BTC's zero-volume runs cannot make them not examinable on any window. Can move: the examinability of BTC's RMI-R
  rows on the exam windows, if part 2 treated them as reading volume; nothing on the selection windows, where no such
  run lies (entry 3, item 21).
- **RMI's default line is unchanged** (the fix, above), and so is ST's `st`: every row that reads the script's line
  reads the values of the committed ports. Can move: nothing.
- **SMB's moot readings on the claim markets** (item 67) and **AT's lack of claim rows** (item 85) change no row: the
  claim rows read the defaults, and 6.11 gives AT none.
- None of these findings changes a rule, filter, window, threshold or row: the rows stay as section 6 lists them.

**What any agent displayed or printed about bars before 2021, by kind.**

- **The two additions** (`add:st:A`, `add:st:B`, `add:rmi:A`, `add:rmi:B`) ran on synthetic bars only. They loaded no
  market data and printed nothing about real bars.
- **The record agents' runs.** The tests printed their pass and skip summaries; a failure would have printed `dv` facts
  only (but see the second open point). Their scratch scripts printed pass or fail, `dv` counts and facts of `dv` bars,
  and for PMAX the times of USTECm's 4H bars from 2026-11-10 to the cut and of its last M1 bar before the cut. Four of
  the eight (PS, PMAX, SMB, VST) state that they did not open the drafts' scratch logs; the other four do not mention
  them.
- **What was displayed while editing.** To remove the whole-span constants, the agents of ST, PMAX, SMB, VST and AT had
  to read the committed tests that held them; PREREG 11, item 9 lists those kinds. Two reports describe what was
  displayed. SMB's agent read its old test files and `smb.md`, and one review diff showed the removed lines again in its
  session: whole-span counts, the dates of a pivot tie and of a swallowed break before 2021, and the 4H statistics
  table's counters and rates; none of it was copied into a file or a report. VST's agent displayed files that already
  print facts about bars before 2021: `DATA.md` part 1's zero-volume, kline-gap and span tables, `data_zero_volume.csv`,
  where the runs' dates are, and `holes.csv`'s USTECm rows of November 2026, besides the plan, `vst.md` sections 1-8,
  port B's docstring and the draft tests. It repeated none of them.
- **What stays in the repository.** The removed constants still sit in the committed drafts (14e705a), in the notes'
  earlier sections and in port B's docstrings ("What the readings change on our bars"), as written (PREREG 11, item 9).
  Nothing is hidden, but no test of record rests on them any more.
- **The notes' new sections** give counts from `dv` only and report the whole span by pass or fail. By kind: `st.md`,
  `ppst.md`, `rmi.md` and `at.md` name the plan's data starts (2.1); `ppst.md` and `rmi.md` the claim markets' first
  store months (spans that `DATA.md` part 1 prints, 2.4); `at.md` quotes the date that 3.5 gives for gold's data start
  plus 182 days; `smb.md` and `ps.md` name the later start dates their checks use (inputs, not facts of the bars). One
  kind is outcome-adjacent, on `dv` only: `ps.md` gives, for the claim markets, the "RE" labels and the "already open"
  drops, which depend on PS's model trade, as its section 6 does for gold and BTC (11, item 9).
- **The collected result** (`ports_finish_results.json`, about 06:08 IST). Its readings and open points repeat kinds
  listed above: the plan's data starts and first M1 bars, 3.5's date for gold's data start plus 182 days, the merge bars
  of PMAX's and VST's draft tests and VST's bound (whole-span warm-up facts of the drafts), PMAX's whole-span sanity
  bounds of its draft tests (a floor on the labels and one on the bars), the label floor of PS's port B smoke test over
  the bars from the script's start date, the later start dates of SMB's and PS's checks, and the kinds of every removed
  constant. It gives no other value, count or date of a bar before 2021-01-01.
- **This entry.** Its writer read the reports, the notes' new sections (and `st.md` sections 5-9), parts of the port and
  test files, the plan and `DATA.md`, and loaded no market data. Among what it displayed are facts about bars before
  2021 that those files already print: in `st.md` sections 5-8, the drafts' whole-span flip counts, the first-flip bars
  with their dates, the dates of two gold 1H flips before `dv`, the closest approaches from the data start, the bars of
  `ta.supertrend`'s first events in the warm-up and a lower bound on the bars before `dv`; in `DATA.md` part 1 and
  `holes.csv`, gold's count of holes from the data start and its holes that touch `e0` and `e1`, with their dates and
  lengths, two of gold's earliest holes, and USTECm's span row and its count of holes from the data start; in the plan,
  its windows table with the notes under it, 2.4's known holes, 5.6's data starts, 6.11's bad print and the dates 3.5
  gives for two of BTC's zero-volume runs; in port B's docstrings, the data starts and, in SMB's, gold's bar counts from
  the data start. It computed nothing, and none of it is repeated here.

**Open points that need action before `run`.**

- **USTECm's empty day.** The store holds no USTECm M1 bar from 2026-11-12 00:00 to the cut (2026-11-13 00:00); that
  makes the one USTECm 4H edge bar of the ports' `dv` counts (item 25). PPST's report asks that `DATA.md` part 1 list it
  among the holes longer than an hour, PMAX's calls it a `DATA.md` observation, and VST's note finds it among
  `DATA.md`'s holes. It is there: `holes.csv`, which `part1` wrote at about 04:40 IST, has the row from 2026-11-12 00:00
  to 2026-11-13 00:00 (22.8 hours outside the scheduled closures), and `DATA.md` counts it among USTECm's holes of 2026.
  A rerun of part 1 must keep it. PPST's report adds that the USTECm claim rows on `cw` will see it, PMAX's that it lies
  after `cw` ends. By 3.1 and 6.11 USTECm's claim rows are scored on `cw` and its halves only (6.11 gives `e1` to the
  three FX markets), which end on 2026-11-01, so no score of theirs reads that day. The USTECm holes they do meet are
  those inside `cw`, which `holes.csv` lists too (among them one that runs from 2026-10-29 00:00 past `cw`'s end).
  PMAX's listing also showed no USTECm 4H bar on 2026-11-10; `holes.csv` holds that day's hole as well, also after `cw`.
- **PS's failure helpers.** `real_check` in the reconciliation (`tests/test_tradeiq3_ind_ps.py`) calls `pytest.fail`
  inside its `except` block, so the failure is chained to the original error, and pytest prints that error's message
  through the chain (SMB's agent checked this on a synthetic scratch test). Port B's `real_step`
  (`tests/test_tradeiq3_ind_ps_b.py`) does the same, in a module whose assertions are rewritten, so an assertion's
  message there would show the values it compares; it was found while this entry was written, by a syntax-tree scan of
  the 24 port test files, in which no other helper calls `pytest.fail` inside an `except` block. So a failing real-bar
  test of PS could print a value or a bar from before 2021. To be fixed in the rules review: raise the failure after the
  handler has ended, or `from None`, as PMAX's, SMB's and AT's helpers do. No PS real-bar test failed in the run of
  record, so nothing was printed.
- **Stale port docstrings** (cosmetic; to be tidied in the rules review). The usage examples of port A still show study
  2's loader (`M2.load`, `M2.Context`) in PPST, PS, PMAX, SMB, VST and AT: text, not calls, which the static scan does
  not read. ST's port A says that ST-PINE's reconciliation with port B is still to come, and ST's port B that its
  ST-PINE has not been run on market data; RMI's port A does not yet point to `rmi.md` section 9. Port B's docstrings of
  ST, RMI, PMAX, SMB, VST and AT name study 2's loader as the source of the drafts' measurements. The sections "What the
  readings change on our bars" of ST, PPST, RMI, PMAX, SMB and VST keep the drafts' whole-span facts (PREREG 11, item 9;
  PPST's names no loader); AT's was cut back to `dv` counts in the drafts (entry 2) and keeps only statements on every
  bar and on the first days or months of the data. Whether to cut the others back to `dv` is for the review. The notes'
  earlier sections that the new ones supersede (for example `st.md` sections 6 and 9, `rmi.md` section 8, item 5, and
  `smb.md` section 9) stay as written.

**Open points of the reports that need no action before `run`.**

- The ATR's domain (item 18) is documented and pinned by a hand test; the input types (item 19) are documented and, by
  design, untested. Neither is changed, and both are logged here. The other way `record:st` leaves open, aligning port
  B's `Rma` call site with `tradeiq_ind`, would change port B's `st` as well.
- `DATA.md` part 2 (9.2, step 6) is still to be written: the merge checks of 3.5 Part 2 (PMAX's W = 53 and AT's two
  later starts among them) and the zero-volume decisions of Part 3 for the series that read volume (none for RMI-R,
  above). VST's reconciliation compares its runs with `data_zero_volume.csv`, which is not committed yet: the test skips
  without the file, and fails if its columns change. PREREG 6.8 asks the porting notes to report AT's merge bar of two
  starts: `at.md` section 6 does so for the draft (study 2's loader bars, run B counted from each timeframe's first
  bar), while section 10, which counts run B from the first M1 bar as 3.5 does, reports pass or fail only (PREREG 11,
  item 9). The merge bars of record are therefore part 2's (`record:at`, second open point).
- The sharpness checks on `load3`'s bars planted part of the drafts' misreadings only (PPST 4 of 25, VST 4 of 20 on
  EURUSDm 4H, RMI 12 with 7 of its 10 real-bar tests per copy); the full tables ran on study 2's loader bars. Some
  counts of `vst.md` section 4 (rows 8, 12, 16, 19 and 24, and row 9's selection-sort counts beyond "nb3 at most") were
  not recounted on `load3`'s bars.
- VST's note (`vst.md` section 9) gives the claim markets' `dv` tie shares (53.5-57.6 %) and smallest mixed-vote margins
  (1.0e-9 to 6.3e-5) from its scratch scan; the test asserts the tie counts (`RECORDED`) and a margin above 1e-12, not
  those values.
- VST's third-opinion test imports `tradeiq3_ind_st.py`, which the ST pass was changing: it passed on that file as it
  stood at its run (05:24-05:31 IST), the version committed in 2fc12a3 (last written at about 04:45), and it needs
  updating if ST's reading keywords change. The RMI rule module's tests, not run in this work, read `rsi_mfi` under
  `osc="rsi"` as the RSI, the reading settled here; the reconciliation keeps its own copy of the rule module's constant
  volume of 1. RMI port B's trace key `x` now always equals `rsi_mfi`.
- On the claim markets PS reconciles the plan's inputs only and did not count the stop's origin, and RMI's alternatives
  and RMI-R's line there are pass or fail, with no recorded counts.
- PS's reconciliation module turns assertion rewriting off; it must stay off for any run on real bars before both
  freezes.
- PS's and SMB's fixtures call `load3(symbol)`, whose default end becomes the data end once both freezes exist. Rerun
  then, they would load bars after 2026-11-13, and their check that nothing at or after that instant is in memory would
  fail. Before such a rerun the end is to be written out, as the other six do (noted while this entry was written).
- Intermediate runs of the static scan met other agents' files in mid-edit (one failure in PMAX's runs, one in SMB's);
  the final runs pass. The rule modules and their tests, drafted at the same time, were not edited by this work; three
  synthetic checks of the additions called them.

**What it changes.** Nothing in the plan: no rule, filter, window, threshold or row changes. The ports compute what the
drafts computed, except ST-PINE and RMI-R's line, which are new, and port B's `rsi_mfi` under `osc="rsi"`, which is now
port A's. The findings that bear on rows are handled by entry 5 (ST-PINE) and by `DATA.md` part 2 (RMI-R's volume). None
of this is a profit, a loss, a trade list or a score of a rule. Can move: as each item says.

(Checked and corrected before any result, 29 Nov 2026.)

## 7. The rules review (PREREG 9.2 step 8), 29 Nov 2026, before run

Written on 29 Nov 2026 at about 14:50 IST, before `run`: no rule has a trade list, a profit, a loss or a score on any
window. Study 4 is not frozen, so no sealed window has opened. Round 2 froze at 13:09 IST (b0aa0f1), during the review's
final check; with study 4 unfrozen both guards still read "not both frozen", and `load3` still ends at 2026-11-13.

**How the review ran.** PREREG 9.2, step 8: reviewers check the rule modules against the plan and the harness,
look-ahead first; a skeptic tries to refute each serious finding; every reading and every fix is logged here before
`run`. Seven lenses read the rule modules (`tradeiq3_rules_*.py`), the data module (`tradeiq3_data.py`), the driver
(`tradeiq3.py`), `tradeiq3_select.py` and their tests, with the 16 port test files: look-ahead (`lookahead`), the plan
in three parts (`plan-lines`, `plan-others`, `plan-vst-combo`), execution (`execution`), the data module (`data`) and
the driver (`driver`). They reported 80 findings. Each of the 57 rated serious went to a skeptic, who tried to refute
it: 1 was refuted and 56 were kept, some in the skeptic's corrected form (among them items 3, 8, 10 and 17). Six fix
groups then worked, each on its own files: shared (`tradeiq3_rules_common.py`), others (RMI, PS and SMB, and the 16 port
test files), lines (ST, PPST, PMAX and AT), vstcombo (VST), data (the data module) and driver (the driver and
`tradeiq3_select.py`). A final check fixed two regressions of the shared group's fixes, then ran `grid` against 6.12,
every synthetic test in one process and the real-market tests in one hold of the memory lock. The review was committed
in 40e24d8 (13:18 IST).

**The record.** The review's record (`study4/review/for_deviations.json` in the session's scratch folder, written at
13:15 IST) lists 36 fixes (shared 4, others 9, lines 6, vstcombo 2, data 9, driver 4, final check 2), 42 readings (29 of
the plan, 12 code contracts, 1 reading of a test), the 19 findings that the review left unfixed (N01-N19) and 10
reported open that had landed by its end (X01-X10), with the blob ids of the 40 files it covers; those are the files as
committed in 40e24d8. Items 1-43 log the fixes, one item per fix with the readings it rests on (by their record ids),
and the readings that stand alone; each gives the files, what changed, why (the plan's sections) and what it can move.
Items 44 and 45 give the final check's runs and X01-X10.

**After the commit.** This workflow then landed N01, N02, N03, N05, N07's PS half and N08 in the working tree (five rule
modules and five rule tests). A check read the result, and a second fix added a test of N07 to
`tests/test_tradeiq3_data.py` and corrected N07's reading (items 46-59). Nothing of it is staged or committed. The
decisions on the items left to the plan's owner follow as readings (items 60-65), then every finding left unfixed, with
its reason (items 66-79).

**What reruns: nothing.** Test-only and words-only changes move no row. Rule-module blobs changed, in the review and
after it, and every rule module's blob is in every row's run_code (7.5 item 3); but no grid of record and no `run_parts`
exist yet, so nothing reruns. No port A or port B file changed, and round 2's `bot_filters2.py` reads only
`tradeiq3_ind_*`, so round 2 reruns nothing and 3.6 does not apply.

**Bars before 2021.** No item states a value, count or date of a real bar before 2021-01-01; such bars are named by kind
only. The counts given are of synthetic bars, of tests or of `grid`'s rows. The real-bar runs of the final check, of
this workflow and of the shim's equivalence test (item 64) printed pass or fail only: no value, count or date of a bar,
and no profit, loss, trade list or score.

**The shared layer (`tradeiq3_rules_common.py` and its test).**

1. **SH-F1, the registry check of RMI's compute** (`tests/test_tradeiq3_rules_common.py`; seen under all seven lenses).
   3.5's registry is process state: in a joint session the RMI module attaches its compute at import, so the test's
   refusal "no compute attached yet" did not raise. The check is now two: RMI's registry entry has no `compute_ctx`, and
   its compute is none or the RMI module's own; and the refusal is tested on a key that the test registers itself and
   removes in a `finally` block. The `start=` refusals after it now also run in joint sessions. Reading SH-R4 (a code
   contract, 3.5): the shared layer leaves the script rows' computes, RMI's among them, to their own modules, which
   attach them at import. A one-bar peek in RMI's state and a stray compute attached to RMI are both caught. Can move:
   nothing (tests only).

2. **SH-F2, the video's rows on a claim market** (`tradeiq3_rules_common.py` and its test; rated a nit). `video_ids`
   refuses a module outside `CLAIM_MODULES` (AT) on a claim market, with `claim_rows`' error ("the claim markets run ST
   and the six (PREREG 6.11)"). It gives V and K on every grid market, and V1H and VLO on gold and BTC only. Gold's and
   BTC's output is unchanged (keys, values and order), on a claim market it equals `claim_rows`, and the docstrings no
   longer say that all are rows of the base set. A new test covers the claim markets. Reading SH-R1 (6.11 with 6 and
   8.1; it follows the text, and is not new): V1H and VLO are rows on gold and BTC only, so the claims that read them
   (9, 46, 47 and 68) are graded there; on a claim market the video's rows are V and K only, for ST and the six, and AT
   has none. Can move: nothing. ST's half had to follow (item 42).

3. **SH-F3, the words of S0 rows** (`tradeiq3_rules_common.py` and its test; the plan-lines lens, as the skeptic
   corrected it). New `S0_EXIT_WORDS` for X0 on an S0 row ("no target and no stop: out only at the opposite event, or,
   still open at the end of the window (of each of its runs, PREREG 3.7), at its last M1 close") and
   `exit_words(exit, stop)`, which checks both tokens, gives `EXIT_WORDS[exit]` for S2, SA and SP, and refuses S0 with
   any exit but X0. `describe_row` takes its exit words from it and, on S0 rows, leaves out "and after a stop or a
   target the row waits for the next event of either side"; the reversal stays in the LS words. Exactly 48 rows' words
   change (ST-SAR, PP-SAR, PMAX-SAR and RMI-ST, 6 each on gold and on BTC); the other 1,358 rows of the nine modules on
   the six grid markets are byte-identical. Reading SH-R2 (4.5 with 4.2 steps 4-6, 4.1's window edges, 3.7's runs and
   7.5 item 3's exact rule in words): an S0 row exits only at the opposite event, or at the last M1 close of the
   window's run if it is still open; the LS reversal keeps its condition ("when its own entry is allowed"); the plan
   pairs S0 with X0 only. Can move: the words of those 48 rows, which `FINALISTS.md` and the reports print; never an
   Exec. The describe tests of ST, PPST, RMI and PMAX had to follow (item 43; RMI's landed with the others group).

4. **SH-F4, an ATR of exactly 0** (`tests/test_tradeiq3_rules_common.py`; the execution lens). A new test sets ATR(14)
   to exactly 0 (not NaN) on a stretch of bars, for S2, S0, SA and SP, on both sides and with same-side events: the
   candidate opens nothing and makes nothing busy, and R14 stays finite. With `signal_exec`'s guard weakened to
   `np.isfinite(a)` it is the file's only failing test. Reading SH-R3 (4.2 step 3; not new, entry 4, item 54): "does not
   exist or is not above 0" includes an ATR that exists and is 0, so such a candidate is dropped before the harness for
   every stop, on either side. Can move: nothing (tests only).

**The others group (RMI, PS and SMB, and the 16 port test files).**

5. **OT-F1, PS's `real_check`** (`tests/test_tradeiq3_ind_ps.py`; must or should fix under all seven lenses). It closes
   entry 6's open point "PS's failure helpers". `except AssertionError: raise` is gone, and every failure leaves as
   `pytest.fail.Exception(f"{where}: {said}", pytrace=False) from None`. An assertion raised in the module's own frame
   keeps its message, which names `dv` bars only (the module's assertions are not rewritten); every other error is
   reported by its type only. `load3` runs inside `real_check` with its end written out, and a missing file still skips.
   The docstrings say never to use `--full-trace`. New test `test_real_check_reports_pass_or_fail_only`. Why: 3.4 and 11
   item 9; the old helper chained the original error, whose message pytest prints. Reading OT-R1 (a code contract): an
   assertion is the module's own when the frame that raised it has the module's globals. Entry 6's other remedy, raising
   after the handler, still chains inside a `@contextlib.contextmanager` helper, because the `with` statement is still
   handling the error when the generator raises; only `from None` stops pytest from printing it. Can move: nothing
   (tests only; no port A blob changed, so round 2 reruns nothing).

6. **OT-F2, port B's `real_step`** (`tests/test_tradeiq3_ind_ps_b.py`). It records the error's type and raises after its
   handler, `from None` and with `pytrace=False`; `load3` runs inside it with `end="2026-11-13"`. A new test plants a
   `ValueError` that carries a price, and a rewritten array assertion: neither the value nor "During handling" appears
   in pytest's report, locals and chain included. Reading OT-R2 (a code contract; 2.1, 3.3): `load3`'s end is written
   out as 2026-11-13 in the PS and SMB port tests (`ps`, `ps_b`, `smb`, `smb_b`), as in the other twelve; before both
   freezes the call equals the default, and after them the tests still stop at the cut. This closes entry 6's open point
   on PS's and SMB's fixtures. With item 5: the 16 port test files pass on synthetic bars (2,040 passed, 401 skipped),
   planted failures under nine option sets printed no leaking line, and PS's ports pass on real bars (96 passed, pass or
   fail only). Can move: nothing (tests only).

7. **OT-F3, the real truncation tests' errors** (`tests/test_tradeiq3_rules_smb.py`, `_ps.py` and `_rmi.py`). SMB's test
   follows RMI's pattern: a `FileNotFoundError` from `load3` skips; any other `load3` error is recorded as
   `load3 (Type)`, and each row's as `<row id> (Type)`; `pytest.fail(pytrace=False)` runs once, after the loop and
   outside every `except`. PS's and RMI's tests got the same `load3` handling. Why: 3.4 and 11 item 9, a failure names a
   row and an error type, never a value. Reading OT-R9 (a code contract, 3.4): a missing store or Binance file still
   skips with the test's own message, so the store months that a `FileNotFoundError` names are never printed. The real
   checks pass (2 each, pass or fail only). Can move: nothing (tests only).

8. **OT-F4, claim 55's guard** (`tradeiq3_rules_smb.py` and its test; must fix: claim 55 was computed on a window
   without the score guard). `claim55_stats` now begins with `S.score_guard(ctx.symbol, start, end, ...)`, so `claim55`
   is guarded through it, and the docstrings say so. A new test: refused on every sealed window before both freezes,
   open after. Why: 3.3. Reading OT-R4 (3.3; 8.1): `claim55`'s earlier `ctx.bars("4H")` only reads bars already in
   memory and computes nothing for a window. Its windows are not limited to `cw` and `e1` (the skeptic's correction):
   8.1 does not require it, and the limit would turn 3.3's `SealedError` into a `ValueError` that never opens; PS, ST
   and PPST also accept any window. Can move: nothing on `cw`; claim 55 now refuses sealed windows before both freezes.

9. **OT-F5, claim 42's episode** (`tradeiq3_rules_ps.py` and its test; must fix). `episode42` read the bar's open, not
   the decision bar's close. It now reads the decision bar's close (`tc`) for the month test and the Friday test, and
   the following Monday's 1D bar closes at Tuesday 00:00 UTC, counted from the decision. Reading C1 and the docstrings
   say 8.3's close, in [Friday 00:00, Saturday 00:00) UTC. The test's boundary bars: the 4H bar of Thursday 1 October
   2026 at 20:00 counts (stopped on the Monday, or by a gap stop at Sunday's reopen), and that of Friday 2 October at
   20:00 does not. Reading OT-R5 (8.3): the entry decision is the decision bar's close, counted in half-open UTC days,
   as the ST, PPST, PMAX and SMB modules read 8.3. This conforms to the plan, so it is not a deviation; only C1's
   wording changes. Can move: which longs claim 42 counts as Friday longs stopped on the following Monday; no result
   exists.

10. **OT-F6, SMB's pairs and its 8.4 statement** (`tradeiq3_rules_smb.py`; should fix, route B). The module docstring
    says that `tradeiq3_claims.claim67_pairs` forms claim 67's pairs and `tradeiq3_secondary.pairs_of` forms 7.12's
    (SMB-CH against SMB; SMB-X1 against SMB|F0|X0|S2, C6), and that 8.4's SMB statement is the claims driver's
    `PLAN_8_4` (`porting/smb.md` section 1). The module gets no `claim67_pairs`, `pairs` or `code_facts`. Reading OT-R6
    (7.12; 8.2, claim 67; 8.4): the drivers form these from the plan's text, and they give the comparisons that no
    module gives: SMB-CH against SMB, SMB-X1 against SMB|F0|X0|S2, X0 against SMB-X1 (claim 67) and VS-H against VS-T
    (N04, item 66). The driver's `claim67_pairs` also returns 32 ids for a market off the grid, but it is only called on
    gold and BTC. On synthetic gold and BTC the driver gives 32 pairs, every id a grid row and SMB's 6 among them, and
    the module pairs of ST, RMI and PS are subsets of the driver's. Can move: nothing.

11. **OT-F7, sealed-window tests of RMI's, PS's and SMB's extras** (their rule tests). A `folders` fixture points the
    guard's `STUDY_DIR` and `ROUND2_DIR` at tmp folders, and `freeze_both()` writes a stub `FINALISTS.md` and a matching
    sha256 into both. RMI: claim 33 is refused on every sealed window before both freezes and opens after (`walk()`
    gained `start=`, for synthetic markets inside `e1`). PS: claim 42 computes nothing on a sealed window. SMB: claims
    55, 56 and 57. SMB's hygiene test allows exactly `monkeypatch.setattr` of `STUDY_DIR` and `ROUND2_DIR`, as the
    static scan does. Reading OT-R7 (3.3; 8.1): the tests set the seal only through that injection. RMI's claim 33
    raises `ValueError` on `e0`, `e2` and `fwd` in both states (8.1: `cw`, and `e1` after both freezes) and
    `SealedError` on `e1` before them. PS's claim 42 and SMB's claim 57 read only dates there, so they give one "cannot
    be tested here" row and make no run. Synthetic markets that start inside `e1` are allowed: the load guard refuses
    ends past 2026-11-13, not early starts. Can move: nothing (tests only).

12. **OT-F8, F's flag `valid` in the RMI, PS and SMB computes** (the three modules and their tests; known item (f), the
    rule modules' part). Each compute gives `valid`, which the data module reads (item 29) and its merge check leaves
    out (item 30). RMI and RMI-R: `isfinite(rsi_mfi)`, so F = 14. PS's labels and its five derived series: port A's
    `ready` (L222), added to `KEEP`. SNP-X: True from bar 1. SMB: from bar 2 x swing_size = 50; SMB-CH: from bar 51. The
    tests pin the output sets and F, and the data test of RMI-R's F now runs and passes. Why: 3.5, the first valid bar F
    of each series, with the W applied max(W, F). Reading OT-R8 (3.5, F): each flag is the porting specification's F as
    3.5 gives it. RMI's F is 14, not the reviewer's 15, because port A's first possible event is a sell on bar 14. SMB's
    F is the constant 50, not "both swing levels exist", which depends on the data and would raise the W applied to
    79-236 bars on synthetic markets. PS's `ready` is port A's own warm-up gate; on real bars F can come later than W,
    and the data module then applies max(W, F). The data group read SMB and PS differently (N07): the decision on N07
    kept SMB's constant and gave PS `ready` and `date_allowed` (items 56 and 61), which replaces this item's PS
    sentences. Can move: the W applied where F > W, and so examinability; on the review's synthetic gold and BTC all 11
    series had F at or below the table's W (after N07, SNP-2020's F lies above it on a synthetic market that starts
    before 2020, item 51).

13. **OT-F9, the port tests' opt-in** (all 16 port test files; should fix: they read real bars in a default run). Real
    bars are skipped unless `TRADEIQ3_REAL_PORTS=1`: the gate is the first statement of each "real" fixture, before the
    store is touched, and each docstring gives the `heavy.sh` command. SMB's old real-bar passages name the opt-in and
    `load3(symbol, end="2026-11-13")`. No port A or port B file changed. Why: 3.6, memory-heavy runs go through the
    agents' lock. Reading OT-R3 (a code contract, 3.6): the opt-in is an environment gate, not the `slow` marker,
    because `-m "slow or not slow"` would run slow tests outside the lock; all store access in the 16 files goes through
    that fixture. A scratch plugin that refuses every store and `load3` entry point counted no call in a default run.
    Can move: nothing (tests only; no port A blob, so round 2 reruns nothing).

**The lines group (ST, PPST, PMAX and AT).**

14. **LN-F1, gold's calendar in AT's test** (`tests/test_tradeiq3_rules_at.py`; findings 1, 4, 6 and 11-14, one bug).
    The `gold_like` fixture had no weekends. `market()` now takes `t=None` and `walk()` passes its own times, and
    `gold_like` asserts its calendar (on 120 synthetic days: 17 gaps over 40 hours, no Saturday minute, 17 Monday 1D
    bars that span two days). The causality test now makes 338 cuts, 24 at Saturday 00:00 and 18 at Monday 00:00, and
    all pass. Reading LN-R6 (a reading of the test; 4.1, gold's calendar; 7.5 item 2): the truncation test must see
    gold's calendar, shut from Friday 21:00 to Sunday 23:00 UTC with each Sunday stub merged into Monday's 1D bar; the
    fixture asserts it, so it cannot silently go back to 24/7. Can move: nothing (tests only).

15. **LN-F2, PPST's words** (`tradeiq3_rules_ppst.py`). `signal_words` and the docstring's "What a row does" now say:
    TUp is the greater of the raw lower band (the centre minus 3 x ATR(10)) and the previous TUp while the previous
    close is strictly above the previous TUp, and otherwise the raw lower band; TDown is the mirror; there is no
    fallback (while the previous bar has no band, its test fails and the band is its raw value); the trend starts at +1
    and turns on strict closes, with no turn while the previous bar has no bands. The old words said that a reset could
    not raise TUp; on 40 synthetic walks it did on 1,937 bars, and the new words, written out as code, equal port A bit
    for bit there. Reading LN-R1 (7.5 item 3; the PPST spec's step 5 and traps 7 and 9; port A's `_band_kernel`): both
    band tests are strict; the "otherwise" branch takes the raw band whatever the previous band was, so a reset can
    raise TUp or lower TDown; a missing previous band or close fails its test; the trend starts at +1 on bar 0, so the
    first event is a sell, and the up test comes first whatever the trend. Can move: PPST rows' words only; no Exec.

16. **LN-F3, sealed-window tests of ST's, PPST's and PMAX's extras** (their rule tests). Windows are named through the
    shim's `window_span3`. (1) `ST.event_count`, `ST.video_run`, `PP.claim26_stats`, `PP.claim26`, `PM.claim48_counts`
    and `PM.claim48` are refused on `e1` in four states: nothing frozen, study 4 alone, round 2 alone, and round 2
    edited after its hash. (2) They open once both tmp freezes match, on synthetic markets built to the data end. (3)
    `PM.claim48` and `PM.claim49` raise `ValueError` on `e0`, `e2` and `fwd`, frozen or not. (4) `ST.claim12`,
    `PP.claim27` and `PM.claim49` give "cannot be tested" rows on sealed windows and make no run. (5) On spans labelled
    `e1` that hold the episodes, the extras raise `SealedError` before both freezes and grade after. (6) The older
    checks now patch both folders. All 12 refusal tests fail when the counting functions skip the guard. Reading LN-R5
    (3.1; 3.3; 8.1): `e2` is gold's only; `fwd` runs from 2026-11-13 to the data end (not `fwd-1`); USDJPYm has only
    `e1`. Claims 48 and 49 accept only `cw` and `e1` (8.1), so other windows raise `ValueError`, frozen or not;
    `PP.claim27` still raises it for BTC on `e2`, kept because the claims stage hands only `cw` or `e1`. No plan window
    holds an episode, so the guarded paths are shown on synthetic spans labelled `e1`; synthetic markets reach past
    2026-11-13 only after both freezes in tmp folders, as the shim's own test does. Can move: nothing (tests only).

17. **LN-F4, no copy of ST's rule in PPST and PMAX** (`tradeiq3_rules_ppst.py`, `_pmax.py` and `_st.py`, and the PPST
    and PMAX tests; finding 5, with the skeptic's full delegation). PPST's `st_video_exec` is `tradeiq3_rules_st.build`
    of `video_variant` (checked to be V(PPST)'s matched id), and claim 27 runs V(ST) with `tradeiq3_rules_st.video_run`.
    PMAX's `claim48_counts` takes its ST side from `tradeiq3_rules_st.event_count`, and its copy `_st_events` is
    deleted. The F3 and STP imports are dropped from both, the docstrings follow (PPST reading 7, PMAX reading 8, ST's
    `event_count` and `video_run`), and new tests pin both delegations. Reading LN-R2 (6.1; 8.2, claims 27(a) and 48):
    V(ST) for claim 27(a) is the ST module's own row and run, and claim 48's ST side is the events of every ST row; no
    module keeps a copy of ST's rule. Can move: nothing expected (the copies computed ST's rule); claims 27(a) and 48
    now read ST's own row by construction.

18. **LN-F5, AT's 7.12 pairs** (`tradeiq3_rules_at.py`, `tradeiq3_rules_st.py` and AT's test; finding 9, AT's part). New
    `pairs(symbol)`: AT-R against AT with the same tokens (1H, 4H and 1D; LS and LO; F0, X0 and S2), 6 pairs on gold and
    on BTC and none elsewhere, each a grid row, worded "AT-R against AT: does volume help? (the RSI switch in place of
    the MFI; C5)". ST's `pairs()` docstring no longer implies that every other 7.12 pair only swaps a filter, exit or
    side. Reading LN-R4, AT's reading 10 (7.12; 6.10's C5): 7.12's only AT control is AT-R against AT with the same
    tokens; 7.12 pairs AT-C, AT-X, AT-ALT and AT-TICK by no rule. Can move: nothing; `tradeiq3_secondary.pairs_of` forms
    the same pairs from `grid.csv`.

19. **LN-F6, the information flag of ST's and PPST's claim rows** (both modules and their tests; finding 10, their
    parts). PPST's `_claim_row` sets `information = window != "cw"`, an `e1` row's note starts "information (8.1: the
    claims on e1)", and `information` is in `CLAIM_KEYS` (PPST reading 11). ST's `claim12` sets `information` to the
    claim spec's flag or `w != "cw"` (ST reading 12). The PPST tests assert the flag on claim 26's and claim 27's rows.
    Reading LN-R3 (8.1): a claim row is information on every window but `cw`, the halves `cw-a` and `cw-b` included, as
    in PMAX, RMI, COMBO and VST; claim 12(d) on USDJPYm is always information; only `e1` rows get the note's prefix, and
    ST's notes are unchanged. Can move: how `CLAIMS.md` marks claim rows outside `cw`; no number. PS's and SMB's rows
    followed after the review (N02, items 47 and 48).

20. **Reading LN-R7, the episode dates** (8.3; the five episode extras, claims 12, 27, 42, 49 and 57). The entry
    decision is the decision bar's close `tc`; a date span is [first day 00:00, last day + 1 00:00) UTC; and gold's
    Friday 20:00 4H bar, which closes at Saturday 00:00, is a Saturday decision, as in study 2's MSD-P2. ST, PPST and
    PMAX keep 8.3's letter so, and PS (item 9) and SMB read it alike. Can move: nothing.

**VST (the vstcombo group).**

21. **VC-F1, 6.7's assertion sees both kinds of decision** (`tradeiq3_rules_vst.py`; the plan-vst-combo lens, should
    fix). It compared only "not examinable (data)", so a warm-up event that `DATA.md` part 2 missed or invented still
    passed. A new `BEFORE = "before the span"` sits beside `INSIDE`. `data_expected` returns
    `{"examinable": word != INSIDE, "warm_up": word == BEFORE}` per timeframe, volume and window, so part 2's
    three-valued word is kept. A new `_agrees` reads a mapping before the pair form and compares `examinable` and, where
    the series is examinable, whether a merge start exists against `warm_up`; `check_zero_volume` uses it for every key.
    The bool, pair and `ZeroVolume` forms behave as before, and no signature changed. The docstrings say what the
    assertion reaches (item 25). Reading VC-R1 (6.7; 3.5 Part 3; 2.4 part 2): a series' zero-volume decision on a window
    is of two kinds, a run with a bar inside the span ("not examinable (data)") and a run that ends before it (a warm-up
    event, settled by a merge check that starts after it). 6.7's "asserts that its own check gives the same decisions"
    covers both, and part 2's word ("inside the span", "before the span" or "none") carries both, so all three values
    are read. No entry narrows this; entry 3, item 21 restates both kinds. VST's tests pass (69, 2 skipped), and so do
    the real gold and BTC checks (2, pass or fail only). Can move: nothing on the expected data; the assertion now fails
    where part 2 misses or invents a window's warm-up events.

22. **VC-F2, its tests** (`tests/test_tradeiq3_rules_vst.py`). The part 2 test's expectation is in the mapping form. Two
    planted tables must print "failed": on 1H a warm-up event turned into none (missed), and on 4H none turned into a
    warm-up event (invented), with the same changes to part 2's own table. A new test, with one run inside the span and
    another before it, pins that this gives no false failure. Mutants: `_agrees` without the warm-up comparison fails 3
    tests, and comparing it where the series is not examinable fails 2. Can move: nothing (tests only).

23. **Reading VC-R2 (6.7).** Where part 2's word is "inside the span", it does not say whether another run ends before
    the span, so the warm-up event is compared only where the series is examinable; comparing it there too would wrongly
    fail series whose spans also have a counted run before them. Can move: nothing.

24. **Reading VC-R3 (a code contract; 3.5 Part 3).** The module's `merge_from` is set exactly when a counted run ends
    before the span (the bar after the latest such run always lies inside the series, at or before the span's first
    bar), so `warm_up` is compared with whether `merge_from` is set. Can move: nothing.

25. **Reading VC-R4 (6.7; 2.3; 3.5 Part 3).** Part 2's word is per window, so the assertion catches a window whose
    warm-up events part 2 missed or invented, all of them, but not one missed run while another also ends before that
    span. On the expected data that is enough: inside 6.7's range each counted run that 3.5 Part 3 names lies inside a
    span, so missing one flips an examinable, and the longer run that it names ends before 6.7's range. Can move:
    nothing.

26. **Reading VC-R5 (a code contract; 3.5 Part 3; 2.4 part 2).** No new false failure: part 2's span start uses
    `closed_bars`, which counts complete bars only and equals the module's `searchsorted` except at the data end. Where
    both say that a series is examinable, their runs before the span match whenever their run lists match, and both
    lists use the same rule (the "VST" registry entry: zero_run 10, no day-first rule) and the same volume. Can move:
    nothing.

27. **Reading VC-R6 (a code contract).** The mapping is read before the pair form, because unpacking a two-key dict
    gives its keys, and a (bool, bool) pair or a two-field named tuple would be read as (examinable, merge_from); hence
    a dict, not a pair. Can move: nothing.

28. **Reading VC-R7 (6.7; 3.5 Part 3).** 6.7 places the module's check from 117 bars before the earliest window's start
    to the last loaded bar, which leaves out on purpose the longer run that 3.5 Part 3 names. A run-list comparison, if
    ever added (N09, item 68), runs from the earliest compared span's start, not over the whole data. Can move: nothing.

**The data module (`tradeiq3_data.py` and its test).** Its readings 3, 7, 8, 12, 13, 15 and 16 (DA-R3 to DA-R16) are
logged before `DATA.md` part 2 and `run`, which apply them.

29. **DA-F1, the series whose F was "not given"** (`tradeiq3_data.py`; finding (f), fix 1). `DIRECTION_KEYS` now names
    ST (10, 3), ST-PINE, PPST, its three tie series and PMAX; `_line_valid` reads AT's line `at` for AT and AT-ALT;
    `first_valid` reads the flag `valid` (`F_FLAG`). ST-PINE now gives F = 9, each tie series its port's first finite
    `tsl`, and AT-ALT AT's first finite line. Why: 3.5 and 2.4 part 2, part 2 gives every series' F. Reading DA-R7 (3.5,
    F): F comes from `valid` (or `ready`), then from the first non-zero `direction` of the `DIRECTION_KEYS`, then from
    the line. On synthetic gold and BTC the series with no F fell from 21 to 16 by this change, and to 5 with the others
    group's flags (item 12; the five are N06's, item 60). Can move: the W applied where F > W, and so examinability.

30. **DA-F2, the merge check leaves F's flag out** (finding (f), fix 2b). `_agreement` compares every key but `valid`,
    and keeps the check that both runs give the same keys; readings 7 and 8 are reworded. Reading DA-R8 (3.5 Part 2):
    the merge check compares the series' values, and `valid` is F's flag; FS's `ready` is still compared, as before;
    ATR(14)'s `valid`, which the stop reads, has no merge check. An SMB flag based on swings moved none of 408 synthetic
    1D merge results per symbol. Can move: nothing through the merge check.

31. **DA-F3, the F tests read the production computes** (`tests/test_tradeiq3_data.py`; finding (f), fix 3). ST-PINE's F
    is its ATR period minus 1 (9); RMI-R runs through part 2 with F its first finite RSI (this test now runs and
    passes); a new test checks PPST's three tie series and AT-ALT against their ports; another shows that a difference
    in `valid` alone does not fail a merge check, while the two runs must still give the same keys. Why: 3.5. Can move:
    nothing (tests only).

32. **DA-F4, a required window that the data rule leaves out** (`tradeiq3_data.py` and its test; finding 2).
    `row_examinability` writes a bool column `window_data_fail`, True only in the window-level data-rule branch.
    `row_status` waives such required windows (listed in `required_waived`), and `examinable_required` stays a bool even
    when every required window is waived (as with BTC's `e1`, its only one). A file without the column gives the strict
    reading. A series-level zero-volume "data" still fails a row. `DATA.md`'s rows block lists the waived windows.
    Reading DA-R15 (3.5; 3.7; 7.2-7.4): a required window that the window-level data rule leaves out is waived, as round
    2's committed item 11 does and as `tradeiq3_exam.exam_verdict` reads it ("passes the windows that remain"); the
    strict reading is the alternative. Can move: nothing on `DATA.md` part 1's decisions (the data rule keeps every
    required window of gold and BTC); otherwise the selectable set, the champions and the exam words of a symbol whose
    required window the data rule leaves out.

33. **DA-F5, reference quarters before a data start** (`tradeiq3_data.py` and its test; finding 3, US30m). `data_rule`
    checks every quarter it judges against the shim's `DATA_START`, not the first loaded bar, and raises a `ValueError`
    naming the symbol, window, quarter and reference quarter when the reference lies before the data start; USTECm, with
    no ruled window, passes. US30m is the named exception (`LATE_REFERENCE`, `late_reference()`): its reference is the
    M1 bars per calendar second of the whole quarters of 3.7's reference years (2019 and 2020) that start at or after
    its data start, times each quarter's (or part's) seconds; the reference column and `DATA.md`'s quarters block record
    it. Reading DA-R3 (3.7; 7.10): this keeps US30m's reference outside `tr`, so a thin quarter never lowers its own
    expectation; the guard is per judged quarter and keyed on `DATA_START`, where `load3` reads, so synthetic markets
    pass; gold's, BTC's and the FX pairs' references and decisions are unchanged. Can move: US30m's `tr` quarters, so
    its transfer examinability; nothing before both freezes.

34. **DA-F6, part 2 on a load that ends before part 1's windows** (finding 4). New `_late_windows` and `_check_end` read
    part 1's window ends from `data_runs.csv` (falling back to the runs' ends, never to the shim's windows). Part 2
    checks before the shim's load (the requested end) and after any load (the market's end), and raises a `ValueError`
    naming the windows, part 1's window end and part 2's load end before anything of the symbol is written. Reading
    DA-R13 (2.4: part 2 builds on part 1's windows): the stricter check that `data_spans.csv`'s load end equals part 2's
    is not added, since that file is written after part 1's whole loop and can be stale, and the `data_runs.csv` check
    catches the case that changes decisions. Can move: nothing; the check is quiet on today's `data_runs.csv`.

35. **DA-F7, rows of markets off the grid** (finding 5, part 1). `grid_variants` raises for a transfer market, or any
    symbol off the grid; `examinable()` defaults to the grid's markets, so rows of other symbols are never recomputed or
    deleted. Reading DA-R12 (7.10; 2.4): `tr` is checked at the transfer stage, on the moved rows (N10, item 69). Can
    move: nothing.

36. **DA-F8, an error inside a series check** (finding 6). `series_checks` runs each read's checks in a new
    `_read_checks` helper (body unchanged). On any exception it raises
    `RuntimeError("<symbol> <key> <tf> <volume>: <type> (message withheld, PREREG 3.4; 11, item 9)")` after the handler,
    with no cause or context; the "need" `ValueError` is unchanged. Reading DA-R16 (3.4): such an error is reported by
    its type and the read only; `_vst_assertion` is left as it was. A planted NaN kline volume gives exactly that line,
    with no bar and no value, and part 2 writes nothing. Can move: nothing.

37. **DA-F9, missing tests** (finding 7). Where the longer offset fits, both must pass: a parametrized test fails each
    offset alone (30 days stands in for 182 on a short synthetic market). The W lead-in edge: windows starting on
    synthetic bars 644, 655 and 656 give "inside the span" and "data" for the first two, and "before the span", a failed
    zero-volume merge and "warm-up" for the third. Why: 3.5 Parts 2 and 3. A scratch matrix of 16 mutants is all caught.
    Can move: nothing (tests only).

**The driver and select (`tradeiq3.py`, `tradeiq3_select.py` and their tests).** No real `run_parts` exist yet, so the
new store key in the `_market` stamp moves no recorded part.

38. **DR-F1, a store refresh** (finding 1, should fix: a refresh left `run_info.csv`'s spans stale). With no loader,
    `run_job` reads the store's spans once per run, before the symbol loop, adds them to the `_market` stamp (key
    `store`) and builds `run_info.csv` from the same spans; the lazy read is gone, and no row stamp holds the spans. A
    changed span is logged by the symbol's name only, never a tick. Reading DR-R1 (7.5 item 3: a result's identity
    includes the data served): the store's first and last tick lie past the cut and no row reads them, so they stamp the
    `_market` part, not a row. After a refresh `run` rewrites that part (buy-and-hold and the spans) and `run_info.csv`
    and recomputes no row; `freeze`'s refusal of a changed span clears once `run` and `select` run again, and a symbol
    not rerun stays refused. Can move: nothing; the `_market` part and `run_info.csv` only.

39. **DR-F2, BTC's kline files in `FINALISTS.md`** (finding 2: they were missing when BTC had no champion). `data_check`
    gains `klines=` (BTC's list: `kline_files3` of the BTC market that it loads again, inside the withheld block), and
    the new `tradeiq3.kline_sha1(files)` is `binance_identity`'s hash. `freeze` always takes `FINALISTS.md`'s kline
    lines from that list, and the new `tradeiq3_select.kline_problems` refuses before the cut checks, writing nothing,
    when (a) on the store's path the list is empty, (b) its sha1 differs from `run_info.csv`'s `binance_sha1` where one
    is recorded, or (c) the manifest's BTC list differs; the list also goes to `finalists_md` and to the parse-back
    check. Reading DR-R3 (7.5 item 3; 2.3, BTC's volume is the Binance klines): `FINALISTS.md` records BTC's 1h kline
    files with their published sha256 whether or not BTC has a would-be champion. Reading DR-R5 (a code contract):
    `data_check` takes the list when the market's klines are set (truthy), the condition `rederivation_inputs` uses for
    the manifest's list, so equal markets give equal lists (the reviewer's verdict said "is not None"). Reading DR-R8 (a
    code contract; 7.5): the `FINALISTS.draft.md` that `select` writes has no kline line when BTC has no would-be
    champion, and says that `freeze` writes them from the BTC market that its data check loads again. Can move:
    `FINALISTS.md`'s kline lines; `freeze` may refuse; no result.

40. **DR-F3, exception text on the store's markets** (finding 3). New `withheld(real, what)`: on the store's markets any
    exception is raised again as `WithheldError` (a `RunError`) `from None`, as
    `<what>: <type> at <file>:<line> in <function> > ... on the real bars (message withheld, PREREG 3.4)`. It wraps
    `run_job`'s spans read, load, identity, buy-and-hold and warm-up; `_score`'s build and scoring; `data_check`'s load,
    identity and klines; `cut_check`'s load; `recompute`'s build and scoring; and `select`'s re-derivation (its loads,
    identity, klines, build and decision tables). `_per_bar`'s message names the array, not its shape or the bar count.
    `_Work` gains `real`, and the exception is cleared from `__exit__`'s locals. Reading DR-R2 (3.4): what was being
    done (the row id, or the job, symbol and module), the type and the code sites are reported, never the message; on a
    test's market (a loader given) the message is kept; the text is written nowhere. Reading DR-R6 (a code contract):
    the code sites come from `traceback.walk_tb` (file, line, function), without reading a source line; `WithheldError`
    subclasses `RunError`, so existing callers still catch it, and a nested wrapper passes an error already withheld
    unchanged. Reading DR-R7 (a code contract; 3.3, 3.4): the guard errors that pass unchanged are study 2's
    `HoldOutError` and its subclass, the shim's `SealedError` (with the code check's `CodeChangedError`); study 1's own
    base `HoldOutError` can fire only while study 1's `FINALISTS.md` is missing, would then be withheld like any other
    exception, and is not listed because reaching it through study 1's module could trip 3.3's scan. Can move: nothing;
    error text only.

41. **DR-F4, `freeze`'s read of the store's metadata** (finding 3's remaining gap). `store_span_changes` reads the
    store's spans inside `withheld(True, ...)`, always, since that metadata is the store's whatever the loader (on a
    malformed `meta.json` pandas would quote a tick past 2026-11-13); its signature is unchanged. Reading DR-R4 (3.4):
    `select`'s re-derivation and `freeze`'s data and cut checks report an exception on the store's markets by what was
    being done, its type and its code sites, and a per-bar array of the wrong length is refused without its shape or the
    bar count. Can move: nothing.

**The final check.**

42. **FC-F1, ST's video ids on the claim markets** (`tradeiq3_rules_st.py`; a regression of item 2). ST's `video_ids`
    names K2 only where the shared `video_ids` names V1H (gold and BTC), so only V, K and K1 (= K) are named on a claim
    market. Before, it raised `KeyError` on EURUSDm, GBPUSDm, USDJPYm and USTECm, in `ST.video_ids`, `ST.video_variant`
    and claim 12's episode (d) on USDJPYm, the path the claims stage takes. Gold and BTC keep the same keys, values and
    order (V, K, V1H, VLO, K1, K2). Why: 6.11 (on a claim market only V and K are rows) with 6.1 ("V1H(ST) is K2", on
    gold and BTC). Can move: nothing; `grid.csv` is byte-identical before and after.

43. **FC-F2, the other groups' tests** (`tests/test_tradeiq3_rules_st.py`, `_ppst.py` and `_pmax.py`; a regression of
    items 2 and 3). The shared group's test edits, as the lines group had verified them: ST's claim-market test expects
    V, K and K1, with the plan's rows as values; the describe tests of ST, PPST and PMAX read `C.exit_words(exit, stop)`
    and assert that an S0 row says neither "out at the stop" nor "after a stop or a target". The ST-SAR LO assertion was
    left out because it needed N01, and landed with it (item 46). The 11 failing tests (ST 7, PPST 2, PMAX 2) pass. Can
    move: nothing (tests only).

44. **The final check's runs.** (a) `grid`, exit 0: all 86 count rows equal the plan's table (6.1-6.11) and 6.12's
    summary; 1,406 rows (672 on gold, 678 on BTC and 56 on the claim markets), 518 eligible on each symbol; how the
    eligible rows split into selectable and not examinable is `DATA.md` part 2's to decide (2.4). `grid.csv`'s sha256 is
    141a9bb53cfffbe1308d5d389cfc6d3d453cc36d26da66ce4e82dcd80af36fbe. (b) Every synthetic test (45 files) in one
    process, with no real-bar opt-in set and a plugin that refuses any read of real bars: 4,725 passed, 425 skipped (419
    opt-in real-bar tests, and 6 of PMAX's TSF with a length of 2) and 4 failed, all in `tests/test_tradeiq3_report.py`,
    another workflow's module, which that workflow edited during the run; on its current version the file passes alone
    (35 passed, 1 xfailed), so none came from the review's fixes. No real-bar read was refused; the shim's committed
    test listed the store's metadata 15 times (folder names and first and last ticks, no bar), as it does alone. (c) The
    real-market tests, in one hold of the lock (12:51-13:13 IST) and with `--tb=line`: the eight ports' real-bar tests
    with `TRADEIQ3_REAL_PORTS=1` (passed: ST 58, PPST 44, RMI 66, PS 26, PMAX 48, SMB 64, VST 72, AT 20) and the nine
    rule modules' real-market tests (2 passed each, PMAX 3), every step exit 0 and pass or fail only. The shim's
    real-bar equivalence test was left out (N18, item 64). (d) The static scan alone: 168 passed. (e) Round 2 froze 21
    seconds after the synthetic session ended, while the real run was on its last steps. The reviewed modules read round
    2's freeze only through `both_frozen()` and `canonical_both_frozen()`, which stayed False, and the report tests and
    the static scan, rerun after the freeze, pass. Can move: nothing.

45. **Findings reported open that had landed by the end (X01-X10).** X01 and X02: ST's `KeyError` on the claim markets
    and the describe tests (items 42 and 43). X03: RMI's describe test, with the others group's edit. X04: the driver
    put `traceback.format_exc()` of a row error into `RunError`; `_score` now runs inside `withheld`, so the pool
    formats only the withheld error (item 40). X05: PS's episode edge tests (item 9). X06: a test of claim 67's 32
    pairs, in part (item 79). X07: entry 6's open points on PS's failure helpers and on PS's and SMB's `load3(symbol)`
    (items 5 and 6). X08: a collection error of `tests/test_tradeiq3_data.py` from a concurrent edit, gone in the joint
    session. X09 and X10: failures of `tests/test_tradeiq3_report.py` and `tests/test_tradeiq3_accounts.py` caused by
    other workflows' concurrent edits; the report file passes alone on its current pair (35 passed, 1 xfailed), the
    accounts file passed in the final check's joint session, and neither failure came from the review's fixes. Can move:
    nothing.

**After the commit: the pre-run fixes of this workflow (in the working tree, not committed).** The review's exact
changes for N01, N02, N03, N05, N07's PS half and N08, with the additions named below; a check of the result; and a
second fix that added a test of N07's effect and corrected N07's reading, which items 56 and 57 give in place of the
first fix's.

46. **N01, ST-SAR's words** (`tradeiq3_rules_st.py`, `SIGNAL_WORDS["ST-SAR"]`). Before: "...the script's own model: no
    stop, so a sell reverses a long and a buy a short, an LS row is always in the market once its first event has filled
    and an LO row is long or flat". After, the review's text exactly: "...the script's own model: no stop; on LS a sell
    reverses a long and a buy a short, so the row is always in the market once its first event has filled; on LO a sell
    only closes the long, so the row is long or flat". The prefix that the describe test reads is kept. Beyond the exact
    change, the module docstring's ST-SAR bullet got the same wording by side. `test_h_describe_every_row`
    (`tests/test_tradeiq3_rules_st.py`) asserts that "on LO a sell only closes the long" is in a row's words exactly
    when its rule is ST-SAR. Why: 4.5 and 7.5 item 3; the old words said "a sell reverses a long" on LO rows too (they
    were so before the review, so the final check, which fixed regressions only, left them). Reading: `SIGNAL_WORDS` is
    keyed by rule, so the words change on all 12 ST-SAR rows (6 on gold and 6 on BTC, LS and LO), not only on the 3 LO
    rows per symbol that the review named; the LS rows say the same thing in a new order. A words check found the other
    148 of the 160 ST rows on the six grid markets byte-identical. Can move: the words of the 12 ST-SAR rows; no Exec
    (ST-SAR has no claim-market row).

47. **N02 (a), the information flag of PS's claim rows** (`tradeiq3_rules_ps.py` and its test). `CLAIM_KEYS` gains
    `information`, and a new `_E1_NOTE` is "information (8.1: the claims on e1)". `_claim_row` now sets
    `information = window != "cw"`, and on `e1` the note gains that text as a prefix (followed by "; " and the old
    note), or is that text alone when it was empty. Beyond the exact change: a docstring for `_claim_row`, `information`
    among the documented row keys, and a new reading C2, worded like PPST's reading 11. Tests: claim 42's `cw` row has
    the flag False, and its `e1` row True with that note; a window named `e1` over `cw`'s synthetic span inside `dv`
    gives `cw`'s row but for the window, the note (prefixed) and the flag; the sealed-window rows carry the flag and the
    `e1` note. Why: 8.1 (item 19). Can move: the information marking of claim 42's rows outside `cw`; no number.

48. **N02 (b), the same for SMB's claim rows** (`tradeiq3_rules_smb.py` and its test). A module `_E1_NOTE`, and `_row`
    sets the same flag and note (before, it had neither); the docstring's row keys name `information`, and a new reading
    9 says so. Tests: `cw` rows have the flag False; claims 55 and 56 on a window named `e1` over the same synthetic
    span inside `dv` equal the `cw` rows but for the window, the note (prefixed) and the flag, and claim 55's rows on
    `cw-a` are information without the prefix; claim 57 is False on `cw` and prefixed on a leg named `e1`; the
    sealed-window tests of claims 55, 56 and 57 assert the flag and the note. Why: 8.1. Can move: the information
    marking of claims 55-57 outside `cw`; no number.

49. **N03, claim 58 without BTC** (`tradeiq3_rules_vst.py`, `claim58`, and its test). After the bad-window `ValueError`
    and before it reads BTC's context, the extra returns no row when the evidence's markets (`ev.symbols`; by default
    gold and BTC) leave BTCUSDm out. Before, it always read BTC's context. The docstrings say so. Tests: with gold and
    BTC the rows are unchanged; with gold alone it returns no row on `cw`, on `cw` with `e1`, and on `e1`, through a
    context that fails if it is ever called, and a bad window still raises. Why: 8.2, claim 58 is BTC 4H's. Can move:
    claim 58 on an evidence without BTC (no row, and no BTC context read).

50. **N05, two `pairs()` docstrings** (`tradeiq3_rules_rmi.py`, `tradeiq3_rules_ps.py`). "Every other pair of 7.12 swaps
    one shared token" became "Every other pair of 7.12 that holds an RMI row (a PS row) swaps one shared token ... and
    needs no module code", as AT's reads, because 7.12 also pairs scripts against ST, controls and the plan's own
    levels. Beyond the exact change, PS's module docstring got the same rewording. Can move: nothing (docstrings).

51. **N07, PS's F flag** (`tradeiq3_rules_ps.py` and its test; SMB was not touched for N07). `KEEP` gains port A's
    `date_allowed` (L306), with a comment that says why; a new `label_valid(out)` (in `__all__`) gives
    `ready & date_allowed` as a new array; `labels_compute` and `derived_compute` (SNP-A, SNP-AA, SNP-V1, SNP-2020 and
    SNP-NY) take `valid` from it; reading 11 is reworded. SNP-X's flag (True from bar 1) is unchanged. Tests: the flag
    of "PS labels" equals `ready & date_allowed`, with `date_allowed` True from bar 0 and F the warm-up; SNP-A's F is
    the warm-up; on a synthetic BTC 4H market that starts before 2020, SNP-2020's `ready` still turns on at the warm-up,
    but F is its first 4H bar opening at or after 2020-01-01, above W (267), no label comes before it, and the data
    module's F agrees (`D.first_valid`, `D.warm_bars`). Why: the decision on N07 (item 61). Can move: SNP-2020's F (item
    57).

52. **N08, sealed-window tests of claims 58 and 66** (`tests/test_tradeiq3_rules_vst.py`,
    `tests/test_tradeiq3_rules_combo.py`). VST: on a synthetic BTC market inside `e1`, claim 58 raises `ValueError` on
    `e0`, `e2` and `fwd`, frozen or not; before both freezes `e1` raises `SealedError` on its own span and on a span
    inside it that the market holds (through `score_guard` in `claim58_counts`); once both tmp folders are frozen, that
    span gives six rows, all information, the Binance rows' notes start with 8.1's words, and the counts are those of
    `claim58_counts` on the span. COMBO: `walk()` gains `start=` (its default unchanged); a `folders` fixture
    monkeypatches only `STUDY_DIR` and `ROUND2_DIR`, as the static scan allows; `freeze_both` writes stub `FINALISTS.md`
    files with a matching sha256; on synthetic gold, on gold's calendar inside `e1`, claim 66 (which executes through
    `run_exec3`) is refused on every sealed window before both freezes and opens after, its `e1` rows equal to its `cw`
    rows on the same span but for the window, the note and the flag. Reading (3.3; 8.1): claims 58 and 66 accept only
    `cw` and `e1`, so `e0`, `e2` and `fwd` raise `ValueError`, frozen or not, never `SealedError`. Can move: nothing
    (tests only).

53. **The second fix: a test of N07's effect** (`tests/test_tradeiq3_data.py`, whose paragraph (h) names it). The new
    test runs part 2's `series_checks` with the production computes on synthetic markets. Synthetic BTC from before
    `e0`, one M1 bar an hour, with a Binance outage shaped like the one that 3.5 Part 3 names: a zero-volume run shorter
    than PS's 20 bars that holds a day's first 4H bar. SNP-2020's F is its first 4H bar opening at or after 2020-01-01
    (W 267, W applied F). On `e0` and `e1` the closed bars at the start are fewer than F, so the span starts at the data
    start and holds the run: the series is not examinable, reason "data", and the run's dates are in the detail. On a
    window from 2021 the span starts after the run, and the series is examinable. "PS labels" keeps F = W = W applied =
    267, with the run before its spans. On synthetic gold (tick volume, no bar of volume 0) the same F gives "warm-up"
    on `e0`, `e2` and `e1`. With the old flag (`ready` alone, monkeypatched), F is 267 and `e0` and `e1` are examinable.
    A mutant that restores the old flag fails the test at its F assertion, so the test pins N07. Can move: nothing
    (tests only).

54. **The reading of N02.** `information = window != "cw"`, so `cw-a` and `cw-b` count as information too, as item 19
    reads it for PMAX, RMI, COMBO and VST; only `e1` rows get the note's prefix. No number, word or information mark
    moves in the claims driver, for three reasons: it marks a part information when its evidence window is not `cw` or
    the row's flag is set; it calls these extras on `cw` or on `e1` only; and the part still enters the claim's word
    (`in_word`) on both. The only visible change there is the prefix on `e1` notes. Can move: as items 47 and 48.

55. **The reading of N03.** A bad window still raises first. An evidence with no `symbols` attribute defaults to gold
    and BTC, so it behaves as before. The driver's one-market pass gives BTC alone, so its claim 58 rows are unchanged;
    the change only stops another market's pass from reading BTC's context. Can move: as item 49.

56. **The reading of N07 (PS), in place of the first fix's.** Every PS label series ("PS labels", SNP-A, SNP-AA, SNP-V1,
    SNP-2020 and SNP-NY) takes F's flag from `label_valid(out)`: port A's `ready` (L222, the gate's code 1) and
    `date_allowed` (L306, code 2), both in `KEEP`. Port A's `date_allowed` is True from bar 0 for every series that
    starts at the data start, which all but SNP-2020 do, so there the flag equals `ready` and F and the W applied are
    unchanged; SNP-2020 alone starts at the script's own date, 2020-01-01 (6.4). This replaces the PS sentences of OT-F8
    and OT-R8 (item 12). Unchanged: SNP-X's flag (True from bar 1), and SMB's constant F of 50 (SMB-CH 51) from OT-F8
    and OT-R8, the choice made between N07's two readings (item 61). The merge check leaves `valid` out (item 30), so no
    merge result moves. Checked in the code and the plan: the data module's span starts W applied bars before the
    window's start, or at the data start when fewer bars exist; its reason is "data" when a counted run lies inside the
    span and "warm-up" otherwise; `row_examinability` ranks "data" first; SMB's flags are bar >= 50 and bar >= 51. Can
    move: SNP-2020's F (item 57).

57. **N07's expected effect on `DATA.md` part 2** (expected, not measured: part 2 has not run). SNP-2020's W applied,
    its F, is more than the closed bars before `e0`, `e1` and gold's `e2`, so its four rows (4H, LS and LO, on gold and
    on BTC; sensitivity rows, never eligible) become not examinable there. On gold the reason is "(warm-up)". On BTC it
    is "(data)": the zero-volume span then starts at the data start and holds the Binance outage that 3.5 Part 3 names
    as holding a day's first 4H bar, and the data module ranks "data" first. `e0` and `e2` end before 2020, so the rows
    have no label there anyway; `e1` holds 2020, so their 2020 labels (6.4) are no longer examined. On those windows the
    four rows leave 7.7's base rate and 7.12's `e1` and `e2` pair counts (information; three pairs per symbol: each
    SNP-2020 row against Supertrend, and its LO row against its LS row). On every later window SNP-2020's zero-volume
    span starts F bars before the window instead of 267: about a year after the data start on the windows that start in
    2021 (`d`, `dv`, `cw`, `cw-a`), and about four years after it on those that start in 2024 (`v`, `cw-b`). 2.3 knows
    no counted run in that added stretch (a run it knows there is too short for PS 4H and holds no day's first bar, 3.5
    Part 3), so no examinability on `d`, `v`, `dv`, `cw`, `cw-a` or `cw-b` is expected to move. Only SNP-2020's four
    rows read its series, and none of them is any row's matched row. No eligible row, selectable set, 6.12 count or byte
    of `grid.csv` moves. `DATA.md` part 2, on the real bars through the lock, decides: it should show SNP-2020's F at
    the first 4H bar of 2020 on both symbols, BTC's `e0` and `e1` "not examinable (data)", gold's `e0`, `e2` and `e1`
    "(warm-up)", and no other series or window moved.

58. **What the pre-run fixes can move, and their blob ids.** The five changed rule-module blobs enter every row's
    run_code (7.5 item 3); no `run_parts` exist yet and study 4 is not frozen, so nothing reruns and no sealed window
    opened. Blob ids, 40e24d8 -> working tree: `backtesting/research/tradeiq3_rules_st.py` e2d8ffd84e4e -> d7c0fd52ee53,
    `_ps.py` e8428ec86288 -> f968f89e3ce0, `_smb.py` 4d8bc0ca9535 -> 28231a585a5c, `_vst.py` 301ae555ffdc ->
    95d3a2f6f314 and `_rmi.py` f72cf5c68fdf -> a83a9e9bedb5; `tests/test_tradeiq3_data.py` a1e16ae0c041 -> 3de1b678ece5,
    `test_tradeiq3_rules_combo.py` a7e5241d7df8 -> b9492062e7d1, `_ps.py` 7454fde2114a -> 971d731dd74f, `_smb.py`
    9c52018095c0 -> 8c47ec9fbf15, `_st.py` 4d9cb8e9f76a -> 895b49c42939 and `_vst.py` 9a5bcfd36e1e -> 4dc8616cccbb.
    `PREREG.md`, port A, port B, `bot_filters*.py`, the frozen code of studies 1-3 and the data module
    (`tradeiq3_data.py`, still 2a51aaee) are unchanged.

59. **The pre-run tests** (logs in the session's scratch folder, `study4/n_items/`, `study4/prerun/check/` and
    `study4/prerun/fix2/`). (a) The synthetic suite in one process, with no real-bar opt-in set and the final check's
    plugin that refuses any read of real bars: the ten rule test files, `test_tradeiq3_data.py`, `test_tradeiq3.py`,
    `test_tradeiq3_select.py` and the static scan gave 1,140 passed and 19 skipped (the opt-in real tests: 2 per rule
    module, 3 for PMAX), none failed; no real-bar read was refused, and the store's metadata was not listed. (b) `grid`,
    exit 0: all 86 count rows ok, the same 1,406 rows and 518 eligible per symbol, and `grid.csv` byte-identical to the
    final check's (the sha256 of item 44). (c) The real truncation checks of ST, PS, SMB and VST, in one hold of the
    lock (13:39-13:40 IST), each with only its own opt-in, `-k real_markets` and `--tb=line`: 2 passed each, pass or
    fail only (RMI's change is a docstring). (d) The claims driver's tests (`tests/test_tradeiq3_claims.py`, which reads
    these extras; unchanged): 43 passed, no real read. (e) The second fix: its test passes alone and fails with the old
    flag restored; the affected set (`test_tradeiq3_data.py`, `test_tradeiq3_rules_ps.py` and the static scan, which
    reads every test file) gave 290 passed and 2 skipped (PS's real opt-ins), with no real read; no real-bar test was
    rerun, since no rule or data code changed. During the first fix one of its own new assertions failed (a bound on the
    flips of the half-year synthetic span was set too high) and was lowered before the full run. (f) The check: `grid`
    again (exit 0, `grid.csv` byte-identical), the words check of item 46, and two synthetic sessions with the same
    plugin and no opt-in: the ST, PS, SMB, VST, COMBO and RMI rule tests with the claims driver's tests and the static
    scan, 722 passed and 12 skipped; the data, driver, select, shared, AT, PMAX and PPST tests with the report and exam
    tests, 520 passed, 7 skipped and 1 xfailed; no real-bar read was refused and the store's metadata was not listed.
    Can move: nothing.

**The decisions on the items left to the plan's owner (logged as readings).**

60. **N06, the five series that give no F of their own.** VST, VS-H, AT-C, AT-R and study 2's Heikin Ashi (XM2's) give
    no F flag, so `DATA.md` part 2 prints their F as "not given". They use the W of 3.5's table (117, 117, 18, 77 and 7
    bars), which encodes the specs' F. No flag is added, and neither group's proposal is taken (the first finite bar of
    each series' line or of the Heikin Ashi open; AT-R's RSI, and a vote-ready flag for VST and VS-H). Can move:
    nothing; the W applied is the table's, as before.

61. **N07, the two F flags in dispute.** SMB keeps the constant of 3.5's table, F = 50, the first confirmable swing
    (SMB-CH 51), not "both swing levels exist", which depends on the data (item 12). PS's label series use
    `ready & date_allowed` (items 51 and 56), so SNP-2020, a sensitivity row, gets its later F (item 57). Can move: the
    examinability of SNP-2020's four rows on `e0`, `e1` and gold's `e2`; nothing for SMB.

62. **N15 and N16, how real-bar tests run until both freezes.** Every real-bar test runs through the memory lock and
    only with `--tb=line`, never with `--tb=long`, `-l` or `--full-trace`, until both freezes (item 5's warning). This
    covers the ten port test files that call `load3` outside a pass-or-fail helper (N16) and the shim's equivalence test
    (N15); neither is changed (items 74 and 75). Can move: nothing.

63. **N17, the stale port A docstrings.** Port A's usage examples that name study 2's loader, and its status sentences,
    stay as written, because round 2 admitted port A's blobs at 2fc12a3, and a change would make round 2 rerun (3.6).
    This closes entry 6's open point "Stale port docstrings" for port A; port B's are item 76. Can move: nothing; they
    are text, not calls, and the static scan does not read them.

64. **N18, the shim's real-bar equivalence test (PREREG 4.1).** It runs before `run`, through the memory lock and with
    `--tb=line` (`TRADEIQ3_REAL_EQUIV=1`, `tests/test_tradeiq3_market.py -k real_bars`): it keeps only the bars of
    2021-2023 before computing anything, and reports pass or fail only. The final check left it out because it
    reproduces study 2's trades and scores on real bars, which that step could not compute; the plan schedules it (4.1;
    11, item 6; entry 4, items 21 and 23), and it tests the committed shim, not the reviewed code. Result: it ran at
    13:19 IST, after the review's commit and before the pre-run fixes, in the orchestrator's queue
    (`study4/s4q/data1.sh`, which takes the memory lock that `heavy.sh` uses), with `--tb=line`: 2 passed (gold and
    BTC), pass or fail only (`study4/s4q/data1/equivalence.log`). The shim and its test are unchanged since 2ac7fd8.

65. **N10 and N11, before the transfer check and the report.** N10: `tr`'s merge checks are printed into `DATA.md` (2.4
    and 3.5 Part 2 say that `DATA.md` prints the merge checks) or logged as living in `transfer_examinable.csv`, before
    the transfer check (9.2 step 12). N11: the report reads `data_status.csv`'s `required_waived` column and says which
    symbol's champions can at most "pass the windows that remain" (3.7), before the report. Can move: where `tr`'s merge
    checks are printed; `RESULTS.md`'s words where a required window is waived (none today).

**Every finding left unfixed, with its reason.** N01, N02, N03, N05, N07's PS half and N08 landed after the review
(items 46-52).

66. **N04 (superseded).** No `pairs(symbol)` in the VST and SMB modules (VS-H against VS-T; SMB-CH against SMB; SMB-X1
    against SMB|F0|X0|S2). The others group took route B with the skeptic (item 10): `tradeiq3_secondary.pairs_of` forms
    every 7.12 pair from `grid.csv` (its controls hold VS-H against VS-T, AT-R against AT, SMB-CH against SMB, RMI-R
    against RMI and SNP-X against SNP, and its plan rules SMB-X1 and SNP-M), and `tradeiq3_claims.claim67_pairs` forms
    claim 67's 32 pairs. So 7.12's pairs are the secondary driver's; ST, RMI, PS, PMAX, AT and COMBO also expose a
    `pairs()` helper. Can move: nothing.

67. **N06 and N07's SMB half (decided, items 60 and 61).** No F flag is added for the five series, and SMB's flag keeps
    the constant. The groups' exact changes stay in the record. Can move: nothing.

68. **N09 (not needed).** The optional run-level comparison of 6.7's assertion with part 2's `zero_series` table. It
    would act only if another group's file passed `zero_series`; on the expected data the required fix already reaches
    every counted run in 6.7's range (item 25), and the runs themselves are compared with `DATA.md` part 1's
    `data_zero_volume.csv` by VST's port test (`test_real_bars_zero_volume_runs_are_data_md_s`). Can move: nothing.

69. **N10 (open; item 65).** Transfer rows (`from_id` keys, the "transfer information" status, US30m's later quarter
    start) are not in the data module. `tradeiq3_secondary.transfer` moves `FINALISTS.md`'s roles with
    `C.transfer_variant` and `matched_variant`, keys `transfer_examinable.csv` by `from_id` and searches quarter starts
    with the data module's series checks on part 1's `tr` runs; it never calls part 2, `row_examinability` or
    `row_status`. Left to the secondary (transfer) workflow, before the transfer check. Can move: where `tr`'s merge
    checks are printed.

70. **N11 (open; item 65).** The report should read `required_waived`. Left to the report workflow:
    `tradeiq3_exam.exam_verdict` already gives that verdict, citing the data module's reading 15. Can move:
    `RESULTS.md`'s words where a required window is waived (none today).

71. **N12 (not changed).** The shared test's causal loop compares one prefix cut, at two thirds of the bars: it catches
    a one-bar peek in RMI's output, but passed a peek that fed RMI's compute the close shifted by one bar, because the
    discrete outputs did not change at the cut bar. Not changed: the registry's computes feed only 3.5's merge checks,
    not row decisions, whose causality 7.5 item 2's truncation tests check with many cuts. More cuts remain an option.
    Can move: nothing.

72. **N13 (not needed).** Bar indexes and counts in the guards' own messages: `tradeiq3_rules_common.py`'s "bar N: a buy
    and a sell event on one bar" and "the bars {n}", the AT and COMBO modules', and port A's in PMAX, ST and PPST. On
    the store's markets the driver now withholds all of them (item 40), and port A cannot be edited (round 2 admitted it
    by blob at 2fc12a3). Can move: nothing.

73. **N14 (information for the exam and the accounts).** `tradeiq3_exam` builds the driver's `_Work` without the new
    `real` field (default False), so its pool keeps row messages; `tradeiq3_accounts` calls `run_job` with no loader, so
    it now reads the store's spans once per run and withholds a load, identity or warm-up error, while its own
    `_compute` is not wrapped. Left so: 3.4 binds only until both freezes, and the exam and the accounts run after them;
    the new keyword arguments have defaults, and `store_span_changes` and `data_check` keep their signatures. Can move:
    nothing.

74. **N15 (not applied).** The shim's real-bar equivalence test loads from the data start
    (`load3(symbol, end="2024-01-01")`), catches only `FileNotFoundError`, and its handler is not `from None`. Not this
    review's file (the shim is committed), and harmless today, because the guarded block sees only the bars of
    2021-2023; it runs with `--tb=line` (item 62). The record gives the exact change (report an error by its type,
    `from None`, and fail a `load3` error after the block), for the test's next real run if it is wanted. Can move:
    nothing (tests only).

75. **N16 (latent).** Ten port test files (both ports' tests of ST, PPST, RMI, PMAX and AT) call `load3` outside a
    pass-or-fail helper and catch only `FileNotFoundError`, so another `load3` error would print the raising frame's
    arguments (the market's M1 arrays from the data start) under a long traceback. Latent: `load3` succeeds on every
    market, the opt-in keeps these tests out of default runs, and the change would need heavy reruns of ten
    reconciliations of record. So they run only with `--tb=line` (item 62); VST's pattern is the exact change if it is
    ever made. Can move: nothing (tests only).

76. **N17 (port B's docstrings).** Port A's stay as written (item 63). Port B's docstrings that name study 2's loader as
    the source of the drafts' measurements, and its sections "What the readings change on our bars", which keep the
    drafts' whole-span facts (entry 6; PREREG 11, item 9), were not tidied either: no group took them, and they are
    cosmetic. Nor was ST's port B's sentence that its ST-PINE has not been run on market data
    (`tests/tradeiq3_oracle_st.py`). Can move: nothing.

77. **N18 (done before `run`: passed, item 64).** Left out of the final check on purpose, since that step could compute
    no trade list or score on real data. Can move: nothing.

78. **N19 (this entry).** The review's groups left `DEVIATIONS.md`, the plan owner's record, unwritten; 9.2 step 8 asks
    for this entry before `run`, from the record's fixes, readings and open findings and its list of what the groups
    asked to be logged. Can move: as each item says.

79. **X06's remainder, claim 67's pairs.** `tests/test_tradeiq3_claims.py` asserts 32 pairs on gold and counts claim
    67's wins over them on synthetic trades. Not asserted there (the claims workflow's file): BTC's pairs, what a market
    off the grid gives (today 32 pairs, none of whose ids is a grid row, item 10; the driver calls it on gold and BTC
    only), every id a grid row, and no pair of SMB-X3. Item 10's synthetic check found 32 pairs on gold and on BTC,
    every id a grid row. Can move: nothing.

**What it changes.** Nothing in the plan: no rule, filter, window, threshold or row of section 6 changes, and 6.12's
counts hold (`grid.csv` is byte-identical after the final check and after the pre-run fixes). The changes are words (48
S0 rows, PPST's rows and the 12 ST-SAR rows), the information marking of claim rows outside `cw`, guards on sealed
windows, withheld error text, the data module's F, merge check, waiver and end checks, which `DATA.md` part 2 will
apply, SNP-2020's later F, and tests. None of it is a profit, a loss, a trade list or a score of a rule. Can move: as
each item says.

(Checked and corrected before run, 29 Nov 2026.)

## 8. The examinability of DATA.md part 2 differs from 6.12's expected counts (29 Nov 2026, about 15:30 IST)

`DATA.md` part 2 and `tradeiq3_data examinable` ran at 15:22-15:23 IST (through the memory lock). PREREG 6.12 says
"`DATA.md`'s counts can change these numbers. The rule decides, not this table; a change is logged before `grid`".
They changed:

| Symbol | Selectable (6.12) | Not examinable (6.12) |
|---|---|---|
| XAUUSDm | 466 (478) | 52 (40) |
| BTCUSDm | 466 (492) | 52 (26) |

- **Where the difference lies, by kind** (`data_status.csv`; no value of a sealed bar is given):
  - SMB: all 14 of its 1D rows on each symbol are not examinable (warm-up) on the required window (gold `e2`, BTC
    `e1`); 6.12 expected 2 (the E200 rows). SMB's 1D state keeps the last swing levels, and its merge check (3.5
    Part 2) does not merge before those windows, as `porting/smb.md` predicted ("a late 1D merge bar").
  - PS: all 14 of its 1D rows on BTC are not examinable (warm-up) on `e1`; 6.12 expected 2. Gold's 16 are as
    expected. PS's 1D label series carries the script's model state, and its merge check does not merge before
    BTC's `e1`.
  - RMI: 4 of its 1D rows on BTC are not examinable (warm-up) on `e1`; 6.12 expected 2.
  - Every other family equals 6.12, and so do the VST information and not-eligible counts and the 56 claim rows.
- **What it moves.** These rows are run, scored and reported like every row; they are not selectable (7.2), so they
  cannot be champions or finalists. No rule, filter, window, threshold or row changes: the rule of 3.5 decided from
  bar counts and merge checks only, before any rule result existed.
- **Timing.** The plan asks for this entry before `grid`. `grid` ran at 15:23:31 IST, eight seconds after the
  counts were written, in the same queue, and `run` began right after; this entry was written while `run` computed
  its first parts, before any result of a rule was read or used. `grid` only enumerates the rows and reads no data;
  the counts do not change what `run` computes.

## 9. The independent re-derivation (PREREG 7.5 item 1), before the freeze (29 Nov 2026, about 16:45 IST)

`REDERIVATION.md` records it. Seven agents that did not use the harness's execution code re-executed the seven
would-be champions' decisions with their own fill-and-exit code, on `d`, `v` and `dv` at x1.0, x1.5 and x2.0: all
3,576 trade lines, 4,221 score cells, 336 quarter lines and 4,305 week lines are identical to the run's text. Another
agent re-derived the selection from the result files with its own code: it agrees in every column of
`qualification.csv` and `champions.csv` and in every table of `CANDIDATES.md`. No difference was found. Two
observations, which move nothing, are logged here:

- **A float residue in rule 5 (entry 4, item 11).** `net_ex5` is net minus the sum of the five largest trade P/Ls. On
  a row with fewer than five trades this should be exactly 0, and entry 4 item 11 reads such a row as failing rule 5.
  On `BTCUSDm|1D|VST|VS-H|LO|F0|X0|S2` (4 trades on `dv`) the two sums are added in different orders and leave
  +4.3e-14, so its rule 5 reads True. The row fails rules 2, 3 and 4 and is VST information, so it never qualifies;
  the other 27 rows with fewer than five trades read False. No qualifier, rank or role changes.
- **Rule 3's quarters.** Rule 3 counts the positive quarters among `d`'s 12 calendar quarters, as 7.3 words it; select
  and the re-derivation both read it so. Counting only the quarters with a position open would let two gold PPST LO
  E200 rows (XT2, XT3) qualify, and the XT3 row would replace gold's PPST champion; the finalists would not change.
  This is a sensitivity of the reading, not a difference, and the plan's wording governs.
