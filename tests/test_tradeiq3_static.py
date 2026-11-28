"""
Study 4's static scan (PREREG 3.3, "no way around the guard"; 4.1, the shim's allow-list).

Every study 4 module and test is parsed with Python's ``ast``, never imported: ``backtesting/research/tradeiq3*.py``
(the shim, the filters, the ports, the rule modules, the driver ``tradeiq3.py``, the claim extras and the placebo),
``tests/test_tradeiq3_*.py`` and ``tests/tradeiq3_*.py``. (The frozen modules are imported, only to tell their own
classes and containers from the libraries they import.) A name reached through another module's imports counts as
the name itself, whether that module is study 4's (``tradeiq3_market.M.run_exec``) or a frozen one
(``tradeiq2_rules_ha.T1.run_symbol``, ``tradeiq2_market.TM.load``). Outside the shim (``tradeiq3_market.py``) none of
them:

1. imports or references a loader or a scorer of ``tradeiq_market``, ``tradeiq2_market``, ``external`` or ``store``
   (PREREG 3.3's list: load, load_market, store.load_m1, load_binance, binance_volume, run, run_exec, run_variant,
   Context.run, metrics, scores, account_curve, unit_curve, buy_and_hold, external.run_path, external.account, and
   their siblings that load or score the same way, their command lines ``main`` and the data folders
   ``store.DEFAULT_STORE_DIR``, ``store.DEFAULT_RAW_DIR`` and ``tradeiq_market.BINANCE_DIR``), a private name of
   theirs (their engines' unguarded internals; ``PRIVATE_OK`` lists the pure ones study 4 may call), anything of
   ``balke`` (the shim's alone), or any name on the shim's allow-list (its docstring); nor a private helper of the
   shim (``tradeiq3_market._<name>``; the shim's own test excepted). Every other module of the repository is closed
   by default: only the names of ``OTHER_ALLOW`` may be used, except in the modules of ``PURE`` (indicators, filters
   and rule builders), which the scan itself checks to load and score nothing (``test_the_pure_modules...``);
2. calls ``run`` on study 2's ``Context``: on an instance of it or of a subclass that keeps its ``run`` (this file's or
   another study 4 file's, read by parsing it), through a name, a container, a parameter annotated with it or handed
   one at a call site, an attribute it was stored in, a function that returns one, ``super(...)`` with or without
   arguments that resolves to it (``super(Context3, ctx).run`` included), ``getattr`` or the unbound ``C.run``;
3. assigns to a module attribute of studies 1-3, ``external`` or any other module of the repository that is not study
   4's: ``M.X = ...``, ``M.X[...] = ...``, ``M.X += ...``, ``del M.X``, ``setattr(M, ...)``, ``monkeypatch.setattr(M,
   ...)`` or its string form, ``monkeypatch.setitem(M.X, ...)``, a mutating method of a module-level container, a
   class or function of theirs edited through ``setattr``, ``sys.modules`` entries of theirs, and the same through a
   local name bound to their container (``d = M.DATA_END; d[...] = ...``). The shim's state is guarded the same way:
   nothing of ``tradeiq3_market`` is assigned, deleted, set or mutated from any study 4 file, except
   ``monkeypatch.setattr(T3, 'STUDY_DIR' | 'ROUND2_DIR', ...)`` in a test (the folders the guard reads), and inside
   the shim no function rebinds (``global``) or mutates its module-level state;
4. reaches them dynamically: ``getattr`` of a guarded module or attribute (a forbidden or a computed name), ``vars``
   or ``__dict__`` of a frozen module or of anything in it (or of the shim), ``importlib.import_module`` /
   ``__import__`` of a frozen module that is not pure, ``exec`` / ``eval`` / ``compile``, a star import,
   ``sys.modules.update`` / ``clear`` / ``popitem``. A literal ``importlib.import_module`` of a study 4 module
   resolves to it, directly or through a function of the file that returns it (``S = _shim()``), and is checked as
   that module. A computed module name (the driver finds its rule modules by key) cannot be checked, nor a computed
   ``sys.modules`` key.

The shim itself may call only what its allow-list names, every entry of the list is used, and rule 3 binds it too
("no monkeypatching", 4.1). The one exception is the shim's equivalence test (4.1): inside
``tests/test_tradeiq3_market.py``'s functions named ``test_equivalence*`` and ``_equiv*`` study 2's six scorers may be
called, and every date those functions name lies in [2021-01-01, 2024-01-01]. The port drafts (3.3's last item) load
their bars with study 2's ``load(symbol, end="2026-11-13")``: that one call, with an end at or before the instant
2026-11-13 00:00 UTC (a string literal, or a module-level constant bound once), is tolerated in
``tests/test_tradeiq3_ind_<key>*.py`` until the key's reconciliation test uses ``load3``; from then on it is a
violation like any other, and the pending drafts are reported (a skip with their list) until they switch.
"""

from __future__ import annotations

import ast
import importlib
import inspect
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

import pytest

from backtesting.data import store as STORE

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "backtesting" / "research"
TESTS = ROOT / "tests"
SHIM = RESEARCH / "tradeiq3_market.py"
SHIM_TEST = TESTS / "test_tradeiq3_market.py"
SHIM_MODULE = "backtesting.research.tradeiq3_market"

TM_ = "backtesting.research.tradeiq_market"
M_ = "backtesting.research.tradeiq2_market"
X_ = "backtesting.research.external"
ST_ = "backtesting.data.store"
B_ = "backtesting.research.balke"
SHORT = {TM_: "tradeiq_market", M_: "tradeiq2_market", X_: "external", ST_: "store", B_: "balke"}
LONG = {v: k for k, v in SHORT.items()}

# PREREG 3.3's loaders and scorers, per module where they exist, with their siblings that load or score the same way,
# their command lines and the folders that hold the data
FORBIDDEN = {
    TM_: {"load", "load_binance", "binance_volume", "binance_check", "read_klines", "run", "metrics", "account_curve",
          "unit_curve", "buy_and_hold", "weekly_pnl", "quarter_pnl", "eq_at", "profile", "main", "BINANCE_DIR"},
    M_: {"load", "load_binance_5m", "binance_volume", "binance_volume_5m", "binance_check_5m", "run_exec",
         "run_variant", "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold", "r_stats", "Context.run",
         "main"},
    X_: {"load_market", "run_path", "account", "run_target", "metrics", "run", "evaluate", "fresh_quarters",
         "engine_v3lite", "main"},
    ST_: {"load_m1", "load_ticks", "load_sec", "build_month", "build_range", "parse_month_zip", "month_dir",
          "DEFAULT_STORE_DIR", "DEFAULT_RAW_DIR"},
    B_: {"load", "run", "every_signal", "multi_account", "main"},
}
# the unguarded internals of their engines and loaders (every private name of theirs is closed to study 4 code
# outside the shim anyway, PRIVATE_OK aside; the shim's allow-list adds the ones it calls)
INTERNALS = {
    TM_: {"_window_ix", "_unit_marks", "_trades", "_stop_slippage", "_csv_of", "_binance_files"},
    M_: {"_window", "_run_single", "_Sim", "_marks", "_sum_marks", "_combine_legs", "_flat_trades", "_state_entries",
         "_NoSinglePath", "_binance_files_5m"},
    X_: {"_path_kernel", "_account_kernel", "_target_kernel", "_run"},
    ST_: {"_load", "_root"},
    B_: {"_multi_kernel"},
}
PRIVATE_OK = {X_: {"_supertrend"}}             # pure indicator kernels the port tests check against
CLOSED = {B_}                                  # balke: nothing of it outside the shim
# the frozen modules study 4 code may use freely: indicators, filters and rule builders that load and score nothing
# (the scan checks each of them: test_the_pure_modules_load_and_score_nothing)
PURE = {"backtesting", "backtesting.research", "backtesting.data", "backtesting.config",
        "backtesting.research.tradeiq_ind", "backtesting.research.tradeiq2_filters",
        *(f"backtesting.research.tradeiq2_ind_{k}" for k in ("coil", "ha", "msd", "orb", "patterns", "ribbon",
                                                             "session", "swing", "wyckoff")),
        "backtesting.research.tradeiq2_rules_ha", "backtesting.research.tradeiq2_rules_ribbon"}
# every other frozen module of the repository (the drivers tradeiq, tradeiq2, bot_filters, bot_filters2, the
# multisymbol, silver, final10 and ladder studies, the engine, ...) is closed but for these names, all pure
OTHER_ALLOW = {
    "backtesting.research.tradeiq": {"bootstrap_pvalues", "within_group_variance", "weekly_matrix", "lines_of",
                                     "Variant", "raw_state", "allowed_of", "apply_filter", "htf_sides", "side",
                                     "hold", "blob_id", "sha256_of", "rule_text", "_most"},
    # study 2's driver helpers that read no study-2 global (survey/infra.md 3.4), each loading and scoring nothing:
    # files, code and data identity, resumable parts, the fork pool (it runs the caller's compute), selection and
    # page pieces, the grid check given a table; and the column names and errors the driver shares
    "backtesting.research.tradeiq2": {
        "_atomic", "write_csv", "write_text", "_bool", "read_grid", "read_results", "_CsvStream", "blobs_of",
        "env_versions", "binance_identity", "data_identity", "market_info", "part_path", "write_part", "part_ok",
        "part_seconds", "read_part", "_drop_part", "_clean_tmp", "_stamp", "_Work", "_task", "_worker",
        "_fork_pool", "_pool", "_rss_mb", "exec_shape", "_build", "_order", "_as_str_frame", "exam_rule", "_with_bh",
        "_round", "_sharpe", "day_marks", "_at", "_iso_day", "Count", "counts_of", "count_report", "sha256_of",
        "module_file", "one_line", "_key", "parts_root", "PARTS", "GRID_COLUMNS", "IDENT_COLS", "EXEC_COLS",
        "TRADE_COLS", "QUARTER_COLS", "WEEK_COLS", "BH_COLS", "INFO_COLS", "DATA_COLS", "RunError", "PartError",
        "CodeChangedError", "GridError", "MissingExtra", "StudyFolderError", "FrozenInputsError"},
}
INJECTABLE = {"STUDY_DIR", "ROUND2_DIR"}       # the shim's folders a test may point elsewhere (monkeypatch.setattr)
STUDY2_SCORERS = {"run_exec", "metrics", "scores", "account_curve", "unit_curve", "buy_and_hold"}   # 4.1's test
EQUIV_PREFIXES = ("test_equivalence", "_equiv")
EQUIV_SPAN = ("2021-01-01", "2024-01-01")
DRAFT_END = "2026-11-13"
DRAFT_FILE = re.compile(r"^tests/test_tradeiq3_ind_([a-z0-9]+?)(?:_a|_b)?\.py$")
MUTATORS = {"update", "append", "extend", "insert", "pop", "popitem", "clear", "setdefault", "remove", "add",
            "discard", "sort", "reverse", "__setitem__", "__delitem__", "__ior__", "__iadd__"}
ALLOW_LINE = re.compile(r"^\s{4}(store|tradeiq_market|tradeiq2_market|external|balke)\.([A-Za-z_][A-Za-z_0-9]*)\s")
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
# the methods that hand out what a container holds (a call of one on a container of contexts is a context)
ACCESSORS = {"get", "values", "items", "pop", "popitem", "copy", "setdefault", "__getitem__", "popleft"}
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    what: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: [{self.rule}] {self.what}"


def allow_list() -> Set[str]:
    """The shim's allow-list: the ``module.name`` lines of its docstring's section THE ALLOW-LIST."""
    doc = ast.get_docstring(ast.parse(SHIM.read_text(encoding="utf-8"))) or ""
    lines = doc.splitlines()
    if "THE ALLOW-LIST" not in doc:
        return set()
    i = next(k for k, s in enumerate(lines) if "THE ALLOW-LIST" in s)
    out, started = set(), False
    for s in lines[i + 1:]:
        m = ALLOW_LINE.match(s)
        if m:
            out.add(f"{m.group(1)}.{m.group(2)}")
            started = True
        elif started and s.strip():
            break
    return out


# ───────────────────────────── modules, names and what they resolve to ─────────────────────────────

_FILES: Dict[str, Optional[Path]] = {}


def _module_file(mod: str) -> Optional[Path]:
    """The file of a module of the repository: ``backtesting.*`` (a module or a package's ``__init__.py``) or a test
    module ``tests/<name>.py`` imported by its bare name. None for anything else (numpy, pathlib, ...)."""
    if mod not in _FILES:
        p = None
        parts = mod.split(".") if mod else []
        if parts and all(re.match(r"^[A-Za-z_][A-Za-z_0-9]*$", x) for x in parts):
            if parts[0] == "backtesting":
                base = ROOT.joinpath(*parts)
                p = base.with_suffix(".py") if base.with_suffix(".py").exists() else (
                    base / "__init__.py" if (base / "__init__.py").exists() else None)
            elif len(parts) == 1 and (TESTS / f"{mod}.py").exists():
                p = TESTS / f"{mod}.py"
        _FILES[mod] = p
    return _FILES[mod]


def _is_module(dotted: str) -> bool:
    return _module_file(dotted) is not None


def _module_prefix(dotted: str) -> Tuple[Optional[str], str]:
    """The longest prefix of ``dotted`` that is a module or package of the repository, and the rest."""
    parts = dotted.split(".")
    for k in range(len(parts), 0, -1):
        p = ".".join(parts[:k])
        if _is_module(p):
            return p, ".".join(parts[k:])
    return None, dotted


def _frozen_module(mod: Optional[str]) -> bool:
    """A module or package of the repository that is not study 4's own (studies 1-3, external, the engine, ...)."""
    return bool(mod) and mod.split(".")[0] == "backtesting" and not mod.split(".")[-1].startswith("tradeiq3")


def _study4_module(mod: Optional[str]) -> bool:
    return bool(mod) and _module_file(mod) is not None and (
        (mod.startswith("backtesting.research.tradeiq3") and mod.count(".") == 2)
        or ("." not in mod and re.match(r"^(test_)?tradeiq3", mod) is not None))


def _object(mod: str, attr: str):
    """The module attribute itself (the frozen modules are imported, never edited), or None."""
    try:
        return getattr(importlib.import_module(mod), attr.split(".")[0])
    except Exception:              # noqa: BLE001 - an attribute that does not exist is no edit of theirs
        return None


def _str(node) -> Optional[str]:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _package_of(mod: str) -> str:
    """The package a module's relative imports are resolved against."""
    f = _module_file(mod)
    if f is not None and f.name == "__init__.py":
        return mod
    return mod.rsplit(".", 1)[0] if "." in mod else "tests"


def _from_base(node: ast.ImportFrom, package: str) -> str:
    """The module an ``from ... import`` names, relative imports resolved against ``package``."""
    if not node.level:
        return node.module or ""
    parts = package.split(".")
    parts = parts[:len(parts) - (node.level - 1)] if node.level > 1 else parts
    return ".".join(parts + ([node.module] if node.module else []))


_REEXPORTS: Dict[str, Dict[str, str]] = {}


def _reexports(mod: str) -> Dict[str, str]:
    """A module's module-level imports (its attributes that are other modules or their names), for any module of the
    repository, study 4's or a frozen one."""
    if mod not in _REEXPORTS:
        out: Dict[str, str] = {}
        path = _module_file(mod)
        if path is not None:
            package = _package_of(mod)
            for node in ast.parse(path.read_text(encoding="utf-8")).body:
                if isinstance(node, ast.Import):
                    for a in node.names:
                        out[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
                elif isinstance(node, ast.ImportFrom):
                    base = _from_base(node, package)
                    for a in node.names:
                        if a.name != "*":
                            out[a.asname or a.name] = f"{base}.{a.name}" if base else a.name
        _REEXPORTS[mod] = out
    return _REEXPORTS[mod]


def _through(dotted: str) -> str:
    """``dotted`` with every module's re-exported import replaced by what it names, so that
    ``tradeiq3_market.M.run_exec`` reads as ``tradeiq2_market.run_exec`` and ``tradeiq2_rules_ha.T1.run_symbol`` as
    ``tradeiq.run_symbol``."""
    for _ in range(8):
        mod, rest = _module_prefix(dotted)
        if mod is None or not rest:
            return dotted
        head, _, tail = rest.partition(".")
        target = _reexports(mod).get(head)
        if not target:
            return dotted
        dotted = target + ("." + tail if tail else "")
    return dotted


_SHIM_CONTAINERS: Optional[Set[str]] = None


def _shim_container(name: str) -> bool:
    """True when the shim binds ``name`` at module level to a container (a dict, list or set display or
    comprehension, or a call of dict / list / set), read from its source (the shim is never imported here)."""
    global _SHIM_CONTAINERS
    if _SHIM_CONTAINERS is None:
        kinds = (ast.Dict, ast.List, ast.Set, ast.DictComp, ast.ListComp, ast.SetComp)
        out = set()
        for node in ast.parse(SHIM.read_text(encoding="utf-8")).body:
            value = node.value if isinstance(node, (ast.Assign, ast.AnnAssign)) else None
            ts = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) \
                else []
            if isinstance(value, kinds) or (isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                                            and value.func.id in ("dict", "list", "set")):
                out |= {t.id for t in ts if isinstance(t, ast.Name)}
        _SHIM_CONTAINERS = out
    return name in _SHIM_CONTAINERS


_FLOWS: Dict[str, Optional["_Flow"]] = {}


def _flow_of(mod: str) -> Optional["_Flow"]:
    """The context flow (rule 2) of another module of the repository, parsed once (None while it is being built, so
    that two modules naming each other end)."""
    if mod not in _FLOWS:
        _FLOWS[mod] = None
        path = _module_file(mod)
        if path is not None:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            sc = _Scan(str(path.relative_to(ROOT)), tree, _package_of(mod), "study4", set())
            _FLOWS[mod] = sc.flow
    return _FLOWS[mod]


def _remote_def(dotted: str, kinds) -> Tuple[Optional["_Flow"], Optional[ast.AST]]:
    """(the flow of its module, the top-level definition) of a class or function of another study 4 module, or (None,
    None). (No frozen module subclasses study 2's Context or returns one; a frozen module closed by rule 1 is closed
    anyway.)"""
    mod, rest = _module_prefix(dotted)
    if mod is None or not rest or "." in rest or not _study4_module(mod):
        return None, None
    flow = _flow_of(mod)
    if flow is None:
        return None, None
    node = next((n for n in flow.tree.body if isinstance(n, kinds) and n.name == rest), None)
    return (flow, node) if node is not None else (None, None)


def ctx_class_dotted(dotted: str) -> bool:
    """True when ``dotted`` names study 2's Context or a class anywhere in the repository whose ``run`` is still
    study 2's (a subclass with no ``run`` of its own on the way up)."""
    if dotted == f"{M_}.Context":
        return True
    flow, node = _remote_def(dotted, ast.ClassDef)
    return flow is not None and flow.keeps(node)


def super_unsafe_dotted(dotted: str) -> bool:
    """True when ``super(<dotted>, x).run`` is study 2's Context.run (one of the class's bases still runs it)."""
    if dotted == f"{M_}.Context":
        return True
    flow, node = _remote_def(dotted, ast.ClassDef)
    return flow is not None and flow.super_unsafe(node)


def returns_ctx_dotted(dotted: str) -> bool:
    """True when ``dotted`` names a function of another module that can return such a context."""
    flow, node = _remote_def(dotted, FUNCS)
    return flow is not None and flow.returns(node)


# ───────────────────────────── rule 2: where study 2's Context.run can be reached ─────────────────────────────

class _Flow:
    """
    Which expressions of one file can hold an object whose ``run`` is study 2's ``Context.run``: instances of
    ``tradeiq2_market.Context`` or of a subclass that keeps its ``run``, wherever they go. The flow is followed through
    names (scope by scope, as Python resolves them), containers and comprehensions, loops and ``with``, parameters
    annotated with such a class or handed such an object at a call site in the file (functions, lambdas and class
    constructors), attributes they are stored in (by attribute name), and functions that return one (this file's or
    another module's). It is conservative: a name that can hold one is taken to hold one.
    """

    def __init__(self, scan: "_Scan", tree: ast.AST):
        self.scan, self.tree = scan, tree
        self.parent: Dict[ast.AST, ast.AST] = {}
        for p in ast.walk(tree):
            for c in ast.iter_child_nodes(p):
                self.parent[c] = p
        self.scopes = [tree] + [n for n in ast.walk(tree) if isinstance(n, SCOPES)]
        self.binds: Dict[ast.AST, Set[str]] = {s: set() for s in self.scopes}
        self.defs: Dict[ast.AST, Dict[str, ast.AST]] = {s: {} for s in self.scopes}
        self.globals: Dict[ast.AST, Set[str]] = {s: set() for s in self.scopes}
        self.names: Dict[ast.AST, Set[str]] = {s: set() for s in self.scopes}      # names that can hold a context
        self.attrs: Set[str] = set()                                                 # attributes that can hold one
        self._memo: Dict[Tuple[str, int], bool] = {}
        self._busy: Set[Tuple[str, int]] = set()
        self._bindings()
        self._solve()

    # scopes and bindings
    def scope_of(self, node: ast.AST) -> ast.AST:
        p = self.parent.get(node)
        while p is not None and not isinstance(p, SCOPES):
            p = self.parent.get(p)
        return self.tree if p is None else p

    def _bind(self, scope: ast.AST, name: str) -> None:
        self.binds[scope].add(name)

    def _bindings(self) -> None:
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                self._bind(self.scope_of(node), node.id)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    if a.name != "*":
                        self._bind(self.scope_of(node), a.asname or a.name.split(".")[0])
            elif isinstance(node, (ast.Global, ast.Nonlocal)):
                self.globals[self.scope_of(node)].update(node.names if isinstance(node, ast.Global) else ())
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                outer = self.scope_of(node)
                self._bind(outer, node.name)
                self.defs[outer][node.name] = node
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                for a in self._params(node):
                    self._bind(node, a.arg)
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Lambda):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        self.defs[self.scope_of(node)][t.id] = node.value

    @staticmethod
    def _params(fn) -> List[ast.arg]:
        a = fn.args
        out = list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)
        return out + [x for x in (a.vararg, a.kwarg) if x is not None]

    def _lookup(self, name: str, scope: ast.AST) -> Optional[ast.AST]:
        """The scope that binds ``name`` as seen from ``scope`` (class bodies are skipped from inside methods)."""
        s, first = scope, True
        while s is not None:
            if name in self.globals.get(s, ()):
                return self.tree
            if (first or not isinstance(s, ast.ClassDef)) and name in self.binds.get(s, ()):
                return s
            if s is self.tree:
                return None
            s, first = self.scope_of(s), False
        return None

    def _def_of(self, func, scope) -> Optional[ast.AST]:
        """The function, lambda or class of this file a call's ``func`` names (a bare name), or None."""
        if not isinstance(func, ast.Name):
            return None
        s = self._lookup(func.id, scope)
        return None if s is None else self.defs[s].get(func.id)

    # classes
    def _key(self, node) -> Tuple[str, int]:
        return (type(node).__name__, id(node))

    def _memoized(self, tag: str, node, fn) -> bool:
        k = (tag, id(node))
        if k in self._memo:
            return self._memo[k]
        if k in self._busy:
            return False
        self._busy.add(k)
        try:
            v = bool(fn())
        finally:
            self._busy.discard(k)
        self._memo[k] = v
        return v

    @staticmethod
    def _own_run(cls: ast.ClassDef) -> bool:
        for x in cls.body:
            if isinstance(x, FUNCS) and x.name == "run":
                return True
            if isinstance(x, (ast.Assign, ast.AnnAssign)):
                ts = x.targets if isinstance(x, ast.Assign) else [x.target]
                if any(isinstance(t, ast.Name) and t.id == "run" for t in ts):
                    return True
        return False

    def keeps(self, cls: ast.ClassDef) -> bool:
        """A class of this file whose instances run study 2's Context.run (no run of its own on the way up)."""
        return self._memoized("keeps", cls, lambda: not self._own_run(cls) and self.super_unsafe(cls))

    def super_unsafe(self, cls: ast.ClassDef) -> bool:
        """``super(cls, x).run`` (or a bare ``super().run`` inside it) is study 2's Context.run."""
        scope = self.scope_of(cls)
        return self._memoized("super", cls, lambda: any(self.is_ctx_class(b, scope) for b in cls.bases))

    def is_ctx_class(self, e, scope) -> bool:
        """``e`` evaluates to study 2's Context or to a class that keeps its run."""
        if any(ctx_class_dotted(d) for d in self.scan._dotted(e)):
            return True
        d = self._def_of(e, scope)
        return isinstance(d, ast.ClassDef) and self.keeps(d)

    def super_unsafe_expr(self, e, scope) -> bool:
        if any(super_unsafe_dotted(d) for d in self.scan._dotted(e)):
            return True
        d = self._def_of(e, scope)
        return isinstance(d, ast.ClassDef) and self.super_unsafe(d)

    # functions
    def _returns_of(self, fn) -> List[ast.AST]:
        if isinstance(fn, ast.Lambda):
            return [fn.body]
        out, todo = [], list(fn.body)
        while todo:
            n = todo.pop()
            if isinstance(n, SCOPES):
                continue
            if isinstance(n, ast.Return) and n.value is not None:
                out.append(n.value)
            todo.extend(ast.iter_child_nodes(n))
        return out

    def returns(self, fn) -> bool:
        """A function or lambda of this file that can return such a context."""
        return self._memoized("returns", fn, lambda: any(self.tainted(v, fn) for v in self._returns_of(fn)))

    # expressions
    def tainted(self, e, scope) -> bool:
        """``e`` (evaluated in ``scope``) can be an object whose run is study 2's Context.run."""
        if e is None:
            return False
        if isinstance(e, ast.Call):
            f = e.func
            if self.is_ctx_class(f, scope):
                return True
            d = self._def_of(f, scope)
            if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and self.returns(d):
                return True
            if isinstance(f, ast.Lambda) and self.tainted(f.body, f):
                return True
            if any(returns_ctx_dotted(x) for x in self.scan._dotted(f)):
                return True
            if isinstance(f, ast.Attribute) and f.attr in ACCESSORS and self.tainted(f.value, scope):
                return True
            if (isinstance(f, ast.Name) and f.id in ("type", "next", "iter", "list", "tuple", "dict", "set", "max",
                                                     "min", "sorted", "reversed")) or \
                    "types.SimpleNamespace" in self.scan._dotted(f):
                return any(self.tainted(a, scope) for a in list(e.args) + [k.value for k in e.keywords])
            return False
        if isinstance(e, ast.Name):
            s = self._lookup(e.id, scope)
            return s is not None and e.id in self.names[s]
        if isinstance(e, ast.Attribute):
            return e.attr in self.attrs
        if isinstance(e, (ast.Subscript, ast.Starred, ast.Await, ast.NamedExpr)):
            return self.tainted(e.value, scope)
        if isinstance(e, (ast.Tuple, ast.List, ast.Set)):
            return any(self.tainted(x, scope) for x in e.elts)
        if isinstance(e, ast.Dict):
            return any(self.tainted(x, scope) for x in e.values)
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return self.tainted(e.elt, scope)
        if isinstance(e, ast.DictComp):
            return self.tainted(e.value, scope)
        if isinstance(e, ast.IfExp):
            return self.tainted(e.body, scope) or self.tainted(e.orelse, scope)
        if isinstance(e, ast.BoolOp):
            return any(self.tainted(x, scope) for x in e.values)
        return False

    def _mark(self, target, scope) -> bool:
        """Every name, attribute or container the target stores into can now hold a context; True when new."""
        new = False
        if isinstance(target, ast.Name):
            s = self._lookup(target.id, scope) or scope
            if target.id not in self.names[s]:
                self.names[s].add(target.id)
                new = True
        elif isinstance(target, (ast.Tuple, ast.List)):
            for x in target.elts:
                new |= self._mark(x, scope)
        elif isinstance(target, ast.Starred):
            new |= self._mark(target.value, scope)
        elif isinstance(target, ast.Attribute):
            if target.attr not in self.attrs:
                self.attrs.add(target.attr)
                new = True
        elif isinstance(target, ast.Subscript):
            new |= self._mark(target.value, scope)
        return new

    def _annotated(self, ann, scope) -> bool:
        if ann is None:
            return False
        if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
            try:
                ann = ast.parse(ann.value, mode="eval").body
            except SyntaxError:
                return False
        return any(isinstance(x, (ast.Name, ast.Attribute)) and self.is_ctx_class(x, scope) for x in ast.walk(ann))

    def _call_params(self, call: ast.Call, scope) -> bool:
        """A call of this file's function, lambda or class hands its parameters what the call passes."""
        d = self._def_of(call.func, scope)
        if isinstance(d, ast.ClassDef):
            init = next((x for x in d.body if isinstance(x, FUNCS) and x.name == "__init__"), None)
            if init is None:
                return False
            fn, skip = init, 1
        elif isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            fn, skip = d, 0
        else:
            return False
        pos = (list(fn.args.posonlyargs) + list(fn.args.args))[skip:]
        every = [a.arg for a in self._params(fn)][skip:]
        new = False
        for i, a in enumerate(call.args):
            if not self.tainted(a, scope):
                continue
            names = every if isinstance(a, ast.Starred) else ([pos[i].arg] if i < len(pos) else
                                                               ([fn.args.vararg.arg] if fn.args.vararg else []))
            for n in names:
                if n not in self.names[fn]:
                    self.names[fn].add(n)
                    new = True
        for k in call.keywords:
            if self.tainted(k.value, scope):
                for n in (every if k.arg is None else [k.arg]):
                    if n in every and n not in self.names[fn]:
                        self.names[fn].add(n)
                        new = True
        return new

    def _solve(self) -> None:
        nodes = list(ast.walk(self.tree))
        for _ in range(50):
            new = False
            for n in nodes:
                if isinstance(n, ast.Assign):
                    if self.tainted(n.value, self.scope_of(n)):
                        for t in n.targets:
                            new |= self._mark(t, self.scope_of(n))
                elif isinstance(n, (ast.AnnAssign, ast.AugAssign)) and n.value is not None:
                    if self.tainted(n.value, self.scope_of(n)):
                        new |= self._mark(n.target, self.scope_of(n))
                elif isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)):
                    if self.tainted(n.iter, self.scope_of(n)):
                        new |= self._mark(n.target, self.scope_of(n))
                elif isinstance(n, (ast.With, ast.AsyncWith)):
                    for item in n.items:
                        if item.optional_vars is not None and self.tainted(item.context_expr, self.scope_of(n)):
                            new |= self._mark(item.optional_vars, self.scope_of(n))
                elif isinstance(n, ast.NamedExpr):
                    if self.tainted(n.value, self.scope_of(n)):
                        new |= self._mark(n.target, self.scope_of(n))
                elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    outer = self.scope_of(n)
                    for a in self._params(n):
                        if a.arg not in self.names[n] and self._annotated(a.annotation, outer):
                            self.names[n].add(a.arg)
                            new = True
                elif isinstance(n, ast.Call):
                    new |= self._call_params(n, self.scope_of(n))
                    for k in n.keywords:               # an object made with ctx=... exposes it as .ctx
                        if k.arg and k.arg not in self.attrs and self.tainted(k.value, self.scope_of(n)):
                            self.attrs.add(k.arg)
                            new = True
            if not new:
                break
            self._memo = {k: v for k, v in self._memo.items() if k[0] != "returns"}


# ───────────────────────────── the scanner ─────────────────────────────

class _Scan(ast.NodeVisitor):
    """One file's findings (``mode`` 'shim' or 'study4'), its tolerated draft loads and the allow-list entries the shim
    uses."""

    def __init__(self, rel: str, tree: ast.AST, package: str, mode: str, allow: Set[str], exempt: bool = False,
                 drafts_ok: bool = False):
        self.rel, self.mode, self.allow, self.exempt_file, self.drafts_ok = rel, mode, allow, exempt, drafts_ok
        self.pkg, self.tree = package, tree
        self.is_test = rel.startswith("tests/")
        self.shim_test = rel == str(SHIM_TEST.relative_to(ROOT))
        self.aliases: Dict[str, Set[str]] = {}
        self.findings: List[Finding] = []
        self.drafts: List[Finding] = []
        self.used: Set[str] = set()
        self.stack: List[str] = []                 # the enclosing functions' names (the equivalence exemption)
        self.scopes: List[ast.AST] = [tree]        # the enclosing scopes (rule 2)
        self.classes: List[ast.ClassDef] = []
        self._imports(tree, package)
        self._bound(tree)
        self.consts = self._consts(tree)
        self.module_state = self._module_state(tree) if mode == "shim" else set()
        self._flow: Optional[_Flow] = None

    @property
    def flow(self) -> _Flow:
        if self._flow is None:
            self._flow = _Flow(self, self.tree)
        return self._flow

    # names and their modules
    def _imports(self, tree: ast.AST, package: str) -> None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    name = a.asname or a.name.split(".")[0]
                    self.aliases.setdefault(name, set()).add(a.name if a.asname else a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                base = _from_base(node, package)
                for a in node.names:
                    if a.name == "*":
                        continue
                    self.aliases.setdefault(a.asname or a.name, set()).add(f"{base}.{a.name}" if base else a.name)

    def _bound(self, tree: ast.AST) -> None:
        """Names bound by assignment to an attribute of a frozen module or of the shim (``d = M.DATA_END``, ``a, b =
        M.X, M.Y``): they resolve to it, so editing them edits it (rule 3)."""
        pairs = []
        returning = {}                             # this file's functions that return a module imported by name
        for fn in ast.walk(tree):
            if isinstance(fn, FUNCS):
                for r in ast.walk(fn):
                    if isinstance(r, ast.Return) and self._literal_import(r.value):
                        returning[fn.name] = self._literal_import(r.value)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        pairs.append((t.id, node.value))
                    elif isinstance(t, (ast.Tuple, ast.List)) and isinstance(node.value, (ast.Tuple, ast.List)) \
                            and len(t.elts) == len(node.value.elts):
                        pairs += [(x.id, v) for x, v in zip(t.elts, node.value.elts) if isinstance(x, ast.Name)]
        for _ in range(3):
            for name, value in pairs:
                mod = self._literal_import(value) or (returning.get(value.func.id) if isinstance(value, ast.Call)
                                                      and isinstance(value.func, ast.Name) else None)
                if mod and _is_module(mod):
                    self.aliases.setdefault(name, set()).add(mod)
                if isinstance(value, (ast.Name, ast.Attribute)):
                    for d in self._dotted(value):
                        mod, rest = _module_prefix(d)
                        if rest and (_frozen_module(mod) or mod == SHIM_MODULE):
                            self.aliases.setdefault(name, set()).add(d)

    @staticmethod
    def _consts(tree: ast.AST) -> Dict[str, str]:
        """The module-level string constants (``NAME = "..."`` in the module's body) whose name is bound nowhere else in
        the file: what a call's ``end=NAME`` reads for certain."""
        count: Dict[str, int] = {}

        def bump(name: str) -> None:
            count[name] = count.get(name, 0) + 1

        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                bump(node.id)
            elif isinstance(node, (FUNCS + (ast.Lambda,))):
                for a in _Flow._params(node):
                    bump(a.arg)
                if not isinstance(node, ast.Lambda):
                    bump(node.name)
            elif isinstance(node, ast.ClassDef):
                bump(node.name)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    bump(a.asname or a.name.split(".")[0])
            elif isinstance(node, (ast.Global, ast.Nonlocal)):
                for n in node.names:
                    bump(n)
                    bump(n)
        out = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                s = _str(node.value)
                if s is not None and count.get(node.targets[0].id) == 1:
                    out[node.targets[0].id] = s
        return out

    @staticmethod
    def _module_state(tree: ast.AST) -> Set[str]:
        """The shim's module-level names (its guard state among them)."""
        out = set()
        for node in tree.body:
            ts = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) \
                else []
            for t in ts:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        out.add(x.id)
        return out

    def _literal_import(self, e) -> Optional[str]:
        """The module ``importlib.import_module("<name>")`` imports, when ``e`` is such a call."""
        if isinstance(e, ast.Call) and e.args and "importlib.import_module" in self._dotted(e.func):
            return self._import_target(e.args[0])
        return None

    def _dotted(self, node) -> Set[str]:
        if isinstance(node, ast.Call) and self._literal_import(node):
            return {self._literal_import(node)}
        if isinstance(node, ast.Name):
            return {_through(d) for d in self.aliases.get(node.id, ())}
        if isinstance(node, ast.Attribute):
            return {_through(f"{d}.{node.attr}") for d in self._dotted(node.value)}
        return set()

    def add(self, node, rule: str, what: str) -> None:
        self.findings.append(Finding(self.rel, getattr(node, "lineno", 0), rule, what))

    def _exempt_scorer(self, dotted: str) -> bool:
        return (self.exempt_file and any(f.startswith(EQUIV_PREFIXES) for f in self.stack[:1])
                and dotted in {f"{M_}.{s}" for s in STUDY2_SCORERS})

    def _forbidden(self, mod: str, rest: str) -> bool:
        """A name of a guarded module that study 4 code outside the shim may not use (rule 1)."""
        first = rest.split(".")[0]
        if mod in CLOSED:
            return True
        if self.mode != "shim" and first.startswith("_") and not first.startswith("__"):
            return first not in PRIVATE_OK.get(mod, set())
        listed = {e.split(".", 1)[1] for e in self.allow if LONG[e.split(".")[0]] == mod}
        names = FORBIDDEN[mod] | INTERNALS[mod] | listed
        return first in names or rest in names or any(rest.startswith(n + ".") for n in names if "." in n)

    def _reference(self, node, dotted: str, rule: str = "call") -> bool:
        """Check one resolved reference; True when it was a name of another module (reported or allowed)."""
        mod, rest = _module_prefix(dotted)
        if mod is None or not rest:
            return False
        first = rest.split(".")[0]
        if mod in SHORT:
            entry = f"{SHORT[mod]}.{first}"
            if self.mode == "shim":
                if first.startswith("_") or self._forbidden(mod, rest) or entry in self.allow:
                    self.used.add(entry)
                    if entry not in self.allow:
                        self.add(node, "allow-list", f"the shim calls {entry}, which its allow-list does not name")
                return True
            if self._exempt_scorer(dotted):
                return True
            if self._forbidden(mod, rest):
                self.add(node, rule, f"{SHORT[mod]}.{rest}: a loader, scorer, data folder or internal of studies "
                                     f"1-2 (use the shim)")
            return True
        if mod == SHIM_MODULE:
            if self.mode != "shim" and first.startswith("_") and not first.startswith("__") and not self.shim_test:
                self.add(node, rule, f"tradeiq3_market.{first}: a private helper of the shim (use its guarded "
                                     f"entry points)")
            return True
        if _frozen_module(mod):
            if mod not in PURE and first not in OTHER_ALLOW.get(mod, set()):
                self.add(node, rule, f"{mod}.{rest}: closed to study 4 code (only OTHER_ALLOW's names and the PURE "
                                     f"modules may be used)")
            return True
        return False

    # the visitors
    def visit_FunctionDef(self, node):
        self.stack.append(node.name)
        self.scopes.append(node)
        self.generic_visit(node)
        self.scopes.pop()
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        self.scopes.append(node)
        self.generic_visit(node)
        self.scopes.pop()

    def visit_ClassDef(self, node):
        self.classes.append(node)
        self.scopes.append(node)
        self.generic_visit(node)
        self.scopes.pop()
        self.classes.pop()

    def visit_ImportFrom(self, node):
        base = _from_base(node, self.pkg)
        for a in node.names:
            if a.name == "*":
                mod, _ = _module_prefix(base) if base else (None, "")
                if _frozen_module(mod) or mod == SHIM_MODULE:
                    self.add(node, "dynamic", f"a star import from {base}")
                continue
            if self.mode == "shim":
                continue
            self._reference(node, _through(f"{base}.{a.name}" if base else a.name), rule="import")

    def visit_Import(self, node):
        pass

    def visit_Global(self, node):
        if self.mode == "shim":
            self.add(node, "assign", f"global {', '.join(node.names)}: rebinds the shim's module-level state")

    visit_Nonlocal = visit_Global

    def visit_Assign(self, node):
        for t in node.targets:
            self._target(t, node, "assigns")
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        self._target(node.target, node, "augments")
        if isinstance(node.target, ast.Name):                 # d |= ..., l += ...: in place on a container only
            self._container_edit(node, node.target, "augments", mutable=True)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        self._target(node.target, node, "assigns")
        self.generic_visit(node)

    def visit_Delete(self, node):
        for t in node.targets:
            self._target(t, node, "deletes")
        self.generic_visit(node)

    def _edits(self, node, owner_dotted: Iterable[str], attr: Optional[str], how: str,
               injectable: bool = False) -> None:
        """An edit of ``owner.attr``: a frozen module's attribute, an attribute of a class / function / container of a
        frozen module (not of another library a frozen module imported, such as numpy), or anything of the shim's
        (``injectable``: monkeypatch.setattr in a test, which may point STUDY_DIR / ROUND2_DIR elsewhere)."""
        for d in owner_dotted:
            mod, rest = _module_prefix(d)
            if mod == SHIM_MODULE:
                if not rest and injectable and attr in INJECTABLE and self.is_test:
                    continue
                self.add(node, "assign", f"{how} {d}.{attr or '?'}: edits the shim's guard state in-process")
                return
            if not _frozen_module(mod):
                continue
            if not rest:
                self.add(node, "assign", f"{how} {d}.{attr or '?'}: edits a module of studies 1-3 in-process")
                return
            obj = _object(mod, rest)
            if obj is not None and not inspect.ismodule(obj):
                self.add(node, "assign", f"{how} {d}.{attr or '?'}: edits {mod}'s {rest} in-process")
                return

    def _container_edit(self, node, owner, how: str, mutable: bool = False) -> None:
        """An edit of the container ``owner`` (an item, a mutating method; ``mutable``: an augmented assignment of a
        name, an edit only when the name holds a mutable container, else a rebinding of the local name)."""
        if "sys.modules" in self._dotted(owner):
            return
        for d in self._dotted(owner):
            mod, rest = _module_prefix(d)
            if mod == SHIM_MODULE and rest:
                if mutable and "." not in rest and not _shim_container(rest):
                    continue
                self.add(node, "assign", f"{how} {d}: edits the shim's guard state in-process")
                return
            if _frozen_module(mod) and rest:
                obj = _object(mod, rest)
                if obj is not None and not inspect.ismodule(obj) and \
                        (not mutable or isinstance(obj, (dict, list, set, bytearray))):
                    self.add(node, "assign", f"{how} {d}: edits a module-level container of theirs")
                    return
        if self.mode == "shim" and not mutable and isinstance(owner, ast.Name) and owner.id in self.module_state \
                and len(self.scopes) > 1:
            self.add(node, "assign", f"{how} {owner.id}: a function edits the shim's module-level state")

    def _sys_module_key(self, node, key: Optional[str], how: str) -> None:
        """An edit of ``sys.modules[key]``: refused for a frozen module or the shim (a computed key is not checked:
        the driver registers the rule files it is handed under their own names)."""
        mod, _ = _module_prefix(key) if key else (None, "")
        if key is not None and (_frozen_module(mod) or mod == SHIM_MODULE):
            self.add(node, "assign", f"{how} sys.modules[{key!r}]: replaces a module of the guard")

    def _target(self, t, node, how: str) -> None:
        if isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                self._target(e, node, how)
        elif isinstance(t, ast.Starred):
            self._target(t.value, node, how)
        elif isinstance(t, ast.Attribute):
            self._edits(node, self._dotted(t.value), t.attr, how)
        elif isinstance(t, ast.Subscript):
            if "sys.modules" in self._dotted(t.value):
                self._sys_module_key(node, _str(t.slice), how)
            self._container_edit(node, t.value, f"{how} an item of")

    def _study2_run(self, v) -> bool:
        """``v.run`` is study 2's Context.run (rule 2)."""
        F, scope = self.flow, self.scopes[-1]
        if F.tainted(v, scope) or F.is_ctx_class(v, scope):
            return True
        cls = self.classes[-1] if self.classes else None
        if isinstance(v, ast.Name) and v.id == "self" and cls is not None and F.keeps(cls):
            return True
        if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "super":
            if not v.args:
                return cls is not None and F.super_unsafe(cls)
            return F.super_unsafe_expr(v.args[0], scope)
        return False

    def visit_Attribute(self, node):
        for d in self._dotted(node):
            if node.attr == "__dict__":
                mod, _ = _module_prefix(d[: -len(".__dict__")])
                if _frozen_module(mod) or (mod == SHIM_MODULE and self.mode != "shim"):
                    self.add(node, "dynamic", f"{d}: a namespace of the guard")
            if self._reference(node, d):
                break
        if node.attr == "run" and self.mode != "shim" and self._study2_run(node.value):
            self.add(node, "call", "study 2's Context.run (use Context3.run or run_exec3)")
        self.generic_visit(node)

    def visit_Name(self, node):
        if self.mode == "shim":
            for d in self._dotted(node):
                self._reference(node, d)

    def _import_target(self, arg) -> Optional[str]:
        """The module a dynamic import names: a string, or ``f"{__package__}.name"`` (None: computed)."""
        s = _str(arg)
        if s is not None:
            return s
        if isinstance(arg, ast.JoinedStr) and len(arg.values) == 2:
            a, b = arg.values
            if isinstance(a, ast.FormattedValue) and isinstance(a.value, ast.Name) and a.value.id == "__package__" \
                    and _str(b) is not None:
                return f"{self.pkg}{_str(b)}"
        return None

    def visit_Call(self, node):
        func = node.func
        fd = self._dotted(func)
        if f"{M_}.load" in fd and self.mode != "shim" and self.drafts_ok and self._draft_end_ok(node):
            self.drafts.append(Finding(self.rel, node.lineno, "draft", "tradeiq2_market.load(..., end=2026-11-13)"))
            for a in list(node.args) + [k.value for k in node.keywords]:
                self.visit(a)
            return
        name = func.id if isinstance(func, ast.Name) and func.id not in self.aliases else None
        attr = func.attr if isinstance(func, ast.Attribute) else None
        args = node.args
        if name in ("setattr", "delattr") and args:
            self._edits(node, self._dotted(args[0]), _str(args[1]) if len(args) > 1 else None, name)
        if attr in ("setattr", "delattr") and args:
            s = _str(args[0])
            if s is not None:
                mod, rest = _module_prefix(s)
                if mod == SHIM_MODULE and rest and not (rest in INJECTABLE and self.is_test):
                    self.add(node, "assign", f"{attr}({s!r}, ...): edits the shim's guard state in-process")
                elif _frozen_module(mod) and rest:
                    self.add(node, "assign", f"{attr}({s!r}, ...): edits a module of studies 1-3 in-process")
            else:
                self._edits(node, self._dotted(args[0]), _str(args[1]) if len(args) > 1 else None, attr,
                            injectable=attr == "setattr")
        if attr in ("setitem", "delitem") and args:
            if "sys.modules" in self._dotted(args[0]):
                self._sys_module_key(node, _str(args[1]) if len(args) > 1 else None, attr)
            else:
                self._container_edit(node, args[0], f"{attr}(...) on")
        if attr in MUTATORS and isinstance(func, ast.Attribute):
            if "sys.modules" in self._dotted(func.value):
                if attr in ("update", "clear", "popitem"):
                    self.add(node, "assign", f"sys.modules.{attr}(...): replaces modules of the guard")
                else:
                    self._sys_module_key(node, _str(args[0]) if args else None, attr)
            else:
                self._container_edit(node, func.value, f".{attr}(...) on")
        if name == "vars" and args:
            for d in self._dotted(args[0]):
                mod, _ = _module_prefix(d)
                if _frozen_module(mod) or (mod == SHIM_MODULE and self.mode != "shim"):
                    self.add(node, "dynamic", f"vars({d})")
        if name == "getattr" and args:
            s = _str(args[1]) if len(args) > 1 else None
            for d in self._dotted(args[0]):
                mod, rest = _module_prefix(d)
                if mod in SHORT or mod == SHIM_MODULE or (_frozen_module(mod) and mod not in PURE):
                    if s is None:
                        if self.mode != "shim":
                            self.add(node, "dynamic", f"getattr({d}, <computed>): cannot be checked")
                    elif self.mode != "shim":
                        self._reference(node, f"{d}.{s}", rule="dynamic")
            if self.mode != "shim" and (s is None or s == "run") and self._study2_run(args[0]):
                self.add(node, "dynamic", "getattr of study 2's Context.run")
        if name in ("exec", "eval", "compile"):
            self.add(node, "dynamic", f"{name}(...): code that cannot be checked")
        if (name == "__import__" or {"importlib.import_module"} & fd) and args:
            s = self._import_target(args[0])
            mod, _ = _module_prefix(s) if s else (None, "")
            if s is not None and _frozen_module(mod) and mod not in PURE:
                self.add(node, "dynamic", f"imports {s} dynamically")
        self.generic_visit(node)

    def _draft_end_ok(self, node: ast.Call) -> bool:
        """The draft's end lies at or before the instant 2026-11-13 00:00 UTC (as study 2's loader reads it: a string
        literal or a module-level constant bound once)."""
        end = next((k.value for k in node.keywords if k.arg == "end"), node.args[1] if len(node.args) > 1 else None)
        s = _str(end) if end is not None else None
        if s is None and isinstance(end, ast.Name):
            s = self.consts.get(end.id)
        if s is None or len(s) < 10:
            return False
        try:
            return STORE.to_ms(s) <= STORE.to_ms(DRAFT_END)
        except Exception:          # noqa: BLE001 - not an instant: not a draft's end
            return False


def _uses_load3(path: Path) -> bool:
    """True when the file references the shim's load3 (the reconciliation of record runs on load3's bars)."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == "load3":
            return True
        if isinstance(node, ast.ImportFrom) and any(a.name == "load3" for a in node.names):
            return True
    return False


def scan(rel: str, source: Optional[str] = None, allow: Optional[Set[str]] = None,
         drafts_ok: Optional[bool] = None) -> _Scan:
    """Scan one study 4 file (``rel``: its path from the repository root; ``source``: its text, read when None)."""
    path = ROOT / rel
    src = path.read_text(encoding="utf-8") if source is None else source
    tree = ast.parse(src, filename=rel)
    package = ".".join(Path(rel).with_suffix("").parts[:-1])
    mode = "shim" if rel == str(SHIM.relative_to(ROOT)) else "study4"
    m = DRAFT_FILE.match(rel)
    if drafts_ok is None:
        drafts_ok = bool(m) and not _uses_load3(TESTS / f"test_tradeiq3_ind_{m.group(1)}.py") if m else False
    s = _Scan(rel, tree, package, mode, allow_list() if allow is None else allow,
              exempt=rel == str(SHIM_TEST.relative_to(ROOT)), drafts_ok=drafts_ok)
    s.visit(tree)
    return s


def study4_files() -> List[Path]:
    research = sorted(RESEARCH.glob("tradeiq3*.py"))
    tests = sorted(TESTS.glob("test_tradeiq3_*.py")) + sorted(TESTS.glob("tradeiq3_*.py"))
    return research + tests


def _rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def _frozen_modules() -> List[str]:
    """Every module of the repository under backtesting/ that is not study 4's."""
    out = []
    for p in sorted((ROOT / "backtesting").rglob("*.py")):
        parts = list(p.relative_to(ROOT).with_suffix("").parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        mod = ".".join(parts)
        if _frozen_module(mod) and "__pycache__" not in p.parts:
            out.append(mod)
    return out


# ───────────────────────────── the scanner is sharp ─────────────────────────────

MODULE = "backtesting/research/tradeiq3_probe.py"
TEST = "tests/test_tradeiq3_probe.py"
SHIM_REL = "backtesting/research/tradeiq3_market.py"
T3_IMPORT = "from backtesting.research import tradeiq3_market as T3\n"
CAUGHT = [   # (file, source, rule): each must be found
    (MODULE, "from backtesting.research import tradeiq2_market as M\nr = M.run_exec(mk, ex, a, z)\n", "call"),
    (MODULE, "from . import tradeiq2_market as M\nM.scores(r)\n", "call"),
    (MODULE, "from .tradeiq2_market import run_variant\n", "import"),
    (MODULE, "from backtesting.research.tradeiq_market import load_binance as lb\n", "import"),
    (MODULE, "import backtesting.research.tradeiq_market\nbacktesting.research.tradeiq_market.run(mk, b, s, a, z)\n",
     "call"),
    (MODULE, "import backtesting.research.tradeiq2_market as M\nM.metrics(r)\n", "call"),
    (MODULE, "from ..data import store\nstore.load_m1('XAUUSDm', a, z)\n", "call"),
    (MODULE, "from backtesting.data import store\nstore.load_ticks('XAUUSDm', a, z)\n", "call"),
    (MODULE, "from backtesting.research import external as X\nX.run_path(m, plan, 0, 9)\n", "call"),
    (MODULE, "from backtesting.research import external as X\nX.account(m, p, s, b)\n", "call"),
    (MODULE, "from backtesting.research import external as X\nm = X.load_market('XAUUSDm')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM._window_ix(mk, a, z)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM.binance_volume(mk, '1H')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM._run_single(mk, ex, b, 0, 1, 0, 1, 1.0)\n",
     "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nr = M.Run2\n", "call"),
    (MODULE, "def f():\n    from . import balke as B\n    B._multi_kernel()\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nf = M.account_curve\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.load('XAUUSDm', end='2026-11-13')\n", "call"),
    # their command lines, their kline and store readers, their data folders, any private name of theirs, balke
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM.main(['check-binance'])\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.main(['check-binance5'])\n", "call"),
    (MODULE, "from backtesting.research import external as X\nX.main([])\n", "call"),
    (MODULE, "from backtesting.research import balke as B\nB.main([])\n", "call"),
    (MODULE, "from backtesting.research import balke as B\nB.spread_by_year('BTCUSDm')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM._csv_of(p)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM._binance_files()\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM._binance_files_5m()\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM._with_r(tr, risk, 1.0)\n", "call"),
    (MODULE, "import numpy as np\nfrom backtesting.data import store\n"
             "np.load(store.month_dir(d, 'XAUUSDm', 2016, 1) / 'm1.npz')\n", "call"),
    (MODULE, "from backtesting.data import store\nstore._root(d)\n", "call"),
    (MODULE, "import numpy as np\nfrom backtesting.data import store\n"
             "np.load(store.DEFAULT_STORE_DIR / 'XAUUSDm' / '2016_01' / 'm1.npz')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM.read_klines(TM.BINANCE_DIR / 'x.zip')\n",
     "call"),
    # the drivers and the other loader modules: closed but for OTHER_ALLOW, also through a pure module's imports
    (MODULE, "from backtesting.research import tradeiq as T1\nT1.run_symbol('XAUUSDm')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq as T1\nT1.run_variant(study, v, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq as T1\nT1.scores(r)\n", "call"),
    (MODULE, "from backtesting.research.tradeiq import bh_run\n", "import"),
    (MODULE, "from backtesting.research import tradeiq2 as T2\nT2.bh_rows(mk, ['early'])\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2 as T2\nT2.run_job(d, 'x', [], {}, None)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2 as T2\nT2.score_job(d, 'x', [], {}, None)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2 as T2\nT2.run()\n", "call"),
    (MODULE, "from backtesting.research import bot_filters as BF\nBF.run_dev()\n", "call"),
    (MODULE, "from backtesting.research import bot_filters as BF\nBF.run_exam()\n", "call"),
    (MODULE, "from backtesting.research import bot_filters2 as BF2\nBF2.run_exam2()\n", "call"),
    (MODULE, "from backtesting.research import multisymbol as MS\nMS.turtle_market('XAGUSDm')\n", "call"),
    (MODULE, "from backtesting.research import silver_market as SM\nSM.load_m1('XAGUSDm')\n", "call"),
    (MODULE, "from backtesting.research import final10 as F10\nF10.main()\n", "call"),
    (MODULE, "from backtesting.engine import fast\nfast.run_backtest()\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_rules_ha as H\nH.T1.run_symbol('XAUUSDm')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_rules_ha as H\nH.M.run_exec(mk, ex, a, z)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.TM.load('XAUUSDm')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_rules_wyckoff as W\nW.build(v, ctx)\n", "call"),
    # study 2's Context.run, every way to it
    (MODULE, "from backtesting.research import tradeiq2_market as M\nctx = M.Context(mk)\nctx.run(ex, 'dev')\n",
     "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.Context(mk).run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.Context.run(ctx, ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n    pass\n"
             "C(mk).run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n    def go(self):\n"
             "        return super().run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n    pass\nc = C(mk)\n"
             "c.run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nctxs = {'g': M.Context(mk)}\n"
             "ctxs['g'].run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\ndef f(ctx):\n    return ctx.run(ex, 'early')\n"
             "f(M.Context(mk))\n", "call"),
    (MODULE, T3_IMPORT + "def f(ctx):\n    return super(T3.Context3, ctx).run(ex, 'early')\n", "call"),
    (TEST, "import test_tradeiq3_filters as TF\nTF.Ctx3(mk).run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M2\ndef f(ctx: M2.Context):\n"
             "    return ctx.run(ex, 'early')\n", "call"),
    (MODULE, "from . import tradeiq3_rules_common as RC\nRC._default_context(mk).run(ex, 'early')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nfor c in [M.Context(m) for m in mks]:\n"
             "    c.run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass H:\n    def __init__(self, ctx):\n"
             "        self.ctx = ctx\nH(M.Context(mk)).ctx.run(ex, 'dev')\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n"
             "    def run(self, ex, window, cost=1.0):\n        return super().run(ex, window, cost)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\ngetattr(M.Context(mk), 'run')(ex, 'dev')\n",
     "dynamic"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\ngetattr(M.Context, 'run')(ctx, ex, 'dev')\n",
     "dynamic"),
    # edits of theirs
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.SCORE_FROM_S = {}\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.DATA_END['XAUUSDm'] = '2030-01-01'\n",
     "assign"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM.BINANCE_LAST_DAY += 'x'\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\ndel TM.STUDY_DIR\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.SCORE_FROM.update({})\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nsetattr(M, 'SCORE_FROM_S', {})\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nsetattr(M.Context, 'run', len)\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.Context.run = len\n", "assign"),
    (MODULE, "from backtesting import config\nconfig.SYMBOLS = {}\n", "assign"),
    (MODULE, "from backtesting.research import bot_filters as BF\nBF.STUDY_DIR = None\n", "assign"),
    (MODULE, "import backtesting.research\nbacktesting.research.tradeiq2_market = None\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nd = M.DATA_END\nd['XAUUSDm'] = '2030-01-01'\n",
     "assign"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nf = TM.DATA_END_S\nf.update({'XAUUSDm': 0})\n",
     "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\na, b = M.DATA_END, M.SCORE_FROM_S\nb.clear()\n",
     "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nC = M.Context\nC.run = len\n", "assign"),
    (TEST, "def test_x(monkeypatch):\n    from backtesting.research import tradeiq2_market as M\n"
           "    monkeypatch.setattr(M, 'STUDY_DIR', 1)\n", "assign"),
    (TEST, "def test_x(monkeypatch):\n    monkeypatch.setattr('backtesting.research.tradeiq2_market.DATA_END', {})\n",
     "assign"),
    (TEST, "def test_x(monkeypatch):\n    from backtesting.research import tradeiq2_market as M\n"
           "    monkeypatch.setitem(M.WINDOWS, 'dev', (1, 2))\n", "assign"),
    (TEST, "def test_x(mp):\n    from backtesting.research import tradeiq_market as TM\n"
           "    mp.delattr(TM, 'BINANCE_LAST_DAY')\n", "assign"),
    (TEST, "import sys\ndef test_x(monkeypatch):\n"
           "    monkeypatch.setitem(sys.modules, 'backtesting.research.tradeiq2_market', None)\n", "assign"),
    (MODULE, "import sys\nsys.modules['backtesting.research.tradeiq_market'] = None\n", "assign"),
    (MODULE, "import sys\nsys.modules.pop('backtesting.research.tradeiq2_market')\n", "assign"),
    # edits of the shim's state, from any study 4 file
    (MODULE, T3_IMPORT + "T3.PREFREEZE_END_S = 2 ** 40\n", "assign"),
    (MODULE, T3_IMPORT + "T3.both_frozen = lambda: True\n", "assign"),
    (MODULE, T3_IMPORT + "T3.TM = None\n", "assign"),
    (MODULE, T3_IMPORT + "T3.TMarket3.tbars = len\n", "assign"),
    (MODULE, T3_IMPORT + "T3.WINDOWS.update({})\n", "assign"),
    (MODULE, T3_IMPORT + "T3.HARD_FLOOR['XAUUSDm'] = '2010-01-01'\n", "assign"),
    (MODULE, T3_IMPORT + "del T3.SealedError\n", "assign"),
    (MODULE, T3_IMPORT + "setattr(T3, 'STUDY_DIR', d)\n", "assign"),
    (MODULE, T3_IMPORT + "w = T3.WINDOWS\nw['d'] = ('2010-01-01', '2030-01-01')\n", "assign"),
    (MODULE, T3_IMPORT + "w = T3.HARD_FLOOR\nw |= {'XAUUSDm': '2010-01-01'}\n", "assign"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nd = M.DATA_END\nd |= {'XAUUSDm': 'x'}\n",
     "assign"),
    (TEST, "def test_x(monkeypatch):\n    " + T3_IMPORT + "    monkeypatch.setitem(T3.HARD_FLOOR, 'XAUUSDm', "
           "'2010-01-01')\n", "assign"),
    (TEST, "def test_x(monkeypatch):\n    " + T3_IMPORT + "    monkeypatch.setitem(T3.DATA_END, 'BTCUSDm', "
           "'2027-01-01')\n", "assign"),
    (TEST, "def test_x(monkeypatch):\n    monkeypatch.setattr('backtesting.research.tradeiq3_market.OPEN_START_S', 0)"
           "\n", "assign"),
    (TEST, "def test_x(monkeypatch):\n    " + T3_IMPORT + "    monkeypatch.setattr(T3, 'OPEN_START_S', 0)\n",
     "assign"),
    (TEST, "def test_x(monkeypatch):\n    " + T3_IMPORT + "    monkeypatch.setattr(T3.TM, 'BINANCE_LAST_DAY', "
           "'2030-01-01')\n", "assign"),
    (TEST, "import sys\ndef test_x(monkeypatch):\n"
           "    monkeypatch.setitem(sys.modules, 'backtesting.research.tradeiq3_market', None)\n", "assign"),
    (MODULE, T3_IMPORT + "T3.M.SCORE_FROM_S = {}\n", "assign"),
    (SHIM_REL, "DATA_END = {}\ndef f():\n    DATA_END['XAUUSDm'] = '2030-01-01'\n", "assign"),
    (SHIM_REL, "WINDOWS = {}\ndef f():\n    WINDOWS.update({})\n", "assign"),
    (SHIM_REL, "PREFREEZE_END_S = 0\ndef f():\n    global PREFREEZE_END_S\n    PREFREEZE_END_S = 2 ** 40\n",
     "assign"),
    # the shim's private helpers outside the shim and its own test
    (MODULE, T3_IMPORT + "T3._run_lanes(mk, ex, a, z, 0, 1, 1.0)\n", "call"),
    (MODULE, T3_IMPORT + "T3._with_r14(mk, r, ('1H',))\n", "call"),
    (MODULE, "from backtesting.research.tradeiq3_market import _run_lanes\n", "import"),
    (TEST, T3_IMPORT + "getattr(T3, '_run_lanes')(mk, ex, a, z, 0, 1, 1.0)\n", "dynamic"),
    (TEST, "import importlib\nS = importlib.import_module('backtesting.research.tradeiq3_market')\n"
           "S._run_lanes(mk, ex, a, z, 0, 1, 1.0)\n", "call"),
    (TEST, "import importlib\ndef _shim():\n    return importlib.import_module('backtesting.research.tradeiq3_market')"
           "\nS = _shim()\nS._with_r14(mk, r, ('1H',))\nS.M.run_exec(mk, ex, a, z)\n", "call"),
    # dynamic
    (MODULE, "from backtesting.research import tradeiq2_market as M\nvars(M)['x'] = 1\n", "dynamic"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.__dict__['x'] = 1\n", "dynamic"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nM.Context.__dict__['run'](ctx, ex, 'dev')\n",
     "dynamic"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\ngetattr(M, 'run_exec')(mk)\n", "dynamic"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nn = 'run_exec'\ngetattr(M, n)\n", "dynamic"),
    (MODULE, "import importlib\nimportlib.import_module('backtesting.research.tradeiq2_market')\n", "dynamic"),
    (MODULE, "import importlib\nimportlib.import_module('backtesting.research.tradeiq')\n", "dynamic"),
    (MODULE, "__import__('backtesting.research.external')\n", "dynamic"),
    (MODULE, "exec('M.run_exec(mk, ex, a, z)')\n", "dynamic"),
    (MODULE, "from backtesting.research.tradeiq2_market import *\n", "dynamic"),
    (MODULE, "from backtesting.research import tradeiq3_market as T3\nT3.M.run_exec(mk, ex, a, z)\n", "call"),
    (MODULE, "from . import tradeiq3_market as T3\nT3.TM._window_ix(mk, a, z)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq3_market as T3\nT3.store.load_m1('XAUUSDm', a, z)\n", "call"),
    (MODULE, "from backtesting.research import tradeiq3_filters as F3\nF3.M2.run_exec(mk, ex, a, z)\n", "call"),
    ("tests/test_tradeiq3_market.py", "from backtesting.research import tradeiq2_market as M\n"
                                      "def test_guard():\n    M.run_exec(mk, ex, a, z)\n", "call"),
    ("tests/test_tradeiq3_market.py", "from backtesting.research import tradeiq2_market as M\n"
                                      "def test_equivalence_x():\n    M.load('XAUUSDm')\n", "call"),
]
PASSED = [   # what study 4 code may do
    (MODULE, "from backtesting.research import tradeiq3_market as T3\nmk = T3.load3('XAUUSDm')\n"
             "r = T3.run_exec3(mk, ex, a, z)\nT3.scores3(r)\nT3.Context3(mk).run(ex, 'd')\nT3.Run2\n"),
    (MODULE, "from . import tradeiq2_market as M\nE = M.entries([0], [1])\nex = M.event_exec('1H', entries=E)\n"
             "v = M.Variant('x', 'XAUUSDm', '1H', 'S', 'F')\nM.htf_at(a, b, c)\nM.atr14(b)\nctx = M.Context(mk)\n"
             "ctx.bars('1H')\nctx.atr('1H')\nM.HoldOutError\nM.data_start('XAUUSDm')\n"),
    (MODULE, "from backtesting.research import external as X\nX._supertrend(h, l, c, a, 3.0)\n"
             "X.wilder_atr(h, l, c, 14)\nX.ACCOUNT\nX.WHY_STOP\n"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\nTM.s_of('2021-01-01')\nTM.utc(0)\nTM.TBars\n"
             "TM.fetch_binance\n"),
    (MODULE, "from backtesting.data import store\nstore.available_months('XAUUSDm')\nstore.data_span('XAUUSDm')\n"),
    (MODULE, "from backtesting.research import tradeiq3_market as T3\nclass C(T3.Context3):\n    pass\n"
             "C(mk).run(ex, 'd')\n"),
    (MODULE, T3_IMPORT + "class C(T3.Context3):\n    def run(self, ex, window, cost=1.0):\n"
                         "        return super().run(ex, window, cost)\n"),
    (MODULE, T3_IMPORT + "def f(ctx):\n    return ctx.run(ex, 'd')\nf(T3.Context3(mk))\n"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n"
             "    def allow(self, tf, name):\n        return None\nC(mk).bars('1H')\n"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\nclass C(M.Context):\n"
             "    def run(self, ex, window, cost=1.0):\n        return None\nC(mk).run(ex, 'd')\n"),
    (MODULE, "from backtesting.research import tradeiq2_market as M\ndef f():\n    ctx = M.Context(mk)\n"
             "    return ctx.bars('1H')\ndef g(ctx):\n    return ctx.run(ex, 'd')\n"),
    (MODULE, "from backtesting.research import tradeiq as T1\nT1.bootstrap_pvalues(D)\n"
             "T1.within_group_variance(x, g)\n"),
    (MODULE, "from backtesting.research import tradeiq2 as T2\nT2.env_versions()\nT2.blobs_of(files)\n"
             "T2.write_csv(df, p)\n"),
    (MODULE, "from . import tradeiq2_rules_ha as H\nH.overlay_arrays(ctx, '4H', 'M2')\nH.HA_PARAMS\n"),
    (MODULE, "from backtesting.research import tradeiq2_ind_coil as COIL\nCOIL._dmi(h, l, c, 14)\n"),
    (MODULE, T3_IMPORT + "d = dict(T3.DATA_END)\nd['XAUUSDm'] = '2030-01-01'\n"),
    (MODULE, T3_IMPORT + "x = T3.PREFREEZE_END_S\nx += 60\ny = T3.PREFREEZE_END\ny += ' 00:00'\n"),
    (MODULE, "from backtesting.research import tradeiq_market as TM\ns = TM.BINANCE_LAST_DAY\ns += 'x'\n"),
    (MODULE, T3_IMPORT + "import importlib\nimportlib.import_module('backtesting.research.tradeiq3_filters')\n"),
    (MODULE, "import importlib\nfor k in keys:\n"
             "    importlib.import_module('backtesting.research.tradeiq3_rules_' + k)\n"),
    (TEST, "import importlib\ndef _shim():\n    return importlib.import_module('backtesting.research.tradeiq3_market')"
           "\nS = _shim()\nS.scores3(S.run_exec3(S.load3('XAUUSDm'), ex, a, z))\n"),
    (TEST, "def test_x(monkeypatch):\n    from backtesting.research import tradeiq3_market as T3\n"
           "    monkeypatch.setattr(T3, 'STUDY_DIR', 1)\n    monkeypatch.setattr(T3, 'ROUND2_DIR', 2)\n"),
    (TEST, "def test_x(monkeypatch):\n    from backtesting.research import tradeiq_ind as I\n"
           "    monkeypatch.setattr(I.np, 'maximum', max)\n"),
    (TEST, "import sys\ndef test_x(monkeypatch):\n"
           "    monkeypatch.setitem(sys.modules, 'backtesting.research.tradeiq3_filters', None)\n"),
    (TEST, "import tradeiq3_oracle_st as B\ndef test_x(monkeypatch):\n    monkeypatch.setattr(B, 'st', len)\n"),
    (TEST, "def test_x(real):\n    real.run('XAUUSDm', '1H', 'mfi', 'A')\n"),
    ("tests/test_tradeiq3_market.py", "from backtesting.research import tradeiq2_market as M\n"
                                      "def _equiv_check(mk):\n    return M.run_exec(mk, ex, a, z), M.scores(r)\n"
                                      "def test_equivalence_x():\n    M.account_curve(r), M.unit_curve(r)\n"),
    ("tests/test_tradeiq3_market.py", T3_IMPORT + "def test_x():\n    T3._run_lanes(mk, ex, a, z, 0, 1, 1.0)\n"),
]


@pytest.mark.parametrize("rel,source,rule", CAUGHT)
def test_the_scanner_catches_every_way_around_the_guard(rel, source, rule):
    found = scan(rel, source).findings
    assert any(f.rule == rule for f in found), (source, [str(f) for f in found])


@pytest.mark.parametrize("rel,source", PASSED)
def test_the_scanner_passes_what_study_4_may_do(rel, source):
    found = scan(rel, source).findings
    assert not found, [str(f) for f in found]


def test_the_draft_tolerance_is_one_call_with_an_end_at_the_cut_until_the_reconciliation_uses_load3():
    rel = "tests/test_tradeiq3_ind_st_b.py"
    ok = "from backtesting.research import tradeiq2_market as M2\nEND = '2026-11-13'\nmk = M2.load(s, end=END)\n"
    s = scan(rel, ok, drafts_ok=True)
    assert not s.findings and len(s.drafts) == 1
    for good in (ok.replace("end=END", "end='2026-11-13'"), ok.replace("end=END", "END"),
                 ok.replace("end=END", "end='2026-11-13 00:00'"), ok.replace("end=END", "end='2026-11-12 23:59'")):
        g = scan(rel, good, drafts_ok=True)
        assert g.drafts and not g.findings, good
    for bad in (ok.replace("'2026-11-13'", "'2026-11-14'"), ok.replace("end=END", ""),
                ok.replace("mk = M2.load(s, end=END)", "M2.run_exec(mk, ex, a, z)"),
                ok.replace("end=END", "end='2026-11-13 12:00'"),            # the date part alone is not the instant
                ok.replace("end=END", "'2026-11-13T06:00'"),
                ok.replace("END = '2026-11-13'", "END = '2026-11-13 23:59'"),
                ok.replace("end=END", "end='2026-11-13 00:00:01'"),
                ok.replace("end=END", "end=1794528000"),                    # not a string: not tolerated
                ok + "def f():\n    END = '2026-11-20'\n    return M2.load(s, end=END)\n",   # a rebinding in a function
                ok.replace("END = '2026-11-13'\n", "END = '2026-11-13'\nEND = '2026-11-20'\n"),
                ok.replace("end=END", "end='not a date'")):
        assert scan(rel, bad, drafts_ok=True).findings, bad
    assert scan(rel, ok, drafts_ok=False).findings                          # the reconciliation switched: a violation
    assert scan("tests/test_tradeiq3_filters.py", ok).findings               # not a port draft


# ───────────────────────────── the shim and its allow-list ─────────────────────────────

def test_the_shim_calls_only_its_allow_list_and_its_allow_list_names_only_what_it_calls():
    allow = allow_list()
    assert {"store.load_m1", "tradeiq_market.load_binance", "tradeiq_market._window_ix", "tradeiq_market.metrics",
            "tradeiq_market.account_curve", "tradeiq_market.unit_curve", "tradeiq_market.buy_and_hold",
            "tradeiq2_market._run_single", "tradeiq2_market._marks", "tradeiq2_market.Run2",
            "tradeiq2_market.COUNT_KEYS", "tradeiq2_market.r_stats", "tradeiq2_market._flat_trades",
            "balke._multi_kernel"} <= allow                                   # PREREG 4.1's table
    s = scan(_rel(SHIM))
    assert not s.findings, "\n".join(map(str, s.findings))
    assert s.used == allow, f"listed but not called: {sorted(allow - s.used)}; called: {sorted(s.used - allow)}"
    for entry in allow:                                                       # each names a real function of theirs
        mod, name = entry.split(".")
        assert hasattr(importlib.import_module(LONG[mod]), name), entry


def test_the_allow_list_is_forbidden_to_every_other_study_4_module():
    for entry in sorted(allow_list()):
        mod, name = entry.split(".")
        src = f"from backtesting.research import {mod} as Q\nQ.{name}\n" if mod != "store" else \
            f"from backtesting.data import store as Q\nQ.{name}\n"
        assert scan(MODULE, src).findings, entry


def test_every_frozen_module_outside_the_pure_ones_is_closed_but_for_its_allowed_names():
    """Rule 1's default: each module of the repository that is not study 4's, not one of the guarded five and not
    pure refuses its public functions (one of each is tried), except the names OTHER_ALLOW lists."""
    tried = 0
    for mod in _frozen_modules():
        if mod in PURE or mod in SHORT:
            continue
        tree = ast.parse(_module_file(mod).read_text(encoding="utf-8"))
        defs = [n.name for n in tree.body if isinstance(n, FUNCS + (ast.ClassDef,))]
        defined = defs + [t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
                          if isinstance(t, ast.Name)]
        allowed = OTHER_ALLOW.get(mod, set())
        for name in [n for n in defs if n not in allowed and not n.startswith("_")][:1]:
            assert scan(MODULE, f"import {mod} as Q\nQ.{name}()\n").findings, (mod, name)
            tried += 1
        for name in sorted(allowed):
            assert name in defined, (mod, name)                               # every allowed name exists
            assert not scan(MODULE, f"import {mod} as Q\nQ.{name}\n").findings, (mod, name)
    assert tried > 20


def test_the_pure_modules_load_and_score_nothing():
    """Every module of PURE passes the scan as if it were study 4 code: none of them references a loader, a scorer, an
    internal or a closed module's name, or calls study 2's Context.run."""
    for mod in sorted(PURE):
        f = _module_file(mod)
        assert f is not None, mod
        s = scan(_rel(f))
        assert not s.findings, "\n".join(map(str, s.findings))


# ───────────────────────────── every study 4 module and test ─────────────────────────────

def test_no_study_4_module_or_test_reaches_around_the_guard():
    files = study4_files()
    assert SHIM in files and SHIM_TEST in files and Path(__file__).resolve() in files
    found: List[Finding] = []
    for p in files:
        found += scan(_rel(p)).findings
    assert not found, "\n".join(map(str, found))


def test_the_equivalence_test_is_the_one_exception_and_names_only_dates_inside_2021_2023():
    tree = ast.parse(SHIM_TEST.read_text(encoding="utf-8"))
    fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
           and n.name.startswith(EQUIV_PREFIXES)]
    assert {n.name for n in fns} >= {"_equiv_check", "test_equivalence_synthetic_markets_inside_2021_2023",
                                     "test_equivalence_real_bars_2021_2023"}
    dates = [c.value for n in fns for c in ast.walk(n) if _str(c) and re.match(r"^\d{4}-\d{2}-\d{2}", c.value)]
    assert dates and all(EQUIV_SPAN[0] <= d[:10] <= EQUIV_SPAN[1] for d in dates), dates
    scorers = {f"{M_}.{x}" for x in STUDY2_SCORERS}
    s = scan(_rel(SHIM_TEST))
    called = set()
    for n in fns:
        for c in ast.walk(n):
            if isinstance(c, ast.Call):
                called |= s._dotted(c.func) & scorers
    assert called == scorers                                                  # all six, against their study 4 twins
    outside = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
               and not n.name.startswith(EQUIV_PREFIXES)]
    for n in outside:                                                         # nowhere else in the file
        for c in ast.walk(n):
            if isinstance(c, ast.Attribute):
                assert not (s._dotted(c) & scorers), (n.name, c.lineno)


def test_the_port_drafts_switch_to_load3_before_the_reconciliation_of_record():
    """PREREG 3.3's last item: the drafts' study-2 loads are tolerated until their reconciliation test uses load3.
    Pending ones are listed (a skip, not a failure: the reconciliation is another step's); none may remain once
    the reconciliation of record runs, when the tolerance ends by itself (test_the_draft_tolerance...)."""
    pending = []
    for p in study4_files():
        pending += scan(_rel(p)).drafts
    if pending:
        keys = sorted({DRAFT_FILE.match(f.path).group(1) for f in pending})
        pytest.skip(f"{len(pending)} draft load(s) of tradeiq2_market.load(..., end=2026-11-13) still to switch to "
                    f"load3, in the port tests of {', '.join(keys)}")
