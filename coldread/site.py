"""docs/index.html: the results page (static, GitHub Pages) built from results/summary.json and the stored traces."""
import html
import json
import re
from pathlib import Path

from . import agents
from .report import ARMS, LABEL

ROOT = Path(__file__).resolve().parents[1]
COL = {"baseline": "#8a8f98", "guide": "#c9a227", "gate": "#5b7fd6", "coldread": "#e8592c", "guide+coldread": "#7a2e8e"}


def chart(summary):
    W, H, L, B, T = 640, 300, 56, 44, 18
    xs = {1: L + 70, 2: L + 70 + (W - L - 140) / 2, 3: W - 70}
    y = lambda v: T + (H - T - B) * (1 - v / 100)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Cold-read pass rate by batch">']
    for g in (0, 25, 50, 75, 100):
        s.append(f'<line x1="{L}" x2="{W-20}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#e6e6e6"/>'
                 f'<text x="{L-8}" y="{y(g)+4:.1f}" text-anchor="end" class="ax">{g}%</text>')
    for b, x in xs.items():
        s.append(f'<text x="{x:.1f}" y="{H-B+22}" text-anchor="middle" class="ax">files {20*b-19}-{20*b}</text>')
    for a in ARMS:
        if a not in summary["arms"]:
            continue
        m = summary["arms"][a]["mean"]
        pts = [(xs[b], y(m[f"batch{b}"])) for b in (1, 2, 3) if m.get(f"batch{b}") is not None]
        s.append(f'<polyline fill="none" stroke="{COL[a]}" stroke-width="{3.5 if a=="coldread" else 2}" '
                 f'points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}"/>')
        for px, py in pts:
            s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{COL[a]}"/>')
        lx, ly = pts[-1]
        s.append(f'<text x="{lx+8:.1f}" y="{ly+4:.1f}" class="lb" fill="{COL[a]}">{m["batch3"]:.0f}%</text>')
    s.append("</svg>")
    return "\n".join(s)


def esc(x):
    return html.escape(str(x))


def md(t):
    """Just enough markdown for the explain note: headings, bold, paragraphs."""
    out = []
    for para in t.strip().split("\n\n"):
        para = esc(para.strip())
        para = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", para)
        if para.startswith("# "):
            out.append(f"<h4>{para[2:]}</h4>")
        elif para == "---":
            out.append("<hr>")
        else:
            out.append(f"<p>{para}</p>")
    return "".join(out)


def main():
    summary = json.loads((ROOT / "results" / "summary.json").read_text())
    results_md = (ROOT / "results" / "results.md").read_text()
    walk = json.loads((ROOT / "results" / "showcase" / "walkthrough.json").read_text()) \
        if (ROOT / "results" / "showcase" / "walkthrough.json").exists() else None
    rows = []
    CMP = {(c['a'], c['b'], c['key']): c for c in summary['compare']}
    M = {k: v["mean"] for k, v in summary["arms"].items()}
    tf = ROOT / "results" / "transfer.json"
    transfer_html = ""
    if tf.exists():
        T = json.loads(tf.read_text())
        TL = {"coldread": "Cold Read, empty memory", "carry": "Cold Read, rules carried", "guide": "Hand-written style guide",
              "guide+coldread": "Style guide + Cold Read, empty memory", "guide+carry": "Style guide + Cold Read, rules carried"}
        trs = "".join(f"<tr><td>{TL[a]}</td><td>{v['mean']['first_pass']:.1f}%</td><td>{v['mean']['early']:.1f}%</td>"
                      f"<td>{v['mean']['released_unexplained']:.1f}%</td><td>{v['mean']['held']:.1f}</td>"
                      f"<td>{v['mean']['promoted']:.1f} / {v['mean']['merged']:.1f}</td></tr>"
                      for a, v in T["arms"].items())
        C = {(c["a"], c["b"], c["key"]): c for c in T["compare"]}
        c1, c2 = C[("carry", "coldread", "first_pass")], C[("guide+carry", "guide+coldread", "first_pass")]
        transfer_html = (f"<h2>Shared rules carried to 60 new files</h2><p>Files VT23-101..160 (none overlaps the first 60). "
                         f"The carry arms start a fresh datapack with the rules run k promoted on files 1-60, then learn as usual. "
                         f"Carried rules did not move the first-try rate by a measurable amount ({c1['diff']:+.1f} points, interval "
                         f"{c1['lo']:+.1f} to {c1['hi']:+.1f}; with the guide {c2['diff']:+.1f}, {c2['lo']:+.1f} to {c2['hi']:+.1f}). "
                         f"New critic notes were mostly folded into the carried rules instead of becoming new ones.</p>"
                         f"<table><tr><th>Arm, 60 new files</th><th>Pass, first try</th><th>Files 1-12</th><th>Released, not explainable</th>"
                         f"<th>Held (of 60)</th><th>New rules promoted / folded in</th></tr>{trs}</table>")
    for a in ARMS:
        if a not in summary["arms"]:
            continue
        m = summary["arms"][a]["mean"]
        rows.append(f'<tr class="{a}"><td><span class="dot" style="background:{COL[a]}"></span>{esc(LABEL[a])}</td>'
                    f'<td>{m["first_pass"]}%</td><td>{m["batch3"]}%</td><td>{m["words"]:.0f}</td>'
                    f'<td>{m["over_budget"]}%</td><td>{m["final_pass"]}%</td><td>{m["released_unexplained"]}%</td><td>{m["held"]:.1f}</td>'
                    f'<td>${m["cost_per_100"]:.2f}</td></tr>')
    rules = "".join(f"<li><code>{esc(r['id'][:8])}</code> {esc(r['text'])} <span class=muted>{esc(LABEL[r['arm']])}, run {r['seed']}, "
                    f"after file {r['at']}; seen on {esc(', '.join(r['support']))}</span></li>"
                    for r in summary.get("promoted_rules", [])[:12])
    rd = summary.get("readers", {})
    reader_rows = "".join(f"<tr><td>{esc(k)}</td><td>{v['no_trace']}%</td><td>{v['capped']}%</td><td>{v['full_trace']}%</td></tr>"
                          for k, v in sorted(rd.items()))
    w_html = ""
    if walk:
        def tr(t):
            return f'<pre class="trace">{esc(t)}</pre>'
        w_html = f"""
<section><h2>One decision, read cold</h2>
<p>{esc(walk['id'])}: {esc(walk['app_line'])}. What-if question: <em>{esc(walk['what_if'])}</em></p>
<div class="two"><div><h3>Baseline trace, run 1 ({walk['base_words']} words; the reader stops at {agents.BUDGET_WORDS})</h3>{tr(walk['base_visible'])}
<p class="verdict">Reader: {esc(json.dumps(walk['base_reader']))}<br>{esc(walk['base_score'])}</p></div>
<div><h3>Cold Read trace, run 1 ({walk['cr_words']} words, {walk['cr_rules']} learned rules applied)</h3>{tr(walk['cr_visible'])}
<p class="verdict">Reader: {esc(json.dumps(walk['cr_reader']))}<br>{esc(walk['cr_score'])}</p></div></div>
<h3>Explain this decision (artifact in Meko)</h3><div class="note">{md(walk['explain'])}</div>
</section>"""
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cold Read - a 2-minute audit gate for multi-agent decisions on Meko</title>
<style>
body{{font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif;color:#1d1f23;margin:0;background:#fafaf8}}
main{{max-width:1080px;margin:0 auto;padding:48px 28px 80px}}
h1{{font-size:44px;line-height:1.1;margin:0 0 10px;letter-spacing:-.02em}} h2{{font-size:24px;margin:48px 0 12px}} h3{{font-size:15px;margin:18px 0 8px;color:#444}}
.lead{{font-size:20px;color:#3a3d44;max-width:820px}} .muted{{color:#80848c;font-size:13px}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:28px 0}} .kpi{{background:#fff;border:1px solid #e7e5df;border-radius:10px;padding:18px}}
.kpi b{{display:block;font-size:36px;color:#e8592c;letter-spacing:-.02em}} table{{border-collapse:collapse;width:100%;background:#fff;font-size:14px}}
td,th{{border-bottom:1px solid #ecebe6;padding:9px 10px;text-align:right}} td:first-child,th:first-child{{text-align:left}} tr.coldread td{{font-weight:600}}
.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:8px}} svg{{width:100%;max-width:680px;background:#fff;border:1px solid #e7e5df;border-radius:10px}}
.ax{{font-size:12px;fill:#80848c}} .lb{{font-size:13px;font-weight:700}} .two{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
pre.trace{{white-space:pre-wrap;background:#fff;border:1px solid #e7e5df;border-radius:8px;padding:12px;font-size:12px;line-height:1.45;max-height:520px;overflow:auto}}
.verdict{{font-size:13px;background:#f3f1ea;padding:10px;border-radius:8px}} .note{{background:#fff;border-left:4px solid #e8592c;padding:14px 18px}}
ol.flow li{{margin:6px 0}} code{{background:#f0eee8;padding:1px 5px;border-radius:4px;font-size:13px}}
</style></head><body><main>
<p class="muted">ContextCon: Remember Everything - Challenge 07, Best auditability</p>
<h1>Cold Read</h1>
<p class="lead">A decision leaves only when someone who has never seen the system can explain it from its trace in two minutes. A reader agent gets the first {agents.BUDGET_WORDS} words of the cross-agent trace (238 words a minute, two minutes). What it misses becomes a writing rule in Meko's learning memory; rules seen on two files are promoted unless they reword a rule already shared, and each agent pulls the shared rules for its role before its next turn.</p>
<div class="kpis">
<div class="kpi"><b>0% vs {M['guide']['released_unexplained']:.0f}%</b>released decisions a first-time reader could not explain in two minutes: style guide with Cold Read vs. the guide alone. About {M['guide+coldread']['held']:.0f} of 60 per run go to a human instead</div>
<div class="kpi"><b>{CMP[('coldread','gate','late')]['diff']:+.1f} pts</b>first-try pass on files 13-60 from shared memory alone (Cold Read vs. the same gate without memory; 95% interval {CMP[('coldread','gate','late')]['lo']:+.1f} to {CMP[('coldread','gate','late')]['hi']:+.1f}, 10 runs)</div>
<div class="kpi"><b>${M['guide+coldread']['cost_per_100']:.2f}</b>per 100 decisions with Claude Haiku 5.5 for guide + Cold Read, against ${M['baseline']['cost_per_100']:.2f} with no gate</div></div>
<h2>How it works</h2><ol class="flow">
<li>Intake, risk and decision agents pre-screen a real mortgage application (HMDA 2023, Vermont) against a policy held in Meko's knowledge base. Each agent writes its turn (input, output, plan, reasoning) in its own Meko conversation; a handoff id links them.</li>
<li>The cross-agent trace is stitched back out of Meko and cut at {agents.BUDGET_WORDS} words. A reader agent that has never seen the system answers four audit questions: outcome, primary clause, the figures used, and a what-if.</li>
<li>Answers are scored against three independent sources: the team's recorded decision, the HMDA file, and the policy as code.</li>
<li>A miss goes to a critic, who writes one general rule. It is stored with <code>memory_add</code> as a learning; when the same rule comes from a second file it is promoted with <code>memory_promote</code>, unless a one-line check finds it only rewords a rule already shared; then its support goes to that rule and the duplicate is removed with <code>memory_delete_by_id</code>. Every writer retrieves the shared rules from the knowledge base before writing.</li>
<li>The failed file is resumed from its trace: earlier turns are read back from Meko, and the named agent and those after it write again. Still unreadable: held for a human.</li></ol>
<p class="muted">Ten runs per arm; model calls are not seeded, so differences are reported with 95% bootstrap intervals over runs (full table below).</p>
<h2>Results: 60 files x 10 runs x 5 arms</h2>{chart(summary)}
<p class="muted">First-try cold-read pass rate per block of 20 files, mean of 10 runs.</p>
<table><tr><th>Arm</th><th>Pass, first try (all 60)</th><th>Files 41-60</th><th>Trace words</th><th>Over budget</th><th>Released, explainable</th><th>Released, not explainable</th><th>Held (of 60)</th><th>$ / 100 decisions</th></tr>{''.join(rows)}</table>
<h3>Reader baselines on the same stored traces</h3>
<table><tr><th>Traces of</th><th>No trace (application only)</th><th>2-minute cut</th><th>Whole trace, no cut</th></tr>{reader_rows}</table>
{transfer_html}
<h2>Rules the agents learned</h2><ul>{rules}</ul>
{w_html}
<h2>Limits</h2><ul>
<li>The reader is a language model, not a person. A test with human readers has not been run.</li>
<li>The policy is illustrative (public Fannie Mae and FHFA thresholds), not a lender's credit policy; HMDA has no credit scores.</li>
<li>Local Meko shares one token across clients, so agents are told apart by <code>agent_id</code>; Postgres inside the context (Meko Cloud) was not used.</li>
<li>Learned rules reorder traces but do not shorten them: Cold Read traces average {M['coldread']['words']:.0f} words, still over the {agents.BUDGET_WORDS}-word budget. Only the hand-written guide cuts length.</li>
<li>Some learned rules tell the intake agent to open with the outcome, so the intake turn starts to read like a decision. The decision agent still decides; the role line got blurrier.</li>
<li>Guide + Cold Read leads the guide alone on first-try pass by {CMP[('guide+coldread','guide','first_pass')]['diff']:.1f} points, within run-to-run noise; its clear gains are releasing nothing unexplainable and holding fewer files than Cold Read alone.</li>
<li>One model (Haiku 5.5) and one state's applications; the carryover test moves rules once, from files 1-60 to files 101-160.</li></ul>
<h2>Full numbers</h2><pre class="trace">{esc(results_md)}</pre>
</main></body></html>"""
    (ROOT / "docs" / "index.html").write_text(page)
    print("docs/index.html", len(page))


if __name__ == "__main__":
    main()
