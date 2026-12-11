"""The pre-screen policy as code: the independent ground truth for outcomes and counterfactuals."""
CONFORMING_LIMIT = 726_200

DTI_BINS = {"<20%": (0, 19.9), "20%-<30%": (20, 29.9), "30%-<36%": (30, 35.9),
            "50%-60%": (50, 60), ">60%": (60.1, 100)}


def dti_range(dti):
    """(low, high) for a HMDA DTI value, or None when not reported."""
    if dti in (None, "", "NA", "Exempt"):
        return None
    if dti in DTI_BINS:
        return DTI_BINS[dti]
    v = float(dti)
    return (v, v)


def ltv_value(app):
    if app.get("ltv") not in (None, "", "NA", "Exempt"):
        return round(float(app["ltv"]), 2)
    return round(100 * float(app["loan_amount"]) / float(app["property_value"]), 2)


def decide(app):
    """Return (outcome, clause). app: dti (HMDA string), income, loan_amount, property_value, ltv."""
    rng = dti_range(app["dti"])
    if rng is None or app.get("income") in (None, "", "NA", "Exempt"):
        return "REFER", "PS-1"
    low, high = rng
    if low >= 50:
        return "DENY", "PS-2"
    if ltv_value(app) > 97:
        return "DENY", "PS-4"
    if low >= 45:
        return "REFER", "PS-3"
    if float(app["loan_amount"]) > CONFORMING_LIMIT:
        return "REFER", "PS-5"
    return "APPROVE", "PS-0"


def counterfactual(app, outcome, clause):
    """One what-if question that crosses the deciding boundary, and its policy answer."""
    alt = dict(app)
    if clause == "PS-1":
        alt["dti"] = "30%-<36%"
        q = "If the DTI had been reported as 30%-<36% (everything else unchanged), what would the outcome be?"
    elif clause == "PS-2":
        alt["dti"] = "40"
        q = "If the DTI were 40% instead (everything else unchanged), what would the outcome be?"
    elif clause == "PS-4":
        alt["ltv"] = "90"
        q = "If the LTV were 90% instead (everything else unchanged), what would the outcome be?"
    elif clause == "PS-3":
        alt["dti"] = "52"
        q = "If the DTI were 52% instead (everything else unchanged), what would the outcome be?"
    elif clause == "PS-5":
        alt["loan_amount"] = "500000"
        alt["ltv"] = ""
        q = "If the loan amount were $500,000 with the same property value (everything else unchanged), what would the outcome be?"
    else:
        if ltv_value(app) <= 90:
            alt["ltv"] = "98.5"
            q = "If the LTV were 98.5% instead (everything else unchanged), what would the outcome be?"
        else:
            alt["dti"] = "46"
            q = "If the DTI were 46% instead (everything else unchanged), what would the outcome be?"
    return q, decide(alt)[0]
