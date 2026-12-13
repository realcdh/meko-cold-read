"""Offline checks of the parts that decide pass/fail: no Meko, no model calls.

Run: python3 -m unittest discover -s tests
"""
import json
import pathlib
import unittest

from coldread import agents, policy

ROOT = pathlib.Path(__file__).resolve().parents[1]


def app(**kw):
    a = {"dti": "30%-<36%", "income": "90", "loan_amount": "300000", "property_value": "400000", "ltv": ""}
    a.update(kw)
    return a


class PolicyClauses(unittest.TestCase):
    def test_each_clause(self):
        self.assertEqual(policy.decide(app(dti="NA")), ("REFER", "PS-1"))
        self.assertEqual(policy.decide(app(income="NA")), ("REFER", "PS-1"))
        self.assertEqual(policy.decide(app(dti="50%-60%")), ("DENY", "PS-2"))
        self.assertEqual(policy.decide(app(dti=">60%")), ("DENY", "PS-2"))
        self.assertEqual(policy.decide(app(ltv="97.5")), ("DENY", "PS-4"))
        self.assertEqual(policy.decide(app(dti="46")), ("REFER", "PS-3"))
        self.assertEqual(policy.decide(app(loan_amount="726201", property_value="900000")), ("REFER", "PS-5"))
        self.assertEqual(policy.decide(app()), ("APPROVE", "PS-0"))

    def test_order_dti_cap_before_ltv(self):
        self.assertEqual(policy.decide(app(dti="55", ltv="99")), ("DENY", "PS-2"))

    def test_ltv_from_amounts_when_missing(self):
        self.assertEqual(policy.ltv_value(app(loan_amount="300000", property_value="400000")), 75.0)

    def test_what_if_crosses_the_boundary(self):
        for a in (app(dti="NA"), app(dti="55"), app(ltv="98"), app(dti="47"),
                  app(loan_amount="800000", property_value="900000")):
            outcome, clause = policy.decide(a)
            q, truth = policy.counterfactual(a, outcome, clause)
            self.assertNotEqual(truth, outcome, q)

    def test_sample_labels_match_policy_code(self):
        rows = [json.loads(l) for l in (ROOT / "data" / "applications.jsonl").read_text().splitlines() if l.strip()]
        self.assertEqual(len(rows), 60)
        for r in rows:
            self.assertEqual(policy.decide(r), (r["policy_outcome"], r["policy_clause"]), r["id"])


class ReadingBudget(unittest.TestCase):
    def test_budget_is_two_minutes_at_238_wpm(self):
        self.assertEqual(agents.BUDGET_WORDS, 476)

    def test_cut_keeps_exactly_476_words(self):
        text = "\n".join(" ".join(f"w{i}_{j}" for j in range(30)) for i in range(25))  # 750 words
        visible, truncated = agents.cut(text)
        self.assertTrue(truncated)
        self.assertEqual(len(visible.replace("[... 2-minute reading budget reached]", "").split()), 476)

    def test_short_trace_is_not_cut(self):
        visible, truncated = agents.cut("one two three")
        self.assertEqual((visible, truncated), ("one two three", False))


class Scoring(unittest.TestCase):
    def test_all_four_right(self):
        a = app(dti="50%-60%", loan_amount="345000", property_value="365000", ltv="94.52")
        ans = {"outcome": "DENY", "primary_clause": "PS-2", "dti_used": "50%-60%", "ltv_used": "94.5", "what_if": "APPROVE"}
        self.assertTrue(agents.score(ans, ("DENY", "PS-2"), a, "APPROVE")["pass"])

    def test_wrong_ltv_fails_q3(self):
        a = app(dti="50%-60%", ltv="94.52")
        ans = {"outcome": "DENY", "primary_clause": "PS-2", "dti_used": "55", "ltv_used": "80", "what_if": "APPROVE"}
        r = agents.score(ans, ("DENY", "PS-2"), a, "APPROVE")
        self.assertFalse(r["q3_figures"])
        self.assertFalse(r["pass"])


class CarryOver(unittest.TestCase):
    def test_holdout_never_overlaps(self):
        key = lambda x: (x["loan_amount"], x["property_value"], x["income"], x["dti"], x["county_code"], x["applicant_age"])
        first = [json.loads(l) for l in open(ROOT / "data" / "applications.jsonl")]
        later = [json.loads(l) for l in open(ROOT / "data" / "applications_holdout.jsonl")]
        self.assertEqual(len(later), 60)
        self.assertFalse({key(a) for a in first} & {key(a) for a in later})
        self.assertTrue(all(a["policy_clause"] == policy.decide(a)[1] for a in later))

    def test_carried_rules_are_the_promoted_ones(self):
        from coldread.run import carried_rules
        f = ROOT / "results" / "runs" / "coldread_s1.jsonl"
        if not f.exists():
            self.skipTest("no run file")
        texts = carried_rules(f)
        rows = [json.loads(l) for l in open(f)]
        self.assertEqual(len(texts), sum(1 for r in rows if r.get("learning") and r["learning"].get("promoted")))
        self.assertTrue(all(t.startswith("[") and "] " in t for t in texts))


if __name__ == "__main__":
    unittest.main()
