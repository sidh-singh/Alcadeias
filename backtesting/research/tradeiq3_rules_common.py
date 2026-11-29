"""
Study 4's shared rule machinery (TradeIQ video 3, the Supertrend family): the video's protocol for every script
(``signal_exec``), the row ids, families and statuses, the builders of the rows every script shares, what the shim
reads for R14 and the event counts, the series registry of the warm-up rule, the truncation test, and every token in
words. The eight rule modules ``tradeiq3_rules_<key>.py`` (st, ppst, rmi, ps, pmax, smb, vst, at) and
``tradeiq3_rules_combo.py`` are written on it.

    from backtesting.research import tradeiq3_market as S, tradeiq3_rules_common as C, tradeiq3_ind_st as ST
    ctx = S.Context3(S.load3("XAUUSDm"))      # the shim's guarded market (a study 2 TMarket2 and Context too)
    vs = C.shared_rows("XAUUSDm", "st")       # 38 base + 8 C1 + 16 exits + 2 SA = 64 of ST's 76 rows (6.1)
    v = vs[0]                                 # XAUUSDm|1H|ST|ST|LS|F0|X0|S2, a tradeiq2_market.Variant
    b = ctx.bars(v.tf)
    out = ST.st(b.o, b.h, b.l, b.c)
    ex = C.exec_of(ctx, v, out["buy"], out["sell"])          # a C.SignalExec, which is a tradeiq2_market.Exec
    res = S.run_variant3(ctx, v, ex, inputs=C.score_inputs(ex))   # the shim scores it (4.1, 4.6)
    C.reads_of(v)                             # (Read('ATR(14)', '1H', ''), Read('ST (10, 3)', '1H', '')): for 3.5
    C.series_values(ctx, C.reads_of(v)[1])    # what 3.5's merge check compares: {'buy', 'sell', 'direction'}
    C.describe_row(v, "Supertrend (10, 3)'s flips")          # the row in words (FINALISTS.md)
    C.assert_causal(synthetic_mk, lambda c: build(v, c))     # 7.5 item 2, a module's build on a synthetic market
    tv = C.transfer_variant(v, "XAGUSDm")     # 7.10, after both freezes: the frozen row unchanged on a transfer market

The plan is ``backtest_results/tradeiq_supertrend/PREREG.md`` (study 4): sections 3.4 and 11 item 9 (what may be
printed about bars outside ``dv``), 3.5 (the warm-up rule's series), 4.1 (execution), 4.2 (the video's protocol, steps
1-7), 4.4 (R and R14), 4.5 (the exit and stop tokens), 5.3 (the filters), 5.4 (CF), 5.5 (how a filter applies), 6
("What every script's section shares": the base set, the exit variants, the video's rows, the SA rows, the ids,
eligibility), 6.4 (PS's preset by chart seconds and its tick), 6.10-6.12 (the COMBO grammar and the counts), 7.1
(families), 7.2 (statuses), 7.5 item 2 (the rule modules' truncation test), 7.6 (the matched Supertrend row) and 7.10
(the transfer check). The owner's decisions apply (1.4): Hull Suite is not tested (6.9: no family, token, row, series
or count of it here; HF200, our filter on ``tradeiq_ind.hma``, stays), and the driver's modules are the eight keys of
1.1 (st, ppst, rmi, ps, pmax, smb, vst, at) and combo. Every row is executed by study 2's engine ``tradeiq2_market``
(imported, never edited; its public types only: ``Variant``, ``entries``, ``Leg``, ``event_exec``, ``Exec``,
``Context``, ``TMarket2``) through the shim's guarded entry points (``tradeiq3_market``, 4.1: ``run_exec3`` takes the
shim's ``TMarket3``). This module loads nothing and scores nothing: it builds Execs, ids and tables. The filters are
``tradeiq3_filters`` (5.3-5.5), study 2's Heikin Ashi overlay ``tradeiq2_rules_ha.overlay_arrays`` (XM2). Nothing is
tuned: every number is the plan's, with its section.

The API at a glance
-------------------
Rows (6, 7.1, 7.2, 7.6, 7.10):
    make_id(symbol, tf, family, rule, side, filt, exit, stop) -> 'symbol|tf|FAMILY|rule|side|filter|exit|stop'
    parse_id(vid) -> RowId(symbol, tf, family, rule, side, filter, exit, stop)
    variant(symbol, tf, module, rule, side, filt, exit, stop, *, signal=, status=, series=, volume=, note=, **params)
        -> tradeiq2_market.Variant: id, symbol, tf, script (the signal script's family token), family (7.1),
           eligible (status == 'eligible'), info (the status), params {module, signal, rule, side, filter, exit,
           stop, status, series, volume, note, ...}
    transfer_variant(v, symbol) -> the frozen row v on a transfer market: status 'transfer information', params
        {..., from_id: v.id} (7.10)
    family_of(module, filt, exit), default_status(symbol, signal, filt, exit), tokens(v) -> RowId,
    matched_id(v) -> 7.6's matched Supertrend row's id, matched_variant(v) -> that row as a Variant
    base_set, c1_extras, exit_variants, sa_rows, claim_rows, shared_rows(symbol, module), video_ids(symbol, module)
    expected_rows(module, symbol), plan_counts(variants), check_counts(module, symbol, variants)    (6.1-6.12)
The protocol (4.1, 4.2, 4.5, 5.5):
    signal_exec(ctx, tf, buy, sell, *, side, filt, exit, stop, lines=, at_line=, exit_long=, exit_short=, m2=,
                plan=, sa_atr=, gate=, allow=, tag=, label=) -> SignalExec
    exec_of(ctx, variant, buy, sell, **inputs)    the same with the row's tokens and its id as the label
    Plan(stop=, target=, legs=, tighten_long=, tighten_short=, tighten_be=)    XP / SP, per signal bar
    xax_exits(close, at), xcol_exits(state), xpx_exits(src, pmax), xat_levels(close, at), m2_overlay(ctx, tf)
    filter_masks(ctx, tf, filt), atr14_of(ctx, tf), warm_row(ctx, variant)
What the shim reads (4.4, 4.5, 4.6):
    score_inputs(ex, holes=) -> tradeiq3_market.ScoreInputs(events=, wrong_side=, holes=)   for run_variant3 / scores3
    SignalExec.atr14 / .buy / .sell / .event_bars / .wrong_side_long / .wrong_side_short / .dropped / .tokens
    r14(run, ex), events_in(ex, bars, start, end), wrong_side_bars(run, ex, bars), wrong_side_mask(ex)
The series registry (3.5):
    SeriesSpec(key, tfs, w, merge, exact, compute, volume, zero_run, day_first, row, how, compute_ctx)
        compute(o, h, l, c, v, t, *, tc, tf, symbol, tick) -> {name: array per bar}   (one timeframe's bars)
        compute_ctx(ctx, tf) -> {name: array per bar of ctx.bars(tf)}                  (several timeframes: FS)
    register(spec), get(key), all_series(), derive(base_key, key, compute=, **changes),
    attach(key, compute=, *, compute_ctx=), unregister(key), Read(key, tf, volume), reads_of(variant),
    filter_reads(filt, tf), warmup(read), series_values(ctx, read, start=0)
The truncation test (7.5 item 2):
    truncation_check(mk, build, tf=, at=, samples=, seed=, context=, warmup=, skip=, values=) -> [Mismatch]
    assert_causal(mk, build, **same), cut_market(mk, end, start=), decisions(ex, upto), fs_calendar_bars(ctx, tf)
Words (FINALISTS.md):
    SIDE_WORDS, EXIT_WORDS, S0_EXIT_WORDS, STOP_WORDS, FILTER_WORDS, STATUS_WORDS, words(kind, token),
    exit_words(exit, stop), describe_row(v, signal)

How a rule module is written on it (study 2's contract: variants, build, describe, warm; ST as the example)
----------------------------------------------------------------------------------------------------------
    def variants(symbol):                        # 6.1's 76 rows: the shared 64 (or V and K on a claim market) + extras
        out = C.shared_rows(symbol, "st")
        if symbol in C.SYMBOLS:
            out += [C.variant(symbol, tf, "st", "ST-SAR", s, "F0", "X0", "S0") for tf in C.TFS for s in C.SIDES]
            out += [C.variant(symbol, tf, "st", "ST-PINE", s) for tf in C.TFS for s in C.SIDES]
        return out                               # its test: C.check_counts("st", symbol, variants(symbol))
    def build(v, ctx):                           # o = the port's output on ctx.bars(v.tf), cached in the context
        p, kw = v.params, {}
        if p["exit"] == "XTL": kw["lines"] = (o["up"], o["dn"])
        if p["stop"] == "SA": kw["sa_atr"] = o["atr"]
        return C.exec_of(ctx, v, o["buy"], o["sell"], **kw)          # a SignalExec labelled with the row id
    def describe(v): return C.describe_row(v, "Supertrend (10, 3)'s flips (...)")
    def warm(ctx, vs): C.warm_row(ctx, v) and the module's own series, for each v
    C.attach("ST-PINE", lambda o, h, l, c, v, t, **_: {...})   # at import: the discrete values its rule reads (3.5)
PS attaches its labels with the keywords it needs, so that one compute serves every symbol and timeframe (6.4: the
preset by chart seconds, the plan's rounding by the tick, the VWAP day by the open times):
    C.attach("PS labels", lambda o, h, l, c, v, t, *, tc, tf, tick, **_:
             labels_of(PS.ps(o, h, l, c, v, t=t, tc=tc, tf_seconds=tf, mintick=tick)))
and its build reads the tick as ``ctx.mk.tick`` (the claim and transfer markets have their own, 6.4, 6.11, 7.10).
A COMBO row: ``C.variant(symbol, "4H", "combo", "PMAX", side, "AG-PPST", signal="pmax")``; its Exec is its signal
script's events through ``exec_of`` (XAT: ``at_line=``). The driver scores a row with ``tradeiq3_market.run_variant3(
ctx, v, ex, inputs=C.score_inputs(ex))`` and checks 3.5 with ``C.reads_of(v)`` and ``C.reads_of(C.matched_variant(
v))``. After both freezes the transfer check (7.10) builds ``tv = C.transfer_variant(v, symbol)`` and its matched row
``C.matched_variant(tv)``, and runs them with ``module.build(tv, S.Context3(S.load3(symbol)))``.

What a row does: the video's protocol (4.1, 4.2, 5.5)
-----------------------------------------------------
``signal_exec`` turns a script's events into a ``tradeiq2_market`` EVENTS Exec of market entries, one position at a
time (``SignalExec``, a subclass of ``tradeiq2_market.Exec``, so the shim's ``run_exec3`` and study 2's engine take it
as it is). ``buy`` / ``sell`` are the script's events per bar of ``ctx.bars(tf)``, known at the bar's close.
1. Signals. A bar with both a buy and a sell event is refused (ValueError): the plan's scripts never give one
   (reading 1).
2. Entries. A long candidate at every buy event and, on LS rows, a short one at every sell event, decided at the
   event bar's close and filled by the harness at the open of the first M1 bar at or after it (a buy at the ask, a
   sell at the bid; 4.1). A candidate exists only where the row's filter allows its side at that close: the filter's
   (allow_long, allow_short) from ``tradeiq3_filters.allow`` (F0 allows both, no lookup), indexed at the decision bar,
   which is ``tradeiq2_filters.gate_entries`` (5.5). An optional ``gate`` pair is AND-ed the same way (claim 56's
   random skips: a skip gates the entry only). ``allow`` replaces the filter's masks (tests).
3. Stop S2 = 2 x ATR(14) of the signal timeframe at the decision bar (``ctx.atr(tf, 14)``: Pine ``ta.atr``, Wilder
   seeded with an SMA, 5.2), given to the harness as ``stop_dist``, a distance from the actual fill (1R; reading 1 of
   the plan). Every candidate whose ATR(14) does not exist or is not above 0 is dropped HERE, before the harness, for
   every stop token (4.2 step 3: "The same holds for an S0 row's risk and for every row's R14"): it is not in the
   Exec's entries, so it opens nothing and cannot make a later event busy (the harness reads a NaN ``stop_dist`` as
   "no stop" and raises on 0). SA drops a candidate without a positive script ATR, SP one without a finite plan stop,
   XP one without its finite plan targets. The dropped bars are kept, by reason, in ``SignalExec.dropped``.
4. No target (X0).
5. The opposite event exits: ``exit_long`` = every sell event, ``exit_short`` = every buy event, NOT filtered (reading
   3). The harness acts on them from the bar after the entry's decision bar and fills them at the next M1 open; a new
   position may fill at that same open, so an allowed opposite candidate reverses the position there, and a refused
   one leaves the row flat.
6. Same-side events while a position is open are skipped by the harness ("busy", reading 2). After a stop or a
   target the row is flat until the next event of either side.
7. LO rows: no short candidate; a sell event only exits (``exit_short`` is None).
Window edges (4.1): the shim's window is one continuous run from flat; the candidates are those decided at bars that
close after its start and fill before its end; a trend running at the start is not entered; what is open at the end
closes at the last M1 close. ``tag`` is the event's ordinal among all events of both sides from bar 0 (``tag=``
replaces it per bar), so every trade names its event.

The exit and stop tokens (4.5)
-----------------------------
* X0: the protocol above. XT2 / XT3: X0 plus ``target_r`` 2 / 3 (a limit at 2 x / 3 x the initial risk from the fill;
  the stop wins an M1 bar that touches both). XBE: X0 plus ``be_r`` 1 (the stop moves to the fill once the bid high of
  a long, the ask low of a short, has gone 1R in favour inside an M1 bar after its stop and target checks, from the
  next M1 bar).
* XTL (ST, PPST, PMAX, AT; ``lines=(long_level, short_level)`` per bar: ST ``up`` / ``dn``, PPST ``tup`` / ``tdown``,
  PMAX ``long_stop`` / ``short_stop``, AT ``at`` for both): ``tighten_long`` / ``tighten_short``. The harness takes a
  position's tightening rows from bar e + 1 (e the decision bar; ``_rows_after``), so the decision bar's own line is
  never used and until the open after bar e + 1 only S2 protects the trade; the level at the close of bar b applies at
  the next M1 open if it lies below the bid (long) / above the ask (short) and is tighter than the stop, else that
  open is a market exit (a signal exit, no extra spread; the harness's ``tighten_exits`` counts them).
* XAT (COMBO: SMB's and PS's entries; ``at_line``): XTL's timing on the AlphaTrend line, except that a level at or on
  the wrong side of its own bar's close (AT >= close for a long, AT <= close for a short) is not used: it becomes NaN
  (``xat_levels``). Those bars are flagged in ``wrong_side_long`` / ``wrong_side_short`` and counted per run by
  ``wrong_side_bars``. A used level crossed at the next open is still a market exit.
* XAX (AT-X; ``at_line``, or its flags from ``xax_exits`` as ``exit_long`` / ``exit_short``): X0 plus the exit masks
  close < AT (a long) / close > AT (a short), strict, from bar e + 1. XCOL (VST; ``exit_long`` / ``exit_short`` from
  ``xcol_exits(state)``): the AI state is not the trade's side. XPX (PMAX; ``exit_long`` / ``exit_short`` from
  ``xpx_exits(hl2, pmax)`` or the port's ``sell_price`` / ``buy_price``): hl2 crosses PMax against the trade. These
  masks are OR-ed with the opposite events.
* XM2 (COMBO, C7): study 2's Heikin Ashi M2 overlay on the row's own bars (``m2_overlay``: ``tradeiq2_rules_ha.
  overlay_arrays(ctx, tf, "M2")``): at an INDECISION candle right after 2 or more STRONG candles of a streak of the
  position's colour, ``tighten_long`` = that bar's low (a short: its high) with ``tighten_be``, so the stop moves to
  the tighter of break-even (the fill) and that level, through the tightening rule (reading 7).
* XP / SP (SNP-M, SMB-X1, SMB-X3; ``plan``, a ``Plan`` of per-bar arrays the rule module computes): SP's
  ``stop_level`` = ``plan.stop`` at the decision bar (absolute; the harness turns it into |fill - L| and drops an entry
  whose fill is at or beyond it); XP's ``target_level`` = ``plan.target`` there (SNP-M: TP3, SMB-X1: TP), or one leg
  per ``plan.legs`` entry (SMB-X3: three thirds with targets TP2, TP1, TP), and the step stops ``plan.tighten_long`` /
  ``tighten_short`` / ``tighten_be`` (SNP-M, 6.4: the most recent label's plan, break-even at the bar after TP1 is
  first touched, TP1 after TP2). Exit also at the opposite event. XP requires SP and SP requires XP.
* S2: above. SA (``sa_atr``): ``stop_dist`` = 2 x the script's own ATR at the decision bar. S0: no stop; ``risk`` = 2 x
  ATR(14) at the decision bar, so R exists (4.4). SP: the plan's stop.

R, R14 and what the shim reads (4.4, 4.5, 4.6)
---------------------------------------------
R is the harness's ``r_stats``: P/L after costs / (k x the initial risk): the stop distance (S2, SA), |fill - plan
stop| (SP), ``risk`` = 2 x ATR(14) (S0). R14 = P/L / (k x 2 x ATR(14) of the signal timeframe at the decision bar),
for every row; for S2 and S0 rows R14 is R. The shim computes it itself (``tradeiq3_market.run_exec3`` gives every
trade ``risk14`` and ``r14`` from the harness's ``trades['bar']``, the decision bar of a market entry, and
``atr14_of(mk, tf)``, the same ``tradeiq2_market.atr14`` as ``ctx.atr``); a SignalExec guarantees ATR(14) > 0 at
every entry's decision bar (step 3), so every trade's R14 is finite. ``r14(run, ex)`` recomputes it from
``ex.atr14`` as a check. The shim's other inputs are ``score_inputs(ex)``: ``events`` = ``ex.buy | ex.sell`` per bar
(the script's events before filter and side), counted at the bars decided inside the window (``events_in``, 4.1's
candidates: closing after its start, filling before its end) for ``events_per_year``; and, on XAT rows,
``wrong_side`` = ``wrong_side_mask(ex)``. XAT's ``wrong_side_bars(run, ex, bars)`` counts, over the run's trades, the
bars from e + 1 whose level was not used because it lay on the wrong side and would otherwise have executed while
the position was open (its M1 open before the exit's, or at it when the exit is inside that M1 bar: the harness's own
rule for ``tighten_rows``). The shim takes one mask for all trades and counts by the same rule, so
``wrong_side_mask`` gives each bar the flag of the side a position open there has (the side of the latest event
before it) and False on an opposite event's own bar; the shim's count then equals ``wrong_side_bars`` on every trade
of an LS or LO row. ``tighten_exits`` is the harness's count.

Rows: ids, families, statuses and the shared builders (6, 7.1, 7.2, 7.6, 7.10)
-------------------------------------------------------------------------------
* Ids: ``symbol|tf|FAMILY|rule|side|filter|exit|stop`` (6), e.g. ``XAUUSDm|4H|ST|ST|LS|E200|X0|S2`` (K1), a COMBO row
  with its signal script's main rule token, ``XAUUSDm|4H|COMBO|PMAX|LS|AG-PPST|X0|S2``. The tokens are 1.1's symbols
  and module keys, 5.3's filters, 4.5's exits and stops, 7.1's families and the rule names of 6.1-6.8 (``RULES``).
* Family (7.1): the script's, unless the row reads a second script's indicator as a filter or an exit (AG-PPST,
  AG-PMAX, AG-ST, HF200; XAT) or one of study 2's tools (C7: FS, FR, XM2); those are COMBO and are built by the
  module ``combo`` with ``signal=`` the script whose signal they trade. STH stays the script's (6.10, C2).
  ``Variant.script`` is the signal script's family token (7.4: "a COMBO row counts as the script whose signal it
  trades").
* Status (7.2; "selectable" is decided later, from examinability): ``eligible``; ``sensitivity`` (the rows the plan's
  tables mark so); ``not eligible`` (VS-P, the C7 rows); ``VST information`` (every row trading VST's signal that would
  be eligible but for the licence, the two VST HF200 COMBO rows included); ``claim-market information`` (6.11, every
  row on EURUSDm, GBPUSDm, USDJPYm, USTECm); ``transfer information`` (7.10: a frozen champion of gold or BTC, the VST
  information champion included, or its matched Supertrend row, run unchanged on XAGUSDm, AUDUSDm, NZDUSDm, USDCADm,
  USDCHFm or US30m after both freezes; made only by ``transfer_variant``). ``default_status`` gives claim-market rows
  their status, transfer rows theirs, C7 rows "not eligible", VST-signal rows "VST information", the rest
  "eligible"; a module passes ``status='sensitivity'`` or ``'not eligible'`` for the rows its table marks so.
  ``Variant.eligible`` is True for "eligible" only.
* Token checks (4.5): XTL on ST, PPST, PMAX, AT; XAX on AT; XCOL on VST; XPX on PMAX; XAT on SMB and PS (COMBO); XP on
  PS and SMB; SA where the script has an ATR (ST, PPST, PS, PMAX, VST, AT); XP with SP only; XT2, XT3 and XBE need a
  stop (S2, SA or SP); the filter must exist on the timeframe (5.3).
* The builders return the rows 6 gives every script (each module adds only its extras): ``base_set`` (the main rule x
  X0 x S2 x {LS, LO} x CF on 1H, 4H, 1D: 38 rows, 5.4), ``c1_extras`` (ST, PPST, PMAX: E200-4H, E200-1D, F2-1D on 1H
  and E200-1D on 4H, both sides: 8), ``exit_variants`` (4H x {XT2, XT3, XBE, and XTL where the script has a line} x
  {F0, K} x {LS, LO}: 12 or 16), ``sa_rows`` (4H, F0, X0, SA, LS and LO, sensitivity), ``claim_rows`` (6.11: V and K
  on a claim market), ``shared_rows`` (all that apply to the symbol and module). ``video_ids`` names the video's rows:
  V = s|4H|LS|F0|X0|S2, K = his filter row (PMAX's K7 is LO with D50), and on gold and BTC only V1H = s|1H|LS|F0|X0|S2
  and VLO = s|4H|LO|F0|X0|S2; on a claim market only V and K, for ST and the six (6.11: AT has no row there and
  raises). Every id it names is a row of the grid. ``matched_id`` is 7.6's matched Supertrend row
  ST|tf|side|F0|X0|S2 and ``matched_variant`` that row as a Variant (on a transfer market, its champion's matched row
  transferred too). ``expected_rows`` holds 6.1-6.10's counts per module, symbol and status (no Hull rows, 6.9: 672
  gold and 678 BTC rows, 6.12), ``check_counts`` the grid's check.

The series registry (3.5)
------------------------
A ``SeriesSpec`` per series of the warm-up table: its key, the timeframes it is read on, W per timeframe (the
table's second column; None for FS, whose W is its first valid bar F, which ``DATA.md`` prints), the merge flag, the
exact levels compared bit for bit, the computation that gives what the merge check compares, and Part 3's zero-volume
fields (``volume``, ``zero_run`` = the shortest volume window, ``day_first`` = the timeframes on which a run holding a
day's first bar counts). The computation is one of two:
* ``compute(o, h, l, c, v, t, *, tc, tf, symbol, tick)`` for a series of one timeframe's bars: the bars' bid OHLC, the
  volume the read's source gives (None for a series that reads none), the open times, and as keywords the close times
  ``tc``, the chart timeframe ``tf`` ('1H', '4H' or '1D'), the market's ``symbol`` and its ``tick`` (``ctx.mk.tick``,
  10^-digits of its contract, 6.4). It returns {name: one array per bar}: the discrete values a rule reads (events,
  states, allow flags, exit flags; SNP-M's TP1 and TP2 triggers) plus the exact levels. A compute that needs none of
  the keywords takes ``**_``; PS's needs them all (6.4: "the Auto preset by chart seconds"; the tick "sets the plan's
  rounding, the 2-tick minimum risk and the step-stop threshold, so it changes the labels"), and so do SNP-X (the
  preset's EMA lengths per timeframe) and the series derived from "PS labels". One compute per key serves every
  symbol and timeframe.
* ``compute_ctx(ctx, tf)`` for a series that reads several timeframes at once: FS, study 2's dashboard, whose label on
  a 4H chart reads the 4H, 1D and 1W rows (``tradeiq2_filters.MSD_ROWS``). Its outputs are the allow flags ``long`` /
  ``short`` and ``ready``, the bars at whose close every row of the label has a value (reading 19); F is the first.
The keys are the table's first-column names, as ``tradeiq3_filters.series_of`` gives them for the filters
("EMA(200)", "ST (10, 3)", "EMA(50) of 1D", ...); short keys stand for the script rows ("PS labels" for both PS rows,
"SNP-X", "VST", "VS-H", "ST-PINE", "RMI-R", "AT-C"), each with its table row in ``row``. Every row of the table is
registered here. ``compute`` is given here for ATR(14), ST (10, 3), PPST, PMAX, AT, every filter series of one
timeframe and study 2's ribbon and Heikin Ashi, ``compute_ctx`` for FS; the rule modules attach theirs (``attach``)
and register the series their other rules read (``derive``: SNP-A's labels are "PS labels"' row with another key).
``series_values(ctx, read)`` is run A of the merge check (3.5 Part 2: from the data start) and
``series_values(ctx, read, start=k)`` its run B for a series of one timeframe: the same bars from bar k on, as a later
data start gives them (study 2's ``convergence`` slices the same way), aligned to ``bars[k:]``. A ``compute_ctx``
series has its run B on a late-start market: ``series_values(S.Context3(cut_market(mk, mk.end_s, start=<the open of
run B's first bar>)), read)``, aligned by the bars' open times. ``reads_of(variant)`` is ATR(14) on the row's
timeframe, the row's own ``params['series']``, the filter's ``tradeiq3_filters.series_of`` and the exit's series
(XAT: "AT", XM2: "study 2's Heikin Ashi"), each a ``Read(key, tf, volume)``; ``volume`` is "" for a series that reads
none, else the row's source ("auto": gold tick, BTC Binance, 2.3; "tick": the TICK rows).

The truncation test (7.5, item 2)
---------------------------------
``truncation_check(mk, build, ...)`` builds the Exec on the whole market and on the market cut after bar t (its M1
bars before bar t's close: ``cut_market``), at sampled bars t (``samples`` of the full Exec's event, entry and exit
bars, ``samples`` of its tightening bars, ``samples`` at random; seeded), and compares every decision of a bar at or
before t (``decisions``): the entries (bar, side, stop, targets, risk, tag, an own exit at or before t), the legs'
per-entry targets, the exit masks, the tightening arrays, and a SignalExec's ATR(14), events, wrong-side flags and
dropped candidates. A rule that reads a bar after t decides differently at t on the cut market: the planted one-bar
peek of the tests is caught. ``build(ctx)`` returns an Exec (or a mapping of per-bar arrays); ``context(mk)`` makes
the context (default: the shim's ``Context3`` for a ``TMarket3``, whose cut keeps BTC's klines, study 2's ``Context``
otherwise; a rule module may pass one that injects what it needs). ``skip`` leaves bars out as cut points: an FS row
on a market with weekends passes ``skip=fs_calendar_bars(ctx, tf)`` (reading 17). On the real markets (7.5 item 2:
"at sampled bars of the real ones") the check runs through the agents' memory lock (``heavy.sh``, 3.6) with
``values=False``: a mismatch then keeps only its field, with no bar and no value, and ``assert_causal`` says only that
the check failed, since a test that reads bars outside ``dv`` prints only whether it passed (3.4; 11 item 9).

What is known when (no look-ahead)
----------------------------------
Every array of bar b that ``signal_exec`` hands the harness is final at b's close: the events and lines the module
gives, ATR(14) of bars 0 .. b, the filter's masks (higher timeframes: the last bar closed at b's close; FS: reading
17), XAT's level and its comparison with b's close, the exit flags, the M2 overlay (Heikin Ashi of bars 0 .. b) and
the plan's levels. The harness applies exits and tightenings from bar e + 1 and fills every decision at the next M1
open. So the Exec of a rule is causal when its events and lines are; ``truncation_check`` tests that on synthetic
markets.

Readings where the plan is silent (proposed for DEVIATIONS.md, before any result)
-----------------------------------------------------------------------------------
1. A bar with both a buy and a sell event is refused (none exists by construction: ST, PPST, PMAX and RMI alternate,
   SMB under "Candle Close" cannot break both levels, AT's raw crosses and VST's flips are exclusive, PS prints one
   label a bar).
2. The ATR(14) rule drops a candidate on every row whatever its stop (4.2 step 3 extends it to S0's risk and every
   row's R14); SA's candidate also needs a positive script ATR, SP's a finite plan stop, XP's finite plan targets.
   The filter is read first: ``dropped`` counts filter-allowed candidates only. A dropped candidate opens nothing and
   makes nothing busy.
3. XAT's wrong-side level is at or beyond its own bar's close (>= for a long, <= for a short); a NaN level is not
   used and not counted. ``wrong_side_bars`` counts per trade the bars e + 1 .. whose level would have executed while
   the position was open (the harness's ``tighten_rows`` rule: a level due at the exit's own M1 open is not counted
   when the exit is at that open). The shim's ``wrong_side_bars`` counts by the same rule, and with
   ``wrong_side_mask`` the two agree on every trade.
4. XAX, XCOL and XPX are exit masks OR-ed with the opposite events, acted on from bar e + 1; XAX and XPX strict, a NaN
   line gives no exit; XCOL exits a long on a state of 0 or -1, a short on 0 or +1. XAX takes the line or its flags,
   not both.
5. XTL's levels are the lines as given at every bar (a NaN level adds no row); the harness ignores a looser one and
   makes a crossed one a market exit.
6. The events of a window are those at its candidate bars (closing after its start, filling before its end; the
   shim's reading, which ``events_in`` follows).
7. XM2 is study 2's M2 exactly (its reading 1: a position reacts to INDECISION after STRONG candles of its own
   colour; HA on the row's bars from the data start with ``keep=None``).
8. ``tag`` is the event's ordinal from bar 0; XP's legs carry their targets per entry after every drop.
9. The C7 rows are "not eligible" whatever their signal (VST's FS / FR / XM2 rows included); VST's other rows are "VST
   information" unless a module marks them "sensitivity" (SA, XCOL, TICK) or "not eligible" (VS-P). Claim-market rows
   are "claim-market information", transfer rows "transfer information" (reading 18). ``Variant.script`` is the
   signal script's family token; "selectable" is left to the driver (examinability).
10. The family follows 7.1 by tokens: the AG, HF200, FS, FR, XAT and XM2 rows are COMBO and only the module ``combo``
    builds them (with ``signal=``); STH stays the script's (6.10 C2).
11. The registry's keys are the 3.5 table's first-column names (``tradeiq3_filters.series_of``'s), with short keys for
    the script rows: "PS labels" (both PS rows, W 165 on 1H and 267 on 4H and 1D), "SNP-X" (49; 79), "VST" ("VST and
    every VS row"), and "ST-PINE", "RMI-R", "VS-H", "AT-C" and "AT-R", each the W of the row that names it. A rule
    whose labels are another computation without a row of its own (SNP-A, SNP-AA, SNP-V1, SNP-2020, SNP-NY,
    PP-TIE-L/R/B, AT-ALT) reads a series derived from its script's row (``derive``), with that row's W. FS's W is F.
12. A Read carries its volume source: "" for a series that reads none, else the row's ``params['volume']``: "auto"
    (2.3: gold tick, BTC Binance) or "tick" (the TICK rows, which keep their script's series key).
13. The token checks of 4.5 and 5.3 (the module docstring's list): XP with SP and only with it; XT2 / XT3 / XBE not
    with S0; E200-4H / F2-4H only on 1H, E200-1D / F2-1D / STH only on 1H and 4H.
14. The ST, PPST and PMAX computes give buy, sell and the direction where the script's line exists (else 0), as
    ``tradeiq3_filters.direction``; PMAX adds XPX's crosses, AT its labels, its exact line and XAX's flags; the filter
    series give their allow flags.
15. The truncation test cuts at bar t's close (the M1 bars before it; BTC's klines of the hours that end by then) and
    compares every decision at bars <= t (an own exit bar later than t reads -1), at t drawn with
    ``default_rng(20261128)`` from three pools (events, entries and exits; tightening bars; all bars), so that a dense
    trailing line cannot crowd the entries out of the sample.
16. ``filter_masks`` calls ``tradeiq3_filters.allow`` directly (the function ``Context3.allow`` calls), so a plain
    study 2 Context also gets study 4's filters; F0 needs no lookup.
17. FS reads study 2's weekly row, which closes with the week's last 1D bar (gold: Saturday 00:00 UTC; study 2's
    DEVIATIONS 1 and MSD-P1). The bar that closes then reads that week as closed, while a market cut at that close (or
    a live run on the data so far) builds it as forming until its ISO end, Monday 00:00 (``TMarket2._weeks``). So at
    gold's week-closing bars (and, in a week whose Friday is short or missing, at every bar from the last full day's
    close to the weekend) FS can differ from what the data to that close give: the trading schedule is taken as known,
    as study 2's harness reading 15 takes gold's published schedule. ``fs_calendar_bars`` gives exactly those bars
    (none on BTC, whose weeks close at their ISO end); a cut at any other bar reads the same week. FS rows are C7
    information, never selected; their causality test leaves these bars out (``skip``).
18. ``transfer_variant`` moves a frozen row of gold or BTC (eligible or VST information) to a transfer market
    unchanged: the same tokens, family, script and params, the id on the transfer symbol, status "transfer
    information", ``params['from_id']`` the frozen row's id (gold's and BTC's champions can share every token). A row
    that reads volume keeps its source "auto", which is the market's tick volume there (2.3).
19. FS's F (3.5): a row of the dashboard has a value at a chart bar's close when its last bar closed by then (the
    chart row: the bar itself; ``htf_at``'s rule, as the dashboard merges its rows) has its structure ready: both
    sides have two pivots (``high_type`` and ``low_type`` non-zero, so both swings exist too), study 2's own measure
    of "structure ready" (``tests/test_tradeiq2_ind_msd.py``'s warm-up probe) behind MSD-P4's "weekly structure first
    ready". FS is ready when every row of its label is (1H: 1H, 4H, 1D, 1W; 4H: 4H, 1D, 1W; 1D: 1D, 1W); ``ready`` is
    monotone and F is its first True bar.
20. The merge check's run B of a series of one timeframe is that series computed on the bars from run B's first bar
    (``series_values(..., start=k)``); of FS, the dashboard on a market whose M1 bars start at that bar's open
    (``cut_market(mk, mk.end_s, start=)``), whose BTC klines are those of the hours that start at or after it.
21. ``values=False`` (the real markets): a mismatch keeps only its field; ``assert_causal`` prints only that the check
    failed, no bar, value or count (3.4; 11 item 9).
22. The compute keywords: ``tick`` is the market's ``tick`` (10^-digits of its contract, the same on every row of the
    symbol), ``tf`` the series' timeframe name (PS's ``tf_seconds`` takes it), ``symbol`` the context's.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, fields, replace
from typing import Callable, Dict, Iterable, List, Mapping, NamedTuple, Optional, Sequence, Tuple

import numpy as np

from . import external as X
from . import tradeiq_ind as I
from . import tradeiq2_market as M

__all__ = [
    "MODULE", "GOLD", "BTC", "SYMBOLS", "CLAIM_SYMBOLS", "TRANSFER_SYMBOLS", "GRID_SYMBOLS", "ALL_SYMBOLS", "TFS",
    "SIDES", "SCRIPTS", "MODULES", "COMBO", "FAMILY_OF", "FAMILIES", "MAIN_RULE", "RULES", "MAIN_SERIES",
    "RULE_SERIES", "FILTERS", "CF", "C1_FILTERS", "EXITS", "STOPS", "STATUSES", "VIDEO_FILTER", "VIDEO_SIDE",
    "XTL_MODULES", "SA_MODULES", "C1_MODULES", "CLAIM_MODULES", "COMBO_FILTERS", "COMBO_EXITS", "C7_FILTERS",
    "C7_EXITS", "HIGHER_ONLY", "EXIT_SCRIPTS", "EXIT_SERIES", "VOLUMES", "STOP_ATR", "SA_MULT", "R14_MULT",
    "ATR_LEN", "TARGET_R", "BE_R", "TRANSFER_FROM",
    "RowId", "make_id", "parse_id", "family_of", "default_status", "variant", "transfer_variant", "tokens",
    "matched_id", "matched_variant",
    "base_set", "c1_extras", "exit_variants", "sa_rows", "claim_rows", "shared_rows", "video_ids",
    "expected_rows", "plan_counts", "check_counts",
    "Plan", "SignalExec", "signal_exec", "exec_of", "filter_masks", "atr14_of", "m2_overlay", "xax_exits",
    "xcol_exits", "xpx_exits", "xat_levels", "warm_row", "r14", "events_in", "wrong_side_bars", "wrong_side_mask",
    "score_inputs",
    "SeriesSpec", "Read", "register", "get", "all_series", "derive", "attach", "unregister", "reads_of",
    "filter_reads", "warmup", "series_values",
    "Mismatch", "cut_market", "decisions", "truncation_check", "assert_causal", "fs_calendar_bars",
    "SIDE_WORDS", "EXIT_WORDS", "S0_EXIT_WORDS", "STOP_WORDS", "FILTER_WORDS", "STATUS_WORDS", "words",
    "exit_words", "describe_row",
]

MODULE = "tradeiq3_rules_common"            # the Context cache's module key
NAN = math.nan
DAY = 86400

# ───────────────────────────── the plan's tokens (1.1, 4.5, 5.3, 5.4, 6, 7.1, 7.2) ─────────────────────────────

GOLD, BTC = "XAUUSDm", "BTCUSDm"
SYMBOLS = (GOLD, BTC)                                                   # 1.4 question 3: the eligible markets
CLAIM_SYMBOLS = ("EURUSDm", "GBPUSDm", "USDJPYm", "USTECm")             # 6.11: information rows for the claims
TRANSFER_SYMBOLS = ("XAGUSDm", "AUDUSDm", "NZDUSDm", "USDCADm", "USDCHFm", "US30m")     # 7.10: no grid row
GRID_SYMBOLS = SYMBOLS + CLAIM_SYMBOLS
ALL_SYMBOLS = GRID_SYMBOLS + TRANSFER_SYMBOLS
TFS = ("1H", "4H", "1D")                                                # 5.1
SIDES = ("LS", "LO")                                                    # 5.3: a side, not a filter
SCRIPTS = ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst", "at")      # 1.1's module keys (Hull: not tested, 6.9)
MODULES = SCRIPTS + ("combo",)
COMBO = "COMBO"
FAMILY_OF: Dict[str, str] = {"st": "ST", "ppst": "PPST", "rmi": "RMI", "ps": "PS", "pmax": "PMAX", "smb": "SMB",
                             "vst": "VST", "at": "AT"}                  # 7.1
FAMILIES = tuple(FAMILY_OF[k] for k in SCRIPTS) + (COMBO,)
MAIN_RULE: Dict[str, str] = {"st": "ST", "ppst": "PP", "rmi": "RMI", "ps": "SNP", "pmax": "PMAX", "smb": "SMB",
                             "vst": "VS-T", "at": "AT"}                 # 6: "The main rule tokens are ..."
RULES: Dict[str, Tuple[str, ...]] = {                                   # the rule names of 6.1-6.8's tables
    "st": ("ST", "ST-SAR", "ST-PINE"),
    "ppst": ("PP", "PP-SAR", "PP-TIE-L", "PP-TIE-R", "PP-TIE-B"),
    "rmi": ("RMI", "RMI-ST", "RMI-R", "RMI-TICK"),
    "ps": ("SNP", "SNP-M", "SNP-A", "SNP-AA", "SNP-X", "SNP-V1", "SNP-2020", "SNP-NY", "SNP-TICK"),
    "pmax": ("PMAX", "PMAX-SAR"),
    "smb": ("SMB", "SMB-X1", "SMB-CH", "SMB-X3"),
    "vst": ("VS-T", "VS-C", "VS-F", "VS-G", "VS-H", "VS-P", "VS-T-TICK"),
    "at": ("AT", "AT-C", "AT-R", "AT-ALT", "AT-TICK"),
}
# the registry key each rule's signal reads by default (3.5's table); a rule whose labels differ from its script's
# main computation without a row of its own (SNP-A, PP-TIE-L, AT-ALT, ...) passes ``series=`` its derived key
MAIN_SERIES: Dict[str, str] = {"st": "ST (10, 3)", "ppst": "PPST", "rmi": "RMI", "ps": "PS labels", "pmax": "PMAX",
                               "smb": "SMB", "vst": "VST", "at": "AT"}
RULE_SERIES: Dict[str, str] = {"ST-PINE": "ST-PINE", "RMI-R": "RMI-R", "SNP-X": "SNP-X", "SMB-CH": "SMB-CH",
                               "VS-H": "VS-H", "AT-C": "AT-C", "AT-R": "AT-R"}
FILTERS = ("F0", "E200", "E200-4H", "E200-1D", "F1", "F2-4H", "F2-1D", "ADX20", "ADX20GE", "D50", "D50B", "D50C",
           "STH", "VOL", "O50", "HF200", "AG-PPST", "AG-PMAX", "AG-ST", "FS", "FR")      # 5.3's table, in its order
HIGHER_ONLY: Dict[str, Tuple[str, ...]] = {"E200-4H": ("1H",), "E200-1D": ("1H", "4H"), "F2-4H": ("1H",),
                                           "F2-1D": ("1H", "4H"), "STH": ("1H", "4H")}   # 5.3: higher bars only
CF: Dict[str, Tuple[str, ...]] = {                                      # 5.4: the common filter set per timeframe
    "1H": ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH"),
    "4H": ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH"),
    "1D": ("F0", "E200", "F1", "ADX20", "D50"),
}
C1_FILTERS: Dict[str, Tuple[str, ...]] = {"1H": ("E200-4H", "E200-1D", "F2-1D"), "4H": ("E200-1D",)}    # 5.4 (C1)
EXITS = ("X0", "XT2", "XT3", "XBE", "XTL", "XAT", "XAX", "XCOL", "XPX", "XM2", "XP")    # 4.5
STOPS = ("S2", "SA", "S0", "SP")                                        # 4.5
STATUSES = ("eligible", "sensitivity", "not eligible", "VST information", "claim-market information",
            "transfer information")      # 7.2; 6.11's claim-market rows; 7.10's transfer rows (transfer_variant)
TRANSFER_FROM = ("eligible", "VST information")     # 7.10: the champions (VST's included) and their matched rows
VIDEO_FILTER: Dict[str, str] = {"st": "E200", "ppst": "E200", "rmi": "ADX20", "ps": "E200", "pmax": "D50",
                                "smb": "ADX20", "vst": "E200", "at": "E200"}            # each section's K
VIDEO_SIDE: Dict[str, str] = {"pmax": "LO"}                            # 6.5: K7 = PMAX|4H|LO|D50; the rest LS
XTL_MODULES = ("st", "ppst", "pmax", "at")                              # 4.5: "XTL is defined for these four only"
SA_MODULES = ("st", "ppst", "ps", "pmax", "vst", "at")                  # 4.5 SA: the scripts with an ATR of their own
C1_MODULES = ("st", "ppst", "pmax")                                     # 5.4: "ST, PPST and PMAX also run ..."
CLAIM_MODULES = ("st", "ppst", "rmi", "ps", "pmax", "smb", "vst")      # 6.11: "ST and the six"
COMBO_FILTERS = ("AG-PPST", "AG-PMAX", "AG-ST", "HF200", "FS", "FR")    # 7.1: a second script's filter, or C7
COMBO_EXITS = ("XAT", "XM2")                                            # 7.1: a second script's exit, or C7
C7_FILTERS = ("FS", "FR")                                               # 6.10 C7: study 2's tools, not eligible
C7_EXITS = ("XM2",)
EXIT_SCRIPTS: Dict[str, Tuple[str, ...]] = {"XTL": XTL_MODULES, "XAX": ("at",), "XCOL": ("vst",), "XPX": ("pmax",),
                                            "XAT": ("smb", "ps"), "XP": ("ps", "smb")}   # 4.5's definitions
EXIT_SERIES: Dict[str, Tuple[str, ...]] = {"XAT": ("AT",), "XM2": ("study 2's Heikin Ashi",)}  # a second series
STOP_ATR = 2.0                       # 4.2 step 3, reading 1: S2 = 2 x ATR(14) of the signal timeframe
SA_MULT = 2.0                        # 4.5 SA: 2 x the script's own ATR
R14_MULT = 2.0                       # 4.4: R14 = P/L / (k x 2 x ATR(14)); S0's risk is the same 2 x ATR(14)
ATR_LEN = 14                         # 5.2: ATR(14) = Pine ta.atr(14)
TARGET_R: Dict[str, float] = {"XT2": 2.0, "XT3": 3.0}                  # 4.5: 2 x / 3 x the initial risk
BE_R = 1.0                           # 4.5 XBE: break-even after 1 x the initial risk
VOLUMES = ("auto", "tick")           # 2.3: the row's volume source ("auto": gold tick, BTC Binance)


def _ro(a) -> np.ndarray:
    a = np.asarray(a)
    a.setflags(write=False)
    return a


def _ro_opt(a) -> Optional[np.ndarray]:
    return None if a is None else _ro(a)


def _member(x, allowed: Sequence[str], what: str) -> str:
    if x not in allowed:
        raise ValueError(f"{what} {x!r}: one of {', '.join(map(str, allowed))} (PREREG)")
    return x


# ───────────────────────────── row ids, families, statuses (6, 7.1, 7.2) ─────────────────────────────

class RowId(NamedTuple):
    """The eight tokens of a row id (6): ``symbol|tf|FAMILY|rule|side|filter|exit|stop``."""
    symbol: str
    tf: str
    family: str
    rule: str
    side: str
    filter: str
    exit: str
    stop: str


def _rule_token(rule) -> str:
    s = str(rule)
    if not s or "|" in s or any(ch.isspace() for ch in s):
        raise ValueError(f"rule {rule!r}: a non-empty token without '|' or spaces")
    return s


def make_id(symbol: str, tf: str, family: str, rule: str, side: str, filt: str, exit: str, stop: str) -> str:
    """The row id ``symbol|tf|FAMILY|rule|side|filter|exit|stop`` (6), every token checked against the plan's lists."""
    _member(symbol, ALL_SYMBOLS, "symbol")
    _member(tf, TFS, "timeframe")
    _member(family, FAMILIES, "family")
    _member(side, SIDES, "side")
    _member(filt, FILTERS, "filter")
    _member(exit, EXITS, "exit")
    _member(stop, STOPS, "stop")
    return "|".join((symbol, tf, family, _rule_token(rule), side, filt, exit, stop))


def parse_id(vid: str) -> RowId:
    """The tokens of a row id (the inverse of ``make_id``; raises for anything else)."""
    parts = str(vid).split("|")
    if len(parts) != 8:
        raise ValueError(f"{vid!r}: a row id has 8 tokens symbol|tf|FAMILY|rule|side|filter|exit|stop (PREREG 6)")
    if make_id(*parts) != vid:
        raise ValueError(f"{vid!r}: not a canonical row id")
    return RowId(*parts)


def family_of(module: str, filt: str, exit: str) -> str:
    """7.1: the script's family, or COMBO when the row reads a second script's indicator as a filter or an exit (AG,
    HF200, XAT) or one of study 2's tools (C7: FS, FR, XM2). COMBO rows belong to the module ``combo``, and only to
    it."""
    _member(module, MODULES, "module")
    combo = filt in COMBO_FILTERS or exit in COMBO_EXITS
    if module == "combo":
        if not combo:
            raise ValueError(f"a combo row reads a second script's filter or exit, or a C7 tool (PREREG 7.1); "
                             f"{filt} / {exit} is a script's own row")
        return COMBO
    if combo:
        raise ValueError(f"{filt} / {exit}: a COMBO row (PREREG 7.1); build it in the combo module")
    return FAMILY_OF[module]


def default_status(symbol: str, signal: str, filt: str, exit: str) -> str:
    """The status a row has unless its table marks it otherwise (7.2): a claim-market row is claim-market information
    (6.11), a transfer-market row transfer information (7.10), a C7 row (FS, FR, XM2) not eligible, a row trading
    VST's signal VST information (the licence, 1.4 question 5), every other row eligible."""
    if symbol in CLAIM_SYMBOLS:
        return "claim-market information"
    if symbol in TRANSFER_SYMBOLS:
        return "transfer information"
    if filt in C7_FILTERS or exit in C7_EXITS:
        return "not eligible"
    if signal == "vst":
        return "VST information"
    return "eligible"


def _check_status(status: str, symbol: str, signal: str, filt: str, exit: str) -> None:
    _member(status, STATUSES, "status")
    if (symbol in CLAIM_SYMBOLS) != (status == "claim-market information"):
        raise ValueError(f"{symbol}: claim-market information is the status of every claim-market row and of no other "
                         f"(PREREG 6.11), not {status!r}")
    if (symbol in TRANSFER_SYMBOLS) != (status == "transfer information"):
        raise ValueError(f"{symbol}: transfer information is the status of every transfer-market row and of no other "
                         f"(PREREG 7.10), not {status!r}")
    c7 = filt in C7_FILTERS or exit in C7_EXITS
    if status == "eligible" and (c7 or signal == "vst"):
        raise ValueError(f"{signal} with {filt} / {exit}: not eligible (PREREG 6.10 C7, 6.7: VST is information only)")
    if status == "VST information" and (signal != "vst" or c7):
        raise ValueError(f"VST information is for rows trading VST's signal outside C7 (PREREG 7.2), not {signal} with "
                         f"{filt} / {exit}")


def _check_combination(tf: str, signal: str, filt: str, exit: str, stop: str) -> None:
    """4.5 and 5.3: the exit and stop tokens exist for the script, the filter on the timeframe."""
    if filt in HIGHER_ONLY and tf not in HIGHER_ONLY[filt]:
        raise ValueError(f"{filt} is not a filter of {tf} rows (PREREG 5.3: it reads a higher timeframe)")
    if exit in EXIT_SCRIPTS and signal not in EXIT_SCRIPTS[exit]:
        raise ValueError(f"{exit} is defined for {', '.join(EXIT_SCRIPTS[exit])} only (PREREG 4.5), not {signal}")
    if stop == "SA" and signal not in SA_MODULES:
        raise ValueError(f"SA is the script's own ATR (PREREG 4.5); {signal} has none")
    if (exit == "XP") != (stop == "SP"):
        raise ValueError("XP and SP go together: the script's own plan gives the stop and the targets (PREREG 4.5)")
    if exit in ("XT2", "XT3", "XBE") and stop == "S0":
        raise ValueError(f"{exit} is measured in the initial risk, which S0 does not have (PREREG 4.5)")


def variant(symbol: str, tf: str, module: str, rule: str, side: str = "LS", filt: str = "F0", exit: str = "X0",
            stop: str = "S2", *, signal: Optional[str] = None, status: Optional[str] = None,
            series: Optional[Sequence[str]] = None, volume: str = "auto", note: str = "", **params) -> M.Variant:
    """
    One row of the grid as a ``tradeiq2_market.Variant`` (6, 7.1, 7.2):

    * ``id`` = ``make_id(symbol, tf, family, rule, side, filt, exit, stop)``; ``family`` = ``family_of`` (7.1);
      ``script`` = the family token of the script whose signal the row trades (``signal``; for a script module its
      own key, for ``combo`` required); ``eligible`` = the status is "eligible"; ``info`` = the status (and ``note``).
    * ``params``: module, signal, rule, side, filter, exit, stop, status, series (the registry keys the signal reads;
      default ``RULE_SERIES[rule]`` or ``MAIN_SERIES[signal]``), volume ("auto", or "tick" for the TICK rows), note,
      and the module's own settings (``**params``, JSON-able).

    The rule must be one of the script's (``RULES``; a COMBO row carries its signal's main rule token, 6), the status
    one of ``STATUSES`` and consistent with the row (``default_status`` when None), the tokens a combination 4.5 and
    5.3 define. Only the grid's symbols (gold, BTC and the four claim markets) have rows; a transfer market's rows are
    frozen rows of gold or BTC moved there by ``transfer_variant`` (7.10).
    """
    _member(symbol, GRID_SYMBOLS, "symbol of the grid")
    _member(module, MODULES, "module")
    if module == "combo":
        if signal not in SCRIPTS:
            raise ValueError(f"a combo row names the script whose signal it trades (signal=one of {SCRIPTS})")
        if rule != MAIN_RULE[signal]:
            raise ValueError(f"a COMBO row carries its signal script's main rule token {MAIN_RULE[signal]} (PREREG 6)")
    else:
        if signal not in (None, module):
            raise ValueError(f"a {module} row trades {module}'s own signal (COMBO rows are the combo module's)")
        signal = module
        if rule not in RULES[module]:
            raise ValueError(f"{rule}: not a rule of {module} (PREREG 6: {', '.join(RULES[module])})")
    family = family_of(module, filt, exit)
    vid = make_id(symbol, tf, family, rule, side, filt, exit, stop)
    _check_combination(tf, signal, filt, exit, stop)
    status = default_status(symbol, signal, filt, exit) if status is None else status
    _check_status(status, symbol, signal, filt, exit)
    if series is None:
        series = (RULE_SERIES.get(rule, MAIN_SERIES[signal]),)
    series = tuple(str(s) for s in ([series] if isinstance(series, str) else series))
    if not series:
        raise ValueError("a row's signal reads at least one series")
    _member(volume, VOLUMES, "volume source")
    p = {"module": module, "signal": signal, "rule": rule, "side": side, "filter": filt, "exit": exit, "stop": stop,
         "status": status, "series": series, "volume": volume, "note": str(note)}
    clash = set(params) & set(p)
    if clash:
        raise ValueError(f"params {sorted(clash)} are set by variant() itself")
    p.update(params)
    json.dumps(p)                                    # JSON-able, as tradeiq2_market.Variant.ident() needs
    info = status if not note else f"{status}; {note}"
    return M.Variant(vid, symbol, tf, FAMILY_OF[signal], family, status == "eligible", info, p)


def tokens(v: M.Variant) -> RowId:
    """The row's tokens from its id, checked against its params (a Variant built by ``variant``)."""
    r = parse_id(v.id)
    p = v.params
    got = (v.symbol, v.tf, v.family, p.get("rule"), p.get("side"), p.get("filter"), p.get("exit"), p.get("stop"))
    if tuple(r) != got:
        raise ValueError(f"{v.id}: its id and its fields / params disagree ({got})")
    return r


def matched_id(v) -> str:
    """7.6's matched Supertrend row of a row (a Variant or an id): ST|tf|side|F0|X0|S2 on the same symbol, timeframe
    and sides (the ST row under the video's protocol with no filter)."""
    r = parse_id(v if isinstance(v, str) else v.id)
    return make_id(r.symbol, r.tf, "ST", "ST", r.side, "F0", "X0", "S2")


def transfer_variant(v: M.Variant, symbol: str) -> M.Variant:
    """
    7.10's transfer check: the frozen row ``v`` (a champion of gold or BTC, the VST information champion included, or
    its matched Supertrend row: status eligible or VST information) unchanged on the transfer market ``symbol``
    (XAGUSDm, AUDUSDm, NZDUSDm, USDCADm, USDCHFm or US30m). The same tokens, family, signal script and params; the id
    ``symbol|tf|FAMILY|rule|side|filter|exit|stop`` on the transfer symbol (6); status "transfer information", never
    eligible; ``params['from_id']`` = ``v.id``: gold's and BTC's champions can share every token, and so the transfer
    id, and ``from_id`` (part of ``Variant.ident()``) tells them apart. A row that reads volume keeps
    ``params['volume']``: "auto" is the market's own tick volume there (2.3: "A BTC champion that reads Binance volume
    reads tick volume on a transfer market"). The rule module builds it as any row (``build(tv, ctx)`` on that
    market's context; PS reads the market's tick, 6.4). The transfer markets are loaded only after both freezes (3.3).
    """
    _member(symbol, TRANSFER_SYMBOLS, "transfer market")
    r = tokens(v)
    if r.symbol not in SYMBOLS:
        raise ValueError(f"{v.id}: the transfer check runs the frozen champions of gold and BTC (PREREG 7.10)")
    status = str(v.params.get("status"))
    if status not in TRANSFER_FROM:
        raise ValueError(f"{v.id}: a {status} row is never a champion, so it never transfers (PREREG 7.4, 7.10)")
    signal = str(v.params["signal"])
    _check_status("transfer information", symbol, signal, r.filter, r.exit)
    p = {**v.params, "status": "transfer information", "from_id": v.id}
    json.dumps(p)                                    # JSON-able, as tradeiq2_market.Variant.ident() needs
    return M.Variant(make_id(symbol, *r[1:]), symbol, v.tf, v.script, v.family, False,
                     f"transfer information; from {v.id}", p)


def matched_variant(v: M.Variant) -> M.Variant:
    """7.6's matched Supertrend row of ``v`` as a Variant (its id is ``matched_id(v)``): ST under the video's protocol
    (ST, F0, X0, S2) on the same symbol, timeframe and side, built by ``variant`` with the status its market gives; for
    a transfer row the matched row of its frozen row's symbol, transferred the same way (7.10: "The matched Supertrend
    row's R14 per year is shown beside the champion's on each market")."""
    r = tokens(v)
    if r.symbol in TRANSFER_SYMBOLS:
        origin = parse_id(str(v.params.get("from_id", "")))
        return transfer_variant(variant(origin.symbol, r.tf, "st", "ST", r.side), r.symbol)
    return variant(r.symbol, r.tf, "st", "ST", r.side)


# ───────────────────────────── the rows every script shares (6, 6.11) ─────────────────────────────

def _script(module: str) -> str:
    return _member(module, SCRIPTS, "script module")


def _main(symbol: str, module: str) -> None:
    _script(module)
    if symbol not in SYMBOLS:
        raise ValueError(f"{symbol}: the scripts' own grid is gold's and BTC's (PREREG 6); a claim market has "
                         "claim_rows only (6.11)")


def base_set(symbol: str, module: str, *, status: Optional[str] = None, **params) -> List[M.Variant]:
    """6: the main signal x X0 x S2 x {LS, LO} x CF on 1H, 4H and 1D (5.4): 38 rows, in the order timeframe, side,
    filter (CF's order). VST's are VST information by default."""
    _main(symbol, module)
    rule = MAIN_RULE[module]
    return [variant(symbol, tf, module, rule, side, f, "X0", "S2", status=status, **params)
            for tf in TFS for side in SIDES for f in CF[tf]]


def c1_extras(symbol: str, module: str, *, status: Optional[str] = None, **params) -> List[M.Variant]:
    """5.4 (C1): ST, PPST and PMAX also run E200-4H, E200-1D and F2-1D on 1H and E200-1D on 4H, LS and LO, with X0
    and S2: 8 rows."""
    _main(symbol, module)
    if module not in C1_MODULES:
        raise ValueError(f"the C1 extras are ST's, PPST's and PMAX's (PREREG 5.4), not {module}'s")
    rule = MAIN_RULE[module]
    return [variant(symbol, tf, module, rule, side, f, "X0", "S2", status=status, **params)
            for tf in ("1H", "4H") for side in SIDES for f in C1_FILTERS[tf]]


def exit_variants(symbol: str, module: str, *, status: Optional[str] = None, **params) -> List[M.Variant]:
    """6: the exit variants on 4H: XT2, XT3, XBE (and XTL for ST, PPST, PMAX and AT) x {F0, K} x {LS, LO}, with S2,
    K the script's video filter (``VIDEO_FILTER``; PMAX's is D50): 12 or 16 rows, in the order side, filter, exit."""
    _main(symbol, module)
    rule = MAIN_RULE[module]
    exits = ("XT2", "XT3", "XBE") + (("XTL",) if module in XTL_MODULES else ())
    return [variant(symbol, "4H", module, rule, side, f, x, "S2", status=status, **params)
            for side in SIDES for f in ("F0", VIDEO_FILTER[module]) for x in exits]


def sa_rows(symbol: str, module: str, **params) -> List[M.Variant]:
    """6: the main rule with the script's own ATR as the stop (SA), 4H, F0, X0, LS and LO: 2 sensitivity rows (the
    scripts with an ATR of their own: ST, PPST, PS, PMAX, VST, AT)."""
    _main(symbol, module)
    if module not in SA_MODULES:
        raise ValueError(f"{module} has no ATR of its own, so no SA rows (PREREG 6)")
    return [variant(symbol, "4H", module, MAIN_RULE[module], side, "F0", "X0", "SA", status="sensitivity", **params)
            for side in SIDES]


def video_ids(symbol: str, module: str) -> Dict[str, str]:
    """The video's rows of a script that are rows of the grid on ``symbol`` (6, 6.11, 8.1), in the order V, K, V1H,
    VLO. V = s|4H|LS|F0|X0|S2 and K = his filter row (s|4H|LS|K|X0|S2; PMAX's K7 = PMAX|4H|LO|D50|X0|S2) on every grid
    market; V1H = s|1H|LS|F0|X0|S2 and VLO = s|4H|LO|F0|X0|S2 on gold and BTC only (claims 9, 46, 47 and 68, which read
    them, are graded there only). On gold and BTC all four are rows of the base set; on a claim market V and K are its
    two rows (``claim_rows``), for ST and the six only: AT has no row there (6.11), so it raises, as ``claim_rows``
    does."""
    _member(symbol, GRID_SYMBOLS, "symbol of the grid")
    fam, rule = FAMILY_OF[_script(module)], MAIN_RULE[module]
    if symbol in CLAIM_SYMBOLS and module not in CLAIM_MODULES:
        raise ValueError(f"the claim markets run ST and the six (PREREG 6.11), not {module}")
    out = {"V": make_id(symbol, "4H", fam, rule, "LS", "F0", "X0", "S2"),
           "K": make_id(symbol, "4H", fam, rule, VIDEO_SIDE.get(module, "LS"), VIDEO_FILTER[module], "X0", "S2")}
    if symbol in SYMBOLS:
        out["V1H"] = make_id(symbol, "1H", fam, rule, "LS", "F0", "X0", "S2")
        out["VLO"] = make_id(symbol, "4H", fam, rule, "LO", "F0", "X0", "S2")
    return out


def claim_rows(symbol: str, module: str, **params) -> List[M.Variant]:
    """6.11: on EURUSDm, GBPUSDm, USDJPYm and USTECm, ST and the six each with V(s) (4H, LS, F0, X0, S2) and K(s)
    (PMAX's K7 is LO with D50): 2 claim-market information rows per script and market."""
    _member(symbol, CLAIM_SYMBOLS, "claim market")
    if _script(module) not in CLAIM_MODULES:
        raise ValueError(f"the claim markets run ST and the six (PREREG 6.11), not {module}")
    rule = MAIN_RULE[module]
    return [variant(symbol, "4H", module, rule, "LS", "F0", "X0", "S2", **params),
            variant(symbol, "4H", module, rule, VIDEO_SIDE.get(module, "LS"), VIDEO_FILTER[module], "X0", "S2",
                    **params)]


def shared_rows(symbol: str, module: str) -> List[M.Variant]:
    """Every row of section 6's shared part for one script and symbol: on gold and BTC the base set, the C1 extras
    (ST, PPST, PMAX), the exit variants and the SA rows (where the script has an ATR); on a claim market its V and K
    rows (ST and the six); none on a transfer market (7.10 runs only the frozen champions there)."""
    _script(module)
    if symbol in CLAIM_SYMBOLS:
        return claim_rows(symbol, module) if module in CLAIM_MODULES else []
    if symbol not in SYMBOLS:
        _member(symbol, ALL_SYMBOLS, "symbol")
        return []
    out = base_set(symbol, module)
    if module in C1_MODULES:
        out += c1_extras(symbol, module)
    out += exit_variants(symbol, module)
    if module in SA_MODULES:
        out += sa_rows(symbol, module)
    return out


# 6.1-6.10's counts per module, symbol and status (no Hull rows, 6.9); a claim market has 2 rows of each of the seven
# (6.11). The totals are 6.12's: 672 rows on gold, 678 on BTC; not eligible + sensitivity 72 / 78
_EXPECTED: Dict[str, Dict[str, Dict[str, int]]] = {
    "st": {GOLD: {"eligible": 74, "sensitivity": 2}, BTC: {"eligible": 74, "sensitivity": 2}},
    "ppst": {GOLD: {"eligible": 68, "sensitivity": 5}, BTC: {"eligible": 68, "sensitivity": 5}},
    "rmi": {GOLD: {"eligible": 68, "sensitivity": 1}, BTC: {"eligible": 68, "sensitivity": 3}},
    "ps": {GOLD: {"eligible": 74, "sensitivity": 8}, BTC: {"eligible": 74, "sensitivity": 8}},
    "pmax": {GOLD: {"eligible": 68, "sensitivity": 8}, BTC: {"eligible": 68, "sensitivity": 8}},
    "smb": {GOLD: {"eligible": 68, "sensitivity": 3}, BTC: {"eligible": 68, "sensitivity": 3}},
    "vst": {GOLD: {"VST information": 80, "sensitivity": 4, "not eligible": 6},
            BTC: {"VST information": 80, "sensitivity": 6, "not eligible": 6}},
    "at": {GOLD: {"eligible": 72, "sensitivity": 4}, BTC: {"eligible": 72, "sensitivity": 6}},
    "combo": {GOLD: {"eligible": 26, "VST information": 2, "not eligible": 31},
              BTC: {"eligible": 26, "VST information": 2, "not eligible": 31}},
}


def expected_rows(module: str, symbol: str) -> Dict[str, int]:
    """The rows 6.1-6.11 give ``module`` on ``symbol``, per status (no Hull rows, 6.9): e.g. ST 74 eligible + 2
    sensitivity; RMI on BTC 68 + 3 (its TICK rows); VST 80 VST information + 6 not eligible (VS-P) + 4 (gold) or 6
    (BTC) sensitivity; COMBO 26 eligible + 2 VST information + 31 not eligible (C7). Claim markets: 2 claim-market
    information rows for ST and the six, none for AT and COMBO. Transfer markets: none."""
    _member(module, MODULES, "module")
    _member(symbol, ALL_SYMBOLS, "symbol")
    if symbol in CLAIM_SYMBOLS:
        return {"claim-market information": 2} if module in CLAIM_MODULES else {}
    if symbol in TRANSFER_SYMBOLS:
        return {}
    return dict(_EXPECTED[module][symbol])


def plan_counts(variants_: Iterable[M.Variant]) -> Dict[Tuple[str, str], int]:
    """The rows per (family, status) (``params['status']``), for the grid's check (6.12)."""
    out: Dict[Tuple[str, str], int] = {}
    for v in variants_:
        k = (v.family, str(v.params["status"]))
        out[k] = out.get(k, 0) + 1
    return out


def check_counts(module: str, symbol: str, variants_: Sequence[M.Variant]) -> None:
    """6.12's per-module check: the rows are unique, of ``symbol`` and ``module``, and their counts per status are
    ``expected_rows(module, symbol)``; raises ValueError naming the difference."""
    ids = [v.id for v in variants_]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{module} {symbol}: duplicate row ids")
    if any(v.symbol != symbol or v.params.get("module") != module for v in variants_):
        raise ValueError(f"{module} {symbol}: a row of another symbol or module")
    got: Dict[str, int] = {}
    for v in variants_:
        got[str(v.params["status"])] = got.get(str(v.params["status"]), 0) + 1
    want = expected_rows(module, symbol)
    if got != want:
        raise ValueError(f"{module} {symbol}: rows per status {got}, PREREG 6 gives {want}")


# ───────────────────────────── the protocol: signal_exec (4.1, 4.2, 4.5, 5.5) ─────────────────────────────

@dataclass(frozen=True, eq=False)
class Plan:
    """
    XP / SP: the script's own trade plan (6.4 SNP-M, 6.6 SMB-X1 and SMB-X3), one value per signal bar of the row's
    timeframe, computed by the rule module from its port and final at the bar's close:

    * ``stop``: the absolute stop level of the candidate decided at that bar (SP; NaN: none, and the candidate is
      dropped);
    * ``target``: its absolute target (SNP-M: TP3; SMB-X1: TP), or ``legs``: (weight, absolute target per bar) per leg
      (SMB-X3: three of 1/3 with TP2, TP1, TP); not both. A candidate without a finite target is dropped;
    * ``tighten_long`` / ``tighten_short`` / ``tighten_be``: the step stops (SNP-M: at the bar after which the stop
      moves, the plan's stop with ``tighten_be`` for break-even, TP1 after TP2), handed to the harness as they are.
    """
    stop: Optional[np.ndarray] = None
    target: Optional[np.ndarray] = None
    legs: Tuple[Tuple[float, np.ndarray], ...] = ()
    tighten_long: Optional[np.ndarray] = None
    tighten_short: Optional[np.ndarray] = None
    tighten_be: Optional[np.ndarray] = None


@dataclass(eq=False)
class SignalExec(M.Exec):
    """
    ``tradeiq2_market.Exec`` (an EVENTS Exec of market entries) plus what the shim and the reports read, all per
    signal bar of ``tf`` and read-only:

    * ``atr14``: ATR(14) of the signal timeframe; R14 of a trade is its P/L / (k x 2 x ``atr14[trades.bar]``) (4.4);
    * ``buy`` / ``sell``: the script's events before filter and side (``event_bars``: their bars, for
      ``events_per_year``, 4.6);
    * ``wrong_side_long`` / ``wrong_side_short``: XAT's bars whose level was not used (4.5), else None;
    * ``dropped``: per reason ('no_atr', 'no_stop', 'no_plan'), the bars of the filter-allowed candidates dropped
      before the harness (4.2 step 3);
    * ``tokens``: side, filter, exit, stop.
    """
    atr14: Optional[np.ndarray] = None
    buy: Optional[np.ndarray] = None
    sell: Optional[np.ndarray] = None
    wrong_side_long: Optional[np.ndarray] = None
    wrong_side_short: Optional[np.ndarray] = None
    dropped: Mapping[str, np.ndarray] = field(default_factory=dict)
    tokens: Mapping[str, str] = field(default_factory=dict)

    @property
    def event_bars(self) -> np.ndarray:
        """The bars of the script's buy and sell events, ascending."""
        if self.buy is None or self.sell is None:
            return np.zeros(0, np.int64)
        return np.flatnonzero(np.asarray(self.buy) | np.asarray(self.sell)).astype(np.int64)


def _mask(x, n: int, name: str) -> np.ndarray:
    """A bool per bar: bools, or the integers 0 and 1."""
    a = np.asarray(x)
    if a.shape != (n,):
        raise ValueError(f"{name}: shape {a.shape}, the bars {n}")
    if a.dtype.kind != "b":
        if a.dtype.kind not in "iu" or not np.isin(a, (0, 1)).all():
            raise ValueError(f"{name}: True / False per bar")
    return a.astype(bool)


def _level(x, n: int, name: str) -> np.ndarray:
    """A price level per bar, finite or NaN (the harness refuses an infinite one); a copy, so that making it
    read-only never touches the caller's array."""
    a = np.array(x, dtype=np.float64)
    if a.shape != (n,):
        raise ValueError(f"{name}: shape {a.shape}, the bars {n}")
    if np.isinf(a).any():
        raise ValueError(f"{name}: levels must be finite or NaN")
    return a


def _pair_of(x, n: int, name: str) -> Tuple[np.ndarray, np.ndarray]:
    if not isinstance(x, (tuple, list)) or len(x) != 2:
        raise ValueError(f"{name}: a pair (long, short) of per-bar arrays")
    return _mask(x[0], n, f"{name}[0]"), _mask(x[1], n, f"{name}[1]")


def atr14_of(ctx: M.Context, tf: str) -> np.ndarray:
    """ATR(14) of ``ctx.bars(tf)`` (5.2: Pine ``ta.atr(14)``, ``tradeiq2_market.atr14``), read-only, cached by the
    context (``ctx.atr``)."""
    _member(tf, TFS, "timeframe")
    return ctx.atr(tf, ATR_LEN)


def filter_masks(ctx: M.Context, tf: str, filt: str) -> Tuple[np.ndarray, np.ndarray]:
    """(allow_long, allow_short) per bar of filter ``filt`` (5.3): F0 allows both (no lookup), every other filter is
    ``tradeiq3_filters.allow`` (cached in the context; the shim's ``Context3.allow`` is the same function)."""
    _member(tf, TFS, "timeframe")
    _member(filt, FILTERS, "filter")
    if filt == "F0":
        n = len(ctx.bars(tf))
        return _ro(np.ones(n, bool)), _ro(np.ones(n, bool))
    from . import tradeiq3_filters as F3
    return F3.allow(ctx, tf, filt)


def m2_overlay(ctx: M.Context, tf: str) -> Dict[str, Optional[np.ndarray]]:
    """XM2's arrays (4.5): study 2's Heikin Ashi M2 overlay on ``ctx.bars(tf)`` (``tradeiq2_rules_ha.overlay_arrays``:
    at an INDECISION candle right after 2+ STRONG candles of a bullish streak ``tighten_long`` = the bar's low, of a
    bearish one ``tighten_short`` = its high, ``tighten_be`` True there), read-only, cached by study 2's module."""
    from . import tradeiq2_rules_ha as H
    ov = H.overlay_arrays(ctx, tf, "M2")
    return {k: ov[k] for k in ("tighten_long", "tighten_short", "tighten_be")}


def xax_exits(close, at) -> Tuple[np.ndarray, np.ndarray]:
    """XAX (4.5, AT-X): (close < AT, close > AT) per bar, strict; a NaN line exits nothing."""
    c, a = np.asarray(close, np.float64), np.asarray(at, np.float64)
    if c.shape != a.shape:
        raise ValueError("close and the AlphaTrend line must have one shape")
    with np.errstate(invalid="ignore"):
        return _ro(c < a), _ro(c > a)


def xcol_exits(state) -> Tuple[np.ndarray, np.ndarray]:
    """XCOL (4.5, VST): (state != +1, state != -1) per bar, the AI colour state s(b) (+1 bullish, -1 bearish, 0
    neutral: the VST port's ``state``): a long exits on a neutral or bearish state, a short on a neutral or bullish."""
    s = np.asarray(state)
    if s.ndim != 1 or s.dtype.kind not in "iu" or not np.isin(s, (-1, 0, 1)).all():
        raise ValueError("state: +1 / 0 / -1 per bar (integers)")
    return _ro(s != 1), _ro(s != -1)


def xpx_exits(src, pmax) -> Tuple[np.ndarray, np.ndarray]:
    """XPX (4.5, PMAX): (crossunder(src, PMax), crossover(src, PMax)) per bar, src = hl2: Pine's crosses (this bar
    strictly beyond, the previous bar at or on the other side), False where a value is NaN or on bar 0. They equal the
    PMAX port's ``sell_price`` / ``buy_price``."""
    x, y = np.asarray(src, np.float64), np.asarray(pmax, np.float64)
    if x.shape != y.shape or x.ndim != 1:
        raise ValueError("src and PMax must be 1-D series of one length")
    dn, up = np.zeros(len(x), bool), np.zeros(len(x), bool)
    with np.errstate(invalid="ignore"):
        dn[1:] = (x[1:] < y[1:]) & (x[:-1] >= y[:-1])
        up[1:] = (x[1:] > y[1:]) & (x[:-1] <= y[:-1])
    return _ro(dn), _ro(up)


def xat_levels(close, at) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """XAT (4.5): the AlphaTrend line as a trailing level for a long where it lies strictly below its own bar's close,
    for a short where strictly above; at or on the wrong side it is not used (NaN). Returns (tighten_long,
    tighten_short, wrong_side_long, wrong_side_short); a NaN line is neither used nor wrong-side."""
    c, a = np.asarray(close, np.float64), np.asarray(at, np.float64)
    if c.shape != a.shape:
        raise ValueError("close and the AlphaTrend line must have one shape")
    if np.isinf(a).any():
        raise ValueError("the AlphaTrend line must be finite or NaN")
    with np.errstate(invalid="ignore"):
        ok_l, ok_s = a < c, a > c
    fin = np.isfinite(a)
    return (_ro(np.where(ok_l, a, NAN)), _ro(np.where(ok_s, a, NAN)), _ro(fin & ~ok_l), _ro(fin & ~ok_s))


_INPUTS = ("lines", "at_line", "exit_flags", "plan", "sa_atr", "m2")
_NEEDS: Dict[str, Tuple[str, ...]] = {"XTL": ("lines",), "XAT": ("at_line",), "XAX": ("at_line",),
                                      "XCOL": ("exit_flags",), "XPX": ("exit_flags",), "XP": ("plan",)}


def _check_inputs(exit: str, stop: str, given: Mapping[str, bool]) -> None:
    """Each exit and stop token gets exactly the inputs it reads (4.5): a missing one or one no token reads raises.
    XAX reads the AlphaTrend line (its flags are computed here) or its flags already computed, not both."""
    if exit == "XAX":
        if given["at_line"] == given["exit_flags"]:
            raise ValueError("XAX reads at_line or its exit flags (exit_long, exit_short), one of them (PREREG 4.5)")
        need = {"at_line" if given["at_line"] else "exit_flags"}
    else:
        need = set(_NEEDS.get(exit, ()))
    if stop == "SA":
        need.add("sa_atr")
    if stop == "SP":
        need.add("plan")
    allowed = set(need) | ({"m2"} if exit == "XM2" else set())
    for k in _INPUTS:
        if k in need and not given[k]:
            raise ValueError(f"{exit} / {stop} needs {k} (PREREG 4.5)")
        if given[k] and k not in allowed:
            raise ValueError(f"{k} is not read by {exit} / {stop} (PREREG 4.5)")


def signal_exec(ctx: M.Context, tf: str, buy, sell, *, side: str = "LS", filt: str = "F0", exit: str = "X0",
                stop: str = "S2", lines: Optional[Tuple[object, object]] = None, at_line=None, exit_long=None,
                exit_short=None, m2: Optional[Mapping[str, Optional[np.ndarray]]] = None, plan: Optional[Plan] = None,
                sa_atr=None, gate: Optional[Tuple[object, object]] = None,
                allow: Optional[Tuple[object, object]] = None, tag=None, label: str = "") -> SignalExec:
    """
    The video's protocol (4.2) on a script's events, with the row's side, filter (5.5), exit and stop tokens (4.5),
    as a ``SignalExec`` (an EVENTS ``tradeiq2_market.Exec``; the module docstring has every rule):

    * ``buy`` / ``sell``: bool per bar of ``ctx.bars(tf)``, the script's events at each bar's close;
    * ``side`` LS / LO; ``filt`` a filter of 5.3 (``filter_masks``); ``gate``: an extra (allow_long, allow_short)
      AND-ed at the decision close; ``allow``: the filter's masks given directly (instead of ``filter_masks``);
    * ``exit`` / ``stop`` and what they read: XTL ``lines=(long_level, short_level)``; XAT ``at_line``; XAX
      ``at_line`` or its flags; XCOL and XPX ``exit_long`` / ``exit_short`` (extra exit masks: ``xax_exits``,
      ``xcol_exits``, ``xpx_exits``); XM2 nothing (``m2`` replaces study 2's overlay); XP and SP ``plan`` (a
      ``Plan``); SA ``sa_atr`` (the script's own ATR per bar);
    * ``tag``: an integer per bar for the entries (default: the event's ordinal from bar 0); ``label``: the row id.

    Raises for a bar with both events, a missing or unused input, or shapes that are not one value per bar.
    """
    _member(tf, TFS, "timeframe")
    _member(side, SIDES, "side")
    _member(filt, FILTERS, "filter")
    _member(exit, EXITS, "exit")
    _member(stop, STOPS, "stop")
    if (exit == "XP") != (stop == "SP"):
        raise ValueError("XP and SP go together (PREREG 4.5)")
    if exit in ("XT2", "XT3", "XBE") and stop == "S0":
        raise ValueError(f"{exit} needs an initial risk; S0 has none (PREREG 4.5)")
    flags = exit_long is not None or exit_short is not None
    _check_inputs(exit, stop, {"lines": lines is not None, "at_line": at_line is not None, "exit_flags": flags,
                               "plan": plan is not None, "sa_atr": sa_atr is not None, "m2": m2 is not None})
    b = ctx.bars(tf)
    n = len(b)
    buy, sell = _mask(buy, n, "buy"), _mask(sell, n, "sell")
    both = buy & sell
    if both.any():
        raise ValueError(f"bar {int(np.flatnonzero(both)[0])}: a buy and a sell event on one bar")
    atr = np.asarray(atr14_of(ctx, tf), np.float64)
    events = buy | sell
    ordinal = np.cumsum(events, dtype=np.int64) - 1
    if tag is not None:
        tg = np.asarray(tag)
        if tg.shape != (n,) or tg.dtype.kind not in "iu":
            raise ValueError(f"tag: an integer per bar ({n})")
        ordinal = tg.astype(np.int64)

    # steps 1, 2 and 7: the candidates and the filter at the decision close
    cand = buy | (sell if side == "LS" else np.zeros(n, bool))
    bar = np.flatnonzero(cand).astype(np.int64)
    d = np.where(buy[bar], 1, -1).astype(np.int64)
    al, ash = filter_masks(ctx, tf, filt) if allow is None else _pair_of(allow, n, "allow")
    al, ash = np.asarray(al, bool), np.asarray(ash, bool)
    if al.shape != (n,) or ash.shape != (n,):
        raise ValueError(f"{filt}: masks of shape {al.shape} / {ash.shape}, the bars {n}")
    ok = np.where(d == 1, al[bar], ash[bar])
    if gate is not None:
        gl, gs = _pair_of(gate, n, "gate")
        ok &= np.where(d == 1, gl[bar], gs[bar])
    bar, d = bar[ok], d[ok]

    # step 3 and 4.5: the stop, the risk, the targets; the candidates without them are dropped here
    a = atr[bar]
    with np.errstate(invalid="ignore"):
        good_atr = np.isfinite(a) & (a > 0)
    good_stop = np.ones(len(bar), bool)
    good_plan = np.ones(len(bar), bool)
    kw: Dict[str, object] = {}
    if stop == "S2":
        kw["stop_dist"] = STOP_ATR * a
    elif stop == "SA":
        s = _level(sa_atr, n, "sa_atr")[bar]
        with np.errstate(invalid="ignore"):
            good_stop = np.isfinite(s) & (s > 0)
        kw["stop_dist"] = SA_MULT * s
    elif stop == "S0":
        kw["risk"] = R14_MULT * a
    else:
        if plan.stop is None:
            raise ValueError("SP needs plan.stop (PREREG 4.5)")
        lv = _level(plan.stop, n, "plan.stop")[bar]
        good_stop = np.isfinite(lv)
        kw["stop_level"] = lv
    if exit in TARGET_R:
        kw["target_r"] = TARGET_R[exit]
    if exit == "XBE":
        kw["be_r"] = BE_R
    leg_levels: List[Tuple[float, np.ndarray]] = []
    if exit == "XP":
        if (plan.target is None) == (not plan.legs):
            raise ValueError("XP gives plan.target or plan.legs (one of them; PREREG 6.4, 6.6)")
        if plan.target is not None:
            tv = _level(plan.target, n, "plan.target")[bar]
            good_plan &= np.isfinite(tv)
            kw["target_level"] = tv
        for q, (w, lv_q) in enumerate(plan.legs):
            tq = _level(lv_q, n, f"plan.legs[{q}]")[bar]
            good_plan &= np.isfinite(tq)
            leg_levels.append((float(w), tq))
    keep = good_atr & good_stop & good_plan
    dropped = {"no_atr": _ro(bar[~good_atr]), "no_stop": _ro(bar[good_atr & ~good_stop]),
               "no_plan": _ro(bar[good_atr & good_stop & ~good_plan])}
    sel = {k: (v[keep] if isinstance(v, np.ndarray) else v) for k, v in kw.items()}
    E = M.entries(bar[keep], d[keep], tag=ordinal[bar[keep]], **sel)
    legs = tuple(M.Leg(w, target_level=tq[keep]) for w, tq in leg_levels) or None

    # step 5: the opposite events exit, unfiltered; the exit tokens' extra masks and tightenings
    xl = sell.copy()
    xs = buy.copy() if side == "LS" else None
    if exit == "XAX" and at_line is not None:
        el, es = xax_exits(b.c, _level(at_line, n, "at_line"))
        xl |= el
        if xs is not None:
            xs |= es
    elif exit in ("XAX", "XCOL", "XPX"):
        if exit_long is None or exit_short is None:
            raise ValueError(f"{exit} needs both exit masks (exit_long, exit_short)")
        xl |= _mask(exit_long, n, "exit_long")
        if xs is not None:
            xs |= _mask(exit_short, n, "exit_short")
    tl = ts = tbe = wl = ws = None
    if exit == "XTL":
        if not isinstance(lines, (tuple, list)) or len(lines) != 2:
            raise ValueError("lines: (long_level, short_level) per bar (PREREG 4.5 XTL)")
        tl = _level(lines[0], n, "lines[0]")
        ts = _level(lines[1], n, "lines[1]")
    elif exit == "XAT":
        tl, ts, wl, ws = xat_levels(b.c, _level(at_line, n, "at_line"))
    elif exit == "XM2":
        ov = m2_overlay(ctx, tf) if m2 is None else m2
        tl = _level(ov["tighten_long"], n, "m2 tighten_long")
        ts = _level(ov["tighten_short"], n, "m2 tighten_short")
        tbe = _mask(ov["tighten_be"], n, "m2 tighten_be")
    elif exit == "XP":
        tl = None if plan.tighten_long is None else _level(plan.tighten_long, n, "plan.tighten_long")
        ts = None if plan.tighten_short is None else _level(plan.tighten_short, n, "plan.tighten_short")
        tbe = None if plan.tighten_be is None else _mask(plan.tighten_be, n, "plan.tighten_be")
    if side == "LO":
        ts, ws = None, None
    base = M.event_exec(tf, entries=E, legs=legs, exit_long=_ro(xl), exit_short=_ro_opt(xs), tighten_long=_ro_opt(tl),
                        tighten_short=_ro_opt(ts), tighten_be=_ro_opt(tbe), label=label)
    return SignalExec(**{f.name: getattr(base, f.name) for f in fields(M.Exec)}, atr14=_ro(atr), buy=_ro(buy),
                      sell=_ro(sell), wrong_side_long=_ro_opt(wl), wrong_side_short=_ro_opt(ws), dropped=dropped,
                      tokens={"side": side, "filter": filt, "exit": exit, "stop": stop})


def exec_of(ctx: M.Context, v: M.Variant, buy, sell, **inputs) -> SignalExec:
    """``signal_exec`` with the row's timeframe and tokens (its params) and its id as the label; ``inputs`` are the
    exit's and stop's inputs (lines, at_line, exit_long / exit_short, plan, sa_atr, m2) and optional gate / tag."""
    if v.symbol != ctx.symbol:
        raise ValueError(f"{v.id}: not a row of {ctx.symbol}")
    p = v.params
    return signal_exec(ctx, v.tf, buy, sell, side=p["side"], filt=p["filter"], exit=p["exit"], stop=p["stop"],
                       label=v.id, **inputs)


def warm_row(ctx: M.Context, v: M.Variant) -> None:
    """Compute in the parent, before the driver forks its workers, what ``signal_exec`` reads for this row besides the
    module's own series: ATR(14), the filter's masks and, for XM2, study 2's overlay."""
    p = v.params
    atr14_of(ctx, v.tf)
    filter_masks(ctx, v.tf, p["filter"])
    if p["exit"] == "XM2":
        m2_overlay(ctx, v.tf)


# ───────────────────────────── what the shim reads: R14, events, wrong-side bars (4.4, 4.5, 4.6) ─────────────────────

def _signal(ex) -> SignalExec:
    if not isinstance(ex, SignalExec):
        raise TypeError("a SignalExec (tradeiq3_rules_common.signal_exec) is expected")
    return ex


def r14(run, ex) -> np.ndarray:
    """R14 per trade of ``run`` (the shim's ``run_exec3`` of ``ex``; 4.4): P/L after costs / (k x 2 x ATR(14) of the
    signal timeframe at the trade's decision bar, ``trades['bar']``). Finite for every trade of a SignalExec."""
    ex = _signal(ex)
    tr = run.trades
    if len(tr) == 0:
        return np.zeros(0)
    bar = tr["bar"].to_numpy(np.int64)
    unit = R14_MULT * np.asarray(ex.atr14, np.float64)[bar]
    if not (np.isfinite(unit).all() and (unit > 0).all()):
        raise AssertionError("a trade without a positive ATR(14) at its decision bar")
    return tr["pnl"].to_numpy(np.float64) / (float(run.m.k) * unit)


def events_in(ex, bars, start, end) -> int:
    """The script's events (``ex.event_bars``, both sides, before filter and side) at the bars decided inside the
    window [start, end): closing after its start and filling before its end (4.1's candidates). It is the shim's
    ``events`` column (``tradeiq3_market.scores3`` with ``score_inputs(ex)``), whose ``events_per_year`` divides it by
    the window's years (4.6)."""
    ex = _signal(ex)
    a_s, z_s = M.s_of(start), M.s_of(end)
    if len(ex.buy) != len(bars):
        raise ValueError("the bars are not the Exec's")
    eb = ex.event_bars
    tc, jx = np.asarray(bars.tc, np.int64)[eb], np.asarray(bars.ex, np.int64)[eb]
    m1 = np.asarray(bars.m1_t, np.int64)
    fill = np.where(jx < len(m1), m1[np.minimum(jx, len(m1) - 1)], np.iinfo(np.int64).max)
    return int(((tc > a_s) & (fill < z_s)).sum())


def wrong_side_mask(ex) -> Optional[np.ndarray]:
    """
    XAT's wrong-side bars as ONE mask per bar, for the shim's ``ScoreInputs.wrong_side`` (which counts, per trade, the
    mask's bars from its decision bar + 1 by the harness's ``tighten_rows`` rule, as ``wrong_side_bars`` does): at
    each bar the flag of the side a position open there has, which is the side of the latest event before the bar
    (one position at a time; an opposite event always exits), and False on an opposite event's own bar (that bar's
    level would act at the exit's own open, so it is never used whatever its side). With it the shim's count equals
    ``wrong_side_bars`` on every trade of an LS or LO row. None for a row without XAT.
    """
    ex = _signal(ex)
    if ex.wrong_side_long is None and ex.wrong_side_short is None:
        return None
    n = len(ex.buy)
    ev_side = np.where(ex.buy, 1, np.where(ex.sell, -1, 0)).astype(np.int64)
    last = np.maximum.accumulate(np.where(ev_side != 0, np.arange(n), -1)) if n else np.zeros(0, np.int64)
    before = np.concatenate(([-1], last[:-1])) if n else last
    side = np.where(before >= 0, ev_side[np.maximum(before, 0)], 0)
    wl = np.zeros(n, bool) if ex.wrong_side_long is None else np.asarray(ex.wrong_side_long, bool)
    ws = np.zeros(n, bool) if ex.wrong_side_short is None else np.asarray(ex.wrong_side_short, bool)
    m = np.where(side == 1, wl, np.where(side == -1, ws, False))
    m &= ~((ev_side != 0) & (ev_side == -side))
    return _ro(m)


def score_inputs(ex, holes=None):
    """The shim's ``tradeiq3_market.ScoreInputs`` for a SignalExec (4.6): ``events`` = the script's events per bar
    (``ex.buy | ex.sell``, for ``events`` and ``events_per_year``), ``wrong_side`` = ``wrong_side_mask(ex)`` (XAT rows;
    None otherwise) and the data rule's ``holes`` (3.7) as given. Pass it to ``run_variant3(..., inputs=)`` or
    ``scores3(r, inputs=)``. R14 needs nothing more: every entry's decision bar is the harness's ``trades['bar']``,
    where the SignalExec guarantees ATR(14) > 0, and the shim's ``Run3.trades['r14']`` is then finite."""
    from . import tradeiq3_market as S
    ex = _signal(ex)
    return S.ScoreInputs(events=_ro(np.asarray(ex.buy) | np.asarray(ex.sell)), wrong_side=wrong_side_mask(ex),
                         holes=holes)


_AT_OPEN = ("signal", "gap stop", "gap target")       # exits at an M1 bar's open (the harness's REASONS)


def wrong_side_bars(run, ex, bars) -> int:
    """XAT's count (4.5): over the trades of ``run``, the bars b from the entry's decision bar + 1 whose level was not
    used because it lay at or on the wrong side of b's close, and that would otherwise have executed while the
    position was open: b's fill M1 bar (``bars.ex[b]``) before the exit's M1 bar, or at it when the exit is inside
    that M1 bar (a stop, a target or the window's end; the harness's ``tighten_rows`` rule). 0 without XAT."""
    ex = _signal(ex)
    if ex.wrong_side_long is None and ex.wrong_side_short is None:
        return 0
    tr = run.trades
    n = len(bars)
    bx = np.asarray(bars.ex, np.int64)
    cum = {1: None, -1: None}
    for d, w in ((1, ex.wrong_side_long), (-1, ex.wrong_side_short)):
        if w is not None:
            if len(w) != n:
                raise ValueError("the bars are not the Exec's")
            cum[d] = np.concatenate([[0], np.cumsum(np.asarray(w, np.int64))])
    total = 0
    for d, e, x, why in zip(tr["side"].to_numpy(np.int64), tr["bar"].to_numpy(np.int64),
                            tr["exit_ix"].to_numpy(np.int64), tr["reason"].to_numpy(object)):
        c = cum[int(d)]
        if c is None:
            continue
        lo = int(e) + 1
        hi = min(int(np.searchsorted(bx, int(x), side="left" if str(why) in _AT_OPEN else "right")), n)
        if hi > lo:
            total += int(c[hi] - c[lo])
    return total


# ───────────────────────────── the series registry (3.5) ─────────────────────────────

# compute(o, h, l, c, v, t, *, tc, tf, symbol, tick) -> {name: array per bar}: one timeframe's bars
Compute = Callable[..., Mapping[str, np.ndarray]]
# compute_ctx(ctx, tf) -> {name: array per bar of ctx.bars(tf)}: a series that reads several timeframes (FS)
ComputeCtx = Callable[[M.Context, str], Mapping[str, np.ndarray]]


@dataclass(frozen=True, eq=False)
class SeriesSpec:
    """
    One series of the warm-up table (3.5): ``key`` (the table's name; ``reads_of`` and ``tradeiq3_filters.series_of``
    give it), ``tfs`` the timeframes it is read on, ``w`` its W per timeframe (bars of that timeframe that must have
    closed from the symbol's data start to the window's start; None = F, its first valid bar, which ``DATA.md``
    prints), ``merge`` (whether the merge check of Part 2 applies), ``exact`` (the level outputs compared bit for bit:
    finite windows only). Part 3: ``volume`` (it reads volume), ``zero_run`` (the shortest volume window: a run of that
    many zero-volume bars counts), ``day_first`` (the timeframes on which a run holding a day's first bar counts, PS's
    VWAP). ``row``: the table row; ``how``: how W arises. What the merge check compares comes from one of two
    computations, None until the owning module attaches it (``attach``), never both:

    * ``compute(o, h, l, c, v, t, *, tc, tf, symbol, tick)``: the series of one timeframe's bars. Positional: the bid
      OHLC of the series' bars, their volume as the read's source gives it (None for a series that reads none), their
      open times; keywords: their close times ``tc``, the timeframe ``tf`` ('1H', '4H' or '1D'), the market's
      ``symbol`` and its ``tick`` (``ctx.mk.tick``: 10^-digits of its contract, 6.4). A compute that needs none of
      the keywords takes ``**_``. It returns {name: one array per bar}: the discrete values a rule reads (events,
      states, allow flags, exit flags) and the exact levels;
    * ``compute_ctx(ctx, tf)``: a series that reads several timeframes at once (FS: study 2's dashboard reads its
      chart's row and every higher one), on the context, with the same kind of outputs per bar of ``ctx.bars(tf)``.
    """
    key: str
    tfs: Tuple[str, ...]
    w: Mapping[str, Optional[int]]
    merge: bool
    exact: Tuple[str, ...] = ()
    compute: Optional[Compute] = None
    volume: bool = False
    zero_run: int = 0
    day_first: Tuple[str, ...] = ()
    row: str = ""
    how: str = ""
    compute_ctx: Optional[ComputeCtx] = None

    def __post_init__(self) -> None:
        if not self.key or not isinstance(self.key, str):
            raise ValueError("a series key is a non-empty string")
        if self.compute is not None and self.compute_ctx is not None:
            raise ValueError(f"{self.key}: a compute or a compute_ctx, not both")
        tfs = tuple(self.tfs)
        if not tfs or any(t not in TFS for t in tfs) or len(set(tfs)) != len(tfs):
            raise ValueError(f"{self.key}: timeframes among {TFS}")
        if set(self.w) != set(tfs):
            raise ValueError(f"{self.key}: W for exactly the timeframes {tfs}")
        for t, x in self.w.items():
            if x is not None and (not isinstance(x, int) or isinstance(x, bool) or x < 0):
                raise ValueError(f"{self.key} {t}: W is a number of bars (or None for F)")
        if self.volume != (self.zero_run > 0 or bool(self.day_first)):
            raise ValueError(f"{self.key}: a series that reads volume has a zero-volume rule, and only such a series")
        if any(t not in tfs for t in self.day_first):
            raise ValueError(f"{self.key}: day_first timeframes outside its own")
        object.__setattr__(self, "tfs", tfs)
        object.__setattr__(self, "w", dict(self.w))
        object.__setattr__(self, "exact", tuple(self.exact))
        object.__setattr__(self, "day_first", tuple(self.day_first))

    def table(self) -> tuple:
        """The fields the plan fixes (everything but ``compute`` and ``compute_ctx``)."""
        return (self.key, self.tfs, tuple(sorted(self.w.items())), self.merge, self.exact, self.volume,
                self.zero_run, self.day_first, self.row, self.how)


class Read(NamedTuple):
    """A series a row reads: its registry ``key``, the timeframe ``tf`` of its bars, and the volume source ("" for a
    series that reads none, else "auto" = 2.3's: gold tick, BTC Binance; or "tick" = Exness tick volume)."""
    key: str
    tf: str
    volume: str


_REGISTRY: Dict[str, SeriesSpec] = {}


def register(spec: SeriesSpec) -> SeriesSpec:
    """Add a series. A key already registered may be registered again only with the same table fields (a module
    attaching its compute, or a reload); anything else raises."""
    if not isinstance(spec, SeriesSpec):
        raise TypeError("a SeriesSpec")
    old = _REGISTRY.get(spec.key)
    if old is not None and old.table() != spec.table():
        raise ValueError(f"{spec.key}: already registered with other warm-up fields (PREREG 3.5)")
    _REGISTRY[spec.key] = spec
    return spec


def get(key: str) -> SeriesSpec:
    """The registered series ``key`` (KeyError with the known keys otherwise)."""
    if key not in _REGISTRY:
        raise KeyError(f"{key!r}: not a registered series ({', '.join(_REGISTRY)})")
    return _REGISTRY[key]


def all_series() -> Tuple[SeriesSpec, ...]:
    """Every registered series, in registration order (3.5's table first)."""
    return tuple(_REGISTRY.values())


def derive(base_key: str, key: str, compute: Optional[Compute] = None, **changes) -> SeriesSpec:
    """Register ``key`` as another series of ``base_key``'s table row (its W, merge flag, exact levels and
    zero-volume rule unless ``changes`` says otherwise), e.g. ``derive("PS labels", "PS labels (A+ Only)", fn)``.
    The new series has ``compute`` (or ``compute_ctx=`` among the changes), not the base's."""
    changes.setdefault("compute_ctx", None)
    return register(replace(get(base_key), key=key, compute=compute, **changes))


def attach(key: str, compute: Optional[Compute] = None, *, compute_ctx: Optional[ComputeCtx] = None) -> SeriesSpec:
    """Attach the owning module's ``compute`` (a series of one timeframe's bars; the protocol is ``SeriesSpec``'s) or
    ``compute_ctx`` (a series of several timeframes) to a registered series, its table fields unchanged; one of the
    two, which replaces whatever was attached."""
    if (compute is None) == (compute_ctx is None):
        raise ValueError(f"{key}: attach a compute or a compute_ctx, one of them")
    return register(replace(get(key), compute=compute, compute_ctx=compute_ctx))


def unregister(key: str) -> None:
    """Remove a series (for tests that register their own)."""
    _REGISTRY.pop(key, None)


def warmup(read: Read) -> Optional[int]:
    """W of a read (3.5): bars of ``read.tf`` that must close from the data start to a window's start (None: F)."""
    spec = get(read.key)
    if read.tf not in spec.tfs:
        raise ValueError(f"{read.key} is not read on {read.tf} (PREREG 3.5: {', '.join(spec.tfs)})")
    return spec.w[read.tf]


def filter_reads(filt: str, tf: str) -> Tuple[Tuple[str, str], ...]:
    """The (series, timeframe) pairs filter ``filt`` reads on a ``tf`` row: ``tradeiq3_filters.series_of`` (F0 reads
    none)."""
    _member(filt, FILTERS, "filter")
    if filt == "F0":
        return ()
    from . import tradeiq3_filters as F3
    out = []
    for item in F3.series_of(filt, tf):
        key, rtf = (item, tf) if isinstance(item, str) else tuple(item)
        out.append((str(key), str(rtf)))
    return tuple(out)


def reads_of(v: M.Variant) -> Tuple[Read, ...]:
    """
    Every series row ``v`` reads, for the warm-up rule (3.5): ATR(14) of its timeframe (the S2 stop, S0's R and every
    row's R14), the row's signal series (``params['series']``), the filter's series (``filter_reads``) and the exit's
    second series (XAT: "AT", XM2: "study 2's Heikin Ashi"; XTL, XAX, XCOL and XPX read the signal's own), each once,
    in that order. A series that reads volume carries the row's source (``params['volume']``). Raises KeyError for a
    series nobody registered.
    """
    p = v.params
    tf = v.tf
    pairs = [("ATR(14)", tf)] + [(k, tf) for k in p["series"]] + list(filter_reads(p["filter"], tf))
    pairs += [(k, tf) for k in EXIT_SERIES.get(p["exit"], ())]
    out: List[Read] = []
    for key, rtf in pairs:
        spec = get(key)
        if rtf not in spec.tfs:
            raise ValueError(f"{v.id}: {key} is not read on {rtf} (PREREG 3.5)")
        r = Read(key, rtf, str(p.get("volume", "auto")) if spec.volume else "")
        if r not in out:
            out.append(r)
    return tuple(out)


def _read_volume(ctx: M.Context, read: Read) -> np.ndarray:
    """The volume of a read, read-only: "auto" (2.3: gold and the other markets tick volume, BTC Binance) through
    ``tradeiq3_filters.volume``, which refuses any path to BTC's klines but the shim's ``Context3``; "tick" the bars'
    tick volume, a copy."""
    src = read.volume or "auto"
    _member(src, VOLUMES, "volume source")
    if src == "auto":
        from . import tradeiq3_filters as F3
        return F3.volume(ctx, read.tf)
    return _ro(np.array(ctx.volume(read.tf, "tick"), dtype=np.float64))


def series_values(ctx: M.Context, read: Read, start: int = 0) -> Dict[str, np.ndarray]:
    """
    What 3.5's merge check compares for a read, checked: one array per bar, the exact levels among them.

    * A series of one timeframe: ``compute`` on ``ctx.bars(read.tf)`` from bar ``start`` on, with the read's volume
      (``_read_volume``: "auto" 2.3's source, "tick" the tick volume; "" none) and the keywords ``tc``, ``tf``,
      ``symbol`` and ``tick`` (``ctx.mk.tick``). ``start=0`` is run A (from the data start); ``start=k`` is run B
      (3.5 Part 2: from the first bar opening at or after the data start plus the offset), the same bars from bar k on
      as a later data start gives them (study 2's ``tradeiq2_ind_msd.convergence`` slices the same way): its arrays
      have ``len(bars) - k`` values, aligned to ``bars[k:]``.
    * A series of several timeframes (FS): ``compute_ctx(ctx, read.tf)``, only from the context's own start. Its run B
      is a late-start market: ``series_values(S.Context3(cut_market(mk, mk.end_s, start=<run B's first bar open>)),
      read)``, aligned to the full market's bars by open time.
    """
    spec = get(read.key)
    if read.tf not in spec.tfs:
        raise ValueError(f"{read.key} is not read on {read.tf}")
    if read.volume and not spec.volume:
        raise ValueError(f"{read.key} reads no volume")
    b = ctx.bars(read.tf)
    n = len(b)
    if isinstance(start, (bool, np.bool_)) or not isinstance(start, (int, np.integer)) or not 0 <= int(start) < n:
        raise ValueError(f"start {start!r}: the index of a bar of the {n} {read.tf} bars")
    k = int(start)
    if spec.compute_ctx is not None:
        if k:
            raise ValueError(f"{read.key} reads several timeframes: its run B is a late-start market "
                             "(cut_market(mk, mk.end_s, start=...)), not a slice of the bars")
        out = dict(spec.compute_ctx(ctx, read.tf))
    elif spec.compute is None:
        raise ValueError(f"{read.key}: no compute attached yet (the owning rule module attaches it)")
    else:
        v = _read_volume(ctx, read)[k:] if spec.volume else None
        out = dict(spec.compute(b.o[k:], b.h[k:], b.l[k:], b.c[k:], v, b.t[k:], tc=b.tc[k:], tf=read.tf,
                                symbol=str(ctx.symbol), tick=float(ctx.mk.tick)))
    for name, a in out.items():
        if np.asarray(a).shape != (n - k,):
            raise AssertionError(f"{read.key}: {name} has shape {np.asarray(a).shape}, the bars {n - k}")
    missing = set(spec.exact) - set(out)
    if missing:
        raise AssertionError(f"{read.key}: exact levels {sorted(missing)} not among the outputs")
    return out


# the compute functions of the series this module owns or several modules read (all bars 0 .. t only)

def _sides(x, line) -> Dict[str, np.ndarray]:
    x, y = np.asarray(x, np.float64), np.asarray(line, np.float64)
    with np.errstate(invalid="ignore"):
        return {"above": x > y, "below": x < y}


def _c_atr(o, h, l, c, v, t, **_):
    a = X.wilder_atr(h, l, c, ATR_LEN)
    with np.errstate(invalid="ignore"):
        return {"valid": np.isfinite(a) & (a > 0)}


def _direction(trend, line) -> np.ndarray:
    return np.where(np.isfinite(np.asarray(line, np.float64)), np.asarray(trend, np.int64), 0).astype(np.int8)


def _c_st(o, h, l, c, v, t, **_):
    from . import tradeiq3_ind_st as P
    out = P.st(o, h, l, c)
    return {"buy": out["buy"], "sell": out["sell"], "direction": _direction(out["trend"], out["line"])}


def _c_ppst(o, h, l, c, v, t, **_):
    from . import tradeiq3_ind_ppst as P
    out = P.ppst(o, h, l, c)
    return {"buy": out["buy"], "sell": out["sell"], "direction": _direction(out["trend"], out["tsl"])}


def _c_pmax(o, h, l, c, v, t, **_):
    from . import tradeiq3_ind_pmax as P
    out = P.pmax(o, h, l, c)
    return {"buy": out["buy"], "sell": out["sell"], "direction": _direction(out["dir"], out["pmax"]),
            "xpx_long": out["sell_price"], "xpx_short": out["buy_price"]}


def _c_at(o, h, l, c, v, t, **_):
    from . import tradeiq3_ind_at as P
    out = P.at(o, h, l, c, v)
    xl, xs = xax_exits(c, out["at"])
    return {"BUY": out["BUY"], "SELL": out["SELL"], "at": out["at"], "xax_long": np.array(xl),
            "xax_short": np.array(xs)}


def _c_ema200(o, h, l, c, v, t, **_):
    return _sides(c, I.ema(c, 200, seed="first"))


def _c_sma200(o, h, l, c, v, t, **_):
    return _sides(c, I.sma(c, 200))


def _c_adx(o, h, l, c, v, t, **_):
    from . import tradeiq2_ind_coil as COIL
    a = COIL.adx(h, l, c, 14, 14)
    with np.errstate(invalid="ignore"):
        return {"above_20": a > 20.0, "at_least_20": a >= 20.0}


def _c_ema50(o, h, l, c, v, t, **_):
    return _sides(c, I.ema(c, 50, seed="first"))


def _c_ema50_slope(o, h, l, c, v, t, **_):
    e = I.ema(c, 50, seed="first")
    out = _sides(e, I.hist(e, 1))
    return {"rising": out["above"], "falling": out["below"]}


def _c_rsi(o, h, l, c, v, t, **_):
    return _sides(I.rsi(c, 14), 50.0)


def _c_volsma(o, h, l, c, v, t, **_):
    return {"above": _sides(v, I.sma(np.asarray(v, np.float64), 20))["above"]}


def _c_hma200(o, h, l, c, v, t, **_):
    return _sides(c, I.hma(c, 200))


def _c_ribbon(o, h, l, c, v, t, **_):
    from . import tradeiq2_ind_ribbon as RB
    tr = np.asarray(RB.ribbon(o, h, l, c)["trend"], np.float64)
    return {"up": tr == 1.0, "down": tr == -1.0}


def _c_ha(o, h, l, c, v, t, **_):
    from . import tradeiq2_ind_ha as HA
    from . import tradeiq2_rules_ha as H
    out = HA.heikin_ashi(o, h, l, c, **{k: x for k, x in H.HA_PARAMS.items() if k != "series"})
    ev, d = np.asarray(out["ev_ind"], bool), np.asarray(out["dir"])
    return {"tighten_long": ev & (d == 1), "tighten_short": ev & (d == -1)}


def _fs_ready(ctx: M.Context, tf: str) -> np.ndarray:
    """
    Reading 19: per bar of chart ``tf``, True where every row of FS's label (study 2's ``tradeiq2_filters.MSD_ROWS``:
    the chart's own row and every higher one to 1W) has a value at the bar's close: the row's last bar closed by then
    (the chart row: the bar itself; ``htf_at``'s rule, as ``tradeiq2_ind_msd.structure_dashboard`` merges its rows)
    has its structure ready, both sides with two pivots (``high_type`` and ``low_type`` non-zero, as study 2's warm-up
    probe measures it; MSD-P4's "weekly structure first ready"), and so both swings. Once True it stays True; F is
    the first True.
    """
    def make():
        from . import tradeiq2_filters as F2
        from . import tradeiq2_ind_msd as MSD
        tc = np.asarray(ctx.bars(tf).tc, np.int64)
        ok = np.ones(len(tc), bool)
        for r in F2.MSD_ROWS[tf]:
            rb = ctx.bars(r)
            rv = MSD.row_values(rb)
            swing_h, swing_l = (np.asarray(rv[k], np.float64) for k in ("swing_h", "swing_l"))
            swings = np.isfinite(swing_h) & np.isfinite(swing_l)                       # its last pivot high and low
            types = (np.asarray(rv["high_type"]) != 0) & (np.asarray(rv["low_type"]) != 0)    # both structure types
            has = swings & types
            j = np.searchsorted(np.asarray(rb.tc, np.int64), tc, side="right") - 1
            ok &= (j >= 0) & has[np.maximum(j, 0)]
        return _ro(ok)
    return ctx.get(MODULE, tf, {"series": "FS ready"}, make)


def _cc_fs(ctx: M.Context, tf: str) -> Dict[str, np.ndarray]:
    """FS on chart ``tf`` (5.3: study 2's dashboard, ``tradeiq3_filters.allow`` handing it to
    ``tradeiq2_filters.allow``): its allow flags ``long`` (LEAN BULL or better) and ``short`` (LEAN BEAR or worse),
    and ``ready`` (``_fs_ready``)."""
    from . import tradeiq3_filters as F3
    al, ash = F3.allow(ctx, tf, "FS")
    return {"long": np.array(al, bool), "short": np.array(ash, bool), "ready": np.array(_fs_ready(ctx, tf))}


def _table(key, w, merge, row, how, *, tfs=TFS, exact=(), compute=None, zero_run=0, day_first=(),
           compute_ctx=None) -> None:
    ww = {t: (w[t] if isinstance(w, Mapping) else w) for t in tfs}
    register(SeriesSpec(key, tuple(tfs), ww, merge, tuple(exact), compute, zero_run > 0 or bool(day_first),
                        zero_run, tuple(day_first), row, how, compute_ctx))


# PREREG 3.5's table, row by row (W in bars of the series' own timeframe; Part 3's volume windows: 10 VST's centre,
# 14 the MFI, 20 PS's volume mean and VOL; PS's daily VWAP on intraday charts, 1H and 4H)
_table("ATR(14)", 76, False, "ATR(14): the S2 stop, the R of S0 rows, and every row's R14", "Wilder from bar 13, "
       "plus 63", compute=_c_atr)
_table("ST (10, 3)", 53, True, "ST (10, 3): events, direction, bands; also STH, AG-ST, ST-PINE",
       "ATR(10) from bar 9, plus 44", compute=_c_st)
_table("ST-PINE", 53, True, "ST (10, 3): events, direction, bands; also STH, AG-ST, ST-PINE",
       "ATR(10) from bar 9, plus 44")
_table("PPST", 53, True, "PPST: events, trend, bands; also AG-PPST", "ATR(10) from bar 9, plus 44 (the centre's "
       "memory is left to the merge check)", compute=_c_ppst)
_table("PMAX", 53, True, "PMAX: events, direction, bands; also AG-PMAX", "ATR(10) from bar 9, plus 44 (EMA(10): 23)",
       compute=_c_pmax)
_table("RMI", 77, True, "RMI: events, state; RMI-R", "RSI(14) from bar 14, plus 63 (EMA(5): 12)", zero_run=14)
_table("RMI-R", 77, True, "RMI: events, state; RMI-R", "RSI(14) from bar 14, plus 63 (EMA(5): 12)")
_table("PS labels", {"1H": 165, "4H": 267, "1D": 267}, True,
       "PS labels on 1H (Default preset); PS labels on 4H and 1D (Swing preset)",
       "the script's own warm-up (1H 55 x 3; 4H and 1D 89 x 3); every average fits inside it", zero_run=20,
       day_first=("1H", "4H"))
_table("SNP-X", {"1H": 49, "4H": 79, "1D": 79}, False, "SNP-X on 1H; on 4H and 1D", "EMA(21); EMA(34) from bar 0")
_table("SMB", 50, True, "SMB: events, state, levels", "the first confirmable swing (pivots 25 / 25)",
       exact=("tp", "tp1", "tp2", "sl"))
_table("SMB-CH", 51, False, "SMB-CH", "the previous bar's 50-bar channel")
_table("VST", 117, True, "VST and every VS row", "the spec's first bar free of warm-up artefacts; ATR(10): 53",
       zero_run=10)
_table("VS-H", 117, True, "VST and every VS row", "the spec's first bar free of warm-up artefacts; ATR(10): 53 "
       "(VS-H reads hl2, no volume)")
_table("AT", 17, True, "AT: labels, line (AT-C: 18)", "ATR = SMA(14) of TR from bar 14; labels need AT three bars "
       "back", exact=("at",), compute=_c_at, zero_run=14)
_table("AT-C", 18, True, "AT: labels, line (AT-C: 18)", "the Confirmed alarms one bar later", zero_run=14)
_table("AT-R", 77, True, "AT-R", "RSI(14) from bar 14, plus 63")
_table("HMA(200)", 212, False, "HMA(200): HF200", "WMA(200) from bar 199, then WMA(14)", compute=_c_hma200)
_table("EMA(200)", 461, False, "EMA(200): E200, E200-4H, E200-1D", "from bar 0 (first-value seed), plus 461",
       compute=_c_ema200)
_table("SMA(200)", 199, False, "SMA(200): F1, F2-4H, F2-1D", "the window", compute=_c_sma200)
_table("ADX(14, 14)", 90, False, "ADX(14, 14): ADX20, ADX20GE", "ADX from bar 27, plus 63", compute=_c_adx)
_table("EMA(50) of 1D", 116, False, "EMA(50) of 1D: D50, D50B (round 2's DE50)", "from bar 0, plus 116",
       tfs=("1D",), compute=_c_ema50)
_table("the slope of that EMA(50)", 117, False, "the slope of that EMA(50): D50C", "one bar more", tfs=("1D",),
       compute=_c_ema50_slope)
_table("RSI(14)", 77, False, "RSI(14): O50", "from bar 14, plus 63", compute=_c_rsi)
_table("SMA(20) of volume", 20, False, "SMA(20) of volume: VOL", "the window", compute=_c_volsma, zero_run=20)
_table("study 2's ribbon", 76, True, "study 2's ribbon: FR", "its ATR(14); ALMA(34) and stdev(34) from bar 33",
       compute=_c_ribbon)
_table("study 2's dashboard", None, True, "study 2's dashboard: FS", "F: the first bar at which every dashboard row "
       "its label reads has a value (gold: the weekly row, 2017-01-21; BTC: DATA.md)", compute_ctx=_cc_fs)
_table("study 2's Heikin Ashi", 7, True, "study 2's Heikin Ashi: XM2", "the Heikin Ashi open's memory (alpha = 1/2); "
       "the streak state is left to the merge check", compute=_c_ha)


# ───────────────────────────── the truncation test (7.5, item 2) ─────────────────────────────

@dataclass(frozen=True)
class Mismatch:
    """A decision that changed when the bars after ``bar`` were removed: ``what`` (the decision's field) and
    ``detail`` (the first difference). Without values (``truncation_check(..., values=False)``, the real markets)
    ``bar`` is -1 and ``detail`` is ''."""
    bar: int
    what: str
    detail: str


def cut_market(mk: M.TMarket2, end, start=None) -> M.TMarket2:
    """
    ``mk``'s M1 bars in [``start``, ``end``) (UTC seconds or ISO; ``start`` None: from its first bar) as a market of
    ``mk``'s own class (study 2's ``TMarket2`` or the shim's ``TMarket3``, whose constructor applies study 4's load
    guard), its end ``end``. BTC's Binance klines, if ``mk`` holds them, are kept for the hours that start at or after
    ``start`` and end by ``end``, with their record (``klines``, which ``Context3``'s volume requires), so the volume
    of every bar kept is the same. Nothing is loaded: it is a slice of what ``mk`` already holds.

    ``end`` cuts the data for the truncation test (7.5 item 2: the M1 bars before bar t's close). ``start`` makes the
    late-start market of a merge check's run B (3.5 Part 2) for a series of several timeframes (FS):
    ``cut_market(mk, mk.end_s, start=<the open of run B's first bar>)``; with klines it must be an hour's start (a
    bar's open), so that no kline holds volume from before it.
    """
    if not isinstance(mk, M.TMarket2) or mk.cost != 1.0:
        raise TypeError("cut_market takes the market itself (a TMarket2 or TMarket3, not a cost copy)")
    end_s = M.s_of(end)
    start_s = None if start is None else M.s_of(start)
    a = 0 if start_s is None else int(np.searchsorted(mk.t, start_s, side="left"))
    z = int(np.searchsorted(mk.t, end_s, side="left"))
    if z <= a:
        where = "before" if start_s is None else f"from {M.utc(start_s)} to"
        raise ValueError(f"no M1 bar {where} {M.utc(end_s)}")
    kl = getattr(mk, "_binance", None)
    if kl is not None and start_s is not None and start_s % 3600:
        raise ValueError(f"start {M.utc(start_s)}: a late start of a market with klines is an hour's start (a bar's "
                         "open), so that no kline holds volume from before it")
    m1 = {"t": mk.t[a:z].copy(), "o": mk.o[a:z].copy(), "h": mk.h[a:z].copy(), "l": mk.l[a:z].copy(),
          "c": mk.c[a:z].copy(), "spread_mean": mk.sp[a:z].copy(), "n": mk.n[a:z].copy()}
    cut = type(mk)(mk.symbol, m1, end_s)
    if kl is not None:
        kt = np.asarray(kl["t"], np.int64)
        keep = kt + 3600 <= end_s
        if start_s is not None:
            keep &= kt >= start_s
        cut._binance = {k: np.asarray(x)[keep] for k, x in kl.items()}
        if getattr(mk, "klines", None) is not None:
            cut.klines = dict(mk.klines)
    return cut


def _default_context(mk: M.TMarket2) -> M.Context:
    """The shim's ``Context3`` for a ``TMarket3``, else study 2's ``Context``."""
    if type(mk).__name__ == "TMarket3":
        from . import tradeiq3_market as S
        if isinstance(mk, S.TMarket3):
            return S.Context3(mk)
    return M.Context(mk)


_ENTRY_FIELDS = ("bar", "side", "stop_level", "stop_dist", "target_level", "target_dist", "target_r", "be_r", "risk",
                 "tag", "close_gap")
_LEG_FIELDS = ("target_level", "target_dist", "target_r", "buy_target", "sell_target", "be_r")
_BAR_FIELDS = ("exit_long", "exit_short", "tighten_long", "tighten_short", "tighten_be")


def _upto(a, t: int):
    if a is None:
        return None
    return np.asarray(a)[:t + 1].copy()


def decisions(ex, upto: int) -> Dict[str, object]:
    """
    Every decision of ``ex`` taken at the close of a bar at or before ``upto``, by name: an EVENTS Exec's entries
    decided by then (every field; an own exit bar later than ``upto`` reads -1, not yet decided) and its legs'
    per-entry values, an orders table likewise, a STATE Exec's state and stop, the per-bar exit masks and tightenings,
    lanes one by one, and a SignalExec's ATR(14), events, wrong-side flags and dropped candidates. A mapping of
    per-bar arrays is cut at ``upto``. Stop-order fill masks (per M1 bar) are not compared (no study 4 row has one).
    """
    t = int(upto)
    rec: Dict[str, object] = {}
    if isinstance(ex, Mapping):
        for k, x in ex.items():
            rec[str(k)] = _upto(x, t)
        return rec
    if not isinstance(ex, M.Exec):
        raise TypeError("an Exec or a mapping of per-bar arrays")
    if ex.kind == "lanes":
        for q, lane in enumerate(ex.lanes):
            rec.update({f"lane{q}.{k}": x for k, x in decisions(lane, t).items()})
        return rec
    if ex.state is not None:
        rec["state"] = _upto(ex.state, t)
        rec["stop"] = _upto(ex.stop, t)
    for name, table in (("entries", ex.entries), ("orders", ex.orders)):
        if table is None:
            continue
        m = np.asarray(table.bar) <= t
        for f in table.__dataclass_fields__:
            col = np.asarray(getattr(table, f))[m]
            if f == "exit_bar":
                col = np.where(col <= t, col, -1)
            rec[f"{name}.{f}"] = col
        for q, g in enumerate(ex.legs):
            rec[f"leg{q}.weight"] = float(g.weight)
            rec[f"leg{q}.no_target"] = bool(g.no_target)
            for f in _LEG_FIELDS:
                x = getattr(g, f)
                if x is None:
                    rec[f"leg{q}.{f}"] = None
                else:
                    a = np.asarray(x, np.float64)
                    rec[f"leg{q}.{f}"] = float(a) if a.ndim == 0 else a[m]
    for f in _BAR_FIELDS:
        rec[f] = _upto(getattr(ex, f), t)
    if isinstance(ex, SignalExec):
        for f in ("atr14", "buy", "sell", "wrong_side_long", "wrong_side_short"):
            rec[f] = _upto(getattr(ex, f), t)
        for k, bars_ in ex.dropped.items():
            bb = np.asarray(bars_, np.int64)
            rec[f"dropped.{k}"] = bb[bb <= t]
    return rec


def _same(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (bool, int, float, str)) or isinstance(b, (bool, int, float, str)):
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return True
        return a == b
    x, y = np.asarray(a), np.asarray(b)
    if x.shape != y.shape:
        return False
    if x.dtype.kind == "f" or y.dtype.kind == "f":
        return bool(np.array_equal(x.astype(np.float64), y.astype(np.float64), equal_nan=True))
    return bool(np.array_equal(x, y))


def _diff(a, b) -> str:
    if a is None or b is None or np.ndim(a) == 0 or np.ndim(b) == 0:
        return f"full {a!r} / cut {b!r}"
    x, y = np.asarray(a), np.asarray(b)
    if x.shape != y.shape:
        return f"full {x.shape[0] if x.ndim else x} values / cut {y.shape[0] if y.ndim else y} values"
    if x.dtype.kind == "f" or y.dtype.kind == "f":
        x, y = x.astype(np.float64), y.astype(np.float64)
        bad = ~((x == y) | (np.isnan(x) & np.isnan(y)))
    else:
        bad = x != y
    i = int(np.flatnonzero(bad)[0])
    return f"element {i}: full {x[i]!r} / cut {y[i]!r}"


def _decision_pools(ex, n: int) -> Tuple[np.ndarray, np.ndarray]:
    """The bars where an Exec decides something, in two pools: (events, entries, exit masks and state changes;
    tightening levels). A line used as a trail has a level on nearly every bar, so it gets a pool of its own and
    cannot crowd the entries out of the sample. A mapping's arrays all go to the first pool."""
    ev: List[np.ndarray] = []
    tg: List[np.ndarray] = []
    if isinstance(ex, Mapping):
        for x in ex.values():
            a = np.asarray(x)
            if a.shape == (n,):
                ev.append(np.flatnonzero(a != 0) if a.dtype.kind in "biu" else np.flatnonzero(np.isfinite(a)))
    else:
        for x in (ex.lanes if ex.kind == "lanes" else (ex,)):
            if x.entries is not None:
                ev.append(np.asarray(x.entries.bar, np.int64))
            if x.orders is not None:
                ev.append(np.asarray(x.orders.bar, np.int64))
            if x.state is not None:
                s = np.asarray(x.state)
                ev.append(np.flatnonzero(np.diff(s, prepend=s[:1]) != 0))
            for f in ("exit_long", "exit_short"):
                if getattr(x, f) is not None:
                    ev.append(np.flatnonzero(np.asarray(getattr(x, f), bool)))
            for f in ("tighten_long", "tighten_short"):
                if getattr(x, f) is not None:
                    tg.append(np.flatnonzero(np.isfinite(np.asarray(getattr(x, f), np.float64))))
            if isinstance(x, SignalExec):
                ev.append(x.event_bars)

    def pool(parts: List[np.ndarray]) -> np.ndarray:
        if not parts:
            return np.zeros(0, np.int64)
        out = np.unique(np.concatenate(parts).astype(np.int64))
        return out[(out >= 0) & (out < n)]
    return pool(ev), pool(tg)


def truncation_check(mk: M.TMarket2, build: Callable[[M.Context], object], tf: Optional[str] = None, *,
                     at: Optional[Sequence[int]] = None, samples: int = 8, seed: int = 20261128,
                     context: Optional[Callable[[M.TMarket2], M.Context]] = None,
                     warmup: int = 0, skip=None, values: bool = True) -> List[Mismatch]:
    """
    7.5 item 2: the decisions of ``build`` at bar t are unchanged when the bars after t are removed. ``build(ctx)``
    returns the rule's Exec (or a mapping of per-bar arrays) on ``context(mk)`` (default: the shim's ``Context3`` for
    a ``TMarket3``, study 2's ``Context`` otherwise); it is built once on the whole market and once on each cut
    market (``cut_market`` at the close of bar t of ``tf``, the Exec's timeframe by default), and
    ``decisions(full, t)`` must equal ``decisions(cut, t)``. The bars t are ``at``, or complete bars (from ``warmup``
    on, the last bar excepted) drawn with ``numpy.random.default_rng(seed)``: ``samples`` among the full Exec's event,
    entry and exit bars, ``samples`` among its tightening bars and ``samples`` among all bars. Returns every mismatch
    (empty: causal at those bars); the bars of the cut market must equal the full market's up to t.

    * ``skip``: a bool per bar of ``tf`` (the full market's): bars never used as t, sampled or in ``at``. For FS rows
      on a market with weekends (gold's), ``skip=fs_calendar_bars(ctx, tf)``: there FS takes the trading schedule as
      known, which no cut market can (reading 17); every other bar is checked as usual. A 24/7 market (BTC's) has no
      such bar.
    * ``values=False`` (the real markets; 7.5 item 2's "sampled bars of the real ones", run through the memory lock
      ``heavy.sh``): the result holds one ``Mismatch(-1, field, '')`` per field that changed, sorted, with no bar, no
      value and no count of bars, because a test that reads bars outside ``dv`` prints only whether it passed (3.4;
      11 item 9). Use ``assert_causal(..., values=False)``, which prints only that the check failed.
    """
    make = _default_context if context is None else context
    ctx = make(mk)
    full = build(ctx)
    if tf is None:
        if not isinstance(full, M.Exec):
            raise ValueError("tf is needed when build returns arrays")
        tf = full.tf
    bars = ctx.bars(tf)
    n = len(bars)
    skipped = np.zeros(n, bool) if skip is None else _mask(skip, n, "skip")
    if at is None:
        ok = np.flatnonzero(np.asarray(bars.complete, bool) & ~skipped)
        ok = ok[(ok >= int(warmup)) & (ok < n - 1)]
        rng = np.random.default_rng(seed)
        pick = []
        for p in (*_decision_pools(full, n), ok):
            p = np.intersect1d(p, ok)
            if len(p):
                pick.append(rng.choice(p, size=min(samples, len(p)), replace=False))
        ts = np.unique(np.concatenate(pick)).astype(np.int64) if pick else np.zeros(0, np.int64)
    else:
        ts = np.unique(np.asarray(at, np.int64))
        if len(ts) and (ts.min() < 0 or ts.max() >= n):
            raise ValueError("a bar to check is outside the bars")
        ts = ts[~skipped[ts]]
    out: List[Mismatch] = []
    for t in ts.tolist():
        cut = cut_market(mk, int(bars.tc[t]))
        cctx = make(cut)
        cb = cctx.bars(tf)
        if len(cb) < t + 1 or not (np.array_equal(cb.t[:t + 1], bars.t[:t + 1])
                                   and np.array_equal(cb.tc[:t + 1], bars.tc[:t + 1])):
            out.append(Mismatch(t, "bars", "the cut market's bars differ from the full market's up to t"))
            continue
        a, z = decisions(full, t), decisions(build(cctx), t)
        for k in sorted(set(a) | set(z)):
            if not _same(a.get(k), z.get(k)):
                out.append(Mismatch(t, k, _diff(a.get(k), z.get(k)) if values else ""))
    if not values:
        return [Mismatch(-1, what, "") for what in sorted({m.what for m in out})]
    return out


def assert_causal(mk: M.TMarket2, build: Callable[[M.Context], object], tf: Optional[str] = None, *,
                  values: bool = True, **kw) -> None:
    """``truncation_check`` that raises AssertionError listing the first mismatches; with ``values=False`` (the real
    markets) it says only that the check failed (3.4; 11 item 9)."""
    bad = truncation_check(mk, build, tf, values=values, **kw)
    if bad and not values:
        raise AssertionError("decisions change when later bars are removed (PREREG 7.5 item 2); with values=False "
                             "nothing more is printed (PREREG 3.4, 11 item 9)")
    if bad:
        lines = "\n".join(f"  bar {m.bar}: {m.what}: {m.detail}" for m in bad[:10])
        raise AssertionError(f"{len(bad)} decisions change when later bars are removed (PREREG 7.5 item 2):\n{lines}")


def fs_calendar_bars(ctx: M.Context, tf: str) -> np.ndarray:
    """
    Reading 17: the bars of ``tf`` at whose close FS reads a week (study 2's weekly row, ``ctx.bars("1W")``) that has
    closed with its last 1D bar but not yet reached its ISO end (the next Monday 00:00 UTC). On gold: the bar that
    closes with Friday's 1D bar (Saturday 00:00) and, in a week whose Friday is short or missing, every bar from the
    last full day's close to the weekend. A market cut at such a bar's close builds that week as forming until its
    ISO end (``tradeiq2_market.TMarket2._weeks``; study 2's DEVIATIONS 1), so it reads the week before and FS there can
    differ from the full market's; a cut at any other bar reads the same week (``tradeiq3_filters.fs_week``). On BTC,
    whose weeks close at their ISO end: none. A read-only bool per bar.
    """
    from . import tradeiq3_filters as F3
    j = np.asarray(F3.fs_week(ctx, tf), np.int64)
    week_tc = np.asarray(ctx.bars("1W").tc, np.int64)
    if len(week_tc) == 0:
        return _ro(np.zeros(len(j), bool))
    iso_week = ((week_tc - 1) // DAY + 3) // 7                  # epoch day 0 is a Thursday: weeks from Mondays
    iso_end = (iso_week * 7 - 3) * DAY + 7 * DAY
    tc = np.asarray(ctx.bars(tf).tc, np.int64)
    return _ro((j >= 0) & (tc < iso_end[np.maximum(j, 0)]))


# ───────────────────────────── the tokens in words (FINALISTS.md) ─────────────────────────────

SIDE_WORDS: Dict[str, str] = {
    "LS": ("a buy event opens a long and a sell event a short; the opposite event closes the open trade at the next M1 "
           "open whatever the filter says, and reverses it at that open when its own entry is allowed"),
    "LO": "a buy event opens a long; a sell event only closes it, at the next M1 open (long only)",
}
EXIT_WORDS: Dict[str, str] = {
    "X0": "no target: out at the stop or at the opposite event",
    "XT2": "a target at 2 x the initial risk from the fill, else out at the stop or the opposite event",
    "XT3": "a target at 3 x the initial risk from the fill, else out at the stop or the opposite event",
    "XBE": ("the stop moves to the fill (break-even) once price has gone 1 x the initial risk in favour, from the next "
            "M1 bar; else out at the stop or the opposite event"),
    "XTL": ("the script's own line as a trailing stop: the line at the close of each bar from the bar after the "
            "entry's decision bar tightens the stop from the next M1 open, and a line already crossed at that open is "
            "a market exit there; also out at the opposite event"),
    "XAT": ("the AlphaTrend line of the same timeframe as a trailing stop (from the bar after the entry's decision "
            "bar, applied at the next M1 open; a line already crossed there is a market exit), a level at or on the "
            "wrong side of its own bar's close not used; also out at the opposite event"),
    "XAX": ("also out at the close of the first bar after the entry's decision bar that closes below the AlphaTrend "
            "line (a long) or above it (a short), filled at the next M1 open; else the stop or the opposite event"),
    "XCOL": ("also out at the close of the first bar whose AI colour state is not the trade's side (neutral or "
             "opposite), filled at the next M1 open; else the stop or the opposite triangle"),
    "XPX": ("also out at the close of a bar on which hl2 crosses PMax against the trade, filled at the next M1 open; "
            "else the stop or the opposite event"),
    "XM2": ("study 2's Heikin Ashi M2 overlay: at an INDECISION candle right after 2 or more STRONG candles of a "
            "streak of the position's colour, the stop moves to the tighter of break-even and that bar's low (a "
            "short: its high), from the next M1 open; also out at the opposite event"),
    "XP": ("the script's own trade plan: its absolute target levels (and its step stops where it has them); also out "
           "at the opposite event"),
}
S0_EXIT_WORDS: Dict[str, str] = {   # PREREG 4.5 'S0 | no stop'; 4.2 steps 4-5; 4.1 and 3.7 window edges
    "X0": ("no target and no stop: out only at the opposite event, or, still open at the end of the window (of each "
           "of its runs, PREREG 3.7), at its last M1 close"),
}
STOP_WORDS: Dict[str, str] = {
    "S2": "2 x ATR(14) of the signal timeframe at the decision bar, set from the fill (1R)",
    "SA": "2 x the script's own ATR at the decision bar, set from the fill (1R; a sensitivity)",
    "S0": "no stop (R measured on 2 x ATR(14) at the decision bar)",
    "SP": "the plan's absolute stop level (R measured on its distance from the fill)",
}
FILTER_WORDS: Dict[str, str] = {
    "F0": "no filter",
    "E200": "a long only while the close is above the EMA(200) of the close (same timeframe), a short only below",
    "E200-4H": "a long only while the last closed 4H bar closed above its own EMA(200), a short only below",
    "E200-1D": "a long only while the last closed 1D bar closed above its own EMA(200), a short only below",
    "F1": "a long only while the close is above the SMA(200) of the close (same timeframe), a short only below",
    "F2-4H": "a long only while the last closed 4H bar closed above its own SMA(200), a short only below",
    "F2-1D": "a long only while the last closed 1D bar closed above its own SMA(200), a short only below",
    "ADX20": "either side only while ADX(14, 14) is above 20",
    "ADX20GE": "either side only while ADX(14, 14) is at or above 20",
    "D50": ("a long only while the decision close is above the EMA(50) of the last closed 1D bar, a short only "
            "below"),
    "D50B": "a long only while the last closed 1D bar closed above its own EMA(50), a short only below",
    "D50C": ("a long only while the EMA(50) of the last closed 1D bar is above that of the 1D bar before it, a short "
             "only below"),
    "STH": ("a long only while the Supertrend (10, 3) direction of the last closed higher bar (4H for 1H rows, 1D "
            "for 4H rows) is up, a short only while it is down"),
    "VOL": "either side only while the bar's volume is above the SMA(20) of volume, the bar included",
    "O50": "a long only while RSI(14) of the close is above 50, a short only below",
    "HF200": "a long only while the close is above the HMA(200) of the close (same timeframe), a short only below",
    "AG-PPST": "a long only while Pivot Point SuperTrend's direction (same timeframe) is up, a short only while down",
    "AG-PMAX": "a long only while Profit Maximizer's direction (same timeframe) is up, a short only while down",
    "AG-ST": "a long only while Supertrend (10, 3)'s direction (same timeframe) is up, a short only while down",
    "FS": ("study 2's Market Structure Dashboard bias at LEAN BULL or better for a long, LEAN BEAR or worse for a "
           "short"),
    "FR": ("study 2's Trend Target Ribbon trend of the higher timeframe (1H rows: the last closed 4H bar; 4H rows: the "
           "last closed 1D bar; 1D rows: the bar itself) on the trade's side"),
}
STATUS_WORDS: Dict[str, str] = {
    "eligible": "eligible (selectable if examinable on every required window, PREREG 7.2)",
    "sensitivity": "a sensitivity: scored and reported, never selected",
    "not eligible": "not eligible: scored and reported, never selected",
    "VST information": "VST information: ranked for the VST information champion, never a finalist (the licence)",
    "claim-market information": "claim-market information: scored for the claims only",
    "transfer information": ("transfer information: a frozen champion run unchanged on a transfer market, "
                             "information-weighted (PREREG 7.10)"),
}
_WORDS = {"side": SIDE_WORDS, "exit": EXIT_WORDS, "stop": STOP_WORDS, "filter": FILTER_WORDS, "status": STATUS_WORDS}


def words(kind: str, token: str) -> str:
    """The words of one token: ``kind`` is 'side', 'exit', 'stop', 'filter' or 'status'."""
    table = _WORDS.get(kind)
    if table is None:
        raise ValueError(f"{kind}: one of {', '.join(_WORDS)}")
    if token not in table:
        raise ValueError(f"{token}: not a {kind} token ({', '.join(table)})")
    return table[token]


def exit_words(exit: str, stop: str) -> str:
    """The exit part of a row's words: the exit token's (``EXIT_WORDS``), or on an S0 row, which has no stop (4.5),
    its S0 form (``S0_EXIT_WORDS``; the plan pairs S0 with X0 only)."""
    words("stop", stop)
    if stop == "S0":
        if exit not in S0_EXIT_WORDS:
            words("exit", exit)
            raise ValueError(f"{exit} with S0: not a row of the plan (PREREG 4.5)")
        return S0_EXIT_WORDS[exit]
    return words("exit", exit)


def describe_row(v: M.Variant, signal: str) -> str:
    """The row in words (FINALISTS.md): ``signal`` (the module's words for its events) on the row's bars, then the
    side, the execution, the stop, the exit (``exit_words``: an S0 row has no stop) and the filter of the row's
    tokens."""
    p = v.params
    filt = words("filter", p["filter"])
    filt = filt if p["filter"] == "F0" else f"{filt}, read at the entry's decision close (it never closes a trade)"
    after = ("" if p["stop"] == "S0" else
             ", and after a stop or a target the row waits for the next event of either side")      # S0: neither
    return (f"{signal}, on {v.tf} bars of the bid (UTC): {words('side', p['side'])}. Every decision is taken at a "
            "bar's close and filled at the open of the next M1 bar (a buy at the ask, a sell at the bid); one position "
            f"at a time: an event of the open trade's side is ignored{after}. Stop: {words('stop', p['stop'])}. "
            f"Exit: {exit_words(p['exit'], p['stop'])}. Filter: {filt}. An event whose ATR(14) is missing or not above "
            "0 opens nothing")
