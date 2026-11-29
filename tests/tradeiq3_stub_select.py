"""
Stub rule modules for ``tests/test_tradeiq3_select.py`` (study 4's ``select`` and ``freeze``,
``backtesting/research/tradeiq3_select.py``): the stubs of ``tests/tradeiq3_stub_rules.py`` (seeded events through
the plan's protocol; NOT study 4 rules, and none of the plan's signals is coded), unchanged, and per gold and BTC two
more rows whose events are another row's, so that their trades repeat it (the duplicate rule, logged in DEVIATIONS.md
before ``run``):

* ``ST-PINE|4H|LS|F0|X0|S2`` trades the seeded events of ``ST|4H|LS|F0|X0|S2`` (the module's next row: ST's table);
* ``SNP-A|4H|LS|F0|X0|S2`` trades PEEK1's events (``SNP|4H|LS|F0|X0|S2``, the one-bar peek) and is listed BEFORE it in
  the module's rows: the main rule's row stays the original ("the main rule first").

The markets are the shared stubs' (synthetic, 30-minute bars from 2020-12-01 to 2026-11-13; ``LOADER``) and no holes
are given (``HOLES``). ``write_data_files`` writes, for a stub grid, the two files of DATA.md part 2 the selection
reads (``data_rows.csv`` and ``data_status.csv``, in ``tradeiq3_data``'s layout, the statuses by its own
``row_status``), every row examinable on every window unless a test names it otherwise: no market is read for them.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Mapping, Optional, Tuple

import pandas as pd

from backtesting.research import tradeiq3 as D
from backtesting.research import tradeiq3_data as DATA
from backtesting.research import tradeiq3_market as S
from backtesting.research import tradeiq3_rules_common as C

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_stub_rules as STUB  # noqa: E402

GOLD, BTC, FX = STUB.GOLD, STUB.BTC, STUB.FX


def _row(symbol, tf, module, rule, side="LS", filt="F0", exit="X0", stop="S2", **kw):
    return C.variant(symbol, tf, module, rule, side, filt, exit, stop, **kw)


# the rows whose events are another row's: {their id: the id whose events they trade}
PINE = {s: _row(s, "4H", "st", "ST-PINE").id for s in S.SYMBOLS}
SNP_A = {s: _row(s, "4H", "ps", "SNP-A").id for s in S.SYMBOLS}
COPIES = {**{PINE[s]: STUB._vid(s, "4H", "ST", "ST") for s in S.SYMBOLS},
          **{SNP_A[s]: STUB.PEEK1[s] for s in S.SYMBOLS}}


def _rows(symbol: str, key: str):
    base = list(STUB._rows(symbol, key))
    if symbol not in S.SYMBOLS:
        return base
    if key == "st":
        return base + [_row(symbol, "4H", "st", "ST-PINE")]
    if key == "ps":
        return [_row(symbol, "4H", "ps", "SNP-A")] + base                 # before the main rule's row
    return base


def build(v, ctx):
    """The shared stubs' Exec, or, for the two copies, the protocol on the events of the row they copy."""
    src = COPIES.get(v.id)
    if src is None:
        return STUB.build(v, ctx)
    if src in STUB.PEEK1.values():
        buy, sell = STUB.peek_events(ctx, v.tf, src, 1)
    else:
        buy, sell = STUB.seeded_events(ctx, v.tf, src, STUB.P_EVENT[v.tf])
    return C.exec_of(ctx, v, buy, sell)


def _module(key: str) -> SimpleNamespace:
    return SimpleNamespace(variants=lambda symbol: _rows(symbol, key), build=build, describe=STUB.describe,
                           warm=STUB.warm, __file__=__file__)


MODULES = {k: _module(k) for k in D.MODULE_KEYS}
EXTRA = {("st", "eligible"): 1, ("ps", "eligible"): 1}
TABLE = tuple((m, f, st, g + EXTRA.get((m, st), 0), b + EXTRA.get((m, st), 0), w) for m, f, st, g, b, w in STUB.TABLE)
COUNTS = D.counts_of(TABLE, STUB.CLAIM_TABLE, claim_symbols=(FX,))
LOADER = STUB.LOADER
HOLES = None
N_SYMBOL = sum(r[3] for r in TABLE)
N_ROWS = 2 * N_SYMBOL + 2

# the windows DATA.md part 2 decides per symbol before both freezes (tradeiq3_data's reading 12)
WINDOWS_OF = {GOLD: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e2", "e0"),
              BTC: ("d", "v", "dv", "cw", "cw-a", "cw-b", "e1", "e0"), FX: ("cw", "cw-a", "cw-b", "e1")}
ROW_COLUMNS = ("symbol", "vid", "module", "family", "script", "status", "matched_id", "window", "examinable",
               "reason", "word", "detail")


def _text(df: pd.DataFrame) -> pd.DataFrame:
    return df.astype(object).where(pd.notna(df), "").astype(str)


def write_data_files(study_dir: Path, grid: pd.DataFrame,
                     not_examinable: Optional[Mapping[str, Tuple[str, str]]] = None,
                     data_unranked: Optional[Mapping[str, str]] = None) -> pd.DataFrame:
    """data_rows.csv and data_status.csv for ``grid`` (tradeiq3_data's layout and its ``row_status``): every row
    examinable on every window of its symbol, except ``not_examinable`` {vid: (window, reason)} and
    ``data_unranked`` {vid: one of d, v, dv, not examinable (data) there}. Returns the statuses."""
    ne, nr = dict(not_examinable or {}), dict(data_unranked or {})
    rows = []
    for r in grid.itertuples(index=False):
        for w in WINDOWS_OF[r.symbol]:
            ok, reason = True, ""
            if r.vid in ne and ne[r.vid][0] == w:
                ok, reason = False, ne[r.vid][1]
            if nr.get(r.vid) == w:
                ok, reason = False, "data"
            rows.append({"symbol": r.symbol, "vid": r.vid, "module": r.module, "family": r.family,
                         "script": r.script, "status": r.status, "matched_id": r.matched, "window": w,
                         "examinable": ok, "reason": reason, "word": "" if ok else f"not examinable ({reason})",
                         "detail": ""})
    text = _text(pd.DataFrame(rows, columns=list(ROW_COLUMNS)))
    Path(study_dir).mkdir(parents=True, exist_ok=True)
    text.to_csv(Path(study_dir) / DATA.FILES["rows"], index=False)
    st = _text(DATA.row_status(text))
    st.to_csv(Path(study_dir) / DATA.FILES["status"], index=False)
    return st
