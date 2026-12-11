# Audit report: Cold Read run 1

Datapack `a3365647-0bf2-4df0-a7c4-462377684ba5`. 60 pre-screen decisions by the intake, risk and decision agents; every turn, memory write and promotion below comes from the run log (results/runs), which records the Meko conversation, memory and artifact ids; Meko call counts are read from Meko's REST API.

## Summary

- Decisions: 60; outcomes {'APPROVE': 20, 'DENY': 17, 'REFER': 23}
- Passed the cold read on the first try: 43
- Resumed from the trace after a failed read: 17 (from the {'decision': 7, 'intake': 7, 'risk': 3} agent)
- Released after the gate: 51; held for a human underwriter: 9
- Learnings written by the auditor: 10; promoted to collective memory: 7

## Rules in collective memory (provenance)

- `062c4f81-f81d-42bf-8f21-b1117a95e974` [intake] State the outcome, governing clause, DTI and LTV used, and one threshold what-if within the first 150 words of the trace. - promoted after file 12, seen on VT23-006, VT23-012
- `215c3de3-1cce-4ba8-9fe8-81865e8e7f4b` [decision] State the final outcome and primary clause in the first sentences, then list DTI, LTV and the threshold that would change the result. - promoted after file 14, seen on VT23-002, VT23-014
- `d581b827-574b-4f63-b60f-fbf21641dbd4` [decision] State the outcome, primary clause, key figures and the threshold what-if first, before any restated reasoning, so essentials fall inside the first 476 words. - promoted after file 18, seen on VT23-015, VT23-018
- `d79b6bd3-e1cb-49ec-a391-22b3dc6786d4` [decision] State the what-if threshold and resulting outcome near the top of your output, before restating earlier figures and clause checks. - promoted after file 23, seen on VT23-022, VT23-023
- `d306b149-4a9f-4c0b-839b-3f84809bfded` [intake] State the outcome, primary clause, DTI and LTV figures, and any threshold-crossing what-if in the first lines, before verification notes. - promoted after file 26, seen on VT23-021, VT23-026
- `0de93269-6483-4963-b77c-996cb71a8164` [intake] State the outcome, primary clause, and key figures in the first sentence of each turn; move reconciliation details and extended reasoning after them. - promoted after file 37, seen on VT23-027, VT23-037
- `0f155ed3-f6b9-479c-8c49-7f769972814e` [risk] State the outcome, the firing clause, and the figures used in the first sentence before any clause-by-clause reasoning, since auditors read only the opening. - promoted after file 58, seen on VT23-010, VT23-058

## Held for a human

- VT23-006: team REFER (PS-5); reader still missed q4_what_if; auditor conversation `bc5cbfef8b0143ea5eb27d9cc5516cc0`
- VT23-007: team DENY (PS-4); reader still missed q1_outcome, q2_clause, q3_figures; auditor conversation `569949ec055c68c9b52d686d94723712`
- VT23-014: team REFER (PS-5); reader still missed q1_outcome, q2_clause, q4_what_if; auditor conversation `25d02b229c70400024f9089217ee5b90`
- VT23-018: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `f81b424c7b328bded36577b6b2672bde`
- VT23-022: team DENY (PS-2); reader still missed q3_figures, q4_what_if; auditor conversation `b416e3ff558de29be27395904adc3393`
- VT23-023: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `c272c863630ff4fca93ee3c0e0761112`
- VT23-026: team REFER (PS-1); reader still missed q4_what_if; auditor conversation `70a678eb20fc8c8a319a96ab75b05927`
- VT23-036: team DENY (PS-2); reader still missed q2_clause; auditor conversation `b2ec0f74f6eb2ed03f621e1af26d1cfb`
- VT23-058: team REFER (PS-1); reader still missed q1_outcome, q2_clause, q3_figures; auditor conversation `63b17fccf08649e90c87cdfcae3c52da`

## Decision log

| File | Outcome | Clause | Cold read 1st | Resumed from | Released | Rules applied (first attempt) | Meko calls (writer convs) |
|---|---|---|---|---|---|---|---|
| VT23-001 | APPROVE | PS-0 | yes | - | yes | 0 | 3 |
| VT23-002 | DENY | PS-2 | no | decision | yes | 0 | 3 |
| VT23-003 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-004 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-005 | REFER | PS-5 | yes | - | yes | 0 | 3 |
| VT23-006 | REFER | PS-5 | no | intake | held | 0 | 3 |
| VT23-007 | DENY | PS-4 | no | risk | held | 0 | 3 |
| VT23-008 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-009 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-010 | DENY | PS-4 | no | risk | yes | 0 | 3 |
| VT23-011 | REFER | PS-5 | yes | - | yes | 0 | 3 |
| VT23-012 | REFER | PS-5 | no | intake | yes | 0 | 3 |
| VT23-013 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-014 | REFER | PS-5 | no | decision | held | 1 | 3 |
| VT23-015 | DENY | PS-2 | no | decision | yes | 2 | 3 |
| VT23-016 | REFER | PS-3 | yes | - | yes | 2 | 3 |
| VT23-017 | REFER | PS-1 | yes | - | yes | 2 | 3 |
| VT23-018 | DENY | PS-2 | no | decision | held | 2 | 3 |
| VT23-019 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-020 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-021 | APPROVE | PS-0 | no | intake | yes | 3 | 3 |
| VT23-022 | DENY | PS-2 | no | decision | held | 3 | 3 |
| VT23-023 | DENY | PS-2 | no | decision | held | 3 | 3 |
| VT23-024 | DENY | PS-2 | yes | - | yes | 3 | 3 |
| VT23-025 | DENY | PS-2 | yes | - | yes | 3 | 3 |
| VT23-026 | REFER | PS-1 | no | intake | held | 3 | 3 |
| VT23-027 | APPROVE | PS-0 | no | intake | yes | 5 | 3 |
| VT23-028 | REFER | PS-3 | yes | - | yes | 5 | 3 |
| VT23-029 | REFER | PS-5 | yes | - | yes | 5 | 3 |
| VT23-030 | REFER | PS-5 | yes | - | yes | 5 | 3 |
| VT23-031 | APPROVE | PS-0 | yes | - | yes | 5 | 3 |
| VT23-032 | REFER | PS-3 | yes | - | yes | 5 | 3 |
| VT23-033 | APPROVE | PS-0 | yes | - | yes | 5 | 3 |
| VT23-034 | APPROVE | PS-0 | yes | - | yes | 5 | 3 |
| VT23-035 | APPROVE | PS-0 | yes | - | yes | 5 | 3 |
| VT23-036 | DENY | PS-2 | no | decision | held | 5 | 3 |
| VT23-037 | DENY | PS-2 | no | intake | yes | 5 | 3 |
| VT23-038 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-039 | REFER | PS-3 | yes | - | yes | 6 | 3 |
| VT23-040 | REFER | PS-3 | yes | - | yes | 6 | 3 |
| VT23-041 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-042 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-043 | DENY | PS-4 | yes | - | yes | 6 | 3 |
| VT23-044 | REFER | PS-5 | yes | - | yes | 6 | 3 |
| VT23-045 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-046 | REFER | PS-3 | yes | - | yes | 6 | 3 |
| VT23-047 | DENY | PS-4 | yes | - | yes | 6 | 3 |
| VT23-048 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-049 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-050 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-051 | REFER | PS-3 | yes | - | yes | 6 | 3 |
| VT23-052 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-053 | DENY | PS-4 | yes | - | yes | 6 | 3 |
| VT23-054 | REFER | PS-3 | yes | - | yes | 6 | 3 |
| VT23-055 | APPROVE | PS-0 | yes | - | yes | 6 | 3 |
| VT23-056 | DENY | PS-2 | yes | - | yes | 6 | 3 |
| VT23-057 | DENY | PS-2 | yes | - | yes | 6 | 3 |
| VT23-058 | REFER | PS-1 | no | risk | held | 6 | 3 |
| VT23-059 | APPROVE | PS-0 | yes | - | yes | 7 | 3 |
| VT23-060 | DENY | PS-2 | no | intake | yes | 7 | 3 |

## Explain-this-decision notes

- VT23-051: artifact `25112d16-5653-423b-aa60-777a4360b1dd`
- VT23-052: artifact `a1319f44-f4cc-46d8-b68e-986f4b1a0ad9`
- VT23-053: artifact `95b56921-cb95-434f-b150-f79510f4d6d7`
- VT23-054: artifact `1e1b4b81-e86b-42e0-a0dd-774c0b416fcc`
- VT23-055: artifact `2aa19bae-1c4f-453d-995e-593654c890b9`
- VT23-056: artifact `9a89368f-2758-4bd2-8542-4cd881179da9`
- VT23-057: artifact `c4052d37-6cb2-4698-bc44-292cf62608bf`
- VT23-058: artifact `f9feff7b-43b8-480b-aead-3de5d65ed458`
- VT23-059: artifact `90bdf73e-c8b9-4ee4-b73d-01eeddf1cc21`
- VT23-060: artifact `3477fab8-5989-44fe-8104-2e0f39bdfd4e`
