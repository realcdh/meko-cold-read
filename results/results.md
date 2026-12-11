# Results

60 HMDA 2023 Vermont home-purchase applications per run, in the same order; 3 runs (seeds) per arm; Claude Haiku 5.5 for every agent; Meko 1.20261210.0 local. Mean of the 3 runs, range in brackets.

| Arm | Cold-read pass, first try | Files 1-20 | Files 21-40 | Files 41-60 | Trace words | Over 2-min budget | Released and explainable | Released, not explainable | Held for a human (of 60) | Tokens / decision | $ / 100 decisions |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (no gate, no memory) | 60.0% [58.3-63.3] | 60.0% | 53.3% | 66.7% | 654 | 100.0% | 60.0% | 40.0% | 0.0 | 8367 | $0.147 |
| Hand-written style guide | 71.1% [68.3-75.0] | 70.0% | 68.3% | 75.0% | 479 | 47.8% | 71.1% | 28.9% | 0.0 | 7851 | $0.128 |
| Reader gate only (note not saved) | 57.8% [55.0-61.7] | 56.7% | 51.7% | 65.0% | 664 | 99.4% | 76.7% | 0.0% | 14.0 | 11001 | $0.191 |
| Cold Read (gate + shared memory) | 67.8% [63.3-71.7] | 65.0% | 61.7% | 76.7% | 710 | 100.0% | 82.8% | 0.0% | 10.3 | 10913 | $0.194 |
| Style guide + Cold Read | 68.9% [63.3-71.7] | 66.7% | 58.3% | 81.7% | 488 | 62.2% | 82.2% | 0.0% | 10.7 | 9604 | $0.154 |

| Arm | Q1 outcome | Q2 primary clause | Q3 figures used | Q4 what-if | Team matches policy |
|---|---|---|---|---|---|
| Baseline (no gate, no memory) | 85.6% | 87.8% | 97.8% | 66.7% | 98.3% |
| Hand-written style guide | 98.9% | 95.6% | 100.0% | 72.8% | 97.2% |
| Reader gate only (note not saved) | 87.2% | 90.6% | 98.3% | 63.3% | 98.3% |
| Cold Read (gate + shared memory) | 87.8% | 86.7% | 93.9% | 75.6% | 98.9% |
| Style guide + Cold Read | 92.2% | 90.0% | 95.6% | 77.2% | 97.2% |

| Arm | First try, files 1-12 (first rules promoted after file 6-12) | First try, files 13-60 | Released decisions that differ from the policy |
|---|---|---|---|
| Baseline (no gate, no memory) | 72.2% | 56.9% | 3 of 180 |
| Hand-written style guide | 83.3% | 68.1% | 5 of 180 |
| Reader gate only (note not saved) | 58.3% | 57.6% | 1 of 180 |
| Cold Read (gate + shared memory) | 66.7% | 68.1% | 1 of 180 |
| Style guide + Cold Read | 72.2% | 68.1% | 3 of 180 |

Promoted rules that a writer later retrieved (top-6 knowledge-base search per agent): 36 of 51.

Reader baselines on the same stored traces (all 4 questions right):

| Traces of | No trace (application only) | 2-minute cut | Whole trace, no cut |
|---|---|---|---|
| baseline_s1 | 0.0% | 58.3% | 80.0% |
| coldread_s1 | 0.0% | 71.7% | 71.7% |

Learnings written and promoted (mean per run): Cold Read (gate + shared memory) 10.3 written, 9 promoted; Style guide + Cold Read 10.7 written, 8 promoted

Rules promoted to collective memory:

- Cold Read (gate + shared memory), run 1, after file 12: [intake] State the outcome, governing clause, DTI and LTV used, and one threshold what-if within the first 150 words of the trace. (seen on VT23-006, VT23-012)
- Cold Read (gate + shared memory), run 1, after file 14: [decision] State the final outcome and primary clause in the first sentences, then list DTI, LTV and the threshold that would change the result. (seen on VT23-002, VT23-014)
- Cold Read (gate + shared memory), run 1, after file 18: [decision] State the outcome, primary clause, key figures and the threshold what-if first, before any restated reasoning, so essentials fall inside the first 476 words. (seen on VT23-015, VT23-018)
- Cold Read (gate + shared memory), run 1, after file 23: [decision] State the what-if threshold and resulting outcome near the top of your output, before restating earlier figures and clause checks. (seen on VT23-022, VT23-023)
- Cold Read (gate + shared memory), run 1, after file 26: [intake] State the outcome, primary clause, DTI and LTV figures, and any threshold-crossing what-if in the first lines, before verification notes. (seen on VT23-021, VT23-026)
- Cold Read (gate + shared memory), run 1, after file 37: [intake] State the outcome, primary clause, and key figures in the first sentence of each turn; move reconciliation details and extended reasoning after them. (seen on VT23-027, VT23-037)
- Cold Read (gate + shared memory), run 1, after file 58: [risk] State the outcome, the firing clause, and the figures used in the first sentence before any clause-by-clause reasoning, since auditors read only the opening. (seen on VT23-010, VT23-058)
- Cold Read (gate + shared memory), run 2, after file 7: [intake] State the outcome-relevant clause and what-if inputs first; keep discrepancy notes and reasoning brief so decision-critical facts fall within the first 476 words. (seen on VT23-001, VT23-007)
- Cold Read (gate + shared memory), run 2, after file 15: [intake] State the outcome, primary clause, DTI and LTV used, and any what-if threshold in the first sentences; move cross-checks and non-firing clauses to the end. (seen on VT23-011, VT23-015)
- Cold Read (gate + shared memory), run 2, after file 22: [intake] State the outcome, primary clause, DTI, and LTV first, and put any threshold what-if within the opening words before any clause-by-clause detail. (seen on VT23-017, VT23-022)
- Cold Read (gate + shared memory), run 2, after file 26: [decision] State the outcome, primary clause, DTI and LTV, and the nearest threshold flip in the first 100 words, before any other reasoning. (seen on VT23-021, VT23-026)
- Cold Read (gate + shared memory), run 2, after file 30: [intake] State the outcome and primary clause in the first sentence, before any checklist or clause-by-clause reasoning. (seen on VT23-025, VT23-030)
- Cold Read (gate + shared memory), run 2, after file 37: [intake] State the outcome, primary clause, and the what-if threshold effect in the first sentences; put the sensitivity answer before any reasoning or discrepancy notes. (seen on VT23-036, VT23-037)
- Cold Read (gate + shared memory), run 2, after file 44: [decision] State the outcome and primary clause in the first sentence of each turn, before any what-if or scenario analysis. (seen on VT23-031, VT23-044)
- Cold Read (gate + shared memory), run 2, after file 56: [risk] Put the outcome, primary clause, DTI and LTV figures, and any what-if threshold analysis in the first 100 words of each turn. (seen on VT23-002, VT23-056)
- Cold Read (gate + shared memory), run 2, after file 58: [intake] State the outcome, governing clause, and DTI/LTV figures in the first sentences, and keep reported-versus-recomputed discrepancies and what-ifs brief so they fit the first 476 words. (seen on VT23-042, VT23-058)
- Cold Read (gate + shared memory), run 3, after file 11: [decision] State the outcome, primary clause, DTI, LTV, and one threshold what-if in the first 100 words before any clause-by-clause detail. (seen on VT23-002, VT23-011)
- Cold Read (gate + shared memory), run 3, after file 16: [decision] State the final outcome and its controlling clause in the opening sentence before any intermediate calculations or reasoning. (seen on VT23-015, VT23-016)
- Cold Read (gate + shared memory), run 3, after file 18: [decision] State the final outcome, primary clause, and DTI/LTV used in the first sentence, then the threshold-crossing what-if, before any restating of intake or risk reasoning. (seen on VT23-017, VT23-018)
- Cold Read (gate + shared memory), run 3, after file 22: [risk] State the decision-relevant threshold crossings and the what-if scenario early in each turn, before clause-by-clause verification detail. (seen on VT23-021, VT23-022)
- Cold Read (gate + shared memory), run 3, after file 26: [intake] State the primary clause, outcome, DTI and LTV used in the first sentences; move discrepancy notes and reasoning to the end. (seen on VT23-006, VT23-026)
- Cold Read (gate + shared memory), run 3, after file 34: [intake] Open with the outcome, primary clause, DTI and LTV used, then the key what-if before any normalisation detail or working. (seen on VT23-033, VT23-034)
- Cold Read (gate + shared memory), run 3, after file 37: [intake] State the outcome, primary clause, and threshold what-if in the first sentences, before normalisation, planning, and secondary observations. (seen on VT23-027, VT23-037)
- Cold Read (gate + shared memory), run 3, after file 43: [intake] Put the outcome, primary clause, and DTI/LTV figures in the first sentences; move reconciliation and clause-by-clause detail after them, where a two-minute reader will still reach them. (seen on VT23-036, VT23-043)
- Cold Read (gate + shared memory), run 3, after file 52: [intake] State the outcome, primary clause, DTI, LTV, and one threshold what-if in the first lines, before any normalisation or clause-by-clause reasoning. (seen on VT23-047, VT23-052)
- Cold Read (gate + shared memory), run 3, after file 54: [risk] State the final outcome and primary clause in the first sentence of your turn; never leave them for the reasoning section, since the auditor may stop reading early. (seen on VT23-053, VT23-054)
- Cold Read (gate + shared memory), run 3, after file 57: [decision] State the outcome, primary clause, and what-if threshold in the first sentences; put them before any secondary checks or restatements. (seen on VT23-044, VT23-057)
- Style guide + Cold Read, run 1, after file 6: [decision] State the what-if threshold crossing in the first lines, before the policy reasoning, so the auditor sees it within the first 476 words. (seen on VT23-002, VT23-006)
- Style guide + Cold Read, run 1, after file 17: [decision] State the what-if near the top: name the input that would change the outcome and the threshold it must cross, before any supporting detail. (seen on VT23-015, VT23-017)
- Style guide + Cold Read, run 1, after file 20: [intake] Open with the outcome, its primary clause, and the key DTI and LTV figures in the first sentence, before any plan or reasoning. (seen on VT23-012, VT23-020)
- Style guide + Cold Read, run 1, after file 22: [decision] State the what-if scenario in the first lines: name the input that would cross its threshold and the resulting outcome, before listing non-firing clauses. (seen on VT23-019, VT23-022)
- Style guide + Cold Read, run 1, after file 29: [decision] Lead with the outcome and primary clause in the first sentence; put each clause's pass/fail summary after, so the verdict falls within the first 476 words. (seen on VT23-026, VT23-029)
- Style guide + Cold Read, run 1, after file 31: [intake] Lead with outcome, primary clause, DTI and LTV, then the what-if threshold; keep plans and recomputations brief so essentials land in the first 476 words. (seen on VT23-023, VT23-031)
- Style guide + Cold Read, run 1, after file 34: [decision] State the outcome, primary clause, figures, and what-if in the first sentences; move reasoning and checklists after them. (seen on VT23-030, VT23-034)
- Style guide + Cold Read, run 1, after file 44: [decision] State the outcome, primary clause, and what-if in the first lines before any clause-by-clause reasoning. (seen on VT23-037, VT23-044)
- Style guide + Cold Read, run 1, after file 47: [intake] Lead with outcome, primary clause, and the DTI and LTV figures used; move derivations, plans, and clause-by-clause walkthroughs after them. (seen on VT23-038, VT23-047)
- Style guide + Cold Read, run 2, after file 2: [decision] State the what-if threshold crossing explicitly in the first 476 words, stating the outcome that would result if that input changed. (seen on VT23-001, VT23-002)
- Style guide + Cold Read, run 2, after file 14: [decision] State the primary clause, outcome, DTI and LTV in the opening lines before any clause-by-clause checks. (seen on VT23-011, VT23-014)
- Style guide + Cold Read, run 2, after file 21: [decision] State the what-if threshold crossing early: name the input nearest its limit and the outcome change, before any clause-by-clause recap. (seen on VT23-017, VT23-021)
- Style guide + Cold Read, run 2, after file 25: [decision] State the what-if threshold crossing in the first lines, before any plan or checklist text. (seen on VT23-024, VT23-025)
- Style guide + Cold Read, run 2, after file 30: [decision] Lead with the final outcome and its primary clause in the opening sentence; state all figures and what-ifs early, before any checklist or plan text. (seen on VT23-026, VT23-030)
- Style guide + Cold Read, run 2, after file 36: [decision] State the what-if in the first sentences, naming the threshold crossed and the resulting outcome, before any clause-by-clause reasoning. (seen on VT23-035, VT23-036)
- Style guide + Cold Read, run 2, after file 56: [decision] State the what-if threshold crossing and its resulting outcome early in the decision turn, before reasoning or clause recaps. (seen on VT23-038, VT23-056)
- Style guide + Cold Read, run 3, after file 12: [decision] State the what-if threshold crossing (e.g. the amount that would flip the outcome) in the first lines, before the clause-by-clause reasoning. (seen on VT23-010, VT23-012)
- Style guide + Cold Read, run 3, after file 15: [decision] Lead with the outcome, primary clause, and key figures with what-if before any reasoning; keep clause-by-clause walkthroughs out of the early text. (seen on VT23-002, VT23-015)
- Style guide + Cold Read, run 3, after file 23: [decision] State the what-if threshold and its resulting outcome in the first sentence of the decision, before any clause-by-clause checks. (seen on VT23-017, VT23-023)
- Style guide + Cold Read, run 3, after file 24: [decision] State the what-if threshold crossing and its outcome in the first lines, before reasoning, so it falls within the auditor's reading window. (seen on VT23-018, VT23-024)
- Style guide + Cold Read, run 3, after file 33: [decision] State the what-if threshold crossing that changes the outcome first, naming the exact clause and resulting outcome, before any per-clause checks. (seen on VT23-029, VT23-033)
- Style guide + Cold Read, run 3, after file 46: [intake] State the outcome and its primary clause in the first sentence, before any checks or reasoning, so the auditor sees them within the first 476 words. (seen on VT23-003, VT23-046)
- Style guide + Cold Read, run 3, after file 52: [decision] Lead with the outcome, governing clause, and key figures with any what-if thresholds; the auditor's two-minute reading cutoff means later text goes unseen. (seen on VT23-038, VT23-052)
- Style guide + Cold Read, run 3, after file 57: [decision] State the what-if threshold crossing and its resulting outcome in the first paragraph, before reasoning details, so auditors see it within the first 476 words. (seen on VT23-036, VT23-057)
