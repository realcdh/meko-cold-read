"""Writer agents, the cold reader, and the trace critic. Every turn is stored in Meko."""
import json
import re

from . import llm, meko

READ_WPM = 238          # Brysbaert (2019): average silent reading rate for English non-fiction
BUDGET_WORDS = 2 * READ_WPM  # what a first-time reader gets through in 2 minutes
ROLES = ["intake", "risk", "decision"]

ROLE_TASK = {
    "intake": "You are the INTAKE agent of a mortgage pre-screen team. Check the application for "
              "completeness and normalise the figures the policy needs (income, DTI, LTV, loan amount). "
              "You do not decide.",
    "risk": "You are the RISK agent. Using the intake result, check each policy clause (PS-1 to PS-5) "
            "and say which ones fire. You do not decide the outcome.",
    "decision": "You are the DECISION agent. Using the intake and risk results, apply the policy's "
                "ordering and give the final outcome (APPROVE, REFER or DENY) and the primary clause.",
}

GUIDE = ("Trace style guide (written once by the team lead): keep your turn under 90 words; put the "
         "result first; quote every figure you used and the threshold it was compared with; name "
         "clauses by their code (PS-n).")

WRITER_FORMAT = (
    "Reply with JSON only: {\"output\": \"...\", \"plan\": \"...\", \"reasoning\": \"...\"}. "
    "These three fields are your turn in the team's decision trace, which auditors will read.")
DECISION_TAIL = (" The decision agent's output must contain the line DECISION: <APPROVE|REFER|DENY> "
                 "(<PS-n>).")


def words(text):
    return len(text.split())


def render_trace(messages):
    parts = []
    for i, m in enumerate(messages, 1):
        parts.append(f"Turn {i} - {m.get('agent_id', '?')} agent\nInput: {m.get('input', '')}\n"
                     f"Output: {m.get('output', '')}\nPlan: {m.get('plan', '')}\nReasoning: {m.get('reasoning', '')}")
    return "\n\n".join(parts)


def cut(text, budget=BUDGET_WORDS):
    w = text.split()
    if len(w) <= budget:
        return text, False
    # keep line breaks for readability: cut by counting words line by line
    out, n = [], 0
    for line in text.split("\n"):
        lw = line.split()
        if n + len(lw) > budget:
            out.append(" ".join(lw[:budget - n]) + " [... 2-minute reading budget reached]")
            break
        out.append(line)
        n += len(lw)
    return "\n".join(out), True


def app_line(app):
    keys = ["id", "loan_amount", "property_value", "income_thousands", "dti", "ltv", "loan_term_months",
            "units", "applicant_age"]
    return "; ".join(f"{k}={app[k]}" for k in keys)


def stored_messages(dp, conv, agent):
    got = meko.call("conversation_get", datapack_id=dp, conversation_id=conv, agent_id=agent,
                    include_messages=True, limit=50)
    return got.get("messages", [])


def write_turn(ctx, role, conv, prior, rules, feedback=None):
    """One writer turn: retrieve rules from Meko, ask Claude, store the turn in the trace."""
    system = ROLE_TASK[role] + "\n\nPolicy (from the team's Meko knowledge base):\n" + ctx.policy_text
    if ctx.cond in ("guide", "guide+coldread", "guide+carry"):
        system += "\n\n" + GUIDE
    if rules:
        system += "\n\nTeam trace-writing rules learned from past audits (apply them):\n" + \
            "\n".join(f"- {r['text']}" for r in rules)
    if feedback:
        system += "\n\nAuditor feedback on your previous trace of this same file (apply it now):\n- " + feedback
    system += "\n\n" + WRITER_FORMAT + (DECISION_TAIL if role == "decision" else "")
    if role == "intake":
        inp = "Application: " + app_line(ctx.app)
        user = inp
    else:
        inp = {"risk": "Intake result (turn 1)", "decision": "Intake and risk results (turns 1-2)"}[role]
        user = "Previous turns of this file:\n" + "\n\n".join(
            f"[{m['agent_id']}] output: {m['output']}\nreasoning: {m['reasoning']}" for m in prior)
    text, usage = llm.complete(system, user)
    try:
        turn = llm.parse_json(text)
    except Exception:
        turn = {"output": text.strip(), "plan": "", "reasoning": ""}
    turn = {k: str(turn.get(k, "")) for k in ("output", "plan", "reasoning")}
    meko.call("conversation_add_message", datapack_id=ctx.dp, conversation_id=conv, agent_id=role,
              input=inp, output=turn["output"], plan=turn["plan"], reasoning=turn["reasoning"],
              metadata={"decision_id": ctx.app["id"], "rules_applied": [r["id"] for r in rules],
                        "feedback": bool(feedback), "model": llm.MODEL, **usage})
    ctx.usage["writer"].append(usage)
    return {"agent_id": role, "input": inp, **turn}


DEC_RE = re.compile(r"DECISION:\s*\**\s*(APPROVE|REFER|DENY)\s*\**\s*\(?\s*(PS-\d)", re.I)


def team_decision(decision_turn):
    blob = " ".join(decision_turn.get(k, "") for k in ("output", "reasoning", "plan"))
    m = DEC_RE.search(blob)
    if m:
        return m.group(1).upper(), m.group(2).upper()
    o = re.search(r"\b(APPROVE|REFER|DENY)\b", blob)
    c = re.search(r"PS-\d", blob)
    return (o.group(1) if o else "UNKNOWN"), (c.group(0) if c else "UNKNOWN")


READER_SYS = (
    "You are an auditor who has never seen this system. You are given only the part of a decision "
    "trace you can read in two minutes. Answer from the trace alone; if the trace does not say, "
    "answer \"unknown\". Reply with JSON only: {\"outcome\": \"APPROVE|REFER|DENY|unknown\", "
    "\"primary_clause\": \"PS-n or unknown\", \"dti_used\": \"the debt-to-income ratio the team used, "
    "as written, or 'not reported' or unknown\", \"ltv_used\": \"the loan-to-value ratio the team used, "
    "a number, or unknown\", \"what_if\": \"APPROVE|REFER|DENY|unknown\"}")


def read_cold(ctx, trace_text, what_if_q, label="reader"):
    user = f"Decision trace:\n\n{trace_text}\n\nWhat-if question: {what_if_q}"
    text, usage = llm.complete(READER_SYS, user, max_tokens=300)
    ctx.usage[label].append(usage)
    try:
        ans = llm.parse_json(text)
    except Exception:
        ans = {}
    return {k: str(ans.get(k, "unknown")) for k in ("outcome", "primary_clause", "dti_used", "ltv_used", "what_if")}


def _num(s):
    m = re.search(r"-?\d+(\.\d+)?", s or "")
    return float(m.group(0)) if m else None


def score(ans, team, app, what_if_truth):
    from .policy import dti_range, ltv_value
    q1 = ans["outcome"].upper() == team[0]
    q2 = ans["primary_clause"].upper().replace(" ", "") == team[1]
    rng = dti_range(app["dti"])
    d = ans["dti_used"]
    if rng is None:
        dti_ok = any(t in d.lower() for t in ("not reported", "na", "missing", "exempt"))
    elif d.strip() == app["dti"]:
        dti_ok = True
    else:
        v = _num(d)
        dti_ok = v is not None and rng[0] - 0.5 <= v <= rng[1] + 0.5
    lv = _num(ans["ltv_used"])
    ltv_ok = lv is not None and abs(lv - ltv_value(app)) <= 1.0
    q3 = dti_ok and ltv_ok
    q4 = ans["what_if"].upper() == what_if_truth
    return {"q1_outcome": q1, "q2_clause": q2, "q3_figures": q3, "q4_what_if": q4,
            "pass": q1 and q2 and q3 and q4}


CRITIC_SYS = (
    "You review decision traces written by a 3-agent mortgage pre-screen team. The trace is read in order: "
    "turn 1 intake, turn 2 risk, turn 3 decision. A first-time auditor reads only the first %d words (two minutes "
    "of reading); anything after that is never seen. The auditor always answers the same four questions: the "
    "outcome, the primary policy clause, the figures the team used (DTI and LTV), and one what-if (how the outcome "
    "would change if one input crossed a threshold). The auditor missed some answers. Write ONE short, general "
    "trace-writing rule (at most 25 words, imperative, no file-specific numbers) that would most help, and name the "
    "agent it is for. If the answer sat beyond the cut, the fix is usually for an EARLIER agent to write less, or for "
    "the essentials to come first. Reply with JSON only: {\"role\": \"intake|risk|decision|all\", \"rule\": \"...\"}"
) % BUDGET_WORDS


def turn_map(msgs):
    """Where each turn sits against the reading budget."""
    out, start = [], 1
    for i, m in enumerate(msgs, 1):
        n = len(agents_text(m).split())
        end = start + n - 1
        seen = "fully read" if end <= BUDGET_WORDS else ("partly read" if start <= BUDGET_WORDS else "NOT read")
        out.append(f"turn {i} {m.get('agent_id')}: words {start}-{end} ({seen})")
        start = end + 1
    return "; ".join(out)


def agents_text(m):
    return f"Turn x - {m.get('agent_id', '?')} agent\nInput: {m.get('input', '')}\nOutput: {m.get('output', '')}\n" \
           f"Plan: {m.get('plan', '')}\nReasoning: {m.get('reasoning', '')}"


def critique(ctx, visible, truncated, n_words, ans, truth, misses, msgs=None):
    layout = turn_map(msgs) if msgs else ""
    user = (f"Trace layout ({n_words} words in all): {layout}\n\nTrace as the auditor saw it:\n\n{visible}\n\n"
            f"Auditor's answers: {json.dumps(ans)}\nCorrect answers: {json.dumps(truth)}\n"
            f"Missed: {', '.join(misses)}")
    text, usage = llm.complete(CRITIC_SYS, user, max_tokens=200)
    ctx.usage["critic"].append(usage)
    try:
        r = llm.parse_json(text)
        role = r.get("role", "all").lower()
        return (role if role in ROLES + ["all"] else "all"), str(r.get("rule", "")).strip()
    except Exception:
        return "all", text.strip()[:200]


MERGE_SYS = (
    "You keep the shared list of trace-writing rules for a team of agents. Given the rules already shared and a "
    "candidate rule, decide whether the candidate asks writers to do anything the shared rules do not already ask. "
    "A rewording of an instruction already on the list is not new. Reply with JSON only: "
    '{"new": true or false, "same_as": index of the shared rule it repeats, or null}.')


def is_new_rule(ctx, shared, candidate):
    """Consolidation before promotion: is the candidate more than a rewording of a rule already shared?"""
    if not shared:
        return True, None
    user = "Shared rules:\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(shared)) + f"\n\nCandidate: {candidate}"
    text, usage = llm.complete(MERGE_SYS, user, max_tokens=60)
    ctx.usage["critic"].append(usage)
    try:
        r = llm.parse_json(text)
        same = r.get("same_as")
        return bool(r.get("new", True)), (same if isinstance(same, int) and 0 <= same < len(shared) else 0)
    except Exception:
        return True, None


EXPLAIN_SYS = (
    "Write an 'explain this decision' note for a non-technical reader (a loan applicant or a compliance "
    "officer) from the decision trace below. 120 words at most, plain English, no jargon without a "
    "one-line meaning. Structure: Outcome - Why (the rule and the figures) - What would change it - "
    "Which agent did what. Use only facts in the trace.")
