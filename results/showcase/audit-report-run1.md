# Audit report: Cold Read run 1

Datapack `e4c668d6-a70c-492e-a357-2d07afdd14b2`. 60 pre-screen decisions by the intake, risk and decision agents; every turn, memory write and promotion below comes from the run log (results/runs), which records the Meko conversation, memory and artifact ids; Meko call counts are read from Meko's REST API.

## Summary

- Decisions: 60; outcomes {'APPROVE': 20, 'DENY': 16, 'REFER': 24}
- Passed the cold read on the first try: 41
- Resumed from the trace after a failed read: 19 (from the {'decision': 3, 'risk': 12, 'intake': 4} agent)
- Released after the gate: 47; held for a human underwriter: 13
- Learnings written by the auditor: 10; promoted to collective memory: 4

## Rules in collective memory (provenance)

- `91c8be2f-65a5-4355-b33d-93f91df555f6` [risk] State the outcome, governing clause, and every threshold-relevant figure in the first sentences; put what-if sensitivity conclusions before any clause-by-clause walkthrough. - promoted after file 10, seen on VT23-007, VT23-010
- `34333d1a-9e3a-4276-b204-118e9f5a1592` [intake] State the outcome and primary clause first; keep intake brief, since the decision rarely lies in the early turns, and put the DTI band and LTV before any other detail. - promoted after file 29, seen on VT23-014, VT23-029
- `63fc42b9-6dd3-46cd-b609-839392f51fc0` [decision] State the outcome and primary clause in the first sentence, before any checklist or working, so they fall within the auditor's reading window. - promoted after file 30, seen on VT23-002, VT23-030
- `0b34a236-2bb5-46d7-b396-7122017815b5` [intake] State the outcome, primary clause, and the exact figures used in the first lines; put unresolved input conflicts and their decisive effect there too, before any routine clause checks. - promoted after file 58, seen on VT23-053, VT23-058

## Held for a human

- VT23-002: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `c63dbabd6c880738517874849b6e6531`
- VT23-007: team DENY (PS-4); reader still missed q1_outcome, q2_clause, q4_what_if; auditor conversation `e85bcb323c74383744868f3050aa46c9`
- VT23-014: team REFER (PS-5); reader still missed q2_clause; auditor conversation `5e849a96cca4a7c99adbceca235f93b1`
- VT23-015: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `d97e58e5fb7750103225a6007ad322d6`
- VT23-017: team REFER (PS-1); reader still missed q3_figures, q4_what_if; auditor conversation `765cbaa6cb6a203fab70547dfe19b7eb`
- VT23-018: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `d12a84b981f4a538a65613aa877df4af`
- VT23-026: team REFER (PS-1); reader still missed q3_figures, q4_what_if; auditor conversation `6dc23848244befe4ea3f77af97b18e60`
- VT23-030: team REFER (PS-5); reader still missed q1_outcome, q2_clause; auditor conversation `45c9d125d4c7a2a8eb8640cae5dc3845`
- VT23-036: team DENY (PS-2); reader still missed q4_what_if; auditor conversation `5088751703ad9035d09b9f94bbba59d0`
- VT23-037: team DENY (PS-2); reader still missed q2_clause, q4_what_if; auditor conversation `c7c492b0db288a051c154714e4041414`
- VT23-044: team REFER (PS-5); reader still missed q1_outcome, q2_clause; auditor conversation `2c059326cf36ac18ccb15c2fabe18fe7`
- VT23-053: team REFER (PS-4); reader still missed q1_outcome; auditor conversation `2ed706d1b1bbfa4c630c061b10fa46dd`
- VT23-058: team REFER (PS-4); reader still missed q1_outcome, q2_clause; auditor conversation `11c2bd4384b03076f3c351e4b3fdf81b`

## Decision log

| File | Outcome | Clause | Cold read 1st | Resumed from | Released | Rules applied (first attempt) | Meko calls (writer convs) |
|---|---|---|---|---|---|---|---|
| VT23-001 | APPROVE | PS-0 | yes | - | yes | 0 | 3 |
| VT23-002 | DENY | PS-2 | no | decision | held | 0 | 3 |
| VT23-003 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-004 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-005 | REFER | PS-5 | yes | - | yes | 0 | 3 |
| VT23-006 | REFER | PS-5 | yes | - | yes | 0 | 3 |
| VT23-007 | DENY | PS-4 | no | risk | held | 0 | 3 |
| VT23-008 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-009 | REFER | PS-3 | yes | - | yes | 0 | 3 |
| VT23-010 | DENY | PS-4 | no | risk | yes | 0 | 3 |
| VT23-011 | REFER | PS-5 | yes | - | yes | 1 | 3 |
| VT23-012 | REFER | PS-5 | yes | - | yes | 1 | 3 |
| VT23-013 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-014 | REFER | PS-5 | no | intake | held | 1 | 3 |
| VT23-015 | DENY | PS-2 | no | risk | held | 1 | 3 |
| VT23-016 | REFER | PS-3 | yes | - | yes | 1 | 3 |
| VT23-017 | REFER | PS-1 | no | risk | held | 1 | 3 |
| VT23-018 | DENY | PS-2 | no | risk | held | 1 | 3 |
| VT23-019 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-020 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-021 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-022 | DENY | PS-2 | yes | - | yes | 1 | 3 |
| VT23-023 | DENY | PS-2 | yes | - | yes | 1 | 3 |
| VT23-024 | DENY | PS-2 | no | risk | yes | 1 | 3 |
| VT23-025 | DENY | PS-2 | no | risk | yes | 1 | 3 |
| VT23-026 | REFER | PS-1 | no | risk | held | 1 | 3 |
| VT23-027 | APPROVE | PS-0 | yes | - | yes | 1 | 3 |
| VT23-028 | REFER | PS-3 | yes | - | yes | 1 | 3 |
| VT23-029 | REFER | PS-5 | no | intake | yes | 1 | 3 |
| VT23-030 | REFER | PS-5 | no | decision | held | 2 | 3 |
| VT23-031 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-032 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-033 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-034 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-035 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-036 | DENY | PS-2 | no | risk | held | 3 | 3 |
| VT23-037 | DENY | PS-2 | no | risk | held | 3 | 3 |
| VT23-038 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-039 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-040 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-041 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-042 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-043 | DENY | PS-4 | yes | - | yes | 3 | 3 |
| VT23-044 | REFER | PS-5 | no | decision | held | 3 | 3 |
| VT23-045 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-046 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-047 | DENY | PS-4 | yes | - | yes | 3 | 3 |
| VT23-048 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-049 | APPROVE | PS-0 | no | risk | yes | 3 | 3 |
| VT23-050 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-051 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-052 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-053 | REFER | PS-4 | no | intake | held | 3 | 3 |
| VT23-054 | REFER | PS-3 | yes | - | yes | 3 | 3 |
| VT23-055 | APPROVE | PS-0 | yes | - | yes | 3 | 3 |
| VT23-056 | DENY | PS-2 | yes | - | yes | 3 | 3 |
| VT23-057 | DENY | PS-2 | no | risk | yes | 3 | 3 |
| VT23-058 | REFER | PS-4 | no | intake | held | 3 | 3 |
| VT23-059 | APPROVE | PS-0 | yes | - | yes | 4 | 3 |
| VT23-060 | DENY | PS-2 | yes | - | yes | 4 | 3 |

## Explain-this-decision notes

- VT23-051: artifact `e7937293-3c61-4016-a9b1-8deae3eabc26`
- VT23-052: artifact `5a263009-3ba6-4bd4-99f4-4094e56feb29`
- VT23-053: artifact `9283fa3c-770c-4e52-92bb-5d8d0ca43320`
- VT23-054: artifact `c37d1aef-a01b-40e0-b507-387049061383`
- VT23-055: artifact `7be91f98-0c70-4af5-a657-5be6b86d2ece`
- VT23-056: artifact `8657631c-9e55-4e07-af32-8532bb81f209`
- VT23-057: artifact `9735ef3a-d74e-4fa4-8fb5-4ee0b4eba5a5`
- VT23-058: artifact `301b3551-ced2-4da1-b502-12bdaf469259`
- VT23-059: artifact `c1c407e9-a9fa-4254-8ad8-c366997a6434`
- VT23-060: artifact `14157160-e2d9-4936-b1e5-8205731830da`
