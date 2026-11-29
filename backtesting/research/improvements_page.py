"""
One small page: each bot design's equity over the last 1 and 5 years, beside the best filter finalist of the two filter
rounds (study 3, rounds 1 and 2) that ended above it, if one did.

    python3 -B -m backtesting.research.improvements_page [--out backtest_results/compare/improvements.html]

Twelve charts: gold Top 1, Top 2 and V3-lite; BTC Turtle System 1 + bot votes ("Turtle 1"), Turtle System 2 + bot votes
("Turtle 2", the live bots' Turtle) and Top 2; each on the comparison page's windows 1y and 5y. The design is drawn as
FINAL10 published it (`final10`; the rounds' own BASE rows equal it to the cent); the candidates are the finalists the
filter rounds built on that design (`bot_filters`, `bot_filters_trend`). A finalist counts as above the design when its
final equity is at least $1 more (one ended equal to the cent). The figures are the comparison page's metrics rows
(account basis, x1.0); the lines are its daily curves. Each chart is its own $2,000 account started on the window's
first day. Reads only the contract files in ``backtest_results/compare/data/`` (fields: README.md beside it).
"""
from __future__ import annotations

import argparse
import html
import json
from datetime import date
from pathlib import Path
from typing import List, Optional

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "backtest_results" / "compare" / "data"
OUT = REPO / "backtest_results" / "compare" / "improvements.html"
WINDOWS = ("1y", "5y")
MIN_GAIN = 1.0                      # dollars: a finalist equal to the cent is not above its design
ROUND = {"bot_filters": "study 3, round 1", "bot_filters_trend": "study 3, round 2"}

DESIGNS = [
    dict(sym="XAUUSDm", name="Top 1", base="final10:XAUUSDm|Top 1", cands=[
        ("bot_filters:xau_top1|LGATE200-H1", "+ 1H longs only above the MA200 (LGATE200-H1)"),
        ("bot_filters:xau_top1|LGATE200-H1&QQE-H4", "+ 1H MA200 long gate and 4H QQE MOD colour (LGATE200-H1&QQE-H4)"),
        ("bot_filters_trend:xau_top1|ST-H4", "+ 4H Supertrend direction (ST-H4)"),
        ("bot_filters_trend:xau_top1|PPST-H1", "+ 1H Pivot Point SuperTrend trend (PPST-H1)")]),
    dict(sym="XAUUSDm", name="Top 2", base="final10:XAUUSDm|Top 2", cands=[
        ("bot_filters:xau_top2|SLOPE100-D1", "+ daily MA100 slope (SLOPE100-D1)"),
        ("bot_filters:xau_top2|MSD-D1", "+ daily Market Structure Dashboard (MSD-D1)"),
        ("bot_filters_trend:xau_top2|SMB-D1", "+ daily Smart Money Breakout last break (SMB-D1)"),
        ("bot_filters_trend:xau_top2|PPST-D1&RMI-D1", "+ daily Pivot Point SuperTrend and RMI Trend Sniper (PPST-D1&RMI-D1)"),
        ("bot_filters_trend:xau_top2_s100|SMB-D1", "+ daily MA100 slope and Smart Money Breakout (SLOPE100-D1, SMB-D1)")]),
    dict(sym="XAUUSDm", name="V3-lite", base="final10:XAUUSDm|V3-lite", cands=[],
         none="Neither round produced a V3-lite finalist. Round 1's only candidate, the 4H QQE MOD, did slightly better "
              "on the years it was tried on but was dropped at its raw-tick re-check (up in 4 periods of 5, against 5). "
              "In round 2 no filter did better. So there is no filter line to draw."),
    dict(sym="BTCUSDm", name="Turtle 1", sub="System 1 + bot votes", base="final10:BTCUSDm|Turtle + bot votes",
         cands=[], none="No filter study was run on Turtle System 1: both filter rounds used Turtle System 2, the one "
                        "the live bots run."),
    dict(sym="BTCUSDm", name="Turtle 2", sub="System 2 + bot votes", base="final10:BTCUSDm|Turtle [alt] + bot votes",
         cands=[
             ("bot_filters:btc_turtle|SGATE200-D1", "+ daily shorts only below the MA200 (SGATE200-D1)"),
             ("bot_filters:btc_turtle|SGATE200-D1&LARSI-H1",
              "+ daily MA200 short gate and 1H Laguerre RSI side (SGATE200-D1&LARSI-H1)"),
             ("bot_filters_trend:btc_turtle|PSX-H1&SMB-H4",
              "+ 1H Precision Sniper and 4H Smart Money Breakout (PSX-H1&SMB-H4)"),
             ("bot_filters_trend:btc_turtle|SMB-H4&ADX20-H4",
              "+ 4H Smart Money Breakout and 4H ADX above 20 (SMB-H4&ADX20-H4)")]),
    dict(sym="BTCUSDm", name="Top 2", base="final10:BTCUSDm|Top 2", cands=[
        ("bot_filters:btc_top2|QQE-H4", "+ 4H QQE MOD colour (QQE-H4)")]),
]

# what an exam word means for a live change, in the owner's terms (the rounds' RESULTS.md, section 1)
VERDICT = {
    "fail": "Failed the test on years it had not seen ({rnd}), so it is not recommended.",
    "pass:bot_filters": "Passed its test on years it had not seen ({rnd}).",
    "pass:bot_filters_trend": "Passed only because, on the one clean test period, it traded exactly like your bot, so "
                              "it cannot support a live change ({rnd}).",
    "": "Information only: never a candidate for the live bot on its own ({rnd}).",
}


def _src(series_id: str) -> str:
    return series_id.split(":", 1)[0]


def load(data: Path = DATA):
    mets, sers, curves = [], [], []
    for sid in ("final10", "bot_filters", "bot_filters_trend"):
        m = pd.read_csv(data / f"{sid}__metrics.csv", dtype=str, keep_default_na=False)
        mets.append(m[(m.basis == "account") & (m.cost.astype(float) == 1.0) & m.window.isin(WINDOWS)])
        sers.append(pd.read_csv(data / f"{sid}__series.csv", dtype=str, keep_default_na=False))
        for w in WINDOWS:
            c = pd.read_csv(data / f"{sid}__curves_{w}.csv.gz", dtype={"series_id": str, "date": str})
            curves.append(c.assign(window=w))
    return pd.concat(mets), pd.concat(sers), pd.concat(curves)


def _metric(m: pd.DataFrame, sid: str, w: str) -> Optional[dict]:
    r = m[(m.series_id == sid) & (m.window == w)]
    if len(r) != 1:
        return None
    r = r.iloc[0]
    return dict(final=float(r.final_usd), dd=float(r.max_dd_pct), trades=int(float(r.trades)), start=r.start, end=r.end)


def _curve(c: pd.DataFrame, sid: str, w: str):
    x = c[(c.series_id == sid) & (c.window == w)].sort_values("date")
    return list(x.date), [round(float(v)) for v in x.equity_usd]


def pick(m: pd.DataFrame, design: dict, w: str):
    """The design's row on ``w``, every candidate at least MIN_GAIN above it (best first), and every candidate."""
    base = _metric(m, design["base"], w)
    rows = []
    for sid, label in design["cands"]:
        r = _metric(m, sid, w)
        if r is not None:
            rows.append(dict(sid=sid, label=label, gain=round(r["final"], 2) - round(base["final"], 2), **r))
    above = sorted([r for r in rows if r["gain"] >= MIN_GAIN], key=lambda r: -r["final"])   # stable: list order on ties
    return base, above, rows


def _tag(word: str, sid: str) -> str:
    """A finalist's exam reading in a few words (the rounds' RESULTS.md, section 1)."""
    if word == "fail":
        return "failed the test"
    if word == "pass" and _src(sid) == "bot_filters_trend":
        return "passed only because the clean test never tested it"
    return "passed the test" if word == "pass" else "information only"


def _usd(v: float) -> str:
    return f"${v:,.0f}"


def _day(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def _others(above: List[dict], exam: dict) -> str:
    """'3 other filters also ended above it; all failed the test too.' (the owner asked for the best line only)"""
    if not above:
        return ""
    tags = [_tag(exam.get(r["sid"], ""), r["sid"]) for r in above]
    n = len(above)
    head = f"{n} other filter{'s' if n > 1 else ''} also ended above it"
    if len(set(tags)) == 1:
        tail = f"; {'all' if n > 1 else 'it'} {tags[0]} too." if tags[0] == "failed the test" else f": {tags[0]}."
        return head + tail
    parts = [f"{tags.count(t)} {t}" for t in dict.fromkeys(tags)]
    return head + ": " + "; ".join(parts) + "."


def build(data: Path = DATA, out: Path = OUT) -> List[dict]:
    m, s, c = load(data)
    exam = dict(zip(s.series_id, s.exam))
    cards, blobs, records = [], [], []
    for d in DESIGNS:
        for w in WINDOWS:
            base, above, rows = pick(m, d, w)
            best = above[0] if above else None
            k = len(blobs)
            bd, bv = _curve(c, d["base"], w)
            series = [dict(name="Your bot", kind="base", d=bd, v=bv, final=base["final"])]
            if best:
                fd, fv = _curve(c, best["sid"], w)
                series.append(dict(name="Best filter", kind="filter", d=fd, v=fv, final=best["final"]))
            blobs.append(dict(series=series))
            years = "1 year" if w == "1y" else "5 years"
            name = d["name"]
            lines = [f'<li><span class="key base"></span><b>{html.escape(name)}</b> (your bot): '
                     f'<b>{_usd(base["final"])}</b> · max DD {base["dd"]:.1f}% · {base["trades"]:,} trades</li>']
            if best:
                gain = round(best["final"]) - round(base["final"])           # the difference of the two figures shown
                profit = round(base["final"]) - 2000
                more = f"+{_usd(gain)}" + (f" ({100.0 * gain / profit:.0f}% more profit)" if profit > 0 else "")
                lines.append(f'<li><span class="key filter"></span>{html.escape(name)} {html.escape(best["label"])}: '
                             f'<b>{_usd(best["final"])}</b> · max DD {best["dd"]:.1f}% · {best["trades"]:,} trades · '
                             f'<b>{more}</b></li>')
                word = exam.get(best["sid"], "")
                key = "fail" if word == "fail" else (f"pass:{_src(best['sid'])}" if word == "pass" else "")
                verdict = VERDICT[key].format(rnd=ROUND[_src(best["sid"])])
                note = f'<p class="verdict {"ok" if key == "pass:bot_filters" else "bad"}">{html.escape(verdict)}</p>'
                rest = _others(above[1:], exam)
                if rest:
                    note += f'<p class="small">{html.escape(rest)}</p>'
            elif rows:
                level = any(abs(round(r["gain"], 2)) < MIN_GAIN for r in rows)
                note = ('<p class="verdict none">No filter ended above your bot here'
                        + (" (one ended level with it)." if level else ".") + "</p>")
                msd = next((r for r in rows if r["sid"] == "bot_filters:xau_top2|MSD-D1"), None)
                if msd and msd["dd"] < base["dd"]:
                    note += ('<p class="small">Smaller drawdown, less profit: Top 2 + daily Market Structure Dashboard '
                             f'(MSD-D1, which passed its round 1 test) ended '
                             f'{_usd(round(base["final"]) - round(msd["final"]))} lower, with max DD {msd["dd"]:.1f}% '
                             f'against {base["dd"]:.1f}%.</p>')
            else:
                note = f'<p class="verdict none">{html.escape(d["none"])}</p>'
            span = f'{_day(base["start"])} – {_day(base["end"])}'
            if d.get("sub"):
                span = f'{html.escape(d["sub"])} · {span}'
            label = (f'{name}, last {years}: your bot {_usd(base["final"])}'
                     + (f'; best filter {_usd(best["final"])}' if best else "; no filter above it"))
            cards.append(f'''<article class="card">
  <h3>{html.escape(name)} · last {years}</h3><p class="span">{span}</p>
  <div class="fig" data-k="{k}" role="img" aria-label="{html.escape(label)}"><svg></svg><div class="tip" hidden></div></div>
  <ul class="sum">{"".join(lines)}</ul>
  {note}
</article>''')
            records.append(dict(symbol=d["sym"], design=name, window=w, base=d["base"], base_final=base["final"],
                                base_dd=base["dd"], best=best["sid"] if best else "",
                                best_final=best["final"] if best else None, best_dd=best["dd"] if best else None,
                                above=[r["sid"] for r in above]))
    gold, btc = "".join(cards[:6]), "".join(cards[6:])
    shown = [r for r in records if r["best"]]
    bots = list(dict.fromkeys((r["symbol"], r["design"]) for r in shown))
    who = []
    for sym, word in (("XAUUSDm", "gold"), ("BTCUSDm", "BTC")):
        groups: dict = {}
        for (s_, n_) in bots:
            if s_ == sym:
                ws = tuple(r["window"] for r in shown if (r["symbol"], r["design"]) == (s_, n_))
                groups.setdefault(ws, []).append(n_)
        for ws, names in groups.items():
            when = "1 and 5 years" if len(ws) == 2 else ("1 year only" if ws == ("1y",) else "5 years only")
            who.append(" and ".join(names) + f" on {word} ({when})")
    words = {exam.get(r["best"], "") for r in shown}
    blue = ("Each blue line failed the test on years it had not seen." if words == {"fail"} else
            "The verdict on years they had not seen is under each chart.")
    page = (TEMPLATE.replace("__GOLD__", gold).replace("__BTC__", btc).replace("__N__", str(len(bots)))
            .replace("__WHO__", html.escape("; ".join(who))).replace("__BLUE__", blue)
            .replace("__DATA__", json.dumps(blobs, separators=(",", ":"))))
    Path(out).write_text(page, encoding="utf-8")
    return records


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Did a filter beat your bots?</title>
<style>
/* VOICE: a newspaper graphics desk, plain. IDEA: a contact sheet of before/after equity lines. PICTURE: twelve small
   line charts, your bot in ink, the best filter in blue. COLOUR and TYPE: the comparison page's palette and ink, system
   sans. LAYOUT: gold then BTC, one row per bot, 1 year left and 5 years right; one column on phones. */
:root{color-scheme:light;--bg:#f9f9f9;--card:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;
  --blue:#257de0;--bad:#b42318;--ok:#067647}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#0b0b0b;--card:#191919;
  --ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;--blue:#338ced;--bad:#f97066;--ok:#47cd89}}
:root[data-theme=dark]{color-scheme:dark;--bg:#0b0b0b;--card:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;
  --axis:#474747;--blue:#338ced;--bad:#f97066;--ok:#47cd89}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-x:clip}
header,section,footer{max-width:1240px;margin:0 auto;padding:0 max(4vw,16px)}
header{padding-top:clamp(20px,4vw,44px)}
h1{font-size:clamp(26px,3.4vw,40px);line-height:1.08;margin:0 0 10px;text-wrap:balance}
.lede{color:var(--ink2);max-width:72ch;margin:0 0 10px}
.legend{display:flex;gap:8px 20px;flex-wrap:wrap;font-size:14px;margin:0 0 14px;color:var(--ink)}
.legend span{white-space:nowrap}
.bottom{border-left:4px solid var(--ink);background:var(--card);padding:12px 16px;margin:0 0 8px;max-width:80ch}
h2{font-size:24px;margin:30px 0 12px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
@media(max-width:760px){.grid{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--card);border-radius:10px;padding:14px 16px 12px}
.card h3{font-size:17px;margin:0}.span{color:var(--ink2);font-size:13px;margin:0 0 6px}
.fig{position:relative;height:250px;touch-action:pan-y}
.fig>svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.tip{position:absolute;pointer-events:none;background:var(--card);border:1px solid var(--axis);border-radius:6px;
  padding:6px 8px;font-size:13px;line-height:1.35;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.12)}
.sum{list-style:none;padding:0;margin:8px 0 4px;font-size:14px}.sum li{margin:3px 0}
.key{display:inline-block;width:18px;height:0;border-top:3px solid var(--ink);vertical-align:middle;margin-right:6px}
.key.filter{border-top-color:var(--blue)}.key.start{border-top:2px dashed var(--ink2)}
.verdict{font-size:14px;margin:6px 0 2px}.verdict.bad{color:var(--bad)}.verdict.ok{color:var(--ok)}
.verdict.none{color:var(--ink2)}
.small{font-size:13px;color:var(--ink2);margin:4px 0 0}
footer{color:var(--ink2);font-size:13px;padding-top:24px;padding-bottom:40px}
footer p{max-width:100ch}
svg text{fill:var(--ink2);font-size:12px}
</style></head><body>
<header>
<h1>Did any filter beat your bots? The last 1 and 5 years</h1>
<p class="lede">Each chart is its own $2,000 account started on the chart's first day (the broker's spread, no swap; the
lot grows with the balance), so the 1-year chart is not the last part of the 5-year one. Hover or tap a chart to read
the values.</p>
<p class="legend"><span><span class="key base"></span>Your bot as it runs today</span>
<span><span class="key filter"></span>Best filter that ended above it (study 3, rounds 1 and 2)</span>
<span><span class="key start"></span>The $2,000 start</span></p>
<p class="bottom"><b>Bottom line:</b> __N__ of the 6 bots had a filter that ended above them: __WHO__. But these are the
same years the filters were picked on, so they are expected to look better here. __BLUE__ <b>Your bots stay as they
are.</b></p>
</header>
<section><h2>Gold (XAUUSDm)</h2><div class="grid">__GOLD__</div></section>
<section><h2>BTC (BTCUSDm)</h2><div class="grid">__BTC__</div></section>
<footer>
<p><b>Where the numbers come from.</b> The comparison page's files (<code>backtest_results/compare/data/</code>:
<code>final10</code>, <code>bot_filters</code>, <code>bot_filters_trend</code>), account basis, x1.0 costs. The final
equity, max drawdown and trades are its metrics rows; the lines are its end-of-day curves. Max drawdown is measured on
every second or tick (on M1 bars for the Turtles), so it is deeper than the end-of-day lines suggest. For the
tick-replayed bots (all but the Turtles) the 1-year final equity and max drawdown are the median of eight replays with
different loop timings; the trade count and the line are the middle replay's, and the line's end differs from the figure
by less than 0.5%.</p>
<p><b>Which filters were candidates.</b> Every finalist that study 3's two rounds built on that bot. One counts as above
the bot when it ended at least $1 higher; the best of those is drawn. Both windows lie inside the years the filters were
chosen on (2021 to 13 Nov 2026). The test on years they had not seen is each round's sealed exam (its
<code>RESULTS.md</code>). Built by <code>backtesting/research/improvements_page.py</code>.</p>
</footer>
<script type="application/json" id="data">__DATA__</script>
<script>
{
const DATA = JSON.parse(document.getElementById("data").textContent);
const NS = "http://www.w3.org/2000/svg";
const DAY = 864e5;
const t = s => Date.parse(s + "T00:00:00Z");
const usd = v => "$" + Math.round(v).toLocaleString("en-US");
const fmtDay = ms => new Date(ms).toLocaleDateString("en-GB", {day: "numeric", month: "short", year: "numeric", timeZone: "UTC"});
const month = ms => new Date(ms).toLocaleDateString("en-US", {month: "short", timeZone: "UTC"}) + " '" + String(new Date(ms).getUTCFullYear()).slice(2);
function el(name, attrs, parent, style) { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); if (style) for (const k in style) e.style[k] = style[k]; if (parent) parent.appendChild(e); return e; }
function niceStep(span, n) { const raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return Math.max(1, (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p); }
const COL = {base: "var(--ink)", filter: "var(--blue)"};
function draw(fig) {
  const blob = DATA[+fig.dataset.k], svg = fig.querySelector("svg"), tip = fig.querySelector(".tip");
  const W = svg.clientWidth, H = svg.clientHeight; if (!W || !H) return;
  svg.innerHTML = "";
  const narrow = W < 420, L = narrow ? 46 : 58, R = narrow ? 54 : 66, T = 10, B = 24;
  const S = blob.series.map(s => ({...s, x: s.d.map(t)}));
  const x0 = Math.min(...S.map(s => s.x[0])); let x1 = Math.max(...S.map(s => s.x[s.x.length - 1])); if (x1 <= x0) x1 = x0 + DAY;
  let lo = 2000, hi = 2000; for (const s of S) for (const v of s.v) { if (v < lo) lo = v; if (v > hi) hi = v; }
  const step = niceStep(hi - lo || 1, narrow ? 3 : 4); lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
  if (hi - lo < step) { lo -= step; hi += step; }
  const X = v => L + (v - x0) / (x1 - x0) * (W - L - R), Y = v => T + (hi - v) / (hi - lo) * (H - T - B);
  const kfmt = hi >= 10000;
  for (let v = lo; v <= hi + 1e-9; v += step) {
    el("line", {x1: L, x2: W - R, y1: Y(v), y2: Y(v), "stroke-width": 1}, svg, {stroke: "var(--grid)"});
    const tx = el("text", {x: L - 6, y: Y(v) + 4, "text-anchor": "end"}, svg);
    tx.textContent = v === 0 ? "$0" : kfmt ? "$" + (+(v / 1000).toFixed(1)) + "K" : usd(v);
  }
  el("line", {x1: L, x2: W - R, y1: Y(2000), y2: Y(2000), "stroke-width": 1.25, "stroke-dasharray": "5 4"}, svg, {stroke: "var(--ink2)"});
  const span = (x1 - x0) / DAY, d0 = new Date(x0), ticks = [];
  if (span > 400) { for (let y = d0.getUTCFullYear() + 1; Date.UTC(y, 0, 1) <= x1; y++) ticks.push([Date.UTC(y, 0, 1), String(y)]); }
  else { for (let m = 1; m <= 13; m++) { const ms = Date.UTC(d0.getUTCFullYear(), d0.getUTCMonth() + m, 1); if (ms > x1) break; if ((d0.getUTCMonth() + m) % (narrow ? 3 : 2) === 0) ticks.push([ms, month(ms)]); } }
  for (const [ms, lab] of ticks) { const tx = el("text", {x: X(ms), y: H - 6, "text-anchor": "middle"}, svg); tx.textContent = lab; }
  const two = S.length > 1, ends = [];
  // the filter first and wider, your bot on top and thinner: where they are the same, a dark line with a blue edge
  for (const s of [...S].sort((a, b) => (a.kind === "filter" ? 0 : 1) - (b.kind === "filter" ? 0 : 1))) {
    let dpath = ""; for (let i = 0; i < s.v.length; i++) dpath += (i ? "L" : "M") + X(s.x[i]).toFixed(1) + " " + Y(s.v[i]).toFixed(1);
    const w = !two ? 2 : (s.kind === "filter" ? 3.25 : 1.6);
    el("path", {d: dpath, fill: "none", "stroke-width": w, "stroke-linejoin": "round", "stroke-linecap": "round"}, svg, {stroke: COL[s.kind]});
    ends.push({s, y: Y(s.v[s.v.length - 1])});
  }
  ends.sort((a, b) => a.y - b.y); for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;
  for (const e of ends) { const tx = el("text", {x: W - R + 6, y: e.y + 4, "font-weight": 600}, svg, {fill: COL[e.s.kind]}); tx.textContent = usd(e.s.final); }
  const cross = el("line", {y1: T, y2: H - B, "stroke-width": 1, visibility: "hidden"}, svg, {stroke: "var(--axis)"});
  const dots = S.map(s => el("circle", {r: 4, "stroke-width": 2, visibility: "hidden"}, svg, {fill: COL[s.kind], stroke: "var(--card)"}));
  const hit = el("rect", {x: L, y: T, width: W - L - R + 10, height: H - T - B, fill: "transparent"}, svg);
  const near = (arr, v) => { let a = 0, b = arr.length - 1; if (v <= arr[0]) return 0; if (v >= arr[b]) return b; while (b - a > 1) { const m = (a + b) >> 1; if (arr[m] < v) a = m; else b = m; } return v - arr[a] < arr[b] - v ? a : b; };
  const show = ev => {
    const r = svg.getBoundingClientRect();
    const ms = Math.min(x1, Math.max(x0, x0 + (ev.clientX - r.left - L) / (W - L - R) * (x1 - x0)));
    const rows = S.map((s, j) => { const i = near(s.x, ms); dots[j].setAttribute("cx", X(s.x[i])); dots[j].setAttribute("cy", Y(s.v[i])); dots[j].setAttribute("visibility", "visible"); return [s, i]; });
    const xi = X(rows[0][0].x[rows[0][1]]);
    cross.setAttribute("x1", xi); cross.setAttribute("x2", xi); cross.setAttribute("visibility", "visible");
    tip.innerHTML = ""; const head = document.createElement("div"); head.textContent = fmtDay(rows[0][0].x[rows[0][1]]); head.style.fontWeight = "600"; tip.appendChild(head);
    for (const [s, i] of rows) { const line = document.createElement("div"); line.textContent = s.name + ": " + usd(s.v[i]); line.style.color = COL[s.kind]; tip.appendChild(line); }
    tip.hidden = false; const tw = tip.offsetWidth; tip.style.left = (xi + 12 + tw > W ? xi - 12 - tw : xi + 12) + "px"; tip.style.top = T + 4 + "px";
  };
  const hide = () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); dots.forEach(d => d.setAttribute("visibility", "hidden")); };
  hit.addEventListener("pointermove", show);
  hit.addEventListener("pointerdown", show);
  hit.addEventListener("pointerleave", ev => { if (ev.pointerType === "mouse") hide(); });
  fig.hideTip = hide;
}
const figs = document.querySelectorAll(".fig");
const ro = new ResizeObserver(entries => { for (const e of entries) draw(e.target); });
figs.forEach(f => ro.observe(f));
document.addEventListener("pointerdown", ev => { const own = ev.target.closest ? ev.target.closest(".fig") : null; figs.forEach(f => { if (f !== own && f.hideTip) f.hideTip(); }); });
}
</script>
</body></html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--data", type=Path, default=DATA)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    recs = build(a.data, a.out)
    for r in recs:
        print(f"{r['symbol']} {r['design']} {r['window']}: base ${r['base_final']:,.2f}"
              + (f"; best {r['best'].split(':', 1)[1]} ${r['best_final']:,.2f}" if r["best"] else "; no filter above it"))
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
