# Results

60 HMDA 2023 Vermont home-purchase applications per run, in the same order; 10 runs per arm; Claude Haiku 5.5 for every agent, model calls not seeded; Meko 1.20261210.0 local. Mean over runs, range in brackets.

| Arm | Cold-read pass, first try | Files 1-20 | Files 21-40 | Files 41-60 | Trace words | Over 2-min budget | Released and explainable | Released, not explainable | Held for a human (of 60) | Tokens / decision | $ / 100 decisions |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline (no gate, no memory) | 60.5% [55.0-71.7] | 58.0% | 55.0% | 68.5% | 658 | 99.5% | 60.5% | 39.5% | 0.0 | 8411 | $0.147 |
| Hand-written style guide | 69.7% [61.7-76.7] | 67.5% | 65.0% | 76.5% | 480 | 51.3% | 69.7% | 30.3% | 0.0 | 7921 | $0.129 |
| Reader gate only (note not saved) | 61.0% [55.0-66.7] | 58.5% | 56.0% | 68.5% | 659 | 99.5% | 76.7% | 0.0% | 14.0 | 10817 | $0.189 |
| Cold Read (gate + shared memory) | 66.8% [60.0-71.7] | 62.5% | 62.0% | 76.0% | 721 | 100.0% | 80.8% | 0.0% | 11.5 | 10918 | $0.195 |
| Style guide + Cold Read | 71.8% [63.3-81.7] | 71.5% | 65.0% | 79.0% | 491 | 60.7% | 84.5% | 0.0% | 9.3 | 9481 | $0.153 |

| Arm | Q1 outcome | Q2 primary clause | Q3 figures used | Q4 what-if | Team matches policy |
|---|---|---|---|---|---|
| Baseline (no gate, no memory) | 87.8% | 89.0% | 97.3% | 65.7% | 98.3% |
| Hand-written style guide | 99.2% | 95.8% | 99.8% | 72.0% | 98.2% |
| Reader gate only (note not saved) | 87.2% | 89.7% | 98.2% | 67.5% | 98.0% |
| Cold Read (gate + shared memory) | 91.3% | 90.8% | 97.5% | 74.0% | 98.0% |
| Style guide + Cold Read | 96.2% | 93.5% | 98.5% | 75.7% | 98.2% |

| Arm | First try, files 1-12 (first rules promoted after file 6-12) | First try, files 13-60 | Released decisions that differ from the policy |
|---|---|---|---|
| Baseline (no gate, no memory) | 65.0% | 59.4% | 10 of 600 |
| Hand-written style guide | 79.2% | 67.3% | 11 of 600 |
| Reader gate only (note not saved) | 64.2% | 60.2% | 1 of 600 |
| Cold Read (gate + shared memory) | 67.5% | 66.7% | 2 of 600 |
| Style guide + Cold Read | 80.0% | 69.8% | 8 of 600 |

Differences between arms (mean over runs, 95% bootstrap interval over runs):

| Comparison | Measure | Difference | 95% interval |
|---|---|---|---|
| Cold Read (gate + shared memory) vs Reader gate only (note not saved) | First-try pass, all files | +5.8 pts | +2.7 to +9.0 |
| Cold Read (gate + shared memory) vs Reader gate only (note not saved) | First-try pass, files 13-60 | +6.5 pts | +2.9 to +10.0 |
| Cold Read (gate + shared memory) vs Reader gate only (note not saved) | First-try pass, files 1-12 (few or no shared rules yet) | +3.3 pts | -5.0 to +11.7 |
| Cold Read (gate + shared memory) vs Reader gate only (note not saved) | Files held for a human, per run of 60 | -2.5 | -4.3 to -0.7 |
| Style guide + Cold Read vs Hand-written style guide | Released but not explainable (guide with and without the gate) | -30.3 pts | -32.8 to -27.8 |
| Style guide + Cold Read vs Hand-written style guide | First-try pass, all files | +2.2 pts | -2.0 to +6.5 |
| Style guide + Cold Read vs Cold Read (gate + shared memory) | First-try pass, all files | +5.0 pts | +1.0 to +9.5 |

Promoted rules that a writer later retrieved (top-6 knowledge-base search per agent): 64 of 68.

Reader baselines on the same stored traces (all 4 questions right):

| Traces of | No trace (application only) | 2-minute cut | Whole trace, no cut |
|---|---|---|---|
| baseline_s1 | 0.0% | 58.3% | 80.0% |
| coldread_s1 | 0.0% | 68.3% | 65.0% |

Learnings written and promoted (mean per run): Cold Read (gate + shared memory) 11 written, 4.1 promoted, 4.8 folded into a rule already shared; Style guide + Cold Read 9.5 written, 2.7 promoted, 4.7 folded into a rule already shared

Rules promoted to collective memory:

- Cold Read (gate + shared memory), run 1, after file 10: [risk] State the outcome, governing clause, and every threshold-relevant figure in the first sentences; put what-if sensitivity conclusions before any clause-by-clause walkthrough. (seen on VT23-007, VT23-010)
- Cold Read (gate + shared memory), run 1, after file 29: [intake] State the outcome and primary clause first; keep intake brief, since the decision rarely lies in the early turns, and put the DTI band and LTV before any other detail. (seen on VT23-014, VT23-029)
- Cold Read (gate + shared memory), run 1, after file 30: [decision] State the outcome and primary clause in the first sentence, before any checklist or working, so they fall within the auditor's reading window. (seen on VT23-002, VT23-030)
- Cold Read (gate + shared memory), run 1, after file 58: [intake] State the outcome, primary clause, and the exact figures used in the first lines; put unresolved input conflicts and their decisive effect there too, before any routine clause checks. (seen on VT23-053, VT23-058)
- Cold Read (gate + shared memory), run 2, after file 11: [decision] State the what-if threshold crossing near the top of the decision, since the auditor's reading budget ends before the closing reasoning. (seen on VT23-002, VT23-011)
- Cold Read (gate + shared memory), run 2, after file 13: [intake] State the figures the policy uses (DTI and LTV) in the first lines, and keep the mismatch note brief, so the key values land before the cutoff. (seen on VT23-005, VT23-013)
- Cold Read (gate + shared memory), run 2, after file 23: [intake] State the outcome, primary clause, and key figures in the opening sentence, and keep reasoning terse so the answer sits within the first 476 words. (seen on VT23-015, VT23-023)
- Cold Read (gate + shared memory), run 2, after file 35: [risk] State the outcome and primary clause in the first sentence of your output, before any per-clause checks, so they survive the two-minute cut. (seen on VT23-025, VT23-035)
- Cold Read (gate + shared memory), run 2, after file 36: [risk] State the outcome, primary clause, and the DTI and LTV figures used in the first sentences, before any clause-by-clause checks or side notes. (seen on VT23-012, VT23-036)
- Cold Read (gate + shared memory), run 3, after file 12: [intake] State the outcome-relevant conclusion (triggered clause and outcome) first, then the figures, before any normalisation or process narration. (seen on VT23-002, VT23-012)
- Cold Read (gate + shared memory), run 3, after file 14: [intake] State the outcome, primary clause, DTI, LTV, and one threshold what-if in the first lines, before any normalisation or plan steps. (seen on VT23-013, VT23-014)
- Cold Read (gate + shared memory), run 3, after file 15: [decision] State the outcome, primary clause, DTI/LTV used, and one threshold what-if in the first lines, before any reasoning. (seen on VT23-011, VT23-015)
- Cold Read (gate + shared memory), run 3, after file 37: [risk] State the outcome, primary clause, DTI and LTV used, and any threshold-crossing what-if in the first paragraph before any clause-by-clause reasoning. (seen on VT23-010, VT23-037)
- Cold Read (gate + shared memory), run 3, after file 47: [intake] State the outcome, governing clause, and key figures in the first sentences; cut derivations and side calculations so essentials appear within the first 476 words. (seen on VT23-046, VT23-047)
- Cold Read (gate + shared memory), run 4, after file 13: [intake] State the outcome and primary clause in the first sentence, then give DTI and LTV; move completeness checks and discrepancy notes after the essentials. (seen on VT23-007, VT23-013)
- Cold Read (gate + shared memory), run 4, after file 15: [decision] State the outcome, primary clause, DTI and LTV used, and the threshold-crossing what-if in the opening lines before any other reasoning. (seen on VT23-011, VT23-015)
- Cold Read (gate + shared memory), run 4, after file 23: [risk] State the decisive clause, the exact DTI and LTV figures, and the threshold-crossing what-if in the first lines, before any clause-by-clause checks. (seen on VT23-002, VT23-023)
- Cold Read (gate + shared memory), run 4, after file 30: [intake] State the outcome, primary clause, and key figures in the first sentence; put reasoning and rounding notes after, so essentials land within the first 476 words. (seen on VT23-019, VT23-030)
- Cold Read (gate + shared memory), run 5, after file 5: [decision] State the outcome, primary clause, and DTI/LTV figures in the opening sentence, then compress the clause-by-clause checks that follow. (seen on VT23-002, VT23-005)
- Cold Read (gate + shared memory), run 5, after file 17: [intake] Lead with the outcome, governing clause, and key figures (DTI, LTV) in the first lines; keep reasoning and restated checks brief. (seen on VT23-013, VT23-017)
- Cold Read (gate + shared memory), run 5, after file 24: [decision] State the outcome, primary clause, DTI, LTV, and the threshold-crossing what-if in the first lines of your turn. (seen on VT23-023, VT23-024)
- Cold Read (gate + shared memory), run 5, after file 25: [risk] State the outcome, firing clause, DTI, LTV, and threshold-crossing what-if in the first lines of each turn, before clause-by-clause detail. (seen on VT23-015, VT23-025)
- Cold Read (gate + shared memory), run 6, after file 12: [intake] State the outcome-relevant finding first, then trim the file-normalisation detail, so the decision and its primary clause land within the first 476 words. (seen on VT23-006, VT23-012)
- Cold Read (gate + shared memory), run 6, after file 15: [decision] State the outcome, primary clause, DTI and LTV figures, and one threshold what-if in the opening lines of your turn. (seen on VT23-011, VT23-015)
- Cold Read (gate + shared memory), run 6, after file 17: [intake] State the outcome, primary clause, and DTI/LTV figures in the opening lines, and put any what-if threshold analysis before lengthy normalisation notes. (seen on VT23-016, VT23-017)
- Cold Read (gate + shared memory), run 6, after file 37: [risk] State the what-if threshold crossing near the top of each turn, before clause-by-clause reasoning, so it lands in the first 476 words. (seen on VT23-013, VT23-037)
- Cold Read (gate + shared memory), run 6, after file 54: [risk] State the outcome and primary clause in the first sentence of each turn, before any threshold or what-if checks. (seen on VT23-047, VT23-054)
- Cold Read (gate + shared memory), run 7, after file 4: [risk] State the outcome and the primary firing clause in the first sentence of your output, before any per-clause checks or discrepancy notes. (seen on VT23-002, VT23-004)
- Cold Read (gate + shared memory), run 7, after file 10: [intake] State the decisive figure and any unresolved conflict in the first sentences, before recalculations, so the outcome, clause, and LTV are visible early. (seen on VT23-008, VT23-010)
- Cold Read (gate + shared memory), run 7, after file 15: [risk] State the outcome, primary clause, DTI/LTV figures, and flip thresholds in the first sentences; move restated intake reasoning to the end. (seen on VT23-007, VT23-015)
- Cold Read (gate + shared memory), run 7, after file 24: [all] Put the outcome, controlling clause, key figures, and any threshold-crossing what-if in the first 476 words; state the what-if explicitly rather than leaving it implied. (seen on VT23-018, VT23-024)
- Cold Read (gate + shared memory), run 8, after file 11: [decision] State the outcome, primary clause, DTI and LTV, and the nearest threshold crossing in the opening sentences, before any clause-by-clause checks. (seen on VT23-007, VT23-011)
- Cold Read (gate + shared memory), run 8, after file 21: [risk] State the outcome, controlling clause, and the DTI and LTV figures in the first lines, and put what-if thresholds before any caveats. (seen on VT23-002, VT23-021)
- Cold Read (gate + shared memory), run 8, after file 24: [intake] State the outcome-driving figures and their threshold status in the first lines; cut restated input fields and verbose normalisation notes so the decision-relevant values land before word 476. (seen on VT23-017, VT23-024)
- Cold Read (gate + shared memory), run 9, after file 10: [decision] State the final outcome, primary clause, DTI and LTV figures, and one threshold what-if in the opening lines of the decision turn. (seen on VT23-006, VT23-010)
- Cold Read (gate + shared memory), run 9, after file 24: [intake] State the decisive figures and threshold-crossing facts in the first sentences: the DTI and LTV values as reported, and the clause-relevant status. (seen on VT23-017, VT23-024)
- Cold Read (gate + shared memory), run 10, after file 10: [decision] State the final outcome and its primary clause in the opening sentence, before any discussion of unresolved discrepancies or verification steps. (seen on VT23-001, VT23-010)
- Cold Read (gate + shared memory), run 10, after file 14: [intake] State the outcome and primary clause in the first sentence, before any normalisation details or clause-by-clause checks. (seen on VT23-005, VT23-014)
- Cold Read (gate + shared memory), run 10, after file 17: [decision] State the outcome, primary clause, DTI and LTV figures, and the threshold-crossing what-if in the first lines before any plan or reasoning. (seen on VT23-012, VT23-017)
- Cold Read (gate + shared memory), run 10, after file 33: [intake] Put the outcome, governing clause, DTI and LTV figures, and any threshold-crossing what-if in the first 200 words, before any reasoning. (seen on VT23-026, VT23-033)
- Cold Read (gate + shared memory), run 10, after file 34: [risk] State the decisive threshold comparison and the what-if scenario early in your turn; put essentials before any recomputation or clause-by-clause enumeration. (seen on VT23-007, VT23-034)
- Style guide + Cold Read, run 1, after file 22: [decision] State the what-if explicitly: name the input that would flip the outcome and the threshold it must cross, placed in the opening lines. (seen on VT23-015, VT23-022)
- Style guide + Cold Read, run 1, after file 24: [decision] Open with the outcome, primary clause, DTI and LTV, and the threshold what-if in the first 100 words; move reasoning and plans after. (seen on VT23-023, VT23-024)
- Style guide + Cold Read, run 2, after file 12: [decision] State the what-if directly: name the threshold each input must cross to change the outcome, and the resulting outcome, early in the trace. (seen on VT23-007, VT23-012)
- Style guide + Cold Read, run 2, after file 15: [decision] State the outcome, primary clause, DTI and LTV used, and any what-if threshold flip in the first lines, before any reasoning or plan. (seen on VT23-005, VT23-015)
- Style guide + Cold Read, run 2, after file 34: [intake] State the outcome, governing clause, DTI and LTV figures, and any threshold-crossing sensitivity in the opening lines, before completeness checks and arithmetic. (seen on VT23-023, VT23-034)
- Style guide + Cold Read, run 3, after file 14: [intake] State the outcome, primary clause, DTI and LTV figures, and the key threshold result in the opening sentences, before any clause-by-clause reasoning. (seen on VT23-011, VT23-014)
- Style guide + Cold Read, run 3, after file 18: [decision] State the what-if threshold crossing explicitly in the decision turn, naming the input value and resulting outcome, placed before any repeated clause-checking. (seen on VT23-002, VT23-018)
- Style guide + Cold Read, run 3, after file 29: [intake] State the outcome, primary clause, DTI and LTV first, then list clauses that did not fire; keep the what-if threshold within the first 476 words. (seen on VT23-017, VT23-029)
- Style guide + Cold Read, run 3, after file 37: [decision] State the outcome, primary clause, DTI, LTV, and a what-if within the first 150 words, before any reasoning or discrepancy notes. (seen on VT23-026, VT23-037)
- Style guide + Cold Read, run 4, after file 5: [decision] State the outcome, primary clause, DTI, LTV, and one threshold what-if in the first 100 words; move plans and reasoning after. (seen on VT23-002, VT23-005)
- Style guide + Cold Read, run 4, after file 15: [decision] State the flip condition and its outcome in the opening sentence of the decision, before figures or conflict notes. (seen on VT23-010, VT23-015)
- Style guide + Cold Read, run 4, after file 17: [intake] State the outcome, primary clause, DTI and LTV values, and any what-if threshold in the first sentences; keep reasoning and plans brief. (seen on VT23-014, VT23-017)
- Style guide + Cold Read, run 5, after file 15: [intake] State the outcome and primary clause in the first sentence, before any plan, normalisation, or reasoning detail. (seen on VT23-002, VT23-015)
- Style guide + Cold Read, run 5, after file 23: [decision] State the outcome, controlling clause, and the threshold-crossing what-if in the first lines before any restated reasoning. (seen on VT23-019, VT23-023)
- Style guide + Cold Read, run 5, after file 37: [intake] State the controlling clause, DTI, and LTV figures in the first sentence, using the exact reported values, before any plan or ordering detail. (seen on VT23-017, VT23-037)
- Style guide + Cold Read, run 6, after file 5: [decision] State the what-if explicitly: name the input that would cross its threshold and the resulting outcome, placed before the reasoning. (seen on VT23-002, VT23-005)
- Style guide + Cold Read, run 6, after file 15: [decision] Put the outcome, primary clause, and threshold what-if in the first sentence of each turn, before any reasoning or plan text. (seen on VT23-013, VT23-015)
- Style guide + Cold Read, run 6, after file 26: [decision] Put the outcome, governing clause, key figures, and what-if in the first lines of each turn; defer working notes and discrepancies to the end. (seen on VT23-025, VT23-026)
- Style guide + Cold Read, run 7, after file 11: [intake] State the outcome, primary clause, and key figures with thresholds first; trim plans and repeated clause checks so the what-if is reached early. (seen on VT23-010, VT23-011)
- Style guide + Cold Read, run 7, after file 14: [decision] State the primary clause and the threshold it crossed, with the figures used, in the opening lines before any clause-by-clause checking. (seen on VT23-002, VT23-014)
- Style guide + Cold Read, run 7, after file 21: [decision] State the what-if first: name the single input whose threshold crossing changes the outcome, and the clause it triggers, before any other reasoning. (seen on VT23-020, VT23-021)
- Style guide + Cold Read, run 8, after file 10: [intake] Put the outcome, primary clause, DTI and LTV used, and any what-if threshold in the first sentences; defer plans and cross-checks to later turns. (seen on VT23-002, VT23-010)
- Style guide + Cold Read, run 8, after file 17: [decision] Put the outcome, governing clause, key figures, and threshold what-if in the opening lines; never rely on text past the first 476 words. (seen on VT23-011, VT23-017)
- Style guide + Cold Read, run 9, after file 6: [decision] State the outcome, primary clause, key figures, and the threshold-crossing what-if in the first lines before any reasoning or plan. (seen on VT23-002, VT23-006)
- Style guide + Cold Read, run 9, after file 49: [all] State the primary outcome, its clause, and the threshold-crossing what-if within the first 476 words; put repeated clause checks after the essentials. (seen on VT23-024, VT23-049)
- Style guide + Cold Read, run 10, after file 6: [decision] State the outcome, primary clause, DTI/LTV used, and one threshold what-if in the first lines before any clause-by-clause checks. (seen on VT23-001, VT23-006)
- Style guide + Cold Read, run 10, after file 36: [intake] State the primary denial clause and its figures in the first sentence of each turn, before any secondary clause analysis or alternate calculations. (seen on VT23-002, VT23-036)
