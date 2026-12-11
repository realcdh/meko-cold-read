"""Aggregate results/runs/*.jsonl into results/summary.json and results/results.md."""
import json
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARMS = ["baseline", "guide", "gate", "coldread", "guide+coldread"]
LABEL = {"baseline": "Baseline (no gate, no memory)", "guide": "Hand-written style guide",
         "gate": "Reader gate only (note not saved)", "coldread": "Cold Read (gate + shared memory)",
         "guide+coldread": "Style guide + Cold Read"}
QS = ["q1_outcome", "q2_clause", "q3_figures", "q4_what_if"]


def pct(x):
    return round(100 * x, 4)   # kept precise; rounded once for display


def load():
    runs = defaultdict(dict)
    for f in sorted((ROOT / "results" / "runs").glob("*_s*.jsonl")):
        name = Path(f).stem
        if name.startswith("readers_"):
            continue
        arm, seed = name.rsplit("_s", 1)
        runs[arm][int(seed)] = [json.loads(l) for l in open(f)]
    return runs


def arm_stats(seeds):
    per_seed = []
    for seed, rows in sorted(seeds.items()):
        d = {"seed": seed, "n": len(rows)}
        d["first_pass"] = pct(sum(r["first"]["pass"] for r in rows) / len(rows))
        for b in (1, 2, 3):
            br = [r for r in rows if r["batch"] == b]
            d[f"batch{b}"] = pct(sum(r["first"]["pass"] for r in br) / len(br)) if br else None
        early = [r for r in rows if r["i"] <= 12]
        late = [r for r in rows if r["i"] > 12]
        d["early"] = pct(sum(r["first"]["pass"] for r in early) / len(early))
        d["late"] = pct(sum(r["first"]["pass"] for r in late) / len(late))
        for q in QS:
            d[q] = pct(sum(r["first"][q] for r in rows) / len(rows))
        d["words"] = round(st.mean(r["words_full"] for r in rows))
        d["over_budget"] = pct(sum(r["truncated"] for r in rows) / len(rows))
        d["team_correct"] = pct(sum(r["team_correct"] for r in rows) / len(rows))
        d["final_pass"] = pct(sum(r["final_pass"] for r in rows) / len(rows))
        d["held"] = sum(r["held"] for r in rows)
        d["released_unexplained"] = pct(sum(1 for r in rows if not r["final_pass"] and not r["held"]) / len(rows))
        d["retries"] = sum(1 for r in rows if r["retry"])
        tok = [sum(r["tokens"].values()) for r in rows]
        d["tokens_per_decision"] = round(st.mean(tok))
        d["writer_tokens_per_decision"] = round(st.mean(r["tokens"].get("writer", 0) for r in rows))
        d["cost_per_100"] = round(100 * st.mean(r["cost_usd"] for r in rows), 3)
        d["seconds_per_decision"] = round(st.mean(r["seconds"] for r in rows), 1)
        d["learnings_added"] = sum(1 for r in rows if r.get("learning") and r["learning"]["event"] == "added")
        d["promoted"] = sum(1 for r in rows if r.get("learning") and r["learning"].get("promoted"))
        d["merged"] = sum(1 for r in rows if r.get("learning") and r["learning"].get("event") == "merged")
        d["hmda_agree"] = pct(sum((r["team"][0] == "DENY") == (r["hmda_action"] == "denied") for r in rows) / len(rows))
        per_seed.append(d)
    keys = [k for k in per_seed[0] if k not in ("seed",)]
    mean = {}
    for k in keys:
        vals = [d[k] for d in per_seed if d[k] is not None]
        mean[k] = round(st.mean(vals), 3 if k == "cost_per_100" else 1) if vals else None
        mean[k + "_range"] = [round(min(vals), 1), round(max(vals), 1)] if vals else None
    return {"per_seed": per_seed, "mean": mean}


def diff_ci(a, b, key, reps=10000):
    """Mean of arm a minus mean of arm b over runs, with a 95% bootstrap interval (runs resampled within each arm)."""
    va = [d[key] for d in a["per_seed"]]
    vb = [d[key] for d in b["per_seed"]]
    rnd = random.Random(0)
    boots = sorted(st.mean(rnd.choices(va, k=len(va))) - st.mean(rnd.choices(vb, k=len(vb))) for _ in range(reps))
    return round(st.mean(va) - st.mean(vb), 1), round(boots[int(0.025 * reps)], 1), round(boots[int(0.975 * reps)], 1)


COMPARE = [("coldread", "gate", "first_pass", "First-try pass, all files"),
           ("coldread", "gate", "late", "First-try pass, files 13-60"),
           ("coldread", "gate", "early", "First-try pass, files 1-12 (few or no shared rules yet)"),
           ("coldread", "gate", "held", "Files held for a human, per run of 60"),
           ("guide+coldread", "guide", "released_unexplained", "Released but not explainable (guide with and without the gate)"),
           ("guide+coldread", "guide", "first_pass", "First-try pass, all files"),
           ("guide+coldread", "coldread", "first_pass", "First-try pass, all files")]


def readers():
    out = {}
    for f in sorted((ROOT / "results" / "runs").glob("readers_*.jsonl")):
        rows = [json.loads(l) for l in open(f)]
        k = Path(f).stem.replace("readers_", "")
        out[k] = {m: round(pct(sum(r[m]["pass"] for r in rows) / len(rows)), 1) for m in ("no_trace", "capped", "full_trace")}
        for m in ("no_trace", "full_trace"):
            for q in QS:
                out[k][f"{m}_{q}"] = round(pct(sum(r[m][q] for r in rows) / len(rows)), 1)
        out[k]["n"] = len(rows)
    return out


def runs_label(runs):
    ns = sorted({len(v) for v in runs.values()})
    return f"{ns[0]} runs" if len(ns) == 1 else f"{ns[0]}-{ns[-1]} runs"


def main():
    runs = load()
    summary = {"arms": {a: arm_stats(runs[a]) for a in ARMS if a in runs}, "readers": readers()}
    rules = []
    for arm in ("coldread", "guide+coldread"):
      for seed, rows in sorted(runs.get(arm, {}).items()):
        for r in rows:
            if r.get("learning") and r["learning"].get("promoted"):
                rules.append({"arm": arm, "seed": seed, "at": r["i"], "id": r["learning"]["id"],
                              "text": f"[{r['note']['role']}] {r['note']['rule']}", "support": r["learning"]["support"]})
    summary["promoted_rules"] = rules
    L = ["# Results", "", "60 HMDA 2023 Vermont home-purchase applications per run, in the same order; "
         f"{runs_label(runs)} per arm; Claude Haiku 5.5 for every agent, model calls not seeded; Meko 1.20261210.0 local. "
         "Mean over runs, range in brackets.", "",
         "| Arm | Cold-read pass, first try | Files 1-20 | Files 21-40 | Files 41-60 | Trace words | Over 2-min budget | Released and explainable | Released, not explainable | Held for a human (of 60) | Tokens / decision | $ / 100 decisions |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, s in summary["arms"].items():
        m = s["mean"]
        rg = lambda k: f"{m[k]}% [{m[k+'_range'][0]}-{m[k+'_range'][1]}]"
        L.append(f"| {LABEL[a]} | {rg('first_pass')} | {m['batch1']}% | {m['batch2']}% | {m['batch3']}% | "
                 f"{m['words']:.0f} | {m['over_budget']}% | {m['final_pass']}% | {m['released_unexplained']}% | {m['held']:.1f} | "
                 f"{m['tokens_per_decision']:.0f} | ${m['cost_per_100']} |")
    L += ["", "| Arm | Q1 outcome | Q2 primary clause | Q3 figures used | Q4 what-if | Team matches policy |",
          "|---|---|---|---|---|---|"]
    for a, s in summary["arms"].items():
        m = s["mean"]
        L.append(f"| {LABEL[a]} | {m['q1_outcome']}% | {m['q2_clause']}% | {m['q3_figures']}% | {m['q4_what_if']}% | {m['team_correct']}% |")
    L += ["", "| Arm | First try, files 1-12 (first rules promoted after file 6-12) | First try, files 13-60 | Released decisions that differ from the policy |",
          "|---|---|---|---|"]
    from .policy import decide
    apps = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "applications.jsonl")}
    for a in summary["arms"]:
        rows = [r for rs in runs[a].values() for r in rs]
        early = [r for r in rows if r["i"] <= 12]
        late = [r for r in rows if r["i"] > 12]
        off = sum(1 for r in rows if not r["held"] and list(r["team_final"]) != list(decide(apps[r["id"]])))
        summary["arms"][a]["early_late_off"] = [pct(sum(r["first"]["pass"] for r in early) / len(early)),
                                                 pct(sum(r["first"]["pass"] for r in late) / len(late)), off]
        L.append(f"| {LABEL[a]} | {summary['arms'][a]['early_late_off'][0]:.1f}% | {summary['arms'][a]['early_late_off'][1]:.1f}% | {off} of {len(rows)} |")
    summary["compare"] = []
    L += ["", "Differences between arms (mean over runs, 95% bootstrap interval over runs):", "",
          "| Comparison | Measure | Difference | 95% interval |", "|---|---|---|---|"]
    for a, b, key, label in COMPARE:
        if not key or a not in summary["arms"] or b not in summary["arms"]:
            continue
        d, lo, hi = diff_ci(summary["arms"][a], summary["arms"][b], key)
        summary["compare"].append({"a": a, "b": b, "key": key, "diff": d, "lo": lo, "hi": hi})
        unit = "" if key == "held" else " pts"
        L.append(f"| {LABEL[a]} vs {LABEL[b]} | {label} | {d:+.1f}{unit} | {lo:+.1f} to {hi:+.1f} |")
    used_after = {}
    for a in ("coldread", "guide+coldread"):
        for seed, rs in runs.get(a, {}).items():
            prom = {r["learning"]["id"] for r in rs if r.get("learning") and r["learning"].get("promoted")}
            used = {i for r in rs for v in r["rules_used"].values() for i in v}
            used_after[f"{a} run {seed}"] = (len(prom & used), len(prom))
    summary["promoted_used"] = used_after
    u = sum(x for x, _ in used_after.values()); t = sum(y for _, y in used_after.values())
    L += ["", f"Promoted rules that a writer later retrieved (top-6 knowledge-base search per agent): {u} of {t}."]
    if summary["readers"]:
        L += ["", "Reader baselines on the same stored traces (all 4 questions right):", "",
              "| Traces of | No trace (application only) | 2-minute cut | Whole trace, no cut |", "|---|---|---|---|"]
        for k, v in sorted(summary["readers"].items()):
            L.append(f"| {k} | {v['no_trace']}% | {v['capped']}% | {v['full_trace']}% |")
    if rules:
        L += ["", "Learnings written and promoted (mean per run): " + "; ".join(
            f"{LABEL[a]} {summary['arms'][a]['mean']['learnings_added']} written, {summary['arms'][a]['mean']['promoted']} promoted, {summary['arms'][a]['mean']['merged']} folded into a rule already shared"
            for a in ("coldread", "guide+coldread") if a in summary["arms"]), "",
              "Rules promoted to collective memory:", ""]
        for r in rules:
            L.append(f"- {LABEL[r['arm']]}, run {r['seed']}, after file {r['at']}: {r['text']} (seen on {', '.join(r['support'])})")
    (ROOT / "results" / "summary.json").write_text(json.dumps(summary, indent=1))
    (ROOT / "results" / "results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
