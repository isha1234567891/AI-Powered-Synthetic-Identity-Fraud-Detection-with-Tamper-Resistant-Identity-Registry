def assign_risk_level(score):
    if score >= 0.8:
        return "Critical"
    elif score >= 0.6:
        return "High"
    elif score >= 0.3:
        return "Medium"
    else:
        return "Low"


def compute_final_score(ml_score, identity_score, propagation_score):
    """
    Combines three fraud signals into a single score.
    - ml_score gets highest weight (0.5): it's the most direct fraud signal from transaction data
    - identity_score (0.3): captures user behavioral anomalies over time
    - propagation_score (0.2): captures indirect risk from network connections to fraud users
    """
    final_score = (
        0.5 * ml_score +
        0.3 * identity_score +
        0.2 * propagation_score
    )
    final_score = round(max(0.0, min(1.0, final_score)), 4)  # clamp to [0, 1]
    return final_score, assign_risk_level(final_score)
