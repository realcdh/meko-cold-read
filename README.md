# Cold Read

**A decision only leaves the team when a reader who has never seen the system can explain it from its trace in two minutes.**

ContextCon: Remember Everything, Theme 07 (Best auditability). Built on [Meko](https://github.com/yugabyte/meko) 1.20261210.0, run locally.

Theme 07 asks: *can a judge who has never seen the system explain one decision from its trace within 2 minutes?* Cold Read turns that sentence into a check that runs on every decision. A three-agent team pre-screens real mortgage applications. A fourth agent, the cold reader, gets the first 476 words of the team's trace and nothing else. If it can't answer four plain questions about the decision, the decision is held, the team is resumed from its trace, and a critic writes down one rule about how to write traces. Once the same rule has come up on two different files, it is promoted to the team's shared knowledge, and every writer reads it before its next turn.

## Why 476 words

The average silent reading rate for English non-fiction is 238 words a minute (Brysbaert, 2019, *Journal of Memory and Language* 109, 104047). Two minutes is 476 words. Anything after word 476 does not exist for the reader.

The four questions, with answers taken from three separate sources so the team can't grade itself:

| Question | Correct answer comes from |
|---|---|
| Q1 What was the outcome? | the team's own recorded decision |
| Q2 Which policy clause decided it? | the team's own recorded decision |
| Q3 What DTI and LTV did the team use? | the public HMDA record |
| Q4 What would the outcome be if one input crossed a threshold? (asked fresh each time) | the policy written as code (`coldread/policy.py`) |

A read passes when all four are right.

## What runs

```
HMDA application ──► intake agent ──► risk agent ──► decision agent      (each its own Meko conversation,
                         │                │                │               linked by handoff_from metadata)
                         └──── promoted rules from the knowledge base ────┘
                                              │
                         trace stitched back out of Meko (conversation_get)
                                              │
                         cold reader sees words 1-476 only ──► 4 answers ──► scored
                                              │ fail
                         critic: one rule + the agent it is for
                              │                               │
                memory_add (learning) / support          resume from the trace:
                same rule on 2 files ─► memory_promote   earlier turns read back from Meko,
                                                         the named agent and later ones rerun
```

### How Meko is used

| Meko part | Where | What for |
|---|---|---|
| Datapacks | `run.setup_datapack` (REST `POST /api/v1/datapacks`) | one per run, so runs never share memory |
| Knowledge base | `knowledgebase_upload_file`, `knowledgebase_search` | the pre-screen policy; every agent retrieves it. Promoted rules come back through the same search (`source == "memory"`) |
| Conversations and decision traces | `conversation_create`, `conversation_add_message` (input, output, plan, reasoning, metadata) | one conversation per agent per decision; `handoff_from` links them into one cross-agent trace |
| Reading traces back | `conversation_get` | the cold reader, the critic and the resume step all read the trace from Meko, never from local variables |
| Learning memory | `memory_search`, `memory_add` | each failed read leaves one rule; a similar rule (cosine ≥ 0.60, same agent) counts as support |
| Collective memory | `memory_promote` | a rule supported by two different files is promoted and shows up under Memories → Collective |
| Artifacts | `artifact_put` | plain-English "explain this decision" notes for a non-technical reader and an audit report built from trace data |
| Call log | REST `GET /api/v1/datapacks/:id/conversations/:cid` | the audit report counts the Meko calls behind each decision |

Every agent writes under its own `agent_id` (intake, risk, decision, auditor, librarian), so the Meko UI shows who wrote what.

## Data

- **Applications**: HMDA 2023 public Loan/Application Register for Vermont, home purchase, actions 1 (originated) and 3 (denied), downloaded from the FFIEC/CFPB HMDA Data Browser (`data/raw/`, SHA-256 `849147f5…0d46ba`). `data/sample.py` keeps conventional, first-lien, principal-residence files with income and property value present (3,628 rows) and draws 60 with a fixed seed, stratified by the clause the policy would apply.
- **Policy**: `knowledge/prescreen_policy.md` is an illustrative pre-screen policy built from public thresholds: Fannie Mae Selling Guide B3-6-02 (DTI 36 / 45 / 50 %), a 97 % LTV ceiling, and the FHFA 2023 conforming loan limit ($726,200). It is not any lender's real policy.

## Experiment

Same 60 files in the same order, 3 runs (seeds) per arm, Claude Haiku 5.5 for every agent (thinking off). Arms:

| Arm | Gate (hold and resume) | Shared memory | Style guide |
|---|---|---|---|
| Baseline | no | no | no |
| Hand-written style guide | no | no | yes, 4 lines written once |
| Reader gate only | yes, the critic's note is used once and thrown away | no | no |
| Cold Read | yes | yes | no |
| Style guide + Cold Read | yes | yes | yes |

## Results

Full tables, per-run numbers and every promoted rule: [`results/results.md`](results/results.md). Page with the chart and one decision read side by side: [`docs/index.html`](docs/index.html).

| Arm | Read correctly, first try | Files 41-60 | Trace words | Released, explainable | Released, not explainable | Held for a human (of 60) | $ / 100 decisions |
|---|---|---|---|---|---|---|---|
| Baseline | 60.0% [58.3-63.3] | 66.7% | 654 | 60.0% | 40.0% | 0.0 | $0.15 |
| Hand-written style guide | 71.1% [68.3-75.0] | 75.0% | 479 | 71.1% | 28.9% | 0.0 | $0.13 |
| Reader gate only | 57.8% [55.0-61.7] | 65.0% | 664 | 76.7% | 0.0% | 14.0 | $0.19 |
| **Cold Read** | 67.8% [63.3-71.7] | 76.7% | 710 | 82.8% | 0.0% | 10.3 | $0.19 |
| Style guide + Cold Read | 68.9% [63.3-71.7] | 81.7% | 488 | 82.2% | 0.0% | 10.7 | $0.15 |

Mean of 3 runs, range in brackets. What the numbers say:

1. **Without a gate, 40 % of decisions leave the team unexplainable.** With no gate the team releases every decision, and a first-time reader with two minutes gets 40 % of them wrong on at least one of the four questions. A hand-written style guide brings that to 29 %. With the gate it is 0 %. Those files are held instead: about 10 of 60 per run go to a human.
2. **Shared memory is what makes the gate cheaper to pass.** The gate-only arm and Cold Read run the same gate and the same resume. The only difference is that Cold Read keeps the critic's rules and promotes them. First-try pass rises from 57.8 % to 67.8 %, with no overlap between the run ranges. Files held for a human drop from 14 to 10 per run.
3. **The rules move the answer up, they don't shorten the trace.** Every promoted rule says some version of "outcome, clause, figures and what-if first". With Cold Read the traces get longer (710 words against 654), and the what-if question improves most: 66.7 % → 75.6 %. On the stored traces of run 1, cutting at word 476 costs the baseline traces 21.7 points (whole trace 80.0 %, cut 58.3 %) and costs the Cold Read traces nothing (71.7 % both ways). With no trace at all the reader gets 0 % right.
4. **A hand-written guide is still a strong baseline.** It has the best first-try rate overall (71.1 %) because it cuts length. Putting it under Cold Read gave the best late block (files 41-60: 81.7 %) at $0.15 per 100 decisions.

The team's decision matched the policy-as-code in 97.2-98.9 % of files in every arm, so the gate is testing explanations, not catching wrong answers.

### Limits

- The reader is a language model, not a person. No test with human readers has been run.
- The policy is illustrative. HMDA has no credit scores, so the policy only uses DTI, LTV and loan size.
- Some learned rules tell the intake agent to open with the outcome, so its turn starts to read like a decision. The decision agent still decides, but the line between roles gets blurrier.
- Local Meko shares one token across clients, so agents are told apart by `agent_id`. Postgres inside the context (Meko Cloud) was not used.
- Three runs per arm, 60 files each.


## Run it

Needs Python 3.10+ (standard library only), a running Meko (`meko start`, see the Meko README), and an Anthropic API key.

```sh
export ANTHROPIC_API_KEY=...
python3 data/sample.py                                   # 60 applications, fixed seed
python3 -m coldread.run --arm coldread --seed 1          # one arm, one run, writes results/runs/
python3 -m coldread.report                               # results/summary.json and results/results.md
python3 -m coldread.showcase --seed 1 --n 10             # explain notes + audit report as Meko artifacts
python3 -m coldread.site                                 # docs/index.html
```

`run_all.sh` runs every arm and seed. The Meko token is read from `MEKO_TOKEN` or Meko's own client token file.

## Files

```
coldread/agents.py      writer prompts, cold reader, critic, 476-word cut, scoring
coldread/run.py         one arm: datapack, team, audit, learning and promotion, resume from trace
coldread/policy.py      the policy as code: outcome, clause, what-if answer
coldread/meko.py        MCP and REST client for a local Meko
coldread/llm.py         Claude Messages API over plain HTTP
coldread/report.py      results/summary.json, results/results.md
coldread/showcase.py    explain notes, audit report, walkthrough
coldread/reader_baselines.py   the same stored traces read with no trace and with no cut
coldread/site.py        docs/index.html
data/                   HMDA extract and the 60-file sample
knowledge/              the policy uploaded to Meko
results/                every run, one JSON line per decision
results/discarded_v1/   gate and Cold Read runs with the first critic prompt, which only saw the cut trace
                        and kept blaming the decision agent; replaced by a prompt that also sees where
                        each turn falls against the budget. Kept for the record, not in the tables.
```

## License

MIT. HMDA data is public data released by the FFIEC/CFPB.
