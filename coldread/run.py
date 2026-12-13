"""Run one experiment arm: 60 HMDA applications in order, through the team, the cold reader and the critic.

Arms
  baseline  writers only; the reader measures, nothing is fed back
  guide     writers get a hand-written trace style guide up front; nothing is fed back
  gate      reader gate: a missed read sends the file back once with the critic's note (not saved)
  coldread  gate + the critic's note is saved to Meko as a learning; a note seen on two different
            files is promoted to collective memory and every writer retrieves it before writing
  carry     coldread, but the new datapack starts with the collective memory an earlier run promoted
            (--carry-from): memory carried over from one run to the next, on files it never saw
  guide+carry  the same with the hand-written style guide
"""
import argparse
import json
import os
import time
import uuid
from collections import defaultdict
from pathlib import Path

from . import agents, llm, meko
from .policy import counterfactual, decide, ltv_value

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "knowledge" / "prescreen_policy.md"
CLAUSE_QUERIES = ["PS-0 all clauses passed APPROVE", "PS-1 incomplete file REFER",
                  "PS-2 debt-to-income hard cap DENY", "PS-3 manual-review DTI band REFER",
                  "PS-4 loan-to-value cap DENY", "PS-5 non-conforming loan size REFER",
                  "pre-screen policy outcomes order primary reason"]
SIMILAR = 0.60   # cosine at which a new note counts as the same learning (MiniLM)
LEARN = ("coldread", "guide+coldread", "carry", "guide+carry")   # arms that save notes to Meko
GATED = ("gate",) + LEARN                                       # arms that resume a missed file once


class Ctx:
    def __init__(self, cond, seed, dp):
        self.cond, self.seed, self.dp = cond, seed, dp
        self.app = None
        self.policy_text = ""
        self.usage = defaultdict(list)


def setup_datapack(name):
    dp = meko.rest("/datapacks", "POST", {"name": name})["data"]["datapack_id"]
    conv = meko.call("conversation_create", datapack_id=dp, agent_id="librarian", title="policy upload")["id"]
    up = meko.call("knowledgebase_upload_file", datapack_id=dp, agent_id="librarian", conversation_id=conv,
                   path=str(POLICY))
    for _ in range(120):
        st = meko.call("knowledgebase_document_status", datapack_id=dp, agent_id="librarian",
                       conversation_id=conv, document_key=up["document_key"])
        if st["state"] == "completed":
            break
        time.sleep(1)
    chunks = []
    for q in CLAUSE_QUERIES:
        res = meko.call("knowledgebase_search", datapack_id=dp, agent_id="librarian", conversation_id=conv,
                        query=q, limit=10)["results"]
        for r in res:
            if r["metadata_filters"].get("source") != "memory" and r["chunk_text"] not in chunks:
                chunks.append(r["chunk_text"])
    text = "\n\n".join(chunks)
    missing = [c for c in ["PS-0", "PS-1", "PS-2", "PS-3", "PS-4", "PS-5"] if c not in text]
    if missing:
        raise RuntimeError(f"policy retrieval missed {missing}")
    meko.call("conversation_add_message", datapack_id=dp, agent_id="librarian", conversation_id=conv,
              input=str(POLICY.name), output=f"indexed; {len(chunks)} chunks retrieved for the team",
              plan="upload policy, retrieve every clause", reasoning="clauses PS-0..PS-5 all present")
    return dp, text


def promoted_rules(ctx, role, conv):
    if ctx.cond not in LEARN:
        return []
    res = meko.call("knowledgebase_search", datapack_id=ctx.dp, agent_id=role, conversation_id=conv,
                    query=f"[{role}] trace-writing rule for the {role} agent", limit=20)["results"]
    out = []
    for r in res:
        f = r["metadata_filters"]
        if f.get("source") == "memory" and (r["chunk_text"].startswith(f"[{role}]") or r["chunk_text"].startswith("[all]")):
            out.append({"id": f.get("memory_id"), "text": r["chunk_text"]})
    return out[:6]


def run_team(ctx, run_tag, start_role="intake", reuse=None, feedback=None):
    """Writers from start_role on, each in its own Meko conversation, linked by handoff ids.
    reuse: {role: (conv_id, message)} for turns before start_role, read back from Meko (resume)."""
    prior, convs, rules_used = [], {}, {}
    prev_conv = None
    for role in agents.ROLES:
        if reuse and role in reuse and agents.ROLES.index(role) < agents.ROLES.index(start_role):
            conv_id, msg = reuse[role]
            convs[role] = conv_id
            prior.append(msg)
            prev_conv = conv_id
            continue
        conv = meko.call("conversation_create", datapack_id=ctx.dp, agent_id=role,
                         title=f"{ctx.app['id']} - {role}", session_id=f"{run_tag}-{ctx.app['id']}-{role}-{uuid.uuid4().hex[:6]}",
                         metadata={"decision_id": ctx.app["id"], "handoff_from": prev_conv or "",
                                   "arm": ctx.cond, "resumed": bool(reuse)})["id"]
        rules = promoted_rules(ctx, role, conv)
        rules_used[role] = [r["id"] for r in rules]
        fb = feedback if feedback and (feedback[0] in (role, "all")) else None
        msg = agents.write_turn(ctx, role, conv, prior, rules, fb[1] if fb else None)
        convs[role] = conv
        prior.append(msg)
        prev_conv = conv
    return prior, convs, rules_used


def trace_from_meko(ctx, convs):
    """Stitch the cross-agent trace back out of Meko, following the handoff order."""
    msgs = []
    for role in agents.ROLES:
        for m in agents.stored_messages(ctx.dp, convs[role], role)[-1:]:
            m = dict(m)
            m["agent_id"] = role
            if isinstance(m.get("plan"), list):
                m["plan"] = " ".join(m["plan"])
            msgs.append(m)
    return msgs


def audit(ctx, msgs, cf_q, cf_truth):
    full = agents.render_trace(msgs)
    visible, truncated = agents.cut(full)
    team = agents.team_decision(msgs[-1])
    ans = agents.read_cold(ctx, visible, cf_q)
    sc = agents.score(ans, team, ctx.app, cf_truth)
    return full, visible, truncated, team, ans, sc


def carried_rules(path):
    """Collective rules of an earlier run: its promoted learnings (a runs .jsonl) or its saved rule set (.rules.json)."""
    path = Path(path)
    if path.suffix == ".json":
        return [r["text"] for r in json.load(open(path))]
    rows = [json.loads(l) for l in open(path)]
    return [f"[{r['note']['role']}] {r['note']['rule']}" for r in rows if r.get("learning") and r["learning"].get("promoted")]


def seed_collective(ctx, texts):
    """Start a new datapack with carried rules: memory_add then memory_promote, as the run that learned them did."""
    conv = meko.call("conversation_create", datapack_id=ctx.dp, agent_id="auditor", title="carried collective memory")["id"]
    out = []
    for text in texts:
        role = text[1:text.index("]")]
        mid = meko.call("memory_add", datapack_id=ctx.dp, agent_id="auditor", conversation_id=conv, text=text,
                        metadata={"kind": "trace_rule", "role": role, "carried": True})["results"][0]["id"]
        meko.call("memory_promote", datapack_id=ctx.dp, agent_id="auditor", conversation_id=conv, memory_ids=[mid])
        out.append((role, mid, text))
    return out


def run_arm(cond, seed, apps, out_path, carry_from=None):
    name = f"coldread-{cond}-s{seed}-{time.strftime('%m%d%H%M')}"
    dp, policy_text = setup_datapack(name)
    ctx = Ctx(cond, seed, dp)
    ctx.policy_text = policy_text
    support = defaultdict(set)     # learning memory id -> decision ids whose audit produced it
    promoted = set()
    shared = defaultdict(list)     # role -> [(memory id, text)] in collective memory (carried or promoted here)
    carried = []
    if cond in ("carry", "guide+carry"):
        if not carry_from:
            raise SystemExit("--carry-from is required for the carry arms")
        carried = seed_collective(ctx, carried_rules(carry_from))
        for role, mid, text in carried:
            promoted.add(mid)
            shared[role].append((mid, text))
    rows = []
    for idx, app in enumerate(apps):
        ctx.app = app
        ctx.usage = defaultdict(list)
        t0 = time.time()
        cf_q, cf_truth = counterfactual(app, *decide(app))
        msgs_written, convs, rules_used = run_team(ctx, name)
        msgs = trace_from_meko(ctx, convs)
        full, visible, truncated, team, ans, sc = audit(ctx, msgs, cf_q, cf_truth)
        first = dict(sc)
        rec = {"arm": cond, "seed": seed, "datapack": dp, "i": idx + 1, "batch": idx // 20 + 1,
               "id": app["id"], "policy": list(decide(app)), "team": list(team),
               "team_correct": list(team) == list(decide(app)), "hmda_action": app["hmda_action"],
               "hmda_denial_reason": app["hmda_denial_reason"], "what_if": cf_q, "what_if_truth": cf_truth,
               "words_full": agents.words(full), "truncated": truncated, "reader": ans, "first": first,
               "convs": convs, "rules_used": rules_used, "retry": None, "final_pass": sc["pass"],
               "held": False, "note": None, "learning": None, "carried": len(carried),
               "carry_from": Path(carry_from).name if carry_from else None}
        auditor_conv = meko.call("conversation_create", datapack_id=dp, agent_id="auditor",
                                 title=f"{app['id']} - cold read", metadata={"decision_id": app["id"], "arm": cond,
                                 "trace_conversations": convs})["id"]
        note = None
        if not sc["pass"]:
            misses = [k for k in ("q1_outcome", "q2_clause", "q3_figures", "q4_what_if") if not sc[k]]
            truth = {"outcome": team[0], "primary_clause": team[1], "dti_used": app["dti"],
                     "ltv_used": ltv_value(app), "what_if": cf_truth}
            role, rule = agents.critique(ctx, visible, truncated, rec["words_full"], ans, truth, misses, msgs)
            note = (role, rule)
            rec["note"] = {"role": role, "rule": rule, "misses": misses}
            if cond in LEARN and rule:
                text = f"[{role}] {rule}"
                hits = meko.call("memory_search", datapack_id=dp, agent_id="auditor", conversation_id=auditor_conv,
                                 query=text, limit=5)["results"]
                same = [h for h in hits if (h.get("raw_similarity_score") or h["score"]) >= SIMILAR
                        and h["memory"].startswith(f"[{role}]") and h["id"] not in promoted]
                if same:
                    mid = same[0]["id"]
                    event = "supported"
                else:
                    mid = meko.call("memory_add", datapack_id=dp, agent_id="auditor", conversation_id=auditor_conv,
                                    text=text, metadata={"kind": "trace_rule", "role": role,
                                                         "decision_id": app["id"], "misses": ",".join(misses)})["results"][0]["id"]
                    event = "added"
                support[mid].add(app["id"])
                rec["learning"] = {"id": mid, "event": event, "support": sorted(support[mid])}
                if len(support[mid]) >= 2 and mid not in promoted:
                    # consolidate first: a rewording of a rule already in collective memory is folded into it
                    pool = shared[role] + (shared["all"] if role != "all" else [])
                    is_new, same_as = agents.is_new_rule(ctx, [t for _, t in pool], text)
                    if is_new:
                        meko.call("memory_promote", datapack_id=dp, agent_id="auditor", conversation_id=auditor_conv,
                                  memory_ids=[mid])
                        promoted.add(mid)
                        shared[role].append((mid, text))
                        rec["learning"]["promoted"] = True
                    else:
                        target = pool[same_as][0]
                        meko.call("memory_delete_by_id", datapack_id=dp, agent_id="auditor",
                                  conversation_id=auditor_conv, memory_id=mid)
                        support[target] |= support.pop(mid)
                        rec["learning"].update(event="merged", merged_into=target, support=sorted(support[target]))
        if cond in GATED and not sc["pass"]:
            # resume from the trace: turns before the named agent are read back from Meko, the rest rerun
            start = note[0] if note and note[0] in agents.ROLES else "intake"
            reuse = {}
            for role in agents.ROLES[:agents.ROLES.index(start)]:
                m = trace_from_meko(ctx, {r: convs[r] for r in agents.ROLES})[agents.ROLES.index(role)]
                reuse[role] = (convs[role], m)
            _, convs2, rules2 = run_team(ctx, name + "-resume", start_role=start, reuse=reuse, feedback=note)
            msgs2 = trace_from_meko(ctx, convs2)
            full2, visible2, trunc2, team2, ans2, sc2 = audit(ctx, msgs2, cf_q, cf_truth)
            rec["retry"] = {"from": start, "convs": convs2, "team": list(team2), "reader": ans2, "score": sc2,
                            "words_full": agents.words(full2), "truncated": trunc2,
                            "team_correct": list(team2) == list(decide(app))}
            rec["final_pass"] = sc2["pass"]
            rec["held"] = not sc2["pass"]
            rec["team_final"] = list(team2)
        else:
            rec["team_final"] = list(team)
        meko.call("conversation_add_message", datapack_id=dp, agent_id="auditor", conversation_id=auditor_conv,
                  input=f"cross-agent trace of {app['id']}: {rec['words_full']} words, "
                        f"{'cut at' if truncated else 'within'} the {agents.BUDGET_WORDS}-word 2-minute budget",
                  output=json.dumps({"reader": ans, "score": first, "released": rec["final_pass"] or cond in ("baseline", "guide"),
                                     "held_for_human": rec["held"]}),
                  plan="cold read -> score against policy truth -> note -> (arm) learn/promote -> resume",
                  reasoning=json.dumps({"note": rec["note"], "learning": rec["learning"]}),
                  metadata={"decision_id": app["id"]})
        rec["usage"] = {k: v for k, v in ctx.usage.items()}
        rec["tokens"] = {k: sum(u["input_tokens"] + u["output_tokens"] for u in v) for k, v in ctx.usage.items()}
        rec["cost_usd"] = llm.cost([u for v in ctx.usage.values() for u in v])
        rec["seconds"] = round(time.time() - t0, 1)
        rec["auditor_conv"] = auditor_conv
        rows.append(rec)
        with open(out_path, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"[{cond} s{seed}] {idx+1:02d} {app['id']} team={team} pass={sc['pass']} final={rec['final_pass']} "
              f"words={rec['words_full']} rules={sum(len(v) for v in rules_used.values())}", flush=True)
    with open(Path(out_path).with_suffix(".rules.json"), "w") as f:
        json.dump([{"role": r, "id": m, "text": t, "carried": m in {c[1] for c in carried}}
                   for r, v in shared.items() for m, t in v], f, indent=1)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True,
                    choices=["baseline", "guide", "gate", "coldread", "guide+coldread", "carry", "guide+carry"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--out", default=str(ROOT / "results" / "runs"))
    ap.add_argument("--apps", default=str(ROOT / "data" / "applications.jsonl"))
    ap.add_argument("--carry-from", help="runs .jsonl or .rules.json of the run whose collective memory is carried")
    a = ap.parse_args()
    apps = [json.loads(l) for l in open(a.apps)][:a.limit]
    os.makedirs(a.out, exist_ok=True)
    out = Path(a.out) / f"{a.arm}_s{a.seed}.jsonl"
    if out.exists():
        out.unlink()
    run_arm(a.arm, a.seed, apps, out, a.carry_from)


if __name__ == "__main__":
    main()
