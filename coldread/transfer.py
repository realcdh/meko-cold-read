"""Aggregate the memory-carryover test (results/runs_holdout/*.jsonl) into results/transfer.md and results/transfer.json."""
import json
from collections import defaultdict
from pathlib import Path

from .report import arm_stats, diff_ci

ROOT = Path(__file__).resolve().parents[1]
ARMS = ["coldread", "carry", "guide", "guide+coldread", "guide+carry"]
LABEL = {"coldread": "Cold Read, empty memory", "carry": "Cold Read, memory carried from an earlier run",
         "guide": "Hand-written style guide", "guide+coldread": "Style guide + Cold Read, empty memory",
         "guide+carry": "Style guide + Cold Read, memory carried"}
COMPARE = [("carry", "coldread", "early", "First-try pass, files 1-12 of the new set"),
           ("carry", "coldread", "first_pass", "First-try pass, all 60 new files"),
           ("carry", "coldread", "held", "Files held for a human, per run of 60"),
           ("guide+carry", "guide+coldread", "first_pass", "First-try pass, all 60 new files"),
           ("guide+carry", "guide+coldread", "early", "First-try pass, files 1-12 of the new set"),
           ("guide+carry", "guide+coldread", "held", "Files held for a human, per run of 60"),
           ("carry", "guide", "early", "First-try pass, files 1-12 of the new set"),
           ("carry", "guide", "first_pass", "First-try pass, all 60 new files"),
           ("guide+carry", "guide", "first_pass", "First-try pass, all 60 new files"),
           ("guide+carry", "guide", "early", "First-try pass, files 1-12 of the new set"),
           ("guide+carry", "carry", "first_pass", "First-try pass, all 60 new files")]


def main():
    runs = defaultdict(dict)
    for f in sorted((ROOT / "results" / "runs_holdout").glob("*_s*.jsonl")):
        arm, seed = f.stem.rsplit("_s", 1)
        rows = [json.loads(l) for l in open(f)]
        if len(rows) == 60:
            runs[arm][int(seed)] = rows
    s = {a: arm_stats(runs[a]) for a in ARMS if runs.get(a)}
    for a in ("carry", "guide+carry"):
        if a in s:
            s[a]["mean"]["carried"] = round(sum(r[0]["carried"] for r in runs[a].values()) / len(runs[a]), 1)
    out = {"arms": s, "compare": []}
    L = ["# Memory carried between runs", "",
         "60 new HMDA files (VT23-101..160, the next rows of the same seeded shuffle; none overlaps the first 60).",
         "The carry arms start a fresh Meko datapack with the collective memory that run k promoted on files 1-60",
         "(`memory_add` + `memory_promote`), then learn on as usual. Same model, gate, reader and scoring as results.md.", "",
         "| Arm | Runs | First try, files 1-12 | First try, all | Files 1-20 | 21-40 | 41-60 | Released, unexplained | Held for a human | Rules at start | New rules promoted / folded in | Words |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, st in s.items():
        m = st["mean"]
        L.append(f"| {LABEL[a]} | {len(st['per_seed'])} | {m['early']:.1f}% | {m['first_pass']:.1f}% | {m['batch1']:.1f}% | "
                 f"{m['batch2']:.1f}% | {m['batch3']:.1f}% | {m['released_unexplained']:.1f}% | {m['held']:.1f} | "
                 f"{m.get('carried', 0)} | {m['promoted']:.1f} / {m['merged']:.1f} | {m['words']:.0f} |")
    L += ["", "Differences (mean over runs, 95% bootstrap interval over runs):", "",
          "| Comparison | Measure | Difference | 95% interval |", "|---|---|---|---|"]
    for a, b, key, what in COMPARE:
        if a in s and b in s:
            d, lo, hi = diff_ci(s[a], s[b], key)
            out["compare"].append({"a": a, "b": b, "key": key, "diff": d, "lo": lo, "hi": hi})
            u = "files" if key == "held" else "pts"
            L.append(f"| {LABEL[a]} vs {LABEL[b]} | {what} | {d:+.1f} {u} | {lo:+.1f} to {hi:+.1f} |")
    (ROOT / "results" / "transfer.md").write_text("\n".join(L) + "\n")
    (ROOT / "results" / "transfer.json").write_text(json.dumps(out, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
