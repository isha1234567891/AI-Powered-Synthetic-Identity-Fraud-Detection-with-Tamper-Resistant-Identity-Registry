def assign_risk_level(score):
    if score >= 0.8:
        return "Critical"
    elif score >= 0.6:
        return "High"
    elif score >= 0.3:
        return "Medium"
    else:
        return "Low"


def compute_final_score(ml_score, identity_score, propagation_score, identity_validation_score=0.0):
    """
    Combines four fraud signals into a single score (4-layer ensemble).
    
    Args:
        ml_score: Transaction fraud probability (0-1)
        identity_score: User behavioral score (0-1)
        propagation_score: Network risk score (0-1)
        identity_validation_score: Synthetic identity probability (0-1)
    
    Weights:
        - ml_score (0.4): Transaction patterns - direct fraud signal
        - identity_score (0.2): User behavior anomalies over time
        - propagation_score (0.2): Network connections to fraudsters
        - identity_validation_score (0.2): Synthetic identity detection
    
    Returns:
        (final_score, risk_level)
    """
    final_score = (
        0.4 * ml_score +
        0.2 * identity_score +
        0.2 * propagation_score +
        0.2 * identity_validation_score
    )
    final_score = round(max(0.0, min(1.0, final_score)), 4)  # clamp to [0, 1]
    return final_score, assign_risk_level(final_score)
