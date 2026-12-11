"""Aggregate results/runs/*.jsonl into results/summary.json and results/results.md."""
import json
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
    return round(100 * x, 1)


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
        d["hmda_agree"] = pct(sum((r["team"][0] == "DENY") == (r["hmda_action"] == "denied") for r in rows) / len(rows))
        per_seed.append(d)
    keys = [k for k in per_seed[0] if k not in ("seed",)]
    mean = {}
    for k in keys:
        vals = [d[k] for d in per_seed if d[k] is not None]
        mean[k] = round(st.mean(vals), 3 if k == "cost_per_100" else 1) if vals else None
        mean[k + "_range"] = [min(vals), max(vals)] if vals else None
    return {"per_seed": per_seed, "mean": mean}


def readers():
    out = {}
    for f in sorted((ROOT / "results" / "runs").glob("readers_*.jsonl")):
        rows = [json.loads(l) for l in open(f)]
        k = Path(f).stem.replace("readers_", "")
        out[k] = {m: pct(sum(r[m]["pass"] for r in rows) / len(rows)) for m in ("no_trace", "capped", "full_trace")}
        for m in ("no_trace", "full_trace"):
            for q in QS:
                out[k][f"{m}_{q}"] = pct(sum(r[m][q] for r in rows) / len(rows))
        out[k]["n"] = len(rows)
    return out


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
    (ROOT / "results" / "summary.json").write_text(json.dumps(summary, indent=1))
    L = ["# Results", "", "60 HMDA 2023 Vermont home-purchase applications per run, in the same order; "
         "3 runs (seeds) per arm; Claude Haiku 5.5 for every agent; Meko 1.20261210.0 local. "
         "Mean of the 3 runs, range in brackets.", "",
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
    if summary["readers"]:
        L += ["", "Reader baselines on the same stored traces (all 4 questions right):", "",
              "| Traces of | No trace (application only) | 2-minute cut | Whole trace, no cut |", "|---|---|---|---|"]
        for k, v in sorted(summary["readers"].items()):
            L.append(f"| {k} | {v['no_trace']}% | {v['capped']}% | {v['full_trace']}% |")
    if rules:
        L += ["", "Learnings written and promoted (mean per run): " + "; ".join(
            f"{LABEL[a]} {summary['arms'][a]['mean']['learnings_added']} written, {summary['arms'][a]['mean']['promoted']} promoted"
            for a in ("coldread", "guide+coldread") if a in summary["arms"]), "",
              "Rules promoted to collective memory:", ""]
        for r in rules:
            L.append(f"- {LABEL[r['arm']]}, run {r['seed']}, after file {r['at']}: {r['text']} (seen on {', '.join(r['support'])})")
    (ROOT / "results" / "results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
