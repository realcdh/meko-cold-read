"""Draw the 60 applications from the public HMDA 2023 Vermont file (fixed seed, rules fixed before any run).

Source file: FFIEC/CFPB HMDA Data Browser API, states=VT, years=2023, actions_taken=1,3, loan_purposes=1
(home purchase; 1 = originated, 3 = denied). Kept: conventional (loan_type 1), principal residence
(occupancy_type 1), first lien, income and property value reported. Stratified by the policy's outcome
clause so every clause appears, 60 rows in a seeded random order.

--holdout writes 60 more files the first 60 never overlap with (the next rows of the same shuffle, ids VT23-101..160)
for the memory-carryover test. Only 2 eligible rows fire PS-1 and both are in the first set, so its 2 places go to PS-0.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coldread.policy import decide  # noqa: E402

RAW = Path(__file__).parent / "raw" / "hmda_2023_VT_purchase_actions13.csv"
OUT = Path(__file__).parent / "applications.jsonl"
HOLDOUT = Path(__file__).parent / "applications_holdout.jsonl"
QUOTA = {"PS-0": 20, "PS-2": 12, "PS-4": 6, "PS-3": 12, "PS-5": 8, "PS-1": 2}
DENIAL = {"1": "debt-to-income ratio", "2": "employment history", "3": "credit history", "4": "collateral",
          "5": "insufficient cash", "6": "unverifiable information", "7": "credit application incomplete",
          "8": "mortgage insurance denied", "9": "other", "10": "not applicable", "1111": "exempt"}


def main():
    rows = []
    for r in csv.DictReader(open(RAW)):
        if (r["loan_type"], r["occupancy_type"], r["lien_status"]) != ("1", "1", "1"):
            continue
        if r["income"] in ("", "NA") or r["property_value"] in ("", "NA", "Exempt"):
            continue
        if float(r["income"]) <= 0:
            continue
        app = {"loan_amount": r["loan_amount"], "property_value": r["property_value"],
               "income_thousands": r["income"], "income": r["income"],
               "dti": r["debt_to_income_ratio"], "ltv": r["loan_to_value_ratio"],
               "loan_term_months": r["loan_term"], "units": r["total_units"],
               "applicant_age": r["applicant_age"], "county_code": r["county_code"],
               "hmda_action": "originated" if r["action_taken"] == "1" else "denied",
               "hmda_denial_reason": DENIAL.get(r["denial_reason-1"], "") if r["action_taken"] == "3" else ""}
        app["policy_outcome"], app["policy_clause"] = decide(app)
        rows.append(app)
    rng = random.Random(20261212)
    rng.shuffle(rows)
    picked = []
    for clause, n in QUOTA.items():
        picked += [a for a in rows if a["policy_clause"] == clause][:n]
    rng.shuffle(picked)
    holdout = "--holdout" in sys.argv
    if holdout:
        quota = dict(QUOTA, **{"PS-0": QUOTA["PS-0"] + QUOTA["PS-1"], "PS-1": 0})
        later = []
        for clause, n in quota.items():
            later += [a for a in rows if a["policy_clause"] == clause][QUOTA[clause]:QUOTA[clause] + n]
        random.Random(20261213).shuffle(later)
        picked, out, first = later, HOLDOUT, 101
    else:
        out, first = OUT, 1
    with open(out, "w") as f:
        for i, a in enumerate(picked, first):
            a["id"] = f"VT23-{i:03d}"
            f.write(json.dumps(a) + "\n")
    print(len(rows), "eligible rows;", len(picked), "sampled ->", out.name)


if __name__ == "__main__":
    main()
