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
