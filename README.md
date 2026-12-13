# Cold Read

**A decision only leaves the team when a reader who has never seen the system can explain it from its trace in two minutes.**

ContextCon: Remember Everything, Theme 07 (Best auditability). Built on [Meko](https://github.com/yugabyte/meko) 1.20261210.0, run locally.

Theme 07 asks: *can a judge who has never seen the system explain one decision from its trace within 2 minutes?* Cold Read turns that sentence into a check that runs on every decision. A three-agent team pre-screens real mortgage applications. A fourth agent, the cold reader, gets the first 476 words of the team's trace and nothing else. If it can't answer four plain questions about the decision, a critic writes down one rule about how to write traces and the team is resumed from its trace. If the second read fails too, the decision is held for a human. Once the same rule has come up on two different files, it is promoted to the team's shared knowledge, unless it only rewords a rule that is already shared; then it is folded into that rule and deleted. Before each turn every writer pulls the shared rules for its role from Meko's knowledge-base search.

Over 10 runs of 60 real applications, the style guide plus Cold Read released no decision that a first-time reader could not explain (a guide alone released 30% of them), had the highest first-try pass rate of any arm (71.8%, though only 2 points above the guide alone, within run-to-run noise), and held about 9 of 60 files per run for a human, at $0.15 per 100 decisions. A second test carried each run's shared rules into a fresh datapack and ran 60 applications none of the runs had seen: the gate again released nothing unexplainable while the guide alone released 27.8%, but starting with carried rules did not raise the first-try pass rate by a measurable amount.

## Why 476 words

The average silent reading rate for English non-fiction is 238 words a minute (Brysbaert, 2019, *Journal of Memory and Language* 109, 104047). Two minutes is 476 words, so the reader agent is given the first 476 words of the trace and nothing after them.

The four questions. Two answers come from outside the trace (the HMDA record and the policy code); the outcome and the clause are the team's own decision, so the gate checks that a decision is explained, not that it is right:

| Question | Correct answer comes from |
|---|---|
| Q1 What was the outcome? | the team's own recorded decision |
| Q2 Which policy clause decided it? | the team's own recorded decision |
| Q3 What DTI and LTV did the team use? | the public HMDA record |
| Q4 What would the outcome be if one input crossed a threshold? (one question per file, generated from the policy) | the policy written as code (`coldread/policy.py`) |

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
                same rule on 2 files ─► rewording of a   earlier turns read back from Meko,
                shared rule? fold it in (memory_delete)  the named agent and later ones rerun
                otherwise memory_promote
```

### How Meko is used

| Meko part | Where | What for |
|---|---|---|
| Datapacks | `run.setup_datapack` (REST `POST /api/v1/datapacks`) | one per run, so runs never share memory |
| Knowledge base | `knowledgebase_upload_file`, `knowledgebase_search` | the pre-screen policy; every agent retrieves it. Promoted rules come back through the same search (`source == "memory"`) |
| Conversations and decision traces | `conversation_create`, `conversation_add_message` (input, output, plan, reasoning, metadata) | one conversation per agent per decision; `handoff_from` links them into one cross-agent trace |
| Reading traces back | `conversation_get` | the cold reader, the critic and the resume step all read the trace from Meko, never from local variables |
| Learning memory | `memory_search`, `memory_add` | each failed read leaves one rule; a similar rule (cosine ≥ 0.60, same agent) counts as support |
| Collective memory | `memory_promote`, `memory_delete_by_id` | a rule supported by two different files is promoted and shows up under Memories → Collective. If it only rewords a rule already shared (a one-line model check), its support is added to that rule and the duplicate learning is deleted, so collective memory stays short: about 4 rules per run |
| Artifacts | `artifact_put` | plain-English "explain this decision" notes for a non-technical reader and an audit report built from trace data |
| Call log | REST `GET /api/v1/datapacks/:id/conversations/:cid` | the audit report counts the Meko calls behind each decision |

Every agent writes under its own `agent_id` (intake, risk, decision, auditor, librarian), so the Meko UI shows who wrote what.

## Data

- **Applications**: HMDA 2023 public Loan/Application Register for Vermont, home purchase, actions 1 (originated) and 3 (denied), downloaded from the FFIEC/CFPB HMDA Data Browser (`data/raw/`, SHA-256 `849147f5…0d46ba`). `data/sample.py` keeps conventional, first-lien, principal-residence files with income and property value present (3,628 rows) and draws 60 with a fixed seed, stratified by the clause the policy would apply.
- **Policy**: `knowledge/prescreen_policy.md` is an illustrative pre-screen policy built from public thresholds: Fannie Mae Selling Guide B3-6-02 (DTI 36 / 45 / 50%), a 97% LTV ceiling, and the FHFA 2023 conforming loan limit ($726,200). It is not any lender's real policy.

## Experiment

Same 60 files in the same order, 10 runs per arm (`--seed` is a run label; model calls are not seeded), Claude Haiku 5.5 for every agent (thinking off). Arms:

| Arm | Gate (hold and resume) | Shared memory | Style guide |
|---|---|---|---|
| Baseline | no | no | no |
| Hand-written style guide | no | no | yes, 4 lines written once |
| Reader gate only | yes, the critic's note is used once and thrown away | no | no |
| Cold Read | yes | yes | no |
| Style guide + Cold Read | yes | yes | yes |

A second test, on 60 more files (below, point 5), adds two arms that start with the shared rules an earlier run promoted.

## Results

Full tables, per-run numbers and every promoted rule: [`results/results.md`](results/results.md). Page with the chart and one decision read side by side: [`docs/index.html`](docs/index.html).

| Arm | Read correctly, first try | Files 41-60 | Trace words | Released, explainable | Released, not explainable | Held for a human (of 60) | $ / 100 decisions |
|---|---|---|---|---|---|---|---|
| Baseline | 60.5% [55.0-71.7] | 68.5% | 658 | 60.5% | 39.5% | 0.0 | $0.15 |
| Hand-written style guide | 69.7% [61.7-76.7] | 76.5% | 480 | 69.7% | 30.3% | 0.0 | $0.13 |
| Reader gate only | 61.0% [55.0-66.7] | 68.5% | 659 | 76.7% | 0.0% | 14.0 | $0.19 |
| Cold Read | 66.8% [60.0-71.7] | 76.0% | 721 | 80.8% | 0.0% | 11.5 | $0.20 |
| Style guide + Cold Read | 71.8% [63.3-81.7] | 79.0% | 491 | 84.5% | 0.0% | 9.3 | $0.15 |

Mean of 10 runs, range in brackets; intervals below are 95% bootstrap intervals over runs. What the numbers say:

1. **Without a gate, about 40% of released decisions can't be explained in two minutes.** With no gate the team releases every decision, and a first-time reader gets 39.5% of them wrong on at least one of the four questions. A hand-written style guide brings that to 30.3%. With the gate the figure is 0% by construction, because a file is only released after a cold read passes; the cost is the files held for a human and a second read for some files.
2. **Shared memory makes the gate easier to pass, and the gain comes after rules exist.** Cold Read and the gate-only arm run the same gate and the same resume; only Cold Read keeps the critic's rules. First-try pass: +5.8 points (95% interval +2.7 to +9.0). On files 13-60, after the first rules are shared: +6.5 points (95% interval +2.9 to +10.0). On files 1-12, before most rules exist, the gap is +3.3 points (95% interval -5.0 to +11.7), an interval that includes zero. Files held for a human per run: 14.0 without memory, 11.5 with it (-2.5, interval -4.3 to -0.7).
3. **The guide and the memory work on different parts of the trace.** The guide cuts length (480 words against 658). The learned rules don't shorten traces (721 words); they move the outcome, clause, figures and what-if to the top, and the what-if question gains most (65.7% to 74.0%). Together they had the best first-try rate, 71.8%: 5.0 points above Cold Read alone (interval +1.0 to +9.5) and 2.2 above the guide alone, a lead within run-to-run noise (interval -2.0 to +6.5). They also held the fewest files for a human, 9.3 of 60, and unlike the guide alone they released nothing unexplainable.
4. **The 476-word cut hurts the baseline.** On the stored traces of run 1, the baseline passes 80.0% read whole and 58.3% cut at word 476. Cold Read traces pass 68.3% cut and 65.0% whole, because their answers sit near the top. With no trace at all the reader gets 0% right.

5. **Shared rules carried to 60 new files did not raise the first-try rate by a measurable amount; the gate still released nothing unexplainable.** `run_carry.sh` takes 60 more applications from the same HMDA file (VT23-101..160, the next rows of the same seeded shuffle, none overlapping the first 60). The carry arms open a fresh datapack, add the collective rules that run k promoted on files 1-60 (`memory_add`, then `memory_promote`; 4.1 rules on average, 2.7 with the guide), and then learn as usual. Ten runs per arm, full table in [`results/transfer.md`](results/transfer.md):

| Arm, 60 new files | Read correctly, first try | Files 1-12 | Released, not explainable | Held for a human (of 60) | New rules promoted / folded in |
|---|---|---|---|---|---|
| Cold Read, empty memory | 68.0% | 73.3% | 0.0% | 11.3 | 3.6 / 4.6 |
| Cold Read, rules carried | 71.8% | 72.5% | 0.0% | 9.2 | 1.2 / 6.2 |
| Hand-written style guide | 72.2% | 76.7% | 27.8% | 0.0 | - |
| Style guide + Cold Read, empty memory | 75.0% | 72.5% | 0.0% | 7.8 | 2.6 / 4.0 |
| Style guide + Cold Read, rules carried | 73.2% | 80.0% | 0.0% | 8.5 | 0.1 / 6.9 |

   On the new files the guide alone again released about three in ten decisions a first-time reader could not explain (27.8%, against 30.3% on the first 60), and every gated arm released none. Carried rules did not move the first-try rate by a measurable amount: +3.8 points without the guide (95% interval -1.7 to +9.8) and -1.8 with it (-6.5 to +3.3). With the guide, files 1-12 went from 72.5% to 80.0%, but that interval (-2.5 to +18.3) includes zero too. With carried rules the memory grew differently: almost every new critic note turned out to reword a rule already shared and was folded into it (6.2 folded, 1.2 promoted per run, against 4.6 and 3.6 from an empty memory; with the guide 6.9 and 0.1). The critic kept naming the same faults on the new files, so the shared set stayed at four or five rules.

The team's decision matched the policy-as-code in 98.0-98.3% of files in every arm. Across all runs, 11 of 1,800 decisions released through the gate differed from the policy; a decision that disagrees with the policy still passes if the reader can explain it.

### Limits

- The reader is a language model, not a person. No test with human readers has been run.
- The policy is illustrative. HMDA has no credit scores, so the policy only uses DTI, LTV and loan size.
- Some learned rules tell the intake agent to open with the outcome, so its turn starts to read like a decision. The decision agent still decides, but the line between roles gets blurrier.
- Local Meko shares one token across clients, so agents are told apart by `agent_id`. Postgres inside the context (Meko Cloud) was not used.
- Ten runs per arm, 60 files each, one model (Haiku 5.5), one state's applications. The carryover test moves rules once, from a run on files 1-60 to a run on files 101-160; it does not chain runs, and its 60 new files have no PS-1 case (both eligible ones are in the first set).
- Consolidation is a model call, so it sometimes keeps two close rules (run 1 shares two intake rules).
- Q3 is easy: turn 1 quotes the application, so the HMDA figures sit in the first 40 words. Q4's wording follows the deciding clause (a DTI question for a DTI clause), which can hint at Q2.
- HMDA's `loan_to_value_ratio` is the combined LTV; the policy uses it as LTV.


## Run it

Needs Python 3.10+ (standard library only), a running Meko (`meko start`, see the Meko README), and an Anthropic API key.

```sh
export ANTHROPIC_API_KEY=...
python3 data/sample.py                                   # 60 applications, fixed seed
python3 -m coldread.run --arm coldread --seed 1          # one arm, one run, writes results/runs/
python3 -m coldread.report                               # results/summary.json and results/results.md
python3 -m coldread.showcase --seed 1 --n 10             # explain notes + audit report as Meko artifacts
python3 -m coldread.site                                 # docs/index.html
sh run_carry.sh                                          # carryover test on 60 new files, results/transfer.md
```

`python3 -m coldread.reader_baselines --arm baseline --seed 1` re-reads stored traces with no trace and with no cut. `run_all.sh` runs everything. `python3 -m unittest discover -s tests` checks, offline, each policy clause, that every what-if crosses its boundary, that the 60 sample labels match the policy code, the 476-word cut and the scoring. The Meko token is read from `MEKO_TOKEN` (get one with `meko token`), else from the token files in `MEKO_DATA_DIR`. Meko's address is read from `MEKO_URL` (default `http://127.0.0.1:7791`; `meko status` prints yours).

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
coldread/transfer.py    results/transfer.md: shared rules carried to 60 new files
run_carry.sh            the carryover test (50 runs: 5 arms x 10)
tests/test_core.py      offline checks: policy clauses, what-if answers, sample labels, 476-word cut, scoring,
                        the new files never overlap the first 60, carried rules are the promoted ones
data/                   HMDA extract, the 60-file sample and 60 more files for the carryover test
knowledge/              the policy uploaded to Meko
results/                every run, one JSON line per decision (runs_holdout/: the carryover test)
results/earlier_v2_no_merge/   Cold Read runs (3 per memory arm) from before rules were consolidated: about 9
                        near-identical rules were promoted per run. Kept for the record, not in the tables.
results/discarded_v1/   gate and Cold Read runs with the first critic prompt, which only saw the cut trace
                        and kept blaming the decision agent; replaced by a prompt that also sees where
                        each turn falls against the budget. Kept for the record, not in the tables.
```

## License

MIT. HMDA data is public data released by the FFIEC/CFPB.
