"""Two reader baselines on the stored traces of one arm, to show what the trace itself is worth.

no_trace   the reader gets the application only (no trace): how much can it guess?
full_trace the reader gets the whole trace, no 2-minute cut: what the budget costs.
Traces are read back from Meko (the conversations recorded in results/runs/<arm>_s<seed>.jsonl).
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from . import agents
from .policy import decide
from .run import ROOT, Ctx, trace_from_meko


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="baseline")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    apps = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "applications.jsonl")}
    rows = [json.loads(l) for l in open(ROOT / "results" / "runs" / f"{a.arm}_s{a.seed}.jsonl")]
    out = ROOT / "results" / "runs" / f"readers_{a.arm}_s{a.seed}.jsonl"
    if out.exists():
        out.unlink()
    for r in rows:
        app = apps[r["id"]]
        ctx = Ctx(a.arm, a.seed, r["datapack"])
        ctx.app = app
        ctx.usage = defaultdict(list)
        team = tuple(r["team"])
        msgs = trace_from_meko(ctx, r["convs"])
        full = agents.render_trace(msgs)
        res = {"id": r["id"], "arm": a.arm, "seed": a.seed}
        ans = agents.read_cold(ctx, "(no trace available) Application: " + agents.app_line(app), r["what_if"])
        res["no_trace"] = agents.score(ans, team, app, r["what_if_truth"])
        ans = agents.read_cold(ctx, full, r["what_if"])
        res["full_trace"] = agents.score(ans, team, app, r["what_if_truth"])
        res["capped"] = r["first"]
        res["tokens"] = {k: sum(u["input_tokens"] + u["output_tokens"] for u in v) for k, v in ctx.usage.items()}
        with open(out, "a") as f:
            f.write(json.dumps(res) + "\n")
        print(r["id"], res["no_trace"]["pass"], res["full_trace"]["pass"], res["capped"]["pass"], flush=True)


if __name__ == "__main__":
    main()
