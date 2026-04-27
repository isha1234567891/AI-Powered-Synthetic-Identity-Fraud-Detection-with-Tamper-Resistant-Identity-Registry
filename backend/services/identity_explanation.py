"""
Identity Validation Explanation Generator
Simple helper to generate human-readable explanations for identity validation results
"""

def generate_identity_explanation(pan_match: int, email_match: int, is_disposable: int, mismatch_score: int) -> list:
    """
    Generate simple explanations for identity validation results.
    
    Args:
        pan_match: 1 if PAN matches name, 0 otherwise
        email_match: 1 if email matches name, 0 otherwise
        is_disposable: 1 if disposable email, 0 otherwise
        mismatch_score: 1 if any mismatch, 0 if all pass
    
    Returns:
        list: List of explanation strings
    
    Example:
        >>> generate_identity_explanation(0, 0, 1, 1)
        [
            'PAN does not match name',
            'Email does not match name',
            'Disposable email detected'
        ]
    """
    explanations = []
    
    # Check PAN-name match
    if pan_match == 0:
        explanations.append("PAN does not match name")
    
    # Check email-name match
    if email_match == 0:
        explanations.append("Email does not match name")
    
    # Check disposable email
    if is_disposable == 1:
        explanations.append("Disposable email detected")
    
    # If no issues found
    if not explanations:
        explanations.append("All identity checks passed")
    
    return explanations


def generate_detailed_identity_explanation(pan_match: int, email_match: int, is_disposable: int, mismatch_score: int) -> list:
    """
    Generate detailed explanations with risk context.
    
    Args:
        pan_match: 1 if PAN matches name, 0 otherwise
        email_match: 1 if email matches name, 0 otherwise
        is_disposable: 1 if disposable email, 0 otherwise
        mismatch_score: 1 if any mismatch, 0 if all pass
    
    Returns:
        list: List of detailed explanation strings
    """
    explanations = []
    
    if pan_match == 0:
        explanations.append("PAN does not match surname - possible identity fabrication")
    
    if email_match == 0:
        explanations.append("Email does not contain name - suspicious pattern")
    
    if is_disposable == 1:
        explanations.append("Disposable email detected - high fraud indicator")
    
    if mismatch_score == 1:
        explanations.append("Multiple identity mismatches detected - likely synthetic identity")
    
    if not explanations:
        explanations.append("All identity verification checks passed")
    
    return explanations


# Testing
if __name__ == "__main__":
    print("="*60)
    print("IDENTITY EXPLANATION GENERATOR - TESTING")
    print("="*60)
    
    # Test 1: All checks pass
    print("\n[Test 1] All Checks Pass")
    exp = generate_identity_explanation(1, 1, 0, 0)
    print(f"  Simple: {exp}")
    exp_detailed = generate_detailed_identity_explanation(1, 1, 0, 0)
    print(f"  Detailed: {exp_detailed}")
    
    # Test 2: PAN mismatch only
    print("\n[Test 2] PAN Mismatch Only")
    exp = generate_identity_explanation(0, 1, 0, 1)
    print(f"  Simple: {exp}")
    exp_detailed = generate_detailed_identity_explanation(0, 1, 0, 1)
    print(f"  Detailed: {exp_detailed}")
    
    # Test 3: Email mismatch only
    print("\n[Test 3] Email Mismatch Only")
    exp = generate_identity_explanation(1, 0, 0, 1)
    print(f"  Simple: {exp}")
    exp_detailed = generate_detailed_identity_explanation(1, 0, 0, 1)
    print(f"  Detailed: {exp_detailed}")
    
    # Test 4: Disposable email only
    print("\n[Test 4] Disposable Email Only")
    exp = generate_identity_explanation(1, 1, 1, 1)
    print(f"  Simple: {exp}")
    exp_detailed = generate_detailed_identity_explanation(1, 1, 1, 1)
    print(f"  Detailed: {exp_detailed}")
    
    # Test 5: All checks fail
    print("\n[Test 5] All Checks Fail")
    exp = generate_identity_explanation(0, 0, 1, 1)
    print(f"  Simple: {exp}")
    exp_detailed = generate_detailed_identity_explanation(0, 0, 1, 1)
    print(f"  Detailed: {exp_detailed}")
    
    print("\n" + "="*60)
    print("TESTING COMPLETED")
    print("="*60)
