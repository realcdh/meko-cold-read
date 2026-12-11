# Mortgage pre-screen policy (illustrative)

This is the policy the Cold Read pre-screen team applies. It is an illustrative policy for a
demo, not a real lender's credit policy. Its thresholds come from public sources:
Fannie Mae Selling Guide B3-6-02 (maximum total debt-to-income ratio: 36% manually underwritten,
up to 45% with compensating factors, 50% through Desktop Underwriter), Fannie Mae's 97% maximum
loan-to-value ratio for a purchase, and FHFA's 2023 baseline conforming loan limit of $726,200.

Outcomes: APPROVE (pass to underwriting), REFER (a human underwriter must review), DENY (decline
at pre-screen). Clauses are checked in this order; the first DENY clause that fires is the primary
reason; if no DENY clause fires, the first REFER clause that fires is the primary reason; if none
fires, the outcome is APPROVE with reason PS-0.

## PS-1 Incomplete file (REFER)
If the debt-to-income ratio (DTI) or the income is not reported ("NA" or "Exempt"), the file is
incomplete: outcome REFER, reason PS-1. No other clause is checked.

## PS-2 Debt-to-income hard cap (DENY)
If DTI is 50% or more, outcome DENY, reason PS-2. A reported range such as "50%-60%" or ">60%"
counts as 50% or more.

## PS-4 Loan-to-value cap (DENY)
If the loan-to-value ratio (LTV) is above 97%, outcome DENY, reason PS-4. LTV is the reported
loan_to_value_ratio, or loan amount divided by property value when it is not reported.

## PS-3 Manual-review DTI band (REFER)
If DTI is from 45% up to but not including 50%, outcome REFER, reason PS-3.

## PS-5 Non-conforming loan size (REFER)
If the loan amount is above $726,200 (2023 conforming loan limit), outcome REFER, reason PS-5.

## PS-0 All clauses passed (APPROVE)
If no clause above fires, outcome APPROVE, reason PS-0.
