def assign_risk_level(score):

    if score >= 0.7:
        return "High"
    elif score >= 0.3:
        return "Medium"
    else:
        return "Low"