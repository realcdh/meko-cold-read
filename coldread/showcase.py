"""Build the theme-07 deliverables from one Cold Read run's traces and store them in Meko as artifacts:
an 'explain this decision' note per decision (for a non-technical reader) and an audit report
generated from trace data. Copies go to results/showcase/."""
import argparse
import base64
import json
from collections import Counter, defaultdict
from pathlib import Path

from . import agents, llm, meko
from .run import ROOT, Ctx, trace_from_meko


def put(dp, conv, name, text):
    return meko.call("artifact_put", datapack_id=dp, agent_id="auditor", conversation_id=conv, filename=name,
                     content_type="text/markdown",
                     content_base64=base64.b64encode(text.encode()).decode())


def turn_calls(dp, conv):
    th = meko.rest(f"/datapacks/{dp}/conversations/{conv}")["data"]["conversation"]["thread"]
    calls = [c for t in th for c in t.get("calls", [])]
    return Counter(c["tool"] for c in calls), sum(c.get("ms", 0) for c in calls)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(ROOT / "results" / "runs" / f"coldread_s{a.seed}.jsonl")]
    dp = rows[0]["datapack"]
    apps = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "applications.jsonl")}
    out = ROOT / "results" / "showcase"
    out.mkdir(parents=True, exist_ok=True)
    conv = meko.call("conversation_create", datapack_id=dp, agent_id="auditor", title="audit report and explain notes")["id"]
    ctx = Ctx("coldread", a.seed, dp)
    ctx.usage = defaultdict(list)
    picked = rows[-a.n:]
    notes = []
    for r in picked:
        convs = r["retry"]["convs"] if r.get("retry") else r["convs"]
        ctx.app = apps[r["id"]]
        msgs = trace_from_meko(ctx, convs)
        trace = agents.render_trace(msgs)
        text, usage = llm.complete(agents.EXPLAIN_SYS, "Decision trace:\n\n" + trace, max_tokens=400)
        ctx.usage["explainer"].append(usage)
        note = f"# Explain this decision: {r['id']}\n\n{text.strip()}\n\n---\nBuilt from the Meko trace " \
               f"(conversations {', '.join(convs[k] for k in agents.ROLES)}) by the explainer agent.\n"
        art = put(dp, conv, f"explain-{r['id']}.md", note)
        (out / f"explain-{r['id']}.md").write_text(note)
        notes.append((r, art["artifact_id"]))
        print("explain", r["id"], art["artifact_id"], flush=True)
    # audit report, from trace data only
    L = [f"# Audit report: Cold Read run {a.seed}", "",
         f"Datapack `{dp}`. {len(rows)} pre-screen decisions by the intake, risk and decision agents; every turn, "
         "memory write and promotion below comes from the run log (results/runs), which records the Meko conversation, "
         "memory and artifact ids; Meko call counts are read from Meko's REST API.", ""]
    released = sum(r["final_pass"] for r in rows)
    held = [r for r in rows if r["held"]]
    retried = [r for r in rows if r.get("retry")]
    L += ["## Summary", "",
          f"- Decisions: {len(rows)}; outcomes {dict(Counter(r['team_final'][0] for r in rows))}",
          f"- Passed the cold read on the first try: {sum(r['first']['pass'] for r in rows)}",
          f"- Resumed from the trace after a failed read: {len(retried)} (from the "
          f"{dict(Counter(r['retry']['from'] for r in retried))} agent)",
          f"- Released after the gate: {released}; held for a human underwriter: {len(held)}",
          f"- Learnings written by the auditor: {sum(1 for r in rows if r.get('learning') and r['learning']['event']=='added')}; "
          f"promoted to collective memory: {sum(1 for r in rows if r.get('learning') and r['learning'].get('promoted'))}", ""]
    L += ["## Rules in collective memory (provenance)", ""]
    for r in rows:
        if r.get("learning") and r["learning"].get("promoted"):
            L.append(f"- `{r['learning']['id']}` [{r['note']['role']}] {r['note']['rule']} - promoted after file "
                     f"{r['i']}, seen on {', '.join(r['learning']['support'])}")
    L += ["", "## Held for a human", ""]
    L += [f"- {r['id']}: team {r['team_final'][0]} ({r['team_final'][1]}); reader still missed "
          f"{', '.join(k for k in ('q1_outcome','q2_clause','q3_figures','q4_what_if') if not r['retry']['score'][k])}; "
          f"auditor conversation `{r['auditor_conv']}`" for r in held] or ["- none"]
    L += ["", "## Decision log", "", "| File | Outcome | Clause | Cold read 1st | Resumed from | Released | Rules applied (first attempt) | Meko calls (writer convs) |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        convs = r["retry"]["convs"] if r.get("retry") else r["convs"]
        n = 0
        for role in agents.ROLES:
            c, _ = turn_calls(dp, convs[role])
            n += sum(c.values())
        rules = sum(len(v) for v in r["rules_used"].values())
        L.append(f"| {r['id']} | {r['team_final'][0]} | {r['team_final'][1]} | {'yes' if r['first']['pass'] else 'no'} | "
                 f"{r['retry']['from'] if r.get('retry') else '-'} | {'yes' if r['final_pass'] else 'held'} | {rules} | {n} |")
    L += ["", "## Explain-this-decision notes", ""] + [f"- {r['id']}: artifact `{aid}`" for r, aid in notes]
    rep = "\n".join(L) + "\n"
    art = put(dp, conv, f"audit-report-run{a.seed}.md", rep)
    (out / f"audit-report-run{a.seed}.md").write_text(rep)
    meko.call("conversation_add_message", datapack_id=dp, agent_id="auditor", conversation_id=conv,
              input=f"{len(rows)} decision traces", output=f"audit report artifact {art['artifact_id']}; "
              f"{len(notes)} explain notes", plan="read traces -> explain notes -> audit report",
              reasoning="report built from the run log (Meko ids) and Meko's call counts")
    print("audit report", art["artifact_id"], "cost", llm.cost(ctx.usage["explainer"]))
    walkthrough(a.seed, rows, apps, {r["id"]: (out / f"explain-{r['id']}.md").read_text() for r, _ in notes})


def walkthrough(seed, cr_rows, apps, explains):
    """The same file read cold twice: baseline run vs Cold Read run (a late file both runs saw)."""
    base = {r["id"]: r for r in (json.loads(l) for l in open(ROOT / "results" / "runs" / f"baseline_s{seed}.jsonl"))}
    cands = [r for r in cr_rows[::-1] if r["id"] in explains and r["first"]["pass"] and not base[r["id"]]["first"]["pass"]]
    cands = cands or [r for r in cr_rows[::-1] if r["id"] in explains]
    r = cands[0]
    b = base[r["id"]]
    app = apps[r["id"]]
    def vis(row):
        ctx = Ctx(row["arm"], seed, row["datapack"])
        ctx.app = app
        return agents.cut(agents.render_trace(trace_from_meko(ctx, row["convs"])))[0]
    sc = lambda s: "correct: " + ", ".join(k for k in ("q1_outcome", "q2_clause", "q3_figures", "q4_what_if") if s[k]) + \
        " | missed: " + (", ".join(k for k in ("q1_outcome", "q2_clause", "q3_figures", "q4_what_if") if not s[k]) or "none")
    w = {"id": r["id"], "app_line": agents.app_line(app), "what_if": r["what_if"], "what_if_truth": r["what_if_truth"],
         "base_words": b["words_full"], "base_visible": vis(b), "base_reader": b["reader"], "base_score": sc(b["first"]),
         "cr_words": r["words_full"], "cr_visible": vis(r), "cr_reader": r["reader"], "cr_score": sc(r["first"]),
         "cr_rules": sum(len(v) for v in r["rules_used"].values()), "explain": explains[r["id"]]}
    (ROOT / "results" / "showcase" / "walkthrough.json").write_text(json.dumps(w, indent=1))
    print("walkthrough", r["id"])


if __name__ == "__main__":
    main()
